"""Yearly Sea of Marmara warming and Vibrio-season statistics from the OSTIA history.

Reads data/sst_history.json (made by build_history.py), writes data/climate_stats.json:
Marmara-wide annual mean SST and the number of days at Vibrio thresholds per year.
"""

import json
from datetime import date, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
LAST_FULL_YEAR = 2025


def slope(xs, ys):
    """Least-squares trend per unit of x."""
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)


def main():
    history = json.loads((DATA_DIR / "sst_history.json").read_text())
    start = date.fromisoformat(history["start"])
    series = list(history["points"].values())

    years = {}
    for i in range(len(series[0])):
        d = start + timedelta(days=i)
        if d.year > LAST_FULL_YEAR:
            break
        vals = [s[i] for s in series if s[i] is not None]
        if not vals:
            continue
        mean = sum(vals) / len(vals)
        y = years.setdefault(d.year, {"sum": 0.0, "n": 0, "days_18": 0, "days_24": 0})
        y["sum"] += mean
        y["n"] += 1
        y["days_18"] += mean >= 18
        y["days_24"] += mean >= 24

    rows = [{"year": yr, "mean_sst": round(y["sum"] / y["n"], 2),
             "days_18": y["days_18"], "days_24": y["days_24"]} for yr, y in sorted(years.items())]
    xs = [r["year"] for r in rows]
    out = {
        "years": rows,
        "trend_c_per_decade": round(10 * slope(xs, [r["mean_sst"] for r in rows]), 2),
        "days_24_trend_per_decade": round(10 * slope(xs, [r["days_24"] for r in rows]), 1),
    }
    (DATA_DIR / "climate_stats.json").write_text(json.dumps(out, indent=1))
    print(f"Warming: {out['trend_c_per_decade']} °C/decade, "
          f"days >= 24 °C: {out['days_24_trend_per_decade']:+} per decade")


if __name__ == "__main__":
    main()
