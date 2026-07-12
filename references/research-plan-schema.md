# 检索计划结构

`research-plan.json` 使用 UTF-8 JSON。

```json
{
  "matter": "研究任务名称",
  "purpose": "本次研究服务于什么决策或交付",
  "jurisdiction": "中国大陆",
  "as_of_date": "2026-07-11",
  "issues": [
    {
      "id": "I01",
      "question": "包含主体、行为、争点和法律后果的精确问题",
      "issue_type": "legal",
      "goal": "需要回答的内容",
      "depth": "standard",
      "known_facts": ["已确认事实"],
      "unknown_facts": ["影响规则适用的待确认事实"],
      "keyword_groups": [
        ["核心法言法语", "日常表述"],
        ["相关要件", "可能结论"]
      ],
      "source_routes": ["law", "case", "practice_article"],
      "stop_conditions": [
        "现行规范已回到原文核验",
        "支持与反向裁判样本均已检索"
      ]
    }
  ]
}
```

枚举：

- `issue_type`: `legal`、`factual`、`mixed`
- `depth`: `basic`、`standard`、`deep`
- `source_routes`: `law`、`case`、`authoritative_view`、`practice_article`、`academic`

要求：

- `as_of_date` 是研究基准日，不用相对日期。
- 事实问题可以研究证明对象和证明标准，但不能靠法律检索直接得出事实结论。
- 每个问题至少有一组关键词和一个停止条件。
- 深入研究通常同时包含法律、案例和反向材料路线。

