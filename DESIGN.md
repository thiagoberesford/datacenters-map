---
name: Datacenter Map
description: A world choropleth drawn as a hydrographic sheet — AI adoption shaded as depth zones in one petroleum ramp, annotated with ink marginalia, a visitor-owned sounding and honest data states.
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
  legend-swatch:
    width: "24px"
    height: "13px"
---

# Design System: Datacenter Map

## Overview

**Creative North Star: "The Hydrographic Sheet"**

The site is a printed hydrographic chart that happens to live in a browser, not a dashboard. The map is the sheet itself: a full-viewport expanse of light blue-grey paper on which AI adoption is shaded like depth zones in one petroleum ramp. Everything else is marginalia — square, 2px ink-bordered plates pinned to the corners of the sheet carrying the title block, the sounding, the depth legend, the today and daily signal counters, the country panel and the revision note. The category's reflex (the dark-console dashboard) is the confirmed anti-reference; nothing glows, nothing floats, nothing is glossy.

Depth is never decoration, it is a claim. The ramp legend names each depth step and counts the economies in it; the diagonal ink hatch says "a shared regional estimate, not a national observation" without erasing the tint underneath; unpainted countries say "needs review" in the tooltip rather than fabricating a zero. The today plates say "since 00:00 local, every country" so the local-midnight rollover never reads as a bug; the sounding slider hands the visitor the one parameter the chain is most sensitive to; the country panel reads one country in full with its honest state; the infrastructure circles claim an inventory location and nothing more. Honesty is rendered, not footnoted.

The whole sheet speaks in one voice: Chivo Mono at every level, because every figure on this sheet is a measurement and the board's face is its material, not a costume. Ink on paper, 2px bars outside, 1px hairlines inside, flat all the way down.

**Key Characteristics:**
- Light chart paper with blue-black ink; the dark-console dashboard is explicitly refused
- One petroleum ramp (six steps) is the only field of colour; light teal appears only as figures on ink
- Square marginalia plates with 2px ink borders — a left column stacks the title and sounding plates, the rest pin to corners
- Diagonal ink hatch marks estimated values; it overlays, never replaces, the tint beneath
- The sounding plate is the one parameter the visitor owns; the chain is multiplicative and says so in words
- Infrastructure circles are uniform: size carries no data because no consumption data exists
- Chivo Mono everywhere, tabular by nature; small print is the working size
- Flat: borders, tonal paper and ink inversion carry all depth; no shadows ship

## Colors

A paper-and-ink chart system with a single petroleum depth ramp as the only chromatic field.

### Primary
- **Petroleum Blue** (oklch(46% 0.09 218)): the owner's anchor and the interactive voice — current nav link, active link state, focus ring, and the sounding slider's accent-color. It is not a separate accent: it is exactly depth step 5 of the ramp, so what you interact with is what the map shades with.
- **The Depth Ramp** (depth-1 oklch(93% 0.02 218) → depth-6 oklch(33% 0.08 220)): the only field of colour on the sheet. Six steps, one hue, from shallowest (under 10% adoption) to deepest (50% and up), mirrored as sRGB hex in app.js for MapLibre. Depth-5 doubles as the accent; depth-3 at 0.5 opacity fills the infrastructure circles; depth-6 is the deepest zone.

### Secondary
- **Light Teal** (oklch(80% 0.09 195)): the owner's second anchor, reserved for figures on ink — the today and daily counter numerals on the black counter plates. It never appears on paper.

### Neutral
- **Chart Paper** (oklch(95.5% 0.006 250)): the map ground and page background; the unpainted sea.
- **Deep Paper** (oklch(91% 0.009 250)): skeleton fills, button hover, and the needs-review country fill — visibly "there but unpainted," distinct from paper.
- **Plate Paper** (oklch(99.5% 0.005 250)): the near-white face of marginalia plates, the country panel and the tooltip; one tonal step above the ground so plates read as pasted-on paper.
- **Blue-Black Ink** (oklch(16% 0.014 225)): body text, plate borders, the counter plate ground, country outlines and circle strokes (sRGB mirror #070f12 in app.js).
- **Ink Secondary** (oklch(29% 0.014 225)): tooltip body text, sounding label, panel today block, attribution links.
- **Ink Muted** (oklch(47% 0.016 225)): plate captions, legend counts, dt labels, footnotes, the revision note — small print on paper.
- **On-Ink** (oklch(78% 0.01 240)): label text on the black counter plates.
- **Ink Rule** (oklch(34% 0.014 225)): 1px swatch and badge outlines.
- **Hairline Rule** (oklch(80% 0.011 250)): 1px internal separators (legend note, panel today block, table rows); the disabled slider's accent-color.
- **Error-on-Ink** (oklch(74% 0.17 27)): the failed-signal state on counter plates — the one warm note in the system, and only as an honest error.

### Named Rules
**The One Field Rule.** The six-step petroleum ramp is the only field of colour any surface may paint with. Ink, paper and the two anchors complete the palette; nothing else exists.

**The Teal-on-Ink Rule.** Light teal appears only as figures on ink plates. It never tints paper, borders, text or the map.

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
- **Label** (400, 0.75rem): the sheet's working small print — legend rows, plate captions, counter labels and source stamps, panel dt labels and footnotes, the revision note.

Figures outrank headings on this sheet: the today-counter figures run at 1.44rem/800 in light teal — larger than any map-page heading, because the measurement is the point.

### Named Rules
**The Measurement Rule.** One face for the whole sheet. Numerals are tabular by nature of the mono face and explicitly so via font-variant-numeric where annotated (.num, .figure); a second typeface never enters the system.

**The Small-Print Rule.** The sheet speaks in marginalia sizes: headings on the map page stay at 1rem or below, and only a document page may rise to display size. Do not inflate map-page headings.

## Layout

The map page is a top bar plus the sheet: the map fills `calc(100vh - 47px)` (min 480px) edge to edge, and every other element is pinned marginalia. A left marginalia column pins upper-left and stacks the title plate and the sounding plate with a 12px gap — plates inside it flow, they don't pin. The depth legend pins lower-left (width 224px); the ink counter column pins upper-right (min-width 190px), the two today plates first, the four daily signal plates beneath; the revision note sits lower-right (max-width 320px, transparent, right-aligned). The country panel opens bottom-center (max-width 340px, max-content width) on a click and closes with its own glyph. The tooltip follows the pointer at a 16px offset, clamped to the sheet's edges. Nothing overlaps; the map canvas is keyboard-focusable with an aria-label so the sheet is not the only carrier of its information.

The methodology page inverts the ratio: a single readable column (max-width 78ch, 40px/64px vertical padding) with 2px ink rules opening each section, tables and formula blocks set in the same border grammar.

Spacing runs on a 2px-base scale (2 / 4 / 8 / 12 / 16 / 24 / 40 / 64 / 96px). Plate padding is 12px 16px; the counter plate is 8px 16px. At max-width 60rem (960px) the sheet gives up the pinned layout: the map becomes a 62vh block (min 340px) and the marginalia flows beneath it in priority order — the left column, legend, panel and counters go static; plates compact to 4px 12px padding; counters reflow two-per-row at min-width 130px and the today figures drop to 1.2rem. At max-width 40rem (640px) gutters tighten to 16px. Body copy keeps 65–75ch.

## Elevation & Depth

Flat, explicitly. Nothing on the sheet ships a box-shadow; the one shadow token in the scaffold (--shadow-card) is declared and dormant. Depth is conveyed three ways, all ink-and-paper: a 2px ink border separates a plate from the ground; a tonal step of paper (plate-paper over chart-paper) reads as pasted-on material; and inversion — an ink-grounded counter plate — is the deepest thing on the page, reserved for live measurements. The one translucent element is map symbology: the infrastructure circles sit at 0.5 fill opacity so the sheet's depth tint shows through them.

### Named Rules
**The Flat Sheet Rule.** No shadows, glows, or blur-based elevation anywhere. If a new surface needs to sit above the sheet, it earns a 2px ink border and a paper tonal step, not a shadow.

## Shapes

Square corners everywhere: --radius-card is 0, and no component overrides it (the scaffold's --radius-pill is unused). The silhouette grammar is borders: 2px solid ink bars define plates, buttons, formula blocks and section openings; 1px hairlines do interior work — legend note separators, the panel's today block, table rows, swatch outlines (swatches are 24 × 13px rectangles with a 1px ink-rule outline). Badges are bare 1px-outlined squares of text with 0 4px padding, no fill. The one recurring image geometry is the hatch: 45° diagonal ink lines at roughly 3–4px pitch over a transparent ground, drawn on the map as a second MapLibre fill layer (fill-pattern replaces fill-color within a layer, so the hatch must live above the base fill) and approximated in CSS legends by a repeating-linear-gradient.

The one round form on the sheet is map symbology, not chrome: infrastructure circles, uniform at radius 8px, filled depth-3 at 0.5 opacity, stroked 1.5px ink.

**The Two-Rule Grammar.** 2px ink bars are structural (they make a plate a plate); 1px hairlines are interior annotation. A rule never mixes weights within a plate.

**The Uniform Circle Rule.** Every infrastructure circle is identical: radius 8px, depth-3 fill at 0.5 opacity, 1.5px ink stroke. Circle size carries no data, because no public consumption data exists — sizing a circle by anything would fabricate a claim.

## Components

### Marginalia Plates
Chart marginalia pasted onto the sheet — square (radius 0), plate-paper ground, 2px ink border, 12px 16px padding, max-width 300px. The left column (.marg-left) stacks the title and sounding plates vertically with a 12px gap; plates inside it give up their absolute pinning and flow. The title plate carries a 1rem 800 heading plus a 0.75rem muted caption line; the legend plate carries the depth rows plus a hairline-separated note that also explains the hatch, the unpainted countries and the circles. On small screens all plates go static, flow under the map, and compact to 4px 12px padding.

### Sounding Plate
The one control the visitor owns, framed as an assumption rather than a filter. A plate in the standard grammar: 0.875rem 800 heading, a 0.75rem label line in ink-secondary, a row pairing a native range input (2–20 requests per active user per day, step 1, base 5; width 150px, accent-color petroleum blue) with an 800-weight right-aligned output (min-width 2ch), and a muted note stating that the chain is multiplicative — an assumption, not a measurement. Disabled state goes quiet on three channels at once: opacity 0.45, accent-color switched to hairline grey, not-allowed cursor.

### Ink Counter Plates
The live-signal instrument: black ink ground, stacked as one continuous block (only the topmost cell draws the top border), each cell 8px 16px padding with min-width 190px. The two today plates lead the column — figures at 1.44rem/800 in light teal, the largest figures on the sheet, labelled "since 00:00 local" — with the four daily signal plates beneath at 1.2rem. Labels and source stamps are on-ink at 0.75rem. A failed signal swaps the figure for error-on-ink at 0.875rem/500 — a smaller, quieter figure is itself the honest signal. On small screens the column reflows two-per-row (min-width 130px) and the today figures drop to 1.2rem.

### Country Panel
One country read in full, opened by a country click, pinned bottom-center (max-width 340px, max-content width). The panel's close control is a bare glyph — a borderless, backgroundless × at 1rem that turns petroleum on active press. A muted/800 dl grid carries share, estimated users, requests/day and CO2e/day, the last two labelled with the live sounding value; a hairline-separated "Today (since 00:00 local)" block carries engine figures at 800 weight; a muted footnote states the local grid factor — or states plainly that no carbon estimate is invented without one. The share guard prints "no estimate" for a null, never a zero.

### Depth Legend
Rows of swatch (24 × 13px, 1px ink-rule outline) + step label + right-aligned muted count, set at 0.75rem with 4px gaps. Two non-ramp rows complete it: needs-review (deep-paper swatch) and regional average (CSS hatch swatch: repeating-linear-gradient(45deg, transparent 0 3px, rgba(7,15,18,.55) 3px 4px)). A 1px hairline and a muted note close the plate, naming the hatch, the unpainted countries and the circles.

### Tooltip
A plate that follows the pointer: plate-paper ground, 2px ink border, 8px 12px padding, max-width 260px, pointer-events none, translated 16px off the cursor and clamped to the sheet. Country name at 0.875rem/800, value line at 0.75rem in ink-secondary, honest-state badge, then a muted tip-note line ("click for the full reading"). Infrastructure circles use the same grammar: name, "data-center region", local grid and water figures, and a tip-note carrying the inventory caveat. Clicking a country opens the country panel; clicking water closes it.

### Honest-State Badges
State as bare annotation: inline-block, 1px ink-rule border, 0 4px padding, 0.75rem, no fill — `observed`, `regional average`, or `needs review: <reasons>`. The words carry the state; the box just marks it.

### Infrastructure Circles
The overlay's statement is its refusal to claim: every circle is identical — radius 8px, depth-3 fill at 0.5 opacity, 1.5px ink stroke — marking a data-center region whose tooltip carries the local grid and water factors at the compute geography, plus the caveat that no public consumption data exists.

### Buttons
Two buttons, one grammar. The Retry button is the only bordered button: square, 2px ink border, plate-paper ground, ink 800 text at 0.875rem, 8px 16px padding, 8px top margin; hover and active press it one paper step darker (deep paper); focus-visible carries the global 2px petroleum ring. The panel's close control is the opposite pole: a bare × glyph with no border and no background, 1rem, that turns petroleum on active press.

### Inputs
The sounding's range input is the only form control, and it stays native: no custom track or thumb, styled solely through accent-color (petroleum blue). Disabled state is the three-channel rule — opacity 0.45, accent-color switched to hairline grey, not-allowed cursor — so "unavailable" reads at a glance without inventing a component.

### Navigation (Top Bar)
A wordmark and two links on one row: 12px vertical / 24px horizontal padding, plate-paper ground, closed by a 2px ink bottom border. Wordmark at 1rem with -0.02em tracking; links at 0.875rem with 2px underline thickness. The current page (aria-current) and the active press state both turn petroleum blue.

### Loading Skeletons
Absence rendered honestly while data loads: a 7ch-wide bar with deep-paper gradient, 1px hairline outline, pulsing at 1.2s in two steps (50% opacity dip). The pulse is the only animation on the resting sheet; prefers-reduced-motion collapses it globally in base.css.

### Formula Blocks
The methodology's maths rendered as plates: 2px ink border, plate-paper ground, 12px 16px padding, preformatted 0.875rem, horizontally scrollable rather than wrapping.

### Named Rules
**The Sounding Rule.** The visitor owns exactly one parameter — requests per active user per day (2–20, base 5) — and the sounding plate says what it does to the multiplicative chain in words. No other parameter is ever exposed as a control.

**The No-Estimate Rule.** A null renders as words, never as a zero: the share guard prints "no estimate", an absent grid factor prints "no local grid factor: no carbon estimate is invented", and quantities without data simply don't render a row.

**The One Language Rule.** Visitor-facing strings are English only, including the reason and note text the pipeline ships into tooltips; the sheet never mixes languages.

## Do's and Don'ts

### Do:
- **Do** keep app.js's sRGB mirrors (RAMP, INK, PAPER, NEEDS_REVIEW_FILL, INFRA_FILL) in sync with tokens.css in the same commit — MapLibre v5 cannot read oklch() or var().
- **Do** render the hatch as a second MapLibre fill layer above fill-base with a transparent-background PNG; fill-pattern replaces fill-color within a layer, so a single layer cannot carry both.
- **Do** leave needs-review countries unpainted (deep paper) with the reason in the tooltip — visible absence, never a fabricated zero.
- **Do** print nulls as words ("no estimate") and absent factors as an honest footnote; never render a fabricated zero.
- **Do** put live figures on ink plates in light teal at 800 weight (1.44rem today, 1.2rem daily), with on-ink 0.75rem labels.
- **Do** keep the slider native — style only via accent-color, and disable through the three-channel rule (opacity 0.45, hairline accent-color, not-allowed cursor).
- **Do** keep every infrastructure circle identical, with its inventory caveat in the tooltip.
- **Do** write visitor-facing strings in English only, including pipeline-shipped tooltip text.
- **Do** keep the map a light ground with dark ink; dark panels only ever carry light text of sufficient size (owner rule §12).
- **Do** build error and loading states into the sheet only when they happen — the resting sheet carries no overlay markup.
- **Do** respect prefers-reduced-motion; it is handled globally in base.css, keep it that way.

### Don't:
- **Don't** introduce a hue outside the ramp and the two anchors; there is no second field of colour.
- **Don't** use light teal on paper — it is reserved for figures on ink.
- **Don't** size an infrastructure circle by any quantity — no public consumption data exists, and a sized circle would claim one.
- **Don't** expose a second visitor-owned parameter as a control; the sounding is the only one.
- **Don't** use shadows, glows, gradients-as-decoration, or any dark-console dashboard treatment; the sheet is flat.
- **Don't** round a corner; radius is 0 everywhere and the pill token is dormant.
- **Don't** let labels overlap on the map, or bury key information in the canvas alone — legend, counters, panel and methodology are DOM content (owner rule §12).
- **Don't** add a second typeface or fake a measurement with proportional numerals; Chivo Mono is the material.
- **Don't** grow map-page headings past 1rem; only document pages may reach display size.
