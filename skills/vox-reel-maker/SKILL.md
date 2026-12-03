---
name: vox-reel-maker
description: "Create Vox-style animated reels with Claude using the @naometzger workflow: reference study → layered scenes → green-screen cutouts → nano banana images → audio-first editing → project manager pattern"
author: Hermes Agent (based on @naometzger X.com article)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [motion-graphics, vox-style, reels, explainer-video, claude-code, fable, opus]
    category: creative
    related_skills: [claude-remotion-skill, anything2explainer, video-talkcraft]
---

# Vox Reel Maker — @naometzger Workflow Skill

**Source:** [@naometzger X.com article](https://x.com/naometzger/status/SNOWFLAKE_ID_PLACEHOLDER) — 154K views on last 2 reels, 600+ "how??" comments

**Tools:** Opus (primary), Fable (research-heavy), nano banana API (images), Manuscripter (paid accelerator)

---

## 🎯 What This Skill Produces

- **Vox-style short-form reels** (Instagram Reels, TikTok, YouTube Shorts)
- **Layered collage aesthetic**: background + subject + foreground + text + texture + grain
- **Audio-first editing**: cuts land perfectly on beats/words
- **Clean green-screen cutouts** for paper-collage look
- **Instagram safe-zone captions**

---

## 📋 The 10-Step Workflow

### Step 1: Study Your References First
```
Feed tutorials → "what have you learned you can actually use?"
Feed reference reels → analyze frame every 0.25s
Extract: font, color palette, animation timing, layer structure, grain/texture style
```
**Pro tip:** Check YouTube descriptions for shared After Effects project files — Claude can read AE files without opening After Effects.

### Step 2: Pick Your Own Story
**Rule:** Don't let AI pick the topic. You provide the story angle; AI executes the visual language.

### Step 3: Feed Real Sources → Fact-Check
- Primary sources: BBC articles, FBI documents, podcasts, academic papers
- Research agent (Fable excels here)
- Cross-check with Grok bot or independent verification

### Step 4: Use a 'Project Manager' Pattern
**Problem:** Single chat maxes out, loses context, ignores references.
**Solution:** Two-chat architecture:
- **Chat 1 (Project Manager):** You ↔ PM. PM tracks reference compliance, plans tasks, batches feedback.
- **Chat 2 (Builder):** PM ↔ Builder. Builder only receives clear, scoped tasks from PM.

### Step 5: Audio Before Visuals
**Why:** Cuts land perfectly on words/beats.
- Generate/record narration FIRST
- Get word-level timestamps (WhisperX, FireRed ASR, or manual)
- Build visual timeline AROUND audio

### Step 6: Plan Scenes in Layers
**Vox layer stack (bottom → top):**
1. Background (paper texture, solid color, subtle pattern)
2. Subject (main character/object — green screen cutout)
3. Foreground elements (props, overlays)
4. Text (headlines, labels, captions)
5. Texture overlay (paper grain, halftone dots)
6. Grain/film noise (subtle, animated)

**Parallax rule:** Each layer moves at slightly different speeds → depth illusion.

**Pro editors use 30–60 images per short.** Ask Claude for scene list → storyboard (one rough frame per scene).

### Step 7: Make the Images
- **Green screen rule:** Every person/object on **flat solid green background** (#00FF00) for clean cutouts
- Use **nano banana API** (Flux) — ~$0.11/image, $5 credit = ~45 images
- Claude writes prompts from references
- Batch generate in Claude Code

### Step 8: Start from Good, Not Perfect
- **First render: LOW QUALITY** (minutes, not 30+ mins)
- If you like a version: "Keep this version, only change [specific notes]"
- **Avoid:** Asking for changes that trigger full rebuilds (caused 9 versions in author's first reel)

### Step 9: Send All Notes at Once
- Watch full render, pause when something looks off
- **No timestamps needed** — just describe what you see
- **Batch all fixes in ONE message** → PM chat (not builder chat)
- PM converts notes → clear steps for builder
- Stuck on one scene? Screenshot it + reference → "What's different? What's missing?"

### Step 10: Render Final
- When all notes fixed → full quality render
- **Instagram safe zone:** Ask for captions/text in safe zone (center 90%)

---

## 🤖 Model Selection: Opus vs Fable

| Model | Best For | Usage Impact |
|-------|----------|--------------|
| **Opus** | Following steps precisely, building, editing | Low (5hr plan barely dented) |
| **Fable** | Research, reading references, complex analysis | High (35% weekly usage for 1 reel) |

**Strategy:** Start with Opus. Get flow down. Switch to Fable for research-heavy reels.

---

## 💰 Cost Breakdown (Author's Numbers)

| Item | Cost |
|------|------|
| Claude Code plan | $100/mo (5hr usage) |
| Nano banana images | ~$0.11 each (30 images ≈ $3) |
| Opus reel (Beethoven) | <5% of 5hr usage |
| Fable reel (Binance) | 35% of weekly usage, full day |
| Manuscripter (paid skill) | Accelerates — black/white look ready, color coming |

---

## 🎨 Vox Visual DNA (Extracted from References)

**Font:** Find the EXACT font in references — AI fonts cheapen the look
**Color palette:** Muted editorial tones, not saturated "AI colors"
**Animation:** Snappy, purposeful, not floaty
**Texture:** Paper grain + halftone dots + subtle film noise
**Composition:** Editorial layout principles (rule of thirds, clear hierarchy)

---

## 🔧 Required Tools & Setup

```bash
# Core
claude-code (Opus + Fable access)
ffmpeg (rendering)

# Image generation
nano banana API key (Flux) — load $5 credit

# Audio timing
whisperX or FireRed ASR (local CPU) for word-level timestamps

# Optional accelerator
manuscripter skill (naomimetzger.com/manuscripter)
```

---

## 📝 PM/Builder Prompt Templates

### Chat 1: Project Manager Prompt
```
You are the Project Manager for a Vox-style reel production.
Your job: track reference compliance, plan tasks, batch user feedback, 
delegate clear scoped tasks to the Builder (Chat 2).

References: [attach reference analysis doc]
Story: [user provides]
Audio: [user provides narration + timestamps]

Workflow:
1. User gives feedback → you batch it → create task list for Builder
2. Builder returns render → you verify against references → report to user
3. Repeat until user approves final render

Never let Builder see raw user feedback — only your clean task list.
```

### Chat 2: Builder Prompt
```
You are the Builder for a Vox-style reel.
You receive ONLY clear, scoped tasks from the Project Manager (Chat 1).
You have access to: reference analysis, storyboard, audio timestamps, 
generated images (green screen), Vox visual DNA doc.

Your output: Remotion/After Effects composition code or render instructions.
You do NOT decide creative direction — only execute PM's tasks.
```

---

## ⚡ Quick-Start Checklist

- [ ] Collect 3–5 Vox reference reels + 1–2 tutorials
- [ ] Run reference analysis (font, palette, timing, layers)
- [ ] Write your story/script (you, not AI)
- [ ] Gather primary sources (BBC, docs, podcasts)
- [ ] Record/generate narration → get word-level timestamps
- [ ] Set up PM + Builder chats (or use Manuscripter)
- [ ] Storyboard: list scenes → rough frame per scene
- [ ] Generate images (green screen, nano banana)
- [ ] Low-quality render v1 → review → batch notes → PM
- [ ] Iterate (v2, v3...) until approved
- [ ] Full-quality render + Instagram safe zone captions

---

## 🚨 Common Mistakes to Avoid

| Mistake | Fix |
|---------|-----|
| Letting AI pick story | You provide the angle |
| Skipping reference frame-by-frame analysis | Analyze every 0.25s |
| Visuals before audio | Audio FIRST, always |
| Flat single-layer images | 6-layer stack with parallax |
| Sending feedback one-by-one | Batch all notes per round |
| Asking for changes that trigger full rebuild | "Keep this version, only change X" |
| Using AI-default fonts | Extract exact font from references |
| Ignoring Instagram safe zones | Request safe-zone captions in final render |
| Using Fable for everything | Opus for building, Fable for research |

---

## 🔄 Alternative Workflows & Techniques

### AI LABS 4-Skill Workflow (from AI LABS video)
**Four modular skills prevent usage burn and generic output:**

| Skill | Purpose | Key Rule |
|-------|---------|----------|
| **Video Brief Skill** | Writes `VIDEO.md` plan before building | 3 modes: Detailed (many Qs), General Direction (few Qs), Auto (Claude decides) |
| **Banned Slop Patterns Skill** | Prevents "generic AI video" look | Lists patterns to avoid: tiny corner labels, fake timecodes, bad shot layouts, poor transitions |
| **Video Build Skill** | Writes motion graphics as code only (no rendering) | Templates, build scripts, strict rules, step-by-step process |
| **Fixer Agent + Review Skill** | Targeted fixes without full rebuilds | Sonnet-based fixer for small changes; browser-based review (plays code, not render); contact sheet for whole-video QA |

**Workflow:** `/video-brief` → VIDEO.md → clean session → Video Build Skill → Review Skill (browser viewer + contact sheet) → batch notes → Fixer Agent (Sonnet) for small edits → main model for big changes → Approve → Render final.

**Model settings:** Opus with High effort (Medium works but less polish). Fable for research only.

### Opus 5.5 Hand-Inked History Shorts (@fuckscales — 8M views / 12 shorts)
**Core philosophy:** Zero AI image/video generators. Every character, prop, set drawn in code (SVG → rasterize → FFmpeg). Original cast per story.

**3 Approval Gates (explicit yes each):**
1. **Script + 3 titles** — present-tense hook → who/what/change/twist → landing line. 3.5 words/sec (210 words/60s). Titles: "He [did X] for [Y]" or "How [someone] [outcome]."
2. **Visual design sheet** — cast, sets, locked palette
3. **Shot list + contact sheet** — one representative still per shot, in order

**Art Direction Spec:**
- **INK:** 1080px, 3–5px dip-pen lines, pressure swell, tapered ends, slight wobble. Warm sepia-black #170b08 main, translucent dark red #4d140a finest marks.
- **COLOUR:** Lock 4–5 base colours: one blue (cobalt/periwinkle), one skin (hot pink/salmon/orange-red), one pale cream/lilac, 1–2 accents. Flat fills.
- **CAST:** Silhouette + defining feature readable across room. Large lumpy heads, small centered features. Age/weight in outline.
- **FACES/HANDS:** 5+ heads per lead (neutral, blink, anger, smug/joy, shock ± grief/fear). Shock = lilac discs + pinprick pupils.
- **TEXTURE:** Ticks, dots, dash rows. Actual plaid/florals/brocade/medallions. Stone: broken course lines, branching cracks.
- **SETS/PROPS:** Sky/back/middle/foreground layers. Split light/shadow = two flat tones, hard diagonal edges.

**Shots & Acting:** Break script into clauses → one shot per clause. Cycle: close-up → wide → prop insert → reaction. Visible 2nd-char reaction in ≥25% shots. Change picture ~every 2.3s. Camera: pushes, drifts, parallax orbits. No hard cuts. Bridge locations: 4–6 frame zoom-whip.

**Captions:** Bold rounded yellow #ffe21a + dark outline, 1–3 words, lower middle, dim 3 frames → full brightness.

**Build Pipeline (Python-only):** SVG → rsvg-convert → Pillow/NumPy composite → FFmpeg (libx264 CRF 17). One ink function (Catmull–Rom, pressure modulation, tapered ends, wobble). NEVER use SVG stroke. Rig leads as jointed cut-outs at 2× on transparent layers. Per frame: pose joints → combine transforms + camera matrix → draw layers with affine transform. Depth layers at different rates for parallax. Finish frame → soften ink ~1px → unsharp pass (radius 5, 60%) → subtle drifting mottling → blur chroma > luminance, offset colour channels ~2px → gentle bloom, warmth, lifted deep-brown blacks, light vignette, fine luminance-only grain. Burn captions LAST. SFX: ~8 effects/10s, peak aligned to impact frame, under voice.

**Final Check:** Watch encoded video. Check: shimmering ink, repeated silhouettes, cropped gestures, exposed edges, obscured grins, drifting captions, mistimed sound. Side-by-side pixel comparison + honest match % + visible differences.

### @RealMarvelX 13-Repo AI Video Studio Stack
**End-to-end pipeline from inspiration to production:**

1. **Analysis:** `Rea-Video` — shot-by-shot breakdown → production plans & prompts
2. **Inspiration:** `Awesome Opus 5.5 Videos` / `Lemo-Opuscar` — browse examples, explore cinematic styles
3. **Assets:** `ComfyUI` — AI image-gen workflows for characters, backgrounds
4. **Animation:** `Remotion` + `GSAP` + `Three.js` — create animations
5. **3D:** `Blender MCP` — connect AI agent to Blender for 3D scene work
6. **Effects:** `EffectCraft` / `PixelFX` — motion graphics, retro pixel effects, glitches
7. **Export:** `FFmpeg` — compositing, compression, final exports

**Assets included:** 99 cinematic looks, 244 effects, 703 prompts.

### stickman-video-director Dual Engine
**Two engines, one skill — choose per project:**

| | **A · Model Engine** | **B · Code Engine (FREE)** |
|---|---|---|
| **Runs on** | Video models (Google Flow, etc.) | Local code render — writes animation code, renders locally |
| **Cost** | Video model credits | Zero video model credits — uses Codex/Claude Code quota |
| **Best for** | Cinematic fluid motion | Stable characters, precise control, free |
| **Styles** | 7 cinematic styles | 7 code styles (Minimal Line Art, Cozy Storytelling, Survival Thriller, Historical Cartoon, Character Explainer, Dynamic Meme Animation, Pixel Theater) |

**Code Engine workflow:** Approve script + 20s preview → agent auto-handles assets, code, animation, captions, audio, local render. Thumbnail & Publishing Kit included.

---

## 📚 Reference Files (in `references/`)

- `vox-visual-dna.md` — extracted font, palette, timing, layer rules
- `reference-analysis-template.md` — how to analyze a reference reel
- `pm-builder-prompts.md` — full prompt templates for both chats
- `storyboard-template.md` — scene planning format
- `green-screen-guide.md` — nano banana prompting for clean cutouts
- `instagram-safe-zones.md` — dimensions and positioning

---

## 🎬 Example: Beethoven Reel (Black & White)

**Reference:** Vox Beethoven explainer
**Look:** High-contrast B&W, paper texture, editorial typography
**Layers:** 6 (bg paper → subject → fg props → text → texture → grain)
**Images:** ~40 green-screen cutouts
**Time:** <1 hour first render, 9 versions total
**Cost:** <5% Opus usage, ~$4 images

---

*Skill version 1.0 — based on @naometzger's public workflow. Update as Manuscripter evolves.*