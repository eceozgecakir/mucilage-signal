"""Fetch Sea of Marmara conditions and compute today's Mucilage + Vibrio risk.

Writes data/risk.json, which the web app reads.
Standard library only, so it runs on any Python 3.9+ (including GitHub Actions).

Data sources (free, no API key):
  - Open-Meteo Marine API  -> sea surface temperature (SST), past 92 days + 7-day forecast
  - Open-Meteo Weather API -> wind, rain, air temperature
SST is shifted by a per-point bias (data/om_bias.json) so it matches the Copernicus
OSTIA normals in data/sst_climatology.json, both made by build_history.py.
Marine heatwave thresholds come from data/sst_p90.json (made by heatwaves.py).
"""

import json
import statistics
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

from risk_model import heatwave_now, mucilage_conditions, mucilage_index, vibrio_risk

MARINE_URL = "https://marine-api.open-meteo.com/v1/marine"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
TZ = "Europe/Istanbul"
PAST_DAYS = 92  # the index looks back 90 days (winter memory)
FORECAST_DAYS = 7
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# Coastal points around the Sea of Marmara (coordinates sit on water grid cells).
POINTS = [
    {"id": "moda", "name": "Kadıköy / Moda", "lat": 40.97, "lon": 29.02},
    {"id": "tuzla", "name": "Tuzla", "lat": 40.80, "lon": 29.28},
    {"id": "izmit", "name": "İzmit Bay", "lat": 40.72, "lon": 29.50},
    {"id": "yalova", "name": "Yalova", "lat": 40.68, "lon": 29.25},
    {"id": "gemlik", "name": "Gemlik", "lat": 40.42, "lon": 29.08},
    {"id": "mudanya", "name": "Mudanya", "lat": 40.40, "lon": 28.85},
    {"id": "bandirma", "name": "Bandırma", "lat": 40.40, "lon": 27.95},
    {"id": "erdek", "name": "Erdek", "lat": 40.48, "lon": 27.70},
    {"id": "marmara_island", "name": "Marmara Island", "lat": 40.60, "lon": 27.60},
    {"id": "tekirdag", "name": "Tekirdağ", "lat": 40.95, "lon": 27.55},
    {"id": "silivri", "name": "Silivri", "lat": 41.05, "lon": 28.25},
]


def get_json(url, params, retries=5):
    """GET JSON, retrying when Open-Meteo rate-limits us (HTTP 429) or the network fails."""
    query = urllib.parse.urlencode(params)
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(f"{url}?{query}", timeout=60) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == retries - 1:
                raise
            print("  rate limited, waiting 65 s...")
            time.sleep(65)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == retries - 1:
                raise
            print(f"  network error ({e}), retrying in 20 s...")
            time.sleep(20)


def daily_mean(times, values):
    """Collapse hourly values into {date: mean}, skipping missing hours."""
    buckets = {}
    for t, v in zip(times, values):
        if v is not None:
            buckets.setdefault(t[:10], []).append(v)
    return {d: round(statistics.mean(vs), 2) for d, vs in buckets.items()}


def fetch_sst(point):
    data = get_json(MARINE_URL, {
        "latitude": point["lat"], "longitude": point["lon"],
        "hourly": "sea_surface_temperature", "timezone": TZ,
        "past_days": PAST_DAYS, "forecast_days": FORECAST_DAYS,
    })
    return daily_mean(data["hourly"]["time"], data["hourly"]["sea_surface_temperature"])


def fetch_weather(point):
    data = get_json(WEATHER_URL, {
        "latitude": point["lat"], "longitude": point["lon"],
        "daily": "wind_speed_10m_max,precipitation_sum,temperature_2m_max",
        "timezone": TZ, "past_days": PAST_DAYS, "forecast_days": FORECAST_DAYS,
    })
    d = data["daily"]
    return {
        t: {"wind_max": w, "rain": r, "air_max": a}
        for t, w, r, a in zip(d["time"], d["wind_speed_10m_max"],
                              d["precipitation_sum"], d["temperature_2m_max"])
    }


def doy(day):
    return str(date.fromisoformat(day).timetuple().tm_yday)


def build():
    clim_all = json.loads((DATA_DIR / "sst_climatology.json").read_text())
    bias_all = json.loads((DATA_DIR / "om_bias.json").read_text())
    p90_all = json.loads((DATA_DIR / "sst_p90.json").read_text())
    chl_path = DATA_DIR / "chl.json"  # monthly, refreshed by fetch_chl.py
    chl_all = json.loads(chl_path.read_text()) if chl_path.exists() else {"points": {}}
    today = date.today().isoformat()
    out = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "today": today, "chl_month": chl_all.get("month"), "points": []}
    for p in POINTS:
        print(f"Fetching {p['name']}...")
        clim, bias = clim_all[p["id"]], bias_all[p["id"]]
        p90 = p90_all[p["id"]]
        sst = {d: round(v - bias, 2) for d, v in fetch_sst(p).items()}
        anom = {d: round(v - clim[doy(d)], 2) for d, v in sst.items()}
        weather = fetch_weather(p)
        chl = chl_all["points"].get(p["id"])

        # Marine heatwave status, from the observed past days only (not the forecast).
        all_days = sorted(sst)
        normal_by_day = {d: clim[doy(d)] for d in all_days}
        thr_by_day = {d: p90[doy(d)] for d in all_days}
        mhw = heatwave_now(today, all_days, sst, normal_by_day, thr_by_day)

        days = []
        for day in sorted(d for d in sst if d >= today):
            m = mucilage_index(day, sst, anom, weather)
            days.append({
                "date": day,
                "sst": sst[day],
                "sst_normal": clim[doy(day)],
                "sst_p90": p90[doy(day)],
                "above_p90": sst[day] > p90[doy(day)],
                "wind_max": weather.get(day, {}).get("wind_max"),
                "rain": weather.get(day, {}).get("rain"),
                "air_max": weather.get(day, {}).get("air_max"),
                "vibrio": vibrio_risk(sst[day]),
                "mucilage_factors": m["factors"] if m else None,
                "mucilage_conditions": mucilage_conditions(m["factors"], chl) if m else None,
            })
        out["points"].append({**p, "chl": chl, "heatwave": mhw, "days": days})

    path = DATA_DIR / "risk.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"Wrote {path}")
    return out


if __name__ == "__main__":
    result = build()
    for p in result["points"]:
        t = p["days"][0] if p["days"] else {}
        c = t.get("mucilage_conditions") or {}
        h = p.get("heatwave")
        mhw = f"| HEATWAVE day {h['day']} ({h['category']})" if h else ""
        print(f"{p['name']:<16} SST {t.get('sst')}°C (normal {t.get('sst_normal')}, "
              f"90th pct {t.get('sst_p90')}) "
              f"| mucilage conditions {c.get('overall')} | vibrio {t.get('vibrio')} {mhw}")
