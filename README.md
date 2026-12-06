# Trip planner

Plan family trips with [Claude Code](https://claude.com/claude-code), and read
them in a road-atlas style web viewer with an interactive map.

The plan lives in plain Markdown and YAML files in a folder you own: research,
decisions, a day-by-day itinerary, bookings, checklists and the map's stops.
Claude Code is the planning agent. It follows the conventions in
[`CLAUDE.md`](CLAUDE.md), asks what it needs, researches, and writes everything
to those files. The viewer turns any trip folder into a readable guide, on a PC
for reviewing and on a phone during the trip.

![Overview of a demo trip: day list, trip facts and a map of the route with numbered stops](docs/overview.jpg)

![A day page with the timed plan, and the details panel for one place with a photo](docs/day-and-place.jpg)

<img src="docs/phone.jpg" alt="The same viewer on a phone: day strip, today's facts and plan, and a map button" width="300">

*Screenshots show the fictional demo trip in [`example/trips`](example/trips).*

## What you get

- **A planning workflow for Claude Code** ([`CLAUDE.md`](CLAUDE.md)): intake from your
  family profile, research with sources, an explicit car-vs-public-transport decision,
  a realistic day-by-day plan for the kids' ages, packing and before-we-leave
  checklists, map stops, and a decision log so nothing is re-argued. Facts are marked
  **✔ verified**, **~ estimate** or **? open**.
- **Templates and a scaffolder** for a new trip (`templates/`, `new-trip.sh`).
- **A read-only viewer** (`viewer/`, Flask in Docker):
  - trip overview, one page per day, and the research, decisions, bookings and
    checklists as pages;
  - a Leaflet/OpenStreetMap map with numbered stops that match the numbers in the
    text, grid references, driving routes (OSRM) and the day's legs in red;
  - a details panel for each place (photo, description, hours, price, links), opened
    by tapping its name; a small pin next to the name opens Google Maps;
  - a phone layout: day strip, today first, full-screen map, menu for the documents.

## Quick start

You need [Claude Code](https://claude.com/claude-code) and, for the viewer, Docker.

1. **Clone** this repo and pick a trips folder: by default `~/Sync/travel` (any folder
   works; set `TRIPS_DIR` to change it). Keep it outside this repo, as it holds your
   family's data.
2. **Start a trip:**

   ```sh
   ./new-trip.sh 2027-07 dolomites      # creates $TRIPS_DIR/2027-07-dolomites/
   ```

   The first run also creates `$TRIPS_DIR/family.yaml`. Fill it in: who travels,
   children's birth months, interests, pace, home airports.
3. **Plan:** open Claude Code in this repo and describe the trip
   ("a week in the Dolomites in July, two bases, easy hikes"). `.claude/settings.json`
   gives it access to `~/Sync/travel`; for another folder, start it with
   `claude --add-dir "$TRIPS_DIR"`.
4. **Read the plan** in the viewer (below). When the plan is settled, ask Claude for
   *place details* to get a photo and description for every place.

## The viewer

```sh
cd viewer
docker compose up -d --build                              # serves $TRIPS_DIR (default ~/Sync/travel)
TRIPS_DIR=../example/trips docker compose up -d --build   # or try the demo trip
```

Then open http://localhost:8500 (change the port with `TRIP_VIEWER_PORT`).

It mounts the trips folder read-only and lists every folder named
`<YYYY-MM>-<destination>` that has a `trip.yaml`. Edits to the files show up on
reload, so a synced folder (Syncthing, Dropbox, …) works well for reading the plan on
your phone.

To run it without Docker:

```sh
cd viewer
pip install -r requirements.txt
TRIPS_DIR=../example/trips gunicorn -b 127.0.0.1:8500 app:app
```

> **The viewer has no login.** Keep it on your home network or a private VPN
> (e.g. Tailscale); don't expose it to the internet. The browser loads map tiles from
> OpenStreetMap and routes from the public OSRM demo server, so the map needs internet.

## Trip folder layout

```
$TRIPS_DIR/
├── family.yaml                  # who we are: travellers, preferences, home base
└── 2027-07-dolomites/
    ├── trip.yaml                # dates, destination, budget, status, bases
    ├── itinerary/day-01.md …    # one file per day
    ├── research.md  decisions.md  bookings.md
    ├── checklists/packing.md  checklists/before-we-leave.md
    ├── map.yaml                 # stops (lat/lon) and each day's route
    └── places/<id>.md + .jpg    # optional place details, added on request
```

The [demo trip](example/trips/2027-07-dolomites) shows every file filled in.

## Customising

- **Your own setup:** put machine-specific notes (the viewer's address, deploy
  commands, older trips) in `CLAUDE.local.md`. Claude Code reads it, and git ignores it.
- **Planning rules:** edit [`CLAUDE.md`](CLAUDE.md) and `templates/`.
- **Design:** the viewer's design system is written up in [`DESIGN.md`](DESIGN.md).
  Every trip uses the same template; there is no per-trip styling.

## Licence

MIT, see [`LICENSE`](LICENSE). Bundled third-party files keep their own licences:
[Leaflet](viewer/static/vendor/leaflet/LICENSE) (BSD-2-Clause) and the
[Barlow fonts](viewer/static/fonts/OFL.txt) (SIL Open Font License 1.1). The demo
trip's photos are from Wikimedia Commons; each place file credits its photo's author
and licence.
