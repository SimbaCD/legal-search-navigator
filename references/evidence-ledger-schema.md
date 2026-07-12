# 证据台账结构

`evidence-ledger.json` 把报告命题与来源绑定。

```json
{
  "research_as_of": "2026-07-11",
  "propositions": [
    {
      "id": "P01",
      "issue_id": "I01",
      "kind": "legal_rule",
      "text": "拟写入报告的命题",
      "status": "supported",
      "confidence": "high",
      "limits": ["适用前提或限制"],
      "sources": [
        {
          "id": "S01",
          "type": "law",
          "title": "来源标题",
          "issuer_or_court": "制定机关或法院",
          "document_number_or_case_number": "文号或案号",
          "date": "2024-01-01",
          "validity": "effective",
          "url": "https://example.com/original",
          "checked_at": "2026-07-11",
          "position": "support",
          "supports": "原文支持该命题的方式",
          "relevance": "与当前问题的关联"
        }
      ]
    }
  ]
}
```

枚举：

- `kind`: `legal_rule`、`case_view`、`authoritative_view`、`secondary_view`、`negative_result`
- `status`: `supported`、`disputed`、`not_found`
- `confidence`: `high`、`medium`、`low`
- `type`: `law`、`administrative_regulation`、`judicial_interpretation`、`regulation`、`case`、`official_view`、`practice_article`、`academic`
- `position`: `support`、`oppose`、`limit`、`background`

规则：

- `legal_rule` 至少有一项规范原文来源。
- `case_view` 至少有一项裁判文书来源，并记录法院、案号、日期和链接。
- `disputed` 至少同时记录支持和反向来源。
- `not_found` 不附虚构来源，在 `limits` 写明检索范围和限制。
- 二手文章只能作为线索或观点来源，不能代替其引用的法条和案例原文。

