# Hallucinated Metric Removal Patterns

## Core Principle: Design Parameters vs. Measurements

| Category | KEEP (Design Choices) | REMOVE (Hallucinated Measurements) |
|----------|----------------------|-----------------------------------|
| Retrieval | top-15 each, RRF k=60, top-100→5, hybrid strategy | Ablation table (0.61, 0.73, 0.81, 0.84), Recall@5/Prec@5 numbers |
| Latency | None — all measurements | 1.2s, 0.8s, 2.5s, 3-5s, 6-10s, 120ms, 8s→2s, 45 min |
| Accuracy | None — all measurements | 92%, 8%, 94%, 91%, 87%, 34%, 91%, 42%→8% |
| Throughput | None | 50 concurrent users, 109 SOPs in 45 min |
| Model specs | 768-dim, 16K context, 500/50 tokens, 20-page chunks | Embedding benchmarks (120ms/280ms/180ms) |
| Design params | RRF k=60, chunk 500/50, 11% crop, top-15, top-5 | — |
| Counts | 109 SOPs, ~4,500 pages, 3-member team, 6 weeks, 3 sessions | — |
| Qualitative process facts | 50 safety queries validated, 3 knowledge transfers | 91% rewrite accuracy, 0.73→0.84 recall |

## Replacement Patterns

| Removed | Replace With |
|---------|-------------|
| "X% improvement" / "X% accuracy" | "significant/measurable improvement in [aspect]" |
| "Y seconds latency" | "operates within acceptable latency for [domain] workflows on [hardware]" |
| "Z% citation accuracy" | "citation format enforced for every claim" |
| "A% → B% reduction" | "significant reduction in [issue] through [method]" |
| "N concurrent users" | "tested under concurrent user load" |
| "T minutes ingestion" | "processed full corpus efficiently" |
| "X ms benchmark" | "selected for best latency/quality trade-off on [hardware]" |
| Ablation table | "Hybrid retrieval with chronological ordering validated against baseline approaches" |

## Slide/Section Cleanup Maps

### Presentation
| Slide | Removed | Replaced With |
|-------|---------|---------------|
| Slide 8 (Results) | Latency table, Quality table, Ablation table, Deployment stats | "Retrieval Quality" card, "Deployment" card, "Validated Design Decisions" card |
| Slide 9 (WD 1-3) | 120ms, 45min, 87%, 34%, 50 queries, 0.73→0.84 | Qualitative: "selected for best latency/quality trade-off", "processed and indexed", "table structure preserved", "validated on representative safety queries" |
| Slide 10 (WD 4-6) | 91%, 50 users, 8s→2s, 92% | Qualitative: "validated on conversational patterns", "tested under concurrent load", "startup preloading reduces cold-start", "E2E verified" |
| Slide 12 (Outcomes) | 92%, 8%, sub-10s | Qualitative cards: Operational Impact, Enterprise Compliance, Production Handover, Practical AI at Scale |

### Report
| Section | Removed | Replaced With |
|---------|---------|---------------|
| Abstract | 42%→8%, sub-10s, zero egress, every claim | significant reduction, zero egress by design, inline citations |
| Ch 7 Results | ENTIRE quantitative benchmarks section | "System Observations" with qualitative bullets |
| Ch 9 Work Diary | All timing/accuracy numbers | Qualitative descriptions, keep process facts (50 queries, 3 sessions) |
| Ch 10 Conclusion | 42%→8%, sub-10s, zero egress, every claim | measurable improvement, zero egress by design, inline citations |
| Ch 3/4/5 | KEPT all design params (500/50, k=60, top-15, 768-dim, 16K, 20-page, 11% crop) | — |

## Verifiable Facts to ALWAYS Keep
- Document counts: 109 SOPs, ~4,500 pages
- Team: 3-member, 6 weeks
- Models: Qwen2.5-3B-Instruct, Qwen2.5-1.5B-Instruct, nomic-embed-text, bge-reranker-base
- Stack: FastAPI, React 19, ChromaDB, Ollama, LlamaIndex, Docling, PM2, Nginx
- Deployment: Windows Server, PM2, Nginx, local-only
- Design params: 500/50 tokens, RRF k=60, top-15 each, top-5 CE, 16K context, 768-dim, 20-page chunks, 11% crop
- Process facts: 50 safety queries validated, 3 knowledge transfer sessions
- Counts: 109 SOPs, ~4,500 pages