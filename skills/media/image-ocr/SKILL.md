---
title: Difficult Image OCR / Vision Analysis
description: "OCR/vision for difficult images with fallback ladder."
name: image-ocr
version: 1.0.0
author: YOUR_NAME
license: MIT
tags: [media, vision, ocr, whiteboard, handwriting]
metadata:
  hermes:
    tags: [media, vision, ocr, whiteboard, handwriting]
    related_skills: [youtube-content]
---

# Difficult Image OCR / Vision Analysis

## When to Use

Use when you need to extract text from an image and:
- `vision_analyze` returns vague/high-level summaries instead of actual text
- The image has white text on dark background (whiteboards, blackboards, neon signs)
- The text is handwritten or in an unusual font
- `vision_analyze` returns an error (503, 404, timeout)
- You need more detail than the initial vision analysis provides

## Fast path: opencode run with a vision model (whiteboards, handwritten planners)

Skip the whole ladder for whiteboard/blackboard photos and handwritten planner pages.
One command, no config edits, no restore step:

```bash
opencode run 'Extract ALL text from this image exactly as written. Read every word, number,
and checkbox state. List every line in order, top to bottom.' \
  --model google/gemini-2.5-flash \
  -f /path/to/image.jpeg
```

Why this is the fast path: `opencode run` is a separate CLI with its own provider
credentials, so it bypasses the session's `auxiliary.vision` config entirely — no
switch-to-Gemini edit, nothing to restore afterward. The `-f` flag attaches the image
so the model reads the file directly.

Verified model choices: `google/gemini-2.5-flash` reads whiteboard schedules and
handwritten to-do pages cleanly, including per-item checkbox state (ticked / unticked /
marked in a different ink colour) when you ask for it explicitly. `gemini-3-pro-image-preview`
quota-exhausts on the free tier — skip it. If the model is not the issue, `opencode run`
with a free non-Google model (`opencode/longcat-2.5-preview-free`) still returns a
usable partial read.

Ask for checkbox/ink state explicitly on paper to-do lists: "Mark which checkboxes are
ticked, which are unticked, and which have blue ink marks." Without that instruction the
model returns the text and drops the completion state, which is the part that matters.

Pair with `vision_analyze` for confirmation: opencode gets the transcription, and a
second opinion catches dates and times that were misread. Compare the date in the image
against `date` before trusting it.

## Fallback Ladder

Run through these in order when the opencode fast path is unavailable. Stop when you get
usable text.

### Step 1: Standard vision_analyze

Call `vision_analyze` with a detailed prompt asking for exhaustive transcription:

"""
Transcribe ALL text on this image exactly as written. Read every word, number, time, and name. Be complete and exhaustive. List everything chronologically/by section.
"""

**Pitfall:** Don't accept vague summaries like "the image shows a schedule with various activities" — that's Moondream failing to read the text. Re-prompt with more specificity, or move to Step 2.

### Step 2: Switch to Gemini (if Moondream is primary)

If the primary vision provider is Moondream (`provider: custom`, `model: moondream:latest`, `base_url: http://localhost:11434/v1`) and it's failing on detailed text:

**Switch command (shell):**
```bash
cd ~/.hermes && python3 -c "
import yaml
with open('config.yaml') as f:
    config = yaml.safe_load(f)
config['auxiliary']['vision'] = {
    'provider': 'google',
    'model': 'gemini-3.8-flash'
}
with open('config.yaml', 'w') as f:
    yaml.dump(config, f, default_flow_style=False)
print('Switched to Gemini')
"
```

**Restore command (shell):**
```bash
cd ~/.hermes && python3 -c "
import yaml
with open('config.yaml') as f:
    config = yaml.safe_load(f)
config['auxiliary']['vision'] = {
    'provider': 'custom',
    'model': 'moondream:latest',
    'base_url': 'http://localhost:11434/v1'
}
with open('config.yaml', 'w') as f:
    yaml.dump(config, f, default_flow_style=False)
print('Restored Moondream')
"
```

**Pitfall:** Gemini may return 503 (UNAVAILABLE) during high demand. If so, don't retry endlessly — move to Step 3 after 2 attempts.

### Step 3: Tesseract with preprocessing

Tesseract is installed at `/usr/bin/tesseract` (v5.5.0). For white-on-black text, preprocessing is essential:

**Python preprocessing script:**
```python
from PIL import Image, ImageOps, ImageEnhance

img = Image.open("/path/to/image.jpg")

# For white text on black: invert first
inverted = ImageOps.invert(img.convert("RGB"))

# Increase contrast
enhancer = ImageEnhance.Contrast(inverted)
high_contrast = enhancer.enhance(2.0)

# Binary threshold (try multiple thresholds)
gray = img.convert("L")
for thresh in [100, 128, 150]:
    binary = gray.point(lambda x: 0 if x < thresh else 255)
    binary.save(f"/tmp/ocr_binary_{thresh}.png")

# Save inverted version
inverted.save("/tmp/ocr_inverted.png")
high_contrast.save("/tmp/ocr_highcontrast.png")
```

**Tesseract commands (try multiple PSM modes):**
```bash
# PSM 6: Assume a single uniform block of text
tesseract /tmp/ocr_inverted.png stdout --psm 6

# PSM 4: Assume a single column of text
tesseract /tmp/ocr_highcontrast.png stdout --psm 4

# PSM 3: Fully automatic page segmentation
tesseract /tmp/ocr_binary_128.png stdout --psm 3

# Try each binary threshold
for t in 100 128 150; do
    echo "=== Threshold $t ==="
    tesseract /tmp/ocr_binary_${t}.png stdout --psm 6
done
```

**Pitfall:** Tesseract struggles with handwriting. If results are garbled beyond readability, move to Step 4. Don't waste time tuning thresholds beyond 2-3 attempts.

### Step 4: Web OCR services (limited programmatic access)

Web OCR services can work but have file upload dialog limitations:

- **imgOCR** (https://www.imgocr.com/) — has handwriting support, 3-image free queue
- **ImageToText.cc** (https://www.imagetotext.cc/) — up to 5 free images, "No data transmitted or stored"

**Pitfall:** These services use file picker dialogs that browser tools cannot drive programmatically. The browser's `browser_click` on upload zones opens a native OS dialog that the tool cannot interact with. Workaround: if the user can upload manually, or use a service with a direct API.

**OCR.space** (https://ocr.space/ocrapi) offers a free API but requires registration for a valid API key. Unregistered keys return `E555: API key not valid`.

### Step 5: User-assisted reading

If all automated methods fail, ask the user to read the image and describe the content. This is the fallback of last resort and is often faster than fighting with OCR for heavily stylized/handwritten content.

## Provider Notes

### Moondream (custom, localhost:11434)
- Good for: clear printed text, simple layouts
- Fails on: handwritten text, white-on-black, detailed small text, complex layouts
- Returns vague summaries when it can't read — don't treat these as success

### Gemini (google provider)
- Better at: handwriting, whiteboard text, detailed transcription
- Availability: may return 503 during high demand spikes
- Model selection: `gemini-3.8-flash` recommended; older models like `gemini-2.5-flash` may return 404

### Tesseract
- Installed: `/usr/bin/tesseract` v5.5.0
- Best for: clean printed text with good contrast
- Poor for: handwriting, stylized fonts
- Pre-processing (invert, threshold, contrast) is essential for non-standard images

## Recovery: Always Restore Original Vision Config

After using Gemini, ALWAYS restore the original Moondream config. The rest of the system may depend on the custom provider settings:

```bash
cd ~/.hermes && python3 -c "
import yaml
with open('config.yaml') as f:
    config = yaml.safe_load(f)
config['auxiliary']['vision'] = {
    'provider': 'custom',
    'model': 'moondream:latest',
    'base_url': 'http://localhost:11434/v1'
}
with open('config.yaml', 'w') as f:
    yaml.dump(config, f, default_flow_style=False)
"
```

## References

- [Tesseract preprocessing recipes](references/tesseract-preprocessing.md) — image preparation for different text styles
- [Vision provider comparison](references/vision-providers.md) — when to use which provider

