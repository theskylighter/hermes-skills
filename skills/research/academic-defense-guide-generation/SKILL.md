---
name: academic-defense-guide-generation
category: research
description: Map papers to project mechanisms for defense guides.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [research, defense, academic, papers, llm]
    related_skills: []
---

# Academic Defense Guide Generation

## When to Use
Use when a user needs to defend a project that uses LLMs/ML and needs to connect course papers to concrete code mechanisms for academic/project defense.

## Procedure

### 1. Audit Codebase for LLM Touchpoints
- Search for LLM client instantiations (Ollama, OpenAI, Anthropic, local)
- Identify all LLM call sites: planning, repair, replanning, evaluation
- Identify deterministic components (resolvers, validators, executors)
- Map each call site to its purpose and input/output schema

### 2. Map Papers to Mechanisms
For each paper in the user's course/vault:
- Extract the core concept (one sentence)
- Find the corresponding code mechanism
- Record file:line references for live demo
- Note the why (what problem the paper solves that the mechanism addresses)

### 3. Structure the Defense Guide
Create a markdown document with:
- Executive Summary (30-second pitch)
- Pipeline Diagram (Mermaid) showing LLM vs deterministic components
- Paper->Mechanism Table (core reference) with Story Reference column
- Deep Dives per LLM call site with code snippets AND Story Reference lines
- Architecture Diagrams (MoE routing, repair loops, etc.)
- Academic Framing (novelty vs not-novelty)
- Anticipated Q&A (8-10 questions with academic answers)
- Code Pointers Table (file:line for live demo)
- 1-Page Cheat Sheet (printable)
- Appendix with vault paper list

### 3b. Create Companion Story Document
- Create a continuous narrative document (LLM_Evolution_Story.md) with Problem->Insight->Tradeoff arcs
- 9 chapters + prologue + epilogue covering the full paper progression
- Each chapter has a `🔗 Your Project:` box linking paper to code
- Cross-link from defense guide using Obsidian wiki-links: `[[LLM_Evolution_Story.md#chapter-X]]`
- Add Story Reference column to paper mapping table
- Add Story Reference lines in each Deep Dive section

### 4. Add Visual Aids (Mermaid)
- Pipeline flow with LLM/deterministic color coding
- MoE-style tool routing diagram
- Repair/replan loops as state machines
- Minimal cheat sheet graph

### 5. Save to Vault
- Save to user's specified Obsidian vault path
- Use consistent naming: LLM_Project_Defense_Guide.md
- Update vault paper list in appendix

## Pitfalls
- Don't just list papers - must map to concrete code mechanisms with file:line refs
- Don't use invalid Mermaid syntax - journey is not valid; use timeline or flowchart
- Dark mode text - always add explicit color: property to classDef and style
- Edge labels - avoid quotes/special chars that cause parse errors; use simple text
- Cheat sheet - keep it truly one page; use fixed-width formatting
- Missing cross-links - always create a companion story document and cross-link with wiki-links
- Missing story references - add Story Reference column in paper table and Story lines in deep dives

## User Preferences
- User wants academic/research framing, not just applied AI description
- User wants file:line references for live code walkthrough
- User wants Mermaid diagrams that render in Obsidian (both themes)
- User tracks papers by date added (mark with <- NEW date)
- User wants 1-page printable cheat sheet
- User wants anticipated Q&A with academic answers
- Save to ~/Documents/Obsidian Vault/College/7th sem/LLM_Project/

## References
- references/paper-concept-extraction.md - how to extract core concept from a paper
- references/mermaid-best-practices.md - valid syntax, dark mode colors, diagram types
- references/defense-qa-patterns.md - common academic defense questions and answer templates