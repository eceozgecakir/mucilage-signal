# Mucilage Signal 🌊

**An early-warning system for sea lovers on the Sea of Marmara.**

Warming seas are fuelling marine mucilage ("sea snot") outbreaks and *Vibrio* bacteria.
Mucilage Signal turns free ocean and weather data into daily, personal health warnings
for swimmers, beaches, fishers and seafood consumers around the Sea of Marmara, Türkiye.

Built for [Hack The Cure 2026](https://hackthecure.world/), Environmental Development track.

📚 **Evidence and our data findings:** [docs/RESEARCH.md](docs/RESEARCH.md)

## How it works

1. `scripts/fetch_risk.py` pulls sea surface temperature, wind and rain for 11 coastal points.
2. It computes two risk scores per day:
   - **Mucilage Risk Index (0-100)**: SST anomaly vs. normal, calm-water days, rain run-off, season factor
   - **Vibrio risk**: based on SST in Marmara's brackish surface water
   - **Marine heatwave status**: the standard Hobday et al. (2016) definition — 5+ days above
     the 90th percentile of the normal for that day of year
3. Results go to `data/risk.json`, which the web app reads.

`scripts/heatwaves.py` builds the heatwave thresholds and the full 2000-2025 event list from the
stored SST history. It needs no Copernicus login and no third-party packages:

```bash
python3 scripts/heatwaves.py   # -> data/sst_p90.json, data/heatwaves.json
```

Marmara-wide it finds 55 marine heatwaves since 2000, and heatwave days per year rising from
**6 (2000-2004) to 92 (2021-2025)**. See [docs/RESEARCH.md](docs/RESEARCH.md).

## Data sources

- [Open-Meteo Marine API](https://open-meteo.com/en/docs/marine-weather-api): sea surface temperature
- [Open-Meteo Weather API](https://open-meteo.com/en/docs): wind, precipitation, air temperature

## Run locally

```bash
python3 scripts/fetch_risk.py
```

No dependencies needed (Python 3.9+ standard library).

> ⚠️ Risk scores are an experimental, literature-based index, not an official health advisory.
