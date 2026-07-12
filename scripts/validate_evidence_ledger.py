#!/usr/bin/env python3
"""Validate proposition-to-source traceability in a legal research ledger."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from urllib.parse import urlparse


KINDS = {"legal_rule", "case_view", "authoritative_view", "secondary_view", "negative_result"}
STATUSES = {"supported", "disputed", "not_found"}
CONFIDENCE = {"high", "medium", "low"}
SOURCE_TYPES = {
    "law", "administrative_regulation", "judicial_interpretation", "regulation",
    "case", "official_view", "practice_article", "academic"
}
PRIMARY_RULE_TYPES = {"law", "administrative_regulation", "judicial_interpretation", "regulation"}


def text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def valid_date(value) -> bool:
    if not text(value):
        return False
    try:
        dt.date.fromisoformat(value)
        return True
    except ValueError:
        return False


def valid_url(value) -> bool:
    if not text(value):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate(data) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        return ["顶层必须是 JSON 对象。"], warnings
    if not valid_date(data.get("research_as_of")):
        errors.append("research_as_of 必须使用 YYYY-MM-DD。")
    propositions = data.get("propositions")
    if not isinstance(propositions, list) or not propositions:
        errors.append("propositions 必须是非空数组。")
        return errors, warnings

    proposition_ids: set[str] = set()
    source_ids: set[str] = set()
    for index, proposition in enumerate(propositions, start=1):
        prefix = f"propositions[{index}]"
        if not isinstance(proposition, dict):
            errors.append(f"{prefix} 必须是对象。")
            continue
        prop_id = proposition.get("id")
        if not text(prop_id):
            errors.append(f"{prefix}.id 不能为空。")
        elif prop_id in proposition_ids:
            errors.append(f"{prefix}.id 重复：{prop_id}")
        else:
            proposition_ids.add(prop_id)
        for field in ("issue_id", "text"):
            if not text(proposition.get(field)):
                errors.append(f"{prefix}.{field} 不能为空。")
        if proposition.get("kind") not in KINDS:
            errors.append(f"{prefix}.kind 必须是 {sorted(KINDS)} 之一。")
        status = proposition.get("status")
        if status not in STATUSES:
            errors.append(f"{prefix}.status 必须是 {sorted(STATUSES)} 之一。")
        if proposition.get("confidence") not in CONFIDENCE:
            errors.append(f"{prefix}.confidence 必须是 {sorted(CONFIDENCE)} 之一。")

        sources = proposition.get("sources", [])
        if status in {"supported", "disputed"} and (not isinstance(sources, list) or not sources):
            errors.append(f"{prefix} 标记为 {status} 时必须提供来源。")
            sources = []
        if status == "not_found" and sources:
            errors.append(f"{prefix} 标记为 not_found 时不得附来源。")
        if status == "not_found" and not proposition.get("limits"):
            errors.append(f"{prefix} 标记为 not_found 时必须说明检索范围或限制。")

        positions: set[str] = set()
        types: set[str] = set()
        for source_index, source in enumerate(sources, start=1):
            sp = f"{prefix}.sources[{source_index}]"
            if not isinstance(source, dict):
                errors.append(f"{sp} 必须是对象。")
                continue
            source_id = source.get("id")
            if not text(source_id):
                errors.append(f"{sp}.id 不能为空。")
            elif source_id in source_ids:
                errors.append(f"{sp}.id 在台账中重复：{source_id}")
            else:
                source_ids.add(source_id)
            source_type = source.get("type")
            if source_type not in SOURCE_TYPES:
                errors.append(f"{sp}.type 必须是 {sorted(SOURCE_TYPES)} 之一。")
            else:
                types.add(source_type)
            for field in ("title", "supports", "relevance"):
                if not text(source.get(field)):
                    errors.append(f"{sp}.{field} 不能为空。")
            if not valid_url(source.get("url")):
                errors.append(f"{sp}.url 必须是可追溯的 http(s) 原文链接。")
            if not valid_date(source.get("checked_at")):
                errors.append(f"{sp}.checked_at 必须使用 YYYY-MM-DD。")
            position = source.get("position")
            if position not in {"support", "oppose", "limit", "background"}:
                errors.append(f"{sp}.position 值无效。")
            else:
                positions.add(position)
            if source_type == "case":
                if not text(source.get("issuer_or_court")):
                    errors.append(f"{sp}.issuer_or_court 是案例必填项。")
                if not text(source.get("document_number_or_case_number")):
                    errors.append(f"{sp}.document_number_or_case_number 是案例必填项。")
                if not valid_date(source.get("date")):
                    errors.append(f"{sp}.date 是案例必填项，格式为 YYYY-MM-DD。")
            if source_type in PRIMARY_RULE_TYPES and not text(source.get("validity")):
                errors.append(f"{sp}.validity 是规范来源必填项。")

        if proposition.get("kind") == "legal_rule" and status != "not_found":
            if not (types & PRIMARY_RULE_TYPES):
                errors.append(f"{prefix} 是法律规则命题，但缺少规范原文来源。")
        if proposition.get("kind") == "case_view" and status != "not_found" and "case" not in types:
            errors.append(f"{prefix} 是裁判观点命题，但缺少裁判文书来源。")
        if status == "disputed" and not {"support", "oppose"}.issubset(positions):
            errors.append(f"{prefix} 标记为 disputed 时必须同时有 support 和 oppose 来源。")
        if sources and types.issubset({"practice_article", "academic"}):
            warnings.append(f"{prefix} 只有二手来源，结论不应标记为已核验。")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.ledger.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"ERROR: 文件不存在：{args.ledger}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"ERROR: JSON 格式错误：第 {exc.lineno} 行第 {exc.colno} 列，{exc.msg}")
        return 1
    errors, warnings = validate(data)
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: {len(data['propositions'])} 个命题通过来源校验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

