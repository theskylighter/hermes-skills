# Template Guide

## Template Structure

```
assets/template/
├── content/
│   ├── lessons/           # Sample lessons (replace these)
│   │   ├── 01_1_anatomy.md    # Shows every block type
│   │   └── index.md           # Home page
│   ├── diagrams/          # SVG diagrams
│   └── site.json          # Site metadata
├── tools/
│   └── sitegen/           # Markdown → JSON exporter + validator
│       ├── export.py      # Build lessons.json
│       ├── markdown.py    # Markdown → HTML renderer
│       ├── builder.py     # Reading time, lesson numbers
│       └── config.py      # Constants
├── web/                   # React/Vite app
│   ├── src/
│   │   ├── components/
│   │   │   ├── Layout.tsx       # Main layout with sidebar + toc
│   │   │   ├── Sidebar.tsx      # Collapsible course sidebar
│   │   │   ├── LessonPage.tsx   # Lesson renderer + KaTeX
│   │   │   ├── TocAside.tsx     # On-this-page panel
│   │   │   ├── ReadingProgress.tsx  # NEW: top progress bar
│   │   │   └── icons/           # Lucide SVG icons
│   │   ├── styles.css           # All styling + callout colors
│   │   ├── course.ts            # Course data loading
│   │   └── hooks.ts             # useCollapse, useScroll, etc.
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
├── scripts/
│   └── init_site.py       # Scaffold new site
└── references/            # This directory
```

## Adding New Callout Types

1. Add to `BOXES` in `tools/sitegen/markdown.py`
2. Add CSS variables in `web/src/styles.css` (light + dark)
3. Add icon SVG in `web/src/assets/icons/`
4. Add CSS rule mapping `.box.<kind> .boxtitle::before` to icon

## Adding New Code Languages

1. Add to `render_code` in `tools/sitegen/markdown.py`
2. Ensure `output` blocks work for validation

## Adding New Diagram Types

1. Add SVG to `content/diagrams/`
2. Reference as `<<SVG:name>>` in markdown

## Interactive Diagrams with Excalidraw

**Use `@excalidraw/excalidraw` for interactive diagrams** (pan, zoom, export) instead of static SVG when the diagram benefits from exploration (e.g., timelines, architecture graphs).

### Integration Pattern

1. **Install**: `cd web && npm install @excalidraw/excalidraw roughjs`
2. **CSS**: `import "@excalidraw/excalidraw/index.css";` (uses package exports for dev/prod)
3. **Types**: Import `ExcalidrawElement` from `@excalidraw/excalidraw/dist/types/excalidraw/element/types`
4. **Data**: Store elements as JSON in `web/src/data/<name>_elements.json`
5. **Component**: Create `Excalidraw<Name>.tsx` using `<Excalidraw>` with:
   - `initialData: { elements, appState: { viewBackgroundColor: "#ffffff", gridSize: 20, gridModeEnabled: true, viewModeEnabled: true, zenModeEnabled: false, zoom: { value: 1 } } }`
   - `excalidrawAPI` prop for imperative updates
   - `UIOptions: { canvasActions: { export: true, exportToSvg: true, exportAsImage: { png: true, svg: true }, loadScene: true, saveAsImage: true, saveToActiveFile: true } }`
6. **Render conditionally** in `LessonPage.tsx` by checking `slug === "<lesson-slug>"`

### Excalidraw JSON Source

- Keep the `.excalidraw` source file in `content/diagrams/` for editing in Excalidraw.com
- Export elements array to `web/src/data/` for the React component
- All elements should have `link` fields with arXiv/DOI URLs for clickable nodes

## Math Rendering (KaTeX)

- Added via `katex` npm package
- Inline: `$...$` → `<span class="math" data-tex="...">`
- Display: `$$...$$` → `<div class="math display" data-tex="...">`
- Rendered client-side in `LessonPage.tsx` useEffect
- Mobile: inline math scrolls horizontally instead of widening page

## Reading Progress Bar (NEW)

- Component: `web/src/components/ReadingProgress.tsx`
- CSS in `web/src/styles.css` (`.reading-progress` class)
- Shows only below 1200px breakpoint (matches `.toc-aside` hide)
- Uses `animation-timeline: scroll(root)` + `transform: scaleX()`
- Fallback: `requestAnimationFrame` scroll listener for older browsers
- Color: `--c-q` (#2563EB royal blue), 3px height

## Brand Name Configuration

- Set in `content/site.json` → `brand` field
- Used in `Layout.tsx` header
- Mobile: truncates with ellipsis (`flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis`)
- Template default: "Study Site" (each site sets its own)

## Customising Colours

Edit CSS variables in `web/src/styles.css`:
```css
:root {
  --c-lecture: #b45309;
  --c-slides: #0369a1;
  --c-compiler: #6b7280;
  --c-scribe: #be185d;
  --c-codebox: #15803d;
  --c-q: #2563eb;  /* progress bar, question boxes */
  ...
}
```

## Build & Deploy

```bash
# Export markdown → JSON
python tools/sitegen.py export

# Type-check + build
cd web && npm run build

# Run browser tests
npm run test

# Deploy (if linked)
vercel --prod
```
