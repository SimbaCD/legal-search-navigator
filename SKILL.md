---
name: legal-search-navigator
description: 面向中国律师完成法律法规、司法解释、类案和权威观点检索，先识别法律问题并制定检索计划，再迭代关键词、调用北大法宝等权威数据源、建立证据台账、回到原文核验并形成可追溯的研究报告。在用户要求法律检索、类案检索、查找裁判规则、核验法条案例、研究争议问题或制作检索报告时使用。
---

# 法律检索导航

## 目标

研究清楚一个法律问题，并让报告中的重要判断都能回到原始来源。资料数量不是完成标准。

本 Skill 负责研究工作流。北大法宝 MCP、公开网络和用户提供材料是数据入口，不替代问题识别、相关性判断和法律评价。

## 工作流

### 1. 确定研究任务

读取案情、委托目的、程序阶段和预期交付。按 [references/issue-framing.md](references/issue-framing.md) 把案情转换成可检索的问题。

- 分开法律问题、事实问题和混合问题。
- 一个问题同时写明主体、行为、争点和待确定的法律后果。
- 只有歧义会实质改变检索路径时才追问；其余情况写明合理假设后继续。

### 2. 制定检索计划

先把要研究的问题、研究目标、检索深度、关键词组、来源路线和停止条件列清楚。

- **简单/日常检索**：以上几点写进工作记录即可，不必单独建文件。
- **复杂或高风险研究**：建议按 [references/research-plan-schema.md](references/research-plan-schema.md) 生成 `research-plan.json`，并用 `python scripts/validate_research_plan.py research-plan.json` 校验后再开始。

### 3. 迭代检索

按 [references/query-strategy.md](references/query-strategy.md) 执行：

1. 从问题本身、论证过程和可能结论三个方向提取关键词。
2. 补充法言法语、日常表述、同义词、简称和相关法条用语。
3. 默认先用高质量实务文章建立问题地图，再回到法规、案例等直接材料核验。
4. 已知条文核验、现行效力核验或紧急定位时，直接查原始来源。
5. 每轮根据命中结果扩词、缩词或改写检索式，记录有效和无效路径。

来源路线和研究深度见 [references/research-depth-and-source-routing.md](references/research-depth-and-source-routing.md)。

### 4. 使用北大法宝 MCP

先运行只读检查：

```bash
python scripts/check_fabao.py --json
```

- `READY`：可以检索。
- `CONFIGURED_UNVERIFIED`：实际调用一个工具确认连通后再使用结果。
- 其他状态：按 [references/pkulaw-integration.md](references/pkulaw-integration.md) 处理，不在对话中索取或展示 Token。

使用客户端实际暴露的完全限定工具名：

- `pkulaw-law-search:search_article`
- `pkulaw-law-search:get_article`
- `pkulaw-case:get_case_list`

工具名或参数以当前客户端暴露的 schema 为准。法规与案例的标题、案号、效力状态、裁判机关、裁判日期和链接均从工具结果或原文取得。

### 5. 给每个结论标清来源（证据台账）

"证据台账"就是：**报告里每一条重要结论 → 对应它的来源 → 标明是否已回原文核验**。目的是避免"有结论却查不到出处"或"改写了裁判观点"。

核心纪律（无论简繁都要守）：

- 法律规则类结论，必须有规范原文依据；
- 案例类结论，必须能回到裁判文书；
- 只有二手转述、没看到原文的，不能标"已核验"。

怎么落地：

- **简单检索**：直接在报告里每条结论后面注明来源和核验状态即可。
- **复杂/严谨研究**：建议按 [references/evidence-ledger-schema.md](references/evidence-ledger-schema.md) 建 `evidence-ledger.json`（把结论与支持来源、反向来源、适用限制、核验时间绑定），并用 `python scripts/validate_evidence_ledger.py evidence-ledger.json` 校验。

### 6. 形成报告并审计

按 [references/report-contract.md](references/report-contract.md) 输出 Markdown 报告。用户明确要求时再输出 HTML、DOCX 或其他格式。

核心要求：报告里给出的每个外部链接，都要来自你已核验过的来源；没核到原文的结论，降低结论强度或标"未核验/未检得"。

用了 `evidence-ledger.json` 的复杂研究，可再运行 `python scripts/audit_research_report.py --ledger evidence-ledger.json --report research-report.md` 交叉核对引用一致性，未通过时修正引用或降级结论。

## 结论强度

- `已核验`：已回到原始规范或裁判文书，内容与引用一致。
- `较强支持`：存在多项相关来源，事实和程序阶段具有可比性。
- `有限支持`：来源层级、相关性、时效或样本数量存在限制。
- `存在分歧`：支持与反向材料并存，分别陈列。
- `未检得`：如实说明范围、检索式和限制，不补造依据。

## 硬性边界

- 不凭记忆补写条文、案号、裁判观点或引文。
- 不把摘要、搜索结果片段或文章转述当作原文。
- 不把检索顺序与来源权威性混为一谈：文章可用于发现线索，法律依据仍须回到原始规范和裁判文书。
- 不以单个案例概括统一裁判规则；说明地域、层级、时间、程序和事实差异。
- 不自动给出胜率。需要案件评价时，另行说明前提、证据缺口和结论强度。
- 上传云端检索前删除与研究问题无关的身份信息和敏感数据。

## 文件导航

- 问题识别：[references/issue-framing.md](references/issue-framing.md)
- 深度与来源：[references/research-depth-and-source-routing.md](references/research-depth-and-source-routing.md)
- 关键词与迭代：[references/query-strategy.md](references/query-strategy.md)
- 计划结构：[references/research-plan-schema.md](references/research-plan-schema.md)
- 台账结构：[references/evidence-ledger-schema.md](references/evidence-ledger-schema.md)
- 核验规则：[references/evidence-and-citation-validation.md](references/evidence-and-citation-validation.md)
- 法宝接入：[references/pkulaw-integration.md](references/pkulaw-integration.md)
- 报告契约：[references/report-contract.md](references/report-contract.md)

