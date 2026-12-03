# Markdown Document Surgery

Safe procedure for programmatically restructuring, synchronizing, or "cleaning up" a large markdown
deliverable (exam-answer sets, study guides, design docs) without destroying content.

## Why this exists

The failure mode is silent, not loud. A regex written to delete empty fenced code blocks matches
opening fences generally, deletes every code block in the file, exits 0, and leaves a document that
looks structurally fine at a glance (`head -30` shows normal prose). You only find out when you grep
for fences and get 0. Treat any bulk transform of a deliverable as destructive until proven otherwise.

## Procedure

### 1. Back up first

```bash
cp doc.md doc.md.bak
wc -c doc.md   # record the size you expect to come back
```

### 2. Inspect matches before transforming

Never `re.sub` blind. Count and preview first:

```python
import re
text = open('doc.md').read()
ms = list(re.finditer(pattern, text, re.DOTALL))
print(len(ms))
for m in ms[:5]:
    print(repr(m.group(0)[:120]))
```

If the count is implausible (e.g. "empty blocks" matching 31 times in a 30-block file), the pattern
is wrong — narrow it, do not run it.

### 3. Prefer line-index edits over regex rewriting

Regexes over whole-document text cannot see structure. Iterate lines and rebuild, so untouched
regions stay byte-identical:

```python
lines = text.split('\n')
in_code = False
out = []
for line in lines:
    if line.strip() == '```':
        if not in_code:
            in_code = True
            out.append('```cpp')   # supply the missing language
            continue
        in_code = False
        out.append('```')
        continue
    out.append(line)
open('doc.md', 'w').write('\n'.join(out))
```

### 4. Parsing a source doc into a derived doc

To build a topic-wise index FROM an answers document (single source of truth), split on the question
header and keep the payload attached to its number:

```python
parts = re.split(r'(### Q(\d+):)', answers)
# parts = [preamble, marker, num, body, marker, num, body, ...]
records = []
for i in range(1, len(parts), 3):
    records.append({'num': int(parts[i+1]), 'body': parts[i+2]})
```

Deduplicate on `num`, keeping the FIRST occurrence, then re-emit in ascending order. Do not dedupe on
question text — near-identical phrasings across years are legitimately distinct questions.

### 5. Verification pass (mandatory)

```python
import re
text = open('doc.md').read()
fences   = text.count('```')
langs    = re.findall(r'```(\w*)\n', text)
nums     = [int(m.group(1)) for m in re.finditer(r'### Q(\d+):', text)]
print('fences (must be even):', fences)
print('blocks without language:', sum(1 for l in langs if not l))
print('questions:', len(nums), 'dupes:', len(nums) - len(set(nums)))
print('bold markers even:', text.count('**') % 2 == 0)
```

Compare `fences` against the `.bak` count. A large drop means the transform ate content — restore and
narrow the pattern.

## Rule table

| Task | Do | Don't |
|------|----|----|
| Remove empty code blocks | Match the full block with its language token AND require empty inner content; assert count first | Bare ```` ```(\w+)\n\s*``` ```` on a large file |
| Add missing language tags | Line-index walk tracking in/out of fence | Whole-text `re.sub` on ```\n ```` |
| Merge two docs | Concatenate then dedupe by question number, first-wins | Dedupe by text |
| Drop midterm questions | Filter on the Exam column value, then rebuild | Keyword grep over body text ("mid" appears in "midpoint") |
| Fix duplicated question-number prefixes | Strip a leading `^\d+\s+` from the question text only | Editing the header line too |

## Duplicate policy

- **Answers document**: duplicates are bugs. Sequential Q1–QN, no gaps, no repeats.
- **Dataset/index document**: the same question legitimately appears under several topics. Row-count
  exceeding question-count is expected and correct; only identical (year, exam, question, marks)
  tuples within ONE section are real duplicates.
