"""Build per-year timeline files for the web app's history mode.

Uses the outputs of build_history.py (SST history, climatology, weather cache)
and fetch_chl.py (chlorophyll history), and the same formulas as the live app.

Writes data/history/<year>.json in a compact column format:
  {"year": 2021, "start": "2021-01-01", "points": {id: {
      "sst": [...], "normal": [...], "a7": [...], "a90": [...],
      "calm": [...], "rain": [...], "chl": [...],
      "vib": [0-3], "f": ["01202", ...], "o": [0-2], "cold": [0/1]}}}
Factor codes in "f" follow FACTOR_ORDER: 0 off, 1 watch, 2 on, "-" no data.
"""

import json
from datetime import date, timedelta
from pathlib import Path

from build_history import CACHE_DIR, END, START, fetch_archive_weather
from fetch_risk import POINTS
from risk_model import mucilage_conditions, mucilage_index, vibrio_risk

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUT_DIR = DATA_DIR / "history"
FACTOR_ORDER = ["warm_week", "warm_season", "calm_water", "runoff", "chlorophyll"]
STATUS_CODE = {"off": "0", "watch": "1", "on": "2", None: "-"}
VIBRIO_CODE = {"low": 0, "moderate": 1, "high": 2, "very_high": 3}
OVERALL_CODE = {"low": 0, "elevated": 1, "high": 2}


def main():
    OUT_DIR.mkdir(exist_ok=True)
    history = json.loads((DATA_DIR / "sst_history.json").read_text())
    clim_all = json.loads((DATA_DIR / "sst_climatology.json").read_text())
    chl_all = json.loads((DATA_DIR / "chl_history.json").read_text())
    hist_start = date.fromisoformat(history["start"])

    years = {y: {"year": y, "start": f"{y}-01-01", "points": {}}
             for y in range(START.year, END.year + 1)}
    for p in POINTS:
        print(f"Timeline for {p['name']}...")
        values = history["points"][p["id"]]
        sst = {(hist_start + timedelta(days=i)).isoformat(): v
               for i, v in enumerate(values) if v is not None}
        clim = clim_all[p["id"]]
        normal = {d: clim[str(date.fromisoformat(d).timetuple().tm_yday)] for d in sst}
        anom = {d: round(v - normal[d], 2) for d, v in sst.items()}
        weather = fetch_archive_weather(p, START, END)

        d = START
        while d <= END:
            key = d.isoformat()
            cols = years[d.year]["points"].setdefault(p["id"], {
                k: [] for k in ["sst", "normal", "a7", "a90", "calm", "rain", "chl",
                                "vib", "f", "o", "cold"]})
            ratio = chl_all[p["id"]].get(key[:7])
            m = mucilage_index(key, sst, anom, weather)
            if m:
                f = m["factors"]
                c = mucilage_conditions(f, {"ratio": ratio} if ratio is not None else None)
                row = [sst[key], normal[key], f["sst_anomaly_7d_c"], f["sst_anomaly_90d_c"],
                       f["calm_days_of_7"], f["rain_14d_mm"], ratio,
                       VIBRIO_CODE[vibrio_risk(sst[key])],
                       "".join(STATUS_CODE[c["factors"][k]] for k in FACTOR_ORDER),
                       OVERALL_CODE[c["overall"]], int(c["cold_water"])]
            else:
                row = [None] * 11
            for k, v in zip(cols, row):
                cols[k].append(v)
            d += timedelta(days=1)

    for y, obj in years.items():
        (OUT_DIR / f"{y}.json").write_text(json.dumps(obj, separators=(",", ":")))
    print(f"Wrote {len(years)} files to {OUT_DIR}")


if __name__ == "__main__":
    main()
