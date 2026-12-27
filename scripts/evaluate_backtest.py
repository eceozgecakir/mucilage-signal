"""Summarise the backtest: does the index single out known mucilage years?

Known major Sea of Marmara outbreaks: autumn 2007 - early 2008, and spring 2021.
Reads data/backtest.json, writes data/backtest_summary.json for the web chart.
"""

import json
from datetime import date, timedelta
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ROLL = 15  # days


def main():
    bt = json.loads((DATA_DIR / "backtest.json").read_text())
    start = date.fromisoformat(bt["start"])
    series = list(bt["points"].values())
    n = len(series[0])

    # Marmara-wide daily mean, then a 15-day rolling mean to smooth out single days.
    daily = []
    for i in range(n):
        vals = [s[i] for s in series if s[i] is not None]
        daily.append(sum(vals) / len(vals) if vals else None)
    rolling = []
    for i in range(n):
        win = [v for v in daily[max(0, i - ROLL + 1):i + 1] if v is not None]
        rolling.append(round(sum(win) / len(win), 1) if win else None)

    years = {}
    for i, v in enumerate(rolling):
        if v is None:
            continue
        d = start + timedelta(days=i)
        y = years.setdefault(d.year, {"peak": -1, "peak_date": None, "days_over_40": 0})
        if v > y["peak"]:
            y["peak"], y["peak_date"] = v, d.isoformat()
        if v >= 40:
            y["days_over_40"] += 1

    ranked = sorted(years.items(), key=lambda kv: kv[1]["peak"], reverse=True)
    print("rank year  peak  peak_date   days>=40")
    for rank, (yr, y) in enumerate(ranked, 1):
        mark = "  <== known outbreak" if yr in (2007, 2008, 2021) else ""
        print(f"{rank:>3}  {yr}  {y['peak']:5.1f}  {y['peak_date']}  {y['days_over_40']:>4}{mark}")

    weekly = [{"date": (start + timedelta(days=i)).isoformat(), "score": rolling[i]}
              for i in range(0, n, 7)]
    (DATA_DIR / "backtest_summary.json").write_text(json.dumps(
        {"years": years, "weekly_marmara_mean": weekly}, separators=(",", ":")))


if __name__ == "__main__":
    main()
