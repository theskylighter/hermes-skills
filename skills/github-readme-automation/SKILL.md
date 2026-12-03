---
name: github-readme-automation
description: "Automate GitHub README creation with screenshots and video."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, readme, automation, screenshots, video, browser]
    category: productivity
    related_skills: [github, cdp-browser-control]
---

# GitHub README Automation

**Use when:** You need a professional README with embedded screenshots/videos without manual work. The workflow opens your repo in browser, captures screenshots, generates content, and commits directly to GitHub.

## Core Workflow (always follow this order)

1. **Browser Launch** - Open GitHub repo in real browser
   ```bash
   # Use ReadmeBuddy (recommended)
   npx readmebuddy --url https://github.com/your-username/repo
   ```
   - Opens Chrome automatically
   - Waits for page to fully load
   - Captures full-page screenshots
   - Adds macOS frames/shadows for professional look

2. **Content Generation** - AI analyzes repo and creates README
   - Auto-detects tech stack from package.json/pyproject/etc.
   - Generates badges, quick start, features sections
   - Embeds captured screenshots with proper markdown
   - 100% free, no signup required

3. **Video Creation** (optional)
   - Convert README to cinematic promo video
   - 15s/30s/60s options
   - Host on Mux for instant sharing
   - Add to README as clickable thumbnail

4. **One-Click Deploy** - Commit directly to GitHub
   - Authenticate via GitHub CLI
   - Choose branch
   - Auto-commit with generated README
   - No copy-paste needed

## Tool Options

| Tool | Screenshot | Video | Auto-Commit | Cost |
|------|------------|-------|-------------|-----|
| **ReadmeBuddy** | ✅ | ✅ | ✅ | Free |
| **NovuTools** | ✅ | ❌ | ❌ | Free |
| **ReadmeAI** | ✅ | ❌ | ❌ | Free (local) |

## Pitfalls & Rules

- **Always capture screenshots before generating README** - ensures visual accuracy
- **Use real browser, not headless** - some CSS elements only render in actual browser
- **Commit to branch, not main** - prevents breaking production docs
- **Test video link before committing** - Mux links expire after 24h
- **Keep screenshots under 800px width** - GitHub README performance

## Quick Start (copy-paste)

```bash
# 1. Install tools
npm install -g readmebuddy gh

# 2. Run automation
readmebuddy --url https://github.com/your-username/repo \
  --screenshot-dir ./screenshots \
  --video-style tech \
  --commit-branch feature/readme-update

# 3. Verify and push
gh pr create --title "Auto-generate README with screenshots"
```

## References
- `references/readme-buddy.md` - Full ReadmeBuddy documentation
- `references/github-screenshot-tools.md` - Alternative screenshot methods
- `references/video-embedding.md` - GitHub video best practices
- `references/one-click-github-commit.md` - gh CLI deployment workflow

## Templates
- `templates/readme-minimal.md` - Clean, minimal style
- `templates/readme-full.md` - Comprehensive documentation

## Scripts
- `scripts/auto-readme.sh` - Full automation script
- `scripts/verify-video.sh` - Video link validation
- `scripts/github-commit.sh` - One-click commit helper
"