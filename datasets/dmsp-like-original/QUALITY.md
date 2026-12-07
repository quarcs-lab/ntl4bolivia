# Quality statement and limitations: DMSP-like, original (NTL4Bolivia 2.2)

`dmsp-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the plain mean and the PW mean of the four datasets
([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose criteria were frozen before it ran, the checks of the build
([AUDIT.md](AUDIT.md)) and, for the other statistics, the checks of their computation and a descriptive look at the
seam (§2.7).

## 1. Fitness for use

- The common evaluation recommends the plain mean of this dataset (`ntl_mean`), among the four evaluated DMSP-like series, for levels (a cross-section in one year) and growth within an era.
- The common evaluation does not recommend the PW mean of this dataset (`ntl_pw`) for any of the three purposes: for each, another DMSP-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

By purpose, among the four evaluated DMSP-like series:

| purpose | recommended DMSP-like series | `ntl_mean` here | `ntl_pw` here |
|---|---|---|---|
| levels (C5) | `dmsp-like-original/ntl_mean` | ρ = 0.675 | ρ = 0.627 |
| growth within an era (C4) | `dmsp-like-original/ntl_mean` | ρ = 0.149 | ρ = 0.131 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 passes; C2 power 0.10; ρ = 0.195 | C1 passes; C2 power 0.10; ρ = 0.212 |

ρ is the mean within-department Spearman correlation with the census and atlas benchmarks; "recommended" follows the
frozen rules (a series is better only if the province-cluster bootstrap interval of the difference excludes 0 after
Holm; ties go to the fewer zeros, then to the simpler series). Across the seam, no DMSP-like series passes the gate
(C1 and C2), so none is recommended. The other statistics of this dataset were not evaluated: §2.7 says what is known
about them.

## 2. Quality dimensions

### 2.1 Completeness

Every unit has a value of every statistic in every year (11,319 unit-years), except the ratios
whose denominator is 0 (the CV, the Gini and the other inequality statistics of a view with no light, the means
of lit pixels where there is no light), the settlement statistics where a unit has too few settlements, and the
yearly-people statistics and `ntl_pw_tv` before 2015; the log columns are missing where their statistic is 0. A value of 0 means that no light was measured. For the two evaluated statistics, the share of unit-years at
0 (evaluation C7), by era and fifth:

| statistic | era | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| `ntl_mean` (44.0 % overall) | era 1 (1992–2013) | 99 % | 86 % | 54 % | 17 % | 2 % |
| | era 2 (2014–2024) | 87 % | 43 % | 11 % | 3 % | 0 % |
| `ntl_pw` (44.5 % overall) | era 1 (1992–2013) | 99 % | 86 % | 55 % | 17 % | 2 % |
| | era 2 (2014–2024) | 88 % | 43 % | 12 % | 3 % | 0 % |

Many other statistics are 0 more often: the minimum and the lower percentiles of land pixels are 0 in most units
([DATA_GUIDE.md §7.3](DATA_GUIDE.md#73-statistics-that-say-little-about-most-units)).

### 2.2 Construction accuracy

Every statistic is computed exactly over the unit's member pixels by the local zonal engine and checked three ways
(METHODS.md §3.4–3.5): against Earth Engine (0 values of the 1.0 statistics of the original DMSP-like
dataset differ by more than 1e-9; the minimum, the maximum and the SDs within
1.7e-12), against an independent implementation (every statistic, unit,
department and year: passes; the inequality statistics within
7.7e-14), and through a JavaScript twin of the Earth Engine graph.
 Pixel
membership follows Earth Engine's rasterization of the boundaries; it differs from an exact point-in-polygon test by
one or two pixels in 49 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations of the two evaluated statistics with independent benchmarks (95 % intervals
from 2,000 province-cluster bootstrap draws):

| `ntl_mean`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.680 | 0.561 to 0.772 | 159 |
| level: asset_index 2012 | 0.685 | 0.554 to 0.783 | 212 |
| level: asset_index 2024 | 0.632 | 0.518 to 0.725 | 285 |
| level: elec_rate 2001 | 0.703 | 0.571 to 0.797 | 159 |
| level: elec_rate 2012 | 0.674 | 0.546 to 0.757 | 212 |
| level: elec_rate 2024 | 0.566 | 0.452 to 0.660 | 285 |
| level: ids 2012 | 0.559 | 0.429 to 0.674 | 212 |
| level: ids 2024 | 0.560 | 0.437 to 0.668 | 285 |
| level: ln_pop_density 2001 | 0.768 | 0.657 to 0.844 | 159 |
| level: ln_pop_density 2012 | 0.806 | 0.723 to 0.859 | 212 |
| level: ln_pop_density 2024 | 0.799 | 0.726 to 0.849 | 285 |
| change within an era: asset_index 2001-2012 | 0.211 | 0.044 to 0.357 | 157 |
| change within an era: elec_rate 1992-2001 | 0.284 | 0.056 to 0.464 | 94 |
| change within an era: elec_rate 2001-2012 | 0.331 | 0.159 to 0.472 | 157 |
| change within an era: ln_pop_census 1992-2001 | 0.058 | −0.184 to 0.297 | 94 |
| change within an era: ln_pop_census 2001-2012 | −0.138 | −0.277 to 0.035 | 157 |
| change across the seam: asset_index 2012-2024 | 0.278 | 0.118 to 0.403 | 210 |
| change across the seam: elec_rate 2012-2024 | 0.334 | 0.195 to 0.442 | 210 |
| change across the seam: ln_pop_census 2012-2024 | −0.027 | −0.152 to 0.115 | 210 |

| `ntl_pw`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.745 | 0.620 to 0.828 | 160 |
| level: asset_index 2012 | 0.721 | 0.591 to 0.815 | 208 |
| level: asset_index 2024 | 0.752 | 0.660 to 0.821 | 283 |
| level: elec_rate 2001 | 0.663 | 0.518 to 0.759 | 160 |
| level: elec_rate 2012 | 0.627 | 0.481 to 0.723 | 208 |
| level: elec_rate 2024 | 0.574 | 0.449 to 0.671 | 283 |
| level: ids 2012 | 0.582 | 0.448 to 0.693 | 208 |
| level: ids 2024 | 0.618 | 0.508 to 0.712 | 283 |
| level: ln_pop_density 2001 | 0.544 | 0.373 to 0.670 | 160 |
| level: ln_pop_density 2012 | 0.546 | 0.417 to 0.653 | 208 |
| level: ln_pop_density 2024 | 0.529 | 0.405 to 0.624 | 283 |
| change within an era: asset_index 2001-2012 | 0.186 | 0.024 to 0.334 | 158 |
| change within an era: elec_rate 1992-2001 | 0.317 | 0.088 to 0.514 | 92 |
| change within an era: elec_rate 2001-2012 | 0.321 | 0.148 to 0.471 | 158 |
| change within an era: ln_pop_census 1992-2001 | 0.029 | −0.197 to 0.254 | 92 |
| change within an era: ln_pop_census 2001-2012 | −0.200 | −0.351 to −0.018 | 158 |
| change across the seam: asset_index 2012-2024 | 0.307 | 0.153 to 0.433 | 206 |
| change across the seam: elec_rate 2012-2024 | 0.384 | 0.236 to 0.501 | 206 |
| change across the seam: ln_pop_census 2012-2024 | −0.053 | −0.196 to 0.090 | 206 |

Levels track the census and the atlas far better than changes do. Census changes span nine to twelve years and are
themselves measured with error, and the change of one unit's light between two years is noisy (the validation
notebooks report unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| statistic | | fifth 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|---|
| `ntl_mean` | median Δ ln across the seam | n/a | +0.83 | +0.41 | +0.06 | −0.10 | |
| | z | n/a | 3.0 | 1.3 | −0.1 | −1.9 | n/a |
| | rank p | n/a | 0.097 | 0.290 | 0.935 | 0.161 | n/a |
| `ntl_pw` | median Δ ln across the seam | n/a | +0.45 | +0.32 | −0.16 | −0.19 | |
| | z | n/a | 1.8 | 1.2 | −1.1 | −3.0 | n/a |
| | rank p | n/a | 0.258 | 0.323 | 0.323 | 0.129 | n/a |

For the plain mean the test passes at the 5 % level. Its power (C2) against an injected seam graded from δ in the
darkest fifth to 0 in the brightest is 0.10, 0.10 and 0.20 for δ = 0.25, 0.5 and 1.0.
At δ = 0.5 that is below the 0.80 the evaluation requires: with 30 ordinary windows and few lit units in the dark fifths, the test cannot tell a seam
of that size from noise, so a pass is not evidence of continuity.

For the PW mean the test passes at the 5 % level. Its power (C2) against an injected seam graded from δ in the
darkest fifth to 0 in the brightest is 0.10, 0.10 and 0.27 for δ = 0.25, 0.5 and 1.0.
At δ = 0.5 that is below the 0.80 the evaluation requires: with 30 ordinary windows and few lit units in the dark fifths, the test cannot tell a seam
of that size from noise, so a pass is not evidence of continuity.

### 2.5 Agreement between the two series

The rank correlation of each evaluated statistic's long changes with those of the same statistic of the other
series' original dataset ([`viirs-like-original`](../viirs-like-original/README.md); evaluation C6):
- `ntl_mean`: 1992-2011: 0.61; 1992-2024: 0.62; 2001-2024: 0.70; 2014-2024: 0.81.
- `ntl_pw`: 1992-2011: 0.46; 1992-2024: 0.58; 2001-2024: 0.63; 2014-2024: 0.70.


### 2.7 The statistics that were not evaluated

The frozen evaluation judged only the plain mean and the PW mean (amendment 1 of the criteria). For the other
94 statistics (the pixel counts and the population that weight the aggregates aside) what is known is:
- **Their computation is exact and checked** (§2.2): an observed pixel value for the minimum, the percentiles and the
  maximum; the SDs, the CV, the Gini and the other inequality statistics against an independent implementation.
- **Many say little about most units**: the minimum and the lower percentiles of land pixels are 0 in most units, and
  the dashboard offers only the statistics that vary ([DATA_GUIDE.md §7.3](DATA_GUIDE.md#73-statistics-that-say-little-about-most-units)).
- **At the seam** (2013 to 2014), a descriptive check sets the median log change across it of the main statistics that scale with light against the
  30 ordinary windows of the same length ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam)):
  `ntl_max` changes more across the seam than in any ordinary window;
  `ntl_mean`, `ntl_sum` and `ntl_pw` stay within the ordinary range (|z| < 2).
- **Their relation to the benchmarks** was not measured. The validation notebooks describe the two evaluated
  statistics; `notebooks/statistics.html` shows how all the statistics rank the units relative to each other.
- **The inequality statistics** are not in the seam check, which keeps the statistics of the 2.0–2.2 menu (DECISIONS D26, D47); what they can and
  cannot tell is in [INEQUALITY.md](INEQUALITY.md) and §3 below.

### 2.8 Provenance and reproducibility

Every value can be rebuilt from public inputs with the commands of [REPLICATION.md](REPLICATION.md); the Earth Engine
results are cached, so the part after Earth Engine needs no account. Every number in the documents is re-derived by
`verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. The seam.** DMSP-like changes satellite between 2013 and 2014, and the change depends on brightness (§2.4). Changes across the seam are not growth, for any statistic; a unit fixed effect does not remove a brightness-dependent break. Use growth within an era, or the reharmonized dataset with its interval.

**L02. The other statistics were not evaluated.** Only the plain mean and the PW mean were judged against the benchmarks and at the seam. In the descriptive check, `ntl_max` changes more across the seam than in any ordinary window. The lit-pixel statistics depend on a fixed threshold, which the two eras' sensors do not see alike.

**L03. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Not corrected: use a dummy for 2017–2024, or windows that do not cross 2017.

**L04. Zeros.** `ntl_mean` is 0 in 44.0 % of unit-years and `ntl_pw` in 44.5 %; many other statistics more often. Logs drop the zeros, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.

**L05. DMSP-OLS.** Era 1 values are inter-calibrated, blooming-corrected and de-top-coded DMSP-OLS DN: dim places are often 0, values above 63 come from the top-coding correction, and values are integers, so the maximum and the upper percentiles move in steps. The 2009 composite is top-coded in some bright cores.

**L06. 2024.** The source paper validates the derived series for 1992–2023; 2024 comes from the same model, beyond that span.

**L07. A fixed, modelled people weight.** The people statistics weight by WorldPop 2024 in every year: they describe the light where people live in 2024. WorldPop is itself a model built partly from satellite data, so the weight and the light are not independent.

**L08. The mask moves with water.** Where lakes and reservoirs change, the area of the area statistics changes (`flag_mask_change`). The water mask ends with JRC in 2021 and is carried to 2022–2024.

**L09. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; the area statistics count it fully, and per-person use of light needs care (`flag_light_pc10`).

**L10. Small units.** The smallest unit holds 14 pixels; a few pixels can move its statistics, the maximum and the upper percentiles most.

**L11. Inequality of light is not inequality of income.** The inequality statistics ([INEQUALITY.md](INEQUALITY.md)) describe how light is spread over a unit's land, people and settlements. Where many people live in dark pixels, the people and light-per-person indices mostly measure who has light: in 2024 the rank correlation of `ntl_pw_gini` with the share of people in lit pixels (`pop_share_lit`) across units is −0.96; the `_lit` versions measure inequality among the lit. People in one pixel share its light, so inequality inside a pixel is invisible and every index is a lower bound that depends on the pixel size (30″ (about 928 m)). In the light-per-person view a pixel with a fraction of a person gets a very high value. Light-per-person inequality has tracked income inequality elsewhere, partially; it has not been checked against income in Bolivia.

**L12. A change of satellite changes the spread of light.** Between 2013 and 2014 the sensor changes how light is spread among pixels, not only its level: DMSP-OLS blurs light into dark neighbours and saturates in bright cores, which understates spatial inequality (Zhang, Gibson and Deng 2023), and VIIRS sees dimmer light. No link can undo this: a factor per unit leaves every inequality index unchanged. The clusters and the settlement statistics depend on the lit threshold and the sensor most. Compare years within one era; the descriptive seam check covers the menu statistics only.

## 4. Open questions for a later version

1. Whether a brightness-dependent correction of the seam can be validated without the emulator (the reharmonized dataset's approach).
2. An evaluation of other statistics than the two headlines, with criteria written before it is run.
