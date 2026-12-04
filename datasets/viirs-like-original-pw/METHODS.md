# Methods: VIIRS-like, original, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

`ntl_pw` is the population-weighted mean of the VIIRS-like light value over the 15″ (about 464 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year), for Bolivia's 343 municipalities and indigenous territories, every
year 1992–2024. §2 gives the sources, §3 the construction, §5 the checks of the computation.
The reharmonized version of the same measure is [`viirs-like-reharmonized-pw`](../viirs-like-reharmonized-pw/METHODS.md).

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
`evaluation/results/viirs-like-original-pw.json`.
