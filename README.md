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
3. Results go to `data/risk.json`, which the web app reads.

## Data sources

- [Open-Meteo Marine API](https://open-meteo.com/en/docs/marine-weather-api): sea surface temperature
- [Open-Meteo Weather API](https://open-meteo.com/en/docs): wind, precipitation, air temperature

## Run locally

```bash
python3 scripts/fetch_risk.py
```

No dependencies needed (Python 3.9+ standard library).

> ⚠️ Risk scores are an experimental, literature-based index, not an official health advisory.
