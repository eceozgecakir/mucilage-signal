"""Build the SST history, climatology and multi-year backtest.

Needs a free Copernicus Marine account (run `copernicusmarine login` once).
Requires the packages in requirements-history.txt (copernicusmarine pulls in xarray).

Outputs (data/):
  sst_history.json      daily OSTIA SST per point, 2000 onwards
  sst_climatology.json  normal SST per point and day of year (2000-2020)
  om_bias.json          Open-Meteo minus OSTIA SST per point (for the daily forecast)
  backtest.json         daily Mucilage Risk Index per point, every year
"""

import json
from datetime import date, timedelta
from pathlib import Path

import copernicusmarine
import numpy as np

from fetch_risk import MARINE_URL, POINTS, TZ, daily_mean, get_json
from risk_model import mucilage_index

# OSTIA global L4 reprocessed satellite SST, 0.05°, daily. The regional Black Sea and
# Mediterranean products mask out the Sea of Marmara, so we use the global one.
DATASET_ID = "METOFFICE-GLO-SST-L4-REP-OBS-SST"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
START, END = date(2000, 1, 1), date(2026, 6, 30)
CLIM_YEARS = (2000, 2020)  # "normal" = years before the 2021 crisis
BIAS_START = date(2023, 1, 1)  # Open-Meteo marine SST history starts around 2023
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CACHE_DIR = DATA_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)


def load_point_series(ds, point):
    """Daily SST (°C) for a point: mean of valid sea cells nearby.

    Starts with a ~5 km box and widens it until it contains sea cells.
    """
    for half in (0.05, 0.1, 0.15, 0.2):
        box = ds["analysed_sst"].sel(
            latitude=slice(point["lat"] - half, point["lat"] + half),
            longitude=slice(point["lon"] - half, point["lon"] + half),
        )
        if np.isfinite(box.isel(time=0).values).any():
            series = box.mean(dim=["latitude", "longitude"], skipna=True).load()
            return series.to_series() - 273.15  # Kelvin -> Celsius
    raise ValueError(f"No sea cells near {point['name']}")


def climatology(series):
    """Smoothed day-of-year mean (±7-day window) over CLIM_YEARS."""
    s = series[(series.index.year >= CLIM_YEARS[0]) & (series.index.year <= CLIM_YEARS[1])]
    by_doy = s.groupby(s.index.dayofyear).mean().reindex(range(1, 367)).interpolate()
    padded = np.concatenate([by_doy.values[-7:], by_doy.values, by_doy.values[:7]])
    smooth = np.convolve(padded, np.ones(15) / 15, mode="valid")
    return {doy: round(float(v), 2) for doy, v in zip(range(1, 367), smooth)}


def fetch_archive_weather(point, start, end):
    """Daily ERA5 weather, cached in data/cache/ (26 years is heavy for the free API)."""
    cache = CACHE_DIR / f"weather_{point['id']}_{point['lat']}_{point['lon']}_{start}_{end}.json"
    if cache.exists():
        data = json.loads(cache.read_text())
    else:
        data = get_json(ARCHIVE_URL, {
            "latitude": point["lat"], "longitude": point["lon"],
            "daily": "wind_speed_10m_max,precipitation_sum,temperature_2m_max",
            "timezone": TZ, "start_date": start.isoformat(), "end_date": end.isoformat(),
        })
        cache.write_text(json.dumps(data))
    d = data["daily"]
    return {
        t: {"wind_max": w, "rain": r, "air_max": a}
        for t, w, r, a in zip(d["time"], d["wind_speed_10m_max"],
                              d["precipitation_sum"], d["temperature_2m_max"])
    }


def open_meteo_bias(point, sst_by_day):
    """Mean (Open-Meteo - OSTIA) SST over the overlap, so forecasts match our normals."""
    data = get_json(MARINE_URL, {
        "latitude": point["lat"], "longitude": point["lon"],
        "hourly": "sea_surface_temperature", "timezone": TZ,
        "start_date": BIAS_START.isoformat(), "end_date": END.isoformat(),
    })
    om_by_day = daily_mean(data["hourly"]["time"], data["hourly"]["sea_surface_temperature"])
    diffs = [om - sst_by_day[t] for t, om in om_by_day.items() if t in sst_by_day]
    return round(float(np.mean(diffs)), 2) if diffs else 0.0


def main():
    ds = copernicusmarine.open_dataset(
        dataset_id=DATASET_ID, variables=["analysed_sst"],
        minimum_latitude=40.2, maximum_latitude=41.2,
        minimum_longitude=26.9, maximum_longitude=30.0,
        start_datetime=START.isoformat(), end_datetime=END.isoformat(),
    )

    history = {"start": START.isoformat(), "points": {}}
    clim_out, bias_out = {}, {}
    backtest = {"start": START.isoformat(), "end": END.isoformat(), "points": {}}
    for p in POINTS:
        print(f"Processing {p['name']}...")
        series = load_point_series(ds, p)
        clim = climatology(series)
        sst_by_day = {d.date().isoformat(): round(float(v), 2)
                      for d, v in series.items() if not np.isnan(v)}
        anom_by_day = {k: round(v - clim[date.fromisoformat(k).timetuple().tm_yday], 2)
                       for k, v in sst_by_day.items()}
        weather = fetch_archive_weather(p, START, END)

        scores = []
        d = START
        while d <= END:
            m = mucilage_index(d.isoformat(), sst_by_day, anom_by_day, weather)
            scores.append(m["score"] if m else None)
            d += timedelta(days=1)

        history["points"][p["id"]] = [sst_by_day.get((START + timedelta(days=i)).isoformat())
                                      for i in range((END - START).days + 1)]
        clim_out[p["id"]] = clim
        bias_out[p["id"]] = open_meteo_bias(p, sst_by_day)
        backtest["points"][p["id"]] = scores

    for name, obj in [("sst_history", history), ("sst_climatology", clim_out),
                      ("om_bias", bias_out), ("backtest", backtest)]:
        (DATA_DIR / f"{name}.json").write_text(json.dumps(obj, separators=(",", ":")))
    print("Open-Meteo bias (°C):", bias_out)
    print("Done.")


if __name__ == "__main__":
    main()
