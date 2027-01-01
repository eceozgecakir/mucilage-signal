# Mucilage Signal 🌊

**Sea of Marmara health signals, for sea lovers.**

Warming seas are fuelling marine mucilage ("sea snot") and *Vibrio* bacteria.
Mucilage Signal turns free satellite, ocean and weather data into daily health information
for swimmers, beaches, fishers and seafood lovers around the Sea of Marmara, Türkiye.

🌐 **Live app:** https://eceozgecakir.com/HackTheCure/mucilage-signal/

🎬 **Pitch video (3:25):** https://youtu.be/TnuPzPRB1sg

[![Mucilage Signal pitch video on YouTube](https://img.youtube.com/vi/TnuPzPRB1sg/maxresdefault.jpg)](https://youtu.be/TnuPzPRB1sg)

📚 **Evidence and our data findings:** [docs/RESEARCH.md](docs/RESEARCH.md)

## Screenshots

| Marine heatwave, July 2024 (time machine) | Mucilage crisis, May 2021 (time machine) |
|---|---|
| ![Very high Vibrio risk and a marine heatwave banner at Tekirdağ on 20 July 2024](docs/screenshots/02-heatwave-july-2024.png) | ![Mucilage conditions layer at Gemlik on 10 May 2021](docs/screenshots/03-mucilage-may-2021.png) |
| **Live view, today** | **Advice for every group** |
| ![Live Vibrio map and cards for Kadıköy / Moda](docs/screenshots/01-live-today.png) | ![Full page with advice for swimmers, beaches, fishers and seafood lovers](docs/screenshots/04-full-page-advice.png) |
| **About page: warning rules** | **Mobile** |
| ![Tables of when Vibrio, heatwave and mucilage warnings are given](docs/screenshots/05-about-warning-rules.png) | <img src="docs/screenshots/06-mobile.png" alt="The app on a phone during the July 2024 heatwave" width="260"> |

## Hack The Cure 2026 registration

| | |
|---|---|
| Event | [Hack The Cure 2026](https://hackthecure.world/) |
| Team | **Sea Lovers** |
| Track | Environmental Development |
| Crew | 1 member: Ece Özge Çakır ([@eceozgecakir](https://github.com/eceozgecakir) on GitHub) |
| Hacking period | Dec 27, 2026 to Jan 2, 2027 |
| Submission | Devpost, by Jan 2, 2027, 11:59 PM EST (pitch video + this repository) |
| Live app | https://eceozgecakir.com/HackTheCure/mucilage-signal/ |
| Pitch video | https://youtu.be/TnuPzPRB1sg |
| Status | ✅ Registered |

All code in this repository was written during the hacking period (first commit: Dec 27, 2026).

## 1 · Purpose

### My motivation

The Sea of Marmara is not a faraway sea for me. It lies entirely within my country, Türkiye, and
my school is in Istanbul, on its shores. That is why the problems of this sea worry me
personally: the water is getting warmer, the 2021 mucilage crisis showed how quickly it can
fall ill, and the people who swim in it, fish in it and eat its seafood rarely know when the
risks are rising.

I wanted to turn that worry into something useful. My goal with Mucilage Signal is to give the
people around the Marmara (my classmates, swimmers, fishers, beach staff and families who love
seafood) a simple, free way to see these hidden health risks and know what to do about them.

### What the project does

The Sea of Marmara is warming fast. Our analysis of satellite data shows **+0.54 °C per decade**
since 2000, and the number of days above 24 °C has risen from about 38 to 60 a year. In 2021 the
sea was covered by **mucilage**, and warm water also lets **Vibrio** bacteria grow, which cause
wound infections and illness from raw shellfish.

These health risks build up quietly, long before anyone sees a doctor. Mucilage Signal makes them
**easy to see and easy to avoid**:

- a daily **Vibrio risk** map with a 7-day outlook for 11 points around the Marmara,
- a **mucilage conditions card** that shows which known drivers are present (information, not a forecast),
- **marine heatwave** alerts using the international standard definition,
- simple advice for **swimmers, beaches and municipalities, fishers and seafood lovers**,
- a **time machine** to replay every day since 2000, including the 2021 mucilage crisis
  (drag the year chart or press ▶ to play),
- English and Turkish interface, and an About page (`web/about.html`) with all of the information below.

## 2 · Terminology

| Term | Meaning |
|---|---|
| **Mucilage ("sea snot")** | A slimy, gel-like mass of organic matter released by microscopic algae (phytoplankton), especially when the water is warm, calm and rich in nutrients from wastewater. It covers the surface and seabed, suffocates marine life, clogs fishing nets and can carry bacteria. |
| **Vibrio** | Bacteria that live naturally in warm, slightly salty water. Some species (*V. vulnificus*, *V. parahaemolyticus*) infect open wounds or cause stomach illness from raw or undercooked shellfish. They multiply quickly above 18 °C. |
| **SST (sea surface temperature)** | The temperature of the top layer of the sea, measured from satellites. The main input of the Vibrio risk. |
| **Normal (climatology)** | The average SST for the same day of the year over 2000–2020. |
| **Anomaly** | Measured value minus the normal, in °C. We use the last 7 days ("this week") and the last 90 days ("warm-season build-up"). |
| **Salinity (PSU)** | How salty the water is. The Marmara surface is about 22 PSU, below the 26 PSU limit where Vibrio thrives, so temperature decides the risk. |
| **Chlorophyll (chl-a)** | The green pigment of phytoplankton, measured from satellites by ocean colour. Each month is compared with its 1998–2020 normal: "1.5× normal" means 50% more algae than usual. |
| **Phytoplankton** | Microscopic algae floating in the sea. When they grow too much (a bloom), they can produce mucilage. |
| **Calm water** | Days when the strongest wind stays below 15 km/h. Calm, layered water lets mucilage form and stay. |
| **Run-off** | Rain that washes wastewater, fertilisers and other nutrients from land into the sea. We count the total rain of the last 14 days. |
| **Marine heatwave** | At least 5 days in a row warmer than the 90th percentile of the normal for that day, i.e. the warmest 10% of days in 2000–2020 (Hobday et al. 2016). Categories: moderate, strong, severe, extreme (Hobday et al. 2018). |
| **90th percentile threshold** | The temperature that only 10% of past days (for that time of year) exceeded. The line a marine heatwave must cross. |
| **Mucilage conditions card** | Our checklist of five known mucilage drivers, each *Present*, *Slight* or *Not present*. It informs; it does not predict. |
| **Backtest** | Testing a method on past years. Our 26-year backtest showed that temperature, wind and rain alone cannot predict mucilage outbreaks; the missing piece is wastewater nutrient data. That is why the mucilage card gives information rather than a forecast. |
| **Time machine** | The history mode of the app. It replays any day from 1 Jan 2000 to 30 Jun 2026 with the same rules as the live mode. |

## 3 · Data sources and references

| Data set | Used for | URL |
|---|---|---|
| Copernicus Marine · OSTIA Global SST L4 Reprocessed (`SST_GLO_SST_L4_REP_OBSERVATIONS_010_011`) | Daily sea temperature 2000–2026, normals, heatwave thresholds, time machine | https://data.marine.copernicus.eu/product/SST_GLO_SST_L4_REP_OBSERVATIONS_010_011/description |
| Copernicus Marine · Global Ocean Colour, Plankton L4 Multi-year (`OCEANCOLOUR_GLO_BGC_L4_MY_009_104`) | Monthly satellite chlorophyll and its 1998–2020 normal | https://data.marine.copernicus.eu/product/OCEANCOLOUR_GLO_BGC_L4_MY_009_104/description |
| Open-Meteo Marine Weather API | Live sea temperature, last 3 months and 7-day forecast | https://open-meteo.com/en/docs/marine-weather-api |
| Open-Meteo Weather Forecast API | Live wind, rain and air temperature | https://open-meteo.com/en/docs |
| Open-Meteo Historical Weather API (ECMWF ERA5) | Past wind and rain 2000–2026 for the time machine and backtest | https://open-meteo.com/en/docs/historical-weather-api |
| ECDC Vibrio Map Viewer | Vibrio suitability rule (SST ≥ 18 °C, salinity < 26 PSU) | https://geoportal.ecdc.europa.eu/vibriomapviewer/ |
| OpenStreetMap | Base map tiles | https://www.openstreetmap.org/copyright |

### Academic references

**Mucilage**

- Danovaro R. et al. (2009). Climate change and the potential spreading of marine mucilage and microbial pathogens in the Mediterranean Sea. *PLOS ONE* 4(9), e7006. https://doi.org/10.1371/journal.pone.0007006
- Precali R. et al. (2005). Mucilaginous aggregates in the northern Adriatic in the period 1999–2002: typology and distribution. *Science of the Total Environment* 353(1–3), 10–23. https://doi.org/10.1016/j.scitotenv.2005.09.066
- Savun-Hekimoğlu B. & Gazioğlu C. (2021). Mucilage problem in the semi-enclosed seas: recent outbreak in the Sea of Marmara. *International Journal of Environment and Geoinformatics* 8(4), 402–413. https://doi.org/10.30897/ijegeo.955739
- Bakis E. et al. (2025). A hybrid deep learning framework combining transformer and logistic regression models for automatic marine mucilage detection using Sentinel-1 SAR data. *PLOS ONE* 20, e0330721. https://doi.org/10.1371/journal.pone.0330721

**Health effects in the Sea of Marmara**

- Yibar A. et al. (2025). Integrated assessment of mucilage impact on human health using the One Health approach: prevalence and antimicrobial resistance profiles of Escherichia coli and Clostridium perfringens in the Marmara Sea, Türkiye. *Heliyon* 11, e42103. https://doi.org/10.1016/j.heliyon.2025.e42103
- Üçok D. et al. (2025). Microbial seafood safety assessment following a marine mucilage disaster in the Sea of Marmara. *Environmental Microbiology Reports* 17, e70050. https://doi.org/10.1111/1758-2229.70050
- Yibar A. et al. (2025). Genomic insight into Vibrio isolates from fresh raw mussels and ready-to-eat stuffed mussels. *Pathogens* 14, 52. https://doi.org/10.3390/pathogens14010052

**Vibrio and ocean warming**

- Baker-Austin C. et al. (2013). Emerging Vibrio risk at high latitudes in response to ocean warming. *Nature Climate Change* 3, 73–77. https://doi.org/10.1038/nclimate1628
- Vezzulli L. et al. (2016). Climate influence on Vibrio and associated human diseases during the past half-century in the coastal North Atlantic. *PNAS* 113(34). https://doi.org/10.1073/pnas.1609157113
- Baker-Austin C. et al. (2017). Non-cholera vibrios: the microbial barometer of climate change. *Trends in Microbiology* 25(1), 76–84. https://doi.org/10.1016/j.tim.2016.09.008
- Semenza J. C. et al. (2017). Environmental suitability of Vibrio infections in a warming climate: an early warning system. *Environmental Health Perspectives* 125(10), 107004. https://doi.org/10.1289/EHP2198
- Baker-Austin C. et al. (2018). Vibrio spp. infections. *Nature Reviews Disease Primers* 4, 8. https://doi.org/10.1038/s41572-018-0005-8

**Marine heatwaves**

- Hobday A. J. et al. (2016). A hierarchical approach to defining marine heatwaves. *Progress in Oceanography* 141, 227–238. https://doi.org/10.1016/j.pocean.2015.12.014
- Hobday A. J. et al. (2018). Categorizing and naming marine heatwaves. *Oceanography* 31(2). https://doi.org/10.5670/oceanog.2018.205
- Oliver E. C. J. et al. (2018). Longer and more frequent marine heatwaves over the past century. *Nature Communications* 9, 1324. https://doi.org/10.1038/s41467-018-03732-9
- Garrabou J. et al. (2022). Marine heatwaves drive recurrent mass mortalities in the Mediterranean Sea. *Global Change Biology* 28(19), 5708–5725. https://doi.org/10.1111/gcb.16301

**Data sets**

- Good S. et al. (2020). The current configuration of the OSTIA system for operational production of foundation sea surface temperature and ice concentration analyses. *Remote Sensing* 12(4), 720. https://doi.org/10.3390/rs12040720
- Hersbach H. et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society* 146(730), 1999–2049. https://doi.org/10.1002/qj.3803

Full evidence document with the mucilage and health literature: [docs/RESEARCH.md](docs/RESEARCH.md)

## 4 · When are warnings given?

### Vibrio risk (from sea temperature)

| Sea temperature | Level | What the app says |
|---|---|---|
| < 18 °C | 🟢 Low | Enjoy the sea; cook shellfish as usual. |
| 18–20 °C | 🟡 Moderate | No swimming with open cuts; avoid raw shellfish; gloves for fishers; signs on beaches. |
| 20–24 °C | 🟠 High | Risk groups (open wounds, liver disease, diabetes, weak immunity) stay out of the water; see a doctor if a wound gets red or swollen; beaches put up warnings and brief first-aid staff. |
| ≥ 24 °C | 🔴 Very high | Same advice as High. |

The 18 °C line comes from ECDC; the bands above it are our own, since Vibrio multiplies faster in warmer water.

### Marine heatwave

| Condition | What the app shows |
|---|---|
| SST above the 90th-percentile threshold for ≥ 5 days in a row | 🌡️ Orange heatwave banner on the Vibrio card, with the day count, °C above normal and category |

### Mucilage conditions card (information, not a forecast)

| Driver | Slight (1 point) | Present (2 points) |
|---|---|---|
| Sea warmer than normal (last 7 days) | ≥ +0.5 °C | ≥ +1.0 °C |
| Warm-season build-up (last 90 days) | ≥ +0.5 °C | ≥ +1.0 °C |
| Calm water (days with max wind < 15 km/h, of 7) | ≥ 3 | ≥ 5 |
| Rain run-off (last 14 days) | ≥ 20 mm | ≥ 40 mm |
| Chlorophyll (vs. monthly normal) | ≥ 1.2× | ≥ 1.5× |

| Total points | Card shows | Advice |
|---|---|---|
| 0–2, or cold water (SST < 11 °C) | 🟢 Few drivers | No mucilage advice shown. |
| 3–5 | 🟡 Some drivers | Watch for foam or gel; beaches check the shoreline daily; fishers watch their nets. |
| ≥ 6 | 🔴 Many drivers | Avoid water with visible mucilage; plan clean-up; avoid shellfish from affected areas. |

## Key findings

- Marmara SST warmed by **+0.54 °C per decade** (2000–2025); days ≥ 24 °C rose from 38 to 60 a year.
- **55 marine heatwaves** since 2000; heatwave days per year rose from **6 (2000–2004) to 92 (2021–2025)**.
- Temperature, wind and rain do not predict mucilage on their own (2021 ranked 13th of 27 years
  in our backtest), so mucilage is shown as conditions, not a forecast.

## How it works

| Script | What it does | Output |
|---|---|---|
| `scripts/fetch_risk.py` | Daily: SST, wind and rain for 11 coastal points from Open-Meteo, bias-corrected against OSTIA | `data/risk.json` |
| `scripts/risk_model.py` | Shared formulas: Vibrio bands, mucilage conditions, marine heatwaves | – |
| `scripts/build_history.py` | OSTIA SST 2000–2026, normals, Open-Meteo bias, backtest (needs a free Copernicus account) | `data/sst_history.json`, `sst_climatology.json`, `om_bias.json`, `backtest.json` |
| `scripts/fetch_chl.py` | Monthly satellite chlorophyll and its normal (Copernicus) | `data/chl.json`, `chl_history.json` |
| `scripts/heatwaves.py` | Heatwave thresholds and every event since 2000 | `data/sst_p90.json`, `heatwaves.json` |
| `scripts/build_timeline.py` | One file per year for the time machine | `data/history/<year>.json` |
| `scripts/climate_stats.py`, `evaluate_backtest.py` | Warming trends and backtest ranking | `data/climate_stats.json`, `backtest_summary.json` |

The web app (`web/`) is plain HTML, CSS and JavaScript with Leaflet. It reads the JSON files in `data/`.

## Run locally

```bash
python3 scripts/fetch_risk.py          # refresh today's data (Python 3.9+, no packages needed)
python3 -m http.server 8000            # then open http://localhost:8000/web/
```

Rebuilding the history needs `pip install -r requirements-history.txt` and a free Copernicus Marine account.

## Future work: from the Marmara to every inland sea at risk

Mucilage is not only a Marmara problem. It has been recorded in the Adriatic, Tyrrhenian and
Aegean seas, and warming is spreading Vibrio-friendly water along coasts such as the Baltic
(see [docs/RESEARCH.md](docs/RESEARCH.md)). Enclosed and semi-enclosed seas share the same weak
points: slow water exchange, warming that is faster than the open ocean, and wastewater from
crowded coasts.

Mucilage Signal can grow into a tool for all of these seas, because its building blocks are
already global:

- **Global data:** OSTIA sea temperature, Copernicus ocean colour chlorophyll, Open-Meteo and
  ERA5 weather all cover the whole planet, at no cost.
- **Standard rules:** the ECDC Vibrio rule and the Hobday marine heatwave definition are
  international, so they work the same way on any coast.
- **Simple setup:** a new sea mainly needs its own list of coastal points; the scripts then build
  its normals, heatwave thresholds and time machine automatically.

To make this work, each sea would need a few local adjustments: adding real salinity data where
the water is saltier than the Marmara (the Vibrio rule needs salinity below 26 PSU), checking the
mucilage driver thresholds against that sea's own history, and translating the advice into local
languages. Adding wastewater and nutrient data, the piece our backtest showed is missing, would
make the mucilage card stronger everywhere.

## License

[MIT](LICENSE) © 2026 Ece Özge Çakır. Data belong to their providers (Copernicus Marine Service, Open-Meteo / ECMWF, OpenStreetMap contributors) under their own licences.

> ⚠️ Mucilage Signal is a student project for Hack The Cure 2026. It is not an official health warning. Follow local authorities.
