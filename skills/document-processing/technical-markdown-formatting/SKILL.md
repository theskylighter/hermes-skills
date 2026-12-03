---
name: technical-markdown-formatting
category: document-processing
description: Fix markdown, Mermaid, code blocks, tables in tech docs.
version: 1.0.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags:
      - markdown
      - mermaid
      - code-formatting
      - document-processing
    related_skills: []
---

# Technical Markdown Formatting Skill

## When to Use
Technical markdown with Mermaid diagrams, code blocks, or tables needing syntax validation and fixing.

## Procedure

### 1. Initial Audit
- Count backticks: `content.count('```')` — must be even
- Find code blocks without language: scan for ``` followed by newline
- Find empty code blocks: ` ```lang
``` `
- Find unclosed Mermaid blocks: ```mermaid without matching ```
- Find malformed tables: check pipe counts per table group
- Find single-line Mermaid notes: `note right of X : text` (invalid)
- Find `useCaseDiagram` (unsupported in Mermaid)
- Find `(alt)` in state diagrams (non-standard)

### 2. Fix Code Blocks
```python
content = re.sub(r'```(\w*)\n\s*```', '', content)
lines = content.split('\n')
for i, line in enumerate(lines):
    if line.strip().startswith('```'):
        lang = line.strip()[3:].strip()
        if not lang:
            next_line = lines[i+1] if i+1 < len(lines) else ''
            if any(kw in next_line for kw in ['class', 'int', 'void', 'std::', '#include']):
                lang = 'cpp'
            elif 'vptr' in next_line or 'Memory Layout' in next_line:
                lang = 'text'
            else:
                lang = 'cpp'
            lines[i] = f'```{lang}'
```

### 3. Fix Mermaid Diagrams
- **Single-line notes**: `note right of X : text` → `note right of X: text`
- **Multi-line notes**: `note right of X` + content + `end note`
- **Unclosed blocks**: Every ```mermaid must have closing ``` before next section
- **useCaseDiagram** → `classDiagram` (unsupported)
- **(alt) in stateDiagram** → Remove; use separate transitions

### 4. Fix Notes
- Ensure every `note right of` / `note left of` has matching `end note`
- Add `end note` before next section header (###), horizontal rule (---), or code block

### 5. Fix Tables
- Group consecutive table rows
- Verify consistent pipe count within each group (3, 4, or 5 pipes)
- Remove rows with only 1 pipe (malformed)

### 6. Balance Backticks
- If odd count: remove last unmatched opening ```
- Verify: `content.count('```') % 2 == 0`

### 7. Verify Content
- Q2 lambda capture: Must state "None — captures nothing" (not "by value")
- All verification links present (cppreference, UML 2.5, GoF, etc.)
- Question numbers sequential and unique

## Common Pitfalls

- **Mermaid notes with space before colon**: `note right of X : text` fails parsing. **Rule**: No space before colon in single-line notes.
- **useCaseDiagram not supported**: Mermaid only supports classDiagram, sequenceDiagram, stateDiagram-v2, flowchart, graph. Use classDiagram with <<actor>> stereotypes.
- **(alt) in transitions**: Non-standard. Use separate transition lines.
- **Code blocks without language**: Render as plain text, lose highlighting. Always specify `cpp`, `mermaid`, `text`.
- **Empty code blocks**: ` ```cpp
``` ` creates blank rendered block. Remove entirely.
- **Unclosed Mermaid blocks**: Break subsequent rendering. Always close before next section.
- **Odd backtick count**: Indicates unclosed code block. Audit with stack-based tracker.

## Verification Checklist
Run after every fix:
- [ ] Backticks even
- [ ] Zero code blocks without language
- [ ] Zero empty code blocks
- [ ] All Mermaid blocks closed
- [ ] Zero single-line note format violations
- [ ] Zero useCaseDiagram occurrences
- [ ] Zero (alt) in state diagrams
- [ ] Tables have consistent pipe counts (3, 4, or 5)
- [ ] All notes have end note
- [ ] Q2 states "captures nothing"

## References
- `references/mermaid-syntax.md` — Mermaid syntax rules and unsupported features
- `references/markdown-code-blocks.md` — Code block formatting rules
- `references/table-formatting.md` — Markdown table pipe count rules