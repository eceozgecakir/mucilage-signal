// Mucilage Signal web app: renders the map and cards from live data
// (data/risk.json) or, in time-machine mode, from yearly files (data/history/<year>.json).
const DATA_URL = "../data/risk.json";
const HISTORY_URL = year => `../data/history/${year}.json`;
const HISTORY_MIN = "2000-01-01", HISTORY_MAX = "2026-06-30";
const VIBRIO_COLORS = { low: "#2a9d8f", moderate: "#e9c46a", high: "#f4a261", very_high: "#e76f51" };
const MUCILAGE_COLORS = { low: "#2a9d8f", elevated: "#e9c46a", high: "#e76f51" };
const STATUS_ICON = { on: "●", watch: "◐", off: "○" };
// Decoding tables for the compact history format (see scripts/build_timeline.py).
const VIBRIO_LEVELS = ["low", "moderate", "high", "very_high"];
const OVERALL_LEVELS = ["low", "elevated", "high"];
const FACTOR_ORDER = ["warm_week", "warm_season", "calm_water", "runoff", "chlorophyll"];
const STATUS_FROM_CODE = { 0: "off", 1: "watch", 2: "on", "-": null };

const state = {
  lang: localGet("lang") || "en",
  layer: "vibrio",
  mode: "live",
  histDate: "2021-05-10",
  pointId: "moda",
  live: null,   // risk.json
  data: null,   // what is on screen: live data or a history snapshot, same shape
};
const yearCache = {};
let map, markers = {};

function localGet(k) { try { return localStorage.getItem(k); } catch { return null; } }
function localSet(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } }
const t = () => I18N[state.lang];
const point = () => state.data.points.find(p => p.id === state.pointId);
// "very_high" uses the "high" advice text.
const adviceLevel = lvl => (lvl === "very_high" ? "high" : lvl);
const locale = () => (state.lang === "tr" ? "tr-TR" : "en-GB");

function addDays(iso, n) {
  const d = new Date(iso + "T12:00:00Z");
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}
const dayIndex = (iso, year) => Math.round((new Date(iso + "T12:00:00Z") - new Date(`${year}-01-01T12:00:00Z`)) / 864e5);

/* ---------- History data ---------- */

async function loadYear(year) {
  if (!yearCache[year]) yearCache[year] = fetch(HISTORY_URL(year)).then(r => r.json());
  return yearCache[year];
}

function decodeDay(cols, i, iso) {
  if (cols.sst[i] == null) return null;
  const codes = cols.f[i];
  const factors = {};
  FACTOR_ORDER.forEach((k, j) => { factors[k] = STATUS_FROM_CODE[codes[j]]; });
  return {
    date: iso,
    sst: cols.sst[i],
    sst_normal: cols.normal[i],
    sst_p90: cols.p90 ? cols.p90[i] : null,
    above_p90: cols.p90 ? cols.sst[i] > cols.p90[i] : null,
    mhw: cols.mhw ? !!cols.mhw[i] : false,
    vibrio: VIBRIO_LEVELS[cols.vib[i]],
    chl_ratio: cols.chl[i],
    mucilage_factors: {
      sst_anomaly_7d_c: cols.a7[i], sst_anomaly_90d_c: cols.a90[i],
      calm_days_of_7: cols.calm[i], rain_14d_mm: cols.rain[i],
    },
    mucilage_conditions: { factors, overall: OVERALL_LEVELS[cols.o[i]], cold_water: !!cols.cold[i] },
  };
}

// A snapshot shaped like risk.json: the chosen day plus the next 6 days per point.
async function historySnapshot(iso) {
  const years = [...new Set([0, 6].map(n => addDays(iso, n).slice(0, 4)))]
    .filter(y => y <= HISTORY_MAX.slice(0, 4));
  const files = Object.fromEntries(await Promise.all(years.map(async y => [y, await loadYear(y)])));
  const points = state.live.points.map(p => {
    const days = [];
    for (let n = 0; n < 7; n++) {
      const d = addDays(iso, n);
      const file = files[d.slice(0, 4)];
      const cols = file?.points[p.id];
      const day = cols && decodeDay(cols, dayIndex(d, file.year), d);
      if (day) days.push(day);
    }
    const cols = files[iso.slice(0, 4)]?.points[p.id];
    return { id: p.id, name: p.name, lat: p.lat, lon: p.lon,
             chl: days[0]?.chl_ratio != null ? { ratio: days[0].chl_ratio } : null,
             heatwave: heatwaveOnDay(cols, iso), days };
  });
  return { generated_at: null, points };
}

// In history mode there is no stored event list, so count back through the year's
// "mhw" column to find which day of the heatwave the chosen date is.
function heatwaveOnDay(cols, iso) {
  if (!cols?.mhw) return null;
  const year = iso.slice(0, 4);
  const i = dayIndex(iso, year);
  if (!cols.mhw[i]) return null;
  let start = i;
  while (start > 0 && cols.mhw[start - 1]) start--;
  return {
    start: addDays(`${year}-01-01`, start),
    day: i - start + 1,
    above_normal_c: cols.sst[i] != null && cols.normal[i] != null
      ? +(cols.sst[i] - cols.normal[i]).toFixed(2) : null,
    above_threshold_c: cols.sst[i] != null && cols.p90?.[i] != null
      ? +(cols.sst[i] - cols.p90[i]).toFixed(2) : null,
    category: null,
  };
}

let historyRequest = 0;
async function showHistory(iso) {
  const req = ++historyRequest;
  state.histDate = iso;
  const snapshot = await historySnapshot(iso);
  if (req !== historyRequest) return;  // a newer date was chosen while loading
  state.data = snapshot;
  render();
}

/* ---------- Play ---------- */

const PLAY_TICK_MS = 120;
let playing = false;

function setPlayButton() {
  const b = document.getElementById("play");
  b.textContent = playing ? "⏸" : "▶";
  b.classList.toggle("on", playing);
}

async function playLoop() {
  while (playing) {
    const step = +document.getElementById("speed").value;
    const next = addDays(state.histDate, step);
    if (next > HISTORY_MAX) { stopPlay(); break; }
    const started = performance.now();
    await showHistory(next);
    const wait = PLAY_TICK_MS - (performance.now() - started);
    await new Promise(r => setTimeout(r, Math.max(0, wait)));
  }
}

function startPlay() {
  if (playing) return;
  if (addDays(state.histDate, 1) > HISTORY_MAX) state.histDate = HISTORY_MIN;
  playing = true;
  setPlayButton();
  playLoop();
}

function stopPlay() {
  playing = false;
  setPlayButton();
}

/* ---------- Rendering ---------- */

function renderStatic() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t()[el.dataset.i18n]; });
  document.querySelectorAll("[data-lang]").forEach(b => b.classList.toggle("on", b.dataset.lang === state.lang));
  document.querySelectorAll("[data-layer]").forEach(b => b.classList.toggle("on", b.dataset.layer === state.layer));
  document.querySelectorAll("[data-mode]").forEach(b => b.classList.toggle("on", b.dataset.mode === state.mode));

  const history = state.mode === "history";
  document.getElementById("timeline").hidden = !history;
  document.getElementById("hist-date").value = state.histDate;
  const yearSelect = document.getElementById("year-select");
  if (!yearSelect.options.length) {
    for (let y = +HISTORY_MIN.slice(0, 4); y <= +HISTORY_MAX.slice(0, 4); y++) yearSelect.add(new Option(y, y));
  }
  yearSelect.value = state.histDate.slice(0, 4);
  const events = document.getElementById("events");
  events.innerHTML = "";
  Object.entries(t().events).forEach(([iso, label]) => {
    const b = document.createElement("button");
    b.className = "chip small" + (history && iso === state.histDate ? " on" : "");
    b.textContent = label;
    b.onclick = () => { stopPlay(); showHistory(iso); };
    events.appendChild(b);
  });
}

function markerColor(p) {
  const today = p.days[0];
  if (!today) return "#999";
  if (state.layer === "vibrio") return VIBRIO_COLORS[today.vibrio];
  return MUCILAGE_COLORS[today.mucilage_conditions?.overall] || "#999";
}

function renderMap() {
  if (!map) {
    map = L.map("map", { scrollWheelZoom: false }).setView([40.72, 28.5], 8);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      maxZoom: 12,
    }).addTo(map);
    state.data.points.forEach(p => {
      markers[p.id] = L.circleMarker([p.lat, p.lon], { radius: 11, weight: 3, fillOpacity: 0.9 })
        .addTo(map)
        .bindTooltip(p.name)
        .on("click", () => { state.pointId = p.id; render(); });
    });
  }
  state.data.points.forEach(p => {
    markers[p.id].setStyle({
      fillColor: markerColor(p),
      color: p.id === state.pointId ? "#0b3954" : "#ffffff",
    });
  });

  const legend = document.getElementById("legend");
  const entries = state.layer === "vibrio"
    ? Object.entries(VIBRIO_COLORS).map(([k, c]) => [t().levels[k], c])
    : Object.entries(MUCILAGE_COLORS).map(([k, c]) => [t().overall[k], c]);
  legend.innerHTML = entries.map(([label, c]) => `<span><i style="background:${c}"></i>${label}</span>`).join("");
}

function badge(el, text, color) {
  el.textContent = text;
  el.style.background = color;
}

function renderVibrio(p) {
  const today = p.days[0];
  badge(document.getElementById("vibrio-badge"), t().levels[today.vibrio], VIBRIO_COLORS[today.vibrio]);
  const diff = today.sst - today.sst_normal;
  document.getElementById("sst-line").innerHTML =
    `${t().sea} <b>${today.sst.toFixed(1)} °C</b> · ${t().normal} ${today.sst_normal.toFixed(1)} °C ` +
    `<span class="${diff >= 0 ? "warm" : "cool"}">(${diff >= 0 ? "+" : ""}${diff.toFixed(1)})</span>`;

  renderHeatwave(p);

  document.getElementById("forecast").innerHTML = p.days.slice(0, 7).map(d => {
    const wd = t().weekday[new Date(d.date + "T12:00").getDay()];
    const hot = d.above_p90 ? " hot" : "";
    return `<div class="day${hot}"><span>${wd}</span><i style="background:${VIBRIO_COLORS[d.vibrio]}"></i><b>${d.sst.toFixed(0)}°</b></div>`;
  }).join("");
}

// Marine heatwave: Hobday et al. (2016), >=5 days above the 90th percentile.
function renderHeatwave(p) {
  const el = document.getElementById("mhw");
  const h = p.heatwave;
  el.hidden = !h;
  if (!h) return;
  const cat = h.category ? ` · ${t().mhwCategory[h.category]}` : "";
  el.innerHTML = `<b>🌡️ ${t().mhwTitle}${cat}</b> ` +
    t().mhwBody.replace("{day}", h.day)
      .replace("{above}", h.above_normal_c == null ? "–" : h.above_normal_c.toFixed(1));
}

function factorValue(key, f, chl) {
  const sign = v => (v >= 0 ? "+" : "") + v.toFixed(1) + " °C";
  switch (key) {
    case "warm_week": return f.sst_anomaly_7d_c == null ? "–" : sign(f.sst_anomaly_7d_c);
    case "warm_season": return f.sst_anomaly_90d_c == null ? "–" : sign(f.sst_anomaly_90d_c);
    case "calm_water": return `${f.calm_days_of_7}/7 ${t().days}`;
    case "runoff": return `${f.rain_14d_mm} mm`;
    case "chlorophyll": return chl ? `${chl.ratio}${t().ofNormal}` : "–";
  }
}

function renderMucilage(p) {
  const today = p.days[0];
  const c = today.mucilage_conditions;
  badge(document.getElementById("mucilage-badge"), t().overall[c.overall], MUCILAGE_COLORS[c.overall]);
  document.getElementById("factors").innerHTML = Object.entries(c.factors)
    .filter(([, s]) => s !== null)
    .map(([key, s]) => `
      <li class="${s}">
        <span class="icon">${STATUS_ICON[s]}</span>
        <span class="name">${t().factorNames[key]}</span>
        <span class="val">${factorValue(key, today.mucilage_factors, p.chl)}</span>
        <span class="st">${t().status[s]}</span>
      </li>`).join("");
  document.getElementById("cold-note").hidden = !c.cold_water;
}

// One box per group: Vibrio advice always, mucilage advice when drivers are present.
function renderAdvice(p) {
  const today = p.days[0];
  const vib = adviceLevel(today.vibrio);
  const muc = today.mucilage_conditions.overall;
  document.getElementById("advice").innerHTML = Object.entries(t().profiles).map(([id, label]) => `
    <div class="advice-box">
      <h4>${label}</h4>
      <p><span class="dot" style="background:${VIBRIO_COLORS[today.vibrio]}"></span>${t().vibrioAdvice[id][vib]}</p>
      ${muc !== "low" ? `<p><span class="dot" style="background:${MUCILAGE_COLORS[muc]}"></span><b>${t().mucilageShort}:</b> ${t().mucilageAdvice[id][muc]}</p>` : ""}
    </div>`).join("");
}

// Year chart: SST vs normal, 18 °C Vibrio line, mucilage-driver band, marker on chosen day.
// Redrawn only when the year, point or language changes; otherwise just the marker moves.
const CHART = { W: 800, H: 170, top: 8, bottom: 128, left: 34, right: 792 };
let chartKey = null, chartN = 365;
const chartX = i => CHART.left + (i / (chartN - 1)) * (CHART.right - CHART.left);

function moveChartMarker() {
  const year = state.histDate.slice(0, 4);
  const xs = chartX(dayIndex(state.histDate, year));
  const marker = document.getElementById("chart-marker");
  marker.setAttribute("x1", xs);
  marker.setAttribute("x2", xs);
  const label = document.getElementById("chart-date");
  label.textContent = new Date(state.histDate + "T12:00").toLocaleDateString(locale(), { day: "numeric", month: "short" });
  // Keep the label inside the chart near the right edge.
  const flip = xs > CHART.right - 70;
  label.setAttribute("x", flip ? xs - 6 : xs + 6);
  label.setAttribute("text-anchor", flip ? "end" : "start");
}

async function renderYearChart() {
  const year = state.histDate.slice(0, 4);
  const key = `${year}|${state.pointId}|${state.lang}`;
  if (key === chartKey) { moveChartMarker(); return; }
  const file = await loadYear(year);
  if (state.histDate.slice(0, 4) !== year) return;  // year changed while loading
  const cols = file.points[state.pointId];
  const { H, top, bottom, left, right } = CHART;
  chartN = cols.sst.length;
  const vals = cols.sst.concat(cols.normal).filter(v => v != null);
  const lo = Math.floor(Math.min(...vals, 8)), hi = Math.ceil(Math.max(...vals, 26));
  const y = v => bottom - ((v - lo) / (hi - lo)) * (bottom - top);
  const line = arr => arr.map((v, i) => (v == null ? null : `${chartX(i).toFixed(1)},${y(v).toFixed(1)}`))
    .filter(Boolean).join(" ");

  const grid = [];
  for (let v = Math.ceil(lo / 5) * 5; v <= hi; v += 5) {
    grid.push(`<line x1="${left}" x2="${right}" y1="${y(v)}" y2="${y(v)}" class="grid"/>` +
              `<text x="${left - 6}" y="${y(v) + 4}" class="axis" text-anchor="end">${v}°</text>`);
  }
  const months = [];
  for (let m = 0; m < 12; m++) {
    const i = dayIndex(`${year}-${String(m + 1).padStart(2, "0")}-01`, year);
    if (i >= chartN) break;
    const label = new Date(Date.UTC(year, m, 15)).toLocaleString(locale(), { month: "short" });
    months.push(`<text x="${chartX(i) + 4}" y="${H - 6}" class="axis">${label}</text>`);
  }
  const hotBand = (cols.mhw || []).map((m, i) => (m
    ? `<rect x="${chartX(i)}" y="${top}" width="${(right - left) / chartN + 0.5}" height="${bottom - top}" class="mhw-band"/>`
    : "")).join("");
  const band = cols.o.map((o, i) => (o > 0
    ? `<rect x="${chartX(i)}" y="${bottom + 6}" width="${(right - left) / chartN + 0.5}" height="12" fill="${MUCILAGE_COLORS[OVERALL_LEVELS[o]]}"/>`
    : "")).join("");

  document.getElementById("chart").innerHTML = `
    ${hotBand}
    ${grid.join("")}
    <text x="${left + 8}" y="${top + 18}" class="year-mark">${year} · ${point().name}</text>
    <line x1="${left}" x2="${right}" y1="${y(18)}" y2="${y(18)}" class="vibrio-line"/>
    <polyline points="${line(cols.normal)}" class="normal-line"/>
    <polyline points="${line(cols.sst)}" class="sst-line"/>
    <rect x="${left}" y="${bottom + 6}" width="${right - left}" height="12" class="band-bg"/>
    ${band}
    ${months.join("")}
    <line id="chart-marker" y1="${top}" y2="${bottom + 18}" class="marker"/>
    <text id="chart-date" y="${top + 38}" class="date-mark"></text>`;
  chartKey = key;
  moveChartMarker();

  document.getElementById("chart-legend").innerHTML =
    `<span><i class="sw sst"></i>${t().chartSst}</span>` +
    `<span><i class="sw normal"></i>${t().chartNormal}</span>` +
    `<span><i class="sw vib"></i>${t().chartVibrio}</span>` +
    `<span><i class="sw mhw"></i>${t().chartHeatwave}</span>`;
}

// Drag (mouse, pen or touch) anywhere on the chart to scrub through the year.
function setupChartScrub() {
  const svg = document.getElementById("chart");
  let dragging = false, pendingX = null;
  const seek = clientX => {
    const r = svg.getBoundingClientRect();
    const year = state.histDate.slice(0, 4);
    const frac = ((clientX - r.left) / r.width * CHART.W - CHART.left) / (CHART.right - CHART.left);
    const i = Math.max(0, Math.min(chartN - 1, Math.round(frac * (chartN - 1))));
    const iso = addDays(`${year}-01-01`, i);
    if (iso !== state.histDate && iso >= HISTORY_MIN && iso <= HISTORY_MAX) showHistory(iso);
  };
  svg.addEventListener("pointerdown", e => {
    stopPlay();
    dragging = true;
    svg.setPointerCapture(e.pointerId);
    seek(e.clientX);
  });
  svg.addEventListener("pointermove", e => {
    if (!dragging) return;
    // At most one seek per animation frame keeps dragging smooth.
    if (pendingX === null) requestAnimationFrame(() => { seek(pendingX); pendingX = null; });
    pendingX = e.clientX;
  });
  const end = () => { dragging = false; };
  svg.addEventListener("pointerup", end);
  svg.addEventListener("pointercancel", end);
}

function render() {
  renderStatic();
  renderMap();
  const p = point();
  document.getElementById("place").textContent = "📍 " + p.name;
  const updated = document.getElementById("updated");
  if (state.mode === "live") {
    const when = new Date(state.data.generated_at);
    updated.textContent = `${t().updated}: ${when.toLocaleString(locale(), { dateStyle: "medium", timeStyle: "short" })}`;
  } else {
    const when = new Date(state.histDate + "T12:00");
    updated.textContent = `${t().historical}: ${when.toLocaleDateString(locale(), { dateStyle: "long" })}`;
  }
  if (!p.days.length) return;
  renderVibrio(p);
  renderMucilage(p);
  renderAdvice(p);
  if (state.mode === "history") renderYearChart();
}

/* ---------- Events ---------- */

document.querySelectorAll("[data-lang]").forEach(b => b.onclick = () => {
  state.lang = b.dataset.lang; localSet("lang", state.lang); render();
});
document.querySelectorAll("[data-layer]").forEach(b => b.onclick = () => { state.layer = b.dataset.layer; render(); });
document.querySelectorAll("[data-mode]").forEach(b => b.onclick = () => {
  state.mode = b.dataset.mode;
  stopPlay();
  if (state.mode === "history") showHistory(state.histDate);
  else { state.data = state.live; render(); }
});
setupChartScrub();
document.getElementById("play").onclick = () => (playing ? stopPlay() : startPlay());
document.getElementById("hist-date").onchange = e => {
  stopPlay();
  const iso = e.target.value;
  if (iso >= HISTORY_MIN && iso <= HISTORY_MAX) showHistory(iso);
};

// Changing the year keeps the same day and month (29 Feb -> 28 Feb, capped at the data range).
function goToYear(year) {
  let iso = `${year}${state.histDate.slice(4)}`;
  if (iso.endsWith("02-29") && new Date(`${year}-02-29T12:00:00Z`).getUTCMonth() !== 1) iso = `${year}-02-28`;
  iso = iso < HISTORY_MIN ? HISTORY_MIN : iso > HISTORY_MAX ? HISTORY_MAX : iso;
  showHistory(iso);
}
document.getElementById("year-select").onchange = e => { stopPlay(); goToYear(e.target.value); };
document.getElementById("year-prev").onclick = () => goToYear(+state.histDate.slice(0, 4) - 1);
document.getElementById("year-next").onclick = () => goToYear(+state.histDate.slice(0, 4) + 1);

fetch(DATA_URL, { cache: "no-cache" })  // updated daily, so always check for a newer copy
  .then(r => r.json())
  .then(data => { state.live = state.data = data; render(); })
  .catch(err => {
    document.getElementById("place").textContent = "Could not load data.";
    console.error(err);
  });
