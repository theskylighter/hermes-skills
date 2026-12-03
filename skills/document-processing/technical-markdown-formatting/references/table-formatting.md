# Markdown Table Formatting

## Pipe Count Rules
- Each row in a table must have the same number of pipes
- Valid pipe counts per table: 3, 4, or 5 (for 2, 3, or 4 columns)
- Header separator row: `|---|---|---|` must match data row pipe count

## Common Issues
| Problem | Fix |
|---------|-----|
| Row with 1 pipe | Remove — malformed |
| Inconsistent pipe counts in same table | Standardize to max count |
| Missing separator row | Add `|---|---|---|` after header |
| Extra pipes at start/end | Normalize: `| a | b |` not `|| a | b ||` |

## Table Group Detection
```python
lines = content.split('\n')
table_groups = []
current = []
for line in lines:
    if line.strip().startswith('|'):
        current.append(line)
    elif current:
        table_groups.append(current)
        current = []

for group in table_groups:
    counts = set(l.count('|') for l in group)
    if len(counts) > 1:
        print(f'Inconsistent: {counts}')
```

## Standard Formats
**2 columns (3 pipes):**
```markdown
| Header1 | Header2 |
|---------|---------|
| Cell1   | Cell2   |
```

**3 columns (4 pipes):**
```markdown
| Header1 | Header2 | Header3 |
|---------|---------|---------|
| Cell1   | Cell2   | Cell3   |
```

**4 columns (5 pipes):**
```markdown
| H1 | H2 | H3 | H4 |
|----|----|----|----|
| C1 | C2 | C3 | C4 |
```