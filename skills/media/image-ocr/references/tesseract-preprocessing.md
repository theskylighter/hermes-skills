---
title: Tesseract Preprocessing Recipes
---

# Tesseract Preprocessing Recipes

## White Text on Dark Background (whiteboards, blackboards)

White marker on black slate is the hardest case for OCR. Invert first.

```python
from PIL import Image, ImageOps, ImageEnhance

img = Image.open("whiteboard.jpg")

# Step 1: Invert (white text → black text on white bg)
inverted = ImageOps.invert(img.convert("RGB"))
inverted.save("/tmp/inverted.png")

# Step 2: Boost contrast
enhancer = ImageEnhance.Contrast(inverted)
boosted = enhancer.enhance(2.0)
boosted.save("/tmp/boosted.png")

# Step 3: Try binary thresholds
gray = img.convert("L")
for t in [100, 128, 150]:
    binary = gray.point(lambda x: 0 if x < t else 255)
    # After threshold, invert again so text is black on white
    final = ImageOps.invert(binary.convert("RGB"))
    final.save(f"/tmp/thresh_{t}.png")
```

Then run:
```bash
tesseract /tmp/inverted.png stdout --psm 6
tesseract /tmp/boosted.png stdout --psm 6
for t in 100 128 150; do
    tesseract /tmp/thresh_${t}.png stdout --psm 6
done
```

## Handwritten Text

Tesseract struggles with handwriting. Preprocessing helps only marginally:

```python
from PIL import Image, ImageOps, ImageFilter

img = Image.open("handwriting.jpg")

# Sharpen edges
sharp = img.filter(ImageFilter.SHARPEN)
sharp.save("/tmp/sharpened.png")

# Increase contrast aggressively
from PIL import ImageEnhance
gray = img.convert("L")
enhancer = ImageEnhance.Contrast(gray)
high = enhancer.enhance(3.0)
high.save("/tmp/high_contrast.png")
```

Expect poor results. If Tesseract fails, switch to Gemini vision or ask the user.

## Low-Contrast / Faded Text

```python
from PIL import Image, ImageOps, ImageEnhance

img = Image.open("faded.jpg")

# Convert to grayscale
gray = img.convert("L")

# Auto-contrast (find min/max and stretch)
auto = ImageOps.autocontrast(gray, cutoff=5)
auto.save("/tmp/autocontrast.png")

# Or manual contrast boost
enhancer = ImageEnhance.Contrast(gray)
boosted = enhancer.enhance(2.5)
boosted.save("/tmp/boosted.png")
```

## PSM Mode Quick Reference

| PSM | Use when... |
|-----|-------------|
| 3   | Fully automatic, unknown layout |
| 4   | Single column of text |
| 6   | Single uniform block of text |
| 11  | Sparse text, find as much as possible |
| 12  | Sparse text with OSD (orientation) |

For whiteboard schedules, PSM 6 usually works best after preprocessing.
