# GitHub Screenshot Tools

## Free Options
- **NovuTools** (novustools.com/github-screenshot-generator)
  - Free, no signup
  - Browser-based screenshot capture
  - Adds macOS frames and shadows
  - Direct download as PNG

- **Screenshot Capture Browser Extension**
  - Chrome/Firefox extension
  - Full-page and viewport capture
  - Annotation tools included
  - Saves to local device

## CLI Options
- **Puppeteer** (Node.js)
  ```bash
  npx puppeteer --screenshot --full-page https://github.com/username/repo
  ```

- **Playwright** (multi-browser)
  ```bash
  npx playwright screenshot --full-page https://github.com/username/repo
  ```

## Best Practices
- Use real browser for accurate rendering
- Capture after page fully loads (wait 3-5s)
- Optimize images to <800px width for README
- Save in consistent directory structure