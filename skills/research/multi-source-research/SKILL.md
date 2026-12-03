---
name: multi-source-research
description: "Multi-source research: fan out, verify 3+, synthesize."
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Grounding, Sources, Verification, Multi-source, Sweep]
    category: research
    related_skills: [grounded-citations, web]
---

# Multi-Source Research Sweep

Use when a task needs findings verified across diverse origins (official docs, community reports, code, video).

## When to Use

- Research questions with >1 valid answer source
- Deliverables that synthesize claims from sources into a guide/report
- Tasks where community-reported data must be cross-checked against official docs
- Anything where a single source could be stale, biased, or incomplete

Skip when the task is a quick fact check — use `grounded-citations` for mechanics; this skill owns the **strategy**.

## Prerequisites

- `grounded-citations` skill installed + its `scripts/sources.py` ledger
- Search backend configured via `hermes tools` (have a fallback ready — see Pitfall: provider-403)
- Optional: `reddit-reading`, `rss-feeds`, `youtube-content` for platform diversity

## Procedure

**① Scope to a 3-source minimum.**
Define what a verified claim needs: 1 authoritative source (official docs/API), 1 community source (candidate reports / forums), 1 corroborating source (code/repo or independent report). If a claim has only 1 source, flag it `[unverified]` and keep digging.

**② Fan out in parallel.**
Launch all source-type searches in one batch — never chain serially:

| Priority | Source type | Why | Route |
|----------|-------------|-----|-------|
| 1 | Official docs / site | Authoritative | `web_extract` / `curl` canonical URL |
| 2 | Community reports | Real-world evidence | `web_search` (Glassdoor/GFG/Blind/reddit) |
| 3 | Code / repo | Concrete proof | `terminal` with `gh search` or GitHub grep |
| 4 | Discussion / video | Context / nuance | `reddit-reading` / `youtube-content` |

Batch all four into one `tool_call` block. For N sub-questions: one batch per sub-question, not one call per source.

**③ Register sources at retrieval time.**
After each fetch, immediately call `sources.py add` (or `sources.py ingest` on tool JSON). Never register from memory after writing — reintroduces hallucinated URLs.

**④ Synthesize source-per-claim.**
Cite each claim inline. When sources conflict, present both readings with their own ids and weight them (official doc over community report). Flag gaps: `"no source found for X"` instead of smoothing over.

**⑤ Verify thresholds.**
`sources.py verify <draft> --min-coverage 0.5`. Read warnings even on exit 0.

## Decision Table: Source Priority by Question Type

| Question type | 1st source | 2nd source | 3rd source | Common pitfall |
|---------------|-----------|-----------|-----------|----------------|
| Company process / OA | Official careers site | Candidate reports (GFG/Glassdoor) | Off-campus blogs | Using only blogs — no official cross-check |
| Technical fact (API, flag) | Official docs | GitHub source / RFC | Community Q&A | Accepting SO answer as truth without doc |
| Salary / offer data | Company report | Blind / Levels.fyi | Employee LinkedIn | Self-selection bias in public reports |
| Coding question pool | GitHub repo / LeetCode | Candidate write-ups | GFG practice sets | Stale platform (CoCubes vs HackerRank) |

## Research Methodology (3-phase synthesis)

**Phase 1 — Recon (immediate).** Wide net: official careers page + 3 community reports + 1 off-campus write-up. Extract: stages, platform names, question types, timing.

**Phase 2 — Cross-check (integration).** Look for contradiction. Does the official site mention a "Values Assessment" that candidate reports don't? When sources disagree, tag the discrepancy explicitly rather than averaging.

**Phase 3 — Triage (advanced).** Prioritize depth on high-impact items (coding questions, values assessment, CTC). Demand 3+ confirming sources; secondary logistics need only 1–2.

## Pitfalls

- **Reddit bot block.** Reddit blocks automated access at the network level (datacenter IPs) via Cloudflare — returns a "network security" block page (sometimes with 🐴 title) for all methods: direct site, old.reddit.com, JSON API (.json endpoint), and different subdomains. This is not a per-page block or a user-agent check. Once blocked, all Reddit access methods fail identically. Workaround: use alternative sources for the same data (Medium articles, GitHub repos, DevsUnite, Programming Pathshala, Blind, LinkedIn posts, Quora).
- **Reddit archive API that still works.** `https://api.pullpush.io/reddit/search/submission/?subreddit=<sub>&q=<query>&size=100&after=<epoch>` returns full post JSON (`title`, `selftext`, `created_utc`, `permalink`); swap `search/submission/` for `search/comment/?link_id=<t3_id>` to read a thread's comments. This is the single highest-yield route for campus-placement question banks — most concrete "questions I got" text lives in the comments, not the posts. Browser tool on reddit.com also fails (JS challenge wall). One JSON object per line, so parse line-by-line and guard with try/except (multi-line selftext breaks naive `json.loads` per line). Reddit content that was accessible before the block tightened should be treated as primary-source data and used directly; don't retry after the block is confirmed.
- **Diagnose the gap class before recommending a tool.** For any "help me with X" request, separate the sub-problems first and answer the one they actually have. A user who asks to have a research paper explained may need narrative (what problem, what contribution), derivation (the paper jumps step 3 → step 7, I can't see the algebra), or symbol lookup (what is this, where is it defined). Recommending a summarizer for a derivation gap fails and fails again on the next tool suggested, because the summary reproduces the same jump — it optimizes for the conclusion, not the steps. Ask which one, or state which you assume and why.
- **Summarizers cannot fill derivations; bounded equation-to-equation prompts can.** For the derivation gap specifically, quote the two expressions and ask for every intermediate step, each named identity, and the symbol's definition. Add an explicit "don't skip steps even if they seem obvious" — models compress algebra by default because they assume a competent reader, and that instruction is load-bearing, not politeness. Purpose-built inline explainers help but vary in precision and are often paywalled. Notation degrades under translation: keep math in standard LaTeX and technical terms untranslated, or symbols get paraphrased into words and the binding is lost.
- **Packaging journey as interview story.** When researching "people like me who made it," a candidate's career summary (titles, salary timeline, company names) is NOT interview depth. Interview depth is what they were asked, what they answered, what projects they drilled into, what they said in the room. Always extract the interview transcript depth — the actual questions and answers — not just the career arc. A salary journey without the interview content is a packaged summary, not research.
- **A delegated agent's summary is a secondary source, not a verified finding.** Subagents characterise entities by reputation ("a well-regarded 8-week course", "a popular framework") and that characterisation is usually copied from blog roundups rather than measured. Before a delegated claim reaches a user-facing artifact, re-verify its load-bearing specifics at the primary source — pull live `gh api repos/<owner>/<name>` for stars, forks, licence, creation and last-push date rather than trusting prose. A repo presented as community-validated can be a company course-companion with one star and zero forks, and an expert reviewer catches that instantly. The same sweep typically turns up roundups citing stale counts and repos that 404 — which is itself the reason to check.
- **Seed a retried delegation with what you already learned.** When a research subagent dies on a transient upstream error, re-dispatch passing your partial findings in `context` so it verifies and extends rather than redoing the sweep from zero — and so its corrections land against your existing draft rather than a fresh one.
- **Single-source synthesis.** Writing a claim from 1 community report = rumor. Demand a confirming source for anything a user will act on.
- **Platform drift.** Recruitment platforms change (CoCubes → HackerRank → HireVue). Date-tag every claim; present the most recent confirmed platform as current.
- **Provider-403.** When the `web_search` backend itself returns 403/401 (not a blocked page, but the search engine), do NOT retry. Switch backend via `hermes tools` config and re-run. Diagnose: all queries fail identically = backend; one URL fails = target.
- **Opinion ≠ measurement.** A Reddit thread is evidence users report something, not that it is true. Pair with a primary source or label as sentiment.
- **Over-citing.** Max 3 ids per sentence.
- **Quoting search snippets.** A `web_search` description supports only what it literally says. `web_extract` the page when the claim needs the body.
- **Marketing-as-fact.** When researching a new product or technology, the company's own material is the primary source for WHAT they claim, not for whether the claims are true. Cross-check official claims against independent coverage; surface skepticism and limitations explicitly rather than defaulting to the marketing frame. A briefing that leads with the company's framing and never questions it is a puff piece, not a briefing.
- **Strip marketing language for comparison.** When briefing on a new AI product/technology for interview prep, translate the vendor's marketing terms into plain technical description, then compare against simpler alternatives the user could build or use instead (e.g. traditional ML classifier vs marketed "AI" classifier). The honest framing is: here's what it actually does, here's what a cheaper/simpler approach would do, here's what only this product offers. User intuitions that something "sounds like a costlier version of X" should be investigated, not dismissed — they often point at the real trade-off.
- **Empty or schema-rejected subagent finals are stalls, not results.** When a research subagent is dispatched with an `output_schema`, require its final response to be exactly that JSON contract; when validation rejects a final, have the child resubmit the corrected JSON instead of declaring the task failed. A final carrying no findings — just a header or empty summary — means the brief under-specified or the agent stalled; check the task log for progress and re-seed with partial findings before re-dispatching.
- **Fall back to web_search when web_extract returns empty content.** When `web_extract` returns empty results alongside a backend/upstream error (e.g. `OmniRoute upstream 'tavily-search' returned no content`), do not treat the target as empty or dead — fall back to `web_search` for the same target and treat the hit as the source until the page is re-fetched cleanly.

## Verification

```bash
python ~/.hermes/skills/research/grounded-citations/scripts/sources.py \
  verify report.md --min-coverage 0.5 --evidence
```

## GitHub API Alternatives

When `api.github.com` is blocked or rate-limited, raw file content is available via `raw.githubusercontent.com/<owner>/<repo>/<branch>/<path>`. See [[github-raw-scan]] for the full procedure.

## ## Long sweeps: make the fan-out resumable

When the sweep has more than ~4 workstreams or will run longer than 10 minutes,
do not rely on one `delegate_task` call surviving to the end — bind each child's
output to a file on disk, write a status-probe script, and add a watchdog cron
that reassembles the deliverable and re-dispatches only the dead workstreams.
Recipe, child-brief contract, and watchdog state machine:
`references/parallel-agent-watchdog.md`.

Two rules that matter most:

- **Every child brief carries a retry policy and a no-fabrication rule.** A
  child that hits a single transient 429 and gives up wastes the whole
  workstream; a child that invents one price ruins the deliverable. State both
  explicitly: wait 20–60s and retry up to 3x, then continue with partial data
  and mark gaps `UNVERIFIED`.
- **Liveness is log mtime, not the delegation status field.** A child can sit
  in `running` while its upstream connection is dead. Use the mtime of
  `~/.hermes/cache/delegation/live/<delegation_id>/task-N.log` — stale beyond
  ~25 minutes means re-dispatch that workstream, seeded with its partial
  findings.

See Also

- `grounded-citations` for the ledger mechanics and citation format
- `blocked-page-recovery` for when a fetch fails rather than a backend
