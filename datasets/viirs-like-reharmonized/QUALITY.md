# Quality statement and limitations: VIIRS-like, reharmonized (NTL4Bolivia 2.2)

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the plain mean and the PW mean of the four datasets
([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose criteria were frozen before it ran, the checks of the build
([AUDIT.md](AUDIT.md)) and, for the other statistics, the checks of their computation and a descriptive look at the
seam (§2.7).

## 1. Fitness for use

- The common evaluation does not recommend the plain mean of this dataset (`ntl_mean_rh`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.
- The common evaluation does not recommend the PW mean of this dataset (`ntl_pw_rh`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

By purpose, among the four evaluated VIIRS-like series:

| purpose | recommended VIIRS-like series | `ntl_mean_rh` here | `ntl_pw_rh` here |
|---|---|---|---|
| levels (C5) | `viirs-like-original/ntl_mean` | ρ = 0.654 | ρ = 0.613 |
| growth within an era (C4) | `viirs-like-original/ntl_mean` | ρ = 0.019 | ρ = 0.021 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 passes; C2 power 0.64; ρ = 0.025 | C1 fails; C2 power 1.00; ρ = 0.050 |

ρ is the mean within-department Spearman correlation with the census and atlas benchmarks; "recommended" follows the
frozen rules (a series is better only if the province-cluster bootstrap interval of the difference excludes 0 after
Holm; ties go to the fewer zeros, then to the simpler series). Across the seam, no VIIRS-like series passes the gate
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
| `ntl_mean_rh` (3.7 % overall) | era 1 (1992–2011) | 19 % | 4 % | 2 % | 0 % | 0 % |
| | era 2 (2012–2024) | 9 % | 1 % | 0 % | 0 % | 0 % |
| `ntl_pw_rh` (6.0 % overall) | era 1 (1992–2011) | 35 % | 6 % | 2 % | 0 % | 0 % |
| | era 2 (2012–2024) | 9 % | 1 % | 1 % | 0 % | 0 % |

Many other statistics are 0 more often: the minimum and the lower percentiles of land pixels are 0 in most units
([DATA_GUIDE.md §7.3](DATA_GUIDE.md#73-statistics-that-say-little-about-most-units)).

### 2.2 Construction accuracy

Every statistic is computed exactly over the unit's member pixels by the local zonal engine and checked three ways
(METHODS.md §3.4–3.5): against Earth Engine (0 values of the 1.0 statistics of the original VIIRS-like
dataset differ by more than 1e-9; the minimum, the maximum and the SDs within
9.4e-12), against an independent implementation (every statistic, unit,
department and year: passes; the inequality statistics within
9.8e-14), and through a JavaScript twin of the Earth Engine graph.
The reharmonized images, built in Earth Engine from the source assets, reduce to the panel's linked headlines within
6.3e-14 (mean link) and 9.1e-15 (PW link), in every year. Pixel
membership follows Earth Engine's rasterization of the boundaries; it differs from an exact point-in-polygon test by
one or two pixels in 91 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations of the two evaluated statistics with independent benchmarks (95 % intervals
from 2,000 province-cluster bootstrap draws):

| `ntl_mean_rh`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.670 | 0.587 to 0.735 | 324 |
| level: asset_index 2012 | 0.663 | 0.559 to 0.743 | 325 |
| level: asset_index 2024 | 0.594 | 0.490 to 0.686 | 339 |
| level: elec_rate 2001 | 0.703 | 0.615 to 0.771 | 324 |
| level: elec_rate 2012 | 0.653 | 0.557 to 0.725 | 325 |
| level: elec_rate 2024 | 0.563 | 0.466 to 0.652 | 339 |
| level: ids 2012 | 0.533 | 0.413 to 0.633 | 325 |
| level: ids 2024 | 0.496 | 0.367 to 0.609 | 339 |
| level: ln_pop_density 2001 | 0.696 | 0.604 to 0.768 | 324 |
| level: ln_pop_density 2012 | 0.775 | 0.692 to 0.835 | 325 |
| level: ln_pop_density 2024 | 0.854 | 0.805 to 0.891 | 339 |
| change within an era: elec_rate 1992-2001 | 0.129 | 0.008 to 0.248 | 319 |
| change within an era: ln_pop_census 1992-2001 | −0.090 | −0.188 to 0.014 | 319 |
| change across the seam: asset_index 2001-2012 | 0.089 | −0.028 to 0.191 | 309 |
| change across the seam: elec_rate 2001-2012 | 0.063 | −0.064 to 0.186 | 309 |
| change across the seam: ln_pop_census 2001-2012 | −0.076 | −0.194 to 0.042 | 309 |

| `ntl_pw_rh`: benchmark | ρ | 95 % interval | units |
|---|---|---|---|
| level: asset_index 2001 | 0.755 | 0.684 to 0.807 | 314 |
| level: asset_index 2012 | 0.743 | 0.655 to 0.810 | 325 |
| level: asset_index 2024 | 0.741 | 0.657 to 0.812 | 339 |
| level: elec_rate 2001 | 0.710 | 0.640 to 0.765 | 314 |
| level: elec_rate 2012 | 0.658 | 0.565 to 0.731 | 325 |
| level: elec_rate 2024 | 0.573 | 0.457 to 0.673 | 339 |
| level: ids 2012 | 0.624 | 0.514 to 0.719 | 325 |
| level: ids 2024 | 0.576 | 0.465 to 0.680 | 339 |
| level: ln_pop_density 2001 | 0.430 | 0.321 to 0.531 | 314 |
| level: ln_pop_density 2012 | 0.459 | 0.327 to 0.563 | 325 |
| level: ln_pop_density 2024 | 0.472 | 0.349 to 0.572 | 339 |
| change within an era: elec_rate 1992-2001 | 0.120 | −0.007 to 0.241 | 304 |
| change within an era: ln_pop_census 1992-2001 | −0.079 | −0.185 to 0.019 | 304 |
| change across the seam: asset_index 2001-2012 | 0.048 | −0.077 to 0.165 | 302 |
| change across the seam: elec_rate 2001-2012 | 0.154 | 0.022 to 0.271 | 302 |
| change across the seam: ln_pop_census 2001-2012 | −0.053 | −0.185 to 0.081 | 302 |

Levels track the census and the atlas far better than changes do. Census changes span nine to twelve years and are
themselves measured with error, and the change of one unit's light between two years is noisy (the validation
notebooks report unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| statistic | | fifth 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|---|
| `ntl_mean_rh` | median Δ ln across the seam | +0.20 | +0.04 | +0.06 | +0.03 | +0.17 | |
| | z | 1.8 | −0.1 | −0.7 | −1.0 | 0.8 | 1.2 |
| | rank p | 0.192 | 0.808 | 0.462 | 0.346 | 0.462 | 0.269 |
| `ntl_pw_rh` | median Δ ln across the seam | +0.54 | 0.00 | +0.07 | +0.06 | +0.07 | |
| | z | 3.5 | −0.3 | −0.4 | −0.1 | −0.2 | 3.3 |
| | rank p | 0.038 | 0.577 | 0.654 | 0.808 | 0.923 | 0.038 |

For the plain mean the test passes at the 5 % level. Its power (C2) against an injected seam graded from δ in the
darkest fifth to 0 in the brightest is 0.20, 0.64 and 1.00 for δ = 0.25, 0.5 and 1.0.
At δ = 0.5 that is below the 0.80 the evaluation requires: with 25 ordinary windows, the test cannot tell a seam
of that size from noise, so a pass is not evidence of continuity.

For the PW mean the test fails at the 5 % level. Its power (C2) against an injected seam graded from δ in the
darkest fifth to 0 in the brightest is 0.52, 1.00 and 1.00 for δ = 0.25, 0.5 and 1.0.


### 2.5 Agreement between the two series

The rank correlation of each evaluated statistic's long changes with those of the same statistic of the other
series' reharmonized dataset ([`dmsp-like-reharmonized`](../dmsp-like-reharmonized/README.md); evaluation C6):
- `ntl_mean_rh`: 1992-2011: 0.61; 1992-2024: 0.59; 2001-2024: 0.64; 2014-2024: 0.83.
- `ntl_pw_rh`: 1992-2011: 0.46; 1992-2024: 0.51; 2001-2024: 0.44; 2014-2024: 0.72.

### 2.6 The intervals

**The plain mean (`ntl_mean_rh`, the mean link).**
- **Placebo seams (C8).** On the backtest tasks, the method's median absolute error is 0.172, against
  0.231 for persistence (assuming no change): it beats the naive baseline.
- **Coverage (C9).** Leaving one task out at a time, the 95 % interval of the emulation error covers
  94.3 %, 95.1 %, 95.0 %, 95.0 %, 94.6 % of the held-out errors in fifths 1 to 5 (threshold 90 %).
- **Anchor noise (C10).** The rank correlation of the posterior link with the anchor year's deviation from its
  neighbours, within fifth, is 0.080: the link does not mostly reflect a noisy 2013.

**The PW mean (`ntl_pw_rh`, the PW link).**
- **Placebo seams (C8).** On the backtest tasks, the method's median absolute error is 0.200, against
  0.235 for persistence (assuming no change): it beats the naive baseline.
- **Coverage (C9).** Leaving one task out at a time, the 95 % interval of the emulation error covers
  94.5 %, 94.8 %, 95.2 %, 94.4 %, 94.5 % of the held-out errors in fifths 1 to 5 (threshold 90 %).
- **Anchor noise (C10).** The rank correlation of the posterior link with the anchor year's deviation from its
  neighbours, within fifth, is 0.041: the link does not mostly reflect a noisy 2013.

These statements are about the emulation part of the link error. The prior used for units that are not identified
is not tested by them (§3).

### 2.7 The statistics that were not evaluated

The frozen evaluation judged only the plain mean and the PW mean (amendment 1 of the criteria). For the other
78 statistics (the pixel counts and the population that weight the aggregates aside) what is known is:
- **Their computation is exact and checked** (§2.2): an observed pixel value for the minimum, the percentiles and the
  maximum; the SDs, the CV, the Gini and the other inequality statistics against an independent implementation.
- **Many say little about most units**: the minimum and the lower percentiles of land pixels are 0 in most units, and
  the dashboard offers only the statistics that vary ([DATA_GUIDE.md §7.3](DATA_GUIDE.md#73-statistics-that-say-little-about-most-units)).
- **At the seam** (2011 to 2013), a descriptive check sets the median log change across it of the main statistics that scale with light against the
  25 ordinary windows of the same length ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam)):
  `ntl_max` and `ntl_sd` change more across the seam than in any ordinary window;
  `ntl_mean`, `ntl_sum`, `ntl_pw`, `ntl_pw_p90` and `ntl_pw_sd` stay within the ordinary range (|z| < 2).
  The links bring `ntl_pw`, `ntl_pw_p90` and `ntl_pw_sd`, beyond every ordinary window in [`viirs-like-original`](../viirs-like-original/QUALITY.md), within the
  ordinary range.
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

**L01. A residual seam in the darkest fifth of the PW mean (accepted in 1.0, unchanged in 2.2).** Across the seam the darkest fifth of `ntl_pw_rh` still steps by +0.54 log points (z = 3.5), and the gradient between the darkest and brightest fifths remains (z = 3.3). Only 23 of the 69 units of that fifth have an identified PW link. The others take a prior estimated from brighter units, and the prior does not depend on how dark a unit is within its group, so their links are likely too small. The owner accepted this at checkpoint 3 of version 1.0 (DECISIONS.md D15): the evaluation ran on frozen criteria, and refitting after seeing it would tune the method to the test. Version 2.2 keeps the 1.0 links unchanged. The people statistics of this dataset share the PW link, and with it this seam.

**L02. Links for units that are not identified.** 34 units have no measurable mean link of their own and 46 no PW link (in the darkest fifth, 34 and 46 of 69). Their link is the prior of their fifth group and department, with the prior's variance: the interval is wide, and the level is extrapolated from brighter units.

**L03. The error model is calibrated on emulation errors.** The intervals carry the emulator's error (calibrated on backtests within era 1) and both sides' year noise in 2013. Whether the reconstruction and the VIIRS series measure the same thing in the same way across 2013 cannot be tested with these data; a systematic difference by brightness would bias the links of a whole fifth (the common error `link_common_sd_<family>` covers only its task-to-task part).

**L04. Aggregates.** The links of units in one fifth share a common error; for a sum or average over many units, the link error does not average out below `link_common_sd_<family>`.

**L05. The other statistics are linked, not tested.** Each statistic other than the two headlines is multiplied by its family's link, fitted on the headline. Its continuity across the seam was not part of the evaluation, and it carries no interval in the panel (the factor exp(±1.96 `link_sd_<family>`) applies to it as to the headline). In the descriptive check, `ntl_max` and `ntl_sd` change more across the seam than in any ordinary window: do not read their change across the seam as growth. Counts and lit shares cannot be linked and are only in the original dataset; the inequality statistics do not change with a factor, and this dataset computes them on its own images.

**L06. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Corrected at the pixel (c0, F); the correction is an estimate.

**L07. Zeros.** `ntl_mean_rh` is 0 in 3.7 % of unit-years and `ntl_pw_rh` in 6.0 %; many other statistics more often. Logs drop the zeros, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.

**L08. Nine-month years.** 1992 and 2012 average April–December. 1992 is low against 1993.

**L09. The reconstructed era is partly a model.** The 1992–2011 values were produced by a network trained on 2013 that also sees Landsat reflectance and impervious surface; part of their variation across units comes from land cover rather than light, and the network's output need not reproduce the spread or the extremes of a unit's pixels as VIIRS records them.

**L10. A fixed, modelled people weight.** The people statistics weight by WorldPop 2024 in every year: they describe the light where people live in 2024. WorldPop is itself a model built partly from satellite data, so the weight and the light are not independent.

**L11. The mask moves with water.** Where lakes and reservoirs change, the area of the area statistics changes (`flag_mask_change` in the original dataset). The water mask ends with JRC in 2021 and is carried to 2022–2024.

**L12. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; the area statistics count it fully, and per-person use of light needs care (`flag_light_pc10` in the original dataset).

**L13. Small units.** The smallest unit holds 59 pixels; a few pixels can move its statistics, the maximum and the upper percentiles most.

**L14. Inequality of light is not inequality of income.** The inequality statistics ([INEQUALITY.md](INEQUALITY.md)) describe how light is spread over a unit's land, people and settlements. Where many people live in dark pixels, the people and light-per-person indices mostly measure who has light: in 2024 the rank correlation of `ntl_pw_gini_rh` with the share of people in lit pixels (`pop_share_lit` of the original dataset) across units is −0.92; the `_lit` versions measure inequality among the lit. People in one pixel share its light, so inequality inside a pixel is invisible and every index is a lower bound that depends on the pixel size (15″ (about 464 m)). In the light-per-person view a pixel with a fraction of a person gets a very high value. Light-per-person inequality has tracked income inequality elsewhere, partially; it has not been checked against income in Bolivia.

**L15. A change of satellite changes the spread of light.** Between 2011 and 2013 the sensor changes how light is spread among pixels, not only its level: DMSP-OLS blurs light into dark neighbours and saturates in bright cores, which understates spatial inequality (Zhang, Gibson and Deng 2023), and VIIRS sees dimmer light. No link can undo this: a factor per unit leaves every inequality index unchanged, and this dataset's are computed on its own images with the source's lit pixels. The clusters and the settlement statistics depend on the lit threshold and the sensor most. Compare years within one era; the descriptive seam check covers the menu statistics only.

## 4. Open questions for a later version

1. A PW link whose prior depends on a unit's darkness within its group (the residual seam of the PW mean, §3).
2. A test of the links' level for dark units that does not rely on the emulator (for instance, units whose light is known to be stable across 2011–2014).
3. Links fitted for other statistics than the two headlines (a tail statistic, the maximum, does not follow the mean across the seam), with an evaluation written before they are fitted.
