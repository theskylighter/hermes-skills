# Hermes Agent Skills

A curated collection of skills for [Hermes Agent](https://github.com/nousresearch/hermes-agent), covering software development, research, productivity, creative tooling, autonomous AI agents, devops, and more.

This repository contains **112** published `SKILL.md` files plus generated routing artifacts. It is a curated export of live local Hermes runtime skills: archives, virtualenvs, vendored `.git` trees, obvious credential artifacts, binary dependency outputs, and secret-like examples are excluded or sanitized during publication.

## Install Safely

Clone and validate first:

```bash
git clone https://github.com/shivam/hermes-skills.git
cd hermes-skills
python3 scripts/validate_skills.py
```

Install one reviewed skill:

```bash
mkdir -p ~/.hermes/skills/software-development
rsync -a skills/software-development/hermes-agent-skill-authoring/ \
     ~/.hermes/skills/software-development/hermes-agent-skill-authoring/
```

Bulk installs should be deliberate. Review the validation warnings and run a dry-run before copying into the runtime skill directory:

```bash
rsync -an skills/ ~/.hermes/skills/
```

Remove `-n` only after confirming the destination changes are intended.

## Categories

| Category | Skills | Notes |
|----------|-------:|-------|
| `apple/` | 4 | macOS, iOS, browser/CDP, Reminders, sandbox app data |
| `autonomous-ai-agents/` | 9 | Hermes, Codex, Claude Code, OpenCode, Copilot, computer-use, intelligent engagement |
| `btech-os-loop/` | 1 | BTech OS telemetry loop integration |
| `cdp-browser-control/` | 1 | Control visible Chromium via CDP |
| `company-guide-researcher/` | 1 | Targeted campus interview-prep guide builder |
| `creative/` | 13 | Art, diagrams, animation, design references, presentations |
| `cron-job-management/` | 1 | Debug Hermes cron jobs: status, logs, testing |
| `cron-scheduler/` | 1 | Schedule, run, and manage durable cron jobs in Hermes |
| `daily-task-management/` | 1 | Manage daily plans, logs, drift, and adaptive nudges |
| `devops/` | 4 | GPU memory guard, SDLC review, sysaudit, systemd user daemons |
| `discord-api-posting/` | 1 | Send Discord messages via API |
| `discord-quiz-integration/` | 1 | Add Discord poll+reveal to daily quiz cron scripts |
| `document-processing/` | 1 | Technical markdown formatting |
| `document-restructuring/` | 1 | Reorder and merge sections in large markdown docs |
| `email/` | 2 | Inbox triage, Himalaya CLI (IMAP/SMTP) |
| `github-readme-automation/` | 1 | Automate GitHub README creation with screenshots and video |
| `indian-fashion-buyer/` | 1 | Indian fashion and clothing buying assistant |
| `interview-prep/` | 1 | Interview prep from resume |
| `latex-resume-compilation/` | 1 | Compile LaTeX resumes under tectonic/XeTeX |
| `latex-tectonic/` | 1 | Compile LaTeX with tectonic/XeTeX, Beamer template matching |
| `life-coach/` | 1 | Guide user-led coaching for personal goals and decisions |
| `media/` | 4 | GIF search, image OCR, audio spectrograms, YouTube content |
| `niri-computer-use/` | 1 | Control Niri Wayland compositor session |
| `note-taking/` | 1 | Obsidian vault read/search/create/edit |
| `omniroute-web-backend/` | 1 | Route Hermes web search/extract via local OmniRoute gateway |
| `personal-life-coach/` | 1 | Personal AI life coach & tracking system |
| `productivity/` | 20 | Airtable, Box, career pivot, discount codes, docs, financial, Google Workspace, itinerary PDF, maps, meetings, Microsoft Office, Notion, PDF, places wishlist, PowerPoint, price monitor, Teams meetings, weekly review, xlsx |
| `research/` | 9 | Academic course material, defense guide, arXiv, competitor news, consumer purchase guide, daily research brief, grounded citations, LLM wiki, multi-source research |
| `resume-interview-simulation/` | 1 | Resume roast and interview question tree for prep |
| `self-improving-briefing/` | 1 | Self-improving research briefing agent |
| `social-media/` | 1 | X/Twitter via xurl CLI |
| `software-development/` | 15 | C++ design patterns, codebase inspection, dogfood, GitHub, skill authoring, DOM inspection, Node debugging, OOAD projects, Python debugpy, reverse engineering, code review, simplify code, spike, systematic debugging, TDD |
| `subject-primer-builder/` | 1 | Targeted exam-prep primer for any university course |
| `travel/` | 3 | Google Places, Google Weather, Indian trip planner |
| `tv-home-theatre-india-buyer/` | 1 | TV and home theatre buying guide for India markets |
| `vox-reel-maker/` | 1 | Create Vox-style animated reels with Claude |
| `web/` | 1 | Blocked page recovery (403/429, paywall, WAF, bot wall) |
| `web-form-automation/` | 1 | Web form automation pitfalls and best practices |
| `youtube-watchlater-reminder/` | 1 | Weekly YouTube Watch Later playlist digest to Discord |

## Safety Model

- Treat external skills and scripts as untrusted until reviewed.
- Do not execute installer scripts, package installs, browser automation, MCP servers, credential setup, trading/funds workflows, or destructive commands just because a skill mentions them.
- The validator checks common metadata errors and obvious secret literals. It does not prove that a skill is safe or up to date.
- Some skills contain commands that write to `~/.hermes`, `~/.config`, browser state, MCP config, or service credential stores. Read those files before use.
- See [SECURITY.md](SECURITY.md) for the repository security policy and publishing checklist.

## Maintenance

Run validation before every commit:

```bash
python3 scripts/validate_skills.py
```

The validation script checks:

- every `SKILL.md` has YAML-style frontmatter with `name` and `description`
- duplicate frontmatter skill names as warnings; route keys remain authoritative
- generated routing index parity with the published `skills/` tree
- embedded `.git` repositories under `skills/`
- common literal secret patterns
- warning-level risk patterns such as package installs, pipe-to-shell commands, persistence hooks, credential setup, and dynamic execution

Refresh the repository from the local Hermes runtime:

```bash
python3 scripts/sync_publishable_from_runtime.py --apply
python3 scripts/validate_skills.py
```

Use strict mode when curating a low-risk subset:

```bash
python3 scripts/validate_skills.py --strict
```

## Skill Format

Each skill follows a standard format:

```markdown
---
name: skill-name
description: What this skill does
tags: [tag1, tag2]
---

## Triggers
When to load this skill

## Steps
1. Do this
2. Do that

## Pitfalls
- Watch out for X
- Avoid Y

## Verification
How to verify it worked
```

## Contributing

1. Fork this repository
2. Create or update a skill following the format above
3. Run `python3 scripts/validate_skills.py`
4. Submit a pull request

## License

See license and attribution notes in individual skill folders when present. Do not assume third-party references, generated examples, or copied upstream material share the same license unless the folder says so explicitly.

## Acknowledgments

- [Hermes Agent](https://github.com/nousresearch/hermes-agent) — The AI agent framework
- [Anthropic Cybersecurity Skills](https://github.com/anthropics/cybersecurity-skills) — Security research skills
- Community contributions and feedback