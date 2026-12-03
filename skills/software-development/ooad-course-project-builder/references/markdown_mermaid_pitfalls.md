# Markdown & Mermaid Pitfalls

Concrete failure modes that cost real rework when generating markdown docs with embedded
Mermaid diagrams, plus the detection snippet for each.

## 1. Literal `\n` inside a Mermaid block

**Symptom:** Mermaid renders nothing / throws a parse error on a `note` line.

**Cause:** a two-line note written with a literal backslash-n:

```
note right of A : Virtual base class\nSingle shared instance
```

Mermaid reads the `\n` as characters, not a line break, and the string never terminates.

**Fix:** write the note as a single line:

```
note right of A : Virtual base class has single shared instance
```

**Detection:** grep the fenced mermaid blocks for `\n` (literal backslash-n).

## 1b. Space before colon in Mermaid `note`

**Symptom:** Parse error `Expecting 'STR', got 'ALPHA'` on the `note` line in some Mermaid
renderers (notably Obsidian's bundled version).

**Cause:** a space between the target and the colon:
```
note right of Interface : Cannot use composition with interfaces
```

**Fix:** remove the space before the colon — single-line format:
```
note right of Interface: Cannot use composition with interfaces
```

This single-line, no-space-before-colon format works in all Mermaid versions including
Obsidian's bundled renderer.

**Detection:** grep mermaid blocks for `note right of [^:]+ : ` (space before colon).

## 2. Never bulk-replace `\n` across the whole file

`\n` also appears in ASCII diagrams where the backslash is intentional (e.g. a
diamond-inheritance sketch: `A / \ B C \ / D`). A global `content.replace('\\n', '\n')`
silently corrupts those. Scope the fix to the specific fenced blocks that need it, or use a
targeted per-block replacement.

## 3. Duplicated leading number in question text

**Symptom:** `### Q5: 55 How does…` renders as "55 How does…".

**Fix:** strip the leading number from the question text — the number belongs in the heading only.
`re.sub(r'^### Q(\d+): \d+\s*', r'### Q\1: ', ...)`.

## 4. Empty fenced blocks

````
```cpp
```
````

An opening fence immediately followed by a closing fence with no content. Some renderers
swallow it, others flag it. Delete empty blocks rather than leaving them.

**Detection:** `re.findall(r'```(\w+)\n\s*```', content)`.

## 5. Every fenced block needs a language tag

A fence opened with `` ``` `` and no info string is a defect.

**Detection (order-aware, not count-aware):** parse fences line by line. An opening fence
(empty info string while not inside a block) is the defect. Counting backticks can be even
while individual fences are still wrong.

## 6. Tables: consistent column counts

Each table (group of consecutive `|` lines) must have the same pipe count per row. A row with
a different pipe count breaks the table render.

**Detection:** group consecutive lines starting with `|`; check each group has a single pipe count.

## 7. Rebuilding a file by repeated regex rewrite

Split/rejoin/rewrite passes can silently drop most of a document's content. Always:

1. Read the previous good version.
2. Apply targeted edits.
3. Check line/character count after every pass — a large unexplained drop means the rewrite
   destroyed content, not the edit.

## 8. Dataset ↔ answers desync

A question present in the dataset but absent from the answers document (or vice versa) is the
failure mode users notice. After any change, rebuild one from the other or diff them. Apply the
same exam-type filter to both files.