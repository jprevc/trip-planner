# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

A family (typically two parents with young children) planning its own trips. They use the
viewer for two jobs:

- **Reviewing** a plan the planning agent (Claude Code) has written: reading research,
  decisions and day-by-day itineraries before booking, usually at home on a phone or laptop.
- **On the trip**, as a companion on a phone: what's today, where are we sleeping, the
  address and map link for the next place, what's the bad-weather fallback. Often outdoors,
  in cold or rain, with a child on one arm — glanceable and one-handed matters.

Design for the PC first (planning and review happen there), then adapt the chosen design
fully for the phone (the on-trip companion). Only the family reads its own trips.

## Product Purpose

A read-only window onto the trips folder (`$TRIPS_DIR`, default `~/Sync/travel`): one
directory per trip with `trip.yaml`, `itinerary/day-NN.md`, `research.md`,
`decisions.md`, `bookings.md`, `checklists/*.md` and `map.yaml`. The files are the source of
truth, written by the planning agent; the viewer only renders them. Success: the plan is
pleasant to review and, on the trip, the right information is two taps away.

## Positioning

A family tool, not a commercial product; open source so other families can run their own. Its value is that the plan lives in plain files an
agent edits, and the viewer turns any trip folder in the standard layout into a readable,
mappable guide without per-trip code. The same template serves every future trip.

## Operating Context

- Flask + Jinja templates + one CSS file, served by gunicorn in Docker on the home server
  (default port 8500). It has no login, so it belongs on a private network only.
- Trip files usually arrive via a sync tool (e.g. Syncthing); edits appear on reload.
- Trips differ widely: winter Arctic, summer coast, tropics. The design must not be themed
  to one destination.
- Map tiles from OpenStreetMap; driving routes from the public OSRM demo server, with a
  straight-line fallback when it fails.

## Capabilities and Constraints

- Read-only by design (writing from the server would race the sync tool): checklists render but
  can't be ticked.
- Content is Markdown written by an agent; the viewer must render whatever headings, tables,
  lists and links appear, not a fixed schema beyond the trip layout.
- A trip may have no `map.yaml`; the map then simply doesn't appear.
- Lists only folders named `<YYYY-MM>-<destination>` with a `trip.yaml`.

## Evidence on Hand

A fictional demo trip in `example/trips/2027-07-dolomites` (6 days, two bases, place details
with photos). The map design follows an earlier one-off trip app with day-numbered markers and
a routed driving line.

## Product Principles

1. The files are the truth; the viewer never adds facts or hides uncertainty markers
   (✔ verified / ~ estimate / ? open) the planner writes.
2. Today first: on a phone during the trip, the current day and the next place win.
3. One template for every trip; no per-trip code.
4. Quiet and legible over decorative; it's read in a hurry and in bad light.

## Accessibility & Inclusion

Readable outdoors on a phone: high contrast, large tap targets, no hover-only information.
