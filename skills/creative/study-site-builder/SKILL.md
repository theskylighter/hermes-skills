---
name: study-site-builder
description: Build an exam-ready study website from a syllabus using the ready React/Vite template with validated code examples, practice sets, and mock papers.
---

# Study site builder

Builds a documentation-style study site from a syllabus. It has two halves that work together:

- **Content work** (the part that takes judgement): plan the lessons, write them so a beginner genuinely understands, and prove the examples are correct.
- **A ready template** (`assets/template/`): Markdown to JSON exporter, a code-example validator, a React app with a sticky course sidebar, an "On this page" panel, collapsible panels, a phone drawer, dark mode, and a browser test suite.

The template exists so you spend your effort on the lessons, not on rebuilding the site.

## Quick start

```bash
python <skill-dir>/scripts/init_site.py <target-dir> --title "Course" --brand "Brand" --install
```

That copies the template, writes `content/site.json`, installs, exports and builds once to prove the scaffold works. `--git` also creates a first commit.

The scaffold contains **sample content** that you must replace. Before deleting it, read `<target>/content/lessons/01_1_anatomy.md`: it is a runnable showcase of every block the renderer supports. Then remove the samples, rewrite `content/course.json` and `content/lessons/index.md` (step 2 of `references/workflow.md` says what to keep), and write the real lessons.

## Workflow

Read `references/workflow.md` for the detail behind each step, and `references/lesson-format.md` before writing any lesson. Open `references/deploy-and-qa.md` when you reach step 6, and `references/template-guide.md` when you need to change how the site looks or behaves.

1. **Intake.** Get the syllabus (an image is fine: read it), the reference books, and the exam shape (marks, question types, how many days are left). Ask only for what you cannot infer; the exam pattern and the language of code examples are the usual gaps.
2. **Plan the course.** Convert the syllabus into chapters and one-concept lessons in *teaching* order, not syllabus order (later units often need earlier tools). Add the "connected topics" a student needs but the syllabus never names, and tag each lesson with the syllabus unit it serves. Put a practice set after every two or three chapters and a full mock paper at the end. Write this into `content/course.json`.
3. **Scaffold** with `init_site.py`.
4. **Write the lessons** to `content/lessons/<slug>.md` following `references/lesson-format.md`. The home page is `index.md`. Use the Write tool for files; long heredocs through the shell break on quotes and backticks.
5. **Validate everything** (see "Correctness" below), then run the browser tests.
6. **Publish** with `references/deploy-and-qa.md` (GitHub then Vercel), and confirm a push really produces a deployment.
7. **Iterate** on the user's feedback. If they say the content is too hard, the fix is almost always more plain-language theory and a problem-first opening, not shorter text.

Track the plan with a todo list; a 60-lesson course is long enough to lose the thread otherwise.

## What a good lesson is (the part users care about most)

The first version of the OOAD site was dense, definition-first reference notes. The user rejected it as "too tough to understand, almost no theory", and asked for the style of AlgoMaster's LLD course. That is the standard to hit:

- **Start from a problem the reader recognises**: bad code or a messy situation, and *what is wrong with it*. Then the idea in plain words, a real-world analogy, how it works step by step, code built up in small steps, what was gained, when to use it.
- **Teach, don't catalogue.** One idea per lesson, 4-10 minutes. A beginner should be able to follow without having seen the topic.
- **Always end with** an exam-ready definition, key takeaways, common mistakes, "how asked in exams", and 2-3 quick-check questions with hidden answers.
- **Write original explanations.** Learn the *structure* of good sources, never copy their text.

`references/lesson-format.md` has the exact anatomy, the Markdown dialect, and patterns for concept, pattern, diagram and process lessons.

## Correctness (non-negotiable)

Students will trust the page and copy the code, so a wrong example is worse than no example.

- **Run every program.** Put the program in a fenced block and the real output in an `output` block right after it; `python tools/sitegen.py check` compiles/runs them and fails on any mismatch. Never work an expected output out by hand: doing that produced wrong answers here (a character count was off by one, and a state machine's output was misdescribed) and the checker caught both.
- **Cross-check theory** against the user's reference books or authoritative sources before stating it as fact (definitions, rule names, notation). When you are unsure, say so or check; do not paper over it. Use web search for facts you cannot verify from the supplied material.
- **Render diagrams** and look at them. Hand-built SVGs hide arrowhead, label and overlap mistakes that only show on screen; screenshot them with headless Chrome and read the image. Do the same for the home page and one lesson per chapter even when there are no diagrams: tests prove behaviour, not that a page looks right.
- **If you cannot ask the user** (unattended run), proceed on explicit assumptions about the exam shape and code language, state them on the home page, and repeat them in your report.
- **Verify claims about the build.** "Deployed" means a deployment exists for that commit and the live site passes the browser tests, not that a command printed success.

## Design rules for the site

These came from the user's feedback and are already built into the template; keep them when customising:

- The left course sidebar must **keep its scroll position** while navigating (it lives in a layout route that never unmounts, and open chapters are remembered too).
- "On this page" is a **right-hand** panel with scroll-spy.
- Both panels **collapse to a slim rail** with the button in the panel header (the docs-site convention), and the choice persists. Collapsed panels stay mounted so scroll state survives.
- On phones the course list is a **slide-in drawer** opened from a top-bar menu button.
- **No emoji** anywhere in the UI or lessons. Icons are Lucide (ISC licence). Callout icons are CSS masks.
- Folder layout is source vs tooling vs web app vs build output; generated HTML or JSON is never committed.

## Interactive Diagrams with Excalidraw

**Use `@excalidraw/excalidraw` for interactive diagrams** (pan, zoom, export) instead of static SVG when the diagram benefits from exploration (e.g., timelines, architecture graphs).

### Integration Pattern

1. **Install**: `cd web && npm install @excalidraw/excalidraw roughjs`
2. **CSS**: `import "@excalidraw/excalidraw/index.css";` (uses package exports for dev/prod) — **do not use deep paths like `dist/dev/index.css` or `dist/excalidraw-assets.css`; Vite cannot resolve them**
3. **Types**: Import `ExcalidrawElement` from `@excalidraw/excalidraw/dist/types/excalidraw/element/types` — **the main export does not re-export it**
4. **Data**: Store elements as JSON in `web/src/data/<name>_elements.json`
5. **Component**: Create `Excalidraw<Name>.tsx` using `<Excalidraw>` with:
   - `initialData: { elements, appState: { viewBackgroundColor: "#ffffff", gridSize: 20, gridModeEnabled: true, viewModeEnabled: false, zenModeEnabled: false, zoom: { value: 1 } as any, scrollX: 0, scrollY: 0 } }` — **`viewModeEnabled` goes in appState for initial data, but the read-only mode is controlled by the `viewModeEnabled={true}` prop**
   - `excalidrawAPI` prop for imperative API (**not `onLoad` — that prop does not exist**)
   - `UIOptions: { canvasActions: { export: { saveFileToDisk: true, exportOpts: {} }, exportToSvg: true, exportAsImage: { png: true, svg: true }, loadScene: true, saveAsImage: true, saveToActiveFile: true } }` — **only `canvasActions`, `tools`, `welcomeScreen`, `dockedSidebarBreakpoint` are valid in UIOptions; `toolbar`, `sidebar`, `gridModeEnabled`, `viewModeEnabled`, `zenModeEnabled`, `theme` are not**
   - `viewModeEnabled={true}` as a prop (not in appState) for read-only mode
6. **Auto-scroll to content** on mount: call `api.scrollToContent()` in a `useEffect` with the API ref; **wrap in try/catch** — the API may not be ready on first render
7. **Render conditionally** in `LessonPage.tsx` by checking `slug === "<lesson-slug>"`
8. **Vercel headers** — Excalidraw uses web workers and `SharedArrayBuffer`; add to `vercel.json`:
   ```json
   "headers": [
     { "source": "/(.*)", "headers": [
       { "key": "Cross-Origin-Embedder-Policy", "value": "require-corp" },
       { "key": "Cross-Origin-Opener-Policy", "value": "same-origin" }
     ] }
   ]
   ```
   Without these, browsers block the worker scripts and the canvas never initializes (stuck on loading).

### Excalidraw JSON Source

- Keep the `.excalidraw` source file in `content/diagrams/` for editing in Excalidraw.com
- Export elements array to `web/src/data/` for the React component
- All elements should have `link` fields with arXiv/DOI URLs for clickable nodes
- **Every element must have an `index` field** (sequential integer) — Excalidraw 0.18+ requires it for rendering order
- **Text elements should have `containerId` pointing to their rectangle** for proper grouping
- **Arrows should use `startBinding`/`endBinding`** with `elementId`, `focus`, and `gap` instead of raw coordinates

### Element Generation Workflow

1. **Generate elements programmatically** (not hand-written JSON) to avoid overlaps and ensure proper bindings
2. **Map years to x-coordinates** with a compressed gap for sparse years (e.g., 1991→2017)
3. **Use lane Y-coordinates** with sufficient vertical spacing (100px between lane centers)
4. **Box width ~150px, height ~55px** with 40px horizontal padding between adjacent papers
5. **Run `python tools/sitegen.py export` and `npm run build`** after any element changes

### Local Verification Gate (Non-Negotiable)

**Always build, run browser tests, and preview locally (`npm run dev`) before committing and deploying.** The user explicitly requires seeing the feature on localhost and confirming before any push. Do not push/deploy without explicit user confirmation after local verification.

**Verification checklist before any commit:**
1. `python tools/sitegen.py export` — exports successfully
2. `python tools/sitegen.py check` — all code examples pass
3. `cd web && npm run build` — TypeScript compiles, Vite builds
4. `cd web && npm run test` — 33/33 Playwright tests pass, no console errors
5. `cd web && npm run dev` — dev server serves the page, feature renders correctly
6. **User says "push" or "deploy"** — only then commit, push, and deploy

This gate exists because:
- Excalidraw web workers require COEP/COOP headers that only work on deployed Vercel with proper `vercel.json` config
- Static SVG fallback may render locally but interactive Excalidraw needs the headers
- Browser tests catch console errors that don't appear in build output
- The user caught a premature deploy that broke the live site

## Features Added to Template

- **Reading progress bar** (`ReadingProgress.tsx`): 3px royal-blue (#2563EB) bar along top nav bottom border; appears only when right-hand TOC sidebar is hidden (below 1200px breakpoint); uses CSS `animation-timeline: scroll(root)` + `transform: scaleX()` with `requestAnimationFrame` fallback.
- **Brand name configuration**: Set via `content/site.json` → `brand` field; mobile truncation with ellipsis; template default "Study Site" (each site sets its own).
- **KaTeX math rendering**: Inline `$...$`, display `$$...$$`; client-side rendering in `LessonPage.tsx`; mobile inline math scrolls horizontally.
- **Callout boxes**: Lecture, Slides, Scribe, Code, Compiler with Lucide icons via CSS masks.

## Mermaid Diagram Validation Workflow

Before deploying any site with Mermaid diagrams:

1. **Validate syntax** — run each diagram through `mermaid.parse()` in a Node script
2. **Check all diagrams** — the template may have multiple diagrams (evolution graph, decision tree, timeline, cheat sheet)
3. **Fix common issues** before deploying:
   - Replace invalid `journey` syntax with `timeline`
   - Remove parentheses and colons from timeline entries
   - Fix undefined node references (e.g., QLoRA node)
   - Remove duplicate class assignments
   - Remove unsupported edges
   - Ensure `color:` property is explicit on all `classDef` and `style` for dark/light mode
4. **Verify render** — paste into mermaid.live or use headless Chrome to render and check layout

**Validation command pattern:**
```bash
node -e "
const mermaid = require('mermaid');
mermaid.parse(fs.readFileSync('diagram.mmd', 'utf8'));
console.log('OK');
"
```

## Git Author Attribution

- **Never include Co-Authored-By: Claude** in commits
- Configure git author before committing:
  ```bash
  git config user.name "Shivam"
  git config user.email "2023uai1819@mnit.ac.in"
  ```
- If commits already have Co-Authored-By, rewrite history:
  ```bash
  FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch --msg-filter 'sed "/^Co-Authored-By:/d"' -- --all
  git push origin main --force
  ```
- Verify: `git log --all --format='%an <%ae>' | sort -u` should show only the user

## Vercel Deployment with Proper Project Naming

1. **Rename project** if default name is generic:
   ```bash
   npx vercel project rename <old-name> <new-name>
   # e.g., llm-course-site → llm-course
   ```
2. **Verify live URL** after deployment:
   ```bash
   curl -s -o /dev/null -w "%{http_code}" https://<project-name>.vercel.app
   ```
3. **Link GitHub for auto-deploy** — Vercel project should be linked to GitHub repo so pushes auto-deploy

## Mermaid Diagram Validation Before Deployment

**Always validate Mermaid diagrams before Vercel deploy:**

1. **Syntax check** — run each diagram through `mermaid.parse()`
2. **Common fixes applied in this project:**
   - `journey` → `timeline` (journey syntax not supported)
   - Remove parentheses and colons from timeline entries
   - Fix undefined node references (e.g., QLoRA node)
   - Remove duplicate class assignments
   - Remove unsupported edges
   - Explicit `color:` on all `classDef` and `style` for dark/light mode
3. **Validate all diagrams** — evolution graph, decision tree, timeline, cheat sheet
4. **Verify render** — paste into mermaid.live or use headless Chrome

## Progress Bar Implementation Pattern

When user requests a reading progress bar:

1. **Component** — `web/src/components/ReadingProgress.tsx` in top bar
2. **Styling** — 3px royal-blue (#2563EB) on top bar bottom border
3. **Visibility** — show only below 1200px breakpoint (when right TOC sidebar hidden)
4. **Animation** — CSS `animation-timeline: scroll(root)` + `transform: scaleX()` with `transform-origin: left`
5. **Fallback** — `requestAnimationFrame` scroll listener for older browsers
6. **Breakpoint sync** — match the exact same `@media` query that hides the right TOC sidebar (1200px in this template)

## Brand Name Configuration

- **Field** — `content/site.json` → `brand` property
- **Display** — header/navigation; mobile truncation with ellipsis
- **Template default** — "Study Site" (each site sets its own via `--brand` flag)
- **User preference** — "LLM Course — Tanmoy Chakraborty (IIT Delhi)" format (site title — author (affiliation))

## Pitfalls that cost time before

- **Windows + g++:** put the compiler's own folder first on PATH; Git's `mingw64` DLLs shadow the real ones and cc1plus dies silently. The validator already does this.
- **Waiting:** blocked `sleep` calls; use the Monitor tool with an until-loop to wait for deployments.
- **Vercel Git link:** if the GitHub repo is ever deleted and recreated, Vercel keeps pointing at the old repo ID while `vercel git connect` claims "already connected". Compare `repoId` in the project to the real repo ID, then `disconnect` and `connect`.
- **Git history:** force-pushing does not remove old commits from GitHub (they stay reachable by hash and keep feeding the Contributors list). Do not add `Co-Authored-By` trailers if the user does not want the assistant listed; fixing it afterwards meant deleting the repo.
- **Destructive actions** (deleting a repo, force-pushing) need the user's explicit go-ahead; explain the consequence first.
- **Layout traps:** a heading or question header set to `display:flex` stops inline code from wrapping and makes phones scroll sideways; `display:none` on a collapsed panel discards its scroll position.
- **Push without local verification:** **Always build, run browser tests, and preview locally (`npm run dev`) before committing and deploying**. The user explicitly requires seeing the feature on localhost and confirming before any push.
- **Local PDF links:** **Never use local file paths for paper references**. Use arXiv/DOI/official URLs only. The user rejected local PDF downloads in favour of persistent web links.
- **Excalidraw CSS import:** Use `"@excalidraw/excalidraw/index.css"` (package exports handle dev/prod), not deep paths like `dist/dev/index.css` or `dist/excalidraw-assets.css` — Vite cannot resolve them.
- **Excalidraw TypeScript types:** Import `ExcalidrawElement` from `@excalidraw/excalidraw/dist/types/excalidraw/element/types` — the main export does not re-export it.
- **Excalidraw props:** Use `excalidrawAPI` (not `onLoad`) for imperative API; `UIOptions` only accepts `canvasActions`, `tools`, `welcomeScreen`, `dockedSidebarBreakpoint` — `toolbar`, `sidebar`, `gridModeEnabled`, `viewModeEnabled`, `zenModeEnabled`, `theme` are not valid at this level.
- **Excalidraw view mode:** `viewModeEnabled={true}` as a **prop** (not in `appState`) for read-only mode; `appState.viewModeEnabled` is for initial data only.
- **Excalidraw COEP/COOP headers:** Excalidraw uses web workers and `SharedArrayBuffer`; without `Cross-Origin-Embedder-Policy: require-corp` and `Cross-Origin-Opener-Policy: same-origin` in `vercel.json`, the canvas never initializes on production (stuck on loading).
- **Excalidraw element structure:** Every element must have an `index` field (sequential integer); text elements need `containerId` pointing to their rectangle; arrows need `startBinding`/`endBinding` with `elementId`, `focus`, `gap` instead of raw coordinates.
- **Push without local verification:** **Always build, run browser tests, and preview locally (`npm run dev`) before committing and deploying**. The user explicitly requires seeing the feature on localhost and confirming before any push.
- **Local PDF links:** **Never use local file paths for paper references**. Use arXiv/DOI/official URLs only. The user rejected local PDF downloads in favour of persistent web links.

## Files in this skill
- `references/workflow.md` — planning heuristics, ordering, sizing, parallel lesson writing, practice-set and mock-paper design.
- `references/lesson-format.md` — lesson anatomy, Markdown dialect, boxes, question formats, diagram guidance. **Read before writing lessons.**
- `references/template-guide.md` — how the template works and how to customise or extend it (palette, new box type, new code language, reading progress bar, brand name).
- `references/deploy-and-qa.md` — GitHub and Vercel steps, verification, the browser test suite, mobile checks.
- `scripts/init_site.py` — scaffold a new site.
- `assets/template/` — the site (content samples, `tools/sitegen`, `web/`).
