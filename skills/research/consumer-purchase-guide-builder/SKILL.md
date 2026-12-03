---
name: consumer-purchase-guide-builder
description: "Use when buying a big-ticket product in India."
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [purchasing, buying-guide, india, consumer-electronics, research]
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [purchasing, buying-guide, india, consumer-electronics, research]
    category: research
    related_skills: [multi-source-research, grounded-citations, tv-home-theatre-india-buyer]
---

# Consumer Purchase Guide Builder

For big-ticket consumer purchases where the buyer wants to be talked *into* the
right product, not handed a spec sheet: TVs and home theatre, audio, laptops,
monitors, appliances. Output is a **ranked decision document** with verified
prices, live stock, and local test-drive options.

## When to Use

- "Which [product] should I buy under Rs X in India?"
- "Compare [brand A] vs [brand B] for my room"
- "Give me the ultimate buying guide with links"
- Any request combining budget + room/use context + "trustworthy brands only"

Skip for a single-fact price check. For TV-specific display technology depth,
see `tv-home-theatre-india-buyer`; for TVs *and* soundbars in India this skill
carries the method that applies generally.

## Procedure

**① Take the brief, and bound the gaps.**

Budget (split across items), room/environment, primary use, brand constraints.
Ask these in ONE batched question, then move on — do not iterate question by
question, and do not re-ask a question the buyer already answered in prose.

**Missing answers get a hedge, not a re-ask.** No viewing distance → rank across
the size range and state which size suits which distance. Unknown sale timing →
give a "buy now" price and a "wait for sale" price. Ambiguous tech shorthand
(e.g. "RGB", "Mini LED") → brief the research to cover every plausible reading
and declare which one you assumed.

**② Disambiguate, don't block.** Buyer's jargon often maps to several real
products. Resolve inside the research phase and flag the assumption in the
writeup. Buyers prefer a documented assumption over a stalled guide.

**③ Fan out the research.** 6–8 workstreams is typical (per-category tech
survey, value tier, user reviews, availability/pricing, ownership/support).
Use the `multi-source-research` skill and open its parallel-agent-watchdog
reference for the resumable multi-agent sweep recipe, the child-brief
contract, and the watchdog cron that re-dispatches dead workstreams.

**④ Verify stock and demo per candidate.** This is a research output, never an
assumption. Check the retailer listings and the local chain's store page.

**⑤ Assemble the ranked deliverable.** Structure below.

## Deliverable spec

Required sections, in order:

1. **Buyer context recap** — stated back so they can catch a wrong assumption.
2. **Technology explainer** — including any nuanced question they raised,
   answered directly and early.
3. **Top 3 picks**, each with *why it wins* AND *why not the others*. The
   runner-up comparison is what makes a ranking credible.
4. **Full ranked table** of everything considered.
5. **Combined bundle** with total cost.
6. **"If the top pick is out of stock"** fallback — stock moves weekly.
7. **Store-visit checklist** so the in-person test is targeted, not random.
8. **Risks section** — wear, service, firmware support, price volatility.
9. **Explicit "not confirmed" list** — everything unverified, named.

### Non-negotiable columns

Stock and demo status are separate fields — never merged into a price cell.

| Column | Required value |
|---|---|
| Street price | Real current price + date checked |
| Stock | `IN STOCK` / `OUT OF STOCK` + retailer |
| Official local sale | `Official` vs `Import-only` (import-only = no local warranty) |
| Local demo | Which stores plausibly stock it, or `NOT CONFIRMED` |
| Link | Direct product URL, marked verified-fetch vs not |

**Out-of-stock models are excluded from the recommendation set** — list them
separately under "currently unavailable". A buyer who shows up to a shop and
finds a dead listing stops trusting the whole guide.

**"Not confirmed" is an acceptable answer; a wrong claim is not.** When a demo
cannot be confirmed, say `NOT CONFIRMED` and still include the model.

### Review discipline

Real user reviews only — Reddit, Amazon.in, Flipkart, YouTube, X. Exclude
gushy, no-negatives, identically-phrased reviews: they are astroturfed. Report
review COUNTS alongside sentiment so a 2-review "5 star" is not presented as
consensus. Distinguish manufacturer claims, independent lab tests, and owner
anecdotes.

### Never fabricate

Prices, URLs, review counts, and quotes must come from a page actually
retrieved. Mark anything unverified `UNVERIFIED`. One invented price discredits
the entire guide — the whole deliverable inherits the credibility of its
weakest number.

## Output format

Deliver **markdown AND PDF**.

Obsidian vault path for personal purchase guides:

```
~/Documents/Obsidian Vault/Buying Guides/<Topic>/
```

Use LaTeX delimiters (`$...$` inline, `$$...$$` display) for any math — never
backtick-wrapped Unicode symbols, which render as missing glyphs in Obsidian.

## Pitfalls

- **Do not stall on a question card.** A cancelled/timed-out card is not a
  refusal. If the buyer answers in prose or ignores the card, proceed and hedge.
- **Do not present a flat model list.** Unranked options push the decision back
  to the buyer and fails the request.
- **Do not merge stock status into price.** "₹89,999 (in stock at Croma)" and
  "₹92,000 (Croma, availability unconfirmed)" are different claims.
- **Do not let an import-only model's price sit in the same table as an
  officially-warranted one** without a column showing it.
- **Do not poll running agents with a status-list call in a loop** — it burns
  turns. Read log mtimes instead (see the sweep reference).
- **Do not run approval-gated network probes while work is in flight.** A
  blocked tool call stalls the parent and the buyer sees no progress.

## References

- `references/tv-panel-technologies.md` — TV panel tech primer: WOLED vs
  QD-OLED, grain vs shine, Mini-LED/MLA, RGB LED & RGB laser, India lineup notes.
