# PYQ Dataset & Answers Document Creation Workflow

## Overview
Complete workflow for creating synchronized topic-wise PYQ dataset and exam-ready answers documents from multiple exam paper sources.

## Prerequisites
- Extracted questions from source PDFs (see `ocr-pyq-workflow.md`)
- Questions filtered to end-term only
- Questions classified into topics

## Document Structure

### 1. Topic-Wise Dataset (`OOAD_PYQs_Topicwise_Dataset.md`)

**Sections** (must match answers document exactly):
1. C++ Fundamentals & OOP Constructs
2. Classes, Objects & Memory Model
3. Inheritance & Access Control
4. Polymorphism, Virtual Functions & Dynamic Binding
5. Operator Overloading & Type Conversions
6. UML Diagrams
7. Design Patterns
8. GRASP & SOLID Principles
9. Class Relationships
10. Code Analysis & Error Detection
11. New Questions from End-Term 2025-26

**Format per section**:
```markdown
## {Section Name}

| Year | Exam | Question | Marks |
|------|------|----------|-------|
| 2024 | End-Term | {cleaned question text} | {marks} |
```

**Required elements**:
- Table of Contents with markdown anchors linking to each section
- Topic frequency analysis table with priority (🔴 Critical, 🟠 High, 🟡 Medium)
- Recommended study order (week-by-week)
- Source file attribution

**Question text cleaning**: Strip leading question numbers (e.g., "11 What does..." → "What does...")

### 2. Exam-Ready Answers (`OOAD_Exam_Ready_Answers_EndTerm_Only.md`)

**Format per question**:
```markdown
### Q{N}: {Question Text} ({Exam Type} {Year})

**Answer:** **{Correct Option}** ✓

**Theory:** {2-4 sentence explanation with code example if applicable}

```cpp
// Minimal, compilable C++17 code example
```

**Mermaid Diagram** (if applicable):
```mermaid
{diagram}
```

**Verification:** [Link to official source]
```

**Required elements**:
- Sequential numbering Q1-QN with NO gaps or duplicates
- All code blocks have explicit language specifiers (`cpp`, `mermaid`, `text`, etc.)
- Every answer ends with verification link to official source
- Mermaid diagrams for all UML/pattern questions
- Theory limited to 2-4 sentences max

## Synchronization Rules

| Aspect | Dataset | Answers |
|--------|---------|---------|
| Question count | 104 (includes intentional duplicates across sections) | 104 (unique, sequential) |
| Section names | Identical | Identical |
| Question text | Cleaned (no number prefix) | Full text with exam/year |
| Section mapping | Same mapping function | Same mapping function |
| Duplicate handling | Intentional across sections | Remove duplicates, renumber |

## Section Mapping Function

```python
def get_section(q_num):
    if q_num in [34, 35]:
        return "9. Class Relationships"
    elif q_num in [36, 37, 38, 39]:
        return "10. Code Analysis & Error Detection"
    elif 1 <= q_num <= 3:
        return "1. C++ Fundamentals & OOP Constructs"
    elif 4 <= q_num <= 7:
        return "2. Classes, Objects & Memory Model"
    elif 8 <= q_num <= 11:
        return "3. Inheritance & Access Control"
    elif 12 <= q_num <= 16:
        return "4. Polymorphism, Virtual Functions & Dynamic Binding"
    elif 17 <= q_num <= 20:
        return "5. Operator Overloading & Type Conversions"
    elif 21 <= q_num <= 26:
        return "6. UML Diagrams"
    elif 27 <= q_num <= 30:
        return "7. Design Patterns"
    elif 31 <= q_num <= 35:
        return "8. GRASP & SOLID Principles"
    elif q_num >= 40:
        return "11. New Questions from End-Term 2025-26"
```

## Processing Pipeline

### Phase 1: Extract & Classify
1. Extract questions from all source PDFs (text + OCR)
2. Filter to end-term only
3. Classify each question into topic
4. Assign sequential numbers Q1-QN

### Phase 2: Build Answers Document
1. For each question, write verified answer with:
   - Clear answer (bold correct option)
   - Theory (2-4 sentences)
   - C++ code example (if applicable)
   - Mermaid diagram (if UML/pattern)
   - Verification link
2. Ensure all code blocks have language specifiers
3. Remove duplicate questions, renumber sequentially

### Phase 3: Build Dataset Document
1. Create Table of Contents with anchors
2. For each section, create markdown table
3. Use cleaned question text (strip number prefix)
4. Include Year, Exam, Question, Marks columns
5. Add topic frequency analysis
6. Add study order recommendations

### Phase 4: Verify Synchronization
1. Count questions in both documents (must match)
2. Verify section names identical
3. Verify section mapping consistent
4. Check code block language specifiers (zero without language)
5. Verify all answers have verification links
6. Check mermaid diagram coverage for pattern/UML questions

## Common Issues & Fixes

| Issue | Detection | Fix |
|-------|-----------|-----|
| Duplicate questions in answers | `grep "### Q" answers.md | sort | uniq -d` | Remove duplicates, renumber Q1-QN |
| Missing code block language | `grep "\`\`\`$" answers.md` | Add language after `\`\`\`` |
| Question number in text | `grep "^### Q[0-9]*: [0-9]" answers.md` | Strip prefix with regex |
| Section mapping mismatch | Compare section counts | Use same mapping function |
| Midterm questions included | `grep -i "mid-term" dataset.md` | Filter before dataset creation |
| Class notes questions | `grep -i "class notes" dataset.md` | Exclude during classification |

## Verification Checklist

- [ ] Both documents have identical question count
- [ ] Answers document: sequential Q1-QN, no gaps, no duplicates
- [ ] Dataset: 11 sections matching answers structure
- [ ] All code blocks have language specifiers
- [ ] All answers have verification links
- [ ] Mermaid diagrams for all pattern/UML questions
- [ ] Topic frequency analysis included
- [ ] Study order recommendations included
- [ ] Table of Contents with working anchors
- [ ] End-term only (no midterm)
- [ ] Class notes excluded
- [ ] Question text cleaned in dataset
- [ ] Marks column populated

## Tools

```bash
# Check code block languages
grep -c "\`\`\`[a-z]" answers.md

# Find code blocks without language
grep -n "\`\`\`$" answers.md

# Verify question count
grep -c "### Q" answers.md

# Check dataset questions
grep -c "| 202[0-9] | End-Term" dataset.md
```

## Output Location

All files under Obsidian Vault:
```
~/Documents/Obsidian Vault/College/7th sem/OOAD/PYQs/
├── OOAD_PYQs_Topicwise_Dataset.md
└── OOAD_Exam_Ready_Answers_EndTerm_Only.md
```

## References

- [Exam-Ready Answers Template](exam-ready-answers.md)
- [OCR Extraction Workflow](ocr-pyq-workflow.md)
- [Viva Preparation](viva-preparation.md)
- cppreference: https://en.cppreference.com
- Refactoring.Guru: https://refactoring.guru/design-patterns
- UML Specification: https://www.uml.org/
- GRASP Patterns: https://www.craiglarman.com/wiki/index.php?title=GRASP_patterns
