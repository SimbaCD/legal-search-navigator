#!/usr/bin/env python3
"""Validate a legal research plan before retrieval starts."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path


ISSUE_TYPES = {"legal", "factual", "mixed"}
DEPTHS = {"basic", "standard", "deep"}
SOURCE_ROUTES = {"law", "case", "authoritative_view", "practice_article", "academic"}


def nonempty_text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"文件不存在：{path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON 格式错误：第 {exc.lineno} 行第 {exc.colno} 列，{exc.msg}")


def validate(data) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(data, dict):
        return ["顶层必须是 JSON 对象。"], warnings

    for field in ("matter", "purpose", "jurisdiction", "as_of_date"):
        if not nonempty_text(data.get(field)):
            errors.append(f"缺少非空字段：{field}")

    as_of = data.get("as_of_date")
    if nonempty_text(as_of):
        try:
            dt.date.fromisoformat(as_of)
        except ValueError:
            errors.append("as_of_date 必须使用 YYYY-MM-DD。")

    issues = data.get("issues")
    if not isinstance(issues, list) or not issues:
        errors.append("issues 必须是非空数组。")
        return errors, warnings

    seen_ids: set[str] = set()
    for index, issue in enumerate(issues, start=1):
        prefix = f"issues[{index}]"
        if not isinstance(issue, dict):
            errors.append(f"{prefix} 必须是对象。")
            continue
        issue_id = issue.get("id")
        if not nonempty_text(issue_id):
            errors.append(f"{prefix}.id 不能为空。")
        elif issue_id in seen_ids:
            errors.append(f"{prefix}.id 重复：{issue_id}")
        else:
            seen_ids.add(issue_id)

        question = issue.get("question")
        if not nonempty_text(question) or len(question.strip()) < 12:
            errors.append(f"{prefix}.question 应是包含主体、行为、争点和法律后果的完整问题。")
        if not nonempty_text(issue.get("goal")):
            errors.append(f"{prefix}.goal 不能为空。")
        if issue.get("issue_type") not in ISSUE_TYPES:
            errors.append(f"{prefix}.issue_type 必须是 {sorted(ISSUE_TYPES)} 之一。")
        if issue.get("depth") not in DEPTHS:
            errors.append(f"{prefix}.depth 必须是 {sorted(DEPTHS)} 之一。")

        keyword_groups = issue.get("keyword_groups")
        if not isinstance(keyword_groups, list) or not keyword_groups:
            errors.append(f"{prefix}.keyword_groups 必须是非空二维数组。")
        else:
            for group_index, group in enumerate(keyword_groups, start=1):
                if not isinstance(group, list) or not any(nonempty_text(item) for item in group):
                    errors.append(f"{prefix}.keyword_groups[{group_index}] 必须包含至少一个关键词。")

        routes = issue.get("source_routes")
        if not isinstance(routes, list) or not routes:
            errors.append(f"{prefix}.source_routes 必须是非空数组。")
        else:
            invalid = sorted(set(routes) - SOURCE_ROUTES)
            if invalid:
                errors.append(f"{prefix}.source_routes 包含未知值：{invalid}")

        stops = issue.get("stop_conditions")
        if not isinstance(stops, list) or not any(nonempty_text(item) for item in stops):
            errors.append(f"{prefix}.stop_conditions 必须包含至少一个可检查的停止条件。")

        if issue.get("issue_type") == "factual" and isinstance(routes, list) and "case" in routes:
            warnings.append(f"{prefix} 是事实问题；案例只能帮助确定证明标准，不能替代事实认定。")
        if issue.get("depth") == "deep" and isinstance(routes, list):
            if not {"law", "case"}.issubset(set(routes)):
                warnings.append(f"{prefix} 为深入研究，通常应同时包含 law 和 case 路线。")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        data = load_json(args.plan)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1
    errors, warnings = validate(data)
    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: {len(data['issues'])} 个研究问题通过计划校验。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

