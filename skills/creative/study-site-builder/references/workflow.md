# Workflow Reference

## Planning Heuristics

### Lesson Granularity
- **One concept per lesson** — 4-10 minutes reading time
- **Teaching order, not syllabus order** — later units often need earlier tools
- **Connected topics** — add topics the syllabus never names but students need
- **Tag each lesson** with the syllabus unit it serves

### Practice Sets & Mock Paper
- Practice set every 2-3 chapters
- Full mock paper at the end (100 marks, 2 hours)
- Later sets deliberately mix earlier topics
- Mock paper mixes every unit

### Course Structure Template
```json
{
  "title": "Course Title",
  "chapters": [
    {
      "title": "Chapter 1 · Name",
      "lessons": [
        {"slug": "01_1_concept", "title": "Concept Name", "syllabus": "Unit X · Category"}
      ]
    }
  ]
}
```

## Ordering Principles

1. **Foundations first** — NLP, statistics, neural basics
2. **Architecture second** — Transformer, attention, efficient variants
3. **Learnability third** — Pretraining, fine-tuning, alignment, prompting
4. **Augmentation fourth** — RAG, tools, agents, knowledge graphs
5. **Specialised last** — Multilingual, multimodal, responsible, advanced

## Practice Set Design
- After every 2-3 chapters
- Mix earlier topics deliberately
- 4 tiers: concept checks, derivations, coding, open-ended
- Tag with source chapter(s)

## Mock Paper Design
- Follow actual exam shape (if known)
- Sections: T/F with justification, multi-correct MCQ, short derivations, numericals, long answers
- Time allocation suggestions per section
- "Write the method before the number" reminder
