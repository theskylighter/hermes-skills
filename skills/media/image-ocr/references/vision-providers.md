---
title: Vision Provider Comparison
---

# Vision Provider Comparison

## Moondream (custom, localhost:11434)

**Best for:** Clear printed text, simple layouts, quick questions about image content

**Fails on:**
- Handwritten text (any style)
- White text on dark background (whiteboards, blackboards, neon)
- Small detailed text
- Complex multi-region layouts

**Behavior when it fails:** Returns vague, generic summaries instead of actual text. Example: "The image shows a blackboard with various notes about schedules and activities" instead of reading the actual times and items.

**Rule:** Never treat a vague summary as success. If the response doesn't contain the actual text you asked for, Moondream failed.

## Gemini (google provider)

**Best for:**
- Handwritten text
- Whiteboard/blackboard text
- Detailed transcription tasks
- Complex layouts

**Models:**
- `gemini-3.8-flash` — recommended, latest
- `gemini-3.6-flash` — also works
- Older models (`gemini-2.5-flash`) may return 404

**Availability issues:**
- 503 UNAVAILABLE during high demand spikes
- Retry once after a short wait; if still 503, move to Tesseract

**Switching:** Edit `~/.hermes/config.yaml`:
```yaml
auxiliary:
  vision:
    provider: google
    model: gemini-3.8-flash
```

## Tesseract (local, /usr/bin/tesseract v5.5.0)

**Best for:** Clean printed text, good contrast, known fonts

**Poor for:** Handwriting, stylized fonts, low contrast, white-on-black without preprocessing

**Always preprocess:**
- Invert for white-on-black
- Boost contrast for faded text
- Try multiple PSM modes

See [tesseract-preprocessing.md](tesseract-preprocessing.md) for recipes.

## Decision Flow

```
Need text from image?
  ↓
vision_analyze with detailed prompt
  ↓
Got actual text? → Done
  ↓
No (vague summary or error)
  ↓
Is primary Moondream?
  ↓
Yes → Switch to Gemini, retry
  ↓
Gemini 503? → Try Tesseract with preprocessing
  ↓
Tesseract garbled? → Web OCR (if API available) or ask user
```
