# Methods: DMSP-like, reharmonized, plain mean (NTL4Bolivia 1.0)

`dmsp-like-reharmonized-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

`ntl_mean_rh` is the plain mean of the DMSP-like light value over the unit's land pixels (each 30″ (about 928 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out), for Bolivia's 343 municipalities and indigenous territories, every
year 1992–2024. It is the reharmonized version of [`dmsp-like-original-mean`](../dmsp-like-original-mean/README.md): era 1 (1992–2013) is
multiplied, unit by unit, by a link that puts it on the scale of era 2 (2014–2024), and era 2 is corrected at the pixel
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
| light | Chiovelli et al. (2026), DMSP-like, 30″ (about 928 m), DN, 1992–2024 | `projects/ee-carlosmendez777/assets/dmsp_like_econ` |
| boundaries | SDSN Bolivia 2025, 343 units | `projects/ee-carlosmendez777/assets/bolivia/bolivia343` |
| water | JRC Global Surface Water v1.4, Yearly Water Classification History, 1984–2021 | `JRC/GSW1_4/YearlyHistory` |
| salt flats | MODIS MCD43A3 albedo and MOD13A1 NDVI, dry seasons 2015–2020; SRTM 90 m elevation | `MODIS/061/MCD43A3`, `MODIS/061/MOD13A1`, `CGIAR/SRTM90_V4` |
| auxiliary light | the VIIRS-like series (Cheng et al., 2026), averaged onto 30″, gives the emulator's features (§4.2) | `projects/ee-carlosmendez777/assets/viirs_like_annual` |

The light series are described in [DATA_GUIDE.md §5](DATA_GUIDE.md#5-the-sources). The census, atlas and GDP
benchmarks (`datasets/_shared/`) are built by `pipelines/benchmarks/build_bolivia343_benchmarks.py` from INE and SDSN
files; they enter the evaluation and the notebooks, never the measure.

## 3. Construction

### 3.1 The grid and the units

Everything is computed on the light source's own grid (30″ (about 928 m)), with `crs` and `crsTransform` pinned in every
Earth Engine call. A pixel belongs to the unit that contains its centre. Earth Engine rasterizes polygon edges in its
own way: compared with an exact point-in-polygon test, 49 units gain or lose one or two pixels whose
centres lie within about half a metre of an edge (1,305,436 pixels in all, against
1,305,440 exactly). The local twin uses Earth Engine's assignment
(`datasets/_shared/rasters/units_ee_30s.tif`), reproduced from five pixel-index fingerprints per unit
(`pipelines/ee/membership.py`), so the two count the same pixels. No unit is left without pixels: the smallest
holds 14.

### 3.2 The land mask

A pixel is **water** in year t if at least half of its JRC-observed area is permanent water (class 3) in t. JRC marks
cells it did not observe in a year as "no data": they are left out of the share, and a pixel unobserved in a year
takes its last observed year's state (the carry rule). JRC ends in 2021; 2022–2024 use 2021. A pixel is **salt flat**
if at least half of it meets a physical rule computed once on MODIS's 500 m grid: white-sky shortwave albedo ≥ 0.35
and NDVI < 0.10 (dry-season medians 2015–2020), SRTM slope < 0.5° and elevation > 3,500 m. The owner chose this rule
over GLWD v2's salt-pan class at checkpoint 1 (DECISIONS.md). Both masks are computed in Earth Engine as shares of each
light pixel (`reduceResolution`, batch exports) and shipped in `datasets/_shared/rasters/`, so both engines use the
same bytes.

### 3.3 The plain mean

`ntl_mean` = Σ x / N over the unit's land pixels, with x = 0 where the source is 0 (or masked as dark by the source)
and N = `n_px`. In Earth Engine: the light image, unmasked to 0, then masked to land in year t, reduced with
`ee.Reducer.mean().unweighted()` (unweighted: a pixel counts fully or not at all, by its centre). Total light, lit
counts and the lit-land mean come from the same reduction (`sum`, `count`) and are shipped in
`datasets/_shared/dmsp-like_auxiliaries.csv`.

### 3.4 Earth Engine, the local twin and the JavaScript twin

Each (series, year) is one `reduceRegions` call over the 343 units, at the source's scale, its result cached as JSON
in `datasets/_shared/ee_exports/dmsp-like/<year>.json`, so that everything downstream of Earth Engine rebuilds without
credentials. A local twin (`pipelines/lib/aggregate.py`) recomputes every value from the source rasters, the shipped
masks and labels; the panels are assembled only if every value agrees within 1e-9 (relative) and every count exactly.
The same graph written in JavaScript (`pipelines/ee/ntl_bolivia343.js`) runs in the Code Editor and under Node; it must
reproduce the Python results within 1e-12 (relative) and give the same units and fields. Over the 66 series-years
the largest difference is 4.6e-16, the last bit or two of a double.

## 4. Reharmonization

### 4.1 Pixel corrections

**The 2009 composite.** Where the 2009 DMSP composite is high (D ≥ 45) and a neighbouring year is near the ceiling
(max(D₂₀₀₈, D₂₀₁₀) ≥ 55), the value is replaced by max(D, √(D₂₀₀₈ D₂₀₁₀)): D*₂₀₀₉. Other years are unchanged.

**The January 2017 step.** The derived era (2014–2024) inherits the VIIRS input's step of January 2017. For each unit
and year from 2017, `adj_2017` = m(g(V − c0)) / m(g(V)), the ratio of the dataset's measure of the emulated DMSP-like
image (§4.2, trained on 2014) with and without the VIIRS-like offset c0 = 0.085191 nW. It is set to 1 where
the emulated total m × N is below 1 DN·px (the ratio of two near-zero numbers), and floored at 0.5 elsewhere (audit
R7): 728 unit-years set to 1 and 108 floored, of
2,744. The era-2 value is X × `adj_2017`.

### 4.2 The emulator

The link needs to know what the derived series (DMSP-like from VIIRS) would have shown in 2013, when DMSP-OLS is
observed. The emulator g maps VIIRS to DMSP-like DN as the source does: extremely randomized trees (60 trees, leaves of
at least 5 pixels) on 13 features of the VIIRS-like image averaged onto the 30″ grid and its neighbourhoods (blurred
with a Gaussian cut at 4σ; audit R6). Trained on the derived series of 2014, it emulates 2013: X̂₂₀₁₃ = g(V₂₀₁₃).

### 4.3 Errors of the emulator (audit R1)

**The tasks.** For t = 2014, 2015 and 2017–2023, g is trained on t + 1 and emulates t; the error is ln m(ĝ(V_t)) −
ln m(X_t), where both are usable (2016 is left out: training on 2017 would cross the January 2017 step). These are the
rows of `validation/placebo_tasks.csv`.

The errors are split by fifth into a **common** part (the median error of a fifth in a task, shared by all its units)
and an **idiosyncratic** part. The idiosyncratic scale is the empirical 95th percentile of |error| divided by 1.96
(the owner's choice at checkpoint 2; a Student-t fit is kept as a diagnostic); fifths with fewer than 10 errors are
pooled with the next brighter fifth. For this dataset:

| fifth | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| idiosyncratic s.d. | 0.259 | 0.259 | 0.272 | 0.140 | 0.136 |
| common s.d. | 0.072 | 0.072 | 0.050 | 0.031 | 0.023 |
| errors inside ±1.96 √(sd² + common²) | 93.6 % | 95.2 % | 95.1 % | 94.8 % | 94.6 % |

### 4.4 The link (audit R3, R4)

In the anchor year 2013, with m the dataset's measure:

- Derived side: a_X = ln m(g(V₂₀₁₃)), g trained on 2014.
- DMSP side: a_D = ln m(D₂₀₁₃).
- The raw link: ln L̂ = a_X − a_D.

A side is **usable** if m × N ≥ 1 DN·px and at least 2 pixels are lit (audit R3). A unit is
**identified** if both sides are usable: 188 of 343 (by fifth: 0, 12, 45, 63, 68). The legacy rule
(both anchors above 0) would identify 197.

The anchors are one year (2013) on both sides (the owner's choice at checkpoint 2). Each side's year-to-year noise in
its own series is added to the error variance: σ²ᵢ = s²_emulator,Q + s²_era2,Q + s²_era1,Q (Q the unit's fifth).
Anchors on multi-year lines are reported as a sensitivity (`links.csv`, `ln_L_hat_multi`; correlation with the
one-year raw link 0.931).

### 4.5 Shrinkage (audit R2)

The raw links are shrunk toward a prior that depends on the unit's fifth group and department: ln Lᵢ = xᵢ′β + uᵢ + eᵢ,
eᵢ ~ N(0, σ²ᵢ), with a Student-t random effect uᵢ (ν = 4, as a scale mixture uᵢ | λᵢ ~ N(0, τ²_g/λᵢ)). τ²_g is
estimated by fifth group (fifths pooled upward until a group has at least 10 identified units) with an EM algorithm on
the Li–Lahiri adjusted likelihood, which keeps τ² away from 0 (the owner's choice at checkpoint 2), and a
degrees-of-freedom correction n/(n − p) = 1.068. The posterior mean is
`ln_L` = w ln L̂ + (1 − w) x′β̂ with w = (τ²/λ)/(τ²/λ + σ²), and its variance w σ² + (1 − w)² x′V_β x. Units not
identified get w = 0: the prior and its variance.

| group | 2 | 3 | 4 | 5 | 
|---|---|---|---|---|
| τ² | 0.6313 | 0.3161 | 0.1209 | 0.0336 |

The total s.d. of a unit's link, `link_sd`, is √(posterior variance + `link_common_sd`²). By fifth, the median
`link_sd` is 1.167, 1.166, 0.410, 0.254, 0.148, and the median link factor exp(`link_ln`) is
0.82, 0.82, 1.15, 0.88, 0.84.

### 4.6 The products

- Era 2 (2014–2024): m(X_t) × `adj_2017` (1 before 2017).
- Era 1 (1992–2013): m(D*_t) × exp(`link_ln`), with the interval m × exp(`link_ln` ± 1.96 `link_sd`).
  Where m = 0 the value is 0 and `flag_rh_dark` = 1 (3,895 unit-years).
- `ntl_mean_rh_ds`: the same series on the era-1 scale (era 2 divided by the link).

Because the link is constant over a unit's pixels, the era-1 value is also the mean of the pixel values
D*_t × exp(`link_ln`): the pixel products of §6 aggregate to the panel exactly.

### 4.7 Sensitivities

- **Blur (R6):** the Fourier blur zeroed below 1e-3 instead of the kernel cut at 4σ changes `ln_L` by at most
  0.871 (median of the raw link 0.0085).
- **Anchors (R4):** multi-year line anchors (`ln_L_hat_multi`), above.
- **Fire and flares (R3):** treating as unidentified the 34 units with the highest legacy
  fire-excess share changes the other units' `ln_L` by a median of 0.041.

## 5. Checks of the computation

| check | result |
|---|---|
| Earth Engine against the local twin, every value of the original DMSP-like datasets | 0 failures |
| membership fingerprints reproduced locally | yes |
| the ported code with legacy options reproduces the legacy links (regression gate) | yes |
| the reharmonized images built in Earth Engine, reduced there, against the panel (all years) | max relative difference 1.5e-14 |
| the COGs of `rasters/`, reduced locally, against the panel | max relative difference 1.5e-14 |
| the Stata file against the CSV (`check_panel_dta.py`) | every value equal |
| every number of the documents re-derived (`verify_claims.py`) | [CLAIMS.md](CLAIMS.md) |

## 6. The pixel products

`rasters/ntl4bolivia_dmsp_like_reharmonized_mean_<year>.tif` holds the reharmonized pixel values of each year (float64 Cloud-Optimized GeoTIFF,
DEFLATE with a floating-point predictor, the source's grid, NaN outside the units): 6.0 MB
for 33 years. The same images are built in Earth Engine from the source assets, the per-unit factors painted on the
unit labels, and exported as a public image collection, `projects/ee-carlosmendez777/assets/ntl4bolivia/rh/dmsp-like-reharmonized-mean`.

## 7. The evaluation

The eight datasets are compared on ten criteria frozen before the run ([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)):
continuity at the seam by fifth (C1) and the power of that test (C2); within-department rank correlations with census
changes across the seam (C3), within an era (C4) and with levels (C5); agreement between the two series (C6);
missingness (C7); and, for the reharmonized datasets, placebo-seam accuracy (C8), held-out interval coverage (C9) and
anchor noise (C10). This dataset's results are in [README.md](README.md#what-the-common-evaluation-found) and
`evaluation/results/dmsp-like-reharmonized-mean.json`.
