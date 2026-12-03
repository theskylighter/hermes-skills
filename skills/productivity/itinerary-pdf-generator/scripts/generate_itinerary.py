#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["reportlab>=4", "pillow>=10", "requests>=2.31", "pymupdf>=1.24"]
# ///
"""CLI for the itinerary PDF generator.

  research "Chopta, Uttarakhand" --days 3 --start 2027-01-15 -o work/research.json
  draft    work/research.json --type trek -o work/trip.json
  images   work/trip.json
  validate work/trip.json
  render   work/trip.json -o work/trip.pdf [--draft] [--preview work/png]
  auto     "Chopta, Uttarakhand" --days 3 -w work        (all of the above, draft render)
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from image_fetcher import ImageFetcher  # noqa: E402
from itinerary_generator import ItineraryError, ItineraryGenerator, load_json  # noqa: E402
from location_researcher import LocationResearcher, draft_trip  # noqa: E402


def save(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {p}")


def warn(items):
    for w in items:
        print(f"warning: {w}", file=sys.stderr)


def do_research(a, out):
    r = LocationResearcher(a.destination, a.origin, a.start, a.days, a.radius).research()
    save(out, r)
    print(f"{len(r['attractions'])} attractions, {len(r['activities'])} activities, {len(r['stays'])} stays, "
          f"{sum(map(len, r['web'].values()))} web results")
    warn(r["errors"])
    return r


def do_images(trip_path, providers):
    trip = load_json(trip_path)
    base = Path(trip_path).resolve().parent
    f = ImageFetcher(base / "images", providers)
    print(f"fetched {len(f.fill(trip, base))} images")
    warn(f.errors)
    save(trip_path, trip)


def do_render(trip_path, out, brand, draft, preview):
    warn(ItineraryGenerator(brand).generate(load_json(trip_path), out, Path(trip_path).resolve().parent, draft))
    print(f"wrote {out}" + (" (DRAFT: do not send to customers)" if draft else ""))
    if preview:
        import pymupdf
        Path(preview).mkdir(parents=True, exist_ok=True)
        for i, page in enumerate(pymupdf.open(out)):
            page.get_pixmap(dpi=100).save(f"{preview}/page-{i:02d}.png")
        print(f"previews in {preview}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("research", "auto"):
        p = sub.add_parser(name)
        p.add_argument("destination")
        p.add_argument("--origin", default="Delhi")
        p.add_argument("--days", type=int, default=3)
        p.add_argument("--start", help="YYYY-MM-DD")
        p.add_argument("--radius", type=int, default=60, help="km")
        if name == "research":
            p.add_argument("-o", "--output", default="research.json")
        else:
            p.add_argument("-w", "--workdir", required=True)
    p = sub.add_parser("draft")
    p.add_argument("research")
    p.add_argument("-o", "--output", default="trip.json")
    for name in ("images", "validate", "render"):
        sub.add_parser(name).add_argument("trip")
    sub.choices["render"].add_argument("-o", "--output", default="itinerary.pdf")
    sub.choices["render"].add_argument("--preview", help="folder for page PNGs")
    sub.choices["render"].add_argument("--draft", action="store_true", help="allow TODO placeholders")
    for name in ("draft", "auto"):
        sub.choices[name].add_argument("--type", choices=("trek", "pilgrimage", "leisure"), default="leisure")
    for name in ("images", "auto"):
        sub.choices[name].add_argument("--providers", default="google,unsplash,wikimedia")
    for name in ("render", "auto"):
        sub.choices[name].add_argument("--brand", default="trekshrek", help="name or folder")
    a = ap.parse_args(argv)

    providers = tuple(getattr(a, "providers", "").split(","))
    if getattr(a, "providers", None) and set(providers) - set(ImageFetcher.PROVIDERS):
        ap.error(f"--providers must come from {ImageFetcher.PROVIDERS}")
    try:
        if a.cmd == "research":
            do_research(a, a.output)
        elif a.cmd == "draft":
            save(a.output, draft_trip(load_json(a.research), a.type))
        elif a.cmd == "images":
            do_images(a.trip, providers)
        elif a.cmd == "validate":
            problems = ItineraryGenerator.validate(load_json(a.trip))
            print("\n".join(problems) or "valid")
            return 1 if problems else 0
        elif a.cmd == "render":
            do_render(a.trip, a.output, a.brand, a.draft, a.preview)
        else:
            w = Path(a.workdir)
            save(w / "trip.json", draft_trip(do_research(a, w / "research.json"), a.type))
            do_images(w / "trip.json", providers)
            do_render(w / "trip.json", w / "draft.pdf", a.brand, True, w / "preview")
    except (ItineraryError, ValueError, RuntimeError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
