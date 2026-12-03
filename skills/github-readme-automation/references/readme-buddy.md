# ReadmeBuddy Documentation

**Tool**: [ReadmeBuddy](https://readmebuddy.com)
**Purpose**: AI-powered README generator with screenshot capture
**Cost**: Free, no signup required

## Key Features
- Opens GitHub repo in real browser automatically
- Captures full-page screenshots with macOS frames/shadows
- Auto-detects tech stack from package files
- Generates professional README with embedded images
- One-click GitHub commit integration
- Optional video export to Mux

## Command Reference
```bash
# Basic usage
npx readmebuddy --url https://github.com/username/repo

# With custom options
npx readmebuddy --url https://github.com/username/repo \
  --screenshot-dir ./screenshots \
  --video-style tech \
  --commit-branch feature/readme-update
```

## Screenshot Process
1. Browser launches to repo URL
2. Waits for page to fully load
3. Captures viewport and full-page screenshots
4. Saves to specified directory
5. Optimizes for README display (max 800px width)

## Video Export
- Converts README to cinematic video
- 15s/30s/60s durations
- Hosts on Mux for sharing
- Adds clickable thumbnail to README

## Best Practices
- Run on fresh browser profile for clean captures
- Test video links before committing
- Use feature branch for README updates
- Keep screenshots under 800px for performance