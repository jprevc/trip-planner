---
version: 1
slug: "viewer-templates-base-html"
primary_target: "viewer/templates/base.html"
related_targets: ["viewer/templates","viewer/static"]
---

## Scope

The trip viewer (`viewer/`): trip index, trip overview, day pages, plan documents (research, decisions, bookings, checklists). Mode: read. Desktop first for review; then fully adapted for phone as the on-trip companion. One template for every trip.

## Direction contract

THESIS: The trip is a road-atlas spread: the map is a page, not a widget, and the day's text is its legend. It refuses the travel-app card stack and the plain docs site.

OWN-WORLD: Atlas paper white (#fbfbf7) and ink (#18202a); road red (#d33a2c) for today's route and the active day; road yellow (#f2c12e) for the trip's driving line and the masthead badge; motorway blue (#2a5ba8) for links and transit; land green (#dfead6) under the map. Barlow Condensed for headings, labels and numerals; Barlow for reading. Hard 1.5–3px ink rules, square corners, numbered red stop discs, a ruled fact strip. Grid references (A–E / 1–5) frame the map.

STORY: The reader sees where they are in the trip, reads the day's plan in a calm column, and finds each place on the map by its number; on a phone they get today first and one tap to the map.

FIRST VIEWPORT: Desktop: 72px ink-ruled masthead (yellow badge, trip title, dates/budget at right). Three columns: 240px day index (numbered discs, active day inverted ink), 620px reading column (title, ruled fact strip, timed plan), map filling the rest with grid-reference margins and a legend. Phone: masthead, horizontal day strip, reading column; a fixed Map button opens the map full screen.

FORM: grounded candidate 1 of 7 (road atlas), chosen as the pick over the rolled assignment; seed:6cf9a13ecc17d02a

Signature interaction: the numbered stops in the text and the numbered discs on the map are one system — clicking a disc or a numbered place in the text flies the map there and highlights the stop; today's legs drawn red over the yellow trip line.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
