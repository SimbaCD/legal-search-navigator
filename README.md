# legal-search-navigator · 法律检索导航

给支持 Skill 的 AI Agent（如 Claude Code、Codex）用的一个**中国法律检索工作流**。它把法律检索整理成一套清楚、可复用的步骤：先弄清要查的问题，再制定检索计划、迭代关键词，调用北大法宝等权威来源查法条与类案，最后回到原文核验，形成一份**能追溯到来源**的研究报告。

面向中国大陆法律检索场景。

## 它能帮你做什么

- 把模糊的案情转成可检索的法律问题
- 设计关键词、逐轮迭代检索式
- 查法律法规、司法解释、类案与权威观点（可接北大法宝）
- 给每条结论标清来源、是否已回原文核验，形成可追溯报告
- 适用：法律检索、类案检索、查裁判规则、核验法条案例、研究争议问题、写检索报告

## 怎么用

把整个 `legal-search-navigator/` 目录放进你的 Agent 技能目录（例如 `~/.claude/skills/`）。Agent 会根据描述自动触发，也可手动调用，之后按 `SKILL.md` 的步骤执行。简单检索直接按方法做即可；复杂或高风险研究再用仓库里的计划/校验脚本做严格追溯。

## 依赖

- Python 3.10+
- 北大法宝 MCP / 官方 CLI（**可选**，用于权威核验）

## 关于北大法宝

本仓库**不含任何 Token、密钥或服务端点**。北大法宝是付费服务，需你自行开通与配置；凭证只从**本地环境变量**读取，脚本不会索取或打印 Token。没有法宝时，工作流会降级用其他可访问来源，并如实标注核验状态。

## 许可协议

[CC BY-NC-SA 4.0](LICENSE)：署名 — 非商业性使用 — 相同方式共享。
作者：**杜思敏（AI 歧路花园）**。欢迎学习、使用、改进与再分享，请保留署名。

---

# legal-search-navigator

A **Chinese legal-research workflow** for Skill-capable AI agents (e.g. Claude Code, Codex). It turns legal research into a clear, repeatable process: frame the question, plan the search, iterate keywords, query authoritative sources such as PKULaw (北大法宝) for statutes and cases, then verify against the original texts and produce a **source-traceable** report.

Built for PRC-law research.

## What it does

- Turn a rough fact pattern into searchable legal questions
- Design keywords and iterate queries round by round
- Look up statutes, judicial interpretations, similar cases and authoritative views (PKULaw optional)
- Tag every conclusion with its source and verification status → a traceable report
- Good for: legal & precedent search, finding adjudication rules, checking statutes/cases, studying disputed issues, writing research memos

## Getting started

Drop the whole `legal-search-navigator/` folder into your agent's skills directory (e.g. `~/.claude/skills/`). The agent triggers it by description, or you call it directly; it then follows the steps in `SKILL.md`. For simple lookups just follow the method; for complex or high-stakes research, use the plan/validation scripts for strict traceability.

## Requirements

- Python 3.10+
- PKULaw (北大法宝) MCP / CLI — **optional**, for authoritative verification

## About PKULaw

This repo contains **no token, key or endpoint**. PKULaw is a paid service you configure yourself; credentials are read only from **local environment variables**, and the scripts never ask for or print your token. Without it, the workflow falls back to other accessible sources and records the verification status honestly.

## License

[CC BY-NC-SA 4.0](LICENSE) — Attribution · NonCommercial · ShareAlike.
Author: **杜思敏 (AI 歧路花园)**. Learn from it, use it, improve it and reshare — please keep the attribution.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=SimbaCD/legal-search-navigator&type=Date)](https://star-history.com/#SimbaCD/legal-search-navigator&Date)
