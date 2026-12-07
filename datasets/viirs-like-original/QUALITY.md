# Quality statement and limitations: VIIRS-like, original (NTL4Bolivia 2.2)

`viirs-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the plain mean and the PW mean of the four datasets
([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose criteria were frozen before it ran, the checks of the build
([AUDIT.md](AUDIT.md)) and, for the other statistics, the checks of their computation and a descriptive look at the
seam (§2.7).

## 1. Fitness for use

- The common evaluation recommends the plain mean of this dataset (`ntl_mean`), among the four evaluated VIIRS-like series, for levels (a cross-section in one year) and growth within an era, and it is the recommended series for levels among all eight.
- The common evaluation does not recommend the PW mean of this dataset (`ntl_pw`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

By purpose, among the four evaluated VIIRS-like series:

| purpose | recommended VIIRS-like series | `ntl_mean` here | `ntl_pw` here |
|---|---|---|---|
| levels (C5) | `viirs-like-original/ntl_mean` | ρ = 0.647 | ρ = 0.619 |
| growth within an era (C4) | `viirs-like-original/ntl_mean` | ρ = 0.019 | ρ = 0.021 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 fails; C2 power 0.76; ρ = −0.002 | C1 fails; C2 power 1.00; ρ = 0.063 |

ρ is the mean within-department Spearman correlation with the census and atlas benchmarks; "recommended" follows the
frozen rules (a series is better only if the province-cluster bootstrap interval of the difference excludes 0 after
Holm; ties go to the fewer zeros, then to the simpler series). Across the seam, no VIIRS-like series passes the gate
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
| `ntl_mean` (3.7 % overall) | era 1 (1992–2011) | 19 % | 4 % | 2 % | 0 % | 0 % |
| | era 2 (2012–2024) | 9 % | 1 % | 0 % | 0 % | 0 % |
| `ntl_pw` (6.0 % overall) | era 1 (1992–2011) | 35 % | 6 % | 2 % | 0 % | 0 % |
| | era 2 (2012–2024) | 9 % | 1 % | 0 % | 0 % | 0 % |

Many other statistics are 0 more often: the minimum and the lower percentiles of land pixels are 0 in most units
([DATA_GUIDE.md §7.3](DATA_GUIDE.md#73-statistics-that-say-little-about-most-units)).

### 2.2 Construction accuracy

Every statistic is computed exactly over the unit's member pixels by the local zonal engine and checked three ways
(METHODS.md §3.4–3.5): against Earth Engine (0 values of the 1.0 statistics of the original VIIRS-like
dataset differ by more than 1e-9; the minimum, the maximum and the SDs within
9.4e-12), against an independent implementation (every statistic, unit,
department and year: passes; the inequality statistics within
9.8e-14), and through a JavaScript twin of the Earth Engine graph.
 Pixel
membership follows Earth Engine's rasterization of the boundaries; it differs from an exact point-in-polygon test by
one or two pixels in 91 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations of the two evaluated statistics with independent benchmarks (95 % intervals
from 2,000 province-cluster bootstrap draws):

| `ntl_mean`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.699 | 0.623 to 0.758 | 324 |
| level: asset_index 2012 | 0.637 | 0.520 to 0.730 | 327 |
| level: asset_index 2024 | 0.586 | 0.481 to 0.680 | 339 |
| level: elec_rate 2001 | 0.713 | 0.623 to 0.778 | 324 |
| level: elec_rate 2012 | 0.638 | 0.535 to 0.716 | 327 |
| level: elec_rate 2024 | 0.561 | 0.464 to 0.650 | 339 |
| level: ids 2012 | 0.513 | 0.388 to 0.621 | 327 |
| level: ids 2024 | 0.490 | 0.360 to 0.604 | 339 |
| level: ln_pop_density 2001 | 0.646 | 0.541 to 0.728 | 324 |
| level: ln_pop_density 2012 | 0.781 | 0.701 to 0.840 | 327 |
| level: ln_pop_density 2024 | 0.858 | 0.810 to 0.894 | 339 |
| change within an era: elec_rate 1992-2001 | 0.129 | 0.008 to 0.248 | 319 |
| change within an era: ln_pop_census 1992-2001 | −0.090 | −0.188 to 0.014 | 319 |
| change across the seam: asset_index 2001-2012 | 0.004 | −0.123 to 0.115 | 311 |
| change across the seam: elec_rate 2001-2012 | 0.128 | −0.002 to 0.257 | 311 |
| change across the seam: ln_pop_census 2001-2012 | −0.139 | −0.255 to −0.019 | 311 |

| `ntl_pw`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.782 | 0.715 to 0.830 | 314 |
| level: asset_index 2012 | 0.732 | 0.639 to 0.806 | 327 |
| level: asset_index 2024 | 0.743 | 0.659 to 0.814 | 339 |
| level: elec_rate 2001 | 0.748 | 0.685 to 0.795 | 314 |
| level: elec_rate 2012 | 0.650 | 0.552 to 0.728 | 327 |
| level: elec_rate 2024 | 0.576 | 0.461 to 0.676 | 339 |
| level: ids 2012 | 0.618 | 0.506 to 0.715 | 327 |
| level: ids 2024 | 0.577 | 0.466 to 0.682 | 339 |
| level: ln_pop_density 2001 | 0.459 | 0.353 to 0.557 | 314 |
| level: ln_pop_density 2012 | 0.452 | 0.318 to 0.557 | 327 |
| level: ln_pop_density 2024 | 0.474 | 0.351 to 0.574 | 339 |
| change within an era: elec_rate 1992-2001 | 0.120 | −0.007 to 0.241 | 304 |
| change within an era: ln_pop_census 1992-2001 | −0.079 | −0.185 to 0.019 | 304 |
| change across the seam: asset_index 2001-2012 | −0.059 | −0.186 to 0.070 | 303 |
| change across the seam: elec_rate 2001-2012 | 0.354 | 0.237 to 0.455 | 303 |
| change across the seam: ln_pop_census 2001-2012 | −0.105 | −0.227 to 0.021 | 303 |

Levels track the census and the atlas far better than changes do. Census changes span nine to twelve years and are
themselves measured with error, and the change of one unit's light between two years is noisy (the validation
notebooks report unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| statistic | | fifth 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|---|
| `ntl_mean` | median Δ ln across the seam | +1.36 | +0.44 | +0.03 | −0.12 | +0.09 | |
| | z | 12.8 | 5.3 | −1.0 | −1.9 | −0.3 | 7.7 |
| | rank p | 0.038 | 0.077 | 0.231 | 0.077 | 0.654 | 0.038 |
| `ntl_pw` | median Δ ln across the seam | +5.51 | +1.78 | +0.67 | +0.43 | +0.36 | |
| | z | 38.9 | 19.1 | 4.3 | 3.1 | 2.5 | 32.3 |
| | rank p | 0.038 | 0.038 | 0.038 | 0.038 | 0.077 | 0.038 |

For the plain mean the test fails at the 5 % level. Its power (C2) against an injected seam graded from δ in the
darkest fifth to 0 in the brightest is 0.24, 0.76 and 1.00 for δ = 0.25, 0.5 and 1.0.
At δ = 0.5 that is below the 0.80 the evaluation requires: with 25 ordinary windows, the test cannot tell a seam
of that size from noise, so a pass is not evidence of continuity.

For the PW mean the test fails at the 5 % level. Its power (C2) against an injected seam graded from δ in the
darkest fifth to 0 in the brightest is 0.64, 1.00 and 1.00 for δ = 0.25, 0.5 and 1.0.


### 2.5 Agreement between the two series

The rank correlation of each evaluated statistic's long changes with those of the same statistic of the other
series' original dataset ([`dmsp-like-original`](../dmsp-like-original/README.md); evaluation C6):
- `ntl_mean`: 1992-2011: 0.61; 1992-2024: 0.62; 2001-2024: 0.70; 2014-2024: 0.81.
- `ntl_pw`: 1992-2011: 0.46; 1992-2024: 0.58; 2001-2024: 0.63; 2014-2024: 0.70.


### 2.7 The statistics that were not evaluated

The frozen evaluation judged only the plain mean and the PW mean (amendment 1 of the criteria). For the other
86 statistics (the pixel counts and the population that weight the aggregates aside) what is known is:
- **Their computation is exact and checked** (§2.2): an observed pixel value for the minimum, the percentiles and the
  maximum; the SDs, the CV, the Gini and the other inequality statistics against an independent implementation.
- **Many say little about most units**: the minimum and the lower percentiles of land pixels are 0 in most units, and
  the dashboard offers only the statistics that vary ([DATA_GUIDE.md §7.3](DATA_GUIDE.md#73-statistics-that-say-little-about-most-units)).
- **At the seam** (2011 to 2013), a descriptive check sets the median log change across it of the main statistics that scale with light against the
  25 ordinary windows of the same length ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam)):
  `ntl_max`, `ntl_sd`, `ntl_pw`, `ntl_pw_p90` and `ntl_pw_sd` change more across the seam than in any ordinary window;
  `ntl_mean`, `ntl_sum` and `ntl_p99` stay within the ordinary range (|z| < 2).
- **Their relation to the benchmarks** was not measured. The validation notebooks describe the two evaluated
  statistics; `notebooks/statistics.html` shows how all the statistics rank the units relative to each other.
- **The inequality statistics** are not in the seam check, which keeps the statistics of the 2.0–2.2 menu (DECISIONS D26, D47); what they can and
  cannot tell is in [INEQUALITY.md](INEQUALITY.md) and §3 below.

### 2.8 Provenance and reproducibility

Every value can be rebuilt from public inputs with the commands of [REPLICATION.md](REPLICATION.md); the Earth Engine
results are cached, so the part after Earth Engine needs no account. Every number in the documents is re-derived by
`verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. The seam.** VIIRS-like changes satellite between 2011 and 2013, and the change depends on brightness (§2.4). Changes across the seam are not growth, for any statistic; a unit fixed effect does not remove a brightness-dependent break. Use growth within an era, or the reharmonized dataset with its interval.

**L02. The other statistics were not evaluated.** Only the plain mean and the PW mean were judged against the benchmarks and at the seam. In the descriptive check, `ntl_max`, `ntl_sd`, `ntl_pw`, `ntl_pw_p90` and `ntl_pw_sd` change more across the seam than in any ordinary window. The lit-pixel statistics depend on a fixed threshold, which the two eras' sensors do not see alike.

**L03. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Not corrected: use a dummy for 2017–2024, or windows that do not cross 2017.

**L04. Zeros.** `ntl_mean` is 0 in 3.7 % of unit-years and `ntl_pw` in 6.0 %; many other statistics more often. Logs drop the zeros, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.

**L05. Nine-month years.** 1992 and 2012 average April–December. 1992 is low against 1993.

**L06. The reconstructed era is partly a model.** The 1992–2011 values were produced by a network trained on 2013 that also sees Landsat reflectance and impervious surface; part of their variation across units comes from land cover rather than light, and the network's output need not reproduce the spread or the extremes of a unit's pixels as VIIRS records them.

**L07. A fixed, modelled people weight.** The people statistics weight by WorldPop 2024 in every year: they describe the light where people live in 2024. WorldPop is itself a model built partly from satellite data, so the weight and the light are not independent.

**L08. The mask moves with water.** Where lakes and reservoirs change, the area of the area statistics changes (`flag_mask_change`). The water mask ends with JRC in 2021 and is carried to 2022–2024.

**L09. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; the area statistics count it fully, and per-person use of light needs care (`flag_light_pc10`).

**L10. Small units.** The smallest unit holds 59 pixels; a few pixels can move its statistics, the maximum and the upper percentiles most.

**L11. Inequality of light is not inequality of income.** The inequality statistics ([INEQUALITY.md](INEQUALITY.md)) describe how light is spread over a unit's land, people and settlements. Where many people live in dark pixels, the people and light-per-person indices mostly measure who has light: in 2024 the rank correlation of `ntl_pw_gini` with the share of people in lit pixels (`pop_share_lit`) across units is −0.92; the `_lit` versions measure inequality among the lit. People in one pixel share its light, so inequality inside a pixel is invisible and every index is a lower bound that depends on the pixel size (15″ (about 464 m)). In the light-per-person view a pixel with a fraction of a person gets a very high value. Light-per-person inequality has tracked income inequality elsewhere, partially; it has not been checked against income in Bolivia.

**L12. A change of satellite changes the spread of light.** Between 2011 and 2013 the sensor changes how light is spread among pixels, not only its level: DMSP-OLS blurs light into dark neighbours and saturates in bright cores, which understates spatial inequality (Zhang, Gibson and Deng 2023), and VIIRS sees dimmer light. No link can undo this: a factor per unit leaves every inequality index unchanged. The clusters and the settlement statistics depend on the lit threshold and the sensor most. Compare years within one era; the descriptive seam check covers the menu statistics only.

## 4. Open questions for a later version

1. Whether a brightness-dependent correction of the seam can be validated without the emulator (the reharmonized dataset's approach).
2. An evaluation of other statistics than the two headlines, with criteria written before it is run.
