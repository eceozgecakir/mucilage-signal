# Research behind Mucilage Signal

This page collects the evidence behind the project: the problem, who it hurts, what our own
data analysis found, what already exists, and how the tool reaches people.
Sources are linked inline; numbers we computed ourselves are marked **(our analysis)**.

## 1. A warming sea and two health threats

### Marine mucilage ("sea snot")
- Mucilage is a slimy mass of organic matter produced by phytoplankton under stress. It is not
  toxic by itself, but it traps bacteria, smothers the seabed and clogs fishing nets.
- **It is spreading with warming seas.** Danovaro et al. (2009) counted outbreaks in the
  Mediterranean over 30 years: Adriatic (14), Tyrrhenian (11), Aegean (9), and found outbreak
  frequency correlated with sea-surface temperature anomalies over 60 years.
  [PLOS ONE / PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2739426/)
- **The Sea of Marmara had its worst outbreak on record in 2021**, covering the whole sea, after a
  smaller 2007-2008 event from the Dardanelles to the Gulf of İzmit.
  [TÜBA report](https://tuba.gov.tr/en/publications/non-periodical-publications/science-and-thought-series-1/ecology-of-the-marmara-sea-formation-and-interactions-of-marine-mucilage-and-recommendations-for-solutions/tears-of-marmara-sea-mucilage)
- Drivers named in the 2021 studies: sea warmer than normal, weak winds that let mucilage
  accumulate, and nutrient-rich wastewater from Istanbul, Kocaeli and Tekirdağ.
  [IJEGEO](https://dergipark.org.tr/tr/pub/ijegeo/article/1037842),
  [meteorological analysis](https://avesis.hacibayram.edu.tr/yayin/6e017567-663e-4b84-a32f-8bf5116ebb8e/an-analysis-of-meteorological-conditions-in-relation-to-occurrence-of-the-mucilage-outbreaks-in-sea-of-marmara-march-june-2021)

### Vibrio bacteria
- Vibrio grow in warm, brackish water. They cause wound infections (V. vulnificus can be deadly)
  and illness from raw shellfish.
- **ECDC threshold:** water is suitable for Vibrio at SST ≥ 18 °C and salinity < 26 PSU
  (Baker-Austin et al. 2013; Semenza et al. 2017). The Marmara surface layer is about 22 PSU all
  year, so in the Marmara sea temperature alone decides.
  [ECDC Vibrio viewer](https://www.ecdc.europa.eu/en/publications-data/vibrio-viewer)
- **Climate change is expanding Vibrio habitat.** Lancet Countdown Europe: coastline suitable for
  Vibrio grew 15% in 2015-2024 vs. 1982-2010; in the Baltic region, 61% vs. the 1980s.
  [Climate-ADAPT indicator](https://climate-adapt.eea.europa.eu/en/metadata/indicators/climate-suitability-for-infectious-disease-transmission-vibrio-bacteria)
- **Heatwaves cause case spikes.** The 2014 Nordic heatwave led to 89 Vibrio infections in Sweden
  and Finland ([CDC EID](https://wwwnc.cdc.gov/eid/article/22/7/15-1996)); in 2018 northern Europe
  recorded 445 non-travel vibriosis cases vs. a median of 126 in 2014-2017
  ([PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9284918/)).

## 2. The health link in the Sea of Marmara

- **Mucilage carries resistant pathogens.** Yibar et al. (Heliyon, 2025) isolated E. coli strains
  carrying antimicrobial-resistance and virulence genes from Marmara mucilage.
  [Istanbul University record](https://avesis.istanbul.edu.tr/yayin/043bd16b-c74a-4957-a2b6-2a7f3679041e/integrated-assessment-of-mucilage-impact-on-human-health-using-the-one-health-approach-prevalence-and-antimicrobial-resistance-profiles-of-escherichia-coli-and-clostridium-perfringens-in-the-marmara-sea-turkiye)
- **Seafood after the 2021 outbreak.** In September 2021 (first month of the fishing season after
  the outbreak), V. parahaemolyticus was found in 53% of Marmara seafood samples and E. coli
  O157:H7 in 86%. The authors link this to warm water and the mucilage aftermath.
  [Üçok et al. 2025, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11754768/)
- **Mussels are the weak point.** A Marmara study found Vibrio in 73% of raw mussel samples and
  V. vulnificus in 27% ([Dicle Univ. repository](https://acikerisim.dicle.edu.tr/items/ed1bb9d6-0967-4e43-94bb-20004255422f/full));
  an Istanbul market study flagged hawker-sold raw mussels as a serious public-health risk
  ([Food Safety News](https://www.foodsafetynews.com/2020/10/study-finds-e-coli-listeria-and-vibrio-in-seafood/)).
  Stuffed mussels (midye dolma) are one of Istanbul's most popular street foods.
- **Livelihoods.** In 2021 the Istanbul fishery cooperatives reported catches down 80-90%; nets
  were clogged and lost, and the season closed three months early.
  [Ekonomist](https://www.ekonomist.com.tr/ekonomist/marmarada-musilaj-kabusu-balikci-tekneleri-zarar-gordu-aglar-kayboldu-21764),
  [CNN Türk](https://cnnturk.com/turkiye/musilaj-etkisi-balik-satisi-ve-avlanmalar-azaldi-1668407)

## 3. What our own data analysis found

Data: Copernicus Marine OSTIA satellite SST (0.05°, daily), 11 coastal points, 2000-2025.
Code: [`scripts/climate_stats.py`](../scripts/climate_stats.py),
[`scripts/build_history.py`](../scripts/build_history.py),
[`scripts/evaluate_backtest.py`](../scripts/evaluate_backtest.py).

| Finding | Value |
|---|---|
| Sea of Marmara warming trend, 2000-2025 **(our analysis)** | **+0.54 °C per decade** (~1.4 °C since 2000) |
| Days per year with SST ≥ 24 °C ("very high" Vibrio), 2000-04 avg → 2021-25 avg **(our analysis)** | **38 → 60 days (+60%)** |
| Days per year with SST ≥ 18 °C (Vibrio-suitable), 2000-04 → 2021-25 **(our analysis)** | 150 → 158 days |

Our warming figure is close to the satellite-based 0.64 °C/decade (1982-2021) reported by Tokat &
Beşiktepe, the largest trend among the Marmara, North Aegean and western Black Sea.
[EGU23 abstract](https://meetingorganizer.copernicus.org/EGU23/EGU23-15096.html)

### We tested whether mucilage can be forecast, and it cannot (with open data)
We built a Mucilage Risk Index from the drivers in the literature (SST anomaly, 90-day warm
memory, calm water, rain run-off), set its weights *before* testing, and ran it on every day from
2000 to 2026. The known outbreak years (2007, 2021) did **not** stand out: they ranked 13th and
14th of 27 years. Satellite chlorophyll did not help either: it read *below* normal during the
2021 peak, likely because turbid water and the mucilage layer disturb the satellite signal.

**Conclusion:** temperature and weather alone do not explain mucilage; the missing driver is
wastewater nutrient load, which has no open daily data. So Mucilage Signal shows mucilage
**conditions as information, not a forecast**, and its message for policy is clear:
cutting nutrient pollution (advanced wastewater treatment) is the lever, not only climate.

## 4. What already exists, and the gap

| Existing effort | What it does | Gap |
|---|---|---|
| ECDC Vibrio Viewer v2 | Daily Vibrio suitability map for five European sea domains | Built for EU health experts; English only; Sea of Marmara not named among its domains, and no advice for the public |
| Marmara Sea Action Plan (2021, 22 articles) | Wastewater monitoring, monitoring points raised from 91 to 150, remote sensing for early intervention | Government-facing; no public, daily, plain-language tool found ([NTV](https://www.ntv.com.tr/turkiye/musilaj-alarmi-marmarada-272-bin-denetim,E-wBPZp-4kqFAbGivjNlBQ), [Bianet](https://bianet.org/haber/plan-sozde-kalirsa-marmara-yi-daha-kotu-senaryolar-bekliyor-245293)) |
| News coverage | Reports outbreaks after they happen | Reactive, no location-specific guidance |

**Mucilage Signal is, as far as we found, the first public, Turkish-and-English tool that turns
Marmara sea data into daily, location-specific health advice for swimmers, beaches, fishers and
seafood lovers.**

## 5. Who benefits and how we reach them

- **People:** ~25 million live around the Sea of Marmara (Istanbul alone ~16 million).
- **Highest-risk groups:** people with open wounds, liver disease, diabetes or weak immunity;
  older adults; fishers handling fish and nets; raw-mussel eaters.
- **Reach plan:**
  1. Municipal beach teams and lifeguards (Marmara Municipalities Union) for signage on high
     Vibrio days.
  2. Fishery cooperatives (Istanbul Su Ürünleri Kooperatifleri Birliği) via a Telegram channel.
  3. Family physicians and pharmacies: a QR poster for at-risk patients in summer.
  4. Schools and sea-sports clubs: the time machine as a climate-education tool.

## 6. Feasibility and limitations

- **Running cost: zero.** Free open data (Copernicus, Open-Meteo), GitHub Actions updates it daily,
  GitHub Pages hosts it.
- **Limitations:** Vibrio risk uses SST thresholds, not measured bacteria counts; bands above 18 °C
  are ours. Mucilage conditions are informational only (see section 3). Open-Meteo SST is
  bias-corrected against OSTIA per point.
- **Next steps:** add citizen sighting reports, validate against Ministry of Health vibriosis data
  if it becomes available, and partner with a university marine lab for in-situ water samples.
