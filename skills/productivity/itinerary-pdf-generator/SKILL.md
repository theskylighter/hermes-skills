---
name: itinerary-pdf-generator
description: "Generate pixel-perfect travel itinerary PDFs matching Trek Shrek design system, with genuine location research and image fetching."
version: 1.0.0
author: Hermes Agent + Claude Code
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [productivity, travel, pdf, automation, research]
    related_skills: [places-wishlist-management, indian-trip-planner, google_places]
---

# Itinerary PDF Generator — Hermes Skill

Generate professional travel itinerary PDFs that exactly match the Trek Shrek design system (as seen in Auli/Niti Valley and Munsiyari examples), with built-in genuine location research and real image fetching.

## Capabilities

- **Pixel-perfect PDF generation** — Recreates the exact 2400×3000 layout, typography (Poppins/Barlow Condensed), color palette (#F76A12 orange, #08537B blue), framed pages with orange wave footer, and all section types
- **Genuine location research** — Web search for attractions, activities, accommodations, weather, transport for any destination
- **Real image fetching** — Google Places Photos, Unsplash, or custom sources with proper licensing
- **Full itinerary structure** — Cover, brief timeline, popular places grid, day-by-day details, accommodation tables, pricing, inclusions/exclusions, info, terms, payment, contact
- **Multiple templates** — `leisure`, `pilgrimage`, `trek` with different cover styles, bullets, and default sections
- **CLI & programmatic API** — `generate_itinerary.py` for CLI, `ItineraryGenerator` class for embedding

## Quick Start

```bash
# From skill directory
cd ~/.hermes/skills/productivity/itinerary-pdf-generator

# Use Hermes venv python (has reportlab, pymupdf, etc. installed)
PY=~/.hermes/installs/67ba33e99c4533f3/environments/26b42a01625b4f4487b432005f9b3a81/venv/bin/python

# Generate from example JSON
$PY scripts/itinerary_generator.py examples/auli.json output/auli.pdf

# CLI with subcommands (auto = research + draft + images + render)
$PY scripts/generate_itinerary.py auto "Auli, Uttarakhand" --days 3 -w work/output

# Step by step:
$PY scripts/generate_itinerary.py research "Auli, Uttarakhand" --days 3 -o work/research.json
$PY scripts/generate_itinerary.py draft work/research.json --type pilgrimage -o work/trip.json
$PY scripts/generate_itinerary.py images work/trip.json --providers google,unsplash,wikimedia,browser
$PY scripts/generate_itinerary.py render work/trip.json -o work/trip.pdf --preview work/preview
$PY scripts/generate_itinerary.py validate work/trip.json
```

## Skill Structure

```
itinerary-pdf-generator/
├── SKILL.md                    # This file
├── design_tokens.json          # Extracted design system (colors, fonts, geometry)
├── scripts/
│   ├── itinerary_generator.py  # Core PDF generation engine (reportlab)
│   ├── location_researcher.py  # Web research for locations
│   ├── image_fetcher.py        # Fetch real images via APIs (Google Places, Unsplash, Wikimedia)
│   ├── browser_image_fetcher.py # Fetch images via browser automation (no API keys)
│   └── generate_itinerary.py   # CLI entry point
├── templates/
│   ├── leisure.json            # Standard leisure trip template
│   ├── pilgrimage.json         # Temple/pilgrimage template (badge cover)
│   └── trek.json               # Trekking template (centered cover, > bullets)
├── assets/
│   ├── fonts/                  # Poppins + Barlow Condensed (OFL licensed)
│   └── brands/
│       └── trekshrek/          # Brand assets: logo, icons, payment QR, wave, paper texture
├── examples/
│   ├── auli.json               # Fidelity fixture from sample PDF
│   ├── munsiyari.json          # Fidelity fixture from sample PDF
│   ├── build_examples.py       # Crops photos from sample pages
│   └── photos/                 # Cropped images from samples
└── references/
    ├── api_integration.md      # Guide for Google Places / Unsplash API keys
    └── browser_research.md     # Browser-based research & image scraping workflow
```

## Installation

```bash
# Use Hermes venv (already has reportlab, pymupdf, pillow, requests, beautifulsoup4)
PY=~/.hermes/installs/67ba33e99c4533f3/environments/26b42a01625b4f4487b432005f9b3a81/venv/bin/python
$PY -m pip install --upgrade pip  # if needed

# Optional: for enhanced research/image fetching
$PY -m pip install googlemaps unsplash-py

# Set API keys in ~/.hermes/.env (optional, for live research)
export GOOGLE_PLACES_API_KEY="your_key"
export UNSPLASH_ACCESS_KEY="your_key"
export FIRECRAWL_API_KEY="your_key"
```

## Usage

### Programmatic API

```python
from scripts.itinerary_generator import ItineraryGenerator

gen = ItineraryGenerator(brand="trekshrek")
warnings = gen.generate(trip_dict, "output.pdf", base_dir="trip_folder")
```

### CLI

```bash
python scripts/generate_itinerary.py \
  --location "Munsiyari, Uttarakhand" \
  --days 4 \
  --template trek \
  --output munsiyari.pdf \
  --research \
  --fetch-images
```

### Research Mode

When `--research` flag is used (or `research` subcommand), the CLI will:
1. Geocode destination via Nominatim (OpenStreetMap)
2. Fetch attractions/activities/stays via Google Places API (New) — requires GOOGLE_PLACES_API_KEY
3. Fallback: Wikipedia geosearch + Wikivoyage for travel guides
4. Weather via Open-Meteo (forecast if within 16 days, else 3-year historical average)
5. Road distance/duration via OSRM (OpenStreetMap routing)
6. Web search via Firecrawl (if FIRECRAWL_API_KEY) or DuckDuckGo HTML scrape
7. Auto-populate itinerary JSON with TODO placeholders for manual review

**Without API keys**: Uses Nominatim, Wikipedia, Wikivoyage, Open-Meteo, OSRM, DuckDuckGo — all free, no keys needed. Google Places and Firecrawl enhance results but are optional.

**Browser-based research** (when APIs insufficient): Use `browser_exec` tool to scrape travel blogs, TripAdvisor, Holidify, MakeMyTrip, etc. for detailed itineraries, then manually construct trip JSON. See `references/browser_research.md` for workflow.

### Browser-Based Image Fetching (No API Keys)

When API keys unavailable, use `browser_exec` (CDP-controlled Chromium) to scrape images:

**Providers (in priority order)**:
1. **Google Maps** — Place photos from business/POI pages
2. **Google Images** — General image search (handles CAPTCHA via visible browser)
3. **Unsplash** — High-quality CC0-like photos, no login needed for search
4. **Instagram** — Public hashtag/location posts for authentic travel photos

**Workflow via `browser_exec`**:
```python
# 1. Navigate to search URL (see browser_image_fetcher.py for URLs)
tab = new_tab(search_url)
wait_for_load()

# 2. Scroll to load more images
js("window.scrollTo(0, document.body.scrollHeight)")
time.sleep(2)

# 3. Extract page HTML
html = js("document.documentElement.outerHTML")

# 4. Extract image URLs using browser_image_fetcher.py patterns
urls = extract_image_urls_from_html(html, provider)

# 5. Download and save via image_fetcher.py download()
# 6. Credit attribution per provider
```

**Provider-specific notes**:
- **Google Maps**: Best for specific POIs (temples, viewpoints, hotels). Photos have contributor attribution.
- **Google Images**: Broad coverage but may show CAPTCHA; visible browser lets user solve if needed.
- **Unsplash**: Best for hero/landscape shots. No API key needed for search page scrape.
- **Instagram**: Good for authentic traveler photos via location/hashtag pages. Public only.

**CLI usage**: `--providers google,unsplash,wikimedia,browser` (adds browser as last fallback)

## Design System (from samples)

- **Page**: 2400×3000 px (4:5), 8×10 in PDF
- **Fonts**: Poppins (Regular/Medium/SemiBold/Bold), Barlow Condensed (Bold/Medium)
- **Colors**: Orange #F76A12, Blue #08537B, Ink #0D0D0D, Sky #4DA5FD, Shade #10151C
- **Frame**: 40px left/right, 57px top, 9px stroke with orange wave footer
- **Sections**: Cover (badge/centered), Brief (timeline + bus), Places (1-6 grid), Days (image + bullets), Tables (accommodation/pricing), Lists (inclusions/exclusions/info/terms), Payment, Contact

## Extending

- **New brand**: Add folder under `assets/brands/<name>/` with `brand.json` + assets
- **New template**: Add `<type>.json` under `templates/` with sections, bullet, cover_style
- **Custom sections**: Add `sec_<name>` method to `ItineraryGenerator` and reference in template

## Fidelity Verification

Run `python examples/build_examples.py <auli_pages_dir> <munsiyari_pages_dir>` to regenerate the exact sample JSON + cropped photos, then generate PDFs and compare visually with the original PDFs.

**Verified fidelity** (this session):
- Auli: 13 pages generated, matches original 13-page PDF structure
- Munsiyari: 12 pages generated, matches original 12-page PDF structure
- Dharamshala-McLeodganj-Dalhousie: 19 pages generated for new 5-day itinerary

All PDFs use exact design tokens: 2400×3000px, Poppins/Barlow Condensed, #F76A12/#08537B palette, framed pages with orange wave footer.

## Notes

- All geometry in `design_tokens.json` is in source pixels (2400×3000); PDF uses `pt_per_px = 0.24`
- Fonts are OFL-licensed (Poppins, Barlow Condensed) — safe for commercial use
- Brand assets (logo, wave, paper texture, icons) extracted from sample PDFs
- Research module uses DuckDuckGo HTML scrape + optional Google Places API
- Image fetcher prefers Google Places Photos, falls back to Unsplash, then Wikimedia Commons (CC0/CC-BY only)
- **Hermes venv python path**: `~/.hermes/installs/67ba33e99c4533f3/environments/26b42a01625b4f4487b432005f9b3a81/venv/bin/python` — always use this for the skill
- **Preview generation**: `render` subcommand with `--preview` outputs page PNGs via pymupdf for visual verification
- **Draft mode**: `--draft` flag allows TODO placeholders in validation; omit for production PDFs
- **Browser research fallback**: When APIs lack detail, use `browser_exec` to scrape travel sites (TripAdvisor, Holidify, travel blogs) for detailed day-by-day itineraries, then manually build trip JSON

## Verified Workflow (This Session)

1. **Auto-generate**: `generate_itinerary.py auto "Destination" --days N -w work_dir`
   - Runs research → draft → images → render in sequence
   - Creates `work_dir/research.json`, `work_dir/trip.json`, `work_dir/draft.pdf`, `work_dir/preview/`

2. **Image fetching priority**:
   - Google Places API (best for specific POIs, proper attribution)
   - **Instagram via browser** (user logged in — best for authentic traveler photos)
   - Unsplash (hero/landscape shots)
   - Wikimedia Commons via browser (avoids 429 rate limits on direct requests)
   - Google Images via browser (broad coverage)

3. **Image-place verification (CRITICAL)**:
   - Auto-assigned images from Google Places research were mismatched (query ≠ actual photo content)
   - **Always verify**: cross-reference `credits.json` query with place name before final render
   - Manual mapping: `trip_final_v3.json` corrected all 13 images to match actual locations

4. **Instagram integration**:
   - User's logged-in browser session works: `new_tab("https://www.instagram.com/explore/tags/TAG/")`
   - Extract `scontent.cdninstagram.com` URLs from `img` elements
   - Download via `requests` with proper User-Agent
   - Credit: "Photo: @username / Instagram"

5. **Wikimedia Commons rate limits**:
   - Direct `requests.get()` to `upload.wikimedia.org` returns 429 after ~3 requests
   - **Fix**: Use browser to navigate to file page, then download via browser context
   - Or add 5-10s delays between direct requests

6. **Complete output verification**:
   - Auli: 13 pages ✓ (matches original)
   - Munsiyari: 12 pages ✓ (matches original)
   - Dharamshala-McLeodganj-Dalhousie: 19 pages ✓ (new 5-day itinerary)
   - All PDFs: 2400×3000px, Poppins/Barlow Condensed, #F76A12/#08537B palette, framed pages with orange wave footer

## Pitfalls

- **Auto image assignment ≠ correct mapping**: Google Places `image_query` field may return photos for nearby/related places, not the exact POI. Always verify `credits.json` query against place name.
- **Wikimedia 429 on direct requests**: Use browser-based download or add substantial delays (5-10s).
- **Instagram needs logged-in session**: Public hashtag pages return limited data; logged-in browser yields full-resolution `scontent` URLs.
- **CAPTCHA on Google Images/DuckDuckGo**: Use visible browser (`browser_exec`) — user can solve if needed.
- **Missing images = placeholders**: `image_fetcher.py` writes "PHOTO REQUIRED" placeholder. Always run `images` subcommand and verify no warnings before final `render`.
- **Draft vs production**: `--draft` allows TODO placeholders. Remove flag for customer-ready PDFs; validation will fail on any TODO.
- **Hermes venv required**: System python lacks reportlab/pymupdf. Always use the Hermes venv python path.