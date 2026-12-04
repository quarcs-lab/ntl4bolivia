# Methods: VIIRS-like, original, plain mean (NTL4Bolivia 1.0)

`viirs-like-original-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

`ntl_mean` is the plain mean of the VIIRS-like light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out), for Bolivia's 343 municipalities and indigenous territories, every
year 1992–2024. §2 gives the sources, §3 the construction, §5 the checks of the computation.
The reharmonized version of the same measure is [`viirs-like-reharmonized-mean`](../viirs-like-reharmonized-mean/METHODS.md).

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
| water | JRC Global Surface Water v1.4, Yearly Water Classification History, 1984–2021 | `JRC/GSW1_4/YearlyHistory` |
| salt flats | MODIS MCD43A3 albedo and MOD13A1 NDVI, dry seasons 2015–2020; SRTM 90 m elevation | `MODIS/061/MCD43A3`, `MODIS/061/MOD13A1`, `CGIAR/SRTM90_V4` |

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
`datasets/_shared/viirs-like_auxiliaries.csv`.

### 3.4 Earth Engine, the local twin and the JavaScript twin

Each (series, year) is one `reduceRegions` call over the 343 units, at the source's scale, its result cached as JSON
in `datasets/_shared/ee_exports/viirs-like/<year>.json`, so that everything downstream of Earth Engine rebuilds without
credentials. A local twin (`pipelines/lib/aggregate.py`) recomputes every value from the source rasters, the shipped
masks and labels; the panels are assembled only if every value agrees within 1e-9 (relative) and every count exactly.
The same graph written in JavaScript (`pipelines/ee/ntl_bolivia343.js`) runs in the Code Editor and under Node; it must
reproduce the Python results within 1e-12 (relative) and give the same units and fields. Over the 66 series-years
the largest difference is 4.6e-16, the last bit or two of a double.


## 4. Checks of the computation

| check | result |
|---|---|
| Earth Engine against the local twin, every value of the original VIIRS-like datasets | 0 failures |
| membership fingerprints reproduced locally | yes |
| the Stata file against the CSV (`check_panel_dta.py`) | every value equal |
| every number of the documents re-derived (`verify_claims.py`) | [CLAIMS.md](CLAIMS.md) |


## 5. The evaluation

The eight datasets are compared on ten criteria frozen before the run ([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)):
continuity at the seam by fifth (C1) and the power of that test (C2); within-department rank correlations with census
changes across the seam (C3), within an era (C4) and with levels (C5); agreement between the two series (C6);
missingness (C7); and, for the reharmonized datasets, placebo-seam accuracy (C8), held-out interval coverage (C9) and
anchor noise (C10). This dataset's results are in [README.md](README.md#what-the-common-evaluation-found) and
`evaluation/results/viirs-like-original-mean.json`.
