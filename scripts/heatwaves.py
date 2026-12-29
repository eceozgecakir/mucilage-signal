"""Marine heatwave thresholds and events for the Sea of Marmara.

A marine heatwave is the standard definition from Hobday et al. (2016): at least
5 consecutive days warmer than the 90th percentile of the normal for that day of
year, with events less than 3 days apart counted as one. Categories (moderate /
strong / severe / extreme) follow Hobday et al. (2018).

Reads data/sst_history.json and data/sst_climatology.json (both from build_history.py),
so it needs no Copernicus login and no third-party packages.

Writes:
  data/sst_p90.json     90th-percentile threshold per point and day of year
  data/heatwaves.json   every event per point, plus Marmara-wide yearly totals

Run:  python3 scripts/heatwaves.py
"""

import json
import statistics
from datetime import date, timedelta
from pathlib import Path

from risk_model import find_heatwaves

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CLIM_YEARS = (2000, 2020)  # same "normal" period as build_history.py
POOL_HALF_WINDOW = 5       # pool SST from +/- 5 days (an 11-day window), as Hobday does
SMOOTH_DAYS = 15           # running mean, matching the +/-7 smoothing of the normals
LAST_FULL_YEAR = 2025


def smooth(by_doy):
    """Circular running mean over day of year, so 31 Dec and 1 Jan join up."""
    vals = [by_doy[d] for d in range(1, 367)]
    half = SMOOTH_DAYS // 2
    padded = vals[-half:] + vals + vals[:half]
    return {d: round(statistics.mean(padded[i:i + SMOOTH_DAYS]), 2)
            for i, d in enumerate(range(1, 367))}


def percentile_90(values):
    """90th percentile by linear interpolation (numpy's default method)."""
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    pos = 0.9 * (len(s) - 1)
    low = int(pos)
    high = min(low + 1, len(s) - 1)
    return s[low] + (pos - low) * (s[high] - s[low])


def p90_climatology(dates, sst):
    """90th percentile per day of year, pooled over an 11-day window and smoothed."""
    by_doy = {}
    for d, v in zip(dates, sst):
        if v is None or not CLIM_YEARS[0] <= d.year <= CLIM_YEARS[1]:
            continue
        by_doy.setdefault(d.timetuple().tm_yday, []).append(v)

    pooled = {}
    for doy in range(1, 367):
        values = []
        for off in range(-POOL_HALF_WINDOW, POOL_HALF_WINDOW + 1):
            values += by_doy.get((doy - 1 + off) % 366 + 1, [])
        pooled[doy] = percentile_90(values) if values else None

    # Day 366 only exists in leap years, so fall back to day 365 if it is thin.
    for doy in range(1, 367):
        if pooled[doy] is None:
            pooled[doy] = pooled[365]
    return smooth(pooled)


def main():
    history = json.loads((DATA_DIR / "sst_history.json").read_text())
    clim_all = json.loads((DATA_DIR / "sst_climatology.json").read_text())
    start = date.fromisoformat(history["start"])
    n_days = len(next(iter(history["points"].values())))
    dates = [start + timedelta(days=i) for i in range(n_days)]
    iso = [d.isoformat() for d in dates]

    p90_out, events_out = {}, {}
    for point_id, series in history["points"].items():
        clim = clim_all[point_id]
        p90 = p90_climatology(dates, series)
        normal_by_day = {t: clim[str(d.timetuple().tm_yday)] for t, d in zip(iso, dates)}
        thr_by_day = {t: p90[d.timetuple().tm_yday] for t, d in zip(iso, dates)}
        sst_by_day = {t: v for t, v in zip(iso, series)}

        events = find_heatwaves(iso, sst_by_day, normal_by_day, thr_by_day)
        p90_out[point_id] = {str(k): v for k, v in p90.items()}
        events_out[point_id] = events
        total = sum(e["days"] for e in events)
        print(f"{point_id:<16} {len(events):>3} events, {total:>4} heatwave days, "
              f"longest {max((e['days'] for e in events), default=0)} days")

    # Marmara-wide: the basin mean series, the same way climate_stats.py averages points.
    series_list = list(history["points"].values())
    mean_sst = {}
    for i, t in enumerate(iso):
        vals = [s[i] for s in series_list if s[i] is not None]
        mean_sst[t] = sum(vals) / len(vals) if vals else None
    mean_normal, mean_thr = {}, {}
    for t, d in zip(iso, dates):
        doy = d.timetuple().tm_yday
        mean_normal[t] = statistics.mean(clim_all[p][str(doy)] for p in history["points"])
        mean_thr[t] = statistics.mean(p90_out[p][str(doy)] for p in history["points"])
    basin = find_heatwaves(iso, mean_sst, mean_normal, mean_thr)

    years = {y: {"year": y, "events": 0, "days": 0, "longest": 0}
             for y in range(start.year, LAST_FULL_YEAR + 1)}
    for e in basin:
        y = date.fromisoformat(e["start"]).year
        if y in years:
            years[y]["events"] += 1
            years[y]["days"] += e["days"]
            years[y]["longest"] = max(years[y]["longest"], e["days"])

    out = {
        "definition": ("Hobday et al. (2016): >=5 consecutive days above the 90th percentile "
                       f"of {CLIM_YEARS[0]}-{CLIM_YEARS[1]} normals for that day of year, "
                       "events <3 days apart joined. Categories: Hobday et al. (2018)."),
        "points": events_out,
        "basin": basin,
        "years": [years[y] for y in sorted(years)],
    }
    (DATA_DIR / "sst_p90.json").write_text(json.dumps(p90_out, separators=(",", ":")))
    (DATA_DIR / "heatwaves.json").write_text(json.dumps(out, separators=(",", ":")))

    first5 = [y for y in out["years"] if y["year"] <= 2004]
    last5 = [y for y in out["years"] if y["year"] >= 2021]
    print(f"\nMarmara-wide: {len(basin)} heatwaves, "
          f"{sum(y['days'] for y in out['years'])} heatwave days 2000-{LAST_FULL_YEAR}")
    print(f"  heatwave days per year 2000-2004: {sum(y['days'] for y in first5) / 5:.0f}")
    print(f"  heatwave days per year 2021-{LAST_FULL_YEAR}: "
          f"{sum(y['days'] for y in last5) / len(last5):.0f}")
    longest = max(basin, key=lambda e: e["days"])
    print(f"  longest: {longest['days']} days from {longest['start']} "
          f"(peak +{longest['peak_c']} °C, {longest['category']})")


if __name__ == "__main__":
    main()
