# Lesson Format Reference

## Lesson Anatomy

Every lesson follows this structure:

```markdown
**Lesson Title**

---

## 1. Motivation: Why This Matters

Start with the problem. What breaks without this concept?

> [!lecture] Opening
> Professor's own words from the transcript.

---

## 2. Core Concepts

### 2.1 Subtopic

> [!lecture] Intuition
> Professor's analogy or plain-words explanation.

> [!slides] Definition
> Equations, definitions, bullet flow from slides.

> [!scribe] Worked Example
> Step-by-step derivation (only if real scribe source exists).

> [!compiler] Compiler's Note
> Correction, cross-reference, or bridge. NOT the professor's words.

---

## 3. Implementation (pseudo-code)

> [!code] Notebook
> ```python
> # Runnable pseudo-code with comments
> ```

---

## 4. Common Confusions & Edge Cases

| Confusion | Fix |
|-----------|-----|
| "Misconception" | Clarification with source |

---

## 5. Key Takeaways

1. First takeaway
2. Second takeaway
3. ...

---

## 6. Exercises (4 Tiers)

| Tier | Task | Source / hint |
|------|------|---------------|
| 1 | Concept checks | Lecture/slide |
| 2 | Derivations | Assignment/exam |
| 3 | Coding | Notebook extensions |
| 4 | Open-ended | Exam questions, research |

---

## 7. Going Deeper

- Cross-refs to other chapters
- Seminal papers
- Advanced lecture pointers

---

## 8. References

- Paper citations with years
- Slide/lecture credits

---

## Markdown Dialect

### Callout Boxes (Obsidian-compatible)

```markdown
> [!lecture] Lecture
> Professor's spoken explanation.

> [!slides] Slides
> Equations, diagrams, bullet flow.

> [!scribe] Worked Example
> Derivation from scribe notes.

> [!code] Notebook
> Runnable implementation.

> [!compiler] Compiler's Note
> Bridge, correction, cross-reference. NOT the professor's words.
```

### Question/Answer (Hidden Answers)

```markdown
:::q Q1 - Question text?
:::ans
Answer text.
:::
:::
```

### Math Rendering
- Inline: `$...$`
- Display: `$$...$$`
- **Never** backtick math

### Code Blocks
```python
# With output block after
```output
real output here
```
```

### Diagrams
```markdown
<<SVG:diagram_name>>
```
Stored in `content/diagrams/diagram_name.svg`

### Boxes (:::key, :::def, :::example, etc.)
See `BOXES` in `tools/sitegen/markdown.py` for full list.

## Rules for Using Callouts Honestly

1. **`[!lecture]`** — paraphrased from transcript, light cleanup only
2. **`[!scribe]`** — only when real scribe source exists
3. **`[!compiler]`** — all corrections go here, never silently in lecture
4. **Late topics with no transcript** — `[!compiler]` only
