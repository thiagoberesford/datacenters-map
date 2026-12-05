/* Datacenter Map — v1. Hydrographic sheet: adoption as depth zones, hatched
 * shoals where the estimate is regional, marginalia plates. The real-time
 * engine integrates the diurnal curve from the clock (never incremental),
 * the sounding slider rescales the multiplicative chain, the country panel
 * reads one country, the infrastructure overlay circles carry local grid
 * and water factors at the compute geography. Everything derives from the
 * single data pack; honest states everywhere. */
"use strict";

const $ = (id) => document.getElementById(id);
const fmtInt = new Intl.NumberFormat("en-US");
const fmtPct = (v) => `${(v * 100).toFixed(1)}%`;
const fmtMass = (kg) =>
  kg >= 1000 ? `${fmtInt.format(Math.round(kg / 1000))} t` : `${fmtInt.format(Math.round(kg))} kg`;

/* sRGB equivalents of the --ramp-* tokens in style.css (MapLibre's color
 * parser does not read oklch or CSS custom properties); keep in sync */
const RAMP = [
  { max: 0.10, color: "#daebf1", label: "under 10%" },
  { max: 0.20, color: "#aad6e4", label: "10 to 20%" },
  { max: 0.30, color: "#77b6c8", label: "20 to 30%" },
  { max: 0.40, color: "#418ca0", label: "30 to 40%" },
  { max: 0.50, color: "#006379", label: "40 to 50%" },
  { max: Infinity, color: "#003e51", label: "50% and up" },
];
const NEEDS_REVIEW_FILL = "#dce2e7"; // --color-paper-2: unpainted but findable
const INK = "#070f12";               // --color-ink
const PAPER = "#edf1f4";             // --color-paper
const INFRA_FILL = "#77b6c8";        // --ramp-3
const REASON_COPY = {
  noEmissionFactor: "no local emission factor",
  noGeometry: "no map geometry",
  noIntensityProxy: "no intensity proxy",
  noDenominator: "no denominator",
};

const REQUESTS_BASE = 5;             // pack.meta.parametros.requests_por_utilizador_dia_base
let pack = null;
let sliderValue = REQUESTS_BASE;
let activeCountries = [];            // engine rows: non-needsReview with timezone
let selectedIso = null;              // open country panel

function rampColor(share) {
  return RAMP.find((s) => share < s.max).color;
}

async function fetchJson(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
  return r.json();
}

async function fetchJsonRetry(url) {
  // one retry: a transient hiccup must not put the sheet in its error state
  try {
    return await fetchJson(url);
  } catch (e) {
    await new Promise((res) => setTimeout(res, 400));
    return await fetchJson(url);
  }
}

function sheetError(msg, retryable) {
  // the error state is built only when it happens, so the resting sheet
  // carries no overlay markup
  let overlay = document.querySelector(".sheetstate");
  if (overlay) overlay.remove();
  overlay = document.createElement("div");
  overlay.className = "sheetstate";
  const plate = document.createElement("div");
  plate.className = "plate";
  const p = document.createElement("p");
  p.textContent = msg;
  plate.appendChild(p);
  if (retryable) {
    const btn = document.createElement("button");
    btn.className = "btn";
    btn.textContent = "Retry";
    btn.addEventListener("click", () => {
      overlay.remove();
      loadMap();
    });
    plate.appendChild(btn);
  }
  overlay.appendChild(plate);
  $("sheet").appendChild(overlay);
}

/* ---- the real-time engine: integral of the diurnal curve, from the clock.
 * acumulado(t) = baseline_dia x [ sum_{h<H} w(h) + w(H) x (seconds/3600) ]
 * Recomputed in full on every tick: idempotent, no drift, survives a
 * suspended tab. NEVER value += rate. ---- */
const tzFormatters = new Map(); // one formatter per IANA zone, reused
function localParts(tz) {
  let f = tzFormatters.get(tz);
  if (!f) {
    f = new Intl.DateTimeFormat("en-US", {
      timeZone: tz, hour12: false,
      hour: "2-digit", minute: "2-digit", second: "2-digit", weekday: "short",
    });
    tzFormatters.set(tz, f);
  }
  const parts = {};
  for (const p of f.formatToParts(new Date())) parts[p.type] = p.value;
  return {
    h: parseInt(parts.hour, 10) % 24,
    m: +parts.minute,
    s: +parts.second,
    weekend: parts.weekday === "Sat" || parts.weekday === "Sun",
  };
}

function accumulated(baselineDay, curve, t) {
  let past = 0;
  for (let i = 0; i < t.h; i++) past += curve[i];
  return baselineDay * (past + curve[t.h] * ((t.m * 60 + t.s) / 3600));
}

function countryToday(c) {
  // requests and CO2e accumulated since the country's local midnight,
  // at the current sounding value
  const t = localParts(c.tz);
  const curve = t.weekend ? c.curvaFim : c.curvaSemana;
  const day = c.reqBase * (sliderValue / REQUESTS_BASE);
  const requests = accumulated(day, curve, t);
  const co2e = c.co2Base ? c.co2Base * (sliderValue / REQUESTS_BASE) * (requests / day) : null;
  return { requests, co2e, t };
}

function engineTick() {
  if (!activeCountries.length) return;
  let req = 0, co2 = 0;
  for (const c of activeCountries) {
    const today = countryToday(c);
    req += today.requests;
    if (today.co2e !== null) co2 += today.co2e;
  }
  // the global counter never reaches zero: local midnights roll over one
  // country at a time, and the sheet always holds some accumulated day
  $("reqtoday").textContent = fmtInt.format(Math.round(req));
  $("co2today").textContent = fmtMass(co2);
  refreshPanelValues();
}

function startEngine() {
  engineTick();
  setInterval(engineTick, 250); // recompute from the clock, never accumulate
}

/* ---- the sounding: the central parameter of the chain ---- */
function wireSlider() {
  const slider = $("slider");
  const out = $("sliderout");
  const apply = () => {
    sliderValue = +slider.value;
    out.textContent = sliderValue;
    engineTick(); // the chain is multiplicative: instant, no rebuild
  };
  slider.addEventListener("input", apply);
}

/* ---- the country panel: one country, read in full ---- */
function openPanel(iso) {
  selectedIso = iso;
  const panel = $("countrypanel");
  const c = pack.paises[iso];
  const badge = c.estado === "needsReview"
    ? `<span class="badge">needs review: ${(c.razoes || []).map((r) => REASON_COPY[r] || r).join(", ")}</span>`
    : c.adocao === "regionalAverage"
      ? `<span class="badge">regional average</span>`
      : `<span class="badge">observed</span>`;
  panel.innerHTML =
    `<button class="panel-close" id="panelclose" aria-label="Close panel">&times;</button>` +
    `<h3>${c.nome}</h3>${badge}` +
    `<dl>` +
    `<dt>AI user share</dt><dd id="p-share">${c.ai_user_share != null ? fmtPct(c.ai_user_share) : "no estimate"}</dd>` +
    (c.utilizadores_ativos ? `<dt>estimated users</dt><dd id="p-users">${fmtInt.format(Math.round(c.utilizadores_ativos))}</dd>` : "") +
    (c.requests_dia_base ? `<dt id="p-reqdt">requests/day</dt><dd id="p-req">—</dd>` : "") +
    (c.co2e_dia_kg_padrao ? `<dt id="p-co2dt">CO2e/day (user lens)</dt><dd id="p-co2">—</dd>` : "") +
    `</dl>` +
    `<p class="panel-today">Today (since 00:00 local)<br>` +
    `<b id="p-todayreq" class="fig">—</b> requests` +
    (c.co2e_dia_kg_padrao ? ` · <b id="p-todayco2" class="fig">—</b> CO2e` : "") +
    `</p>` +
    (c.fator_grid_kg_co2_kwh !== undefined
      ? `<p class="panel-foot">grid factor ${c.fator_grid_kg_co2_kwh} kg CO2e/kWh · standard profile · water only at compute geography</p>`
      : `<p class="panel-foot">no local grid factor: no carbon estimate is invented</p>`);
  panel.hidden = false;
  $("panelclose").addEventListener("click", closePanel);
  refreshPanelValues();
}

function closePanel() {
  selectedIso = null;
  $("countrypanel").hidden = true;
}

function refreshPanelValues() {
  if (!selectedIso) return;
  const c = pack.paises[selectedIso];
  if (c.requests_dia_base) {
    const scale = sliderValue / REQUESTS_BASE;
    $("p-req").textContent = fmtInt.format(Math.round(c.requests_dia_base * scale));
    const dt = $("p-reqdt");
    if (dt) dt.textContent = `requests/day (sounding ${sliderValue})`;
    const dc = $("p-co2dt");
    if (dc) dc.textContent = `CO2e/day (user lens, sounding ${sliderValue})`;
    if (c.co2e_dia_kg_padrao) $("p-co2").textContent = fmtMass(c.co2e_dia_kg_padrao * scale);
  }
  const row = activeCountries.find((a) => a.iso === selectedIso);
  const elReq = $("p-todayreq");
  if (row && elReq) {
    const today = countryToday(row);
    elReq.textContent = fmtInt.format(Math.round(today.requests));
    const elCo2 = $("p-todayco2");
    if (elCo2 && today.co2e !== null) elCo2.textContent = fmtMass(today.co2e);
  } else if (elReq) {
    elReq.textContent = "0"; // needsReview: no fabricated accumulation
  }
}

/* ---- infrastructure overlay: circles carry local factors at the compute
 * geography; no consumption data exists, so every circle is the same size ---- */
function infraTipHtml(r) {
  const notes = r.notas && r.notas.length
    ? `<p class="tip-note">${r.notas.join(" · ")}</p>` : "";
  return `<h3>${r.nome}</h3>` +
    `<p>data-center region</p>` +
    `<p>local grid: <b>${(r.gwp_kg_co2_kwh * 1000).toFixed(0)} g CO2e/kWh</b></p>` +
    `<p>water at compute: <b>${r.agua_total_l_kwh.toFixed(1)} L/kWh</b>` +
    ` (on-site ${r.wue_on_site_l_kwh.toFixed(3)} default + generation ${r.agua_geracao_l_kwh.toFixed(1)})</p>` +
    `<p class="tip-note">inventory location, not AI-specific; no public consumption data, so circle size is uniform</p>` +
    notes;
}

/* ---- the sheet ---- */
async function loadMap() {
  let geo;
  try {
    [pack, geo] = await Promise.all([
      fetchJsonRetry("data/data-pack.json"),
      fetchJsonRetry("assets/geo/countries.pack.geojson"),
    ]);
  } catch (e) {
    sheetError("The sheet could not load. Check the connection and retry.", true);
    return;
  }

  const countries = pack.paises;
  const curvaSemana = pack.curvas.w_semana;
  const curvaFim = pack.curvas.w_fim_de_semana;

  for (const f of geo.features) {
    const iso = f.properties.ISO_A3_EH;
    const c = countries[iso];
    f.properties.name = c ? c.nome : iso;
    f.properties.share = c ? c.ai_user_share : null;
    f.properties.adocao = c ? c.adocao : null;
    f.properties.estado = c ? c.estado : null;
    f.properties.reasons = (c && c.razoes) || [];
    f.properties.hatch = !!(c && c.adocao === "regionalAverage" && c.estado !== "needsReview");
    f.properties.fill = c && c.estado !== "needsReview" ? rampColor(c.ai_user_share) : NEEDS_REVIEW_FILL;
  }

  // engine rows: one per paintable country, pre-bound to its curves
  activeCountries = [];
  for (const [iso, c] of Object.entries(countries)) {
    if (c.estado !== "needsReview" && c.timezone && c.requests_dia_base) {
      activeCountries.push({
        iso,
        tz: c.timezone,
        reqBase: c.requests_dia_base,
        co2Base: c.co2e_dia_kg_padrao || null,
        curvaSemana, curvaFim,
      });
    }
  }

  // title, revision and legend counts derive from the same pack
  $("titlemeta").textContent =
    `share of the working-age population that used generative AI, ${pack.meta.periodo_adocao}, ${Object.keys(countries).length} economies`;

  const counts = RAMP.map(() => 0);
  let regional = 0, review = 0;
  for (const c of Object.values(countries)) {
    if (c.estado === "needsReview") { review++; continue; }
    if (c.adocao === "regionalAverage") regional++;
    counts[RAMP.findIndex((s) => c.ai_user_share < s.max)]++;
  }
  $("legendrows").innerHTML = RAMP.map((s, i) =>
    `<div class="row"><span class="sw" style="background:${s.color}"></span>${s.label}<span class="n">${counts[i]}</span></div>`
  ).join("") +
    `<div class="row"><span class="sw" style="background:${NEEDS_REVIEW_FILL}"></span>needs review<span class="n">${review}</span></div>` +
    `<div class="row"><span class="sw" style="background:repeating-linear-gradient(45deg,transparent 0 3px,rgba(7,15,18,.55) 3px 4px)"></span>regional average (hatched)<span class="n">${regional}</span></div>`;

  $("revnote").innerHTML =
    `revision ${pack.meta.periodo_adocao}, pack ${pack.meta.versao}<br>` +
    `sources: Microsoft AI Diffusion (MIT)<br>` +
    `grid factors and profiles: EcoLogits (CC BY-SA)<br>` +
    `signals refreshed daily, water always at compute geography`;

  const map = new maplibregl.Map({
    container: "map",
    style: { version: 8, sources: {}, layers: [{ id: "bg", type: "background", paint: { "background-color": PAPER } }] },
    center: [12, 24],
    zoom: 1.1,
    attributionControl: { compact: true },
  });
  map.getCanvas().tabIndex = 0;

  map.on("load", () => {
    const hatchImg = new Image();
    hatchImg.onload = () => {
      map.addImage("hatch", hatchImg, { pixelRatio: 2 });
      map.addSource("countries", { type: "geojson", data: geo });
      map.addLayer({
        id: "fill-base",
        type: "fill",
        source: "countries",
        paint: { "fill-color": ["get", "fill"] },
      });
      // hatch lives on a SECOND fill layer above the base color (fill-pattern
      // replaces fill-color within a layer); the PNG background is transparent
      map.addLayer({
        id: "fill-hatch",
        type: "fill",
        source: "countries",
        filter: ["==", ["get", "hatch"], true],
        paint: { "fill-pattern": "hatch" },
      });
      map.addLayer({
        id: "outline",
        type: "line",
        source: "countries",
        paint: { "line-color": INK, "line-width": 0.6, "line-opacity": 0.85 },
      });

      // infrastructure overlay: uniform circles, ink-stroked, above countries
      const infra = {
        type: "FeatureCollection",
        features: (pack.infra_regioes || []).map((r) => ({
          type: "Feature",
          properties: { ...r },
          geometry: { type: "Point", coordinates: [r.lon, r.lat] },
        })),
      };
      map.addSource("infra", { type: "geojson", data: infra });
      map.addLayer({
        id: "infra-circle",
        type: "circle",
        source: "infra",
        paint: {
          "circle-radius": 8,
          "circle-color": INFRA_FILL,
          "circle-opacity": 0.5,
          "circle-stroke-color": INK,
          "circle-stroke-width": 1.5,
        },
      });

      wireHover(map);
      startEngine();
    };
    hatchImg.onerror = () => sheetError("The hatch pattern could not load.", true);
    hatchImg.src = "./hatch.png";
  });
}

function placeTip(tip, point) {
  const sheet = $("sheet").getBoundingClientRect();
  const x = Math.min(point.x, sheet.width - tip.offsetWidth - 16);
  const y = Math.min(point.y, sheet.height - tip.offsetHeight - 16);
  tip.style.left = `${x}px`;
  tip.style.top = `${y}px`;
}

function tipHtml(p) {
  const share = p.share !== null ? fmtPct(p.share) : "no estimate";
  let state = "";
  if (p.estado === "needsReview") {
    const reasons = p.reasons.map((r) => REASON_COPY[r] || r).join(", ");
    state = `<span class="badge">needs review: ${reasons}</span>`;
  } else if (p.adocao === "regionalAverage") {
    state = `<span class="badge">regional average</span>`;
  } else {
    state = `<span class="badge">observed</span>`;
  }
  return `<h3>${p.name}</h3><p>AI user share: <b>${share}</b></p>${state ? `<p>${state}</p>` : ""}` +
    `<p class="tip-note">click for the full reading</p>`;
}

function wireHover(map) {
  const tip = $("tip");
  const show = (e) => {
    const f = map.queryRenderedFeatures(e.point, { layers: ["fill-base"] })[0];
    if (!f) return hide();
    map.getCanvas().style.cursor = "pointer";
    tip.innerHTML = tipHtml(f.properties);
    tip.hidden = false;
    placeTip(tip, e.point);
  };
  const hide = () => {
    tip.hidden = true;
    map.getCanvas().style.cursor = "";
  };
  map.on("mousemove", "fill-base", show);
  map.on("mouseleave", "fill-base", hide);
  // tap or click: show near the pointer, open the panel on a country
  map.on("click", (e) => {
    const circle = map.queryRenderedFeatures(e.point, { layers: ["infra-circle"] })[0];
    if (circle) {
      tip.innerHTML = infraTipHtml(circle.properties);
      tip.hidden = false;
      placeTip(tip, e.point);
      return;
    }
    const f = map.queryRenderedFeatures(e.point, { layers: ["fill-base"] })[0];
    if (!f) {
      hide();
      closePanel();
      return;
    }
    show(e);
    const iso = f.properties.ISO_A3_EH;
    if (pack.paises[iso]) openPanel(iso);
  });

  // infrastructure circles hover on their own layer (above the countries)
  map.on("mouseenter", "infra-circle", (e) => {
    map.getCanvas().style.cursor = "pointer";
    const r = e.features[0].properties;
    tip.innerHTML = infraTipHtml(r);
    tip.hidden = false;
    placeTip(tip, e.point);
  });
  map.on("mousemove", "infra-circle", (e) => {
    if (!tip.hidden) placeTip(tip, e.point);
  });
  map.on("mouseleave", "infra-circle", hide);
}

async function loadCounters() {
  const box = $("counters");
  let daily;
  try {
    daily = await fetchJsonRetry("data/daily.json");
  } catch (e) {
    box.insertAdjacentHTML("beforeend",
      `<div class="c is-error"><b>signals unavailable</b><span>the daily fetch failed on this deployment</span></div>`);
    return;
  }
  const gen = new Date(daily.generated);
  const stamp = gen.toISOString().slice(0, 10);
  box.insertAdjacentHTML("beforeend", daily.signals.map((s) => {
    if (s.error) {
      return `<div class="c is-error"><b>${s.label}</b><span>signal unavailable: ${s.source}</span></div>`;
    }
    return `<div class="c"><b>${fmtInt.format(s.value)}</b><span>${s.label}</span><small>${s.source} · ${stamp}</small></div>`;
  }).join(""));
}

wireSlider();
loadMap();
loadCounters();
