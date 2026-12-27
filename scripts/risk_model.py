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
