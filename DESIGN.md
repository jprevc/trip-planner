---
name: Trip viewer
description: One road-atlas template for every family trip; the map is a page and the day's text is its legend.
colors:
  atlas-paper: "#fbfbf7"
  paper-shade: "#f1f2ea"
  sheet-white: "#ffffff"
  ink: "#18202a"
  ink-2: "#47505c"
  ink-3: "#6b7480"
  rule: "#d6d9cc"
  road-red: "#d33a2c"
  road-red-ink: "#b42d21"
  road-yellow: "#f2c12e"
  road-yellow-soft: "#fbf0c8"
  motorway-blue: "#2a5ba8"
  motorway-blue-soft: "#e4ebf6"
  land-green: "#dfead6"
  forest-ink: "#3f6b3a"
typography:
  display:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "clamp(30px, 3vw, 40px)"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.005em"
  headline:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "25px"
    fontWeight: 700
    lineHeight: 1.15
  title:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "19px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.01em"
  numeral:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.2
    fontFeature: "tnum"
  body:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
    fontFeature: "tnum"
  label:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "13px"
    fontWeight: 700
    letterSpacing: "0.14em"
rounded:
  none: "0"
  base-mark: "3px"
  disc: "50%"
spacing:
  rail: "24px"
  gutter: "14px"
  index-x: "20px"
  section: "38px"
components:
  badge:
    backgroundColor: "{colors.road-yellow}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "7px 10px"
  stop-disc:
    backgroundColor: "{colors.atlas-paper}"
    textColor: "{colors.road-red-ink}"
    rounded: "{rounded.disc}"
    size: "28px"
  stop-disc-active:
    backgroundColor: "{colors.road-red}"
    textColor: "{colors.sheet-white}"
    rounded: "{rounded.disc}"
    size: "28px"
  stop-ref:
    backgroundColor: "{colors.road-red}"
    textColor: "{colors.sheet-white}"
    rounded: "{rounded.disc}"
    size: "22px"
  index-row-active:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.atlas-paper}"
    rounded: "{rounded.none}"
    padding: "8px 20px"
  fact-strip:
    backgroundColor: "{colors.sheet-white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "9px 14px 10px"
  map-button:
    backgroundColor: "{colors.road-yellow}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    height: "52px"
    padding: "0 20px"
  today-card:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.atlas-paper}"
    rounded: "{rounded.none}"
    padding: "14px 16px"
---

# Design System: Trip viewer

## Overview

**Creative North Star: "The Road Atlas Spread"**

Every trip renders as a page of a printed road atlas. The map is a plate with grid references on its margins, not a widget in a card; the reading column is the plate's legend, with numbered places that match the numbered discs on the map. Paper and ink carry almost everything. Colour belongs to the road: red for the active day and its route, yellow for the whole trip's line and the masthead badge, blue for links and transit, pale green for land.

This is the one template for every trip (Arctic winter, summer coast, tropics), so nothing is themed to a destination. It was designed PC first, as a three-column spread at 1024px and up, then adapted for the phone as the on-trip companion: a day strip, a calm reading column, and the map as a full-screen sheet one tap away. Density is moderate: a reading measure of 68ch, ruled lists, no decoration that is not also information.

**Key Characteristics:**
- Paper white and ink, hard 1.5 to 3px ink rules, square-cornered containers.
- Barlow Condensed for headings, labels and every numeral; Barlow for reading.
- Numbered stop discs shared between text and map: one numbering system.
- Grid references (A to E across, 1 to 5 down) framing the map and quoted in the day's fact strip.
- Today's legs drawn red, cased in ink, over the yellow trip line.

## Colors

An atlas palette: near-white paper and blue-black ink, with saturated road colours used only where a road or a place means something.

### Primary
- **Road Red** (road-red): the active day and its route, the active stop disc, stop-ref buttons in the text. Its darker **Road Red Ink** (road-red-ink) is the readable version for text: disc numerals at rest, "Today" dates, pager labels.

### Secondary
- **Road Yellow** (road-yellow): the whole-trip driving line on the map, the masthead month badge, the phone Map button, text selection and the focus ring. **Road Yellow Soft** is reserved for quiet yellow fills.

### Tertiary
- **Motorway Blue** (motorway-blue): links and transit stops (airports, stations). Hover turns links to ink, not to a darker blue.
- **Forest Ink** (forest-ink): "useful" stops (hospital, pharmacy) on the map and in the text.
- **Land Green** (land-green): the ground under the map tiles and behind the map column while tiles load.

### Neutral
- **Atlas Paper** (atlas-paper): page background, masthead, map bar, legend.
- **Paper Shade** (paper-shade): row hover, table header cells, code and blockquote fills, the empty map plate.
- **Sheet White** (sheet-white): boxed elements that sit on the paper: fact strip, tables, checkboxes, pager cards, marker faces.
- **Ink** (ink): text, every structural rule, the active index row, the today card.
- **Ink 2 / Ink 3** (ink-2, ink-3): secondary text (meta, legend, toc) and tertiary labels (fact-strip terms, dates, group headings).
- **Rule** (rule): hairline dividers between rows, plan entries and table cells.

### Named Rules
**The Road Colour Rule.** Red, yellow, blue and green each mean one thing on the map, and the text uses the same meaning. Red is the active day; yellow is the whole trip; blue is transit or a link; green is land or a useful service. Never use them as decoration.

**The Legend Matches Rule.** Every legend swatch is drawn the way the map draws it: the same ring colour, the same casing, the same shape per stop kind.

## Typography

**Display Font:** Barlow Condensed (with Arial Narrow, sans-serif)
**Body Font:** Barlow (with system-ui, sans-serif)

**Character:** The condensed face is road-sign lettering: headings, uppercase labels, disc numerals, times and distances. Barlow underneath reads calmly at length. Both are self-hosted; tabular numerals are on everywhere.

### Hierarchy
- **Display** (700, clamp 30 to 40px, 1.08): the page title (day title, trip destination). 31px on phones.
- **Headline** (700, 25px, 1.15): section headings in the prose, each sitting on a 3px ink rule. The masthead trip title uses the same size.
- **Title** (700, 19px, 1.2): sub-sections, popup headings, the no-map plate heading.
- **Numeral** (700, 20px, 1.2): values in the fact strip (day count, grid square, driving total). Plan times use the condensed face at 17px.
- **Body** (400, 17px, 1.6): all reading text, max 68ch. Lists, tables (15px) and index rows (15px, 500) step down from it.
- **Label** (700, 12 to 14px, 0.08 to 0.16em, uppercase): fact-strip terms, index group headings, table headers, map title, pager "Day N", the badge.

### Named Rules
**The Condensed Numbers Rule.** Every number a reader scans for (day, time, grid square, kilometres, stop number) is set in Barlow Condensed bold with tabular figures.

## Layout

PC first. At 1024px and up the trip is a three-column atlas spread under a sticky 64px masthead (ink rule 3px below): a 248px day index (220px under 1280px), a reading column (padding clamp 24 to 56px, measure 68ch), and a sticky map column of minmax(420px, 42%) (minmax(360px, 38%) under 1280px) that fills the viewport height. Index and map stick below the masthead; only the reading column scrolls. Document pages swap the map for a 260px "On this page" column and open the map as an overlay. A trip without a map keeps its column as an empty gridded plate.

Below 1024px the spread becomes one column: the masthead drops to 56px and loses its meta; the day index becomes a sticky horizontal strip of discs with short dates, scroll-snapped, with the current day scrolled into view; plan documents sit on a second strip below it. The reading column pads 18px. A fixed yellow Map button (52px) opens the map as a full-screen sheet with a clip-path wipe up from the bottom. Wide tables scroll inside their frame; key-value tables stack.

Rhythm: 14px gutters inside ruled boxes, 20px index inset, 24px grid rails, 38px above each section rule.

### Named Rules
**The Spread Rule.** On a desktop the map is always on screen beside the text; never make the reader scroll or click to see where a place is.

## Elevation & Depth

Flat paper. Depth comes from ink rules and the paper/sheet-white step, not from shadows. Shadows appear only on things that float over the map or the page and must read as objects: map markers, the open popup, the phone Map button, and the stop-ref hover lift. All are soft, ink-tinted, and downward.

### Shadow Vocabulary
- **Marker lift** (`0 1px 4px rgba(24,32,42,.35)`): resting map markers.
- **Popup** (`0 6px 18px rgba(24,32,42,.22)`): map popups and the floating Map button (`0 6px 16px rgba(24,32,42,.25)`).
- **Table scroll edge**: a gradient shadow on the right edge while more of a table is hidden.

### Named Rules
**The Ink, Not Shadow Rule.** Boxes on the page are separated by a 1.5 to 3px ink rule. A shadow is only for something floating over the map or page.

## Shapes

Square corners on every container, control and box (fact strip, tables, popups, Leaflet controls, buttons, cards). The circle is reserved for stops: numbered discs in the index, on the map and in the text. A base (where the family sleeps) is the one exception, a square with a 3 to 4px corner, so lodging reads differently from sights at a glance. Rules are drawn at three weights: 3px for page-level divisions (masthead, section headings, pager, trip list), 2px for box frames, 1.5px for inner dividers, 1px hairlines in rule colour between rows.

## Components

### Stop disc (signature)
The numbered disc is the system's spine. 28px circle, condensed bold numeral, sheet-white face with a road-red ring (2.5px on the map, 2px in the index). Active: filled road red, white numeral, white ring with a red halo. Kinds change the ring colour: base (ink, rounded square), transit (motorway blue), useful (forest ink). On the map, overlapping discs fan apart and keep a 1.5px ink leader line back to an ink pin at the true point.

### Stop-ref button
A 22px filled disc placed before any link in the text that names a map stop. Clicking flies the map to that stop and flashes it. Same kind colours as the map. Hover scales to 1.12 with a small shadow.

### Day index
Rows of disc plus title plus date. The current page is an inverted ink row with a red disc; today's date shows "Today" in road red ink (yellow on the ink row). Group headings are uppercase condensed labels in ink 3.

### Fact strip
A ruled legend box on sheet white with a 2px ink frame and 1.5px ink cell dividers: Day (N of M), Date, Grid square, Driving (km and time, filled in by the map), Sleeping at, Weather. Cells wrap; on phones dates switch to their short form.

### Time rail
A day's timed plan renders as a ruled list: a 76px time column (62px on phones) set in condensed bold, a 2px ink rail on its right, the activity beside it, hairlines between entries.

### Map plate
A map bar (uppercase title, close button on phones), tiles slightly desaturated over land green, 24px grid-reference rails on the top and left edges (A to E, 1 to 5) with faint ink grid lines, a km scale in a ruled condensed box, Leaflet zoom controls redrawn as square 36px ink-framed buttons with drawn SVG glyphs, and a legend bar whose swatches match the markers. Routes: the trip line is road yellow cased in dark ochre; the focused day's legs are road red cased in ink, drawn on top.

### Buttons
- **Map button** (phones, doc pages): yellow, 2px ink frame, square, condensed uppercase label with a drawn map-fold SVG, floating bottom right.
- **Pager**: two sheet-white cards with a 1.5px rule border that darkens to ink on hover, an uppercase red-ink "Day N" label over the title.
- **Focus**: every focusable element gets a 3px road-yellow outline with a 5px ink halo.

### Today card
On the trip overview during an active trip: an ink bar with a 40px red disc, a yellow uppercase "Today" label and the day title; one tap to the day.

### Checklists
Drawn 16px square boxes with a 2px ink frame; done items fill ink with a yellow drawn tick and the text struck through in ink 3. Read-only.

### Place panel and phone menu (added 2026-12-06)

- **Place link:** in day plans a Google Maps link renders as the place name (blue, underlined button that opens the place panel) followed by a small ink-3 pin icon (17px, 2px stroke) that keeps the Google Maps link. No addresses in the day text.
- **Place panel:** on desktop it slides in over the map column (same width, 2px ink left rule, paper ground); on phone it is a full-screen sheet. Content: 3:2 photo on an ink band with its credit, the stop disc + name in Barlow Condensed 28px, days and grid, the description, a fact strip (address, hours, price) and square outlined uppercase action buttons (Show on our map, Google Maps, Wikipedia, Official website). Opened by `#place=<id>`, so Back closes it; also a standalone page at `/t/<trip>/place/<id>`.
- **Phone menu:** below 1024px the plan documents leave the index; a menu button at the right of the masthead opens a full-width drop-down (Overview, the documents, All trips) with 50px rows and the current page inverted in ink.

## Do's and Don'ts

### Do:
- **Do** keep one template for every trip; express a trip only through its content, map.yaml and the numbered stops, never per-trip colours or code.
- **Do** number every place the map knows, in the text and on the map, with the same disc and the same kind colour.
- **Do** set times, distances, grid squares and day numbers in Barlow Condensed bold with tabular figures.
- **Do** frame boxes with ink rules (3px page, 2px frame, 1.5px divider) on atlas paper or sheet white.
- **Do** design changes at the 1024px+ spread first, then adapt them to the phone strip, column and map sheet.
- **Do** draw icons as inline SVG strokes in currentColor (map fold, close cross, zoom plus and minus).

### Don't:
- **Don't** use the road colours as decoration; each means one thing on the map.
- **Don't** round containers or controls; circles are for stops only.
- **Don't** put card shadows on page content; shadows are for markers, popups and the floating Map button.
- **Don't** theme the template to a destination (snow, beach or tropical palettes or imagery).
- **Don't** hide information behind hover; every fact has to work one-handed on a phone outdoors.
- **Don't** use glyph or emoji icons or an icon font.
