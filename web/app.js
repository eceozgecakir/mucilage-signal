// Mucilage Signal web app: reads data/risk.json and renders map + cards.
const DATA_URL = "../data/risk.json";
const VIBRIO_COLORS = { low: "#2a9d8f", moderate: "#e9c46a", high: "#f4a261", very_high: "#e76f51" };
const MUCILAGE_COLORS = { low: "#2a9d8f", elevated: "#e9c46a", high: "#e76f51" };
const STATUS_ICON = { on: "●", watch: "◐", off: "○" };

const state = {
  lang: localGet("lang") || (navigator.language.startsWith("tr") ? "tr" : "en"),
  profile: localGet("profile") || "swimmer",
  layer: "vibrio",
  pointId: "moda",
  data: null,
};
let map, markers = {};

function localGet(k) { try { return localStorage.getItem(k); } catch { return null; } }
function localSet(k, v) { try { localStorage.setItem(k, v); } catch { /* private mode */ } }
const t = () => I18N[state.lang];
const point = () => state.data.points.find(p => p.id === state.pointId);
// "very_high" uses the "high" advice text.
const adviceLevel = lvl => (lvl === "very_high" ? "high" : lvl);

function renderStatic() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach(el => { el.textContent = t()[el.dataset.i18n]; });
  document.querySelectorAll("[data-lang]").forEach(b => b.classList.toggle("on", b.dataset.lang === state.lang));
  document.querySelectorAll("[data-layer]").forEach(b => b.classList.toggle("on", b.dataset.layer === state.layer));

  const chips = document.getElementById("profiles");
  chips.innerHTML = "";
  Object.entries(t().profiles).forEach(([id, label]) => {
    const b = document.createElement("button");
    b.className = "chip" + (id === state.profile ? " on" : "");
    b.textContent = label;
    b.onclick = () => { state.profile = id; localSet("profile", id); render(); };
    chips.appendChild(b);
  });
}

function markerColor(p) {
  const today = p.days[0];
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
        .on("click", () => { state.pointId = p.id; render(); });
    });
  }
  state.data.points.forEach(p => {
    markers[p.id].setStyle({
      fillColor: markerColor(p),
      color: p.id === state.pointId ? "#0b3954" : "#ffffff",
    }).bindTooltip(p.name);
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
  document.getElementById("vibrio-advice").textContent =
    t().vibrioAdvice[state.profile][adviceLevel(today.vibrio)];

  document.getElementById("forecast").innerHTML = p.days.slice(0, 7).map(d => {
    const wd = t().weekday[new Date(d.date + "T12:00").getDay()];
    return `<div class="day"><span>${wd}</span><i style="background:${VIBRIO_COLORS[d.vibrio]}"></i><b>${d.sst.toFixed(0)}°</b></div>`;
  }).join("");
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
  document.getElementById("mucilage-advice").textContent = t().mucilageAdvice[state.profile][c.overall];
}

function render() {
  renderStatic();
  renderMap();
  const p = point();
  document.getElementById("place").textContent = "📍 " + p.name;
  const when = new Date(state.data.generated_at);
  document.getElementById("updated").textContent =
    `${t().updated}: ${when.toLocaleString(state.lang === "tr" ? "tr-TR" : "en-GB", { dateStyle: "medium", timeStyle: "short" })}`;
  renderVibrio(p);
  renderMucilage(p);
}

document.querySelectorAll("[data-lang]").forEach(b => b.onclick = () => {
  state.lang = b.dataset.lang; localSet("lang", state.lang); render();
});
document.querySelectorAll("[data-layer]").forEach(b => b.onclick = () => { state.layer = b.dataset.layer; render(); });

fetch(DATA_URL)
  .then(r => r.json())
  .then(data => { state.data = data; render(); })
  .catch(err => {
    document.getElementById("place").textContent = "Could not load data.";
    console.error(err);
  });
