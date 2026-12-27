"""Build historical SST climatology and the 2021 mucilage-crisis replay.

Needs a free Copernicus Marine account (run `copernicusmarine login` once).
Requires the packages in requirements-history.txt (copernicusmarine pulls in xarray).

Outputs:
  data/sst_climatology.json  normal SST per point and day of year (2008-2020)
  data/replay_2021.json      daily Mucilage/Vibrio risk, Jan-Jul 2021
"""

import json
from datetime import date, timedelta
from pathlib import Path

import copernicusmarine
import numpy as np

from fetch_risk import POINTS, get_json, level, mucilage_index, vibrio_risk

# OSTIA global L4 reprocessed satellite SST, 0.05°, daily. The regional Black Sea and
# Mediterranean products mask out the Sea of Marmara, so we use the global one.
DATASET_ID = "METOFFICE-GLO-SST-L4-REP-OBS-SST"
ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
CLIM_YEARS = (2008, 2020)  # "normal" = years before the 2021 crisis
REPLAY_START, REPLAY_END = date(2021, 1, 1), date(2021, 7, 31)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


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
    data = get_json(ARCHIVE_URL, {
        "latitude": point["lat"], "longitude": point["lon"],
        "daily": "wind_speed_10m_max,precipitation_sum,temperature_2m_max",
        "timezone": "Europe/Istanbul",
        "start_date": start.isoformat(), "end_date": end.isoformat(),
    })
    d = data["daily"]
    return {
        t: {"wind_max": w, "rain": r, "air_max": a}
        for t, w, r, a in zip(d["time"], d["wind_speed_10m_max"],
                              d["precipitation_sum"], d["temperature_2m_max"])
    }


def main():
    ds = copernicusmarine.open_dataset(
        dataset_id=DATASET_ID,
        variables=["analysed_sst"],
        minimum_latitude=40.2, maximum_latitude=41.2,
        minimum_longitude=26.9, maximum_longitude=30.0,
        start_datetime=f"{CLIM_YEARS[0]}-01-01",
        end_datetime=REPLAY_END.isoformat(),
    )

    clim_out, replay_out = {}, {"start": REPLAY_START.isoformat(),
                                "end": REPLAY_END.isoformat(), "points": []}
    for p in POINTS:
        print(f"Processing {p['name']}...")
        series = load_point_series(ds, p)
        clim = climatology(series)
        clim_out[p["id"]] = clim

        weather = fetch_archive_weather(p, REPLAY_START - timedelta(days=7), REPLAY_END)
        sst_by_day = {d.date().isoformat(): round(float(v), 2)
                      for d, v in series.items() if not np.isnan(v)}
        days = []
        d = REPLAY_START
        while d <= REPLAY_END:
            key = d.isoformat()
            normal = clim[d.timetuple().tm_yday]
            m = mucilage_index(key, sst_by_day, weather, normal)
            days.append({
                "date": key,
                "sst": sst_by_day.get(key),
                "sst_normal": normal,
                "mucilage_score": m["score"] if m else None,
                "mucilage": level(m["score"]) if m else None,
                "mucilage_factors": m["factors"] if m else None,
                "vibrio": vibrio_risk(sst_by_day.get(key)),
            })
            d += timedelta(days=1)
        replay_out["points"].append({**p, "days": days})

    (DATA_DIR / "sst_climatology.json").write_text(json.dumps(clim_out))
    (DATA_DIR / "replay_2021.json").write_text(json.dumps(replay_out, ensure_ascii=False))
    print("Wrote sst_climatology.json and replay_2021.json")


if __name__ == "__main__":
    main()
