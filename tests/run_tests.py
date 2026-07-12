#!/usr/bin/env python3
"""Deterministic tests for research-plan, evidence-ledger, and report audits."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def run(command, expected=0):
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != expected:
        raise AssertionError(
            f"unexpected return code {result.returncode}, expected {expected}\n"
            f"stdout={result.stdout}\nstderr={result.stderr}"
        )
    return result


def write_json(path: Path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    with tempfile.TemporaryDirectory(prefix="legal-search-test-") as tmp_value:
        tmp = Path(tmp_value)
        plan = {
            "matter": "股权转让研究",
            "purpose": "确定合同效力与其他股东救济",
            "jurisdiction": "中国大陆",
            "as_of_date": "2026-07-11",
            "issues": [{
                "id": "I01",
                "question": "有限责任公司股东未通知其他股东即对外转让股权时，合同效力与救济如何认定",
                "issue_type": "legal",
                "goal": "确定规范依据、裁判观点和适用限制",
                "depth": "standard",
                "known_facts": ["受让人为公司外部主体"],
                "unknown_facts": ["其他股东是否主张优先购买权"],
                "keyword_groups": [["股东优先购买权", "对外转让"], ["合同效力", "救济"]],
                "source_routes": ["law", "case", "practice_article"],
                "stop_conditions": ["现行规范已回到原文核验", "支持与反向案例均已检索"]
            }]
        }
        plan_path = tmp / "plan.json"
        write_json(plan_path, plan)
        run([sys.executable, str(SCRIPTS / "validate_research_plan.py"), str(plan_path)])

        invalid_plan = json.loads(json.dumps(plan, ensure_ascii=False))
        invalid_plan["issues"][0]["question"] = "是否有效"
        invalid_plan["issues"][0]["keyword_groups"] = []
        invalid_plan_path = tmp / "invalid-plan.json"
        write_json(invalid_plan_path, invalid_plan)
        run([sys.executable, str(SCRIPTS / "validate_research_plan.py"), str(invalid_plan_path)], expected=1)

        ledger = {
            "research_as_of": "2026-07-11",
            "propositions": [{
                "id": "P01",
                "issue_id": "I01",
                "kind": "legal_rule",
                "text": "示例法律规则命题",
                "status": "supported",
                "confidence": "high",
                "limits": ["以现行法为准"],
                "sources": [{
                    "id": "S01",
                    "type": "law",
                    "title": "示例法律",
                    "issuer_or_court": "全国人民代表大会",
                    "document_number_or_case_number": "示例文号",
                    "date": "2020-05-28",
                    "validity": "effective",
                    "url": "https://example.com/law/1",
                    "checked_at": "2026-07-11",
                    "position": "support",
                    "supports": "条文原文直接支持命题",
                    "relevance": "直接规范当前行为"
                }]
            }]
        }
        ledger_path = tmp / "ledger.json"
        write_json(ledger_path, ledger)
        run([sys.executable, str(SCRIPTS / "validate_evidence_ledger.py"), str(ledger_path)])

        secondary_only = json.loads(json.dumps(ledger, ensure_ascii=False))
        secondary_only["propositions"][0]["sources"][0]["type"] = "practice_article"
        secondary_path = tmp / "secondary.json"
        write_json(secondary_path, secondary_only)
        run([sys.executable, str(SCRIPTS / "validate_evidence_ledger.py"), str(secondary_path)], expected=1)

        disputed = {
            "research_as_of": "2026-07-11",
            "propositions": [{
                "id": "P02",
                "issue_id": "I01",
                "kind": "case_view",
                "text": "裁判观点存在分歧",
                "status": "disputed",
                "confidence": "medium",
                "limits": ["样本数量有限"],
                "sources": []
            }]
        }
        for number, position in enumerate(("support", "oppose"), start=1):
            disputed["propositions"][0]["sources"].append({
                "id": f"S1{number}",
                "type": "case",
                "title": f"示例案例{number}",
                "issuer_or_court": "示例人民法院",
                "document_number_or_case_number": f"（2026）示例{number}号",
                "date": "2026-01-01",
                "validity": "not_applicable",
                "url": f"https://example.com/case/{number}",
                "checked_at": "2026-07-11",
                "position": position,
                "supports": f"提供{position}方向观点",
                "relevance": "关键事实具有可比性"
            })
        disputed_path = tmp / "disputed.json"
        write_json(disputed_path, disputed)
        run([sys.executable, str(SCRIPTS / "validate_evidence_ledger.py"), str(disputed_path)])

        report_path = tmp / "report.md"
        report_path.write_text("# 报告\n\n[示例法律原文](https://example.com/law/1)\n", encoding="utf-8")
        run([
            sys.executable, str(SCRIPTS / "audit_research_report.py"),
            "--ledger", str(ledger_path), "--report", str(report_path)
        ])
        report_path.write_text("# 报告\n\n[未登记来源](https://example.com/unknown)\n", encoding="utf-8")
        run([
            sys.executable, str(SCRIPTS / "audit_research_report.py"),
            "--ledger", str(ledger_path), "--report", str(report_path)
        ], expected=1)

    print("PASS: plan validation, source hierarchy, disputed cases, negative paths, and report traceability")


if __name__ == "__main__":
    main()

