# Course Material Compilation Planning

*Reference for turning collected course materials into a coherent, high-quality markdown course that preserves the professor's teaching voice.*

---

## When to Use

After `academic-course-material-collection` has gathered:
- NPTEL transcripts (spoken explanations)
- Slide decks (visual structure, equations)
- Scribe notes (worked derivations)
- Notebooks (runnable code)
- Assignments/exams (practice problems)
- Advanced course extensions

---

## 1. Source Audit & Alignment

**Build a manifest** before any writing:
```bash
# Extract title page from each PDF to build manifest.csv
python scripts/build_manifest.py --source-dir ALL_RESOURCES --output manifest.csv
```

Manifest columns: `source, file, week, lecture_num, title, pages, format, has_code, notes`

**Alignment table** maps each week to its sources:
| Week | NPTEL Transcript | Slide Deck | Notebook | Advanced Course | Topics |
|------|-----------------|------------|----------|-----------------|--------|
| 1 | lec1, lec2 | Lec_1, Lec_2 | — | pres_1–3 | Intro, NLP Pipeline |
| 2 | lec3, lec4 | Lec_3, Lec_4 | — | pres_4–6 | Statistical LMs |
| 3 | lec5 | **MISSING Lec_5** | Lec_6.ipynb | pres_7–9 | Deep Learning Basics |

---

## 2. Source Role Definition (Lock Before Writing)

| Source | Role | Authority | Handling |
|--------|------|-----------|----------|
| **NPTEL Transcripts** | Professor's *voice* | Primary for prose, analogies, pacing | Light cleanup; preserve Indian English cadence |
| **Slide Decks** | Visual structure | Primary for math, diagrams, definitions | Convert to Markdown + LaTeX; recreate diagrams as Mermaid |
| **Scribe Notes** | Worked derivations | Secondary — fills gaps | Merge as "Worked Example" callouts |
| **Notebooks (.ipynb)** | Runnable code | Executable truth | Convert to algorithmic pseudo-code in `[!code]` callouts; embed directly in chapter markdown; do not create separate `.py` files |
| **Assignments/Exams** | Practice problems | Assessment calibration | Embed as tiered exercises per chapter |
| **Advanced Course** | Deeper topics | Extension only | Cross-reference in "Going Deeper" sections |

**Conflict Resolution Order:** Slides → Scribe Notes → Transcripts → Advanced Course. Log every conflict in `compilation_log.md`.

---

### 3. Voice & Style Protocol (Write FIRST)

Create `VOICE_GUIDE.md` before any chapter:

- **Tone:** Encouraging but rigorous; "Let's understand why..." not "This is important"
- **Signature phrases:** "The hope is that...", "We will essentially...", "Right?", "Okay so...", "Now remember..."
- **Analogies:** Next-word prediction → texting autocomplete; Attention → "reading and writing" to residual stream
- **Problem-first structure:** Motivate → Derive → Implement → Reflect
- **Notation:** Consistent with slides (bold for vectors, calligraphic for sets)

**Callout blocks (Obsidian-compatible):**
```markdown
> [!lecture] Lecture
> Professor's spoken explanation (from transcript)

> [!slides] Slides
> Visual content, equations, diagrams (from slide deck)

> [!scribe] Worked Example
> Derivation walkthrough (from scribe notes)

> [!code] Notebook
> Algorithmic pseudo-code with comments (from .ipynb)

> [!compiler] Compiler's Note
> Bridge, clarification, or cross-reference (NOT professor's words)
```

**Rules for honest use:**
1. `[!lecture]` content is paraphrased from transcript, attributed to lecture. Light cleanup only (drop filler, fix ASR errors like "short max" → softmax). Keep order of ideas and Indian-English cadence. Never put words in professor's mouth the transcript doesn't support.
2. `[!scribe]` only when a real scribe source is summarised. Compiler-written derivations go in `[!compiler]`.
3. **Corrections go in `[!compiler]`**, never silently into `[!lecture]`. If professor misspoke, lecture block keeps intent; compiler's note gives precise statement.
4. Late-course topics with no transcript use `[!compiler]` only.

**Compiler's Note Template (place at chapter start):**
```markdown
> [!compiler] Where this chapter sits, and what the sources really are
> **(1) The brief's numbering does not match the repo.** NPTEL lec10 is CNN/RNN, **lec13 is decoding strategies**, lec28 is KG translation/rotation models. **No NPTEL lecture covers RAG, tool use or agents.** IIT-D "9" is Tokenization. Lec_29/30/31 are PEFT, quantization and the residual stream; **Lec_28 is a KG deck, not RAG.** EndSem Q0(b) is WordPiece and **Q2 is alignment**; the only relevant exam item is **Q0(e)** (TALMs). **(2) What exists:** the retrieval and agent lectures (IIT-D 16.1, 16.2, 18.1-18.3) are in the repo only as **reading lists** (`_lectures/161.md` ... `183.md`), with no slides or scribes. **(3) Consequence:** §2.7 (KGs) is the only part with real transcripts and slides. **§2.2-2.6 are `[!compiler]` only** (voice guide rule 4), written from the reading lists and my knowledge of the papers; the papers were not re-opened. Paper facts are marked "(from the paper)". **(4) RAGAs** appears in no source: it is mine. **(5)** Slides Lec_33-35 (factorization, hierarchies, temporal KGs) were skimmed, not summarized in depth. Backward links: Ch09 (instruction tuning, prompting), Ch10 (LoRA-style adaptation). Forward: Ch13 (grounding against hallucination), Ch14 (reasoning, ReAct-style loops).
```

---

## 4. Compilation Workflow with Claude Code

**Use tmux for reliable interactive sessions:**
```bash
# Start tmux session
tmux new-session -d -s llm-compile -x 160 -y 50

# Launch Claude Code
tmux send-keys -t llm-compile 'cd /path/to/ALL_RESOURCES && claude' Enter
sleep 5
# Handle workspace trust dialog (first time only)
tmux send-keys -t llm-compile Down && sleep 0.3 && tmux send-keys -t llm-compile Enter

# Send task
tmux send-keys -t llm-compile 'Build Chapter X from sources...' Enter

# Monitor progress (every 60-120s)
tmux capture-pane -t llm-compile -p -S -200

# Send follow-up corrections
tmux send-keys -t llm-compile 'Switch to pseudo-code only...' Enter
```

**Key patterns:**
- First run in new directory: handle workspace trust dialog (Down + Enter)
- Send `Enter` to submit task after the `❯` prompt appears
- Use `capture-pane -S -N` to read last N lines
- Send corrections mid-session with `send-keys`
- Kill session when done: `tmux kill-session -t llm-compile`

---

## 5. Course Architecture Template

### Per-Chapter Structure
```markdown
# Chapter N: [Title]

> [!lecture] Opening
> Professor's framing (from transcript)

## 1. Motivation — Why This Matters
[Problem-first: what breaks without this?]

## 2. Core Concepts
### 2.1 [Subtopic]
> [!slides] Definition/Equation
> [LaTeX from slides]

> [!lecture] Intuition
> [Professor's analogy]

> [!scribe] Derivation
> [Step-by-step from scribe]

## 3. Implementation
> [!code] Notebook
> [Algorithmic pseudo-code with comments explaining key operations — no separate .py files]

## 4. Common Confusions & Edge Cases
[From Q&A in transcripts, assignment pitfalls]

## 5. Key Takeaways
[3–5 bullet points]

## 6. Exercises (4 Tiers)
| Tier | Type | Source |
|------|------|--------|
| 1 | Concept Checks | Quiz questions |
| 2 | Derivations | Assignment problems |
| 3 | Coding | Notebook extensions |
| 4 | Open-ended | Exam questions, research pointers |

## 7. Going Deeper
[Cross-refs to Advanced Course presentations + seminal papers]

## 8. References
[Papers cited in lecture, slides, scribe notes]
```

---

## 5. Build Sequence

| Phase | Action | Output |
|-------|--------|--------|
| 0 | Tooling scripts | `scripts/extract_text.py`, `slides_to_md.py`, `notebook_to_md.py`, `build_manifest.py` |
| 1 | **VOICE_GUIDE.md** (write first, before any chapter) | Style protocol |
| 2 | **Pilot Chapter** (most central, has all sources) | Full chapter + review checklist |
| 3 | **Recap chapters** for low-weight parts (Parts I/II) | Condensed ~150–200 lines each |
| 4 | Part-by-part build (Parts III–VII) | Chapters in 7 parts, checkpoint after each |
| 5 | Cross-cutting polish | Glossary, cheat sheets, paper index, forward/backward links |
| 6 | Quality gates | Slide coverage, math rendering, code execution, voice fidelity, terminology, links |

**Pilot Chapter Recommendation:** Transformers (Week 6 / NPTEL Lectures 15–17) — most central, has all source types.

**Recap Chapter Strategy:** Parts I (Foundations) and II (Neural Foundations) carry low end-term weight. Condense to single chapters (~150–200 lines) covering: key formulas, professor's emphasis, common exam questions, and critical corrections (e.g., sigmoid derivative = 0.25, not 0.5). Use bridge transcripts (lec10, lec11, lec14) for CNN/RNN/attention sections not in lec5.

**Exam Mapping Strategy:** Map every EndSem/MidSem question to its chapter section before writing. Create a table at chapter end:
| Exam Question | Chapter Section | Status |
|---------------|-----------------|--------|
| EndSem Q0(a) ALiBi | §2.2 Long Context | Worked |
| EndSem Q0(c) RoPE | §2.2 Long Context | Worked |
| EndSem Q3 KnowledgeEditor | §2.3 Model Editing | Worked |
| EndSem Q5 Interpretability | §2.5 Interpretability | Worked |
| MidSem Q4(d) PEFT params | Ch10 §2.4 LoRA | Worked |
| MidSem Q7 PPO vs DPO | Ch09 §2.7–2.8 | Worked |
This ensures exam coverage and flags questions with no answer key in the repo.

**Arithmetic Verification Protocol:** Before finalizing any chapter, run a scratch script to verify all numerical claims:
- KV-cache sizes (bytes/token, total for context length)
- Parameter counts (LoRA, adapters, MQA/GQA, attention heads)
- Double-quantization overhead (bit/param savings)
- Position interpolation mappings
- Cache size with rolling window
- Parameter count rules for MHA/MQA/GQA
- 65B model memory at different precisions
Log results in `COMPILATION_LOG.md` with "Verified" flag.

**Handling .ipynb Notebooks:**
- Lec_6.ipynb = PyTorch basics (tensors, autograd, MNIST MLP) — prerequisite for Ch06 code
- Lec_17.ipynb = Transformer implementation (SelfAttention, TransformerBlock, DecoderBlock, masks)
- Lec_20.ipynb = Additional implementation
Convert to algorithmic pseudo-code in `[!code]` callouts; embed directly in chapter markdown. Do not create separate `.py` files. Preserve the `torch.einsum` pattern explanations and the `make_src_mask`/`make_trg_mask` logic.

**Exam Mapping Strategy:** Map every EndSem/MidSem question to its chapter section before writing. Create a table at chapter end:
| Exam Question | Chapter Section | Status |
|---------------|-----------------|--------|
| EndSem Q0(a) ALiBi | §2.2 Long Context | Worked |
| EndSem Q0(c) RoPE | §2.2 Long Context | Worked |
| EndSem Q3 KnowledgeEditor | §2.3 Model Editing | Worked |
| EndSem Q5 Interpretability | §2.5 Interpretability | Worked |
| MidSem Q4(d) PEFT params | Ch10 §2.4 LoRA | Worked |
| MidSem Q7 PPO vs DPO | Ch09 §2.7–2.8 | Worked |
This ensures exam coverage and flags questions with no answer key in the repo.

---

## 6. Handling Gaps

| Gap | Strategy |
|-----|----------|
| Missing lecture slides (e.g., Lec_5) | Use transcript + Advanced Course slides + scribe notes; mark voice as Compiler's Note |
| Damaged PDF (e.g., lec19.pdf missing trailer) | Recover text with Ghostscript (`gs -sDEVICE=txtwrite -o out.txt damaged.pdf`); supplement from slide deck |  
| Late topics without transcripts (editing, self-evolving, interpretability) | Build from Advanced Course + papers; use `[!compiler]` callouts throughout |
| No code for chapter | Write minimal reference implementation; tag as `[!compiler] Reference Implementation` |
| Complex diagrams in slides | Recreate as Mermaid; if too complex, add `![Diagram: description]` placeholder |
| Wrong source mapping in brief | Document in Compiler's Note at chapter start; do not silently follow incorrect pointers |
| "Scribe" PDFs that are slide copies | Treat as slide duplicates; no `[!scribe]` callouts unless genuine student notes exist |
| Exam questions with no answer key | Flag in Compiler's Note; provide your reading as `[!compiler]` with "no answer key in repo" notice |

---

## 7. Quality Gates Checklist

| Check | Tool / Method |
|-------|--------------|
| All slides covered | `manifest.csv` vs chapter content |
| Math renders in Obsidian | `$...$` / `$$...$$` (no backtick math) |
| Pseudo-code clarity | Read-through: algorithmic steps clear, comments explain key ops |
| Voice fidelity | Spot-check 3 chapters vs transcripts |
| Terminology consistency | Grep for variants ("self-attention" vs "Self-Attention") |
| No broken links | `markdown-link-check` |
| Diagram placeholders | Mermaid/ASCII where slides had figures |
| Arithmetic verified | Scratch script run for every numerical claim |
| Exam questions mapped | Table at chapter end; unanswered flagged |
| Source mismatches logged | COMPILATION_LOG.md updated |

---

## 8. COMPILATION_LOG.md Pattern

Maintain a running log of every compilation decision:
```markdown
## Chapters 11-14 — Augmentation; Multilingual/Multimodal; Responsible; Advanced, 2026-11-23

### Verification
Scratch script: Bradley-Terry equals sigmoid of reward gap and is shift-invariant in h(x); DPO gradient weight matches finite differences; PPO-clip values (A=±1, ρ=0.5, 1, 1.5); absmax INT8 example; double-quantization overhead 0.5 → 0.127 bit/param; 65B at 4 bit = 32.5 GB; adapter 49,152 vs 1,048,576; LoRA r=8, d=4096 = 65,536; GPT-3 r=4 on Wq,Wv ≈ 18.9M; temperature-softened targets. Line counts: Ch9 298, Ch10 253. No backtick math, no emoji.

### Source-mapping corrections to the brief
| Brief said | Reality | Action |
|---|---|---|
| Ch11 from NPTEL lec10 (RAG), lec13 (tools), lec28 (agents) | lec10 = CNN/RNN, lec13 = decoding, **lec26-28 = knowledge graphs**. No transcript or slides on RAG, tools, agents. IIT-D 16.x/18.x are **reading lists only** | KG sections real (`[!lecture]`/`[!slides]`); RAG, RAGAs, tools, agents are `[!compiler]` from my knowledge |
| Ch11 slides Lec_29/30/31, IIT-D 9, EndSem Q0(b), Q2 | Lec_29-31 = PEFT, quantization, residual stream; IIT-D 9 = tokenization; Q0(b) = WordPiece, Q2 = alignment | Only EndSem Q0(e) (TALM) used |
| Ch12 from lec20, lec27, Lec_28 | lec20 = HuggingFace; lec27/Lec_28 = KG completion, TransE/RotatE. IIT-D 17.x = reading lists | Real: lec22 (7% non-English, GPT-3 BLEU), lec1 (XLM), Lec_36 (cultural bias) |
```

This log is the single source of truth for "why did we do it this way" questions later.

```
LLM_Course/
├── INDEX.md                    # Course map, prerequisites, how to use
├── VOICE_GUIDE.md              # Style protocol
├── COMPILATION_LOG.md          # Decisions, conflicts, gaps
├── GLOSSARY.md                 # Terms + notation
├── CHEAT_SHEETS/               # One-pagers
├── PAPER_INDEX.md              # All cited papers
├── Part_I_Foundations/
│   ├── Ch01_Recap_Foundations.md
│   └── exercises/
├── Part_II_Neural_Foundations/
│   ├── Ch02_Recap_Neural_Foundations.md
│   └── exercises/
├── Part_III_Transformers/
│   ├── Ch05_Attention_Mechanics.md
│   ├── Ch06_Transformer_Architecture.md
│   ├── Ch07_Efficient_Attention.md
│   └── exercises/
├── Part_IV_Pretraining/
│   ├── Ch08_Pretraining_Objectives.md
│   └── exercises/
├── Part_V_Finetuning_Alignment/
│   ├── Ch09_Instruction_Tuning_RLHF.md
│   └── exercises/
├── Part_VI_Augmentation/
│   ├── Ch10_RAG_Agents.md
│   ├── Ch11_Tool_Use_KG.md
│   └── exercises/
└── Part_VII_Responsible_Frontier/
    ├── Ch12_Bias_Hallucination.md
    ├── Ch13_Model_Editing.md
    ├── Ch14_Interpretability_SelfEvolving.md
    └── exercises/
```

---

## 9. Known NPTEL LLM Course Mapping (106102576)

| Week | NPTEL Lectures | Slide Decks | Topics |
|------|----------------|-------------|--------|
| 1 | lec1, lec2 | Lec_1, Lec_2 | Course Intro, NLP Pipeline, Recent Advances |
| 2 | lec3, lec4 | Lec_3, Lec_4 | Statistical LMs, Smoothing, Evaluation |
| 3 | lec5 | **MISSING Lec_5**, Lec_6.ipynb | Deep Learning Basics, Perceptron, MLP, CNN |
| 4 | lec6, lec7 | Lec_7, Lec_8 | Word Embeddings (Word2Vec, GloVe, FastText), Tokenization |
| 5 | lec8, lec9 | Lec_9, Lec_10 | Neural LMs: RNN, LSTM, GRU, Seq2Seq, Attention |
| 6 | lec10, lec11 | Lec_11, Lec_12 | Transformers: Self-Attention, Encoder/Decoder, Positional Encoding |
| 7 | lec12, lec13 | Lec_13, Lec_14 | Efficient Attention (KV-cache, MQA/GQA, RoPE, Residual Stream) |
| 8 | lec14, lec15 | Lec_15, Lec_16 | Pretraining: BERT, GPT, T5, Scaling Laws |
| 9 | lec16, lec17 | Lec_17.ipynb, Lec_18 | Fine-tuning, Instruction Tuning, RLHF, DPO, PEFT |
| 10 | lec18, lec19 | Lec_19, Lec_20.ipynb | RAG, Tool-use, Agents, Knowledge Graphs |
| 11 | lec20, lec21 | Lec_21, Lec_22 | Long Context, Parameter-efficient Adaptation, Interpretability |
| 12 | lec22–lec28 | Lec_23–Lec_36 | Modern LLMs, Bias, Hallucination, Editing, Self-evolving, Ethics |

*Note: Advanced course (ELL881/AIL821) presentations 1–40 map to deeper versions of these topics plus MoE, KV-cache internals, model editing, mechanistic interpretability.*