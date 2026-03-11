<div align="center">

# ref-check

**AI 驱动的参考文献核查工具**

核查参考文献的真实性、准确性和格式规范 —— 基于 CrossRef API 和联网搜索

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-Skill-blueviolet)](https://docs.anthropic.com/en/docs/claude-code)

**[English](README.md)** | **中文**

</div>

---

## 功能概述

`ref-check` 是一个 Claude Code 技能（skill），用于核查参考文献并生成专业的 Word (.docx) 核查报告。它能发现手动检查容易遗漏的问题——虚构文献、过时的预印本引用、失效的 DOI、作者归属错误和格式不一致等。

### 核心特性

- **双重验证**：先通过 CrossRef API 进行结构化元数据查询，再通过联网搜索二次确认。不会仅凭单一来源下结论。
- **多类型支持**：期刊论文、预印本（arXiv/SSRN/bioRxiv）、图书、会议论文、报告、博客、网页、数据集、学位论文等。
- **AI 虚构检测**：通过多信号交叉验证识别疑似 AI 生成的虚假文献——而非简单的"查不到就判假"。
- **引用格式检查**：支持 APA 7th、GB/T 7714、Vancouver、Nature、IEEE 等格式规范，指出具体偏差（缺少 DOI、作者名格式错误、标点问题等）。
- **中文文献支持**：搜索知网（CNKI）、万方、维普等数据库，核查 CrossRef 未收录的中文文献。
- **结构化 Word 报告**：包含概览汇总、逐条核查结果（带彩色状态标记 ✅⚠️❌ℹ️）、修正建议和可选附录。
- **苏格拉底式交互**：在核查前先了解你的目标期刊、引用格式和报告语言——确保产出完全符合需求。

### 核查流程

```
┌─────────────────┐
│  提取参考文献     │  从 Word、PDF 或文本中解析文献
└────────┬────────┘
         │
┌────────▼────────┐
│  与用户对话       │  报告语言？目标期刊？引用格式？
└────────┬────────┘
         │
┌────────▼────────┐
│  CrossRef API    │  通过 api.crossref.org 进行主要验证
└────────┬────────┘
         │
    ┌────▼────┐
    │ 匹配？   │
    └────┬────┘
    是   │  否 / 部分匹配
    │    │
    │  ┌─▼──────────────┐
    │  │  联网搜索        │  通过网络搜索进行二次验证
    │  └─┬──────────────┘
    │    │
┌───▼────▼────────┐
│  综合判定         │  ✅ 已验证 / ⚠️ 需关注 / ❌ 存在问题 / ℹ️ 无法验证
└────────┬────────┘
         │
┌────────▼────────┐
│  生成报告         │  格式统一的 Word (.docx) 报告
└─────────────────┘
```

## 安装

### 前置要求

- Python 3.8+ 并安装 `python-docx`：
  ```bash
  pip install python-docx
  ```

### Claude Code

**全局安装**（所有项目可用）：

```bash
git clone https://github.com/CingyQ/ref-check.git
cp -r ref-check/ref-check ~/.claude/skills/ref-check
```

**项目级安装**（仅当前项目可用）：

```bash
git clone https://github.com/CingyQ/ref-check.git
cp -r ref-check/ref-check .claude/skills/ref-check
```

复制完成后，重启 Claude Code 或开启新会话即可识别该技能。

### Codex (OpenAI)

克隆仓库并在 `AGENTS.md` 中引用：

```bash
git clone https://github.com/CingyQ/ref-check.git ~/.codex/skills/ref-check
```

在 `AGENTS.md` 中添加：

```markdown
## Skills
- ref-check: ~/.codex/skills/ref-check/ref-check/SKILL.md — 参考文献核查
```

### Antigravity / 其他 AI 编程助手

克隆仓库到你的技能目录：

```bash
git clone https://github.com/CingyQ/ref-check.git /path/to/skills/ref-check
```

将助手的技能配置指向 `ref-check/ref-check/SKILL.md`。

### 手动安装

1. 下载或克隆本仓库
2. 将 `ref-check/` 目录复制到 Claude Code 的技能文件夹：
   - **全局**：`~/.claude/skills/ref-check/`
   - **项目级**：`.claude/skills/ref-check/`

## 使用方式

直接让 Claude 核查你的参考文献：

```
Check the references in my paper.docx
```

```
请帮我核查一下参考文献，我准备投 Nature
```

```
核查一下这篇文档里的参考文献
```

Claude 会：
1. 从文档中提取所有参考文献
2. 询问报告语言、目标期刊和引用格式
3. 通过 CrossRef API + 联网搜索逐条核查
4. 生成 Word 核查报告

## 示例

**输入**：一份准备投稿 APA 格式期刊的手稿，包含 5 条参考文献。

```
1. Vaswani, A., Shazeer, N., Parmar, N., et al. Attention is all you need.
   Advances in Neural Information Processing Systems 30, 5998–6008 (2017).
2. Brown, T. B., Mann, B., Ryder, N., et al. Language models are few-shot learners.
   arXiv preprint arXiv:2005.14165 (2020).
3. Wei, J., Wang, X., Schuurmans, D., et al. Chain-of-thought prompting elicits
   reasoning in large language models. arXiv preprint arXiv:2201.11903 (2022).
4. Zhang, L. & Chen, R. Multi-modal fusion networks for sentiment analysis.
   Journal of Computational Linguistics 45, 112–130 (2023).
5. World Health Organization. Global health estimates 2024.
   https://www.who.int/data/global-health-estimates (2024).
```

**ref-check 发现的问题**：

| # | 参考文献 | 状态 | 发现 |
|---|---------|------|------|
| 1 | Vaswani et al., NeurIPS 2017 | ✅ 已验证 | CrossRef 确认，所有元数据匹配 |
| 2 | Brown et al., arXiv 2020 | ⚠️ 需关注 | 论文已在 NeurIPS 2020 正式发表，应引用会议版本而非预印本 |
| 3 | Wei et al., arXiv 2022 | ⚠️ 需关注 | 论文已在 NeurIPS 2022 正式发表，应引用会议版本 |
| 4 | Zhang & Chen, 2023 | ❌ 存在问题 | CrossRef 和网络搜索均未找到。"Journal of Computational Linguistics" 不存在——真实期刊名为 "Computational Linguistics"（MIT Press 出版）。疑似 AI 虚构文献。 |
| 5 | WHO, 2024 | ✅ 已验证 | URL 可访问，内容与引用匹配 |

**额外发现**：
- 参考文献 1–3 使用的是 Nature/Vancouver 格式，不符合 APA 7th。缺少 DOI、作者格式不正确、年份位置需要调整。
- 报告中为每条文献提供了 APA 7th 格式的修正建议。

**输出**：一份 Word (.docx) 报告，包含概览汇总、逐条核查详情、修正建议和格式分析附录。

## 项目结构

```
ref-check/
├── ref-check/
│   ├── SKILL.md                    # 技能定义主文件
│   ├── scripts/
│   │   └── crossref_lookup.py      # CrossRef API 查询工具
│   └── references/
│       └── report-spec.md          # Word 报告格式规范
├── README.md                       # 英文文档
├── README_zh.md                    # 中文文档
└── LICENSE
```

## 验证原理

### CrossRef API（主要验证）

内置的 `crossref_lookup.py` 脚本查询 [CrossRef](https://www.crossref.org/) —— 最大的 DOI 注册机构，覆盖 1.5 亿+ 学术记录。支持：

- **标题 + 作者搜索**：查找最佳匹配并返回置信度分数
- **DOI 验证**：确认 DOI 可解析且返回正确元数据
- **批量模式**：高效处理多条文献，遵守 API 速率限制

### 联网搜索（二次验证）

当 CrossRef 不够时（非英文文献、博客、报告、网页），技能会通过联网搜索：

- 确认作品在其官方平台上存在
- 检查网页类文献的 URL 可访问性
- 搜索知网、万方、维普等中文数据库

### 保守判定

本技能采用保守策略：
- "查不到" ≠ "虚构"——很多真实文献未被 CrossRef 收录
- 仅在**多个**危险信号同时出现时才标记为疑似 AI 虚构
- 无法验证的文献（内部报告、个人通讯等）如实标注，不强行归类

## 参与贡献

欢迎提 Issue 和 Pull Request。如果你发现某种文献类型处理不当，请附上示例提交 Issue。

## 许可证

[MIT](LICENSE)
