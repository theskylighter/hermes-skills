---
name: academic-course-material-collection
description: "Download NPTEL/GitHub course materials for offline study."
author: Hermes Agent
license: MIT
version: "1.0.0"
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Academic, NPTEL, Course-Materials, Lectures, GitHub, University, Offline-Study]
    category: research
    related_skills: [obsidian, multi-source-research, github]
---

# Academic Course Material Collection

Use when gathering complete course materials (lecture slides, assignments, notes, syllabi) from official university sources for offline study or Obsidian vault integration.

## When to Use

- Collecting NPTEL course lectures, slides, and syllabi
- Downloading GitHub repositories with course notes and assignments
- Fetching advanced course materials from university lab pages (IIT, IIIT, etc.)
- Building a local study archive for a specific course
- Populating Obsidian vault with structured academic resources

Skip when: just need a quick fact check or paper summary — use `grounded-citations` or `arxiv` instead.

## Prerequisites

- `terminal` access for `curl`, `git`, `tar`, `unzip`
- Target directory exists (Obsidian vault path or study folder)
- Network access to: NPTEL mirrors (kcl.digimat.in, elearn.psgcas.ac.in, archive.nptel.ac.in), GitHub, university GitHub Pages

## Procedure

**① Identify the course and its official sources.**
Search for: NPTEL course code (e.g., `106102576`), professor name + university, course title + "NPTEL" or "GitHub notes".

**② Download NPTEL lecture slides from official mirrors.**
```bash
# Primary mirrors (both host the same PDFs)
# kcl.digimat.in/nptel/courses/video/<course_code>/lec<N>.pdf
# elearn.psgcas.ac.in/nptel/courses/video/<course_code>/lec<N>.pdf
# Syllabus: archive.nptel.ac.in/content/syllabus_pdf/<course_code>.pdf

for i in {1..28}; do
  curl -s -o "lec${i}.pdf" "http://kcl.digimat.in/nptel/courses/video/106102576/lec${i}.pdf"
done
```
Mirror fallback: if kcl.digimat.in fails, retry with elearn.psgcas.ac.in.

**③ Clone GitHub repositories with course notes.**
Prefer shallow clones to save time/bandwidth:
```bash
git clone --depth=1 https://github.com/<owner>/<repo>.git
```
If `git clone` fails (network/RPC issues), use tarball fallback:
```bash
curl -s -L "https://github.com/<owner>/<repo>/archive/refs/heads/main.tar.gz" |
  tar -xz -C <target_dir> --strip-components=1
```
Known reliable NPTEL LLM repos:
- `me-anurag/NPTEL-Introduction-to-Large-Language-Models-LLM` (week-wise READMEs)
- `Shivammittal13ai/Introduction-to-Large-Language-Models_NPTEL-2026` (assignments + lecture notes)
- `AI-BharatVeda/Large-Language-Models-LLMs-NPTEL-` (compiled notes PDF)
- `lcs2-iitd/ELL881-AIL821-2401` (advanced IIT Delhi course)

**④ Download advanced course materials from university lab pages.**
Many IIT labs host materials on GitHub Pages:
```bash
# Example: IIT Delhi LCS2 advanced LLM course
for i in {1..40}; do
  curl -s -o "presentation_${i}.pdf" "https://lcs2-iitd.github.io/ELL881-AIL821-2401/static_files/presentations/${i}.pdf"
done
```

**⑤ Extract archives from GitHub repos.**
Repos often bundle assignments/notes as `.zip`:
```bash
unzip -o "assignments.zip" -d assignments/
unzip -o "lecture-notes.zip" -d lecture-notes/
```

**⑥ Handle Scribd and similar paywalled sites.**
- Scribd renders pages as lazy-loaded SVGs (1,139+ pages) — scraping is impractical
- Content mirrors NPTEL/GitHub sources; prefer official sources instead
- If Scribd access needed: manual download via browser with account only

**⑦ Organize into target directory structure.**
```
<course_folder>/
├── NPTEL_Lectures/          # Official NPTEL slides (lec1.pdf – lecN.pdf)
├── IIT_Delhi_Advanced/      # Advanced course presentations
├── GitHub_Notes/
│   ├── me-anurag/           # Week-wise topic summaries
│   ├── Shivammittal13ai/    # Assignments + lecture notes (PDF + .ipynb)
│   ├── AI-BharatVeda/       # Compiled notes PDF
│   └── lcs2-iitd/           # Advanced course repo (if cloned)
├── Scribd_Notes/            # Metadata/summaries only (markdown)
├── ALL_RESOURCES/           # Consolidated symlink or merged copy
└── LLM_Course/              # Compiled markdown chapters (see compilation-planning.md)
```

**⑧ Verify downloads.**
```bash
find <target_dir> -type f -name '*.pdf' | wc -l
du -sh <target_dir>
```
Expect: NPTEL ~28 PDFs, Advanced course ~40 PDFs, GitHub notes ~36 PDFs + .ipynb files.

---

## Compilation Rules (Always-On)

When turning collected materials into a markdown course, these rules apply to EVERY compilation:

1. **Create VOICE_GUIDE.md FIRST** — before any chapter. Capture professor's signature phrases, analogies, tone, and callout rules.

2. **Compiler's Note at chapter start** — document every source mismatch:
   ```markdown
   > [!compiler] Where this chapter sits, and what the sources really are
   > **(1) The brief's numbering does not match the repo.** NPTEL lec10 is CNN/RNN, **lec13 is decoding strategies**, lec28 is KG translation/rotation models. **No NPTEL lecture covers RAG, tool use or agents.** IIT-D "9" is Tokenization. Lec_29/30/31 are PEFT, quantization and the residual stream; **Lec_28 is a KG deck, not RAG.** EndSem Q0(b) is WordPiece and **Q2 is alignment**; the only relevant exam item is **Q0(e)** (TALMs). **(2) What exists:** the retrieval and agent lectures (IIT-D 16.1, 16.2, 18.1-18.3) are in the repo only as **reading lists** (`_lectures/161.md` ... `183.md`), with no slides or scribes. **(3) Consequence:** §2.7 (KGs) is the only part with real transcripts and slides. **§2.2-2.6 are `[!compiler]` only** (voice guide rule 4), written from the reading lists and my knowledge of the papers; the papers were not re-opened. Paper facts are marked "(from the paper)". **(4) RAGAs** appears in no source: it is mine. **(5)** Slides Lec_33-35 (factorization, hierarchies, temporal KGs) were skimmed, not summarized in depth. Backward links: Ch09 (instruction tuning, prompting), Ch10 (LoRA-style adaptation). Forward: Ch13 (grounding against hallucination), Ch14 (reasoning, ReAct-style loops).
   ```

3. **Map every EndSem/MidSem question to its chapter section** before writing. Table at chapter end:
   | Exam Question | Chapter Section | Status |
   |---------------|-----------------|--------|
   | EndSem Q0(a) ALiBi | §2.2 Long Context | Worked |
   | EndSem Q0(c) RoPE | §2.2 Long Context | Worked |
   | EndSem Q3 KnowledgeEditor | §2.3 Model Editing | Worked |
   | EndSem Q5 Interpretability | §2.5 Interpretability | Worked |
   | MidSem Q4(d) PEFT params | Ch10 §2.4 LoRA | Worked |
   | MidSem Q7 PPO vs DPO | Ch09 §2.7–2.8 | Worked |

4. **Single markdown file per chapter** — embed pseudo-code in `[!code]` callouts; NO separate `.py` files in `code/`.

5. **Arithmetic verification before finalizing** — run scratch script for every numerical claim (cache sizes, parameter counts, quantization overhead, position mappings). Log in `COMPILATION_LOG.md`.

6. **Source role hierarchy locked before writing**: Slides → Scribe Notes → Transcripts → Advanced Course. Every conflict logged in `COMPILATION_LOG.md`.

7. **Callout honesty**: `[!lecture]` = transcript only; `[!slides]` = slides only; `[!scribe]` = genuine scribe notes only; `[!compiler]` = everything else (corrections, bridges, gaps, paper facts from memory). Corrections NEVER silently enter `[!lecture]`.

8. **Recap chapters for low-weight parts** — Parts I/II condensed to ~150–200 lines; focus on exam formulas, professor emphasis, critical corrections.

9. **Exam mapping table at chapter end** — flags questions with no answer key in repo.

10. **Update COMPILATION_LOG.md** after every chapter: source mismatches, arithmetic verified, judgements made.

11. **Use tmux for Claude Code** — interactive sessions require tmux for reliable orchestration:
    ```bash
    tmux new-session -d -s llm-compile -x 160 -y 50
    tmux send-keys -t llm-compile 'cd /path/to/ALL_RESOURCES && claude' Enter
    sleep 5; tmux send-keys -t llm-compile Down && sleep 0.3 && tmux send-keys -t llm-compile Enter
    tmux send-keys -t llm-compile 'Build Chapter X...' Enter
    tmux capture-pane -t llm-compile -p -S -200  # monitor
    ```

12. **Obsidian vault path** — always `~/Documents/Obsidian Vault/...` NOT `~/...` (not synced).

---

## Pitfalls

- **NPTEL mirror inconsistency.** kcl.digimat.in and elearn.psgcas.ac.in may have different lecture counts. Always check both; the syllabus PDF (archive.nptel.ac.in) lists expected lecture count.
- **GitHub RPC failures on large repos.** `git clone` often fails with "RPC failed; curl 92 HTTP/2 stream reset" on repos >50MB. Use tarball fallback (`curl -L .../archive/refs/heads/main.tar.gz | tar -xz`) which is more resilient.
- **Shallow clone misses history but saves 90% time.** For course notes, history is irrelevant — always use `--depth=1`.
- **Scribd is not scrapable.** The viewer loads 65 SVG pages at a time, 1,139 total. Browser automation cannot practically capture all. Content mirrors NPTEL/GitHub sources — skip Scribd, use official sources.
- **Do not attempt automated Scribd scraping** — the SVG viewer loads pages on scroll, total pages exceed practical capture limits
- **University GitHub Pages use predictable URLs.** Pattern: `https://<lab>.github.io/<course>/static_files/presentations/<N>.pdf`. Enumerate 1..N until 404.
- **Obsidian vault path on NTFS mount.** Use `~/Documents/Obsidian Vault/...` not `~/...` — the latter is not synced to the vault.
- **File count vs size mismatch.** Many small markdown files vs few large PDFs — use `du -sh` for true size, `find | wc -l` for count.
- **NPTEL transcripts vs slide decks are different formats.** Transcripts (from kcl.digimat.in) contain spoken explanations with "Refer Slide Time" markers; slide decks (from GitHub) contain visual structure, equations, diagrams. They are complementary — merge both per lecture.
- **GitHub repos may have missing lectures.** Shivammittal13ai notes miss Lec_5; Lec_6, 17, 20 are .ipynb not PDF. Always audit manifest before planning compilation.
- **NPTEL "Week N" ≠ Lecture N.** The 12-week course has 28 lectures; Week 6 (Transformers) maps to Lectures 15–17, not lecture 6. Build alignment table from actual title pages, not week numbers.
- **Advanced course materials extend beyond NPTEL syllabus.** lcs2-iitd/ELL881-AIL821 has 40 presentations covering MoE, KV-cache, RAG, model editing, self-evolving LLMs, interpretability — use for "Going Deeper" sections, not core chapters.
- **Assignments/exams in GitHub repos are bundled as .zip.** Must unzip after clone/tarball extraction to access PDF/PNG files.
- **User prefers pseudo-code over runnable implementations.** When compiling code sections, use algorithmic pseudo-code with comments explaining key operations — skip runnable PyTorch/NumPy unless explicitly requested.
- **Create VOICE_GUIDE.md before any chapter.** Capture professor's signature phrases, analogies, tone, and callout rules. Chapter 6 (Transformers) is the recommended pilot — most central, has all source types.
- **Single markdown file per chapter.** Embed pseudo-code directly in `[!code]` callouts; do not create separate `.py` files in `code/` directory.
- **Recap chapters for low-weight parts.** Parts I/II (Foundations, Neural Foundations) can be condensed to ~150–200 lines each — focus on exam-relevant formulas, professor's emphasis, and common pitfalls.
- **Use tmux for long-running Claude Code sessions.** Interactive mode requires tmux for reliable orchestration; send-keys for input, capture-pane for monitoring progress.

## Verification Checklist

- [ ] NPTEL lecture count matches syllabus (usually 28 for 12-week LLM course)
- [ ] All GitHub repos cloned/extracted without errors
- [ ] Advanced course presentations downloaded (check 1..40)
- [ ] Assignments unzipped and readable (PDF/PNG)
- [ ] Lecture notes include both PDF and .ipynb where available
- [ ] Total size ~200-300MB for full LLM course collection
- [ ] Folder structure matches Obsidian vault conventions

## Related Skills

- `obsidian` — for vault structure, note creation, and linking
- `multi-source-research` — for verifying course content across sources
- `github` — for repo operations beyond cloning
- `arxiv` — for supplementing with research papers referenced in course
