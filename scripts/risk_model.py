"""Risk formulas shared by the daily forecast and the historical replay.

All inputs are plain dicts keyed by ISO date ("2021-05-01"):
  sst_by_day      sea surface temperature, °C
  anom_by_day     SST minus the 2000-2020 normal for that day of year, °C
  weather_by_day  {"wind_max": km/h, "rain": mm, "air_max": °C}
"""

from datetime import date, timedelta

# Weights were set from the mucilage literature before testing on past years
# (see README "Mucilage Risk Index"), not fitted to the 2021 event.
WEIGHTS = {
    "winter_memory": 35,   # warm previous 90 days: no winter mixing, organic matter builds up
    "warm_now": 20,        # sea warmer than normal over the last 7 days
    "calm": 25,            # weak wind: stagnant, layered water, mucilage does not disperse
    "runoff": 20,          # rain washes wastewater and nutrients into the sea
}
CALM_WIND_KMH = 15


def clip01(x):
    return max(0.0, min(1.0, x))


def window(day, n):
    """The n ISO dates ending at (and including) day."""
    d = date.fromisoformat(day)
    return [(d - timedelta(days=i)).isoformat() for i in range(n)]


def mean_of(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def mucilage_index(day, sst_by_day, anom_by_day, weather_by_day):
    """Mucilage Risk Index 0-100 for one day, plus the factors behind it."""
    sst = sst_by_day.get(day)
    if sst is None:
        return None
    anom_90 = mean_of(anom_by_day.get(d) for d in window(day, 90))
    anom_7 = mean_of(anom_by_day.get(d) for d in window(day, 7))
    winds = [weather_by_day[d]["wind_max"] for d in window(day, 7)
             if weather_by_day.get(d, {}).get("wind_max") is not None]
    rain_14 = sum(weather_by_day[d]["rain"] or 0 for d in window(day, 14) if d in weather_by_day)
    calm_days = sum(1 for w in winds if w < CALM_WIND_KMH)

    scores = {
        "winter_memory": clip01((anom_90 or 0) / 1.5),   # +1.5 °C over 90 days -> max
        "warm_now": clip01((anom_7 or 0) / 2.0),         # +2 °C this week -> max
        "calm": calm_days / len(winds) if winds else 0,
        "runoff": clip01(rain_14 / 60.0),                # 60 mm in 14 days -> max
    }
    # Mucilage-forming algae need water above ~8 °C; full effect from 14 °C.
    season = clip01((sst - 8) / 6.0)
    raw = sum(WEIGHTS[k] * scores[k] for k in WEIGHTS)
    return {
        "score": round(raw * season),
        "factors": {
            "sst_anomaly_90d_c": round(anom_90, 2) if anom_90 is not None else None,
            "sst_anomaly_7d_c": round(anom_7, 2) if anom_7 is not None else None,
            "calm_days_of_7": calm_days,
            "rain_14d_mm": round(rain_14, 1),
            "season_factor": round(season, 2),
        },
    }


def mucilage_conditions(factors, chl=None):
    """Mucilage Conditions Card: which known drivers are present right now.

    Information, not a forecast: our 2000-2026 backtest showed these drivers do not
    predict outbreaks on their own (the missing driver is wastewater nutrient load).
    Each factor is "on" (favours mucilage), "watch" (slightly) or "off".
    """
    def status(value, watch, on):
        if value is None:
            return None
        return "on" if value >= on else "watch" if value >= watch else "off"

    cards = {
        "warm_week": status(factors["sst_anomaly_7d_c"], 0.5, 1.0),
        "warm_season": status(factors["sst_anomaly_90d_c"], 0.5, 1.0),
        "calm_water": status(factors["calm_days_of_7"], 3, 5),
        "runoff": status(factors["rain_14d_mm"], 20, 40),
        "chlorophyll": status(chl["ratio"], 1.2, 1.5) if chl else None,
    }
    known = [v for v in cards.values() if v is not None]
    points = sum(2 if v == "on" else 1 if v == "watch" else 0 for v in known)
    # Cold water slows the algae behind mucilage, whatever the other factors say.
    cold = factors["season_factor"] < 0.5
    overall = "low" if cold or points <= 2 else "elevated" if points <= 5 else "high"
    return {"factors": cards, "overall": overall, "cold_water": cold}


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


# --- Marine heatwaves -------------------------------------------------------
# Hobday et al. (2016): a marine heatwave is at least 5 consecutive days warmer
# than the 90th percentile of the normal for that day of year. Two events less
# than 3 days apart count as one. Categories follow Hobday et al. (2018):
# how many times the (90th percentile - normal) gap the day exceeds.
MHW_MIN_DAYS = 5
MHW_MAX_GAP = 2
MHW_CATEGORIES = {1: "moderate", 2: "strong", 3: "severe", 4: "extreme"}


def mhw_category(sst, normal, threshold):
    """Category 1-4 for one day, or None if it is not above the threshold."""
    gap = threshold - normal
    if sst is None or gap <= 0 or sst <= threshold:
        return None
    return min(4, int((sst - normal) / gap))


def find_heatwaves(days, sst_by_day, normal_by_day, threshold_by_day):
    """Every marine heatwave over `days` (ISO dates, in order, no gaps).

    Returns a list of events, oldest first:
      {"start", "end", "days", "peak_date", "peak_c", "mean_c", "category"}
    where peak_c / mean_c are °C above the normal, not absolute temperatures.
    """
    hot = [d for d in days
           if sst_by_day.get(d) is not None and threshold_by_day.get(d) is not None
           and sst_by_day[d] > threshold_by_day[d]]
    hot = set(hot)

    runs, run = [], []
    for d in days:
        if d in hot:
            run.append(d)
        else:
            if len(run) >= MHW_MIN_DAYS:
                runs.append(run)
            run = []
    if len(run) >= MHW_MIN_DAYS:
        runs.append(run)

    merged = []
    for run in runs:
        if merged and (date.fromisoformat(run[0])
                       - date.fromisoformat(merged[-1][-1])).days - 1 <= MHW_MAX_GAP:
            gap = window_between(merged[-1][-1], run[0])
            merged[-1] = merged[-1] + gap + run
        else:
            merged.append(list(run))

    events = []
    for run in merged:
        anoms = {d: sst_by_day[d] - normal_by_day[d] for d in run
                 if sst_by_day.get(d) is not None and normal_by_day.get(d) is not None}
        if not anoms:
            continue
        peak_date = max(anoms, key=anoms.get)
        cats = [mhw_category(sst_by_day[d], normal_by_day[d], threshold_by_day[d])
                for d in run if d in anoms and threshold_by_day.get(d) is not None]
        cats = [c for c in cats if c]
        events.append({
            "start": run[0],
            "end": run[-1],
            "days": len(run),
            "peak_date": peak_date,
            "peak_c": round(anoms[peak_date], 2),
            "mean_c": round(sum(anoms.values()) / len(anoms), 2),
            "category": MHW_CATEGORIES[max(cats)] if cats else None,
        })
    return events


def window_between(day_a, day_b):
    """The ISO dates strictly between two days (the <=2 day gap inside an event)."""
    a, b = date.fromisoformat(day_a), date.fromisoformat(day_b)
    return [(a + timedelta(days=i)).isoformat() for i in range(1, (b - a).days)]


def heatwave_now(today, days, sst_by_day, normal_by_day, threshold_by_day):
    """Is a marine heatwave running on `today`? None if not.

    Marine heatwaves raise Vibrio risk beyond the SST bands: the 2014 Nordic
    heatwave produced 89 infections, and 2018 lifted northern Europe from a
    median of 126 non-travel cases to 445 (see docs/RESEARCH.md).
    """
    past = [d for d in days if d <= today]
    for event in reversed(find_heatwaves(past, sst_by_day, normal_by_day, threshold_by_day)):
        # An event is "running" if it reaches today, or stopped within the joinable gap.
        if (date.fromisoformat(today) - date.fromisoformat(event["end"])).days <= MHW_MAX_GAP:
            return {
                "start": event["start"],
                "day": (date.fromisoformat(today) - date.fromisoformat(event["start"])).days + 1,
                "above_normal_c": (round(sst_by_day[today] - normal_by_day[today], 2)
                                   if sst_by_day.get(today) is not None else None),
                "above_threshold_c": (round(sst_by_day[today] - threshold_by_day[today], 2)
                                      if sst_by_day.get(today) is not None
                                      and threshold_by_day.get(today) is not None else None),
                "category": event["category"],
            }
        return None
    return None
