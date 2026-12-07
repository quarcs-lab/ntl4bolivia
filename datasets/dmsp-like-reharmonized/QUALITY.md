# Quality statement and limitations: DMSP-like, reharmonized (NTL4Bolivia 2.2)

`dmsp-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the plain mean and the PW mean of the four datasets
([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose criteria were frozen before it ran, the checks of the build
([AUDIT.md](AUDIT.md)) and, for the other statistics, the checks of their computation and a descriptive look at the
seam (§2.7).

## 1. Fitness for use

- The common evaluation does not recommend the plain mean of this dataset (`ntl_mean_rh`) for any of the three purposes: for each, another DMSP-like series is as good or better by the frozen rules, or (across the seam) none qualifies.
- The common evaluation does not recommend the PW mean of this dataset (`ntl_pw_rh`) for any of the three purposes: for each, another DMSP-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

By purpose, among the four evaluated DMSP-like series:

| purpose | recommended DMSP-like series | `ntl_mean_rh` here | `ntl_pw_rh` here |
|---|---|---|---|
| levels (C5) | `dmsp-like-original/ntl_mean` | ρ = 0.664 | ρ = 0.623 |
| growth within an era (C4) | `dmsp-like-original/ntl_mean` | ρ = 0.149 | ρ = 0.131 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 passes; C2 power 0.10; ρ = 0.198 | C1 passes; C2 power 0.10; ρ = 0.192 |

ρ is the mean within-department Spearman correlation with the census and atlas benchmarks; "recommended" follows the
frozen rules (a series is better only if the province-cluster bootstrap interval of the difference excludes 0 after
Holm; ties go to the fewer zeros, then to the simpler series). Across the seam, no DMSP-like series passes the gate
(C1 and C2), so none is recommended. The other statistics of this dataset were not evaluated: §2.7 says what is known
about them.

## 2. Quality dimensions

### 2.1 Completeness

Every unit has a value of every statistic in every year (11,319 unit-years), except the ratios
whose denominator is 0 (the CV, the Gini and the other inequality statistics of a view with no light), the settlement statistics where a unit has too few settlements, and the
yearly-people statistics before 2015; the log columns are missing where their statistic is 0. A value of 0 means that no light was measured. For the two evaluated statistics, the share of unit-years at
0 (evaluation C7), by era and fifth:

| statistic | era | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| `ntl_mean_rh` (44.0 % overall) | era 1 (1992–2013) | 99 % | 86 % | 54 % | 17 % | 2 % |
| | era 2 (2014–2024) | 87 % | 43 % | 11 % | 3 % | 0 % |
| `ntl_pw_rh` (44.5 % overall) | era 1 (1992–2013) | 99 % | 86 % | 55 % | 17 % | 2 % |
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
The reharmonized images, built in Earth Engine from the source assets, reduce to the panel's linked headlines within
1.5e-14 (mean link) and 8.2e-15 (PW link), in every year. Pixel
membership follows Earth Engine's rasterization of the boundaries; it differs from an exact point-in-polygon test by
one or two pixels in 49 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations of the two evaluated statistics with independent benchmarks (95 % intervals
from 2,000 province-cluster bootstrap draws):

| `ntl_mean_rh`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.654 | 0.531 to 0.750 | 159 |
| level: asset_index 2012 | 0.663 | 0.529 to 0.762 | 212 |
| level: asset_index 2024 | 0.640 | 0.529 to 0.732 | 285 |
| level: elec_rate 2001 | 0.682 | 0.540 to 0.782 | 159 |
| level: elec_rate 2012 | 0.659 | 0.530 to 0.747 | 212 |
| level: elec_rate 2024 | 0.567 | 0.451 to 0.662 | 285 |
| level: ids 2012 | 0.532 | 0.398 to 0.651 | 212 |
| level: ids 2024 | 0.567 | 0.445 to 0.673 | 285 |
| level: ln_pop_density 2001 | 0.755 | 0.632 to 0.839 | 159 |
| level: ln_pop_density 2012 | 0.796 | 0.704 to 0.854 | 212 |
| level: ln_pop_density 2024 | 0.785 | 0.709 to 0.837 | 285 |
| change within an era: asset_index 2001-2012 | 0.211 | 0.044 to 0.357 | 157 |
| change within an era: elec_rate 1992-2001 | 0.284 | 0.056 to 0.464 | 94 |
| change within an era: elec_rate 2001-2012 | 0.331 | 0.159 to 0.472 | 157 |
| change within an era: ln_pop_census 1992-2001 | 0.058 | −0.184 to 0.297 | 94 |
| change within an era: ln_pop_census 2001-2012 | −0.138 | −0.277 to 0.035 | 157 |
| change across the seam: asset_index 2012-2024 | 0.287 | 0.128 to 0.411 | 210 |
| change across the seam: elec_rate 2012-2024 | 0.303 | 0.169 to 0.414 | 210 |
| change across the seam: ln_pop_census 2012-2024 | 0.004 | −0.124 to 0.153 | 210 |

| `ntl_pw_rh`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.736 | 0.612 to 0.820 | 160 |
| level: asset_index 2012 | 0.700 | 0.565 to 0.797 | 208 |
| level: asset_index 2024 | 0.751 | 0.659 to 0.820 | 283 |
| level: elec_rate 2001 | 0.661 | 0.517 to 0.761 | 160 |
| level: elec_rate 2012 | 0.632 | 0.483 to 0.728 | 208 |
| level: elec_rate 2024 | 0.572 | 0.446 to 0.670 | 283 |
| level: ids 2012 | 0.554 | 0.412 to 0.672 | 208 |
| level: ids 2024 | 0.619 | 0.511 to 0.713 | 283 |
| level: ln_pop_density 2001 | 0.548 | 0.375 to 0.674 | 160 |
| level: ln_pop_density 2012 | 0.551 | 0.419 to 0.658 | 208 |
| level: ln_pop_density 2024 | 0.526 | 0.402 to 0.620 | 283 |
| change within an era: asset_index 2001-2012 | 0.186 | 0.024 to 0.334 | 158 |
| change within an era: elec_rate 1992-2001 | 0.317 | 0.088 to 0.514 | 92 |
| change within an era: elec_rate 2001-2012 | 0.321 | 0.148 to 0.471 | 158 |
| change within an era: ln_pop_census 1992-2001 | 0.029 | −0.197 to 0.254 | 92 |
| change within an era: ln_pop_census 2001-2012 | −0.200 | −0.351 to −0.018 | 158 |
| change across the seam: asset_index 2012-2024 | 0.277 | 0.110 to 0.416 | 206 |
| change across the seam: elec_rate 2012-2024 | 0.382 | 0.237 to 0.497 | 206 |
| change across the seam: ln_pop_census 2012-2024 | −0.083 | −0.219 to 0.069 | 206 |

Levels track the census and the atlas far better than changes do. Census changes span nine to twelve years and are
themselves measured with error, and the change of one unit's light between two years is noisy (the validation
notebooks report unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| statistic | | fifth 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|---|
| `ntl_mean_rh` | median Δ ln across the seam | n/a | +0.73 | +0.18 | +0.12 | +0.09 | |
| | z | n/a | 2.6 | 0.3 | 0.2 | 0.7 | n/a |
| | rank p | n/a | 0.097 | 0.806 | 0.774 | 0.516 | n/a |
| `ntl_pw_rh` | median Δ ln across the seam | n/a | +0.30 | +0.28 | +0.08 | +0.09 | |
| | z | n/a | 1.0 | 1.0 | 0.1 | 0.6 | n/a |
| | rank p | n/a | 0.419 | 0.355 | 0.903 | 0.548 | n/a |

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
series' reharmonized dataset ([`viirs-like-reharmonized`](../viirs-like-reharmonized/README.md); evaluation C6):
- `ntl_mean_rh`: 1992-2011: 0.61; 1992-2024: 0.59; 2001-2024: 0.64; 2014-2024: 0.83.
- `ntl_pw_rh`: 1992-2011: 0.46; 1992-2024: 0.51; 2001-2024: 0.44; 2014-2024: 0.72.

### 2.6 The intervals

**The plain mean (`ntl_mean_rh`, the mean link).**
- **Placebo seams (C8).** On the backtest tasks, the method's median absolute error is 0.071, against
  0.135 for persistence (assuming no change): it beats the naive baseline.
- **Coverage (C9).** Leaving one task out at a time, the 95 % interval of the emulation error covers
  93.6 %, 94.6 %, 94.9 %, 94.2 %, 94.9 % of the held-out errors in fifths 1 to 5 (threshold 90 %).
- **Anchor noise (C10).** The rank correlation of the posterior link with the anchor year's deviation from its
  neighbours, within fifth, is 0.032: the link does not mostly reflect a noisy 2013.

**The PW mean (`ntl_pw_rh`, the PW link).**
- **Placebo seams (C8).** On the backtest tasks, the method's median absolute error is 0.059, against
  0.098 for persistence (assuming no change): it beats the naive baseline.
- **Coverage (C9).** Leaving one task out at a time, the 95 % interval of the emulation error covers
  95.1 %, 94.9 %, 94.5 %, 94.2 %, 95.1 % of the held-out errors in fifths 1 to 5 (threshold 90 %).
- **Anchor noise (C10).** The rank correlation of the posterior link with the anchor year's deviation from its
  neighbours, within fifth, is −0.014: the link does not mostly reflect a noisy 2013.

These statements are about the emulation part of the link error. The prior used for units that are not identified
is not tested by them (§3).

### 2.7 The statistics that were not evaluated

The frozen evaluation judged only the plain mean and the PW mean (amendment 1 of the criteria). For the other
78 statistics (the pixel counts and the population that weight the aggregates aside) what is known is:
- **Their computation is exact and checked** (§2.2): an observed pixel value for the minimum, the percentiles and the
  maximum; the SDs, the CV, the Gini and the other inequality statistics against an independent implementation.
- **Many say little about most units**: the minimum and the lower percentiles of land pixels are 0 in most units, and
  the dashboard offers only the statistics that vary ([DATA_GUIDE.md §7.3](DATA_GUIDE.md#73-statistics-that-say-little-about-most-units)).
- **At the seam** (2013 to 2014), a descriptive check sets the median log change across it of the main statistics that scale with light against the
  30 ordinary windows of the same length ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam)):
  none changes more across the seam than in every ordinary window;
  `ntl_mean`, `ntl_sum`, `ntl_sd`, `ntl_pw`, `ntl_pw_p90` and `ntl_pw_sd` stay within the ordinary range (|z| < 2).
  A link was fitted on its family's headline only: it makes that headline continuous, not every statistic it multiplies.
- **Their relation to the benchmarks** was not measured. The validation notebooks describe the two evaluated
  statistics; `notebooks/statistics.html` shows how all the statistics rank the units relative to each other.
- **The inequality statistics** are not in the seam check, which keeps the statistics of the 2.0–2.2 menu (DECISIONS D26, D47); what they can and
  cannot tell is in [INEQUALITY.md](INEQUALITY.md) and §3 below.

### 2.8 Provenance and reproducibility

Every value can be rebuilt from public inputs with the commands of [REPLICATION.md](REPLICATION.md); the Earth Engine
results are cached, so the part after Earth Engine needs no account. Every number in the documents is re-derived by
`verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. Links for units that are not identified.** 155 units have no measurable mean link of their own and 152 no PW link (in the darkest fifth, 69 and 69 of 69). Their link is the prior of their fifth group and department, with the prior's variance: the interval is wide, and the level is extrapolated from brighter units.

**L02. The error model is calibrated on emulation errors.** The intervals carry the emulator's error (calibrated on tasks within the derived era) and both sides' year noise in 2013. Whether the DMSP-OLS and the derived series measure the same thing in the same way across 2013 cannot be tested with these data; a systematic difference by brightness would bias the links of a whole fifth (the common error `link_common_sd_<family>` covers only its task-to-task part).

**L03. Aggregates.** The links of units in one fifth share a common error; for a sum or average over many units, the link error does not average out below `link_common_sd_<family>`.

**L04. The other statistics are linked, not tested.** Each statistic other than the two headlines is multiplied by its family's link, fitted on the headline. Its continuity across the seam was not part of the evaluation, and it carries no interval in the panel (the factor exp(±1.96 `link_sd_<family>`) applies to it as to the headline). In the descriptive check no statistic changes more across the seam than in every ordinary window, but that check is not a test with known power. Counts and lit shares cannot be linked and are only in the original dataset; the inequality statistics do not change with a factor, and this dataset computes them on its own images.

**L05. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Corrected by a unit factor of each family (`adj_2017_mean`, `adj_2017_pw`), itself emulated; set to 1 where the emulated total is near 0.

**L06. Zeros.** `ntl_mean_rh` is 0 in 44.0 % of unit-years and `ntl_pw_rh` in 44.5 %; many other statistics more often. Logs drop the zeros, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.

**L07. DMSP-OLS.** Era 1 values are inter-calibrated, blooming-corrected and de-top-coded DMSP-OLS DN: dim places are often 0, values above 63 come from the top-coding correction, and values are integers, so the maximum and the upper percentiles move in steps. The 2009 composite is repaired (METHODS.md §4.1).

**L08. 2024.** The source paper validates the derived series for 1992–2023; 2024 comes from the same model, beyond that span.

**L09. A fixed, modelled people weight.** The people statistics weight by WorldPop 2024 in every year: they describe the light where people live in 2024. WorldPop is itself a model built partly from satellite data, so the weight and the light are not independent.

**L10. The mask moves with water.** Where lakes and reservoirs change, the area of the area statistics changes (`flag_mask_change` in the original dataset). The water mask ends with JRC in 2021 and is carried to 2022–2024.

**L11. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; the area statistics count it fully, and per-person use of light needs care (`flag_light_pc10` in the original dataset).

**L12. Small units.** The smallest unit holds 14 pixels; a few pixels can move its statistics, the maximum and the upper percentiles most.

**L13. Inequality of light is not inequality of income.** The inequality statistics ([INEQUALITY.md](INEQUALITY.md)) describe how light is spread over a unit's land, people and settlements. Where many people live in dark pixels, the people and light-per-person indices mostly measure who has light: in 2024 the rank correlation of `ntl_pw_gini_rh` with the share of people in lit pixels (`pop_share_lit` of the original dataset) across units is −0.96; the `_lit` versions measure inequality among the lit. People in one pixel share its light, so inequality inside a pixel is invisible and every index is a lower bound that depends on the pixel size (30″ (about 928 m)). In the light-per-person view a pixel with a fraction of a person gets a very high value. Light-per-person inequality has tracked income inequality elsewhere, partially; it has not been checked against income in Bolivia.

**L14. A change of satellite changes the spread of light.** Between 2013 and 2014 the sensor changes how light is spread among pixels, not only its level: DMSP-OLS blurs light into dark neighbours and saturates in bright cores, which understates spatial inequality (Zhang, Gibson and Deng 2023), and VIIRS sees dimmer light. No link can undo this: a factor per unit leaves every inequality index unchanged, and this dataset's are computed on its own images with the source's lit pixels. The clusters and the settlement statistics depend on the lit threshold and the sensor most. Compare years within one era; the descriptive seam check covers the menu statistics only.

## 4. Open questions for a later version

1. A test of the links' level for dark units that does not rely on the emulator (for instance, units whose light is known to be stable across 2011–2014).
2. Links fitted for other statistics than the two headlines (a tail statistic, the maximum, does not follow the mean across the seam), with an evaluation written before they are fitted.
