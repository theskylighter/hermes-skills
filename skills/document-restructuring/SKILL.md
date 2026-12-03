---
name: document-restructuring
description: Reorder and merge sections in large markdown docs.
version: 1.0.0
---

# Document Restructuring

Use this skill when a large markdown document needs structural changes: reordering sections, merging duplicate sections, renumbering subsections, moving content between parts, or any edit that changes the document outline rather than its wording.

This skill covers the mechanical workflow. It does NOT cover content authoring — the quality of what you write is a separate concern.

## When to Use

- User asks to reorder sections in a large document
- Two sections overlap and should be merged
- Subsection numbering is inconsistent after a merge or move
- Cross-references break after a structural change
- Any edit affecting the document outline, not just individual paragraphs

## Core Principle

**Outline changes are extraction-and-reassembly, not in-place edits.** Trying to move a 200-line section by cutting and pasting within the file is error-prone. Instead: identify boundaries, extract each part, reassemble in the desired order, fix references, verify.

---

## Procedure

### Step 1: Inventory the Current Structure

Before touching anything, map what exists.

```bash
grep -n "^# \|^## \|^### " document.md
```

Record every header with its line number. This is your source of truth for boundaries and the baseline for verification later.

For each section you plan to move or merge, also note:
- The exact start line (the header) and end line (the line before the next section header, or EOF)
- Any cross-references TO this section (other parts that say "see Part X")
- Any cross-references FROM this section (this section says "see Part Z")

### Step 2: Decide the Target Structure

Write down the desired order explicitly before extracting anything. Example:

```
Old:  A → B → C → D → E → F → G → H
New:  A → C → B → E → D → F → G → H
```

For merges, decide what the merged section will be called and how subsections will be numbered.

### Step 3: Extract Parts

Use a script (Python or similar) rather than manual cut-and-paste. The script should:

1. Read the entire file
2. Split by section boundaries (identified from Step 1)
3. Store each part as a separate string
4. Reassemble in the target order
5. Write the result

**Why a script**: manual editing of multi-hundred-line sections is fragile. A script makes the operation deterministic and reversible.

**Boundary precision**: the start of a part is its header line. The end is the line BEFORE the next part's header, or the last line of the file for the final part.

**Keep every part's original text in a live variable.** Before writing, hold the source strings in variables (`orig = read(path)`, `parts = split(orig)`) so a bad reassembly can be rebuilt without re-reading a file you are about to delete. If the only copy of a section exists in a file you are restructuring, **do not delete that file until the rebuilt output has been verified to contain every original section heading** — a string-surgery bug can destroy content that has no other copy on disk.

### Step 3b: Guard Destructive String Surgery

**The trap**: a rewrite that looks like this is safe only when the anchor is unique:

```python
idx = t.find("## Next Module")
t = t[:idx] + "## Next Module\n\n" + new_text + "\n"   # <-- deletes everything after idx
```

`t.find` returns the FIRST match. If that heading appears once mid-file (a footer written before a later section was appended) and once at the true end, the rewrite silently deletes everything from the first occurrence to EOF — often tens of thousands of characters, including whole modules, with no error.

**Mandatory guard before any such rewrite:**

```python
assert t.count("## Next Module") == 1, "anchor not unique - refusing to rewrite"
```

Use Python's `rfind` for a trailing footer and `find` for a leading block, or better: build the new document from extracted parts (Step 3) rather than truncating a string. If the count is greater than 1, decide which occurrence you mean explicitly and slice to that index.

**Same class of bug, sibling form**: `t = t[:idx] + new + t[idx:]` where `idx` came from `t.find(...)` on a heading that also occurs in a *different* file's copy of the text — the edit lands in the wrong file. Anchor edits to a file you opened in the same statement.

### Step 3c: Splitting on Headings Drops the Title Block

A splitter that breaks at every `^#` heading produces `parts[0]` = the title block (H1 + intro) and `parts[1:]` = the sections. Reassembling from `parts[1]` **silently deletes the document title** — the output then starts mid-document with no heading, and a PDF built from it has no title on page 1.

Always keep `parts[0]`. After any merge, assert:

```python
assert len(re.findall(r'^# .+$', t, flags=re.M)) == 1, "title block lost or duplicated"
```

### Step 3d: Restructuring a Set of Files, Not One Document

When the work spans several files that reference each other (module sets, chapter packs, report series), the audit in Step 5 must cross file boundaries:

- **Filename references** (`see 03_topic.md`) must resolve to a file that still exists after the rename.
- **Numbered-section references** (`` `03` §7 ``) must resolve to a section that still exists in the *target* file — and the number changes when a topic bank is folded into another file, so a bare `§N` that was valid pre-restructure may be wrong post-restructure.
- **Nav/footer lines** (a "Related modules" list) are usually duplicated in several files; regenerate them from one canonical map rather than patching each occurrence, or they drift into listing the same file twice or listing deleted files.

Audit programmatically, not by eye:

```python
# every `NN §M` must resolve in the target module
for m in re.finditer(r'`(\d{2})`\s*§§?\s*(\d+(?:\.\d+)?)', text):
    if m.group(1) in module_sections and m.group(2) not in module_sections[m.group(1)]:
        print("broken:", m.group(0))
```

**Numbering collisions after folding**: merging a topic bank (its own `## 1..N`) into a round module (`## 1..10`) produces two `## 1` headings. Renumber the folded content into the host's sequence, and check for GAPS left by the renumber — a missing `§14` means content was dropped, not renumbered.

### Step 4: Handle Merges

When two sections merge into one:

1. **Add a merge note** at the top of the merged section explaining what was combined and why.
2. **Renumber subsections** to avoid collisions. If both parts had `## I.1` style headers, rename one set to `## E.1` or renumber sequentially.
3. **Deduplicate** any content that appears in both sections. Keep the better version, drop the other.
4. **Preserve section dividers** (`---`) between major groups within the merged section if they aid readability.

### Step 5: Update Cross-References

This is where most restructuring bugs happen. After reassembly:

```bash
grep -n "Part [A-Z0-9]" document.md
grep -n "Section [A-Z0-9]" document.md
```

For every reference found:
- If it points to a section that moved, update it to the new location
- If it points to a section that was merged, update it to point to the merged section
- If it points to a section that no longer exists, find where that content went

**Common reference patterns**: "see Part X", "see Section Y", "in Part X", "from Part Y", "Part X.Y", "Part X, Q N".

### Step 6: Verify

After writing the restructured file, run verification checks:

```bash
# 1. Section order matches target
grep -n "^# PART" document.md

# 2. No duplicate section headers (each should appear once)
grep -c "^# PART [A-Z]" document.md

# 3. File size is reasonable (close to original)
wc -c document.md

# 4. Line count
wc -l document.md
```

If the file size changed by more than a few percent, something was dropped or duplicated — investigate.

**Verify by heading set, not just size.** Compare the set of section headings before and after; a restructure that changes size can still have swapped or lost sections. Assert every original heading is present in the output (modulo intentional renumbering):

```python
missing = set(original_headings) - set(new_headings)
assert not missing, f"dropped: {missing}"
```

**Verify the rendered output, not just the source.** If the documents become PDFs, assert per file: exactly one H1, the expected title string present on page 1, and the expected page count. A source file can pass every text check and still render without its title (see Step 3c).

---

### Pitfalls

**Cross-references break silently.** When you move a section, any "see Part H" that meant the old location is now wrong. Grep for all references after every restructure.

**Numbering collisions after merge.** Merging two sections that both use `## I.1` style headers produces duplicate headers. One set must be renamed before writing.

**patch corrupts LaTeX.** The `patch` tool strips backslashes from LaTeX commands (`\frac`, `\text`, `\boxed`, etc.). For any document containing LaTeX math, use `write_file` (full replacement) instead of `patch`. After any patch on a LaTeX document, read back the changed lines and confirm every backslash survived.
> **User preference:** This user explicitly requires LaTeX delimiters (`$...$` for inline, `$$...$$` for display) and **rejects backtick-wrapped math** (e.g., `` `→` ``, `` `×` ``). All Obsidian notes must use LaTeX delimiters.

**Section boundary off-by-one.** The end of a part is the line BEFORE the next header, not the next header itself.

**Orphaned content between sections.** Horizontal rules (`---`), blank lines, and metadata blocks between sections need to be assigned to one part or the other.

**User preference: consolidated single files.** When consolidating multiple sources (social media posts, articles, chats) into Obsidian, this user prefers **one consolidated note** over multiple separate notes. Merge related content into a single authoritative document with clear section headers and a table of contents.

**Cross-document wiki-links are fragile.** When creating companion documents (e.g., story + defense guide) that cross-reference each other via Obsidian wiki-links (`[[doc.md#section]]`), the links break silently if section anchors change. After any restructure that modifies headers, verify all cross-document links still resolve. Use stable, unique anchors (prefer `#chapter-X` style over auto-generated).

**Companion documents need a "Read the Full Story First" entry point.** When creating a pair of documents (narrative + reference), add a prominent box at the top of the reference document linking to the narrative with a wiki-link: `> **Read the Full Story First:** [[Story_Doc.md]]`. This prevents the user from missing context.

**Cross-link paper mapping tables to story chapters.** In reference documents with paper-to-mechanism tables, add a "Story Reference" column with wiki-links to the relevant story chapters. This lets the reader jump from a mechanism to its narrative explanation instantly.

**When adding new papers to existing documents, update BOTH documents and maintain cross-links.** If a new paper is added to the story, also add it to the reference guide's mapping table with the corresponding story chapter link. Update the vault appendix in both documents.

**Use wiki-links in tables for quick navigation.** In paper-to-mechanism tables, include a "Story Reference" column with wiki-links. This lets the reader jump from a mechanism to its narrative explanation instantly.

**When creating companion documents (story + reference guide), add a "Read the Full Story First" box at the top of the reference document.** This ensures the narrative context is always one click away from the reference material.

**User preference: consolidated single files.** When consolidating multiple sources (social media posts, articles, chats) into Obsidian, this user prefers **one consolidated note** over multiple separate notes. Merge related content into a single authoritative document with clear section headers and a table of contents.

**Cross-document wiki-links are fragile.** When creating companion documents (e.g., story + defense guide) that cross-reference each other via Obsidian wiki-links (`[[doc.md#section]]`), the links break silently if section anchors change. After any restructure that modifies headers, verify all cross-document links still resolve. Use stable, unique anchors (prefer `#chapter-X` style over auto-generated).

**Companion documents need a "Read the Full Story First" entry point.** When creating a pair of documents (narrative + reference), add a prominent box at the top of the reference document linking to the narrative with a wiki-link: `> **Read the Full Story First:** [[Story_Doc.md]]`. This prevents the user from missing context.

**Cross-link paper mapping tables to story chapters.** In reference documents with paper-to-mechanism tables, add a "Story Reference" column with wiki-links to the relevant story chapters. This lets the reader jump from a mechanism to its narrative explanation instantly.

**When adding new papers to existing documents, update BOTH documents and maintain cross-links.** If a new paper is added to the story, also add it to the reference guide's mapping table with the corresponding story chapter link. Update the vault appendix in both documents.

**Use wiki-links in tables for quick navigation.** In paper-to-mechanism tables, include a "Story Reference" column with wiki-links. This lets the reader jump from a mechanism to its narrative explanation instantly.

**When creating companion documents (story + reference guide), add a "Read the Full Story First" box at the top of the reference document.** This ensures the narrative context is always one click away from the reference material.

---

## Scale Guidelines

| Document size | Recommended approach |
|---|---|
| < 500 lines | Targeted patch operations may be fine for simple moves |
| 500–2000 lines | Scripted extraction and reassembly. Always verify after. |
| 2000+ lines | Scripted extraction. Consider extracting to a temp file first, reviewing, then writing. |
| Has LaTeX math | Never use patch. Always write_file. Verify backslashes after any edit. |
| Has cross-references | Step 5 (cross-reference update) is mandatory, not optional. |

---

## Related Skills

- **obsidian** — for vault path resolution and file I/O when the document lives in an Obsidian vault
- **code-document-verification** — when the restructuring is motivated by verifying documentation against code

## Pattern: Multi-Source Context Consolidation

When consolidating scattered context (chat discussions, PDFs, slides, GitHub repos, web articles) into a single authoritative document:

### Step 1: Inventory Sources

List every source with its format and key content:
- Chat logs (Discord, etc.) — decisions, assumptions, research
- Presentation files (PPTX, HTML) — visual structure, key messages
- Web articles / docs — technical details, citations
- GitHub repos — implementation reference
- Local files — templates, configs

### Step 2: Define Target Structure

Create a master outline before extracting. Typical sections:
1. Executive Summary / Assumptions
2. Technical Specifications / Architecture
3. Research Evidence / Literature
4. Implementation Status
5. Options / Decision Points
6. Next Steps

### Step 3: Extract & Map

For each source, extract relevant content and map to target sections. Use `read_file` for local files, `web_extract` for URLs, `terminal` for PPTX/PDF conversion.

**Key principle**: Don't just copy-paste. Synthesize — merge overlapping content, resolve contradictions, preserve citations/attributions.

### Step 4: Write Consolidated Document

Use `write_file` for the full document (not patch). Include:
- Table of Contents with section links
- Source attribution for each major section
- Cross-references between related sections
- Clear "Last updated" timestamp

### Step 5: Verify Completeness

- Every source has at least one traceable contribution
- No placeholder text remains ("[TODO]", "[Insert here]")
- All cross-references resolve
- Document renders correctly in target format (Markdown, PDF, HTML)

### Pitfall: Source Attribution Drift

When merging, it's easy to lose track of which claim came from which source. **Fix**: Add inline source tags (e.g., `[Source: ChatGPT discussion §3]`, `[Source: PPT slide 6]`, `[Source: GitHub repo README]`) during extraction, then clean up to formal citations in final version.

### Extraction Tool Recipes (from session experience)

**PPTX → Text**:
```bash
# pandoc extracts text + structure
pandoc input.pptx -t markdown -o output.md
# or python for more control
python3 -c "
from pptx import Presentation
prs = Presentation('deck.pptx')
for i, slide in enumerate(prs.slides):
    print(f'## Slide {i+1}')
    for shape in slide.shapes:
        if hasattr(shape, 'text'):
            print(shape.text)
"
```

**HTML Deck → Text** (interactive presentations):
```bash
# Extract visible text; JS-rendered decks need browser_exec
python3 -c "
from bs4 import BeautifulSoup
soup = BeautifulSoup(open('deck.html'), 'html.parser')
for slide in soup.select('.slide'):
    print(slide.get_text())
"
```

**GitHub Repo → Implementation Reference**:
```bash
# Key files to extract
read_file("repo/README.md")
read_file("repo/main.py")
read_file("repo/functions/*.py")
# Directory structure
tree repo/
```

**Chat Logs** (Discord export / native-inputs):
```bash
# Each message.txt in native-inputs has metadata + content
# Extract user messages with timestamp
grep -A 5 "\[Shivam\]" native-inputs/*.txt
```

**Web Articles**:
```bash
web_extract(urls=["https://..."])  # Returns markdown content
```

**Instagram Reels / Posts**:
```bash
# 1. Try web_extract first (works for public posts)
web_extract(urls=["https://www.instagram.com/reel/CODE/"])

# 2. For JS-heavy / video content: use browser_exec
# Navigate and extract page text
browser_exec(code="""
new_tab('https://www.instagram.com/reel/CODE/')
wait_for_load()
print(page_info())
""")

# Extract caption via meta tag or body text
browser_exec(code="""
caption = js('''
(() => {
  const meta = document.querySelector('meta[property="og:description"]');
  if (meta) return meta.content;
  return document.body.innerText;
})()
''')
print(caption)
""")

# For video frames: capture screenshots at timestamps
browser_exec(code="""
js("const v = document.querySelector('video'); if (v) { v.currentTime = 15; v.pause(); }")
import time; time.sleep(1)
capture_screenshot()  # then vision_analyze the screenshot
""")

# Note: Instagram often blocks automated access; web_extract may return login wall.
# Fallback: search for the reel content via web_search with quoted caption text.
```

**X/Twitter Posts**:
```bash
# 1. Try web_extract (works for public posts, may hit login wall)
web_extract(urls=["https://x.com/USER/status/ID/"])

# 2. Search for the tweet content via web_search
web_search(query='"exact tweet text" site:x.com')

# 3. For threaded content: extract each tweet URL separately
# Note: X/Twitter heavily blocks automated access; web_extract often returns login page.
# Best approach: search for quoted tweet text + author handle.
```

**Video Content (Instagram Reels, TikTok, YouTube Shorts)**:
```bash
# browser_exec for frame capture + vision_analyze
# 1. Load video page in browser_exec
# 2. Seek to timestamps: js("v.currentTime = SEC; v.pause()")
# 3. capture_screenshot() at each timestamp
# 4. vision_analyze(screenshot_path, question="What text/UI is visible?")
# 5. Aggregate findings across timestamps

# Pitfall: vision models (Moondream, etc.) struggle with small UI text in video frames.
# For detailed text: prefer caption/meta extraction over frame OCR.
```

### Step 3b: Synthesis Rules

1. **Merge overlapping content** — If Source A and Source B both discuss "Context Selection Ablation", combine into one section with dual attribution
2. **Resolve contradictions** — If sources disagree, present both views with citations; don't silently pick one
3. **Preserve "Already Studied" metadata** — Research status flags are high-value signals
4. **Keep decision matrices intact** — Options tables with pros/cons must survive consolidation
5. **Timestamp the output** — Add `*Last updated: YYYY-MM-DD*` header
