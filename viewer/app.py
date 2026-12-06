"""Read-only web viewer for the trips folder: one directory per trip with a trip.yaml.

Every trip in the standard layout renders with the same templates:
trip.yaml, itinerary/day-NN.md, research.md, decisions.md, bookings.md,
checklists/*.md, an optional map.yaml (stops + per-day order) and optional
places/<id>.md place details (front matter + description, photo beside it).
"""

import datetime as dt
import html as htmllib
import os
import re
from pathlib import Path

import markdown
import yaml
from bs4 import BeautifulSoup, NavigableString
from flask import Flask, abort, render_template, send_from_directory
from markupsafe import Markup

TRIPS_DIR = Path(os.environ.get("TRIPS_DIR", "/trips"))
TRIP_RE = re.compile(r"^\d{4}-\d{2}-[a-z0-9-]+$")
GRID_COLS = "ABCDE"
GRID_ROWS = 5

# (slug, file inside the trip, nav title)
DOCS = [
    ("research", "research.md", "Research"),
    ("decisions", "decisions.md", "Decisions"),
    ("bookings", "bookings.md", "Bookings"),
    ("packing", "checklists/packing.md", "Packing"),
    ("before-we-leave", "checklists/before-we-leave.md", "Before we leave"),
]
DOCS_BY_SLUG = {slug: (path, title) for slug, path, title in DOCS}

app = Flask(__name__)


# ---------- markdown ----------

def md_to_html(text: str) -> tuple[str, list[dict]]:
    """Render markdown; return html and the h2 table of contents."""
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists", "toc", "attr_list"],
        extension_configs={"toc": {"permalink": False, "toc_depth": "2"}},
    )
    out = md.convert(text)
    toc = [{"id": t["id"], "name": htmllib.unescape(t["name"])}
           for top in md.toc_tokens for t in ([top] if top["level"] == 2 else top.get("children", []))
           if t["level"] == 2]
    # Task-list checkboxes (read-only).
    out = re.sub(r"<li>\s*\[ \]\s*", '<li class="task">', out)
    out = re.sub(r"<li>\s*\[[xX]\]\s*", '<li class="task done">', out)
    # External links open in a new tab.
    out = re.sub(r'<a href="(https?://)', r'<a target="_blank" rel="noopener" href="\1', out)
    out = time_rails(out)
    # Wide tables scroll inside their own box.
    out = out.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    return out, toc


TIME_RE = re.compile(r"^(\d{1,2}:\d{2}|~?\d{1,2}(:\d{2})?\s*h|\+.+|Morning|Afternoon|Evening|Night|Arrival|Lunch|Noon|All day)$", re.I)


def time_rails(html: str) -> str:
    """Lists whose items start with a bold time become a timed plan: time column + text."""
    if "<ul>" not in html:
        return html
    soup = BeautifulSoup(html, "html.parser")
    for ul in soup.find_all("ul", recursive=True):
        if ul.find_parent("li") is not None:
            continue
        items = ul.find_all("li", recursive=False)
        timed = [li for li in items
                 if li.contents and getattr(li.contents[0], "name", None) == "strong"
                 and TIME_RE.match(li.contents[0].get_text(strip=True))]
        if not items or len(timed) * 2 < len(items):
            continue
        ul["class"] = ["plan"]
        for li in items:
            time = soup.new_tag("span", attrs={"class": "time"})
            what = soup.new_tag("div", attrs={"class": "what"})
            if li in timed:
                strong = li.contents[0].extract()
                time.string = strong.get_text(strip=True)
                first = li.contents[0] if li.contents else None
                if isinstance(first, NavigableString):
                    first.replace_with(NavigableString(re.sub(r"^\s*[—–-]\s*", "", str(first))))
            for child in list(li.contents):
                what.append(child.extract())
            li.append(time)
            li.append(what)
    return str(soup)


# ---------- trip data ----------

def _read_yaml(path: Path) -> dict:
    if not path.is_file():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _parse_date(value) -> dt.date | None:
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def load_map(trip_dir: Path) -> dict | None:
    data = _read_yaml(trip_dir / "map.yaml")
    raw = data.get("stops") or {}
    if not raw:
        return None
    day_order = {int(k): list(v or []) for k, v in (data.get("days") or {}).items()}
    # Number stops in the order the trip first reaches them; unvisited stops last.
    order = []
    for d in sorted(day_order):
        for sid in day_order[d]:
            if sid in raw and sid not in order:
                order.append(sid)
    order += [sid for sid in raw if sid not in order]
    lats = [float(raw[s]["lat"]) for s in order]
    lons = [float(raw[s]["lon"]) for s in order]
    pad_lat = max((max(lats) - min(lats)) * 0.12, 0.05)
    pad_lon = max((max(lons) - min(lons)) * 0.12, 0.08)
    bounds = {"s": min(lats) - pad_lat, "n": max(lats) + pad_lat,
              "w": min(lons) - pad_lon, "e": max(lons) + pad_lon}

    def grid(lat: float, lon: float) -> str:
        c = int((lon - bounds["w"]) / (bounds["e"] - bounds["w"]) * len(GRID_COLS))
        r = int((bounds["n"] - lat) / (bounds["n"] - bounds["s"]) * GRID_ROWS)
        return f"{GRID_COLS[min(max(c, 0), len(GRID_COLS) - 1)]}{min(max(r, 0), GRID_ROWS - 1) + 1}"

    stops = []
    for n, sid in enumerate(order, 1):
        s = raw[sid]
        days = sorted(d for d, ids in day_order.items() if sid in ids)
        stops.append({
            "id": sid, "num": n, "name": str(s.get("name", sid)), "kind": s.get("kind", "sight"),
            "lat": float(s["lat"]), "lon": float(s["lon"]), "note": s.get("note", ""),
            "days": days, "grid": grid(float(s["lat"]), float(s["lon"])),
            "match": [str(m) for m in (s.get("match") or [])],
        })
    return {"stops": stops, "days": {str(k): v for k, v in day_order.items()},
            "bounds": bounds, "cols": GRID_COLS, "rows": GRID_ROWS}


GMAPS_RE = re.compile(r"^https?://(www\.)?(google\.[a-z.]+/maps|maps\.google\.[a-z.]+|maps\.app\.goo\.gl)")
PIN_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6.5-6.1-6.5-11.2A6.5 6.5 0 0 1 18.5 9.8'
           'C18.5 14.9 12 21 12 21z"/><circle cx="12" cy="9.8" r="2.4"/></svg>')
PLACE_FIELDS = ("address", "hours", "price", "website", "wikipedia", "photo", "photo_credit", "photo_source")


def _front_matter(text: str) -> tuple[dict, str]:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            head, body = text[4:end], text[end + 4:].lstrip("\n")
            try:
                meta = yaml.safe_load(head)
            except yaml.YAMLError:
                # A value like "price: ? not checked" is not valid YAML; one bad line should
                # not take the whole trip down, so fall back to plain "key: value" lines.
                meta = dict(line.split(":", 1) for line in head.splitlines()
                            if ":" in line and not line.lstrip().startswith("#"))
                meta = {k.strip(): v.strip().strip('"') for k, v in meta.items()}
            return meta if isinstance(meta, dict) else {}, body
    return {}, text


def load_places(trip_dir: Path, tmap: dict | None) -> dict:
    """Every place the viewer knows: map stops, plus places/<id>.md details (same id)."""
    places = {}
    for s in (tmap or {}).get("stops", []):
        places[s["id"]] = {"id": s["id"], "name": s["name"], "match": s["match"], "kind": s["kind"],
                           "num": s["num"], "days": s["days"], "grid": s["grid"], "lat": s["lat"],
                           "lon": s["lon"], "note": s["note"], "about": None, "detailed": False}
    pdir = trip_dir / "places"
    if pdir.is_dir():
        for f in sorted(pdir.glob("*.md")):
            meta, body = _front_matter(f.read_text(encoding="utf-8"))
            p = places.setdefault(f.stem, {"id": f.stem, "name": f.stem, "match": [], "kind": "sight",
                                           "num": None, "days": [], "grid": None, "lat": None,
                                           "lon": None, "note": "", "about": None})
            p["name"] = str(meta.get("name") or p["name"])
            p["match"] = p["match"] + [str(m) for m in (meta.get("match") or [])]
            for k in PLACE_FIELDS:
                p[k] = meta.get(k)
            if p.get("photo") and not (pdir / str(p["photo"])).is_file():
                p["photo"] = None
            p["about"] = Markup(md_to_html(body)[0]) if body.strip() else None
            p["detailed"] = True
    return places


DAY_TITLE_RE = re.compile(r"^Day\s+(\d+)\s+—\s+(\d{4}-\d{2}-\d{2})(?:\s+\(\w+\))?\s+—\s+(.+)$")


def parse_day(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    head = lines[0].lstrip("# ").strip() if lines else path.stem
    m = DAY_TITLE_RE.match(head)
    num = int(path.stem.removeprefix("day-"))
    date = _parse_date(m.group(2)) if m else None
    title = m.group(3) if m else head
    facts = {}
    body = []
    for line in lines[1:]:
        fm = re.match(r"^\*\*(Sleeping at|Weather expectation):\*\*\s*(.*)$", line)
        if fm and fm.group(1) not in facts:
            facts[fm.group(1)] = fm.group(2).strip()
        else:
            body.append(line)
    return {"num": num, "slug": path.stem.removeprefix("day-"), "date": date, "title": title,
            "facts": facts, "body": "\n".join(body)}


def load_trip(name: str) -> dict:
    if not TRIP_RE.match(name):
        abort(404)
    trip_dir = TRIPS_DIR / name
    if not (trip_dir / "trip.yaml").is_file():
        abort(404)
    meta = _read_yaml(trip_dir / "trip.yaml")
    days = [parse_day(p) for p in sorted((trip_dir / "itinerary").glob("day-*.md"))]
    docs = [(slug, title) for slug, rel, title in DOCS if (trip_dir / rel).is_file()]
    today = dt.date.today()
    today_day = next((d for d in days if d["date"] == today), None)
    dates = meta.get("dates") or {}
    tmap = load_map(trip_dir)
    return {"name": name, "dir": trip_dir, "meta": meta, "days": days, "docs": docs,
            "map": tmap, "places": load_places(trip_dir, tmap), "today": today_day,
            "start": _parse_date(dates.get("start")), "end": _parse_date(dates.get("end"))}


def list_trips() -> list[dict]:
    trips = []
    if TRIPS_DIR.is_dir():
        for d in sorted(TRIPS_DIR.iterdir(), reverse=True):
            if d.is_dir() and TRIP_RE.match(d.name) and (d / "trip.yaml").is_file():
                meta = _read_yaml(d / "trip.yaml")
                dates = meta.get("dates") or {}
                trips.append({"name": d.name, "meta": meta,
                              "start": _parse_date(dates.get("start")), "end": _parse_date(dates.get("end"))})
    return trips


def annotate_places(html: str, trip: dict) -> str:
    """Links that name a place get its map number; Google Maps links become the place's
    name (opens the place panel) plus a small map icon that keeps the Google Maps link."""
    names = []
    for p in trip["places"].values():
        for n in [p["name"], *p["match"]]:
            names.append((n.casefold(), p))
    names.sort(key=lambda x: -len(x[0]))

    def repl(m: re.Match) -> str:
        attrs, inner = m.group(1), m.group(2)
        text = htmllib.unescape(re.sub(r"<[^>]+>", "", inner))
        folded = text.casefold()
        place = next((p for n, p in names if n and n in folded), None)
        ref = ""
        if place and place["num"]:
            ref = (f'<button type="button" class="stop-ref k-{place["kind"]}" data-stop="{place["id"]}" '
                   f'aria-label="Show {htmllib.escape(place["name"])} on the map (stop {place["num"]})">'
                   f'{place["num"]}</button>')
        href = re.search(r'href="([^"]*)"', attrs)
        if href and GMAPS_RE.match(htmllib.unescape(href.group(1))):
            if place:
                name = (f'<button type="button" class="pname" data-place="{place["id"]}" '
                        f'aria-haspopup="dialog">{inner}</button>')
            else:
                name = f'<span class="pname plain">{inner}</span>'
            icon = (f'<a class="maplink" href="{href.group(1)}" target="_blank" rel="noopener" '
                    f'title="Open in Google Maps" aria-label="{htmllib.escape(text)} in Google Maps">{PIN_SVG}</a>')
            return f'{ref}<span class="placeref">{name}{icon}</span>'
        return ref + m.group(0)

    return re.sub(r"(<a\b[^>]*>)(.*?)</a>", repl, html, flags=re.S)


def fmt_date(d: dt.date | None, long: bool = False) -> str:
    if not d:
        return ""
    return d.strftime("%A %-d %B %Y" if long else "%a %-d %b")


app.jinja_env.filters["fdate"] = fmt_date


# ---------- routes ----------

@app.get("/")
def index():
    return render_template("index.html", trips=list_trips(), today=dt.date.today())


@app.get("/t/<name>/")
def trip(name: str):
    t = load_trip(name)
    notes = t["meta"].get("notes")
    notes_html = md_to_html(str(notes))[0] if notes else None
    return render_template("trip.html", trip=t, notes=Markup(notes_html) if notes_html else None,
                           active="overview", focus_day=None)


@app.get("/t/<name>/day/<num>")
def day(name: str, num: str):
    t = load_trip(name)
    slugs = [d["slug"] for d in t["days"]]
    if num not in slugs:
        abort(404)
    i = slugs.index(num)
    d = t["days"][i]
    body, _ = md_to_html(d["body"])
    body = annotate_places(body, t)
    facts = {k: Markup(annotate_places(md_to_html(v)[0].removeprefix("<p>").removesuffix("</p>"), t))
             for k, v in d["facts"].items()}
    grid = None
    if t["map"]:
        ids = t["map"]["days"].get(str(d["num"]), [])
        by_id = {s["id"]: s for s in t["map"]["stops"]}
        main = next((by_id[x] for x in ids if x in by_id and by_id[x]["kind"] == "sight"), None) \
            or next((by_id[x] for x in ids if x in by_id), None)
        grid = main["grid"] if main else None
    return render_template(
        "day.html", trip=t, day=d, content=Markup(body), facts=facts, grid=grid,
        active=f"day-{num}", focus_day=d["num"],
        prev=t["days"][i - 1] if i > 0 else None,
        next=t["days"][i + 1] if i + 1 < len(slugs) else None,
    )


@app.get("/t/<name>/<slug>")
def doc(name: str, slug: str):
    t = load_trip(name)
    if slug not in DOCS_BY_SLUG:
        abort(404)
    path = t["dir"] / DOCS_BY_SLUG[slug][0]
    if not path.is_file():
        abort(404)
    body, toc = md_to_html(path.read_text(encoding="utf-8"))
    return render_template("doc.html", trip=t, content=Markup(annotate_places(body, t)), toc=toc,
                           active=slug, doc_title=DOCS_BY_SLUG[slug][1], focus_day=None)


def _place(name: str, pid: str) -> tuple[dict, dict]:
    t = load_trip(name)
    p = t["places"].get(pid)
    if not p:
        abort(404)
    return t, p


@app.get("/t/<name>/place/<pid>")
def place(name: str, pid: str):
    t, p = _place(name, pid)
    return render_template("place.html", trip=t, p=p, active=None, focus_day=None)


@app.get("/t/<name>/place/<pid>/panel")
def place_panel(name: str, pid: str):
    t, p = _place(name, pid)
    return render_template("_place.html", trip=t, p=p, panel=True)


@app.get("/t/<name>/places/<fname>")
def place_media(name: str, fname: str):
    t = load_trip(name)
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.(jpe?g|png|webp)", fname):
        abort(404)
    return send_from_directory(t["dir"] / "places", fname, max_age=86400)


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html", trip=None), 404


@app.get("/healthz")
def healthz():
    return {"ok": True}
