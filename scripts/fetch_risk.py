"""Fetch Sea of Marmara conditions and compute Mucilage + Vibrio risk.

Writes data/risk.json, which the web app reads.
Standard library only, so it runs on any Python 3.9+ (including GitHub Actions).

Data sources (free, no API key):
  - Open-Meteo Marine API  -> sea surface temperature (SST)
  - Open-Meteo Weather API -> wind, rain, air temperature
"""

import json
import statistics
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

MARINE_URL = "https://marine-api.open-meteo.com/v1/marine"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
TZ = "Europe/Istanbul"
PAST_DAYS = 7
FORECAST_DAYS = 7
BASELINE_YEARS = [2023, 2024, 2025]  # years with SST history in Open-Meteo

# Coastal points around the Sea of Marmara (coordinates sit on water grid cells).
POINTS = [
    {"id": "moda", "name": "Kadıköy / Moda", "lat": 40.97, "lon": 29.02},
    {"id": "tuzla", "name": "Tuzla", "lat": 40.80, "lon": 29.28},
    {"id": "izmit", "name": "İzmit Bay", "lat": 40.72, "lon": 29.50},
    {"id": "yalova", "name": "Yalova", "lat": 40.68, "lon": 29.25},
    {"id": "gemlik", "name": "Gemlik", "lat": 40.42, "lon": 29.08},
    {"id": "mudanya", "name": "Mudanya", "lat": 40.40, "lon": 28.85},
    {"id": "bandirma", "name": "Bandırma", "lat": 40.40, "lon": 27.95},
    {"id": "erdek", "name": "Erdek", "lat": 40.42, "lon": 27.75},
    {"id": "marmara_island", "name": "Marmara Island", "lat": 40.60, "lon": 27.60},
    {"id": "tekirdag", "name": "Tekirdağ", "lat": 40.95, "lon": 27.55},
    {"id": "silivri", "name": "Silivri", "lat": 41.05, "lon": 28.25},
]


def get_json(url, params):
    query = urllib.parse.urlencode(params)
    with urllib.request.urlopen(f"{url}?{query}", timeout=30) as resp:
        return json.load(resp)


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


def fetch_baseline_sst(point, today):
    """Mean SST for the same ±3-day window in previous years (a rough 'normal')."""
    values = []
    for year in BASELINE_YEARS:
        center = today.replace(year=year)
        data = get_json(MARINE_URL, {
            "latitude": point["lat"], "longitude": point["lon"],
            "hourly": "sea_surface_temperature", "timezone": TZ,
            "start_date": (center - timedelta(days=3)).isoformat(),
            "end_date": (center + timedelta(days=3)).isoformat(),
        })
        values += [v for v in data["hourly"]["sea_surface_temperature"] if v is not None]
    return round(statistics.mean(values), 2) if values else None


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


def clip01(x):
    return max(0.0, min(1.0, x))


def vibrio_risk(sst):
    """Vibrio risk from SST.

    ECDC's Vibrio Map Viewer flags water as suitable for Vibrio when
    SST >= 18 °C and salinity < 26 PSU (Baker-Austin et al. 2013; Semenza et al. 2017).
    The Marmara surface layer is brackish (~22 PSU) all year, so SST decides.
    Bands above 18 °C are our own, since risk keeps rising with temperature.
    """
    if sst is None:
        return None
    if sst < 18:
        return "low"
    if sst < 20:
        return "moderate"
    if sst < 24:
        return "high"
    return "very_high"


def mucilage_index(day, sst_by_day, weather_by_day, baseline):
    """Mucilage risk score 0-100 for one day (preliminary weights).

    Factors linked to the 2021 Marmara outbreak:
      - warmer-than-normal sea (SST anomaly)          weight 45
      - calm, stagnant water (low wind, prior 7 days) weight 30
      - nutrient run-off from rain (prior 7 days)     weight 25
    Multiplied by a seasonal factor: mucilage needs water above ~10 °C.
    """
    sst = sst_by_day.get(day)
    if sst is None or baseline is None:
        return None
    d = date.fromisoformat(day)
    window = [(d - timedelta(days=i)).isoformat() for i in range(7)]
    winds = [weather_by_day[w]["wind_max"] for w in window if w in weather_by_day]
    rains = [weather_by_day[w]["rain"] or 0 for w in window if w in weather_by_day]

    anomaly = sst - baseline
    anomaly_score = clip01(anomaly / 2.0)                        # +2 °C -> max
    calm_score = sum(1 for w in winds if w < 15) / len(winds) if winds else 0  # km/h
    rain_score = clip01(sum(rains) / 40.0)                       # 40 mm / week -> max
    season = clip01((sst - 10) / 6.0)                            # 10 °C -> 0, 16 °C -> 1

    raw = 45 * anomaly_score + 30 * calm_score + 25 * rain_score
    return {
        "score": round(raw * season),
        "factors": {
            "sst_anomaly_c": round(anomaly, 2),
            "calm_days_of_7": sum(1 for w in winds if w < 15),
            "rain_7d_mm": round(sum(rains), 1),
            "season_factor": round(season, 2),
        },
    }


def level(score):
    if score is None:
        return None
    if score < 25:
        return "low"
    if score < 50:
        return "moderate"
    if score < 75:
        return "high"
    return "very_high"


def build():
    today = date.today()
    out = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "today": today.isoformat(), "points": []}
    for p in POINTS:
        print(f"Fetching {p['name']}...")
        sst = fetch_sst(p)
        weather = fetch_weather(p)
        baseline = fetch_baseline_sst(p, today)
        days = []
        for day in sorted(sst):
            if day < today.isoformat():
                continue
            m = mucilage_index(day, sst, weather, baseline)
            days.append({
                "date": day,
                "sst": sst[day],
                "wind_max": weather.get(day, {}).get("wind_max"),
                "rain": weather.get(day, {}).get("rain"),
                "air_max": weather.get(day, {}).get("air_max"),
                "vibrio": vibrio_risk(sst[day]),
                "mucilage_score": m["score"] if m else None,
                "mucilage": level(m["score"]) if m else None,
                "mucilage_factors": m["factors"] if m else None,
            })
        out["points"].append({**p, "sst_baseline": baseline, "days": days})

    path = Path(__file__).resolve().parent.parent / "data" / "risk.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"Wrote {path}")
    return out


if __name__ == "__main__":
    result = build()
    for p in result["points"]:
        t = p["days"][0] if p["days"] else {}
        print(f"{p['name']:<16} SST {t.get('sst')}°C (normal {p['sst_baseline']}) "
              f"| mucilage {t.get('mucilage_score')} {t.get('mucilage')} | vibrio {t.get('vibrio')}")
