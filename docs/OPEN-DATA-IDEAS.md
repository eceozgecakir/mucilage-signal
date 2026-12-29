# Literature scan + open-data ideas

Notes from a literature scan (December 2026) on what drives mucilage and *Vibrio*,
which open datasets exist for each driver, and four candidate features for Mucilage Signal.
Written against the current code in `scripts/` and `docs/RESEARCH.md`.

---

## 1. What the literature says actually drives mucilage

Ranked by how consistently studies name the factor:

| Driver | Evidence | In our model? |
|---|---|---|
| **Excess nutrients (N, P) from domestic/industrial/agricultural wastewater** | Named as *the* driver in nearly every Marmara paper. The 2025 Biogeosciences sediment study treats eutrophication and deoxygenation as one problem with a single cause: too much nutrient input ([bg-22-4953-2025](https://bg.copernicus.org/articles/22/4953/2025/)). The 2024-event paper says inputs exceed the sea's natural capacity ([TRJMMS](https://dergipark.org.tr/en/pub/trjmms/article/1838428)). | ❌ no (our known gap) |
| **Stratification / the two-layer structure and weak vertical mixing** | Blocked two-layer flow in the Istanbul Strait enriched the upper layer with nutrients from the lower layer (Dec 2021, Mar 2022) ([TRJFAS](https://www.trjfas.org/uploads/pdf_15080.pdf)). Stratification "sets the stage". | ⚠️ only indirectly (calm wind) |
| **Warm water / SST anomaly, marine heatwaves** | Danovaro et al. 2009 outbreak-frequency correlation; warming speeds plankton production and lowers oxygen. | ✅ yes |
| **Calm, stagnant water (weak wind)** | 2021 meteorological analyses; the 2024 paper repeats "stagnant water". | ✅ yes |
| **Deoxygenation of the bottom layer** | Sediment release of nutrients under low oxygen changes the N:P ratio of water mixing back up — a feedback loop ([bg-22-4953-2025](https://bg.copernicus.org/articles/22/4953/2025/)). | ❌ no |
| **Microbial community composition (EPS-producing vs. EPS-degrading taxa)** | New: nutrients + stratification set the stage, but *which microbes dominate* shapes whether mucilage persists ([ScienceDirect 2025](https://www.sciencedirect.com/science/article/abs/pii/S2352485525006103)). | ❌ no (and no open data) |
| **Rain run-off** | Plausible as a nutrient pathway, but not a headline driver in the papers. | ✅ yes (weight 20) |

**What this means for `docs/RESEARCH.md` §3.** Our backtest conclusion ("temperature and weather alone
do not explain mucilage") is *confirmed by the literature*, and that is a strength, not a weakness.
But our index currently gives 20 points to rain run-off, a weak driver, and 0 to nutrients and
stratification, the two strongest. Section 3 is honest about this; the model could be too.

## 2. What the literature says drives *Vibrio*

- **Temperature and salinity dominate.** Consistently the two strongest predictors of total *Vibrio*
  counts, including in a 2025 machine-learning study of vibriosis cases
  ([AEM 2025](https://doi.org/10.1128/aem.00716-25),
  [Warming Trend review](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4383571/)).
  Our SST-only model is defensible *because* Marmara salinity is near-constant — worth stating
  as a deliberate modelling choice, not a limitation.
- **Chlorophyll-a is a real secondary predictor**, and stronger than oxygen, nutrients, pH or
  turbidity, which explain little and inconsistent variance
  ([organic-carbon review](http://academics.casad.cas.cn/xshd/yqhhy/2017n/hycg/202101/t20210120_5019335.html)).
  In Chesapeake Bay, temperature + salinity + total chlorophyll-a together were strong predictors.
- **Plankton as a host.** *Vibrio* attach to the chitin of copepods and other zooplankton, so a
  bloom is followed by a *Vibrio* rise ([ASM review](https://journals.asm.org/doi/10.1128/microbiolspec.ve-0003-2014)).
  In the Baltic/Skagerrak the strongest biotic correlate was **dinoflagellates** (R = 0.68),
  not copepods ([PMC1563599](https://pmc.ncbi.nlm.nih.gov/articles/PMC1563599/)).
  → This is the mechanistic bridge between mucilage and *Vibrio*: mucilage is made of
  phytoplankton exudate, it is organic carbon, and *Vibrio* eat organic carbon. We assert the link
  in §2 of RESEARCH.md from Turkish seafood studies; this gives it a mechanism.
- **Heatwaves, not just warm means, cause case spikes** (2014 Nordic, 2018 northern Europe) —
  already in RESEARCH.md, and see feature D below.

## 3. The thing the project is currently missing: mucilage is happening *now*, under water

This is the most important finding of the scan.

- Mucilage reappeared in the Sea of Marmara around **11 November 2026** and was still present on
  **26 December 2026** — but **it has not reached the surface**. Divers and researchers report it
  at **3–25 m depth**, densest around 12–27 m, covering the seabed, *Pinna* and corals, from the
  Dardanelles to Tekirdağ and from the Gulf of Erdek to the Princes' Islands
  ([Medyascope](https://medyascope.tv/2026/02/03/marmara-denizinde-musilaj-tehdidi-suruyor/),
  [Evrensel](https://www.evrensel.net/haber/6015842/marmara-da-musilaj-suyun-altinda-etkisini-surduruyor)).
- Gebze Technical University mapped ~**4.7 km²** affected on a **Sentinel-2 image of 22 Nov 2026**.
- METU's *Deniz Kâşifi* glider spent 30 days in the water in 2025, 807 dives over a 600 km route,
  and found mucilage persisting at depth while the surface looked clean
  ([T24](https://t24.com.tr/yasam/deniz-kasifi-gliderin-kesif-verileri-aciklandi-marmara-da-musilaj-tehdidi-suruyor,1296374)).
- A separate paper documents a **new 2024 event**, first seen in the Gulf of Erdek on
  **23 October 2024** ([TRJMMS](https://dergipark.org.tr/en/pub/trjmms/article/1838428)).

**Why it matters for us:** our backtest treats 2007 and 2021 as the only outbreak years. There are
at least **four** (2007–08, 2021, 2024, 2026), and the recent ones are autumn/winter, subsurface
events — the opposite of the warm, calm, late-spring pattern our index is built around. And our
whole UI speaks to surface swimmers, while the current event is invisible from the surface.

---

## 4. Open datasets worth adding

| Dataset | What it gives | Access | Effort |
|---|---|---|---|
| **Sentinel-2 L2A** via [Copernicus Data Space Ecosystem](https://dataspace.copernicus.eu/) | 10 m optical imagery, ~5-day revisit, 2015→now. Mucilage is detectable with the **AMEI** index (bands B3, B4, B8, B12, Jenks thresholding; [Çölkesen et al. 2023](https://doi.org/10.1080/01431161.2022.2158049)) or **AFAI/FAI** | Free account, `openEO` or Sentinel Hub Python API | Medium |
| **EMODnet Chemistry — Black Sea eutrophication aggregate** (explicitly covers *Black Sea, Sea of Marmara and Sea of Azov*, 1935–2023) | In-situ **nitrate, phosphate, total nitrogen, chlorophyll-a** profiles at real Marmara stations | [Direct zip](https://nodc.ogs.it/repository/aggregated-datasets/eutrophication/) or [ERDDAP](https://erddap.emodnet-chemistry.eu/erddap/index.html), CC-BY 4.0 | Medium |
| **TÜİK municipal wastewater statistics** | Annual wastewater volume and treatment level per province — a proxy for the nutrient load we are missing | tuik.gov.tr, Excel | Low |
| **Copernicus Marine `OCEANCOLOUR_MED_BGC_HR_L4_NRT_009_211`** | 300 m high-resolution coastal chlorophyll (vs. the 4 km product we use now) | `copernicusmarine` (already a dependency) | Low |
| **Copernicus Marine SST (OSTIA)** — already in use | Nothing new needed for feature D | — | — |
| ~~Black Sea BGC reanalysis~~ `BLKSEA_MULTIYEAR_BGC_007_005` | nitrate/phosphate/oxygen, but its domain starts at **40.5° N / 27.25° E** — most of the Marmara falls outside. Likely unusable; verify the sea mask before spending time on it | — | — |

---

## 5. Four candidate features, ranked by (value ÷ effort)

### D. Marine heatwave detector — ✅ **built**, see `scripts/heatwaves.py` and RESEARCH.md §3
Use the standard **Hobday et al. (2016)** definition: a marine heatwave is ≥ 5 consecutive days
above the **90th percentile** of the daily climatology. We already have everything needed —
`data/sst_history.json` holds 2000–2025 daily OSTIA SST per point.

- Compute the per-day-of-year 90th percentile alongside the existing mean in `build_history.py`.
- Live banner: *"Day 7 of a marine heatwave in İzmit Bay: 2.1 °C above the 90th percentile."*
- Timeline: mark every past heatwave; show that they are getting longer and more frequent.
- It ties straight to the Vibrio case-spike evidence already in RESEARCH.md, and
  [Tokat & Beşiktepe](https://ciesm.org/online/monographs/full/CIESM_Workshop_Monograph_51.pdf)
  did exactly this for the Marmara 1982–2021, so the numbers are checkable against a published study.

**Built.** 55 heatwaves since 2000; heatwave days per year went from 6 (2000-04) to 92 (2021-25);
the longest ran 131 days (Dec 2023 - Apr 2024, *severe*, peak +4.2 °C). All three documented
mucilage outbreaks were preceded by a heatwave within weeks — including a 59-day strong event
that ended 4 days before the October 2024 Erdek outbreak. Live banner in the Vibrio card, orange
shading in the time machine, and `data/heatwaves.json` for anyone who wants the events.

### A. "Where has mucilage actually been seen?" — observed, not modelled
Turn the project's honest limitation into its strongest feature. Instead of predicting mucilage,
*report* it: run AMEI (or AFAI) on recent Sentinel-2 scenes over the 11 points and publish a
"last seen" layer — date, area, source.

- Gives the backtest **real labels**, so we can finally test the index against 2007, 2021, 2024, 2026
  instead of two years.
- Start cheap: hard-code the confirmed observations from §3 above as a `data/observations.json`
  timeline, with sources. Automate the satellite part later if there is time.

### B. "It is under the water" — the depth dimension
Right now a clean surface reads as "no mucilage", which is wrong today. Add a short explainer card
and, when an observation exists, a depth band ("reported 3–25 m, seabed covered, surface clear").
Very low effort, and it is the single most newsworthy, most *correct* thing the site could say
in December 2026.

### C. Nutrient pressure — fill the gap we named
Replace the rain-runoff factor's over-weighting with a real nutrient term:
a static per-point **nutrient pressure score** from EMODnet in-situ nitrate/phosphate near each
point plus TÜİK wastewater volume for the surrounding province. Then re-run the backtest.
If outbreak years finally separate, that is a genuine result; if they still don't, the
"nutrients are the lever, not just climate" conclusion in §3 becomes much harder to argue with.
Either outcome is a good finding.

---

## 6. Two small corrections to make in `docs/RESEARCH.md`

1. **§3 says the known outbreak years are 2007 and 2021.** Add 2024 (Erdek, Oct) and the ongoing
   2026 event, and note they were autumn/winter and subsurface. This strengthens the argument
   that SST-and-weather models miss the real driver.
2. **§6 lists "SST thresholds, not measured bacteria" as a limitation.** Reframe: the literature
   says temperature and salinity are the dominant predictors and Marmara salinity is near-constant,
   so SST is the *right* single variable here. That is a modelling decision with a citation,
   not a shortcoming.
