# Report Specification

This document defines the structure, styling, and formatting requirements for the reference verification report. Claude should generate the report dynamically using python-docx based on actual verification results, but must follow this spec to ensure consistency across different runs.

## Dependencies

```python
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
```

Install if missing: `pip install python-docx`

## Page Setup

- Margins: 2.5 cm on all sides
- Paper: A4

```python
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
```

## Font Consistency

This is critical. python-docx on Windows will mix fonts for CJK and Latin text if you don't set them explicitly. Every run of text in the document — paragraphs, table cells, headings — must have its fonts set.

For Chinese reports, use a font pairing that covers both scripts cleanly:

```python
def set_run_font(run, size=11):
    """Apply consistent font to a run, covering both Latin and CJK characters."""
    run.font.size = Pt(size)
    run.font.name = "Times New Roman"          # Latin characters
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.makeelement(qn("w:rFonts"), {
        qn("w:eastAsia"): "宋体",              # CJK characters
    })
    rPr.insert(0, rFonts)
```

For English reports, just set `run.font.name = "Times New Roman"` and `run.font.size`.

Apply this function to EVERY run you create — in paragraphs, table cells, and headings. Do not rely on Word's default style inheritance; it breaks with mixed scripts.

For headings, use a larger size (e.g., 16pt for Heading 1, 14pt for Heading 2) and bold. The heading font for Chinese reports should use "黑体" for `eastAsia` instead of "宋体":

```python
def set_heading_font(run, size=16):
    run.font.size = Pt(size)
    run.font.name = "Times New Roman"
    run.font.bold = True
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = rPr.makeelement(qn("w:rFonts"), {
        qn("w:eastAsia"): "黑体",
    })
    rPr.insert(0, rFonts)
```

## Report Structure (mandatory, in this order)

### 1. Title Block

- Report title, Heading 0, centered
  - Chinese: "参考文献核查报告"
  - English: "Reference Verification Report"
- Metadata line: generation date + total reference count, gray small text, centered

### 2. Executive Summary

Heading 1. A summary table showing counts:

| Item | Count |
|------|-------|
| Total references | N |
| ✅ Verified | X |
| ⚠️ Needs Attention | Y |
| ❌ Problem Found | Z |
| ℹ️ Unable to Verify | W |

Followed by a bullet list of key findings (3–5 items), summarizing the most notable issues discovered.

### 3. Detailed Results

Heading 1. One subsection per reference.

#### Per-Reference Structure

**Heading** (Heading 2): `[number] status_label`
- Color the status portion: ✅ green (#228B22), ⚠️ orange (#DAA520), ❌ red (#DC143C), ℹ️ gray (#666666)

**Original citation**: Bold label + the citation text exactly as the user provided it (verbatim, no edits)

**Details table**: Populated dynamically based on what was actually found. Possible fields:

| Field | Description |
|-------|-------------|
| Type | Journal article, preprint, blog, report, webpage, etc. |
| Verification Source | CrossRef API / Web Search / URL Check, etc. |
| Findings | What was confirmed, what's inconsistent |
| DOI Status | DOI and whether it resolves correctly (if applicable) |
| Suggested Correction | The corrected citation text (if issues found) |
| Notes | Any additional context |

Not every reference needs all fields. Adapt to the actual situation:
- A cleanly verified reference might only need Type + Source + Findings
- A problematic reference needs detailed findings + suggested correction
- A blog/webpage reference might need URL accessibility info

### 4. Appendix (optional)

Heading 1. Include only if there's content for these sections:

- **Duplicate References**: List duplicate pairs found
- **Formatting Issues**: If a citation style was checked, summarize all format deviations
- **Journal Indexing**: If the user requested it, list SCI/SSCI/EI status for each journal

Omit sections with no content. Omit the entire appendix if all sections are empty.

## Style Constants

### Table Style

Use `Light Grid Accent 1` (built-in Word style). Fall back to `Table Grid` if unavailable.

### Status Colors (fixed)

```python
STATUS_COLORS = {
    "verified":     RGBColor(0x22, 0x8B, 0x22),  # green
    "attention":    RGBColor(0xDA, 0xA5, 0x20),  # orange
    "problem":      RGBColor(0xDC, 0x14, 0x3C),  # red
    "unverifiable": RGBColor(0x66, 0x66, 0x66),  # gray
}
```

### Status Labels (fixed)

```python
STATUS_TEXT = {
    "verified":     {"zh": "✅ 已验证",   "en": "✅ Verified"},
    "attention":    {"zh": "⚠️ 需关注",   "en": "⚠️ Needs Attention"},
    "problem":      {"zh": "❌ 存在问题", "en": "❌ Problem Found"},
    "unverifiable": {"zh": "ℹ️ 无法验证", "en": "ℹ️ Unable to Verify"},
}
```

### Type Labels (fixed)

```python
TYPE_LABELS = {
    "zh": {
        "journal-article": "期刊论文", "preprint": "预印本",
        "book": "图书", "book-chapter": "图书章节",
        "report": "报告", "blog": "博客文章",
        "webpage": "网页", "working-paper": "工作论文",
        "conference-paper": "会议论文", "dataset": "数据集",
        "thesis": "学位论文", "other": "其他",
    },
    "en": {
        "journal-article": "Journal Article", "preprint": "Preprint",
        "book": "Book", "book-chapter": "Book Chapter",
        "report": "Report", "blog": "Blog Post",
        "webpage": "Webpage", "working-paper": "Working Paper",
        "conference-paper": "Conference Paper", "dataset": "Dataset",
        "thesis": "Thesis/Dissertation", "other": "Other",
    },
}
```

## Page Breaks

- Between the executive summary and detailed results
- Before the appendix (if present)

## General Guidance

- The report should be readable by non-technical users
- Each reference's detail section can vary in length — that's expected, since the amount of information differs
- Do not pad sections with filler content for the sake of uniformity
- Suggested corrections should be specific and actionable — provide the full corrected citation text
- Keep the language consistent throughout — if Chinese, everything is Chinese; if English, everything is English
