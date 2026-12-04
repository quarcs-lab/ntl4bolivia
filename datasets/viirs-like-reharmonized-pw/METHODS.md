# Methods: VIIRS-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

`ntl_pw_rh` is the population-weighted mean of the VIIRS-like light value over the 15″ (about 464 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year), for Bolivia's 343 municipalities and indigenous territories, every
year 1992–2024. It is the reharmonized version of [`viirs-like-original-pw`](../viirs-like-original-pw/README.md): era 1 (1992–2011) is
multiplied, unit by unit, by a link that puts it on the scale of era 2 (2012–2024), and era 2 is corrected at the pixel
for the January 2017 input step. §3 describes the construction it shares with the original datasets; §4 the
reharmonization; §5 the checks; §6 the pixel products.

The eight datasets of NTL4Bolivia cross two light series (VIIRS-like, DMSP-like), two aggregations (plain mean,
population-weighted mean) and two treatments of the seam between satellite eras (original, reharmonized). All eight
come from one pipeline (`pipelines/`), are evaluated on one set of criteria frozen before the run
([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)), and share units, fifths and benchmarks
(`datasets/_shared/`).

## 2. Data sources

| input | source | Earth Engine asset |
|---|---|---|
| light | Cheng et al. (2026), VIIRS-like, 15″ (about 464 m), nW/cm²/sr, 1992–2024 | `projects/ee-carlosmendez777/assets/viirs_like_annual` |
| boundaries | SDSN Bolivia 2025, 343 units | `projects/ee-carlosmendez777/assets/bolivia/bolivia343` |
| population | WorldPop R2025A, 100 m, constrained, v1; 2024 (2015–2024 for the check column) | `WorldPop/GP/100m/R2025A/v1/pop` |
| auxiliary light | the DMSP-like series (Chiovelli et al., 2026), resampled to 15″, drives the emulator (§4.2) | `projects/ee-carlosmendez777/assets/dmsp_like_econ` |

The light series are described in [DATA_GUIDE.md §5](DATA_GUIDE.md#5-the-sources). The census, atlas and GDP
benchmarks (`datasets/_shared/`) are built by `pipelines/benchmarks/build_bolivia343_benchmarks.py` from INE and SDSN
files; they enter the evaluation and the notebooks, never the measure.

## 3. Construction

### 3.1 The grid and the units

Everything is computed on the light source's own grid (15″ (about 464 m)), with `crs` and `crsTransform` pinned in every
Earth Engine call. A pixel belongs to the unit that contains its centre. Earth Engine rasterizes polygon edges in its
own way: compared with an exact point-in-polygon test, 91 units gain or lose one or two pixels whose
centres lie within about half a metre of an edge (5,222,026 pixels in all, against
5,222,030 exactly). The local twin uses Earth Engine's assignment
(`datasets/_shared/rasters/units_ee_15s.tif`), reproduced from five pixel-index fingerprints per unit
(`pipelines/ee/membership.py`), so the two count the same pixels. No unit is left without pixels: the smallest
holds 59.

### 3.2 The population weight

WorldPop R2025A 2024 (100 m) is summed onto the light grid: each WorldPop cell's population goes to the light pixel(s)
it overlaps, split by area where a cell straddles a pixel edge (`reduceResolution` with the sum reducer, weights by
area). The result, people per light pixel, is computed in Earth Engine, checked against a local block sum of the
committed WorldPop raster, and shipped (`datasets/_shared/rasters/pop2024_15s.tif`). WorldPop 2024 in Earth
Engine equals the committed raster cell by cell (probe P3).

### 3.3 The population-weighted mean

`ntl_pw` = Σ wᵢ xᵢ / Σ wᵢ over the pixels whose centre is in the unit, w the 2024 people per pixel and x the light
value (0 where dark). No water or salt mask: unpopulated pixels have no weight. In Earth Engine:
`ee.Reducer.mean().splitWeights()` on the image [light, people]. The weight is the same in every year, so the measure
moves only with light. The check column `ntl_pw_tv` uses the same year's WorldPop (2015–2024).

### 3.4 Earth Engine, the local twin and the JavaScript twin

Each (series, year) is one `reduceRegions` call over the 343 units, at the source's scale, its result cached as JSON
in `datasets/_shared/ee_exports/viirs-like/<year>.json`, so that everything downstream of Earth Engine rebuilds without
credentials. A local twin (`pipelines/lib/aggregate.py`) recomputes every value from the source rasters, the shipped
masks and labels; the panels are assembled only if every value agrees within 1e-9 (relative) and every count exactly.
The same graph written in JavaScript (`pipelines/ee/ntl_bolivia343.js`) runs in the Code Editor and under Node; it must
reproduce the Python results within 1e-12 (relative) and give the same units and fields. Over the 66 series-years
the largest difference is 4.6e-16, the last bit or two of a double.

## 4. Reharmonization

### 4.1 Pixel corrections

**The January 2017 offset.** In January 2017 the VIIRS input of the source changed, and dim pixels stepped up by a
roughly constant amount. The offset c0 is estimated on the pixels whose centre is in a unit, from split-year trend fits
with a break in 2017, over bins of brightness identified by placebo breaks (2015, 2020): c0 =
0.085191 nW (the legacy package: 0.085249; the difference comes from the 2.0 membership).
From 2017, V* = max(V − c0, 0) where V > 0.

**The common floor.** From 2012, values below F = 0.18 nW are set to 0 in every year, so that
the dimmest pixels are treated alike before and after the step.

V* is the era-2 pixel value of this dataset: `ntl_pw_rh` in 2012–2024 is the population-weighted mean of V*.

### 4.2 The emulator

The link needs to know what the era-1 source (the reconstruction R) would have shown in 2013, a year it does not
cover. The emulator E2 carries R forward with the change of the DMSP-like series D̃ (resampled to 15″ and blurred with
a Gaussian of 1 pixel, cut at 4σ; audit R6): R̂ₚ,τ = max(Rₚ,b + h(D̃ₚ,τ) − h(D̃ₚ,b), 0), where h is an isotonic
regression of R on D̃ fitted over 1993–b, and predictions below 0.05 nW are 0. D*₂₀₀₉ (the repaired 2009 DMSP
composite) is used. The link anchors R̂₂₀₁₃, emulated from b = 2011.

### 4.3 Errors of the emulator (audit R1)

**The backtest.** For origins b = 1996–2008, h is fitted on 1993–b, R is emulated from b
to b + 2, and the emulated measure is compared with the true one in b + 2: the one-year error is ln m(R̂_{b+2}) −
ln m(R_{b+2}), where both sides are usable. These are the rows of `validation/placebo_tasks.csv`.

The errors are split by fifth into a **common** part (the median error of a fifth in a task, shared by all its units)
and an **idiosyncratic** part. The idiosyncratic scale is the empirical 95th percentile of |error| divided by 1.96
(the owner's choice at checkpoint 2; a Student-t fit is kept as a diagnostic); fifths with fewer than 10 errors are
pooled with the next brighter fifth. For this dataset:

| fifth | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| idiosyncratic s.d. | 0.875 | 1.418 | 0.855 | 0.458 | 0.198 |
| common s.d. | 0.092 | 0.050 | 0.107 | 0.140 | 0.108 |
| errors inside ±1.96 √(sd² + common²) | 94.5 % | 94.9 % | 95.3 % | 94.8 % | 94.3 % |

### 4.4 The link (audit R3, R4)

In the anchor year 2013, with m the dataset's measure:

- VIIRS side: a_V = ln m(V*₂₀₁₃). A unit not usable in 2013 takes its first usable year t of 2014–2016, less its
  fifth's median change from 2013 to t, and that change's spread is added to its variance (9 units).
- Reconstruction side: a_R = ln m(R̂₂₀₁₃).
- The raw link: ln L̂ = a_V − a_R.

A side is **usable** if m × N ≥ 1 nW·px and at least 2 pixels are lit (audit R3). A unit is
**identified** if both sides are usable: 297 of 343 (by fifth: 23, 69, 68, 69, 68). The legacy rule
(both anchors above 0) would identify 308.

The anchors are one year (2013) on both sides (the owner's choice at checkpoint 2). Each side's year-to-year noise in
its own series is added to the error variance: σ²ᵢ = s²_emulator,Q + s²_era2,Q + s²_era1,Q (Q the unit's fifth).
Anchors on multi-year lines are reported as a sensitivity (`links.csv`, `ln_L_hat_multi`; correlation with the
one-year raw link 0.975).

### 4.5 Shrinkage (audit R2)

The raw links are shrunk toward a prior that depends on the unit's fifth group and department: ln Lᵢ = xᵢ′β + uᵢ + eᵢ,
eᵢ ~ N(0, σ²ᵢ), with a Student-t random effect uᵢ (ν = 4, as a scale mixture uᵢ | λᵢ ~ N(0, τ²_g/λᵢ)). τ²_g is
estimated by fifth group (fifths pooled upward until a group has at least 10 identified units) with an EM algorithm on
the Li–Lahiri adjusted likelihood, which keeps τ² away from 0 (the owner's choice at checkpoint 2), and a
degrees-of-freedom correction n/(n − p) = 1.046. The posterior mean is
`ln_L` = w ln L̂ + (1 − w) x′β̂ with w = (τ²/λ)/(τ²/λ + σ²), and its variance w σ² + (1 − w)² x′V_β x. Units not
identified get w = 0: the prior and its variance.

| group | 1 | 2 | 3 | 4 | 5 | 
|---|---|---|---|---|---|
| τ² | 2.3170 | 0.5534 | 0.0635 | 0.0148 | 0.0168 |

The total s.d. of a unit's link, `link_sd`, is √(posterior variance + `link_common_sd`²). By fifth, the median
`link_sd` is 2.187, 0.675, 0.292, 0.206, 0.169, and the median link factor exp(`link_ln`) is
70.82, 5.73, 1.94, 1.40, 1.21.

### 4.6 The products

- Era 2 (2012–2024): m(V*_t).
- Era 1 (1992–2011): m(R_t) × exp(`link_ln`), with the interval m × exp(`link_ln` ± 1.96 `link_sd`).
  Where m = 0 the value is 0 and `flag_rh_dark` = 1 (592 unit-years).
- `ntl_pw_rh_rs`: the same series on the era-1 scale (era 2 divided by the link).

Because the link is constant over a unit's pixels, the era-1 value is also the mean of the pixel values
R_t × exp(`link_ln`): the pixel products of §6 aggregate to the panel exactly.

### 4.7 Sensitivities

- **Blur (R6):** the Fourier blur zeroed below 1e-3 instead of the kernel cut at 4σ changes `ln_L` by at most
  0.114 (median of the raw link 0.0008).
- **Anchors (R4):** multi-year line anchors (`ln_L_hat_multi`), above.

## 5. Checks of the computation

| check | result |
|---|---|
| Earth Engine against the local twin, every value of the original VIIRS-like datasets | 0 failures |
| membership fingerprints reproduced locally | yes |
| the ported code with legacy options reproduces the legacy links (regression gate) | yes |
| the reharmonized images built in Earth Engine, reduced there, against the panel (all years) | max relative difference 9.1e-15 |
| the COGs of `rasters/`, reduced locally, against the panel | max relative difference 9.1e-15 |
| the Stata file against the CSV (`check_panel_dta.py`) | every value equal |
| every number of the documents re-derived (`verify_claims.py`) | [CLAIMS.md](CLAIMS.md) |

## 6. The pixel products

`rasters/ntl4bolivia_viirs_like_reharmonized_pw_<year>.tif` holds the reharmonized pixel values of each year (float64 Cloud-Optimized GeoTIFF,
DEFLATE with a floating-point predictor, the source's grid, NaN outside the units): 44.6 MB
for 33 years. The same images are built in Earth Engine from the source assets, the per-unit factors painted on the
unit labels, and exported as a public image collection, `projects/ee-carlosmendez777/assets/ntl4bolivia/rh/viirs-like-reharmonized-pw`.

## 7. The evaluation

The eight datasets are compared on ten criteria frozen before the run ([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)):
continuity at the seam by fifth (C1) and the power of that test (C2); within-department rank correlations with census
changes across the seam (C3), within an era (C4) and with levels (C5); agreement between the two series (C6);
missingness (C7); and, for the reharmonized datasets, placebo-seam accuracy (C8), held-out interval coverage (C9) and
anchor noise (C10). This dataset's results are in [README.md](README.md#what-the-common-evaluation-found) and
`evaluation/results/viirs-like-reharmonized-pw.json`.
