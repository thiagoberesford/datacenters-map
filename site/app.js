/* Datacenter Map — v2. Hydrographic sheet: adoption as depth zones, hatched
 * shoals, marginalia plates. The engine integrates the diurnal curve from
 * the clock; the sounding owns the multiplicative chain (requests slider,
 * model mix interpolated client-side over the three pre-calculated profiles,
 * carbon lens user/compute); the routing matrix gives every country a
 * compute region, so water is reported where the compute is and the circles
 * are sized by the model's own attributed electricity. Everything derives
 * from the single data pack; honest states everywhere; no LCA is recomputed
 * in the browser. */
"use strict";

const $ = (id) => document.getElementById(id);
const fmtInt = new Intl.NumberFormat("en-US");
const fmtPct = (v) => `${(v * 100).toFixed(1)}%`;
const fmtMass = (kg) =>
  kg >= 1000 ? `${fmtInt.format(Math.round(kg / 1000))} t` : `${fmtInt.format(Math.round(kg))} kg`;
const fmtWater = (l) =>
  l >= 1e6 ? `${fmtInt.format(Math.round(l / 1e6))} ML` :
  l >= 1e3 ? `${fmtInt.format(Math.round(l / 1e3))} kL` : `${fmtInt.format(Math.round(l))} L`;
const fmtEnergy = (wh) =>
  wh >= 1e9 ? `${fmtInt.format(Math.round(wh / 1e9))} GWh` :
  wh >= 1e6 ? `${fmtInt.format(Math.round(wh / 1e6))} MWh` :
  wh >= 1e3 ? `${fmtInt.format(Math.round(wh / 1e3))} kWh` : `${fmtInt.format(Math.round(wh))} Wh`;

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
const INK2 = "#242d30";              // --color-ink-2 (city labels)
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
let mixT = 0.5;                      // 0 = light, 0.5 = standard, 1 = heavy
let lens = "user";                   // "user" | "compute"
let viewMode = "all";                // "all" | "dc": the sheet view filter
let filterPue = false;               // only operators that publish PUE
let filterWue = false;                // only operators that publish WUE
let activeCountries = [];            // engine rows: non-needsReview with timezone
let selectedIso = null;              // open country panel
let mapRef = null;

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

/* ---- the model mix: client-side interpolation over the three
 * pre-calculated profiles (leve/padrao/pesado). No LCA is recomputed:
 * energy quantities interpolate linearly, that is the whole selector. ---- */
function mixProfile(t) {
  const P = pack.perfis;
  const lerp = (a, b, f) => a + (b - a) * f;
  let whUso, whEmb;
  if (t <= 0.5) {
    const f = t * 2;
    whUso = lerp(P.leve.wh_uso, P.padrao.wh_uso, f);
    whEmb = lerp(P.leve.wh_embodied, P.padrao.wh_embodied, f);
  } else {
    const f = (t - 0.5) * 2;
    whUso = lerp(P.padrao.wh_uso, P.pesado.wh_uso, f);
    whEmb = lerp(P.padrao.wh_embodied, P.pesado.wh_embodied, f);
  }
  return { whUso, whEmb, whTotal: whUso + whEmb };
}

/* per-request constants, recomputed only when the mix moves; Lo/Hi variants
 * at the light and heavy endpoints power the declared-extremes envelope */
let MIX = null;                      // {whUso, whEmb, whTotal}
let MIX_LIGHT = null, MIX_HEAVY = null;
let GWP_WORLD = null;                // embodied carbon is converted at the world factor

function userCo2PerReq(mix, gwp) {
  // use-phase at the user's grid + embodied at the world factor
  return mix.whUso / 1000 * gwp + mix.whEmb / 1000 * GWP_WORLD;
}
function computeCo2PerReq(mix, gwpRegion) {
  // use-phase only: embodied belongs to the manufacturing geography
  return mix.whUso / 1000 * gwpRegion;
}
function waterPerReq(mix, region) {
  return mix.whUso / 1000 * region.agua_total_l_kwh;
}

/* ---- the real-time engine: integral of the diurnal curve, from the clock.
 * acumulado(t) = baseline_dia x [ sum_{h<H} w(h) + w(H) x (seconds/3600) ]
 * Recomputed in full on every tick: idempotent, no drift, survives a
 * suspended tab. NEVER value += rate. ---- */
const tzFormatters = new Map(); // one formatter per IANA zone, reused
function localParts(tz, date = new Date()) {
  let f = tzFormatters.get(tz);
  if (!f) {
    f = new Intl.DateTimeFormat("en-US", {
      timeZone: tz, hour12: false,
      hour: "2-digit", minute: "2-digit", second: "2-digit", weekday: "short",
    });
    tzFormatters.set(tz, f);
  }
  const parts = {};
  for (const p of f.formatToParts(date)) parts[p.type] = p.value;
  return {
    h: parseInt(parts.hour, 10) % 24,
    m: +parts.minute,
    s: +parts.second,
    weekend: parts.weekday === "Sat" || parts.weekday === "Sun",
  };
}

// integral of the normalized hourly weights, as a fraction of the day (0..1)
function curveFrac(curve, x) {
  const h = Math.min(23, Math.floor(x));
  let past = 0;
  for (let i = 0; i < h; i++) past += curve[i];
  return past + curve[h] * (x - h);
}

function countryToday(c) {
  // one shared day boundary, 00:00 GMT+00:00 (owner direction, v7): every
  // country rolls at the same instant, so no counter ever "drops to zero at
  // an odd hour". The diurnal curve stays indexed to the country's local
  // clock (usage follows local hours), so the GMT day integrates the local
  // curve across the wrap at the country's offset.
  const now = new Date();
  const nowLocal = localParts(c.tz, now);
  const midLocal = localParts(c.tz, new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate())));
  const offsetF = midLocal.h + midLocal.m / 60 + midLocal.s / 3600;
  const nowF = nowLocal.h + nowLocal.m / 60 + nowLocal.s / 3600;
  const curve = nowLocal.weekend ? c.curvaFim : c.curvaSemana;
  const frac = nowF >= offsetF
    ? curveFrac(curve, nowF) - curveFrac(curve, offsetF)
    : 1 - curveFrac(curve, offsetF) + curveFrac(curve, nowF);
  const day = c.reqBase * (sliderValue / REQUESTS_BASE);
  const requests = day * frac;
  return {
    requests,
    co2User: requests * c.cpUser,
    co2Compute: c.cpCompute !== null ? requests * c.cpCompute : null,
    water: c.cpWater !== null ? requests * c.cpWater : null,
    t: nowLocal,
  };
}

function engineTick() {
  if (!activeCountries.length) return;
  let req = 0, ener = 0, enerLo = 0, enerHi = 0, co2u = 0, co2c = 0, water = 0;
  let co2uLo = 0, co2uHi = 0, co2cLo = 0, co2cHi = 0, waterLo = 0, waterHi = 0;
  for (const c of activeCountries) {
    const today = countryToday(c);
    const acc = today.requests;
    req += acc;
    ener += acc * MIX.whTotal;
    enerLo += acc * MIX_LIGHT.whTotal;
    enerHi += acc * MIX_HEAVY.whTotal;
    co2u += acc * c.cpUser;
    co2uLo += acc * c.cpUserLo;
    co2uHi += acc * c.cpUserHi;
    if (c.cpCompute !== null) {
      co2c += acc * c.cpCompute;
      co2cLo += acc * c.cpComputeLo;
      co2cHi += acc * c.cpComputeHi;
    }
    if (c.cpWater !== null) {
      water += acc * c.cpWater;
      waterLo += acc * c.cpWaterLo;
      waterHi += acc * c.cpWaterHi;
    }
  }
  // one shared GMT day (v7): the global counter passes through zero at
  // 00:00 GMT+00:00 with every country at once, stated on every plate
  const s = sliderValue / REQUESTS_BASE;
  $("reqtoday").textContent = fmtInt.format(Math.round(req));
  $("reqenv").textContent =
    `extremes: ${fmtInt.format(Math.round(req * 2 / s))} – ${fmtInt.format(Math.round(req * 20 / s))}`;

  $("enertoday").textContent = fmtEnergy(ener);
  $("enerenv").textContent =
    `extremes: ${fmtEnergy(enerLo * 2 / s)} – ${fmtEnergy(enerHi * 20 / s)}`;

  const co2 = lens === "user" ? co2u : co2c;
  $("co2today").textContent = fmtMass(co2);
  const lo = lens === "user" ? co2uLo : co2cLo;
  const hi = lens === "user" ? co2uHi : co2cHi;
  $("co2env").textContent =
    `extremes: ${fmtMass(lo * 2 / s)} – ${fmtMass(hi * 20 / s)}`;

  $("watertoday").textContent = fmtWater(water);
  $("waterenv").textContent =
    `extremes: ${fmtWater(waterLo * 2 / s)} – ${fmtWater(waterHi * 20 / s)}`;

  refreshPanelValues();
}

function startEngine() {
  engineTick();
  setInterval(engineTick, 250); // recompute from the clock, never accumulate
}

/* ---- the sounding: the parameters the visitor owns ---- */
function applySounding() {
  MIX = mixProfile(mixT);
  MIX_LIGHT = mixProfile(0);
  MIX_HEAVY = mixProfile(1);
  $("mixout").textContent = `${MIX.whTotal.toFixed(2)} Wh/req`;
  // per-request constants for every engine row, current mix + endpoints
  for (const c of activeCountries) {
    c.cpUser = userCo2PerReq(MIX, c.gwp);
    c.cpUserLo = userCo2PerReq(MIX_LIGHT, c.gwp);
    c.cpUserHi = userCo2PerReq(MIX_HEAVY, c.gwp);
    if (c.region) {
      c.cpCompute = computeCo2PerReq(MIX, c.region.gwp_kg_co2_kwh);
      c.cpComputeLo = computeCo2PerReq(MIX_LIGHT, c.region.gwp_kg_co2_kwh);
      c.cpComputeHi = computeCo2PerReq(MIX_HEAVY, c.region.gwp_kg_co2_kwh);
      c.cpWater = waterPerReq(MIX, c.region);
      c.cpWaterLo = waterPerReq(MIX_LIGHT, c.region);
      c.cpWaterHi = waterPerReq(MIX_HEAVY, c.region);
    } else {
      c.cpCompute = c.cpComputeLo = c.cpComputeHi = null;
      c.cpWater = c.cpWaterLo = c.cpWaterHi = null;
    }
  }
  if (mapRef) updateInfraSizes();
  engineTick(); // the chain is multiplicative: instant, no rebuild
}

function wireSounding() {
  const slider = $("slider");
  const out = $("sliderout");
  slider.addEventListener("input", () => {
    sliderValue = +slider.value;
    out.textContent = sliderValue;
    applySounding();
  });
  const mix = $("mix");
  mix.addEventListener("input", () => {
    mixT = +mix.value / 100;
    applySounding();
  });
  const setUser = () => setLens("user");
  const setCompute = () => setLens("compute");
  $("lensuser").addEventListener("click", setUser);
  $("lenscompute").addEventListener("click", setCompute);
}

function setLens(which) {
  lens = which;
  $("lensuser").setAttribute("aria-pressed", String(which === "user"));
  $("lenscompute").setAttribute("aria-pressed", String(which === "compute"));
  $("co2label").textContent = `CO2e today (${which} lens)`;
  engineTick();
  if (selectedIso) openPanel(selectedIso, true); // relabel the open panel
}

/* ---- the country panel: one country, read in full ---- */
function openPanel(iso, keepScroll) {
  closeDcPanel();
  selectedIso = iso;
  const panel = $("countrypanel");
  const c = pack.paises[iso];
  const badge = c.estado === "needsReview"
    ? `<span class="badge">needs review: ${(c.razoes || []).map((r) => REASON_COPY[r] || r).join(", ")}</span>`
    : c.adocao === "regionalAverage"
      ? `<span class="badge">regional average</span>`
      : `<span class="badge">observed</span>`;
  const routed = c.rota
    ? `<p class="panel-route">served via <b>${regionName(c.rota.regiao)}</b> · routing assumption</p>`
    : "";
  panel.innerHTML =
    `<button class="panel-close" id="panelclose" aria-label="Close panel">&times;</button>` +
    `<h3>${c.nome}</h3>${badge}${routed}` +
    `<dl>` +
    `<dt>AI user share</dt><dd id="p-share">${c.ai_user_share != null ? fmtPct(c.ai_user_share) : "no estimate"}</dd>` +
    (c.utilizadores_ativos ? `<dt>estimated users</dt><dd id="p-users">${fmtInt.format(Math.round(c.utilizadores_ativos))}</dd>` : "") +
    (c.requests_dia_base ? `<dt id="p-reqdt">requests/day</dt><dd id="p-req">—</dd>` : "") +
    (c.requests_dia_base && c.fator_grid_kg_co2_kwh != null
      ? `<dt id="p-co2dt">CO2e/day</dt><dd id="p-co2">—</dd>` : "") +
    (c.requests_dia_base && c.rota
      ? `<dt id="p-waterdt">water/day at compute</dt><dd id="p-water">—</dd>` : "") +
    `</dl>` +
    (c.requests_dia_base ? `<p class="panel-env" id="p-env">—</p>` : "") +
    `<p class="panel-today">Today (since 00:00 GMT+00:00)<br>` +
    `<b id="p-todayreq" class="fig">—</b> requests` +
    (c.requests_dia_base && c.fator_grid_kg_co2_kwh != null ? ` · <b id="p-todayco2" class="fig">—</b> CO2e` : "") +
    (c.requests_dia_base && c.rota ? ` · <b id="p-todaywater" class="fig">—</b> water` : "") +
    `</p>` +
    (c.fator_grid_kg_co2_kwh != null
      ? `<p class="panel-foot">grid factor ${c.fator_grid_kg_co2_kwh} kg CO2e/kWh · carbon in the ${lens} lens · water only at compute geography</p>`
      : `<p class="panel-foot">no local grid factor: no carbon estimate is invented</p>`);
  panel.hidden = false;
  if (!keepScroll) panel.scrollIntoView({ block: "nearest", behavior: "smooth" });
  $("panelclose").addEventListener("click", closePanel);
  refreshPanelValues();
}

function closePanel() {
  selectedIso = null;
  $("countrypanel").hidden = true;
}

/* ---- the filters plate: presentation only. The view mode hides layers,
 * the disclosure filters keep only operators that publish the figure;
 * neither changes a number anywhere ---- */
function applyViewFilters() {
  if (!mapRef) return;
  const vis = viewMode === "dc" ? "none" : "visible";
  for (const id of ["fill-base", "fill-hatch", "infra-circle", "admin1-borders", "city-dots", "city-labels"]) {
    if (mapRef.getLayer(id)) mapRef.setLayoutProperty(id, "visibility", vis);
  }
}

function applyDcFilters() {
  if (!mapRef || !mapRef.getLayer("dc-dots")) return;
  const conds = [];
  if (filterPue) conds.push(["has", "op_pue"]);
  if (filterWue) conds.push(["has", "op_wue"]);
  const f = conds.length ? ["all", ...conds] : null;
  mapRef.setFilter("dc-dots", f);
  mapRef.setFilter("dc-hits", f);
}

function wireFilters() {
  const setView = (mode) => {
    viewMode = mode;
    $("viewall").setAttribute("aria-pressed", String(mode === "all"));
    $("viewdc").setAttribute("aria-pressed", String(mode === "dc"));
    applyViewFilters();
  };
  $("viewall").addEventListener("click", () => setView("all"));
  $("viewdc").addEventListener("click", () => setView("dc"));
  const tog = (id, set) => $(id).addEventListener("click", () => {
    const el = $(id);
    const on = el.getAttribute("aria-pressed") !== "true";
    el.setAttribute("aria-pressed", String(on));
    set(on);
  });
  tog("fpue", (on) => { filterPue = on; applyDcFilters(); });
  tog("fwue", (on) => { filterWue = on; applyDcFilters(); });
}

/* ---- the data-center card: pinned like the country panel, and the two
 * are mutually exclusive (the specific outranks the country beneath it) ---- */
function dcPanelHtml(p) {
  let pub = "";
  if (p.operador) {
    pub = `<p class="panel-route">operator <b>${p.operador}</b></p>`;
    const lines = [];
    if (p.op_pue != null) {
      let l = `PUE <b>${p.op_pue.toFixed(2)}</b>`;
      if (p.op_pue_ano) l += ` (${p.op_pue_ano})`;
      lines.push(l);
    }
    if (p.op_wue != null) {
      let l = `WUE <b>${p.op_wue} L/kWh</b>`;
      if (p.op_wue_ano) l += ` (${p.op_wue_ano})`;
      lines.push(l);
    }
    if (lines.length) {
      pub += `<p class="panel-route">published: ${lines.join(" · ")}</p>` +
        `<p class="panel-foot">company-reported ${p.op_tipo} (${p.op_fonte}), not this facility's measurement</p>`;
    }
  }
  return `<button class="panel-close" id="dcclose" aria-label="Close data center panel">&times;</button>` +
    `<h3>${p.nome}</h3><span class="badge">data center</span>` + pub +
    `<p class="panel-foot">OpenStreetMap inventory: general facilities, not AI-specific, no consumption data</p>`;
}

function openDcPanel(p) {
  closePanel();
  const panel = $("dcpanel");
  panel.innerHTML = dcPanelHtml(p);
  panel.hidden = false;
  panel.scrollIntoView({ block: "nearest", behavior: "smooth" });
  $("dcclose").addEventListener("click", closeDcPanel);
}

function closeDcPanel() {
  $("dcpanel").hidden = true;
}

function refreshPanelValues() {
  if (!selectedIso) return;
  const c = pack.paises[selectedIso];
  const scale = sliderValue / REQUESTS_BASE;
  const row = activeCountries.find((a) => a.iso === selectedIso);
  if (c.requests_dia_base) {
    const reqDay = c.requests_dia_base * scale;
    const elReq = $("p-req");
    if (elReq) {
      elReq.textContent = fmtInt.format(Math.round(reqDay));
      const dt = $("p-reqdt");
      if (dt) dt.textContent = `requests/day (sounding ${sliderValue})`;
    }
    const elEnv = $("p-env");
    if (elEnv) {
      elEnv.textContent =
        `extremes: ${fmtInt.format(Math.round(c.requests_dia_base * 2))} – ${fmtInt.format(Math.round(c.requests_dia_base * 20))} requests/day`;
    }
    if (c.fator_grid_kg_co2_kwh != null) {
      const elCo2 = $("p-co2");
      const dtCo2 = $("p-co2dt");
      const cp = row ? (lens === "user" ? row.cpUser : row.cpCompute) : null;
      if (elCo2 && cp !== null && row) {
        const co2Day = reqDay * cp;
        elCo2.textContent = fmtMass(co2Day);
        dtCo2.textContent = `CO2e/day (${lens} lens, sounding ${sliderValue})`;
        const cpLo = lens === "user" ? row.cpUserLo : row.cpComputeLo;
        const cpHi = lens === "user" ? row.cpUserHi : row.cpComputeHi;
        elEnv.textContent +=
          ` · ${fmtMass(c.requests_dia_base * 2 * cpLo)} – ${fmtMass(c.requests_dia_base * 20 * cpHi)} CO2e/day`;
      } else if (elCo2) {
        elCo2.textContent = "no estimate";
      }
    }
    if (c.rota && row && row.cpWater !== null) {
      const elWater = $("p-water");
      if (elWater) {
        elWater.textContent = fmtWater(reqDay * row.cpWater);
        elEnv.textContent +=
          ` · ${fmtWater(c.requests_dia_base * 2 * row.cpWaterLo)} – ${fmtWater(c.requests_dia_base * 20 * row.cpWaterHi)} water/day`;
      }
    }
  }
  const elReqToday = $("p-todayreq");
  if (elReqToday) {
    if (row) {
      const today = countryToday(row);
      elReqToday.textContent = fmtInt.format(Math.round(today.requests));
      const elCo2 = $("p-todayco2");
      if (elCo2) {
        const co2 = lens === "user" ? today.co2User : today.co2Compute;
        elCo2.textContent = co2 !== null ? fmtMass(co2) : "n/a";
      }
      const elWater = $("p-todaywater");
      if (elWater) elWater.textContent = today.water !== null ? fmtWater(today.water) : "n/a";
    } else {
      elReqToday.textContent = "0"; // needsReview: no fabricated accumulation
    }
  }
}

function regionName(id) {
  const r = pack.infra_regioes.find((x) => x.id === id);
  return r ? r.nome : id;
}


/* ---- infrastructure overlay: circles sized by the model's own attributed
 * electricity at the current sounding and mix; no public consumption data
 * exists, so the size is an attribution, stated as one ---- */
function infraTipHtml(r) {
  const notes = r.notas && r.notas.length
    ? `<p class="tip-note">${r.notas.join(" · ")}</p>` : "";
  const elec = r.elec_kwh_day != null
    ? `<p>model-estimated AI electricity here: <b>${fmtInt.format(Math.round(r.elec_kwh_day))} kWh/day</b> (at the current sounding and mix; attribution, not a measurement)</p>`
    : "";
  return `<h3>${r.nome}</h3>` +
    `<p>data-center region</p>` +
    elec +
    `<p>local grid: <b>${(r.gwp_kg_co2_kwh * 1000).toFixed(0)} g CO2e/kWh</b></p>` +
    `<p>water at compute: <b>${r.agua_total_l_kwh.toFixed(1)} L/kWh</b>` +
    ` (on-site ${r.wue_on_site_l_kwh.toFixed(3)} default + generation ${r.agua_geracao_l_kwh.toFixed(1)})</p>` +
    notes;
}

let infraData = null; // the overlay FeatureCollection, owned here

function updateInfraSizes() {
  if (!mapRef || !infraData) return;
  const elec = {};
  for (const c of activeCountries) {
    if (!c.region) continue;
    const day = c.reqBase * (sliderValue / REQUESTS_BASE) * MIX.whUso / 1000;
    elec[c.region.id] = (elec[c.region.id] || 0) + day;
  }
  const max = Math.max(...Object.values(elec), 1);
  for (const f of infraData.features) {
    const e = elec[f.properties.id] || 0;
    f.properties.elec_kwh_day = e > 0 ? e : null;
    // radius: sqrt scale so area reads proportional to electricity
    f.properties.r = 6 + 18 * Math.sqrt(e / max);
  }
  mapRef.getSource("infra").setData(infraData);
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
  GWP_WORLD = pack.meta.parametros.fator_mundial_gwp_kg_co2_kwh;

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

  // engine rows: one per paintable country, pre-bound to its curves and route
  const regionById = {};
  for (const r of pack.infra_regioes) regionById[r.id] = r;
  activeCountries = [];
  for (const [iso, c] of Object.entries(countries)) {
    if (c.estado !== "needsReview" && c.timezone && c.requests_dia_base) {
      activeCountries.push({
        iso,
        tz: c.timezone,
        reqBase: c.requests_dia_base,
        gwp: c.fator_grid_kg_co2_kwh,
        region: c.rota ? regionById[c.rota.regiao] : null,
        cpUser: 0, cpCompute: null, cpWater: null,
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
    `water always at compute geography`;

  const map = new maplibregl.Map({
    container: "map",
    style: { version: 8, glyphs: "./glyphs/{fontstack}/{range}.pbf", sources: {}, layers: [{ id: "bg", type: "background", paint: { "background-color": PAPER } }] },
    // one open world, never tiled copies of it (owner direction)
    renderWorldCopies: false,
    center: [0, 22],
    zoom: 1,
    attributionControl: { compact: true, customAttribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a> (DC locations, ODbL)' },
  });
  map.getCanvas().tabIndex = 0;
  mapRef = map;

  // fit the single world once, with the Atlantic as the spine like a printed
  // sheet; then open the frame ~10% wider (owner direction) and floor the zoom
  // there. maxBounds comes strictly AFTER load: the constructor combination
  // (renderWorldCopies:false + full-world bounds) breaks MapLibre's matrices.
  map.on("load", () => {
    map.fitBounds([[-180, -78], [180, 78]], { padding: { top: 16, bottom: 40, left: 16, right: 16 }, duration: 0 });
    const z = map.getZoom() - Math.log2(1.1); // 10% wider frame
    map.jumpTo({ zoom: z });
    // the visitor may zoom OUT from the resting frame (owner direction): the
    // floor sits two stops below it, never at it
    map.setMinZoom(z - 2);
    // 179.9, not 180: bounds spanning exactly the world width break
    // MapLibre's matrices under renderWorldCopies:false (null-0 TypeError)
    map.setMaxBounds([[-179.9, -82], [179.9, 82]]);
  });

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

      // the reader leans in: states/provinces (admin-1) surface at close zoom
      // as the faintest ink rules, quieter than country outlines. Natural
      // Earth 10m admin-1 (simplified at build; the 50m mirror file is
      // incomplete, see pipeline/sources/fetch_boundaries.py), static base
      // geography; absence (fetch fail) is honest.
      map.addSource("admin1", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      map.addLayer({
        id: "admin1-borders",
        type: "line",
        source: "admin1",
        minzoom: 3.2,
        paint: { "line-color": INK, "line-width": 0.6, "line-opacity": 0.22 },
      });
      fetchJsonRetry("assets/geo/admin1.pack.geojson")
        .then((a) => map.getSource("admin1").setData(a))
        .catch(() => { /* no divisions, no fabrication */ });

      // populated places (Natural Earth 10m): a small ink dot and, closer in,
      // a label in the sheet's one face (Chivo Mono, self-hosted glyphs, OFL).
      // Dots grow with zoom; labels queue by population so the biggest cities
      // win collision priority. Base geography again: no claims, no legend.
      // (No beforeId: the dc dots, their hit layer and the infra circles
      // are added later in this handler and stay above the base geography.)
      map.addSource("cities", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      map.addLayer({
        id: "city-dots",
        type: "circle",
        source: "cities",
        minzoom: 3.2,
        paint: {
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 3.2, 1.2, 6, 3],
          "circle-color": INK,
          "circle-opacity": 0.6,
        },
      });
      map.addLayer({
        id: "city-labels",
        type: "symbol",
        source: "cities",
        minzoom: 3.8,
        layout: {
          "text-field": ["get", "name"],
          "text-font": ["Chivo Mono"],
          "text-size": ["interpolate", ["linear"], ["zoom"], 3.8, 9, 6, 12],
          "text-anchor": "left",
          "text-offset": [0.5, 0],
          "symbol-sort-key": ["-", ["get", "pop"]],
        },
        paint: { "text-color": INK2, "text-halo-color": PAPER, "text-halo-width": 1.2 },
      });
      fetchJsonRetry("assets/geo/cities.pack.geojson")
        .then((c) => map.getSource("cities").setData(c))
        .catch(() => { /* no cities, no fabrication */ });

      // the data-center inventory: one small ink dot per known facility
      // (OpenStreetMap, ODbL). A general inventory: locations only, never
      // values; its absence (if the fetch fails) is honest, the sheet works.
      // dc-hits is the invisible fatter twin that carries hover and click:
      // a 2.2px dot is findable but not hittable with a mouse pointer, and
      // every facility owns its detail (v7 owner direction).
      map.addSource("dcs", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
      map.addLayer({
        id: "dc-dots",
        type: "circle",
        source: "dcs",
        paint: {
          "circle-radius": ["interpolate", ["linear"], ["zoom"], 0, 2.2, 6, 3.2],
          "circle-color": INK,
          "circle-opacity": 0.45,
        },
      });
      map.addLayer({
        id: "dc-hits",
        type: "circle",
        source: "dcs",
        paint: { "circle-radius": 7, "circle-opacity": 0 },
      });
      fetchJsonRetry("assets/geo/dcs.pack.geojson")
        .then((dcs) => map.getSource("dcs").setData(dcs))
        .catch(() => { /* no inventory, no fabrication */ });

      // infrastructure overlay: circles sized by the model's attributed
      // electricity, ink-stroked, above the countries
      infraData = {
        type: "FeatureCollection",
        features: pack.infra_regioes.map((r) => ({
          type: "Feature",
          properties: { ...r, r: 6 },
          geometry: { type: "Point", coordinates: [r.lon, r.lat] },
        })),
      };
      map.addSource("infra", { type: "geojson", data: infraData });
      map.addLayer({
        id: "infra-circle",
        type: "circle",
        source: "infra",
        paint: {
          "circle-radius": ["get", "r"],
          "circle-color": INFRA_FILL,
          "circle-opacity": 0.5,
          "circle-stroke-color": INK,
          "circle-stroke-width": 1.5,
        },
      });

      wireHover(map);
      applySounding();
      applyViewFilters();
      applyDcFilters();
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

function dcTipHtml(p) {
  // published PUE/WUE ride with the operator (operators.py): company-reported
  // fleet averages from sustainability reports, never this facility's
  // measurement; operators without publications show nothing here
  let pub = "";
  if (p.operador) {
    pub = `<p>operator: <b>${p.operador}</b></p>`;
    const lines = [];
    if (p.op_pue != null) {
      let l = `published PUE: <b>${p.op_pue.toFixed(2)}</b>`;
      if (p.op_pue_ano) l += ` (${p.op_pue_ano})`;
      lines.push(l);
    }
    if (p.op_wue != null) {
      let l = `published WUE: <b>${p.op_wue} L/kWh</b>`;
      if (p.op_wue_ano) l += ` (${p.op_wue_ano})`;
      lines.push(l);
    }
    if (lines.length) {
      pub += `<p>${lines.join(" &middot; ")}</p>` +
        `<p class="tip-note">company-reported ${p.op_tipo} (${p.op_fonte}), not this facility's measurement</p>`;
    }
  }
  return `<h3>${p.nome}</h3>` +
    `<p>data center</p>` + pub +
    `<p class="tip-note">OpenStreetMap inventory: general facilities, not AI-specific, no consumption data</p>`;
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
  // tap or click: a facility (via its fat invisible twin) is a concrete,
  // specific thing, so it outranks the region circle; the region outranks the
  // country sheet beneath it; empty ground reads the country panel
  map.on("click", (e) => {
    const hit = map.queryRenderedFeatures(e.point, { layers: ["dc-hits"] })[0];
    if (hit) {
      tip.hidden = true;
      openDcPanel(hit.properties);
      return;
    }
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
      closeDcPanel();
      return;
    }
    show(e);
    const iso = f.properties.ISO_A3_EH;
    if (pack.paises[iso]) openPanel(iso);
  });

  // data-center dots hover on the hit layer (above the countries and the
  // region circles): every facility carries its detail
  map.on("mouseenter", "dc-hits", (e) => {
    map.getCanvas().style.cursor = "pointer";
    tip.innerHTML = dcTipHtml(e.features[0].properties);
    tip.hidden = false;
    placeTip(tip, e.point);
  });
  map.on("mousemove", "dc-hits", (e) => {
    if (!tip.hidden) placeTip(tip, e.point);
  });
  map.on("mouseleave", "dc-hits", hide);

  // infrastructure circles hover on their own layer (above the countries),
  // but a facility the cursor is on wins first (v7: the specific beats the
  // abstract on hover exactly as it does on click - without this gate, a
  // dot inside a region circle would show the region card instead)
  map.on("mouseenter", "infra-circle", (e) => {
    if (map.queryRenderedFeatures(e.point, { layers: ["dc-hits"] })[0]) return;
    map.getCanvas().style.cursor = "pointer";
    tip.innerHTML = infraTipHtml(e.features[0].properties);
    tip.hidden = false;
    placeTip(tip, e.point);
  });
  map.on("mousemove", "infra-circle", (e) => {
    const dcHit = map.queryRenderedFeatures(e.point, { layers: ["dc-hits"] })[0];
    if (dcHit) {
      tip.innerHTML = dcTipHtml(dcHit.properties);
      tip.hidden = false;
      placeTip(tip, e.point);
      return;
    }
    if (tip.hidden) {
      tip.innerHTML = infraTipHtml(e.features[0].properties);
      tip.hidden = false;
    }
    placeTip(tip, e.point);
  });
  map.on("mouseleave", "infra-circle", hide);
}

/* the today column collapses to its header: the marginalia never owns the
 * sheet; the chevron is the whole control, aria-expanded carries the state */
function wireCountersToggle() {
  const btn = $("countersToggle");
  const body = $("countersBody");
  btn.addEventListener("click", () => {
    const open = btn.getAttribute("aria-expanded") === "true";
    btn.setAttribute("aria-expanded", String(!open));
    body.hidden = open;
  });
}

wireSounding();
wireFilters();
wireCountersToggle();
loadMap();
