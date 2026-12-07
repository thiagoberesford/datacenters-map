---
name: Datacenter Map
description: A world choropleth drawn as a hydrographic sheet — AI adoption shaded as depth zones in one petroleum ramp, annotated with ink marginalia, a three-parameter sounding, sized attributed circles and honest data states.
world: "static-world-choropleth-map-348e·32665cfd·2026-12-05·r0"
colors:
  chart-paper: "oklch(95.5% 0.006 250)"
  chart-paper-deep: "oklch(91% 0.009 250)"
  plate-paper: "oklch(99.5% 0.005 250)"
  ink: "oklch(16% 0.014 225)"
  ink-secondary: "oklch(29% 0.014 225)"
  ink-muted: "oklch(47% 0.016 225)"
  hairline: "oklch(80% 0.011 250)"
  ink-rule: "oklch(34% 0.014 225)"
  petroleum-blue: "oklch(46% 0.09 218)"
  light-teal: "oklch(80% 0.09 195)"
  on-ink: "oklch(78% 0.01 240)"
  error-on-ink: "oklch(74% 0.17 27)"
  depth-1: "oklch(93% 0.02 218)"
  depth-2: "oklch(85% 0.05 218)"
  depth-3: "oklch(74% 0.07 218)"
  depth-4: "oklch(60% 0.08 218)"
  depth-5: "oklch(46% 0.09 218)"
  depth-6: "oklch(33% 0.08 220)"
typography:
  display:
    fontFamily: "Chivo Mono, ui-monospace, monospace"
    fontSize: "2.074rem"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "-0.03em"
  headline:
    fontFamily: "Chivo Mono, ui-monospace, monospace"
    fontSize: "1.2rem"
    fontWeight: 800
    lineHeight: 1.05
    letterSpacing: "-0.03em"
  title:
    fontFamily: "Chivo Mono, ui-monospace, monospace"
    fontSize: "1rem"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  body:
    fontFamily: "Chivo Mono, ui-monospace, monospace"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Chivo Mono, ui-monospace, monospace"
    fontSize: "0.75rem"
    fontWeight: 400
rounded:
  card: "0"
spacing:
  3xs: "2px"
  2xs: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "40px"
  2xl: "64px"
  3xl: "96px"
components:
  marginalia-plate:
    backgroundColor: "{colors.plate-paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "12px 16px"
  sounding-slider:
    width: "150px"
  mix-slider:
    width: "150px"
  lens-toggle-button:
    backgroundColor: "{colors.plate-paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "2px 4px"
    height: "32px"
  lens-toggle-button-active:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.light-teal}"
  country-panel:
    backgroundColor: "{colors.plate-paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "12px 16px"
    width: "340px"
  counter-plate:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.on-ink}"
    rounded: "{rounded.card}"
    padding: "8px 16px"
    width: "190px"
  counter-figure:
    textColor: "{colors.light-teal}"
  today-counter-figure:
    textColor: "{colors.light-teal}"
  retry-button:
    backgroundColor: "{colors.plate-paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
    padding: "8px 16px"
  retry-button-hover:
    backgroundColor: "{colors.chart-paper-deep}"
  state-badge:
    textColor: "{colors.ink-secondary}"
    rounded: "{rounded.card}"
    padding: "0 4px"
  nav-link-active:
    textColor: "{colors.petroleum-blue}"
  panel-close-active:
    textColor: "{colors.petroleum-blue}"
  panel-route:
    textColor: "{colors.ink-secondary}"
  legend-swatch:
    width: "24px"
    height: "13px"
---

# Design System: Datacenter Map

## Overview

**Creative North Star: "The Hydrographic Sheet"**

The site is a printed hydrographic chart that happens to live in a browser, not a dashboard. The map is the sheet itself: a full-viewport expanse of light blue-grey paper on which AI adoption is shaded like depth zones in one petroleum ramp. Everything else is marginalia — square, 2px ink-bordered plates pinned to the corners of the sheet carrying the title block, the sounding, the depth legend, the collapsible today counters, the country panel and the revision note. The category's reflex (the dark-console dashboard) is the confirmed anti-reference; nothing glows, nothing floats, nothing is glossy.

Depth is never decoration, it is a claim. The ramp legend names each depth step and counts the economies in it; the diagonal ink hatch says "a shared regional estimate, not a national observation" without erasing the tint underneath; unpainted countries say "needs review" in the tooltip rather than fabricating a zero. The today plates say "since 00:00 GMT+00:00" (one shared day boundary, v7) and carry a declared-extremes envelope under every figure, so the uncertainty is always in view, never just the point estimate. The sounding hands the visitor the chain's three assumptions — requests, model mix, carbon lens — and says in one line that they are assumptions, not measurements. Every carbon figure names its lens. The country panel reads one country in full and, when routed, names its compute region as a routing assumption in text — never as a drawn link (v7: a country-level attribution drawn as a physical line reads as a measured connection, which it is not). The map shows one open world, never wrapped copies of it. The circles are sized by the model's own attributed electricity and say so: "attribution, not a measurement". The OpenStreetMap inventory of data-center locations appears as small ink dots — a general inventory, locations only, no consumption data — and the Filters plate says in one line that filtering changes what renders, never the numbers. Honesty is rendered, not footnoted.

The whole sheet speaks in one voice: Chivo Mono at every level, because every figure on this sheet is a measurement and the board's face is its material, not a costume. Ink on paper, 2px bars outside, 1px hairlines inside, flat all the way down.

**Key Characteristics:**
- Light chart paper with blue-black ink; the dark-console dashboard is explicitly refused
- One petroleum ramp (six steps) is the only field of colour; light teal lives only on ink — live figures and the pressed lens state
- Square marginalia plates with 2px ink borders — a left column stacks the title and sounding plates, the rest pin to corners
- Diagonal ink hatch marks estimated values; it overlays, never replaces, the tint beneath
- The sounding owns exactly three parameters; the chain is multiplicative and says so in one line
- Every live figure carries its declared-extremes envelope; every carbon figure names its lens
- Circles are sized by the model's attributed electricity and carry the attribution line; routing is a text claim in the country panel, never a drawn line (v7)
- One open world, never wrapped copies — Atlantic spine, the frame ~10% wider than the fitted globe, the wider zoom as the floor
- The OSM data-center inventory renders as small ink dots (2.2px at 0.45) — locations only, caveat rendered where the dots render
- Chivo Mono everywhere, tabular by nature; small print is the working size
- Flat: borders, tonal paper and ink inversion carry all depth; no shadows ship

## Colors

A paper-and-ink chart system with a single petroleum depth ramp as the only chromatic field.

### Primary
- **Petroleum Blue** (oklch(46% 0.09 218)): the owner's anchor and the interactive voice — current nav link, active link state, focus ring, and the accent-color of both sounding sliders. It is not a separate accent: it is exactly depth step 5 of the ramp, so what you interact with is what the map shades with.
- **The Depth Ramp** (depth-1 oklch(93% 0.02 218) → depth-6 oklch(33% 0.08 220)): the only field of colour on the sheet. Six steps, one hue, from shallowest (under 10% adoption) to deepest (50% and up), mirrored as sRGB hex in app.js for MapLibre. Depth-5 doubles as the accent; depth-3 at 0.5 opacity fills the infrastructure circles; depth-6 is the deepest zone.

### Secondary
- **Light Teal** (oklch(80% 0.09 195)): the owner's second anchor, reserved for ink surfaces — the live figures on the counter plates and the pressed lens button's text. It never appears on paper.

### Neutral
- **Chart Paper** (oklch(95.5% 0.006 250)): the map ground and page background; the unpainted sea.
- **Deep Paper** (oklch(91% 0.009 250)): skeleton fills, button hover, and the needs-review country fill — visibly "there but unpainted," distinct from paper.
- **Plate Paper** (oklch(99.5% 0.005 250)): the near-white face of marginalia plates, the country panel and the tooltip; one tonal step above the ground so plates read as pasted-on paper.
- **Blue-Black Ink** (oklch(16% 0.014 225)): body text, plate borders, the counter plate ground, country outlines, the dc dots and circle strokes (sRGB mirror #070f12 in app.js).
- **Ink Secondary** (oklch(29% 0.014 225)): tooltip body text, sounding labels, the routing-assumption line, panel today block, attribution links.
- **Ink Muted** (oklch(47% 0.016 225)): plate captions, legend counts, dt labels, envelope lines in the panel, footnotes, the revision note — small print on paper.
- **On-Ink** (oklch(78% 0.01 240)): label text on the black counter plates; the declared-extremes envelope line runs on-ink at 0.75 opacity, one step quieter than the label above it.
- **Ink Rule** (oklch(34% 0.014 225)): 1px swatch, badge and lens-button outlines.
- **Hairline Rule** (oklch(80% 0.011 250)): 1px internal separators (legend note, panel today block, table rows); the disabled sliders' accent-color.
- **Error-on-Ink** (oklch(74% 0.17 27)): the failed-signal state on counter plates — the one warm note in the system, and only as an honest error.

### Named Rules
**The One Field Rule.** The six-step petroleum ramp is the only field of colour any surface may paint with. Ink, paper and the two anchors complete the palette; nothing else exists.

**The Teal-on-Ink Rule.** Light teal lives only on ink: the live figures on the counter plates and the pressed lens button's text. It never tints paper, borders or the map.

**The Mirror Duty.** MapLibre v5 cannot parse oklch() or var() in paint properties, so app.js hardcodes sRGB hex mirrors of the ramp and key grounds (#daebf1 → #003e51, #dce2e7, #070f12, #edf1f4, and INFRA_FILL #77b6c8 mirroring depth-3). tokens.css is normative; whenever a token changes, its app.js mirror changes in the same commit. A drift between the two is a defect.

## Typography

**Display Font:** Chivo Mono (with ui-monospace, monospace)
**Body Font:** Chivo Mono (with ui-monospace, monospace)
**Label/Mono Font:** Chivo Mono — the only face; weights 400, 500, 800 ship from Google Fonts.

**Character:** A single monospaced voice, weight 800 for headings and figures, 400 for prose. It reads as an instrument, not a costume: every figure on the sheet is a measurement, so the face that draws the counters draws the titles too.

### Hierarchy
- **Display** (800, 2.074rem, line-height 1.05, letter-spacing -0.03em): the methodology page's H1 — the largest type the build ships. Map-page headings stay far smaller.
- **Headline** (800, 1.2rem, line-height 1.05): the generic H2 (base 30ch measure); on the methodology page it steps to 1.44rem.
- **Title** (800, 1rem, line-height 1.2): plate headings — the sheet's title block, the country panel's name, tooltip country names.
- **Body** (400, 1rem, line-height 1.55): default prose; methodology body text runs at 0.875rem with a 68ch ceiling, plain paragraphs 65ch.
- **Label** (400, 0.75rem): the sheet's working small print — legend rows, plate captions, counter labels and envelopes, panel dt labels, the routing line and footnotes, the revision note.

Figures outrank headings on this sheet: the today-counter figures run at 1.44rem/800 in light teal — larger than any map-page heading, because the measurement is the point. Slider readouts (the sounding count, the "X.XX Wh/req" mix readout) run 800 at 1rem, right-aligned.

### Named Rules
**The Measurement Rule.** One face for the whole sheet. Numerals are tabular by nature of the mono face and explicitly so via font-variant-numeric where annotated (.num, .figure); a second typeface never enters the system.

**The Small-Print Rule.** The sheet speaks in marginalia sizes: headings on the map page stay at 1rem or below, and only a document page may rise to display size. Do not inflate map-page headings.

## Layout

The map page is a top bar plus the sheet: the map fills `calc(100vh - 47px)` (min 480px) edge to edge, and every other element is pinned marginalia. The map renders one open world, never wrapped copies: on load it fits the full-world bounds once ([-180, -78] to [180, 78], padding top 16 / bottom 40 / sides 16, duration 0) with the Atlantic as the spine, then opens the frame ~10% wider than the fitted globe (jumpTo fitZoom − log2(1.1)); that wider zoom is the resting frame, and minZoom sits two stops below it (setMinZoom(z − 2), v5 owner direction), so the visitor can always zoom out while the resting view keeps the whole world in frame; panning is constrained only after load (maxBounds ±179.9 post-load — an as-built MapLibre constraint, see the One Open World Rule). A left marginalia column pins upper-left and stacks the title plate and the sounding plate with a 12px gap — plates inside it flow, they don't pin. The sounding plate holds its three controls in one column: requests slider, model-mix slider, lens toggle. The depth legend pins lower-left (width 224px); the right column pins upper-right and stacks the ink counter column (min-width 190px: one "today" header row with a chevron, the collapse control, over the four footprint plates — requests, energy, CO2e in the active lens, water in the compute lens) above the Filters plate; the revision note sits lower-right (max-width 320px, transparent, right-aligned). The country panel opens bottom-center (max-width 340px, max-content width) on a click and closes with its own glyph. The tooltip follows the pointer at a 16px offset, clamped to the sheet's edges. Nothing overlaps; the map canvas is keyboard-focusable with an aria-label so the sheet is not the only carrier of its information.

The methodology page inverts the ratio: a single readable column (max-width 78ch, 40px/64px vertical padding) with 2px ink rules opening each section, tables and formula blocks set in the same border grammar.

Spacing runs on a 2px-base scale (2 / 4 / 8 / 12 / 16 / 24 / 40 / 64 / 96px). Plate padding is 12px 16px; the counter plate is 8px 16px. At max-width 60rem (960px) the sheet gives up the pinned layout: the map becomes a 50vh block (min 270px) and the marginalia flows beneath it in priority order — the left column, legend, panel and counters go static; plates compact to 4px 12px padding; sounding rows lose their top margins; the lens buttons keep their 32px floor; counters reflow two-per-row (min-width 130px) at 1rem figures with compacted cell padding (2px 12px). At max-width 45rem (720px) methodology tables stack into hairline-separated blocks — resolving the long-standing source-link wrap finding (the style.css waiver stamp carries a RESOLVED record). At max-width 40rem (640px) gutters tighten to 16px. Body copy keeps 65–75ch.

### Named Rules
**The One Open World Rule.** The map renders a single copy of the world, never wrapped copies — owner direction. On load the sheet fits the full-world bounds once with the Atlantic as the spine, then opens the frame ~10% wider than the fitted globe (jumpTo fitZoom − log2(1.1)); that wider zoom is the resting frame, and minZoom sits two stops BELOW it (setMinZoom(z − 2), v5 owner direction), so the visitor can always zoom out — the frame is never snapped shut — while the resting view still keeps the whole world in frame with breathing room. Panning is constrained by maxBounds of ±179.9 set strictly after load. As-built constraints — both MapLibre v5 singularities under renderWorldCopies:false break calcMatrices with a null-index TypeError: setting maxBounds in the Map constructor, and bounds spanning exactly the world width (±180.0) even after load. Hence ±179.9, applied post-load; both workarounds are commented in site/app.js.

## Elevation & Depth

Flat, explicitly. Nothing on the sheet ships a box-shadow; the one shadow token in the scaffold (--shadow-card) is declared and dormant. Depth is conveyed three ways, all ink-and-paper: a 2px ink border separates a plate from the ground; a tonal step of paper (plate-paper over chart-paper) reads as pasted-on material; and inversion — an ink-grounded counter plate, or the pressed lens button — is reserved for live measurement and the active state. Map symbology runs translucent so the sheet shows through: the OSM dots at 0.45, circles at 0.5 fill opacity — annotation sits beneath the ink of the outlines.

### Named Rules
**The Flat Sheet Rule.** No shadows, glows, or blur-based elevation anywhere. If a new surface needs to sit above the sheet, it earns a 2px ink border and a paper tonal step, not a shadow.

## Shapes

Square corners everywhere: --radius-card is 0, and no component overrides it (the scaffold's --radius-pill is unused). The silhouette grammar is borders: 2px solid ink bars define plates, buttons, formula blocks and section openings; 1px hairlines do interior work — legend note separators, the panel's today block, table rows, swatch outlines (swatches are 24 × 13px rectangles with a 1px ink-rule outline). Badges and small in-plate controls (the lens buttons) borrow the same grammar: 1px ink-rule outline, no fill, 0 4px padding. The one recurring image geometry is the hatch: 45° diagonal ink lines at roughly 3–4px pitch over a transparent ground, drawn on the map as a second MapLibre fill layer (fill-pattern replaces fill-color within a layer, so the hatch must live above the base fill) and approximated in CSS legends by a repeating-linear-gradient.

There are no dashed strokes on the sheet (v7): routing never draws. The round forms are map symbology, not chrome, and the quietness scale tells them apart: the OSM data-center dots are texture — 2.2px ink at 0.45 opacity at world zoom, growing to 3.2px by zoom 6, one per facility; the infrastructure circles are regions — radius 6–24px, filled depth-3 at 0.5 opacity, stroked 1.5px ink.

**The Two-Rule Grammar.** 2px ink bars are structural (they make a plate a plate); 1px hairlines are interior annotation. A rule never mixes weights within a plate.

**The Attributed Circle Rule.** Circles are sized by the model's own attributed electricity on a sqrt-area scale (radius 6–24px, so area reads proportional), recomputed live with the sounding and mix. The size is an attribution, never a measurement: every sized figure carries the line "attribution, not a measurement", and a region with zero routed electricity keeps the 6px minimum and shows no electricity line — the circle never claims what the model does not attribute.

## Components

### Marginalia Plates
Chart marginalia pasted onto the sheet — square (radius 0), plate-paper ground, 2px ink border, 12px 16px padding, max-width 300px. The left column (.marg-left) stacks the title and sounding plates vertically with a 12px gap; plates inside it give up their absolute pinning and flow. The title plate carries a 1rem 800 heading plus a 0.75rem muted caption line; the legend plate carries the depth rows plus a hairline-separated note that also explains the hatch, the unpainted countries and the circles. On small screens all plates go static, flow under the map, and compact to 4px 12px padding.

### Sounding Plate
The plate of assumptions, holding the chain's three visitor-owned controls in one column: the requests slider (2–20 requests per active user per day, step 1, base 5; width 150px), the model-mix slider (light / standard / heavy, a 0–100 range at 50 with an 800 readout in "X.XX Wh/req"), and the carbon-lens toggle. Both sliders are native inputs styled solely via accent-color (petroleum blue); both share the disabled three-channel rule (opacity 0.45, accent-color hairline grey, not-allowed cursor). Readouts are 800 at 1rem, right-aligned. Labels are 0.75rem in ink-secondary; the note is one muted line: "the chain is multiplicative: these are assumptions, not measurements." On small screens the rows lose their top margins and the lens buttons keep their 32px touch floor.

### Lens Toggle
Two legitimate readings, never mixed silently: a 0.75rem "carbon lens" span and two buttons — user / compute — in the badge grammar (1px ink-rule outline, plate-paper ground, 0.75rem, min-height 32px). The pressed state (aria-pressed) inverts to the counter-plate grammar: ink ground, light-teal text, ink border. Flipping the lens relabels the CO2e plate and the open panel live; it never redraws the sheet.

### Ink Counter Plates
The footprint instrument: black ink ground, stacked as one continuous block (only the topmost cell draws the top border), each cell 8px 16px padding with min-width 190px. v6, owner direction: the column is the chain's footprint and nothing else — four today plates (AI requests; energy today, use + embodied, the chain's own Wh total at the current mix; CO2e in the active lens, its label renaming with the lens; water in the compute lens) — figures at 1.44rem/800 in light teal, labelled "since 00:00 GMT+00:00" (the shared day boundary, v7), each carrying its extremes line in on-ink at 0.75 opacity beneath the label (the rendered prefix is "extremes:"). The ecosystem signal plates (arXiv, npm, GitHub, Stack Overflow) left the sheet with their whole fetch layer: the daily.json fetch, the daily deployment cron and pipeline/sources/fetch_daily.py are retired — one data, one representation; nothing ships that nothing reads. The whole column collapses to its header: one ink plate reading "today" with a CSS chevron (two paper borders, 45°, rotating to −135° collapsed), aria-expanded carrying the state, expanded by default so the sheet opens alive; collapsed, the marginalia hands the sheet back to the map. On small screens the column reflows two-per-row (min-width 130px) at 1rem figures.

### Country Panel
One country read in full, opened by a country click, pinned bottom-center (max-width 340px, max-content width), scrolling smoothly into view. The close control is a bare × glyph — borderless, backgroundless, 1rem, petroleum on active press. When routed, a 0.75rem ink-secondary line names the compute region in 800 and calls it what it is: "served via <region> · routing assumption". The muted/800 dl grid carries share, users, requests/day and CO2e/day in the active lens, plus water/day at compute — labels renaming live with the sounding and lens; a muted panel-env line carries the extremes range for requests, CO2e and water per day. The hairline-separated "Today (since 00:00 GMT+00:00)" block carries engine figures at 800 weight, "n/a" where the active lens has no constant for the country. A muted footnote states the local grid factor, the active carbon lens and that water only ever sits at the compute geography — or states plainly that no carbon estimate is invented without one. The share guard prints "no estimate" for a null, never a zero.

### Depth Legend
Rows of swatch (24 × 13px, 1px ink-rule outline) + step label + right-aligned muted count, set at 0.75rem with 4px gaps. Two non-ramp rows complete it: needs-review (deep-paper swatch) and regional average (CSS hatch swatch: repeating-linear-gradient(45deg, transparent 0 3px, rgba(7,15,18,.55) 3px 4px)). A 1px hairline and a muted note close the plate, naming every map symbol where it renders — hatch, unshaded, circles, small dots (shipped: "Hatched: a shared regional estimate, not a national observation. Unshaded: needs review. Circles: data-center regions. Small dots: data-center locations (OpenStreetMap).").

### Tooltip
A plate that follows the pointer: plate-paper ground, 2px ink border, 8px 12px padding, max-width 260px, pointer-events none, translated 16px off the cursor and clamped to the sheet. Country name at 0.875rem/800, value line at 0.75rem in ink-secondary, honest-state badge, then a muted tip-note line ("click for the full reading"). Infrastructure circles use the same grammar: name, "data-center region", the model-estimated electricity line with its attribution clause, local grid and water figures, and tip-notes for caveats. Clicking a country opens the country panel; clicking water closes it.

### Honest-State Badges
State as bare annotation: inline-block, 1px ink-rule border, 0 4px padding, 0.75rem, no fill — `observed`, `regional average`, or `needs review: <reasons>`. The words carry the state; the box just marks it.

### Infrastructure Circles
Sized by the model's own attributed electricity at the current sounding and mix: radius 6 + 18·√(share of max), so area reads proportional, updating live with the sliders. Depth-3 fill at 0.5 opacity, 1.5px ink stroke. A region with zero routed electricity (us-arizona) keeps the 6px minimum and carries no electricity line — visible, findable, claiming nothing. The tooltip's electricity figure always carries "attribution, not a measurement".

### OSM DC-Dot Layer
The data-center inventory rendered as texture: one small ink dot per known facility — 2.2px ink at 0.45 opacity — from OpenStreetMap via Overpass (ODbL), attributed in the MapLibre control as "© OpenStreetMap contributors (DC locations, ODbL)". Layer dc-dots sits above the countries, below the region circles; above it rides dc-hits, the invisible 7px twin that carries hover and click so every facility is hittable even at world zoom (v7, owner direction: a facility outranks the region circle it may sit inside — the specific beats the abstract). A dot's tooltip renders the caveat where the dots render: facility name, "data center", and "OpenStreetMap inventory: general facilities, not AI-specific, no consumption data". Absence is honest: the source starts empty and a failed fetch leaves it empty — no inventory, no fabrication, the working sheet is the fallback. The pack is pipeline-built (pipeline/sources/fetch_dcs.py → assets/geo/dcs.pack.geojson, 5,127 points) and moves at a static commit cadence.

v5, the operator hover: when OSM carries an operator the tooltip names it, and when that operator publishes PUE/WUE (pipeline/operators.py — 17 operators, figures from their official sustainability reports), the tooltip shows them with the year in one line ("published PUE: 1.14 (2025) · published WUE: 0.12 L/kWh (2025)") followed by the mandatory grammar "company-reported fleet average (source), not this facility's measurement" — or "company-reported design value" where that is what was published (Flexential). Operators without publications show nothing: honest absence, never an invented number. These are the only values on the sheet that the sheet itself does not compute, which is exactly why the caveat names their provenance.

### Base Geography Layers (v5)
The lean-in layers are deliberately unlegended and unclaimed: they are base geography, the chart's paper, not data symbols. States/provinces (admin-1) come from Natural Earth 1:10m — the 50m mirror file is incomplete (294 features, 9 countries), documented in pipeline/sources/fetch_boundaries.py — simplified at build (Douglas-Peucker, eps 0.05, ~5km, invisible at the zooms where the layer lives) to 4,147 features, vendored gzipped (39MB → 12MB) so CI rebuilds identically without bloating the repo. Layer admin1-borders, minzoom 3.2: ink lines 0.6px at 0.22 opacity, the faintest rules on the sheet, quieter than country outlines. Populated places come from Natural Earth 1:10m (7,332 places with population): city dots (layer city-dots, minzoom 3.2) grow 1.2 → 3px with zoom at 0.6 ink; labels (layer city-labels, minzoom 3.8) render 9 → 12px in the sheet's one face, ink-2 with a 1.2px paper halo, queued by descending population (symbol-sort-key) so the biggest cities win collision priority. Both fetch best-effort with honest absence on failure.

### Self-Hosted Glyphs (v5)
City labels need PBF glyphs and the sheet takes no external dependency: Chivo Mono (the only face, OFL 1.1) is generated from the variable TTF (data/raw/fonts/, google/fonts) with maplibre-font-maker-node at wght 400 — all 256 BMP ranges, not just latin, so MapLibre's per-range requests never 404 — into site/glyphs/ (1.3MB), with OFL.txt shipped alongside as the license requires. The style requests them at "./glyphs/{fontstack}/{range}.pbf". The Mirror Duty applies to the label colours too: ink-2 mirrors as #242d30 in app.js.

### The Retired Route Lines (v7)
The flow field and the per-country route highlight are gone, by owner direction: every routed country's marching dotted line and the selected country's dashed link read as a physical connection between a country and a data-center region, but the routing is a country-level assumption — clicking anywhere in the United States drew a line to Ashburn, which taught the wrong thing. The routing claim survives where it is true: as text in the country panel ("served via <region> · routing assumption"). The sheet's liveness is carried by the live counters alone, which recompute from the clock every 250ms. Git history keeps the field; no future pass "restores" it without a fresh owner direction.

### Filters Plate (v8)
Presentation only, on its own plate (the Sounding Rule keeps the sounding at three model controls; filters are not assumptions). The plate pins in the right column beneath the counters: one lens-toggle row for the sheet view ("all" | "data centers" — dc-only hides the choropleth, hatch, region circles, admin-1 and cities, keeping the outlines and every dot), one for disclosure ("PUE" | "WUE" — the dots and their hit twin keep only operators that publish the figure), and a one-line note: "filters change what renders, never the numbers." The disclosure filters ride the same honest-absence grammar: an operator that publishes nothing is absent, never zero-filled. Clicking a facility while a filter is active pins only that facility; the filters never touch a number anywhere.

### DC Detail Panel (v8)
The pinned facility card: same bottom-center grammar as the country panel, same bare × close, and the two cards are mutually exclusive — clicking a facility closes the country panel, clicking a country closes the facility card (the specific outranks the country beneath it; the country outranks empty ground). The card carries the tooltip grammar in plate form: facility name, "data center" badge, operator, published PUE/WUE with years, the company-reported fleet-average caveat, and the OpenStreetMap inventory caveat. Hover stays transient; the click is the pin.

### Buttons
Two buttons, one grammar. The Retry button is the only bordered button: square, 2px ink border, plate-paper ground, ink 800 text at 0.875rem, 8px 16px padding, 8px top margin; hover and active press it one paper step darker (deep paper); focus-visible carries the global 2px petroleum ring. The panel's close control is the opposite pole: a bare × glyph with no border and no background, 1rem, that turns petroleum on active press. The lens buttons sit between the two: badge-outlined at rest, ink-inverted when pressed.

### Inputs
The sounding's two range inputs are the only form controls, and they stay native: no custom track or thumb, styled solely through accent-color (petroleum blue). Disabled state is the three-channel rule — opacity 0.45, accent-color switched to hairline grey, not-allowed cursor — so "unavailable" reads at a glance without inventing a component.

### Navigation (Top Bar)
A wordmark and two links on one row: 12px vertical / 24px horizontal padding, plate-paper ground, closed by a 2px ink bottom border. Wordmark at 1rem with -0.02em tracking; links at 0.875rem with 2px underline thickness. The current page (aria-current) and the active press state both turn petroleum blue.

### Loading Skeletons
Absence rendered honestly while data loads: a 7ch-wide bar with deep-paper gradient, 1px hairline outline, pulsing at 1.2s in two steps (50% opacity dip). The pulse is the only animation on the resting sheet; prefers-reduced-motion collapses it globally in base.css.

### Formula Blocks
The methodology's maths rendered as plates: 2px ink border, plate-paper ground, 12px 16px padding, preformatted 0.875rem, horizontally scrollable rather than wrapping.

### Named Rules
**The Sounding Rule.** The visitor owns the chain's assumptions through exactly three controls — requests per active user per day (2–20, base 5), the model mix (interpolated client-side over the three pre-calculated profiles; no LCA is recomputed in the browser), and the carbon lens (user / compute, a switch between two legitimate readings, not a free parameter). The plate says in one line that these are assumptions, not measurements. No fourth control is ever added.

**The Lens-Naming Rule.** Every carbon figure names its lens — "CO2e today (user lens)", "CO2e/day (compute lens, sounding 8)" — and the water figure is always in the compute lens. The two lenses are legitimate and never mixed silently; flipping the toggle relabels every dependent figure live.

**The Envelope Rule.** No live figure ships alone. Every today figure, panel figure and sized circle carries its declared-extremes envelope (sounding 2–20 at the light and heavy mix endpoints), so the uncertainty is always visible, never just the point estimate. The rendered prefix on live lines is "extremes:"; the full term lives in the methodology.

**The No-Estimate Rule.** A null renders as words, never as a zero: the share guard prints "no estimate", an absent grid factor prints "no local grid factor: no carbon estimate is invented", a missing lens constant prints "n/a", and quantities without data simply don't render a row.

**The One Language Rule.** Visitor-facing strings are English only, including the reason and note text the pipeline ships into tooltips; the sheet never mixes languages.

**The No-Drawn-Route Rule (v7).** Routing never draws. The routing matrix is an assumption, and an assumption drawn as a line between a country and a region reads as a measured physical connection — which it is not (owner direction after v3–v6: the field and the highlight taught the wrong thing and left the sheet). The claim lives as text in the country panel, always with the words "routing assumption". The sheet's liveness is carried by the live counters recomputing from the clock every 250ms. This supersedes the v3 Flow Field Rule; no future pass restores any drawn link without a fresh owner direction.

## Do's and Don'ts

### Do:
- **Do** keep app.js's sRGB mirrors (RAMP, INK, PAPER, NEEDS_REVIEW_FILL, INFRA_FILL) in sync with tokens.css in the same commit — MapLibre v5 cannot read oklch() or var().
- **Do** render the hatch as a second MapLibre fill layer above fill-base with a transparent-background PNG; fill-pattern replaces fill-color within a layer, so a single layer cannot carry both.
- **Do** leave needs-review countries unpainted (deep paper) with the reason in the tooltip — visible absence, never a fabricated zero.
- **Do** print nulls as words ("no estimate", "n/a") and absent factors as an honest footnote; never render a fabricated zero.
- **Do** name the lens on every carbon figure, and keep water always in the compute lens.
- **Do** carry the declared-extremes envelope under every live figure — the today plates' env line, the panel's env line, the sized circles' attribution line.
- **Do** put live figures on ink plates in light teal at 800 weight (1.44rem today, 1.2rem daily), with on-ink 0.75rem labels.
- **Do** keep both sliders native — style only via accent-color, and disable through the three-channel rule (opacity 0.45, hairline accent-color, not-allowed cursor).
- **Do** keep the lens buttons at the 32px touch floor, in the badge grammar at rest and ink-inverted when pressed.
- **Do** size circles only by the model's attributed electricity, on the sqrt-area scale, with the attribution clause in the tooltip.
- **Do** render one open world: renderWorldCopies:false, one Atlantic-centered fit on load, then the frame ~10% wider (jumpTo fitZoom − log2(1.1)) as the resting frame with minZoom two stops below it (z − 2) so zooming out is always possible — and set maxBounds to ±179.9 strictly after load: both constructor maxBounds and world-width bounds (±180.0) break MapLibre v5's calcMatrices under renderWorldCopies:false.
- **Do** keep the OSM inventory honest — locations only, the caveat rendered where the dots render, an empty source on fetch failure, attribution in the map control (© OpenStreetMap contributors, ODbL).
- **Do** keep base geography unlegended and unclaimed (admin-1 borders, city dots and labels say nothing about the data) and keep the operator figures riding with "not this facility's measurement", whatever else changes.
- **Don't** add a fourth sounding control, a legend entry for base geography, or a PUE/WUE number for an operator that publishes none.
- **Do** keep routing as text — the country panel's "served via <region> · routing assumption" line is the whole drawn-less claim — and keep the dc hit layer fat and invisible so every facility is clickable.
- **Do** write visitor-facing strings in English only, including pipeline-shipped tooltip text.
- **Do** keep the map a light ground with dark ink; dark panels only ever carry light text of sufficient size (owner rule §12).
- **Do** build error and loading states into the sheet only when they happen — the resting sheet carries no overlay markup.
- **Do** respect prefers-reduced-motion; it is handled globally in base.css, keep it that way.

### Don't:
- **Don't** introduce a hue outside the ramp and the two anchors; there is no second field of colour.
- **Don't** use light teal on paper — it lives only on ink (figures and the pressed lens).
- **Don't** size a circle by any quantity the model does not attribute — the size is the model's own attributed electricity, stated as an attribution, never presented as measured consumption.
- **Don't** read values into the OSM dots — they are locations only, and the caveat renders where the dots render.
- **Don't** draw any route line between a country and a region (v7): routing is an assumption, and assumptions do not get geometry.
- **Don't** wrap the world into tiled copies or let the frame empty of the world; one open world, Atlantic spine, fitted floor.
- **Don't** add a fourth visitor-owned control; the sounding's three are the whole allowance.
- **Don't** show a carbon figure without its lens, or a live figure without its envelope.
- **Don't** use shadows, glows, gradients-as-decoration, or any dark-console dashboard treatment; the sheet is flat.
- **Don't** round a corner; radius is 0 everywhere and the pill token is dormant.
- **Don't** let labels overlap on the map, or bury key information in the canvas alone — legend, counters, panel and methodology are DOM content (owner rule §12).
- **Don't** add a second typeface or fake a measurement with proportional numerals; Chivo Mono is the material.
- **Don't** grow map-page headings past 1rem; only document pages may reach display size.
