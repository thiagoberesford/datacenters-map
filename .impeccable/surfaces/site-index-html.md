---
version: 1
slug: "site-index-html"
primary_target: "site/index.html"
related_targets: ["site/methodology.html"]
---

# Surface brief — site/index.html (map) + site/methodology.html

## Scope and visitor mode

Operate. The visitor scans and reads a data map: which countries use AI most,
what each number is, and where the estimates run shallow.

## Audience, job, action, proof, constraints

Audience: the public curious about AI's scale and footprint; methodology
literate readers second. Job: read adoption per country at a glance and trust
or challenge it. Action: hover a country for its share and honest state; open
the methodology for the chain and its sources. Proof: the data pack (147
economies, Microsoft AI Diffusion MIT, EcoLogits CC BY-SA, OWID CC BY), the
today footprint counters with their envelopes, honest-state badges. Constraints: light map ground with dark
text (owner document §12), monospace counters, high-contrast legend, hatch
must not destroy base-color contrast, water never at the user's country, zero
cost, no backend, English.

## Direction contract

THESIS: the choropleth as a hydrographic sheet — adoption shaded like depth
zones, hatched where the estimate runs shallow, marginalia carrying title,
legend, counters and revision like a chart you navigate by. It refuses the
dark-console dashboard the category always ships.

OWN-WORLD: light grey-240 paper, blue-black ink, 2px ink borders on square
marginalia plates, one petroleum ramp (six steps) as the only field of
colour, diagonal ink hatch over any tint it must mark, light teal reserved
for figures on ink. Chivo Mono throughout, tabular numerals everywhere.

STORY: the visitor sees a chart, not a dashboard; the ramp legend names each
depth step; the hatch says "estimate, not observation" without breaking the
tint underneath; the today plates say "since 00:00 GMT+00:00", one shared day boundary (v7), so no
counter ever drops at an odd hour; the sounding plate says "you own the three parameters, the chain
is multiplicative, these are assumptions, not measurements"; every live
figure carries its declared-extremes envelope (sounding 2-20, light-heavy
mix) so the uncertainty is always visible, never just the point estimate;
the lens toggle says "two legitimate lenses, never mixed silently" and the
compute lens is always named next to every carbon figure; the country panel
reads one country in full with its honest state and, when routed, names the
compute region as a routing assumption in text and reports water only
there; routing never draws (v7): a country-level attribution drawn as a
line reads as a measured connection, which it is not; the sheet's liveness
lives in the counters recomputing from the clock;
the map shows one open world (~10% wider
than the fitted globe, the whole world always in frame), never wrapped
copies of it; the infrastructure circles are sized by the model's own
attributed electricity and say so ("attribution, not a measurement"); the
OpenStreetMap inventory of data-center locations appears as small ink
dots, one per known facility, labeled where it renders as a general
inventory (not AI-specific, no consumption data); hovering a dot names the
operator when OSM carries one and shows the PUE and WUE that operator
publishes, always labelled company-reported fleet average (or design value),
never this facility's measurement, and nothing when the operator publishes
nothing; clicking a facility pins its card (same plate grammar as the country
panel, its own close glyph, mutually exclusive with it: the country card
closes when a facility opens and vice versa); a Filters plate beneath the
counters owns the sheet view ("all" or "data centers" only, which unpaints
the choropleth and leaves the outlines and the dots) and the disclosure
filters ("PUE", "WUE": only operators that publish the figure), with the
one-line promise that filtering changes what renders, never the numbers; leaning in, states/provinces surface as the faintest ink rules
(Natural Earth admin-1, close zoom only) and populated places as small ink
dots with labels in the sheet's one face, Chivo Mono, self-hosted as glyphs
under its OFL license, queued by population so the biggest cities win;
the resting frame can be zoomed out of (the floor sits two stops below it),
the whole world never snapping shut on the visitor; the methodology page
says "every number derives from one pack, here is the chain".

FIRST VIEWPORT: full-bleed map sheet. Top bar: wordmark "Datacenter Map",
links Map / Methodology. Left marginalia column: title plate ("AI user share",
period, coverage) and the sounding plate (requests slider 2-20, model-mix
slider with light/standard/heavy stops and Wh/req readout, carbon-lens
toggle user/compute, assumptions note). Ramp legend lower-left with the
hatch swatch and the circle note. Upper-right ink plates with light teal
figures, the whole column collapsible to a "today" header with a chevron
(v6, owner direction): four footprint counters (AI requests, energy today
use + embodied, CO2e in the active lens, water at compute) each labeled
"since 00:00 GMT+00:00" and each carrying a declared-extremes line; the
ecosystem signal plates (arXiv, npm, GitHub, Stack Overflow) are retired
with their whole fetch layer. Revision note
lower-right. Hover: a bordered tooltip with country, share, state badge;
click opens the country panel (bottom-center plate: share, state badge,
"served via <region> · routing assumption" line, users, requests/day and
CO2e/day in the active lens and water/day at compute at the current
sounding, declared-extremes line, today counters since 00:00 GMT+00:00,
grid factor footnote); circles carry local grid, water and model-attributed
electricity in the same tooltip grammar; dc dots carry operator plus
published PUE/WUE with the company-average caveat when present, every
dot hittable through its invisible fat twin (click a dot for its card,
empty ground for the country panel); needsReview countries unpainted with
an explanatory tooltip. Zooming in past ~3.2
surfaces state/province borders and city dots (labels past ~3.8); zooming
out is always possible (the floor sits two stops below the resting frame).

FORM: Hydrographic Chart, position 1 of the grounded list (hydrographic
chart, transit wayfinding board, statistical yearbook plate, climate-atlas
plate, observatory bulletin, enamel notice plate, geodetic sheet); the roll
assigned position 3 (statistical yearbook plate) and the user chose the pick.
seed:f397ad2b1ded5eb3

FINISH: unreviewed and undocumented is unfinished; this build ends with the
finish review, the verdict, DESIGN.md, and every shipping raster carrying its
provenance.
