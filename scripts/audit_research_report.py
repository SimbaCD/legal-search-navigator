#!/usr/bin/env python3
"""Audit report URLs against the validated evidence ledger."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


URL_PATTERN = re.compile(r"https?://[^\s)\]>\"']+")


def normalize(url: str) -> str:
    return url.rstrip(".,;:，。；：")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    try:
        ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
        report = args.report.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        print(f"ERROR: 文件不存在：{exc.filename}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"ERROR: 台账 JSON 格式错误：第 {exc.lineno} 行第 {exc.colno} 列。")
        return 1

    ledger_urls: set[str] = set()
    proposition_urls: dict[str, set[str]] = {}
    for proposition in ledger.get("propositions", []):
        urls = {
            normalize(source.get("url", ""))
            for source in proposition.get("sources", [])
            if source.get("url")
        }
        ledger_urls.update(urls)
        proposition_urls[proposition.get("id", "unknown")] = urls

    report_urls = {normalize(url) for url in URL_PATTERN.findall(report)}
    unknown = sorted(report_urls - ledger_urls)
    errors: list[str] = []
    if unknown:
        errors.append("报告包含未登记链接：" + ", ".join(unknown))

    supported_without_report_source = []
    for proposition in ledger.get("propositions", []):
        if proposition.get("status") in {"supported", "disputed"}:
            urls = proposition_urls.get(proposition.get("id", ""), set())
            if urls and not (urls & report_urls):
                supported_without_report_source.append(proposition.get("id", "unknown"))
    if supported_without_report_source:
        errors.append("下列已支持命题在报告中未出现任何登记来源链接：" + ", ".join(supported_without_report_source))

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: 报告中的 {len(report_urls)} 个链接均可追溯到证据台账。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

