# Quality statement and limitations: VIIRS-like, original, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · **QUALITY** · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

What this dataset is good for, how well its construction and its signal were checked, and what it cannot do. The
evidence is the common evaluation of the eight datasets ([`evaluation/`](../../evaluation/RECOMMENDATION.md)), whose
criteria were frozen before it ran, and the checks of the build ([AUDIT.md](AUDIT.md)).

## 1. Fitness for use

The common evaluation does not recommend this dataset for any of the three purposes: for each, another VIIRS-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies. By purpose, among the four VIIRS-like datasets:

| purpose | recommended VIIRS-like dataset | this dataset's primary statistic |
|---|---|---|
| levels (C5) | `viirs-like-original-mean` | ρ = 0.619 |
| growth within an era (C4) | `viirs-like-original-mean` | ρ = 0.021 |
| growth across the seam (C1, C2, then C3) | none recommended | C1 fails; C2 power 1.00; ρ = 0.063 |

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
| era 2 (2012–2024) | 9 % | 1 % | 0 % | 0 % | 0 % |

### 2.2 Construction accuracy

The measure is computed in Earth Engine and recomputed by a local twin from the same rasters, masks and unit labels:
0 values of the original VIIRS-like datasets differ by more than 1e-9 (relative).
 Pixel membership follows Earth Engine's
rasterization of the boundaries; it differs from an exact point-in-polygon test by one or two pixels in
91 units (METHODS.md §3.1).

### 2.3 External validity: the benchmarks

Within-department Spearman correlations with independent benchmarks (95 % intervals from 2,000 province-cluster
bootstrap draws):

| benchmark | ρ | 95 % interval | units |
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
notebook reports unit trends and their residual spread). A weak correlation with census change does not show that
the light change is wrong, but it limits what a growth regression on this measure can be expected to recover.

### 2.4 Temporal comparability: the seam

Evaluation C1 standardizes the median change across the seam, by fifth, against ordinary windows of the same length
inside an era (z: distance from their median in units of their median absolute deviation; p: its rank among them):

| fifth | 1 | 2 | 3 | 4 | 5 | gradient 1 − 5 |
|---|---|---|---|---|---|---|
| median Δ ln across the seam | +5.51 | +1.78 | +0.67 | +0.43 | +0.36 | |
| z | 38.9 | 19.1 | 4.3 | 3.1 | 2.5 | 32.3 |
| rank p | 0.038 | 0.038 | 0.038 | 0.038 | 0.077 | 0.038 |

The test fails at the 5 % level. Its power (C2) against an injected seam graded from δ in the darkest fifth
to 0 in the brightest is 0.64, 1.00 and 1.00 for δ = 0.25, 0.5 and 1.0.


### 2.5 Agreement between the two series

The rank correlation of this measure's long changes with those of the other series' original PW mean ([`dmsp-like-original-pw`](../dmsp-like-original-pw/README.md); evaluation C6):
1992-2011: 0.46; 1992-2024: 0.58; 2001-2024: 0.63; 2014-2024: 0.70.


### 2.7 Provenance and reproducibility

Every value can be rebuilt from public inputs with the commands of [REPLICATION.md](REPLICATION.md); the Earth Engine
results are cached, so the part after Earth Engine needs no account. Every number in the documents is re-derived by
`verify_claims.py` ([CLAIMS.md](CLAIMS.md)).

## 3. Limitations register

**L01. The seam.** VIIRS-like changes satellite between 2011 and 2013, and the change depends on brightness (§2.4). Changes across the seam are not growth; a unit fixed effect does not remove a brightness-dependent break. Use growth within an era, or a reharmonized dataset with its interval.


**L02. The January 2017 step.** The VIIRS input changed in January 2017; dim units step up. Not corrected: use a dummy for 2017–2024, or windows that do not cross 2017.


**L03. Zeros.** 6.0 % of unit-years are 0. Logs drop them, so a log growth rate uses a selected sample; a constant added before the log makes the result depend on the constant.


**L04. Nine-month years.** 1992 and 2012 average April–December. 1992 is low against 1993.


**L05. The reconstructed era is partly a model.** The 1992–2011 values were produced by a network trained on 2013 that also sees Landsat reflectance and impervious surface; part of their variation across units comes from land cover rather than light.


**L06. A fixed, modelled weight.** The weight is WorldPop 2024 in every year: the measure is the light where people live in 2024. WorldPop is itself a model built partly from satellite data, so the weight and the light are not independent.


**L07. Light without residents.** Industrial sites, mines, gas fields, airports and roads emit light; per-person use of light needs care (`flag_light_pc10` in the shared auxiliaries).


**L08. Small units.** The smallest unit holds 59 pixels; a few pixels can move its mean.


## 4. Open questions for version 1.1

1. Whether a brightness-dependent correction of the seam can be validated without the emulator (the reharmonized
   datasets' approach).
