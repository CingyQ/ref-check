<div align="center">

# ref-check

**AI-powered bibliographic reference verification skill**

Verify the authenticity, accuracy, and formatting of your references — powered by CrossRef API and web search.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-Skill-blueviolet)](https://docs.anthropic.com/en/docs/claude-code)

**[English](#english)** | **[中文](#中文)**

</div>

---

<a id="english"></a>

## What it does

`ref-check` is a Claude Code skill that verifies bibliographic references against authoritative sources and generates a professional Word (.docx) verification report. It catches real problems that manual checking would miss — fabricated citations, outdated preprints, broken DOIs, author attribution errors, and formatting inconsistencies.

### Key Features

- **Dual-layer verification**: CrossRef API for structured metadata lookup, then web search for secondary confirmation. No reference is judged on a single source alone.
- **Multi-type support**: Journal articles, preprints (arXiv/SSRN/bioRxiv), books, conference papers, reports, blog posts, webpages, datasets, theses, and more.
- **AI fabrication detection**: Identifies suspected AI-generated fake references by cross-referencing multiple signals — not just "can't find it."
- **Citation style checking**: APA 7th, GB/T 7714, Vancouver, Nature, IEEE, and more. Detects specific deviations (missing DOI, wrong author format, punctuation errors).
- **Chinese reference support**: Searches CNKI, Wanfang, and VIP databases for Chinese-language (中文) references that aren't indexed in CrossRef.
- **Structured Word report**: Executive summary with status counts, per-reference details with color-coded status markers (✅⚠️❌ℹ️), suggested corrections, and optional appendices.
- **Socratic workflow**: Asks about your target journal, preferred citation style, and report language before starting — so you get exactly the report you need.

### Verification Workflow

```
┌─────────────────┐
│  Extract refs    │  Parse references from Word, PDF, or text
└────────┬────────┘
         │
┌────────▼────────┐
│  Ask the user    │  Report language? Target journal? Citation style?
└────────┬────────┘
         │
┌────────▼────────┐
│  CrossRef API    │  Primary verification via api.crossref.org
└────────┬────────┘
         │
    ┌────▼────┐
    │ Match?  │
    └────┬────┘
    Yes  │  No / Partial
    │    │
    │  ┌─▼──────────────┐
    │  │  Web search     │  Secondary verification via online search
    │  └─┬──────────────┘
    │    │
┌───▼────▼────────┐
│  Final verdict   │  ✅ Verified / ⚠️ Attention / ❌ Problem / ℹ️ Unverifiable
└────────┬────────┘
         │
┌────────▼────────┐
│  Generate report │  Word (.docx) with consistent formatting
└─────────────────┘
```

## Installation

### Prerequisites

- Python 3.8+ with `python-docx` installed:
  ```bash
  pip install python-docx
  ```

### Claude Code

**Global install** (available in all projects):

```bash
git clone https://github.com/CingyQ/ref-check.git
cp -r ref-check/ref-check ~/.claude/skills/ref-check
```

**Project-level install** (only for the current project):

```bash
git clone https://github.com/CingyQ/ref-check.git
cp -r ref-check/ref-check .claude/skills/ref-check
```

After copying, restart Claude Code or start a new session for the skill to be detected.

### Codex (OpenAI)

Clone the repository and reference the skill in your `AGENTS.md`:

```bash
git clone https://github.com/CingyQ/ref-check.git ~/.codex/skills/ref-check
```

Then add to your `AGENTS.md`:

```markdown
## Skills
- ref-check: ~/.codex/skills/ref-check/ref-check/SKILL.md — Verify bibliographic references
```

### Antigravity / Other AI Coding Assistants

Clone the repository to your preferred skills directory:

```bash
git clone https://github.com/CingyQ/ref-check.git /path/to/skills/ref-check
```

Point your assistant's skill configuration to `ref-check/ref-check/SKILL.md`.

### Manual Installation

1. Download or clone this repository
2. Copy the `ref-check/` directory into your Claude Code skills folder:
   - **Global**: `~/.claude/skills/ref-check/`
   - **Project**: `.claude/skills/ref-check/`

## Usage

Simply ask Claude to check your references:

```
Check the references in my paper.docx
```

```
Please verify my bibliography — I'm submitting to Nature.
```

```
核查一下这篇文档里的参考文献
```

Claude will:
1. Extract all references from your document
2. Ask you about report language, target journal, and citation style
3. Verify each reference via CrossRef API + web search
4. Generate a Word report with findings

## Example

**Input**: A document with 10 references including journal articles, blog posts, preprints, and institutional reports.

**What ref-check found**:

| # | Reference | Status | Finding |
|---|-----------|--------|---------|
| 1 | Brynjolfsson et al., QJE 2025 | ✅ Verified | CrossRef confirmed, all metadata matches |
| 5 | Pichai et al., Google Blog 2025 | ⚠️ Attention | Blog metadata credits only Pichai as author, not three co-authors |
| 7 | Zhao et al., arXiv 2024 | ⚠️ Attention | Paper was published at ICLR 2024 — should cite the conference version, not the preprint |
| 8 | Steinberger, OpenClaw 2026 | ⚠️ Attention | Project first released Nov 2025 under a different name; year may be inaccurate |

**Output**: A structured Word report with executive summary, per-reference verification details, suggested corrections, and formatting analysis.

## Project Structure

```
ref-check/
├── ref-check/
│   ├── SKILL.md                    # Main skill definition
│   ├── scripts/
│   │   └── crossref_lookup.py      # CrossRef API query tool
│   └── references/
│       └── report-spec.md          # Word report formatting specification
├── README.md
└── LICENSE
```

## How Verification Works

### CrossRef API (Primary)

The bundled `crossref_lookup.py` script queries [CrossRef](https://www.crossref.org/) — the largest DOI registration agency, covering 150M+ scholarly records. It supports:

- **Title + author search**: Finds the best match and returns a confidence score
- **DOI validation**: Confirms a DOI resolves and returns correct metadata
- **Batch mode**: Processes multiple references efficiently with polite rate limiting

### Web Search (Secondary)

When CrossRef is insufficient (non-English works, blogs, reports, webpages), the skill falls back to web search to:

- Confirm the work exists on its official platform
- Check URL accessibility for web-based references
- Search Chinese databases (CNKI, Wanfang, VIP) for Chinese-language references

### Conservative Judgment

The skill is deliberately conservative:
- "Not found" ≠ "fabricated" — many real works aren't in CrossRef
- AI fabrication is only flagged when **multiple** red flags co-occur
- Unverifiable references (internal reports, personal communications) are labeled honestly, not forced into pass/fail

## Contributing

Issues and pull requests are welcome. If you find a reference type that isn't handled well, please open an issue with an example.

## License

[MIT](LICENSE)

---

<a id="中文"></a>

<div align="center">

# ref-check

**AI 驱动的参考文献核查工具**

核查参考文献的真实性、准确性和格式规范 —— 基于 CrossRef API 和联网搜索

</div>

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

**输入**：一份包含 10 条参考文献的文档，包括期刊论文、博客文章、预印本和机构报告。

**ref-check 发现的问题**：

| # | 参考文献 | 状态 | 发现 |
|---|---------|------|------|
| 1 | Brynjolfsson et al., QJE 2025 | ✅ 已验证 | CrossRef 确认，所有元数据匹配 |
| 5 | Pichai et al., Google Blog 2025 | ⚠️ 需关注 | 博客元数据仅显示 Pichai 为作者，非三位共同作者 |
| 7 | Zhao et al., arXiv 2024 | ⚠️ 需关注 | 论文已在 ICLR 2024 正式发表，应引用会议版本而非预印本 |
| 8 | Steinberger, OpenClaw 2026 | ⚠️ 需关注 | 项目于 2025 年 11 月以其他名称首次发布，年份可能不准确 |

**输出**：结构化的 Word 报告，包含概览汇总、逐条核查详情、修正建议和格式分析。

## 项目结构

```
ref-check/
├── ref-check/
│   ├── SKILL.md                    # 技能定义主文件
│   ├── scripts/
│   │   └── crossref_lookup.py      # CrossRef API 查询工具
│   └── references/
│       └── report-spec.md          # Word 报告格式规范
├── README.md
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
