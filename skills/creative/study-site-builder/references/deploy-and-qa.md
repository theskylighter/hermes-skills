# Deploy & QA Reference

## GitHub Setup

```bash
# In the site directory
git init
git add -A
git commit -m "Scaffold: course title"

# Create repo and push
gh repo create owner/repo-name --public --source=. --push
```

**Author config (run once):**
```bash
git config user.name "Your Name"
git config user.email "you@example.com"
```
*No `Co-Authored-By` trailers — keeps GitHub contributors clean.*

## Vercel Deployment

### First Deploy
```bash
cd web
vercel --prod --yes
```
Links the repo automatically if `vercel.json` exists.

### Auto-Deploy on Push
- Vercel project linked to GitHub repo
- Every push to `main` triggers production deploy
- Preview deploys for PRs

### Vercel Config (`vercel.json`)
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite",
  "rewrites": [
    { "source": "/(.*)", "destination": "/index.html" }
  ]
}
```

## QA Checklist (Run Before Every Deploy)

### 1. Content Validation
```bash
python tools/sitegen.py check
```
- All code examples compile & output matches `output` blocks
- All math spans parse without KaTeX errors

### 2. Browser Tests
```bash
cd web && npm run test
```
Runs Playwright smoke tests (33 checks):
- Desktop: sidebar scroll, toc scroll-spy, collapse/expand, theme, copy buttons
- Mobile: drawer open/close, no horizontal scroll, 61 pages
- Console: zero errors on all pages

### 3. Local Preview (Mandatory)
```bash
cd web && npm run dev
# Open http://localhost:4173
```
- Check home page, 1 lesson per chapter
- Verify math renders, callouts styled, progress bar appears on mobile
- **User must confirm the feature works on localhost before any push/deploy**

### 4. Live Verification
```bash
# After vercel deploy
curl -s -o /dev/null -w "%{http_code}\n" https://your-site.vercel.app
# Should return 200
```

## Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| `vercel deploy` blocked by auto mode | Run `vercel --prod --yes` manually, or add Bash permission rule |
| Playwright Chrome not found | Install: `npx playwright install chromium` |
| Math not rendering | Check `katex` in `package.json`, `katex.min.css` imported |
| Progress bar not showing | Check breakpoint (1200px) matches `.toc-aside` media query |
| Brand name too long on mobile | Ensure `.brand` has `flex:1; min-width:0; overflow:hidden; text-overflow:ellipsis` |
| `Co-Authored-By` in commits | Never add; configure git user.name/email only |
| Excalidraw build fails: CSS import | Use `import "@excalidraw/excalidraw/index.css"` — deep paths (`dist/dev/index.css`, `dist/excalidraw-assets.css`) fail |
| Excalidraw TypeScript: `ExcalidrawElement` not found | Import from `@excalidraw/excalidraw/dist/types/excalidraw/element/types` |
| Excalidraw props: `onLoad` not recognized | Use `excalidrawAPI` prop instead |
| Excalidraw `UIOptions` invalid fields | Only `canvasActions`, `tools`, `welcomeScreen`, `dockedSidebarBreakpoint` are valid |
| Local PDF links in lesson | Replace with arXiv/DOI/official URLs — user rejects local file downloads |

## Updating the Template

When you add features to a site, sync back to template:

```bash
# From site directory
cp web/src/components/ReadingProgress.tsx ~/.claude/skills/study-site-builder/assets/template/web/src/components/
cp web/src/components/Layout.tsx ~/.claude/skills/study-site-builder/assets/template/web/src/components/
cp web/src/styles.css ~/.claude/skills/study-site-builder/assets/template/web/src/styles.css
```

Then update `assets/template/content/site.json` default brand if needed.

## Mobile Testing Checklist

- [ ] Menu button visible (≥40px touch target)
- [ ] Drawer opens from left, backdrop visible
- [ ] Page scroll locked while drawer open
- [ ] Escape/backdrop tap closes drawer
- [ ] Lesson select navigates + closes drawer
- [ ] No horizontal scroll on any page
- [ ] Progress bar appears (below 1200px)
- [ ] Brand truncates with ellipsis
- [ ] Console zero errors
