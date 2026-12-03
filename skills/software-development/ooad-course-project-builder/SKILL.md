---
name: ooad-course-project-builder
description: "Build a C++ OOAD course project with UML diagrams."
version: 1.0.0
metadata:
  tags: [ooad, cpp, uml, design-patterns, course-project]
---

# OOAD Course Project Builder (C++ + UML + Design Patterns)

## Overview

Build a complete, explainable **OOAD course project** in C++17 that demonstrates named design
patterns against a realistic problem statement, plus the full UML diagram set and the documents a
viva/exam needs. Reference implementation: a Campus Placement Management System showing **Strategy**
(per-company selection algorithm) and **Observer** (notify students of new drives).

**Standing constraints for this user (apply to every build):**

- **Course-project scale, not production scale.** Every class must be explainable out loud in one
  sentence. If a design decision cannot be justified in a viva, it does not belong in the project.
  Do not add layers (repositories, DI containers, async queues) that the problem statement does not
  demand.
- **Deliverables live in the Obsidian vault, never in the home directory.** Course work goes under
  the vault's `College/<sem>/<Course>/` tree; only tooling and caches live in `~`.
- **Diagrams use LaTeX delimiters, never backtick math.** `$...$` inline, `$$...$$` display —
  backtick-wrapped Unicode math (→, ×, ≈, σ, ∞) renders as missing glyphs in Obsidian.
- **Long documents open with an Index / Table of Contents** (any doc over ~5 sections).
- **Explainability beats cleverness.** Prefer the pattern whose intent maps 1:1 onto a sentence in
  the problem statement; a "forced" pattern is a defect the examiner will find.
- **Research the problem statement online first** and ground the design in standard references
  (GoF, Refactoring.Guru, cppreference) before writing code.

## Procedure

### Phase 0 — Preflight (one batch, before writing anything)
- Confirm the toolset: `terminal`, `write_file`, `read_file`, `patch`, `web_search`, `web_extract`.
- Create the project skeleton **inside the vault**, e.g.
  `src/`, `include/`, `diagrams/`, `docs/`, `build/`.
- Batch every read-only check (compiler present, output dir writable, vault path exists) into a
  single command up front — a check issued after the code is written can stall a finished build.
- Install only what the build actually needs, and record the exact command used.

### Phase 1 — Research & plan (produce a written plan first)
1. Ground the two patterns online: intent, canonical structure, when *not* to use them, plus one
   C++ implementation reference each. Save as `PHASE1_RESEARCH.md`.
2. Derive the class list directly from the problem statement's nouns and verbs. Keep it short
   enough that each class is one sentence of explanation.
3. Write the build plan: module list, file tree, phase order. Ship this to the user before coding.

### Phase 2 — Build skeleton
- `CMakeLists.txt`: `CMAKE_CXX_STANDARD 17` + `CMAKE_CXX_STANDARD_REQUIRED ON`,
  `file(GLOB_RECURSE SOURCES "src/*.cpp")`, warning set
  `-Wall -Wextra -Wpedantic -Wconversion -Wshadow`, runtime output to `bin/`.
- Directory layout: `include/<area>/`, `src/<area>/`, `diagrams/`, `docs/`, `build/`.
- Verify the empty skeleton configures and builds before adding logic.

### Phase 3 — Implementation
- One header + one source per class, grouped by area (`core/`, `patterns/`, `portal/`).
- The **Context** class holds the strategy by `std::unique_ptr` and exposes a setter so the strategy
  can be swapped at runtime — that setter *is* the demonstration; make `main` exercise it and print
  the swap.
- The **Subject** owns the observer list and calls `notify()` at the moment the state change
  happens; each observer prints an identifiable line so the run log proves the pattern fired.
- Keep `main.cpp` a readable narrative of the scenario (register → list → apply → select →
  result), each step labelled, so the program doubles as the demo script.

### Phase 4 — Diagrams
- Produce the full set as text sources: class, sequence, activity, use case, state, component,
  deployment. Keep them as source files even if they cannot be rendered locally.
- **Do not lose the diagram set to a renderer problem.** If no renderer is installed, the source
  files are still the deliverable; a rendering attempt that fails is not a reason to delete them.
  Record the exact install command that would fix rendering in the docs instead.
- Mermaid blocks embedded in markdown must keep each statement on its own line.

### Phase 5 — Presentation deck
- Build the deck from the same content as the docs, never from a separate invented narrative.
- Open with problem statement → pattern choice and *why* → class design → run output → trade-offs.
- A slide deck must state the rejected alternatives, because "why this pattern and not the other"
  is the question that decides the viva.

### Phase 6 — PDF
- Generate the PDF from the final markdown with a Unicode-safe converter (DejaVu Sans body,
  DejaVu Sans Mono code, `<meta charset="utf-8">`).
- **Markdown edits invalidate the PDF.** Regenerate in the same turn as the edit; never say a PDF is
  updated without having regenerated it in that turn. Verify the new text is actually present in
  the PDF, not merely that the command exited 0.

### Phase 7 — Vault delivery and audit
- Copy the finished project into the vault course folder, versioned (`_v1`, `_v2` …); never
  overwrite a prior version in place.
- Run the structural audit (duplicate headings, dead cross-references, stale "next section"
  footers, one H1 per file, page count, garbled Unicode) and fix what it reports before sending.
- Attach files with `MEDIA:/absolute/path`; confirm the attachment actually landed rather than
  trusting the send.

### Phase 8 — Exam material from past papers (when supplied)
- OCR the past-paper PDFs/photos, then **exclude papers from other subjects** sharing the folder.
- Split the set into (a) a topic-wise question **dataset** and (b) an **answers** document with
  theory plus diagrams; keep the two files' question numbering in lockstep.
- **Filter by exam type in BOTH files, not just one.** Removing mid-term questions from the answers
  document while leaving them in the dataset silently desynchronises the pair — apply the same
  filter to every derived file.
- Every answer is verified against an authoritative source before it ships.
- **Every answer must include a verification link** (cppreference, GoF, UML 2.5, GRASP/SOLID).
- **Markdown hygiene applies to the answers document:** no empty fenced blocks, every fence tagged,
  balanced fences, no duplicated question numbers, Mermaid notes single-line with no space before colon.

## Markdown / Mermaid pitfalls (these cost real rework)

1. **Literal `\n` inside a Mermaid block breaks rendering.** A two-line note written as
   `note right of A : first\nsecond` parses as an unterminated string. Write each note as a single
   line: `note right of A : first, second`.
2. **Never bulk-replace `\n` across a whole markdown file.** The same escape appears in ASCII
   diagrams (e.g. a diamond-inheritance sketch) where the backslash is intentional; a global
   replace silently corrupts those. Scope the fix to the fenced blocks that need it.
3. **Strip a duplicated leading number from question text.** `### Q5: 55 How does…` renders as
   "55 How does…"; the number belongs in the heading only.
4. **Delete empty fenced blocks rather than leaving them.** ```` ```cpp ```` immediately followed by
   ```` ``` ```` is a broken block that some renderers swallow and others flag.
5. **Every fenced block needs a language tag.** Verify by parsing fences in order (opening fence
   with empty info string = defect), not by counting backticks — a count can be even while
   individual fences are still wrong.
6. **Don't rebuild a corrected file by concatenating regex rewrites.** Repeated
   split/rejoin/rewrite passes silently dropped most of a document's content once. Read the
   previous good version, apply targeted edits, and check the line/character count after every
   pass — a large unexplained drop means the rewrite, not the edit, destroyed content.
7. **Keep the question dataset and the answers document consistent.** Rebuild one from the other
   (or diff them) after any change; a question present in one and absent from the other is the
   failure mode that gets noticed.
8. **Mermaid `note` syntax: single-line, no space before colon.** `note right of X: Text` works
   in all Mermaid versions; `note right of X : Text` (space before colon) fails in Obsidian's
   renderer.
9. **Every answer needs a verification link.** An answer without `**Verification:** [source](url)`
   is incomplete. Verify against cppreference, GoF, UML 2.5, GRASP/SOLID, etc.
10. **No empty fenced blocks.** Delete any ```` ```lang ```` immediately followed by ```` ``` ````.
11. **Balanced fences.** Total backticks must be even; parse line-by-line to verify.

## Verification before declaring done

- Project builds from a clean `build/` and the binary runs, printing the pattern demo.
- Every file claimed as delivered exists at its stated path with a non-trivial size.
- Markdown: balanced fences, no empty fences, every fence tagged, no stray `**`, tables have
  consistent column counts per table.
- PDF regenerated **after** the last markdown edit, with the edited text grep-verified inside it.
- Both the dataset and the answers document contain the same question set (same filters applied).

## Files

- `references/markdown_mermaid_pitfalls.md` — the fenced-block, note, and table failure modes with
  the detection snippet for each.
- `references/exam_dataset_extraction.md` — OCR → topic-wise dataset → answers document pipeline,
  including per-file exam-type filtering and cross-file consistency checks.