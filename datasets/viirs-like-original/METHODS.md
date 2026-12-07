# Methods: VIIRS-like, original (NTL4Bolivia 2.2)

`viirs-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

This dataset gives 91 zonal statistics of the VIIRS-like light value for Bolivia's 343 municipalities and
indigenous territories, every year 1992–2024, and for its 9 departments and the country. §2 gives the sources, §3 the construction and the statistics, §4 the checks of the computation. The
reharmonized version of the same statistics is [`viirs-like-reharmonized`](../viirs-like-reharmonized/METHODS.md).

The four datasets of NTL4Bolivia cross two light series (VIIRS-like, DMSP-like) and two treatments of the seam
between satellite eras (original, reharmonized). All four come from one pipeline (`pipelines/`), share units, fifths
and benchmarks (`datasets/_shared/`), and carry the same statistics, less those a link cannot rescale in the
reharmonized ones. Their two headline statistics, the plain mean and the population-weighted (PW) mean, were evaluated
on one set of criteria frozen before the run ([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)).

## 2. Data sources

| input | source | Earth Engine asset |
|---|---|---|
| light | Cheng et al. (2026), VIIRS-like, 15″ (about 464 m), nW/cm²/sr, 1992–2024 | `projects/ee-carlosmendez777/assets/viirs_like_annual` |
| boundaries | SDSN Bolivia 2025, 343 units | `projects/ee-carlosmendez777/assets/bolivia/bolivia343` |
| population | WorldPop R2025A, 100 m, constrained, v1; 2024 (2015–2024 for `ntl_pw_tv` and the yearly-people inequality statistics) | `WorldPop/GP/100m/R2025A/v1/pop` |
| water | JRC Global Surface Water v1.4, Yearly Water Classification History, 1984–2021 | `JRC/GSW1_4/YearlyHistory` |
| salt flats | MODIS MCD43A3 albedo and MOD13A1 NDVI, dry seasons 2015–2020; SRTM 90 m elevation | `MODIS/061/MCD43A3`, `MODIS/061/MOD13A1`, `CGIAR/SRTM90_V4` |

The light series are described in [DATA_GUIDE.md §5](DATA_GUIDE.md#5-the-sources). The census, atlas and GDP
benchmarks (`datasets/_shared/`) are built by `pipelines/benchmarks/build_bolivia343_benchmarks.py` from INE and SDSN
files; they enter the evaluation and the notebooks, never the statistics.

## 3. Construction

### 3.1 The grid and the units

Everything is computed on the light source's own grid, 15″ (about 464 m), with `crs` and `crsTransform` pinned in every
Earth Engine call. A pixel belongs to the unit that contains its centre. Earth Engine rasterizes polygon edges in its
own way: compared with an exact point-in-polygon test, 91 units gain or lose one or two pixels whose
centres lie within about half a metre of an edge (5,222,026 pixels in all, against
5,222,030 exactly). The local engines use Earth Engine's assignment
(`datasets/_shared/rasters/units_ee_15s.tif`), reproduced from five pixel-index fingerprints per unit
(`pipelines/ee/membership.py`), so all count the same pixels. No pixel belongs to two units, so a department is the
union of its units' pixels. No unit is left without pixels: the smallest holds 59.

### 3.2 The land mask (area statistics)

A pixel is **water** in year t if at least half of its JRC-observed area is permanent water (class 3) in t. JRC marks
cells it did not observe in a year as "no data": they are left out of the share, and a pixel unobserved in a year
takes its last observed year's state (the carry rule). JRC ends in 2021; 2022–2024 use 2021. A pixel is **salt flat**
if at least half of it meets a physical rule computed once on MODIS's 500 m grid: white-sky shortwave albedo ≥ 0.35
and NDVI < 0.10 (dry-season medians 2015–2020), SRTM slope < 0.5° and elevation > 3,500 m. The owner chose this rule
over GLWD v2's salt-pan class at checkpoint 1 of version 1.0 (DECISIONS.md). Both masks are computed in Earth Engine
as shares of each light pixel (`reduceResolution`, batch exports) and shipped in `datasets/_shared/rasters/`, so every
engine uses the same bytes. A unit's land pixels of year t, `n_px`, are the members of every area statistic.

### 3.3 The population weight (people statistics)

WorldPop R2025A 2024 (100 m) is summed onto the light grid: each WorldPop cell's population goes to the light pixel(s)
it overlaps, split by area where a cell straddles a pixel edge (`reduceResolution` with the sum reducer, weights by
area). The result, people per light pixel, is computed in Earth Engine, checked against a local block sum of the
committed WorldPop raster, and shipped (`datasets/_shared/rasters/pop2024_15s.tif`). WorldPop 2024 in Earth
Engine equals the committed raster cell by cell (probe P3). Every people statistic takes all of the unit's pixels
(`n_px_all`, no water or salt mask: unpopulated pixels have no weight) with these weights, the same in every year, so
it moves only with light. The check column `ntl_pw_tv` uses the same year's WorldPop (2015–2024), and so do the
yearly-people inequality statistics (columns ending in `_tv`): each year's WorldPop 2015–2023 is put on the
light grid in the same way and shipped next to 2024's (`datasets/_shared/rasters/pop<year>_15s.tif`).

### 3.4 The zonal statistics

For each year the local zonal engine (`pipelines/lib/zonal.py`) reads the light image once, gathers each unit's member
pixels (from the unit labels of §3.1) and computes every statistic of every unit, department and Bolivia:

- **Counts, sums and means** by summing over the members (`n_px`, `ntl_sum`, `ntl_mean`; the PW mean
  `ntl_pw` = Σ wᵢ xᵢ / Σ wᵢ; the lit-pixel statistics, with a pixel lit when its value is above 0.4 nW).
- **The minimum, the percentiles and the maximum** from one sort of the members' values: the q-th percentile is the
  k-th smallest value, k = ⌈q·n/100⌉, computed in integers (Hyndman and Fan's type 1), so it is always an observed
  value. **The light of the q-th percentile resident** is the smallest value x whose cumulative population, over the
  pixels sorted by value (ties by pixel), reaches q % of the unit's: the lower weighted quantile.
- **The SDs** in the population form, two-pass: √(Σ(x − mean)²/n), and √(Σw(x − `ntl_pw`)²/Σw) for people.
- **The CV and the Gini**: `ntl_sd` / `ntl_mean`, and Σ(2i − n − 1) x₍ᵢ₎ / (n Σx) over the sorted land-pixel values,
  dark pixels included as 0; missing (never 0) where the unit's light sums to 0.
- **The inequality statistics** ([INEQUALITY.md](INEQUALITY.md)): the inequality engine (`pipelines/lib/inequality.py`)
  takes the same members and zones. Each view's observations are sorted by zone and value in one pass; equal values
  are merged into one step of the Lorenz curve, the Gini and the NLDI are one minus twice the area under it, the top
  shares read it as linear within a step, and the Theil T, the MLD, the Atkinson index, the Hoover index and the CV
  are sums over the observations. The clusters of lit land are labelled zone by zone (pixels that touch at a side or a
  corner, inside the zone), and Moran's I sums each pixel's products with its 8 neighbours inside the zone, in blocks
  of 4,096 (D43).
  The within and between parts of the departments' and Bolivia's Theil T and MLD are built from the units' and the
  zone's values (Shorrocks 1980).- **Light per person** (`ntl_pc_census`): `ntl_sum` over `pop_census`, the census population interpolated between
  censuses (`datasets/_shared/bolivia343_population_annual_census.csv`).

A department or Bolivia is a zone like a unit: its statistics are taken over all its member pixels at once, so its
median is the median of its pixels, and its plain and PW means equal the averages of its units weighted by `n_px` and
`pop_wp_2024`. The statistics that NTL4Bolivia 1.0 published (pixel counts, sums, the plain and PW means, the
lit-pixel statistics) keep the values Earth Engine computed for 1.0, so that every 1.0 number is unchanged; the local
engine reproduces them (§4). Every other statistic is the local engine's. `ntl_pw_tv` is Earth Engine's only.

### 3.5 Earth Engine, the independent check and the JavaScript twin

Each (series, year) is reduced in Earth Engine by one `reduceRegions` call over the 343 units, at the source's scale,
its result cached as JSON in `datasets/_shared/ee_exports/viirs-like/<year>.json` (and `stats/<year>.json` for the
minimum, the maximum, the SDs and the population on lit pixels), so that everything downstream of Earth Engine rebuilds
without credentials. The checks:
- the local engine against Earth Engine, every unit and year: the 1.0 statistics within 1e-12, the others within 1e-9
  (the SD relative to max(SD, mean));
- the local engine against an independent, plain implementation (`pipelines/lib/zonal_ref.py`: a loop over units,
  sorted arrays) for every unit, department and year: the order statistics exactly, the SDs and the Gini within 1e-10;
- the inequality engine against an independent implementation (`pipelines/lib/inequality_ref.py`: pandas tie
  merges, trapezoids, term-by-term sums, a breadth-first search for the clusters, a convolution for Moran's I) for every
  inequality statistic of every unit, department and year, within 1e-10 (the largest difference is
  9.8e-14); the Gini of every zone of at most 1,500
  observations equals the mean absolute difference over all its pairs, and the within and between parts add up to
  the total within 1e-12;
- the same graph written in JavaScript (`pipelines/ee/ntl_bolivia343.js`), run in the Code Editor and under Node, must
  reproduce the Python results within 1e-12 (relative): over the 66 series-years the largest
  difference is 4.6e-16, the last bit or two of a double.


## 4. Checks of the computation

| check | result |
|---|---|
| the local engine against Earth Engine, the 1.0 statistics of the original VIIRS-like dataset (all but `ntl_pw_tv`, which only Earth Engine computes), every unit and year | 0 failures |
| the local engine against Earth Engine's minimum, maximum and SD, every unit and year | largest relative difference 9.4e-12 (SD), 0.0e+00 (maximum) |
| the local engine against the independent implementation, every statistic, unit, department and year | passes |
| the inequality engine against its independent implementation, every inequality statistic, unit, department and year (1e-10) | largest relative difference 9.8e-14 |
| every column of version 2.1, unchanged (`pipelines/regression/v21_columns.py`) | enforced: a difference stops the build |
| membership fingerprints reproduced locally | yes |
| the Stata file against the CSV (`check_panel_dta.py`) | every value equal |
| every number of the documents re-derived (`verify_claims.py`) | [CLAIMS.md](CLAIMS.md) |

**The other statistics at the seam (descriptive).** `pipelines/reharmonize/seam_stats.py` sets, for each statistic
that scales with light in the dashboard's menu up to 2.2 (`registry.SEAM_CHECK`, kept when the menu was curated: DECISIONS
D47), the median unit's log change across the seam against the
25 ordinary windows of the same length inside an era (no partial year, not across January 2017), as criterion
C1 does for the two evaluated statistics: z = (seam − ordinary median) / (1.4826 MAD) and the seam's rank p. It is a
description, not part of the frozen evaluation; the results are in [DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam).


## 5. The evaluation

The plain mean and the PW mean of the four datasets (eight series) are compared on ten criteria frozen before the run
([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)): continuity at the seam by fifth (C1) and the power of that
test (C2); within-department rank correlations with census changes across the seam (C3), within an era (C4) and with
levels (C5); agreement between the two series (C6); missingness (C7); and, for the reharmonized series, placebo-seam
accuracy (C8), held-out interval coverage (C9) and anchor noise (C10). Version 2.0 publishes them as two statistics of
each dataset (amendment 1 of the criteria, which changes no number). The results are in
[README.md](README.md#what-the-common-evaluation-found) and `evaluation/results/viirs-like-original/<statistic>.json`. The other
statistics were not evaluated.
