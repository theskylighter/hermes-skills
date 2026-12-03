# Browser-Based Research Workflow

When API keys are unavailable or insufficient, use the Hermes `browser_exec` tool to scrape travel websites for detailed itinerary data.

## Target Sites for Indian Hill Station Itineraries

| Site | Strengths | Selectors/Notes |
|------|-----------|-----------------|
| TripAdvisor | Attractions list, reviews, photos | `.attraction-element`, `.review-container` |
| Holidify | Day-wise itineraries, best time, how to reach | `.itinerary-day`, `.place-card` |
| MakeMyTrip | Package itineraries, hotel listings | `.itinerary-day-wrapper`, `.hotel-card` |
| Travel blogs (smitebhattacharya.com, onmycanvas.com, etc.) | Personal detailed accounts | Article content, `.post-content` |
| Tourism board sites (himachaltourism.gov.in) | Official info, permits, advisories | `.destinations`, `.advisories` |

## Browser Exec Pattern

```python
# Search for itinerary
tab = new_tab("https://duckduckgo.com/?q=Dharamshala+McLeodganj+Dalhousie+5+day+itinerary+detailed")
wait_for_load()

# Click first relevant result
js("document.querySelector('.result__snippet a').click()")
wait_for_load()

# Extract full page text
content = js("document.body.innerText")

# Or extract specific sections
itinerary = js("Array.from(document.querySelectorAll('.itinerary-day')).map(el => el.innerText)")
```

## Research Checklist for New Destination

1. **Attractions**: Top 10-15 places with descriptions, types (temple, viewpoint, lake, trek, waterfall, market, monastery)
2. **Day-wise flow**: Logical geographic grouping (minimize backtracking)
3. **Accommodation**: 3-5 options with ratings, areas (Mall Road, near temple, valley view)
4. **Transport**: Nearest airport (Gaggal/Kangra for Dharamshala), railway (Pathankot), road distance from Delhi
5. **Weather**: Best months, temperature ranges by season, snow/rain advisories
6. **Permits/Fees**: Wildlife sanctuary entry, restricted area permits, temple timings
7. **Local tips**: Altitude sickness, AC off in hills, road conditions, seasonal closures
8. **Images**: Note specific places needing photos (hero cover, day images, places grid)

## Converting to Trip JSON

After browser research, manually construct trip JSON matching the schema:
- `cover`: title_lines, duration, route, subtitle, image_query
- `places`: 5-8 entries with name, image_query
- `days`: day 0 (travel), days 1-N (activities), final day (return)
- `accommodation`: per-night with property, sharing, meals
- `pricing`: quad/triple/double with prices
- `inclusions`/`exclusions`: from template + destination-specific
- `info`: transport, weather, altitude, permits, pickup points
- `points_to_note`/`terms`: from brand.json + destination-specific

## Example: Dharamshala-McLeodganj-Dalhousie Research

Search queries used:
- "Dharamshala McLeodganj Dalhousie 5 day itinerary detailed"
- "Dharamshala best places to visit 3 days"
- "Dalhousie Khajjiar Kalatop Dainkund itinerary"
- "How to reach Dharamshala from Delhi road distance"
- "Dharamshala weather December temperature"
- "Dharamshala hotels McLeodganj Mall Road"

Key findings incorporated:
- Khajjiar = Mini Switzerland, en route to Dalhousie
- Dainkund = highest peak in Dalhousie (2,755m)
- Kalatop = wildlife sanctuary with deodar forests
- Kangra Fort = oldest/largest fort, on return route
- Masroor Temples = rock-cut, optional detour
- Tea Gardens = Narghota, near Dharamshala
- St. John's Church = 1852 neo-Gothic, Lord Elgin memorial
- Gyuto Monastery = tantric meditation center
- Norbulingka = Tibetan arts preservation
- Altitude: McLeodganj 2,082m, Dalhousie 1,970m, Dainkund 2,755m
- AC off in hills Nov-Mar (transport norm)

## Pitfalls

- **Bot detection**: Google/DuckDuckGo show CAPTCHAs — use direct site URLs instead
- **Dynamic content**: Some sites need JS rendering — `browser_exec` handles this
- **Rate limits**: Add delays between requests, rotate queries
- **Incomplete data**: Blog posts may miss practical details — cross-reference multiple sources
- **Outdated info**: Check publication dates, prefer 2024-2025 content

## Browser-Based Image Fetching (Instagram, Google Images, Wikimedia)

### Instagram (Logged-in Browser)

**Best for**: Authentic traveler photos of specific locations (waterfalls, temples, viewpoints, cafes).

**Workflow**:
```python
# 1. Navigate to hashtag/location page (user must be logged in browser)
tab = new_tab("https://www.instagram.com/explore/tags/bhagsunagwaterfall/")
wait_for_load()
time.sleep(5)  # let JS load images

# 2. Extract scontent URLs
images = js("""
Array.from(document.querySelectorAll('img')).map(img => ({
    src: img.src,
    alt: img.alt,
    width: img.naturalWidth,
    height: img.naturalHeight
})).filter(img => img.src && img.src.includes('scontent') && img.width > 400 && img.height > 400)
""")

# 3. Download with requests + proper User-Agent
import requests
headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}
r = requests.get(url, headers=headers, timeout=30)
```

**Crediting**: "Photo: @username / Instagram" (extract from alt text or profile link)

**Limitations**: Public pages only show ~12 images; logged-in session yields more. No API access to full feed.

### Google Images (Browser)

**Best for**: Broad coverage when specific POI photos unavailable.

**Workflow**:
```python
tab = new_tab("https://www.google.com/search?q=QUERY&tbm=isch")
wait_for_load()
time.sleep(2)
# Handle CAPTCHA if presented (visible browser)
images = js("""Array.from(document.querySelectorAll('img')).map(...)""")
```

### Wikimedia Commons (Browser — Avoids 429)

**Best for**: CC0/CC-BY licensed photos of landmarks, historical sites.

**Problem**: Direct `requests.get()` to `upload.wikimedia.org` returns 429 after ~3 requests.

**Fix**: Use browser to navigate to file page, then download:
```python
tab = new_tab("https://commons.wikimedia.org/wiki/File:FILENAME.jpg")
wait_for_load()
# Get full-size image URL
img_src = js("document.querySelector('#file img, .fullImageLink a, .mw-file-element').src")
# Download via browser context or use the URL with proper Referer header
```

Or add 5-10s delays between direct requests.

### Provider Priority for Missing Images

1. **Google Places API** (if key available) — specific POI, proper attribution
2. **Instagram** (logged-in browser) — authentic traveler photos
3. **Unsplash** (search page scrape) — hero/landscape shots
4. **Wikimedia Commons** (browser) — CC0/CC-BY landmarks
5. **Google Images** (browser) — fallback broad search