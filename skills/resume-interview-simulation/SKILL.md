---
name: resume-interview-simulation
description: Resume roast and interview question tree for prep.
version: 1.0
author: Hermes Agent
license: MIT
tags: [resume, interview, career, obsidian, canvas]
related_skills: [latex-resume-build, obsidian]
---

# Resume Interview Simulation

## When to Use

Use when the user asks to:
- Analyze their resume from a hiring manager / recruiter perspective
- Perform a "resume roast"
- Generate interview questions from their CV
- Prepare interview-ready material from a resume
- Simulate an interview based on their resume

Specify the persona explicitly: seniority level, company type (startup / mid-tier / FAANG / GCC), and salary bracket. The depth and focus of the analysis shifts with each.

## Workflow

### Step 1: Read the resume

Read the resume file. Prefer the LaTeX source (`.tex`) over the compiled PDF when both exist — it exposes section structure, project descriptions, and tech stack listings in raw form. If only PDF exists, read it directly.

Check for multiple versions on disk (e.g. an "editing" copy, an Obsidian vault copy). Use the most recent / most complete one, and note any discrepancies between versions.

### Step 2: Cross-reference with actual code

Before analyzing, check whether the projects on the resume exist on the user's GitHub. If a GitHub link is available, scan the actual repos — the analysis is only as good as the ground truth. Prefer `raw.githubusercontent.com` direct reads over the GitHub API when the API is blocked.

Cross-reference the resume's claims against the code:
- Does the tech stack listed match what's actually in the repo?
- Are project descriptions accurate, or do they overstate?
- Is there a project on the resume that doesn't exist in the repo (or vice versa)?

### Step 3: Adopt the hiring manager persona

The user will specify a persona. Encode it explicitly in the output header. The persona drives what gets probed:

| Persona dimension | Effect on analysis |
|---|---|
| Seniority ( Lead / Manager / CTO ) | Lead probes technical depth; Manager probes team fit and communication; CTO probes vision and judgment |
| Company type ( product startup / mid-tier product / FAANG / GCC ) | Startup probes ownership and breadth; mid-tier probes fundamentals and reliability; FAANG probes DSA depth; GCC probes process and communication |
| Salary bracket ( 9-14 LPA / 15-25 LPA / 25+ LPA ) | Lower bracket cares about can-you-build; mid cares about fundamentals + growth; high bracket cares about depth + problem-solving under pressure |

### Step 4: Resume roast — honest critique

Generate two sections:

**Strengths** — what signals competence, ownership, uniqueness. Be specific: not "good projects" but "captive portal tool has real users, cross-platform service architecture, and is open-source with an active GitHub repo."

**Weaknesses to fix** — what would hurt in an interview. Be direct:
- CGPA weed-out flags and how to mitigate them
- Resume discrepancies (e.g. "400+ DSA" when actual is 634 — update before interviewing)
- Projects that are forked/studied rather than built from scratch (reframe or remove)
- Missing self-awareness (no "what would you improve" for any project)
- Extracurriculars with no bullets (leave free signal on the table)
- Missing "what I'm looking for" signal (recruiters want to know your interest direction)
- Undersold bullets (reframe trivial-sounding tasks as real infrastructure improvements)

### Step 5: 3-level question tree per project / tech stack / internship

For EVERY project, tech stack item, and internship on the resume, generate three levels:

**Level 1 — Implementation & Tech Stack Choices**
- Walk through the project: what it does, why it was built
- Why this tech stack? Why not alternatives?
- Key architectural decisions and tradeoffs
- Specific implementation details the candidate should know cold

**Level 2 — Edge Cases, Failures, Bugs, "How Do I Know You Didn't Copy"**
- Edge cases: what happens when X goes wrong?
- Failure modes and how they were handled
- Bug stories: the hardest bug hit and how it was fixed
- The "how do I know you didn't copy" question — prepare the honest answer
- Security, XSS, CSRF, auth — be specific about what was implemented

**Level 3 — Concurrency, DB Optimization, CS Fundamentals, Response Story**
- Concurrency / race conditions / threading
- Database indexing, optimization, transactions, ACID
- OS fundamentals relevant to the project (event loop, services, processes)
- REST vs WebSockets, HTTP deep dive
- The "Response Story" — a real challenge faced and how it was resolved (STAR format)
- What would you improve if you had more time?

### Step 6: Honesty strategy for AI-assisted or older projects

If any project was built with AI assistance or is older enough that the candidate may not remember every line:

- **Recent projects the candidate knows deeply** = WIN projects. Go deep on every line, every decision, every tradeoff. These are the projects to steer conversation toward.
- **Older or AI-assisted projects** = RISK projects. Prepare the honest pivot: "I'd need to look at the exact code to give line-by-line detail, but here's what I remember about the architecture and why I made those choices..." Then discuss design, not exact code.
- **Never fake familiarity.** Interviewers respect honesty about what you don't remember more than a failed attempt to bluff.

### Step 7: Behavioral STAR stories

Prepare 2-3 STAR-format stories that cover:
- **Ownership** — a project you built because you needed it, that real people use
- **Teamwork / conflict** — working in a team, aligning on decisions, handling disagreement
- **Learning something difficult** — diving deep into a new area, reproducing research, mastering a hard concept

Each story: Situation → Task → Action → Result → Lesson.

### Step 8: Write the text guide

Write the full analysis to a markdown file in the user's workspace (typically the Obsidian vault CAREER directory). Structure:

```
# Resume Roast & Interview Deep Dive Simulation
## [Name] — [College], [Major]
### [Persona]

---                         # PART A: RESUME ROAST
---                         # PART B: 3-LEVEL QUESTION TREE
---                         # PART C: WHAT THE RECRUITER WANTS
---                         # PART D: HONESTY STRATEGY
---                         # PART E: QUESTIONS TO ASK THEM
---                         # PART F: QUICK-FIRE DRILL
---
```

### Step 9: Generate the Obsidian Canvas visualization

Write a companion `.canvas` file to the same directory. Obsidian Canvas files are JSON with two top-level keys:

```json
{
  "nodes": [...],
  "edges": [...]
}
```

**Node format:**
```json
{
  "id": "unique-id",
  "type": "text",
  "x": <number>,
  "y": <number>,
  "width": <number>,
  "height": <number>,
  "text": "markdown content",
  "color": "hex-color"
}
```

**Edge format:**
```json
{
  "fromNode": "parent-id",
  "toNode": "child-id",
  "label": "relationship label",
  "fromEnd": "bottom",   // connector end on source node: top|bottom|left|right|none
  "toEnd": "arrow"       // connector end on target node: top|bottom|left|right|arrow|none
}
```

**Layout rules:**
- Use absolute coordinates (not relative)
- Space nodes so they do NOT overlap — calculate y-offsets per branch
- Parent nodes connect to child follow-ups via edges
- Color-code by category (projects, skills, behavioral, roast)
- Root node at top center; branches spread downward
- Keep labels concise — the canvas is a navigation aid, not the full content (that's in the .md file)
- **Edge connector ends:** every edge needs `fromEnd` and `toEnd` (e.g. `fromEnd: "bottom"`, `toEnd: "top"`). Missing these fields makes edges invisible in Obsidian. Use `none` when a connector attaches to a named port or should render without a connector end.

### Step 10: Verify both files written

Confirm both files exist with `ls -lh` and report sizes to the user.

## Pitfalls

- **Don't package a person's journey as their interview story.** Analyze what they actually said or displayed in their interviews — the specific questions, the specific answers, the specific moments. A career summary is not an interview story.
- **Don't skip the code cross-reference.** Analyzing a resume without checking the actual GitHub repos means you're analyzing the resume's claims, not ground truth. Discrepancies between resume claims and code are themselves interview-material.
- **Don't sugarcoat the roast.** The value of a resume roast is the honest critique — what would actually hurt in an interview. Soft-pedaling weakens the output.
- **Don't generate a flat list of questions.** The 3-level tree structure (Implementation → Edge Cases → Fundamentals) is what makes this useful — it mirrors how real interviews deepen.
- **Canvas coordinates must not overlap.** Calculate y-offsets per branch. Overlapping nodes make the canvas unreadable.
- **Don't forget the honesty strategy.** If the candidate built projects with AI assistance or has older projects they may not remember, the skill must include the pivot language for handling "walk me through this code" questions honestly.
- **Check for resume discrepancies before the interview.** "400+ DSA problems" when the actual LeetCode profile shows 634 is the kind of thing a sharp recruiter catches. Flag these in the roast and tell the user to fix them.

## References

- [[canvas-format]] — Obsidian Canvas JSON format reference with node/edge schemas and layout rules

## Project Deep-Dive Interview Guide (Code-First Analysis)

When the user asks for an interview guide based on **actual project code** (not just a resume), follow this extension. This is a separate workflow from the resume-based analysis above.

### Step 1: Inventory the Codebase

Map the project structure before writing anything:

```bash
find <project_root>/src -type f \( -name "*.py" -o -name "*.js" -o -name "*.jsx" -o -name "*.json" -o -name "*.yaml" \) | sort
```

Read the key files in priority order:
1. `README.md` / `main.py` / `app.py` — entry points and architecture
2. Core logic files (e.g., `retrieval.py`, `ingest.py`, `config.py`)
3. Frontend entry points (`App.jsx`, `main.jsx`)
4. Dependency manifests (`package.json`, `requirements.txt`, `pyproject.toml`)
5. Deployment configs (`Dockerfile`, `ecosystem.config.js`, `nginx.conf`)

### Step 2: Extract the Technical Narrative

For each major component, answer:
- **What does it do?** (one sentence)
- **Why this technology?** (the justification — this is what interviewers probe)
- **What's the non-obvious design choice?** (the thing that looks like a bug but is intentional)
- **What conflict or constraint shaped it?** (real stories for HR rounds)

### Step 3: Generate the Guide Structure

A project deep-dive interview guide should have these sections:

| Section | Content |
|---------|---------|
| **Short Walkthrough** | 30-45 second pitch: what it does, who it's for, key differentiator |
| **System Architecture** | ASCII pipeline diagram + flow explanation |
| **Technology Stack Justifications** | Table: technology → purpose → why not alternative |
| **Common Technical Questions** | 5-10 questions with detailed answers (retrieval, scaling, security, design) |
| **Grilling Questions** | 3-5 advanced questions that test depth beyond surface knowledge |
| **HR Questions + Stories** | 5-10 behavioral questions with concrete STAR-format responses |
| **Conflict Resolution Stories** | 2-3 stories of real team conflicts that shaped the design |

### Step 4: Write Conflict Stories from Code Artifacts

Every non-obvious code choice is a potential conflict story. Look for:
- **Workarounds** (e.g., `# TODO: remove this hack` → a compromise that was necessary)
- **Unusual configurations** (e.g., `do_ocr = False` → a deliberate trade-off with stakeholder pushback)
- **Custom post-processors** (e.g., `ChronologicalNodeSorter` → a heuristic that beat a ML model)
- **Security/privacy constraints** (e.g., `HF_HUB_OFFLINE = "1"` → a compliance requirement)
- **Commented-out code** (e.g., `# allow_origins=["*"]` → a security decision that was debated)

For each artifact, write the story in this format:
1. **The trigger** — what problem forced the decision
2. **The two camps** — who argued for what
3. **The compromise** — what was actually built
4. **The outcome** — what happened, what was learned

### Step 5: Pipeline Diagrams

Always include an ASCII art pipeline diagram showing:
- Data flow from source to output
- Each major component with its technology
- Decision points (where branching occurs)
- The "interesting" part (where the non-obvious design lives)

### Step 6: Save to Repo Root

Save the guide as `<PROJECT_ROOT>/INTERVIEW-DEEP-DIVE-GUIDE.md` — at the repo root, not buried in a subdirectory. This makes it discoverable for interview prep.

## Output

Two files in the user's workspace (typically `~/Documents/Obsidian Vault/CAREER/`):
1. `interview-deep-dive.md` — the full text guide
2. `interview-tree.canvas` — the Obsidian Canvas navigation tree

For project code analysis, the guide is saved at the project root as `INTERVIEW-DEEP-DIVE-GUIDE.md` and a copy linked in the Obsidian vault under `CAREER/Projects-Deep-Dive/<ProjectName>/`.
