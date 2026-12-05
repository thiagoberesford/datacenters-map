/* Datacenter Map — MVP. Hydrographic sheet: adoption as depth zones,
 * hatched shoals where the estimate is regional, marginalia plates.
 * Everything derives from the single data pack; honest states everywhere. */
"use strict";

const $ = (id) => document.getElementById(id);
const fmtInt = new Intl.NumberFormat("en-US");
const fmtPct = (v) => `${(v * 100).toFixed(1)}%`;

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
const REASON_COPY = {
  noEmissionFactor: "no local emission factor",
  noGeometry: "no map geometry",
  noIntensityProxy: "no intensity proxy",
  noDenominator: "no denominator",
};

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

async function loadMap() {
  let pack, geo;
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
      wireHover(map);
    };
    hatchImg.onerror = () => sheetError("The hatch pattern could not load.", true);
    hatchImg.src = "./hatch.png";
  });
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
  return `<h3>${p.name}</h3><p>AI user share: <b>${share}</b></p>${state ? `<p>${state}</p>` : ""}`;
}

function wireHover(map) {
  const tip = $("tip");
  const show = (e) => {
    const f = map.queryRenderedFeatures(e.point, { layers: ["fill-base"] })[0];
    if (!f) return hide();
    map.getCanvas().style.cursor = "pointer";
    tip.innerHTML = tipHtml(f.properties);
    tip.hidden = false;
    const sheet = $("sheet").getBoundingClientRect();
    const x = Math.min(e.point.x, sheet.width - tip.offsetWidth - 16);
    const y = Math.min(e.point.y, sheet.height - tip.offsetHeight - 16);
    tip.style.left = `${x}px`;
    tip.style.top = `${y}px`;
  };
  const hide = () => {
    tip.hidden = true;
    map.getCanvas().style.cursor = "";
  };
  map.on("mousemove", "fill-base", show);
  map.on("mouseleave", "fill-base", hide);
  // tap: show near the tap, second tap on water hides
  map.on("click", (e) => {
    const f = map.queryRenderedFeatures(e.point, { layers: ["fill-base"] })[0];
    if (!f) return hide();
    show(e);
  });
}

async function loadCounters() {
  const box = $("counters");
  let daily;
  try {
    daily = await fetchJsonRetry("data/daily.json");
  } catch (e) {
    box.innerHTML = "";
    box.insertAdjacentHTML("beforeend",
      `<div class="c is-error"><b>signals unavailable</b><span>the daily fetch failed on this deployment</span></div>`);
    return;
  }
  const gen = new Date(daily.generated);
  const stamp = gen.toISOString().slice(0, 10);
  box.innerHTML = daily.signals.map((s) => {
    if (s.error) {
      return `<div class="c is-error"><b>${s.label}</b><span>signal unavailable: ${s.source}</span></div>`;
    }
    return `<div class="c"><b>${fmtInt.format(s.value)}</b><span>${s.label}</span><small>${s.source} · ${stamp}</small></div>`;
  }).join("");
}

loadMap();
loadCounters();
