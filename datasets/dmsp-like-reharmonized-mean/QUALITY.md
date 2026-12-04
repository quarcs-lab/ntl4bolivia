# Quality statement and limitations: DMSP-like, reharmonized, plain mean (NTL4Bolivia 1.0)

`dmsp-like-reharmonized-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the eight datasets ([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose
criteria were frozen before it ran, and the checks of the build ([AUDIT.md](AUDIT.md)).

## 1. Fitness for use

The common evaluation does not recommend this dataset for any of the three purposes: for each, another DMSP-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies. By purpose, among the four DMSP-like datasets:

| purpose | recommended DMSP-like dataset | this dataset's primary statistic |
|---|---|---|
| levels (C5) | `dmsp-like-original-mean` | ρ = 0.664 |
| growth within an era (C4) | `dmsp-like-original-mean` | ρ = 0.149 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 passes; C2 power 0.10; ρ = 0.198 |

ρ is the mean within-department Spearman correlation with the census and atlas benchmarks; "recommended" follows the
frozen rules (a dataset is better only if the province-cluster bootstrap interval of the difference excludes 0 after
Holm; ties go to the fewer zeros, then to the simpler dataset). Across the seam, no DMSP-like dataset passes the gate
(C1 and C2) in version 1.0, so none is recommended.

## 2. Quality dimensions

### 2.1 Completeness

Every unit has a value in every year (11,319 unit-years). The value is 0 (no light measured) in
44.0 % of unit-years (evaluation C7), and the zeros sit in the dark fifths:

| era | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| era 1 (1992–2013) | 99 % | 86 % | 54 % | 17 % | 2 % |
| era 2 (2014–2024) | 87 % | 43 % | 11 % | 3 % | 0 % |

### 2.2 Construction accuracy

The measure is computed in Earth Engine and recomputed by a local twin from the same rasters, masks and unit labels:
0 values of the original DMSP-like datasets differ by more than 1e-9 (relative).
The reharmonized images, built in Earth Engine from the source assets, reduce to the panel within
1.5e-14 (relative) in every year. Pixel membership follows Earth Engine's
rasterization of the boundaries; it differs from an exact point-in-polygon test by one or two pixels in
49 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations with independent benchmarks (95 % intervals from 2,000 province-cluster
bootstrap draws):

| benchmark | ρ | 95 % interval | units |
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

Levels track the census and the atlas far better than changes do. Census changes span nine to twelve years and are
themselves measured with error, and the change of one unit's light between two years is noisy (the validation
notebook reports unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression on this measure can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| fifth | 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|
| median Δ ln across the seam | n/a | +0.73 | +0.18 | +0.12 | +0.09 | |
| z | n/a | 2.6 | 0.3 | 0.2 | 0.7 | n/a |
| rank p | n/a | 0.097 | 0.806 | 0.774 | 0.516 | n/a |

The test passes at the 5 % level. Its power (C2) against an injected seam graded from δ in the darkest fifth
to 0 in the brightest is 0.10, 0.10 and 0.20 for δ = 0.25, 0.5 and 1.0.
At δ = 0.5 that is below the 0.80 the evaluation requires: with 30 ordinary windows and few lit units in the dark fifths, the test cannot tell a seam
of that size from noise, so a pass is not evidence of continuity.

### 2.5 Agreement between the two series

The rank correlation of this measure's long changes with those of the other series' reharmonized plain mean ([`viirs-like-reharmonized-mean`](../viirs-like-reharmonized-mean/README.md); evaluation C6):
1992-2011: 0.61; 1992-2024: 0.59; 2001-2024: 0.64; 2014-2024: 0.83.

### 2.6 The intervals

- **Placebo seams (C8).** On the backtest tasks, the method's median absolute error is 0.071, against
  0.135 for persistence (assuming no change): it beats the naive baseline.
- **Coverage (C9).** Leaving one task out at a time, the 95 % interval of the emulation error covers
93.6 %, 94.6 %, 94.9 %, 94.2 %, 94.9 % of the held-out errors in fifths 1 to 5 (threshold 90 %).
- **Anchor noise (C10).** The rank correlation of the posterior link with the anchor year's deviation from its
  neighbours, within fifth, is 0.032: the link does not mostly reflect a noisy 2013.

These statements are about the emulation part of the link error. The prior used for units that are not identified
is not tested by them (L01–L02).

### 2.7 Provenance and reproducibility

Every value can be rebuilt from public inputs with the commands of [REPLICATION.md](REPLICATION.md); the Earth Engine
results are cached, so the part after Earth Engine needs no account. Every number in the documents is re-derived by
`verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. Links for units that are not identified.** 155 units have no measurable link of their own (in the darkest fifth, 69 of 69). Their link is the prior of their fifth group and department, with the prior's variance: the interval is wide, and the level is extrapolated from brighter units.


**L02. The error model is calibrated on emulation errors.** The intervals carry the emulator's error (calibrated on tasks within the derived era) and both sides' year noise in 2013. Whether the DMSP-OLS and the derived series measure the same thing in the same way across 2013 cannot be tested with these data; a systematic difference by brightness would bias the links of a whole fifth (the common error `link_common_sd` covers only its task-to-task part).


**L03. Aggregates.** The links of units in one fifth share a common error; for a sum or average over many units, the link error does not average out below `link_common_sd`.


**L04. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Corrected by a unit factor (`adj_2017`), itself emulated; set to 1 where the emulated total is near 0.


**L05. Zeros.** 44.0 % of unit-years are 0. Logs drop them, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.


**L06. DMSP-OLS.** Era 1 values are inter-calibrated, blooming-corrected and de-top-coded DMSP-OLS DN: dim places are often 0, and values above 63 come from the top-coding correction. The 2009 composite is repaired (METHODS.md §4.1).


**L07. 2024.** The source paper validates the derived series for 1992–2023; 2024 comes from the same model, beyond that span.


**L08. The mask moves with water.** Where lakes and reservoirs change, the averaged area changes (`flag_mask_change` in the original dataset). The water mask ends with JRC in 2021 and is carried to 2022–2024.


**L09. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; per-person use of light needs care (`flag_light_pc10` in the shared auxiliaries).


**L10. Small units.** The smallest unit holds 14 pixels; a few pixels can move its mean.


## 4. Open questions for version 1.1

1. A test of the link's level for dark units that does not rely on the emulator (for instance, units whose light is known to be
   stable across 2011–2014).
