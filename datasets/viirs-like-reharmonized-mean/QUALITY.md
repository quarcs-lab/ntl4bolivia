# Quality statement and limitations: VIIRS-like, reharmonized, plain mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the eight datasets ([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose
criteria were frozen before it ran, and the checks of the build ([AUDIT.md](AUDIT.md)).

## 1. Fitness for use

The common evaluation does not recommend this dataset for any of the three purposes: for each, another VIIRS-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies. By purpose, among the four VIIRS-like datasets:

| purpose | recommended VIIRS-like dataset | this dataset's primary statistic |
|---|---|---|
| levels (C5) | `viirs-like-original-mean` | ρ = 0.654 |
| growth within an era (C4) | `viirs-like-original-mean` | ρ = 0.019 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 passes; C2 power 0.64; ρ = 0.025 |

ρ is the mean within-department Spearman correlation with the census and atlas benchmarks; "recommended" follows the
frozen rules (a dataset is better only if the province-cluster bootstrap interval of the difference excludes 0 after
Holm; ties go to the fewer zeros, then to the simpler dataset). Across the seam, no VIIRS-like dataset passes the gate
(C1 and C2) in version 1.0, so none is recommended.

## 2. Quality dimensions

### 2.1 Completeness

Every unit has a value in every year (11,319 unit-years). The value is 0 (no light measured) in
3.7 % of unit-years (evaluation C7), and the zeros sit in the dark fifths:

| era | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| era 1 (1992–2011) | 19 % | 4 % | 2 % | 0 % | 0 % |
| era 2 (2012–2024) | 9 % | 1 % | 0 % | 0 % | 0 % |

### 2.2 Construction accuracy

The measure is computed in Earth Engine and recomputed by a local twin from the same rasters, masks and unit labels:
0 values of the original VIIRS-like datasets differ by more than 1e-9 (relative).
The reharmonized images, built in Earth Engine from the source assets, reduce to the panel within
6.3e-14 (relative) in every year. Pixel membership follows Earth Engine's
rasterization of the boundaries; it differs from an exact point-in-polygon test by one or two pixels in
91 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations with independent benchmarks (95 % intervals from 2,000 province-cluster
bootstrap draws):

| benchmark | ρ | 95 % interval | units |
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

Levels track the census and the atlas far better than changes do. Census changes span nine to twelve years and are
themselves measured with error, and the change of one unit's light between two years is noisy (the validation
notebook reports unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression on this measure can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| fifth | 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|
| median Δ ln across the seam | +0.20 | +0.04 | +0.06 | +0.03 | +0.17 | |
| z | 1.8 | −0.1 | −0.7 | −1.0 | 0.8 | 1.2 |
| rank p | 0.192 | 0.808 | 0.462 | 0.346 | 0.462 | 0.269 |

The test passes at the 5 % level. Its power (C2) against an injected seam graded from δ in the darkest fifth
to 0 in the brightest is 0.20, 0.64 and 1.00 for δ = 0.25, 0.5 and 1.0.
At δ = 0.5 that is below the 0.80 the evaluation requires: with 25 ordinary windows, the test cannot tell a seam
of that size from noise, so a pass is not evidence of continuity.

### 2.5 Agreement between the two series

The rank correlation of this measure's long changes with those of the other series' reharmonized plain mean ([`dmsp-like-reharmonized-mean`](../dmsp-like-reharmonized-mean/README.md); evaluation C6):
1992-2011: 0.61; 1992-2024: 0.59; 2001-2024: 0.64; 2014-2024: 0.83.

### 2.6 The intervals

- **Placebo seams (C8).** On the backtest tasks, the method's median absolute error is 0.172, against
  0.231 for persistence (assuming no change): it beats the naive baseline.
- **Coverage (C9).** Leaving one task out at a time, the 95 % interval of the emulation error covers
94.3 %, 95.1 %, 95.0 %, 95.0 %, 94.6 % of the held-out errors in fifths 1 to 5 (threshold 90 %).
- **Anchor noise (C10).** The rank correlation of the posterior link with the anchor year's deviation from its
  neighbours, within fifth, is 0.080: the link does not mostly reflect a noisy 2013.

These statements are about the emulation part of the link error. The prior used for units that are not identified
is not tested by them (L01–L02).

### 2.7 Provenance and reproducibility

Every value can be rebuilt from public inputs with the commands of [REPLICATION.md](REPLICATION.md); the Earth Engine
results are cached, so the part after Earth Engine needs no account. Every number in the documents is re-derived by
`verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. Links for units that are not identified.** 34 units have no measurable link of their own (in the darkest fifth, 34 of 69). Their link is the prior of their fifth group and department, with the prior's variance: the interval is wide, and the level is extrapolated from brighter units.


**L02. The error model is calibrated on emulation errors.** The intervals carry the emulator's error (calibrated on backtests within era 1) and both sides' year noise in 2013. Whether the reconstruction and the VIIRS series measure the same thing in the same way across 2013 cannot be tested with these data; a systematic difference by brightness would bias the links of a whole fifth (the common error `link_common_sd` covers only its task-to-task part).


**L03. Aggregates.** The links of units in one fifth share a common error; for a sum or average over many units, the link error does not average out below `link_common_sd`.


**L04. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Corrected at the pixel (c0, F); the correction is an estimate.


**L05. Zeros.** 3.7 % of unit-years are 0. Logs drop them, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.


**L06. Nine-month years.** 1992 and 2012 average April–December. 1992 is low against 1993.


**L07. The reconstructed era is partly a model.** The 1992–2011 values were produced by a network trained on 2013 that also sees Landsat reflectance and impervious surface; part of their variation across units comes from land cover rather than light.


**L08. The mask moves with water.** Where lakes and reservoirs change, the averaged area changes (`flag_mask_change` in the original dataset). The water mask ends with JRC in 2021 and is carried to 2022–2024.


**L09. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; per-person use of light needs care (`flag_light_pc10` in the shared auxiliaries).


**L10. Small units.** The smallest unit holds 59 pixels; a few pixels can move its mean.


## 4. Open questions for version 1.1

1. A test of the link's level for dark units that does not rely on the emulator (for instance, units whose light is known to be
   stable across 2011–2014).
