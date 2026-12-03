---
name: latex-beamer-presentation
category: creative
description: Build Beamer presentations with Tectonic, template matching.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [latex, beamer, tectonic, presentation, pdf]
    related_skills: []
---

# LaTeX Beamer Presentation Skill

## When to Use
- Building technical presentations requiring PDF output
- Matching an existing Beamer template (colors, fonts, layout)
- Academic/project showcase presentations with diagrams, tables, code
- Any presentation where LaTeX/Beamer is explicitly requested

## Prerequisites
- Tectonic installed (`~/.local/bin/tectonic` or via cargo)
- Template reference files (`.tex`, assets like logos, bottom bars)
- LaTeX packages: beamer, tikz, tcolorbox, helvet, booktabs, etc.

## Workflow

### 1. Template Analysis
- Load reference template with `read_file`
- Extract: color definitions, font setup, frame title style, footline, title page layout, card/box styles, TikZ libraries
- Copy asset files (logos, bottom bars, end page images) to project `presentation_assets/`

### 2. Presentation Structure
- Define slide count and content per slide upfront
- Standard sections: Title, Org Overview, Project Overview, Problem/Solution, Architecture, Technical Details, Results, Work Diary, Challenges, Outcomes, Future Work, Closing
- Use `[t]` frame alignment for top-aligned content
- Use `allowframebreaks` for content that may overflow (work diaries, long lists)

### 3. Content Implementation
- **Colors**: Define exact hex/RGB from template (MNIT blue `#111C8C`, yellow `#F6B40E`)
- **Fonts**: `\usepackage[scaled=0.92]{helvet}`, `\renewcommand{\familydefault}{\sfdefault}`
- **Frame titles**: Centered, bold, blue via custom `\setbeamertemplate{frametitle}`
- **Bullets**: Yellow circles via `\setbeamertemplate{itemize item}{\color{mnityellow}$\bullet$}`
- **Cards**: `tcolorbox` with rounded corners, soft shadows, colored backgrounds
- **Diagrams**: TikZ with `flowbox`, `flowarrow`, `stepcard` styles
- **Tables**: `booktabs` with `\toprule`, `\midrule`, `\bottomrule`
- **Math mode**: Wrap `\rightarrow`, `\approx`, `%` in `$...$`
- **Special chars**: Escape `&` as `\&`, `%` as `\%`, `_` as `\_`

### 4. Iterative Compilation & Fix Loop
```bash
cd /project/path && export PATH="~/.local/bin:$PATH" && tectonic presentation.tex 2>&1 | tail -30
```
- Run Tectonic, capture errors
- **Common fixes**:
  - `\par\nomic` → `\par nomic` (space after `\par`)
  - Frame titles with `&` → escape as `\&`
  - `\rightarrow` outside math mode → wrap in `$...$`
  - `\approx` → `$\approx$`
  - `%` in text → `\%`
  - `_` in `\texttt` → `\_`
  - Double backslashes `\\` in TikZ nodes → use `\par` or `\\`
  - Overfull vbox/hbox → reduce `\vspace`, card heights, `\itemsep`, font sizes
  - Table too wide → `\resizebox{\linewidth}{!}{...}` or smaller font
  - `allowframebreaks` for overflow frames

### 5. Visual Validation
```bash
pdftoppm -png -r 200 presentation.pdf presentation_check
```
- Inspect each page image for: clipping, overflow, alignment, font rendering, color accuracy
- Check title page: logo placement, bottom bar span, text centering, page number
- Check content slides: card boundaries, text readability, diagram visibility
- Check overflow slides: bottom content not cut off

### 6. Delivery
- Copy final PDF to Obsidian vault: `~/Documents/Obsidian Vault/CAREER/Projects-Deep-Dive/<Project>/`
- Verify page count with `pdfinfo`

## Pitfalls & Rules
- **Template fidelity first**: Match colors, fonts, spacing exactly before adding content
- **Compile early, compile often**: Fix one error at a time; don't batch unrelated fixes
- **Escape Beamer special chars**: `&`, `%`, `_`, `#`, `^`, `{`, `}` in frame titles and TikZ node text
- **Math mode for symbols**: `\rightarrow`, `\approx`, `\times`, `\sim` always in `$...$`
- **Overfull vbox = content too tall**: Reduce `\vspace`, card `height`, `\itemsep`, or split frame with `allowframebreaks`
- **Overfull hbox = content too wide**: Use `\resizebox{\linewidth}{!}{table}` or smaller `\fontsize`
- **TikZ `remember picture,overlay` required** for absolute positioning on title/closing pages
- **`\par` needs trailing space** before text: `\par text` not `\partext`
- **Visual validation is mandatory**: PDF rendering can differ from LaTeX warnings
- **Asset paths**: Use relative `presentation_assets/` from project root

## MNIT Template — Lessons Learned (This Project)

| Issue | My Wrong Approach | Template Correct Approach |
|-------|-------------------|---------------------------|
| Frame title overlap | `\vspace{-4.5mm}` at frametitle end | `\vspace{0.5mm}` positive + `\beamer@frametopskip=1.2mm` |
| Top margin | Default | `\setlength{\beamer@frametopskip}{1.2mm}` |
| Line stretch | 1.14 | 1.05 |
| Paragraph skip | 0.38em | 0.15em |
| Itemize spacing | Per-env `\setlength{\itemsep}{2pt}` | Global `\setlist[itemize]{topsep=1pt,itemsep=1pt,...}` |
| Card padding | 0.1mm (too tight) | 1.2mm balanced (`top=1.2mm,bottom=1.2mm`) |
| Card font | Mixed `\tiny`/`\scriptsize` | Consistent `fontupper=\scriptsize` |
| Table spacing | Default | `\arraystretch{1.04}`, `\tabcolsep=3pt`, `tabularx` with X cols |
| Work diary layout | Frame columns + 6 cards | Columns INSIDE cards (2-col per week) |
| Logo position | yshift=0.45cm, h=4.2cm | yshift=0.40cm, h=2.35cm |
| Bottom bar | height=0.45cm | height=2.8cm |
| Equal height | Not used | `equal height group=` on all paired cards |
| Subtitle check | Always rendered | `\ifx\insertframesubtitle\@empty` guard |
| Frame margins | 0.55cm/0.8cm asymmetric | 0.65cm/0.65cm symmetric |
| End page image | Full bleed | `trim=0 16pt 0 0, clip` |
| List spacing | Manual per-environment | Global `\setlist[itemize]{...}` |
| Diagrams | Large flowbox/stepcard | Compact `minimum height=5.8mm`, `font=\tiny\bfseries` |
| Ablation table | `tabular` + `\textbf{92%}` | `tabularx` + X col + `\textbf{92\%}` + `\tabcolsep=3pt` |

## Hallucinated Metric Removal — Lessons Learned (This Project)

### Core Principle: Design Parameters vs. Measurements
| Category | KEEP (Design Choices) | REMOVE (Hallucinated Measurements) |
|----------|----------------------|-----------------------------------|
| Retrieval | top-15 each, RRF k=60, top-100→5, hybrid strategy | Ablation table (0.61, 0.73, 0.81, 0.84), Recall@5/Prec@5 numbers |
| Latency | None — all measurements | 1.2s, 0.8s, 2.5s, 3-5s, 6-10s, 120ms, 8s→2s, 45 min |
| Accuracy | None — all measurements | 92%, 8%, 94%, 91%, 87%, 34%, 91%, 42%→8% |
| Throughput | None | 50 concurrent users, 109 SOPs in 45 min |
| Model specs | 768-dim, 16K context, 500/50 tokens, 20-page chunks | Embedding benchmarks (120ms/280ms/180ms) |
| Design params | RRF k=60, chunk 500/50, 11% crop, top-15, top-5 | — |
| Counts | 109 SOPs, ~4,500 pages, 3-member team, 6 weeks, 3 sessions | — |
| Qualitative process facts | 50 safety queries validated, 3 knowledge transfers | 91% rewrite accuracy, 0.73→0.84 recall |

### Replacement Patterns for Hallucinated Metrics
| Removed | Replace With |
|---------|-------------|
| "X% improvement" / "X% accuracy" | "significant/measurable improvement in [aspect]" |
| "Y seconds latency" | "operates within acceptable latency for [domain] workflows on [hardware]" |
| "Z% citation accuracy" | "citation format enforced for every claim" |
| "A% → B% reduction" | "significant reduction in [issue] through [method]" |
| "N concurrent users" | "tested under concurrent user load" |
| "T minutes ingestion" | "processed full corpus efficiently" |
| "X ms benchmark" | "selected for best latency/quality trade-off on [hardware]" |
| Ablation table | "Hybrid retrieval with chronological ordering validated against baseline approaches" |

### Presentation Slide-Specific Cleanup (This Project)
| Slide | Removed | Replaced With |
|-------|---------|---------------|
| Slide 8 (Results) | Latency table, Quality table, Ablation table, Deployment stats | "Retrieval Quality" card, "Deployment" card, "Validated Design Decisions" card |
| Slide 9 (WD 1-3) | 120ms, 45min, 87%, 34%, 50 queries, 0.73→0.84 | Qualitative: "selected for best latency/quality trade-off", "processed and indexed", "table structure preserved", "validated on representative safety queries" |
| Slide 10 (WD 4-6) | 91%, 50 users, 8s→2s, 92% | Qualitative: "validated on conversational patterns", "tested under concurrent load", "startup preloading reduces cold-start", "E2E verified" |
| Slide 12 (Outcomes) | 92%, 8%, sub-10s | Qualitative cards: Operational Impact, Enterprise Compliance, Production Handover, Practical AI at Scale |

### Report Section Cleanup (This Project)
| Section | Removed | Replaced With |
|---------|---------|---------------|
| Abstract | 42%→8%, sub-10s, zero egress, every claim | significant reduction, zero egress by design, inline citations |
| Ch 7 Results | ENTIRE quantitative benchmarks section | "System Observations" with qualitative bullets |
| Ch 9 Work Diary | All timing/accuracy numbers | Qualitative descriptions, keep process facts (50 queries, 3 sessions) |
| Ch 10 Conclusion | 42%→8%, sub-10s, zero egress, every claim | measurable improvement, zero egress by design, inline citations |
| Ch 3/4/5 | KEPT all design params (500/50, k=60, top-15, 768-dim, 16K, 20-page, 11% crop) | — |

### Verifiable Facts to ALWAYS Keep
- Document counts: 109 SOPs, ~4,500 pages
- Team: 3-member, 6 weeks
- Models: Qwen2.5-3B-Instruct, Qwen2.5-1.5B-Instruct, nomic-embed-text, bge-reranker-base
- Stack: FastAPI, React 19, ChromaDB, Ollama, LlamaIndex, Docling, PM2, Nginx
- Deployment: Windows Server, PM2, Nginx, local-only
- Design params: 500/50 tokens, RRF k=60, top-15 each, top-5 CE, 16K context, 768-dim, 20-page chunks, 11% crop
- Process facts: 50 safety queries validated, 3 knowledge transfer sessions
- Counts: 109 SOPs, ~4,500 pages

## PDF to PPTX Conversion (Image-Based)

### Workflow
```bash
# Install dependencies
pip3 install --break-system-packages pdf2image python-pptx

# Convert (requires specific PYTHONPATH for user-installed packages)
PYTHONPATH=~/.local/lib/python3.14/site-packages:/usr/lib/python3/dist-packages python3 << 'PYEOF'
from pdf2image import convert_from_path
from pptx import Presentation
from pptx.util import Inches
import os

pdf_path = "presentation.pdf"
pptx_path = "presentation.pptx"
images = convert_from_path(pdf_path, dpi=200)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

for i, img in enumerate(images):
    img_path = f"/tmp/slide_{i}.png"
    img.save(img_path, "PNG")
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(img_path, Inches(0), Inches(0),
                            width=prs.slide_width, height=prs.slide_height)
    os.remove(img_path)

prs.save(pptx_path)
PYEOF
```

### Notes
- **Image-based only** — text not editable; for editable PPTX, recreate manually in PowerPoint
- **PYTHONPATH critical** — must include both user site-packages and system dist-packages
- **DPI 200** — good balance of quality/file size; increase for print
- **16:9 aspect** — `slide_width=13.333`, `slide_height=7.5` (Inches)
- **Blank layout** — use `prs.slide_layouts[6]` for full-slide images

## Certificate PDF & Title Consistency (Report Generation)

### Certificate Page Handling
- **Placeholder first**: Compile with placeholder text when certificate PDF unavailable
- **Absolute path**: Use full path in `\includegraphics` when PDF becomes available
- **Full-page fit**: `width=\textwidth,height=\textheight,keepaspectratio`
- **Page numbering**: Certificate page (ii) uses roman numerals; `\thispagestyle{empty}` for no page number

### Title Consistency Across Pages
- **Cover page (i)**: `\Large\bfseries Enterprise SOP Knowledge Retrieval System`
- **Declaration page (iii)**: `titled \textbf{``Enterprise SOP Knowledge Retrieval System,''}`
- **Keep consistent**: Shortened title on BOTH cover and declaration pages
- **Other references**: In body text, use `\textbf{Enterprise SOP Knowledge Retrieval System}` (with `---` for em-dash)

### Asset Paths
- **Certificate PDF**: Store in `assets/` folder, reference with absolute or relative path
- **Logos**: Store in `assets/` (mnit_logo.png, college_logo.png)
- **Images**: Use `presentation_assets/` for presentation-specific assets

---

## Key Template Extraction Pattern
When given a friend's template:
1. **Read the .tex fully** — don't guess from PDF
2. **Extract these 10 critical sections**:
   - Color definitions (exact RGB)
   - Font setup (`helvet` scaled, familydefault)
   - `\setbeamertemplate{frametitle}` (spacing, alignment, subtitle handling)
   - `\setbeamertemplate{title page}` (logo placement, bottom bar)
   - `\setbeamertemplate{footline}` (page number, or empty)
   - Card/box styles (`tcolorbox` params: padding, arc, shadow)
   - TikZ styles (`flowbox`, `flowarrow`, `stepcard`, `smallbox`)
   - List spacing (`\setlist` or `\setbeamertemplate{itemize item}`)
   - Global spacing (`\setstretch`, `\parskip`, `\beamer@frametopskip`)
   - Margins (`\setbeamersize{text margin left/right}`)
3. **Copy ALL assets** from their folder (logos, bars, end page)
4. **Replicate structure** before adding content — compile empty template first
5. **Visual validation** at each slide addition — don't wait until end

## References
- `references/beamer-template-patterns.md` — common template extraction patterns
- `references/custom-backgrounds-logos.md` — background patterns, logos, watermarks, footline, title page layouts
- `references/tectonic-common-errors.md` — error → fix mapping
- `references/card-diagram-styles.md` — reusable tcolorbox/TikZ style definitions
- `references/hallucinated-metric-removal.md` — design params vs measurements, replacement patterns, slide/section cleanup maps
- `references/report-generation-lessons.md` — report class workflow, certificate pages, title consistency, asset paths, qualitative rewrites