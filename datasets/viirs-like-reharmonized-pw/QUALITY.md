# Quality statement and limitations: VIIRS-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the eight datasets ([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose
criteria were frozen before it ran, and the checks of the build ([AUDIT.md](AUDIT.md)).

## 1. Fitness for use

The common evaluation does not recommend this dataset for any of the three purposes: for each, another VIIRS-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies. By purpose, among the four VIIRS-like datasets:

| purpose | recommended VIIRS-like dataset | this dataset's primary statistic |
|---|---|---|
| levels (C5) | `viirs-like-original-mean` | ρ = 0.613 |
| growth within an era (C4) | `viirs-like-original-mean` | ρ = 0.021 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 fails; C2 power 1.00; ρ = 0.050 |

ρ is the mean within-department Spearman correlation with the census and atlas benchmarks; "recommended" follows the
frozen rules (a dataset is better only if the province-cluster bootstrap interval of the difference excludes 0 after
Holm; ties go to the fewer zeros, then to the simpler dataset). Across the seam, no VIIRS-like dataset passes the gate
(C1 and C2) in version 1.0, so none is recommended.

## 2. Quality dimensions

### 2.1 Completeness

Every unit has a value in every year (11,319 unit-years). The value is 0 (no light measured) in
6.0 % of unit-years (evaluation C7), and the zeros sit in the dark fifths:

| era | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| era 1 (1992–2011) | 35 % | 6 % | 2 % | 0 % | 0 % |
| era 2 (2012–2024) | 9 % | 1 % | 1 % | 0 % | 0 % |

### 2.2 Construction accuracy

The measure is computed in Earth Engine and recomputed by a local twin from the same rasters, masks and unit labels:
0 values of the original VIIRS-like datasets differ by more than 1e-9 (relative).
The reharmonized images, built in Earth Engine from the source assets, reduce to the panel within
9.1e-15 (relative) in every year. Pixel membership follows Earth Engine's
rasterization of the boundaries; it differs from an exact point-in-polygon test by one or two pixels in
91 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations with independent benchmarks (95 % intervals from 2,000 province-cluster
bootstrap draws):

| benchmark | ρ | 95 % interval | units |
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
notebook reports unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression on this measure can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| fifth | 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|
| median Δ ln across the seam | +0.54 | 0.00 | +0.07 | +0.06 | +0.07 | |
| z | 3.5 | −0.3 | −0.4 | −0.1 | −0.2 | 3.3 |
| rank p | 0.038 | 0.577 | 0.654 | 0.808 | 0.923 | 0.038 |

The test fails at the 5 % level. Its power (C2) against an injected seam graded from δ in the darkest fifth
to 0 in the brightest is 0.52, 1.00 and 1.00 for δ = 0.25, 0.5 and 1.0.


### 2.5 Agreement between the two series

The rank correlation of this measure's long changes with those of the other series' reharmonized PW mean ([`dmsp-like-reharmonized-pw`](../dmsp-like-reharmonized-pw/README.md); evaluation C6):
1992-2011: 0.46; 1992-2024: 0.51; 2001-2024: 0.44; 2014-2024: 0.72.

### 2.6 The intervals

- **Placebo seams (C8).** On the backtest tasks, the method's median absolute error is 0.200, against
  0.235 for persistence (assuming no change): it beats the naive baseline.
- **Coverage (C9).** Leaving one task out at a time, the 95 % interval of the emulation error covers
94.5 %, 94.8 %, 95.2 %, 94.4 %, 94.5 % of the held-out errors in fifths 1 to 5 (threshold 90 %).
- **Anchor noise (C10).** The rank correlation of the posterior link with the anchor year's deviation from its
  neighbours, within fifth, is 0.041: the link does not mostly reflect a noisy 2013.

These statements are about the emulation part of the link error. The prior used for units that are not identified
is not tested by them (L01–L02).

### 2.7 Provenance and reproducibility

Every value can be rebuilt from public inputs with the commands of [REPLICATION.md](REPLICATION.md); the Earth Engine
results are cached, so the part after Earth Engine needs no account. Every number in the documents is re-derived by
`verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. A residual seam in the darkest fifth (accepted for 1.0).** Across the seam the darkest fifth still steps by +0.54 log points (z = 3.5), and the gradient between the darkest and brightest fifths remains (z = 3.3). Only 23 of the 69 units of that fifth are identified. The others take a prior estimated from brighter units, and the prior does not depend on how dark a unit is within its group, so their links are likely too small. The owner accepted this at checkpoint 3 (DECISIONS.md D15): the evaluation ran on frozen criteria, and refitting after seeing it would tune the method to the test. It is the first candidate for version 1.1 (a darkness covariate in the prior).


**L02. Links for units that are not identified.** 46 units have no measurable link of their own (in the darkest fifth, 46 of 69). Their link is the prior of their fifth group and department, with the prior's variance: the interval is wide, and the level is extrapolated from brighter units.


**L03. The error model is calibrated on emulation errors.** The intervals carry the emulator's error (calibrated on backtests within era 1) and both sides' year noise in 2013. Whether the reconstruction and the VIIRS series measure the same thing in the same way across 2013 cannot be tested with these data; a systematic difference by brightness would bias the links of a whole fifth (the common error `link_common_sd` covers only its task-to-task part).


**L04. Aggregates.** The links of units in one fifth share a common error; for a sum or average over many units, the link error does not average out below `link_common_sd`.


**L05. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Corrected at the pixel (c0, F); the correction is an estimate.


**L06. Zeros.** 6.0 % of unit-years are 0. Logs drop them, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.


**L07. Nine-month years.** 1992 and 2012 average April–December. 1992 is low against 1993.


**L08. The reconstructed era is partly a model.** The 1992–2011 values were produced by a network trained on 2013 that also sees Landsat reflectance and impervious surface; part of their variation across units comes from land cover rather than light.


**L09. A fixed, modelled weight.** The weight is WorldPop 2024 in every year: the measure is the light where people live in 2024. WorldPop is itself a model built partly from satellite data, so the weight and the light are not independent.


**L10. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; per-person use of light needs care (`flag_light_pc10` in the shared auxiliaries).


**L11. Small units.** The smallest unit holds 59 pixels; a few pixels can move its mean.


## 4. Open questions for version 1.1

1. A prior that depends on a unit's darkness within its group (L01).
2. A test of the link's level for dark units that does not rely on the emulator (for instance, units whose light is known to be
   stable across 2011–2014).
