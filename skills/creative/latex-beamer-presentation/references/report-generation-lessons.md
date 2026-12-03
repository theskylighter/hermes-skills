# Report Generation Lessons (LaTeX `report` Class)

## When to Use
- Building internship/seminar reports, thesis documents, technical reports using LaTeX `report` or `book` class
- When a project has both a presentation (beamer) AND a written report
- Need certificate pages, declarations, confidentiality notices, abstracts, TOC, chapters

## Document Structure (MNIT/Indian College Standard)
```latex
\documentclass[12pt,a4paper]{report}
% ... packages ...
\begin{document}

% Page 1: Cover Page (titlepage environment)
\begin{titlepage} ... \end{titlepage}

% Page 2: Certificate (full-page PDF insert)
\clearpage
\thispagestyle{empty}
\begin{center}
\includegraphics[width=\textwidth,height=\textheight,keepaspectratio]{assets/certificate.pdf}
\end{center}

% Roman page numbering for front matter
\pagenumbering{roman}

% Declaration, Acknowledgement, Confidentiality, Abstract
\chapter*{Declaration} ...
\chapter*{Acknowledgement} ...
\chapter*{Confidentiality and Privacy Notice} ...
\chapter*{Abstract} ...

% Table of Contents
\clearpage
\setcounter{tocdepth}{1}
\begingroup\singlespacing\setlength{\parskip}{2pt}\tableofcontents\endgroup

% Arabic page numbering for main content
\clearpage\pagenumbering{arabic}

% Chapters
\chapter{Introduction} ...
\chapter{System Architecture} ...
... etc ...

% References
\clearpage\begingroup\footnotesize\let\clearpage\relax
\begin{multicols}{2}\begin{thebibliography}{99}...
\end{document}
```

## Certificate Page Insertion
```latex
% Full-page PDF, no page number
\clearpage
\thispagestyle{empty}
\begin{center}
\includegraphics[width=\textwidth,height=\textheight,keepaspectratio]{assets/certificate.pdf}
\end{center}
```
- Use `\thispagestyle{empty}` to suppress page number
- `keepaspectratio` prevents distortion
- Place in `assets/` folder with relative path
- If certificate PDF missing: use placeholder text, replace when available

## Title Consistency Across Pages
**Critical**: Same shortened title must appear on:
1. Cover page (titlepage)
2. Declaration page
3. Abstract (optional)

**Pattern**: Define title once as a macro, reuse everywhere:
```latex
\newcommand{\projecttitle}{Enterprise SOP Knowledge Retrieval System}
% Then use:\projecttitle everywhere
```
If not using macro: exact string match required for replacements.

## Asset Path Handling
- **Reports**: `assets/` folder at project root, use `assets/filename.pdf`
- **Presentations**: `presentation_assets/` folder, use `presentation_assets/filename.png`
- Keep separate folders to avoid confusion
- Copy all assets before compilation

## Common Report Compilation Issues
| Issue | Fix |
|-------|-----|
| Certificate PDF not found | Copy to `assets/`, use relative path `assets/cert.pdf` |
| `@page.1 already defined` | Harmless warning from `\pagenumbering` reset |
| Overfull hbox in tables | Use `tabularx` with X columns, `\tabcolsep=3pt` |
| Underfull hbox badness 10000 | `\singlespacing` in TOC, adjust `\parskip` |
| Certificate PDF path with spaces | Avoid spaces in filename, use simple names |

## Iterative String Replacement in LaTeX Source
When fixing titles across multiple pages:
1. **Read exact string** from file first: `content.find('exact string')`
2. **Print repr()** to see escaped characters: `repr(exact_string)`
3. **Replace exact match** using the captured string
4. **Verify** with grep after replacement

**Common pitfall**: `\\` in source becomes `\` in Python string — use raw strings or double-escape.

## Page Numbering Scheme
```latex
% Cover + Certificate: no numbers
\pagenumbering{roman}  % Declaration, Ack, Confidentiality, Abstract, TOC
% i, ii, iii...
\clearpage\pagenumbering{arabic}  % Chapter 1 onwards
% 1, 2, 3...
```

## Confidentiality Notice Template
```latex
\chapter*{Confidentiality and Privacy Notice}
\addcontentsline{toc}{chapter}{Confidentiality and Privacy Notice}
This report documents work during internship at [Company], [Location], [Dates].

In strict compliance with [Company] security governance:
\begin{itemize}
  \item Proprietary names/endpoints sanitized
  \item Source code listings omitted
  \item Operational data sanitized/synthetic
  \item Focus on architectural methodologies
\end{itemize}
```

## Abstract Rewrite for Hallucinated Metric Removal
**Before**: "Key outcomes include: reduction of missing prerequisite steps from 42% to 8%; sub-10-second end-to-end latency on CPU; zero external data egress; and inline citations for every factual claim."

**After**: "Key outcomes include: significant reduction in missing prerequisite steps through chronological context ordering; zero external data egress by design; and inline citations for every factual claim."

## Work Diary — Qualitative vs Quantitative
| Keep (Process Facts) | Remove (Hallucinated Measurements) |
|----------------------|-----------------------------------|
| Week 1: Env setup, LlamaIndex vs LangChain eval | 120ms/280ms/180ms embedding bench |
| Week 2: 20-page chunks, watermark removal, Docling | 45 min, 87% table extraction, 34% noise |
| Week 3: Vector+BM25, RRF k=60, CE, ChronoNodeSorter | 50 queries, 0.73→0.84 recall |
| Week 4: Regex detector, Qwen2.5-1.5B, CITATION_QA_TMPL | 91% rewrite accuracy |
| Week 5: FastAPI endpoints, SSE, load test | 50 concurrent users, 8s→2s cold start |
| Week 6: React 19, E2E, PM2+Nginx, 3 KT sessions | 92% completeness |

## Verifiable Facts to ALWAYS Keep in Reports
- Document counts: 109 SOPs, ~4,500 pages
- Team: 3-member, 6 weeks
- Models: exact names (Qwen2.5-3B-Instruct, etc.)
- Stack: exact names (FastAPI, React 19, ChromaDB, Ollama, etc.)
- Deployment: Windows Server, PM2, Nginx, local-only
- Design params: 500/50 tokens, RRF k=60, top-15 each, top-5 CE, 16K context, 768-dim, 20-page chunks, 11% crop
- Process facts: 50 safety queries validated, 3 knowledge transfer sessions

## Compilation Workflow
```bash
cd /project/path && export PATH="~/.local/bin:$PATH" && tectonic report.tex 2>&1 | tail -20
```
- Run Tectonic, check warnings
- Visual validation: `pdftoppm -png -r 150 report.pdf check`
- Check page count: `pdfinfo report.pdf | grep Pages`
- Copy to vault: `cp report.pdf ~/Documents/Obsidian Vault/CAREER/Projects-Deep-Dive/<Project>/`

## References
- `references/hallucinated-metric-removal.md` — design params vs measurements
- `references/beamer-template-patterns.md` — template extraction (shared principles)
- `references/tectonic-common-errors.md` — error → fix mapping