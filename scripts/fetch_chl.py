"""Latest monthly satellite chlorophyll per point, compared with its normal.

Chlorophyll shows how much phytoplankton is in the water. It is one of the
Mucilage Conditions Card factors: information, not a forecast (satellite
chlorophyll is unreliable in turbid water and under a mucilage layer).

Needs a Copernicus Marine login. Writes data/chl.json.
"""

import json
from pathlib import Path

import copernicusmarine
import numpy as np

from fetch_risk import POINTS

DATASET_ID = "cmems_obs-oc_glo_bgc-plankton_my_l4-multi-4km_P1M"
CLIM_YEARS = (1998, 2020)
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def point_series(ds, point):
    """Monthly median CHL (mg/m³) of sea cells near a point, widening the box if needed."""
    for half in (0.05, 0.1, 0.15, 0.2):
        box = ds["CHL"].sel(
            latitude=slice(point["lat"] - half, point["lat"] + half),
            longitude=slice(point["lon"] - half, point["lon"] + half),
        )
        series = box.median(dim=["latitude", "longitude"], skipna=True).load().to_series()
        if series.notna().sum() > 100:
            return series.dropna()
    raise ValueError(f"No chlorophyll near {point['name']}")


def main():
    ds = copernicusmarine.open_dataset(
        dataset_id=DATASET_ID, variables=["CHL"],
        minimum_latitude=40.2, maximum_latitude=41.2,
        minimum_longitude=26.9, maximum_longitude=30.0,
    )
    out = {"points": {}}
    history = {}  # {point id: {"YYYY-MM": ratio to normal}} for the timeline
    for p in POINTS:
        s = point_series(ds, p)
        base = s[(s.index.year >= CLIM_YEARS[0]) & (s.index.year <= CLIM_YEARS[1])]
        normal_by_month = base.groupby(base.index.month).median()
        history[p["id"]] = {m.strftime("%Y-%m"): round(float(v / normal_by_month[m.month]), 2)
                            for m, v in s.items()}
        last_month, chl = s.index[-1], float(s.iloc[-1])
        normal = float(normal_by_month[last_month.month])
        out["month"] = last_month.strftime("%Y-%m")
        out["points"][p["id"]] = {
            "chl": round(chl, 2),
            "normal": round(normal, 2),
            "ratio": round(chl / normal, 2),
        }
        print(f"{p['name']:<16} {last_month:%Y-%m}  CHL {chl:.2f} (normal {normal:.2f})")
    (DATA_DIR / "chl.json").write_text(json.dumps(out, indent=2))
    (DATA_DIR / "chl_history.json").write_text(json.dumps(history, separators=(",", ":")))


if __name__ == "__main__":
    main()
