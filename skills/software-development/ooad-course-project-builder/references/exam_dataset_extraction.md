# Exam Dataset Extraction (OCR → Topic-wise Dataset → Answers)

Pipeline for turning a folder of past-exam PDFs and photos into (a) a topic-wise question
dataset and (b) an exam-ready answers document with theory + diagrams.

## 1. OCR the source material

- Extract text from PDFs with `pymupdf` (fitz). Install with `pip install pymupdf --break-system-packages`.
- OCR photos/scans with `pytesseract` + `pdf2image`.
- **Exclude papers from other subjects** sharing the folder (e.g. a DAA paper sitting next to
  OOAD papers). Confirm each file's subject before including it.

## 2. Filter by exam type in BOTH files

Mid-term (MTE) and end-term (ETE) questions must be split consistently.

**The trap:** removing MTE questions from the answers document while leaving them in the
dataset silently desynchronises the pair. Apply the same filter to every derived file:

- Dataset: drop every row whose `Exam` column is `Mid-Term`.
- Answers: drop every `### Q<n>:` section whose source is a mid-term paper.

Verify after filtering: the dataset's question count equals the answers document's question count.

## 3. Build the topic-wise dataset

Group questions by topic (e.g. for OOAD: C++ Fundamentals, Classes & Memory, Inheritance,
Polymorphism, Operator Overloading, UML Diagrams, Design Patterns, GRASP/SOLID, Class
Relationships, Code Analysis, New Questions).

Each row: `| Year | Exam | Question | Marks |`.

Strip any leading question number from the question text (the number is metadata, not content).

## 4. Build the answers document

- One `### Q<n>: <question>` section per question, in the same order as the dataset.
- Each answer: theory explanation + Mermaid diagram (class/sequence/state/flowchart) + C++
  code block where relevant.
- Verify every answer against an authoritative source (cppreference, GoF, UML 2.5, GRASP/SOLID)
  before shipping.

## 5. Consistency checks (run before delivery)

```python
import re
from collections import Counter

# question numbers unique in answers
q_nums = [int(m.group(1)) for m in re.finditer(r'### Q(\d+):', answers)]
dupes = {k: v for k, v in Counter(q_nums).items() if v > 1}
assert not dupes, f"Duplicate Q numbers: {dupes}"

# dataset count == answers count
dataset_rows = re.findall(r'\|\s*\d{4}\s*\|\s*(End-Term|Mid-Term)\s*\|\s*([^|]+)\s*\|\s*(\d+)\s*\|', dataset)
assert len(dataset_rows) == len(q_nums), "Dataset/answers count mismatch"

# no mid-term rows remain after filtering
assert not any('Mid-Term' in r[1] for r in dataset_rows), "Mid-term rows remain in dataset"
```

## 6. Markdown hygiene

See `markdown_mermaid_pitfalls.md` for the fenced-block, note, and table failure modes that
commonly appear in generated answers documents.

**Additional hygiene from recent builds:**

- **Every answer must have a verification link** (cppreference, GoF, UML 2.5, GRASP/SOLID, etc.).
  An answer without a `**Verification:** [source](url)` line is incomplete.
- **No empty fenced blocks.** Delete any ```` ```lang ```` immediately followed by ```` ``` ````.
- **Every fenced block needs a language tag.** Parse fences in order; an opening fence with
  empty info string is a defect.
- **Balanced fences.** Total backticks must be even; parse line-by-line to verify.
- **Don't rebuild a file by repeated regex rewrites.** A split/rejoin/rewrite pass can silently
  drop most of a document's content. Always:
  1. Read the previous good version.
  2. Apply targeted edits.
  3. Check line/character count after every pass — a large unexplained drop means the rewrite
     destroyed content.
- **Strip duplicated leading numbers** from question text: `### Q5: 55 How does…` →
  `### Q5: How does…`. The number belongs in the heading only.
- **Mermaid notes: single-line, no space before colon.** `note right of X: Text` (not
  `note right of X : Text`).