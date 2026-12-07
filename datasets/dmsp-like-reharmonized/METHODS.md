# Methods: DMSP-like, reharmonized (NTL4Bolivia 2.2)

`dmsp-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · **METHODS** · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Overview

This dataset gives 83 zonal statistics of the DMSP-like light value for Bolivia's 343 municipalities and
indigenous territories, every year 1992–2024, and for its 9 departments and the country. It is the reharmonized
version of [`dmsp-like-original`](../dmsp-like-original/README.md): era 1 (1992–2013) is multiplied, unit by unit, by a link that
puts it on the scale of era 2 (2014–2024), and era 2 is corrected for the January 2017 input step. Each unit has two
links, one fitted on the plain mean (for the area statistics) and one on the PW mean (for the people statistics). §3
describes the construction it shares with the original datasets; §4 the reharmonization; §5 the checks; §6 the pixel
products.

The four datasets of NTL4Bolivia cross two light series (VIIRS-like, DMSP-like) and two treatments of the seam
between satellite eras (original, reharmonized). All four come from one pipeline (`pipelines/`), share units, fifths
and benchmarks (`datasets/_shared/`), and carry the same statistics, less those a link cannot rescale in the
reharmonized ones. Their two headline statistics, the plain mean and the population-weighted (PW) mean, were evaluated
on one set of criteria frozen before the run ([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)).

## 2. Data sources

| input | source | Earth Engine asset |
|---|---|---|
| light | Chiovelli et al. (2026), DMSP-like, 30″ (about 928 m), DN, 1992–2024 | `projects/ee-carlosmendez777/assets/dmsp_like_econ` |
| boundaries | SDSN Bolivia 2025, 343 units | `projects/ee-carlosmendez777/assets/bolivia/bolivia343` |
| population | WorldPop R2025A, 100 m, constrained, v1; 2024 (2015–2024 for `ntl_pw_tv` and the yearly-people inequality statistics) | `WorldPop/GP/100m/R2025A/v1/pop` |
| water | JRC Global Surface Water v1.4, Yearly Water Classification History, 1984–2021 | `JRC/GSW1_4/YearlyHistory` |
| salt flats | MODIS MCD43A3 albedo and MOD13A1 NDVI, dry seasons 2015–2020; SRTM 90 m elevation | `MODIS/061/MCD43A3`, `MODIS/061/MOD13A1`, `CGIAR/SRTM90_V4` |
| auxiliary light | the VIIRS-like series (Cheng et al., 2026), averaged onto 30″, gives the emulator's features (§4.2) | `projects/ee-carlosmendez777/assets/viirs_like_annual` |

The light series are described in [DATA_GUIDE.md §5](DATA_GUIDE.md#5-the-sources). The census, atlas and GDP
benchmarks (`datasets/_shared/`) are built by `pipelines/benchmarks/build_bolivia343_benchmarks.py` from INE and SDSN
files; they enter the evaluation and the notebooks, never the statistics.

## 3. Construction

### 3.1 The grid and the units

Everything is computed on the light source's own grid, 30″ (about 928 m), with `crs` and `crsTransform` pinned in every
Earth Engine call. A pixel belongs to the unit that contains its centre. Earth Engine rasterizes polygon edges in its
own way: compared with an exact point-in-polygon test, 49 units gain or lose one or two pixels whose
centres lie within about half a metre of an edge (1,305,436 pixels in all, against
1,305,440 exactly). The local engines use Earth Engine's assignment
(`datasets/_shared/rasters/units_ee_30s.tif`), reproduced from five pixel-index fingerprints per unit
(`pipelines/ee/membership.py`), so all count the same pixels. No pixel belongs to two units, so a department is the
union of its units' pixels. No unit is left without pixels: the smallest holds 14.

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
committed WorldPop raster, and shipped (`datasets/_shared/rasters/pop2024_30s.tif`). WorldPop 2024 in Earth
Engine equals the committed raster cell by cell (probe P3). Every people statistic takes all of the unit's pixels
(`n_px_all`, no water or salt mask: unpopulated pixels have no weight) with these weights, the same in every year, so
it moves only with light. The check column `ntl_pw_tv` uses the same year's WorldPop (2015–2024), and so do the
yearly-people inequality statistics (columns ending in `_tv_rh`): each year's WorldPop 2015–2023 is put on the
light grid in the same way and shipped next to 2024's (`datasets/_shared/rasters/pop<year>_30s.tif`).

### 3.4 The zonal statistics

For each year the local zonal engine (`pipelines/lib/zonal.py`) reads the light image once, gathers each unit's member
pixels (from the unit labels of §3.1) and computes every statistic of every unit, department and Bolivia:

- **Counts, sums and means** by summing over the members (`n_px`, `ntl_sum`, `ntl_mean`; the PW mean
  `ntl_pw` = Σ wᵢ xᵢ / Σ wᵢ).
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
  zone's values (Shorrocks 1980). Here they are computed on the images of §4.6, the lit pixels read from the
  source image (D42).- **Light per person** (`ntl_pc_census`): `ntl_sum` over `pop_census`, the census population interpolated between
  censuses (`datasets/_shared/bolivia343_population_annual_census.csv`).

A department or Bolivia is a zone like a unit: its statistics are taken over all its member pixels at once, so its
median is the median of its pixels, and its plain and PW means equal the averages of its units weighted by `n_px` and
`pop_wp_2024`. In this dataset the
engine runs on the reharmonized images of §4.6.

### 3.5 Earth Engine, the independent check and the JavaScript twin

Each (series, year) is reduced in Earth Engine by one `reduceRegions` call over the 343 units, at the source's scale,
its result cached as JSON in `datasets/_shared/ee_exports/dmsp-like/<year>.json` (and `stats/<year>.json` for the
minimum, the maximum, the SDs and the population on lit pixels), so that everything downstream of Earth Engine rebuilds
without credentials. The checks:
- the local engine against Earth Engine, every unit and year: the 1.0 statistics within 1e-12, the others within 1e-9
  (the SD relative to max(SD, mean));
- the local engine against an independent, plain implementation (`pipelines/lib/zonal_ref.py`: a loop over units,
  sorted arrays) for every unit, department and year: the order statistics exactly, the SDs and the Gini within 1e-10;
- the inequality engine against an independent implementation (`pipelines/lib/inequality_ref.py`: pandas tie
  merges, trapezoids, term-by-term sums, a breadth-first search for the clusters, a convolution for Moran's I) for every
  inequality statistic of every unit, department and year, within 1e-10 (the largest difference is
  7.7e-14); the Gini of every zone of at most 1,500
  observations equals the mean absolute difference over all its pairs, and the within and between parts add up to
  the total within 1e-12;
- the same graph written in JavaScript (`pipelines/ee/ntl_bolivia343.js`), run in the Code Editor and under Node, must
  reproduce the Python results within 1e-12 (relative): over the 66 series-years the largest
  difference is 4.6e-16, the last bit or two of a double.

## 4. Reharmonization

### 4.1 Pixel corrections

**The 2009 composite.** Where the 2009 DMSP composite is high (D ≥ 45) and a neighbouring year is near the ceiling
(max(D₂₀₀₈, D₂₀₁₀) ≥ 55), the value is replaced by max(D, √(D₂₀₀₈ D₂₀₁₀)): D*₂₀₀₉. Other years are unchanged.

**The January 2017 step.** The derived era (2014–2024) inherits the VIIRS input's step of January 2017. For each unit,
year from 2017 and family, `adj_2017_<family>` = m(g(V − c0)) / m(g(V)), the ratio of the family's headline (m: the
plain mean, or the PW mean) of the emulated DMSP-like image (§4.2, trained on 2014) with and without the VIIRS-like
offset c0 = 0.085191 nW. It is set to 1 where the emulated total m × N is below 1 DN·px (the ratio of two
near-zero numbers), and floored at 0.5 elsewhere (audit R7):
- mean link: 728 unit-years set to 1 and 108 floored, of 2,744;
- PW link: 594 unit-years set to 1 and 205 floored, of 2,744;

The era-2 pixel value of a family is X × `adj_2017_<family>` (1 before 2017).

### 4.2 The emulator

The link needs to know what the derived series (DMSP-like from VIIRS) would have shown in 2013, when DMSP-OLS is
observed. The emulator g maps VIIRS to DMSP-like DN as the source does: extremely randomized trees (60 trees, leaves of
at least 5 pixels) on 13 features of the VIIRS-like image averaged onto the 30″ grid and its neighbourhoods (blurred
with a Gaussian cut at 4σ; audit R6). Trained on the derived series of 2014, it emulates 2013: X̂₂₀₁₃ = g(V₂₀₁₃).
The emulator works on pixels; each family then takes its own headline (the plain mean over land pixels, or the PW
mean) of the emulated image.

### 4.3 Errors of the emulator (audit R1)

**The tasks.** For t = 2014, 2015 and 2017–2023, g is trained on t + 1 and emulates t; the error is ln m(ĝ(V_t)) −
ln m(X_t), where both are usable (2016 is left out: training on 2017 would cross the January 2017 step). These are the
rows of `validation/placebo_tasks.csv`.

The errors are split by fifth into a **common** part (the median error of a fifth in a task, shared by all its units)
and an **idiosyncratic** part. The idiosyncratic scale is the empirical 95th percentile of |error| divided by 1.96
(the owner's choice at checkpoint 2 of version 1.0; a Student-t fit is kept as a diagnostic); fifths with fewer than
10 errors are pooled with the next brighter fifth. For this dataset:

| link | | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| mean | idiosyncratic s.d. | 0.259 | 0.259 | 0.272 | 0.140 | 0.136 |
| mean | common s.d. | 0.072 | 0.072 | 0.050 | 0.031 | 0.023 |
| mean | errors inside ±1.96 √(sd² + common²) | 93.6 % | 95.2 % | 95.1 % | 94.8 % | 94.6 % |
| PW | idiosyncratic s.d. | 0.366 | 0.366 | 0.230 | 0.118 | 0.088 |
| PW | common s.d. | 0.055 | 0.055 | 0.035 | 0.030 | 0.020 |
| PW | errors inside ±1.96 √(sd² + common²) | 95.1 % | 94.6 % | 94.9 % | 95.0 % | 95.1 % |

### 4.4 The links (audit R3, R4)

In the anchor year 2013, with m the family's headline (the plain mean for the mean link, the PW mean for the PW link):

- Derived side: a_X = ln m(g(V₂₀₁₃)), g trained on 2014.
- DMSP side: a_D = ln m(D₂₀₁₃).
- The raw link: ln L̂ = a_X − a_D.

A side is **usable** if m × N ≥ 1 DN·px and at least 2 pixels are lit (audit R3). A unit is
**identified** if both sides are usable:
- mean link: 188 of 343 (by fifth: 0, 12, 45, 63, 68); the legacy rule
  (both anchors above 0) would identify 197.
- PW link: 191 of 343 (by fifth: 0, 13, 46, 64, 68); the legacy rule
  (both anchors above 0) would identify 194.

The anchors are one year (2013) on both sides (the owner's choice at checkpoint 2 of version 1.0). Each side's
year-to-year noise in its own series is added to the error variance: σ²ᵢ = s²_emulator,Q + s²_era2,Q + s²_era1,Q (Q the
unit's fifth). Anchors on multi-year lines are reported as a sensitivity (`links.csv`, `ln_L_hat_multi`; correlation
with the one-year raw link 0.931 for the mean link and
0.931 for the PW link).

### 4.5 Shrinkage (audit R2)

The raw links are shrunk toward a prior that depends on the unit's fifth group and department: ln Lᵢ = xᵢ′β + uᵢ + eᵢ,
eᵢ ~ N(0, σ²ᵢ), with a Student-t random effect uᵢ (ν = 4, as a scale mixture uᵢ | λᵢ ~ N(0, τ²_g/λᵢ)). τ²_g is
estimated by fifth group (fifths pooled upward until a group has at least 10 identified units) with an EM algorithm on
the Li–Lahiri adjusted likelihood, which keeps τ² away from 0 (the owner's choice at checkpoint 2 of version 1.0), and
a degrees-of-freedom correction n/(n − p) (1.068 for the mean link,
1.067 for the PW link). The posterior mean is `ln_L` = w ln L̂ + (1 − w) x′β̂ with
w = (τ²/λ)/(τ²/λ + σ²), and its variance w σ² + (1 − w)² x′V_β x. Units not identified get w = 0: the prior and its
variance.

| mean link: group | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| τ² | 0.6313 | 0.3161 | 0.1209 | 0.0336 |

| PW link: group | 2 | 3 | 4 | 5 |
|---|---|---|---|---|
| τ² | 1.2969 | 0.4637 | 0.0979 | 0.0190 |

The total s.d. of a unit's link, `link_sd_<family>`, is √(posterior variance + `link_common_sd_<family>`²). By fifth:

| link | | fifth 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| mean | median `link_sd_mean` | 1.167 | 1.166 | 0.410 | 0.254 | 0.148 |
| mean | median link factor exp(`link_ln_mean`) | 0.82 | 0.82 | 1.15 | 0.88 | 0.84 |
| PW | median `link_sd_pw` | 1.654 | 1.654 | 0.423 | 0.228 | 0.118 |
| PW | median link factor exp(`link_ln_pw`) | 1.01 | 1.01 | 1.02 | 0.72 | 0.76 |

### 4.6 The images and the statistics of a family

Each family has its own pixel image, the same in era 2 and different in era 1:
- era 2 (2014–2024): X_t × `adj_2017_<family>` (1 before 2017);
- era 1 (1992–2013): D*_t × exp(`link_ln_<family>`), the factor the same for all the unit's pixels.

**The mean-link image gives every area statistic, the PW-link image every people statistic** (the two-family rule).
Because a link is one positive factor per unit, every statistic that scales with light (the sum, the mean, the
minimum, the percentiles, the maximum, the SD, light per person) is, in era 1, the factor times the same statistic of
the era-1 source (2009: of the repaired D*); the zonal engine on the images reproduces this identity.
A count of lit pixels or a lit share cannot be linked this way: a factor moves only its threshold. These statistics
are left out of the reharmonized dataset. The inequality statistics, the CV and the Gini among them, do not change at
all when every pixel of a unit is multiplied by one factor: since 2.2 they are computed on the images of their
family, with the lit pixels read from the source image (a link rescales light, it does not change what the sensor
saw lit), and they equal those of [`dmsp-like-original`](../dmsp-like-original/INEQUALITY.md) wherever the image is the source
times one factor per unit ([INEQUALITY.md](INEQUALITY.md) §6; D42).

The two linked headlines are the reharmonization's own values:
- `ntl_mean_rh` and `ntl_pw_rh`, with the interval × exp(± 1.96 `link_sd_<family>`) in era 1 (`_lo`, `_hi`); where the
  era-1 source is 0 the value is 0 and `flag_rh_dark_<family>` = 1 (3,895 and 3,921 unit-years);
- `ntl_mean_rh_ds`, `ntl_pw_rh_ds`: the same series on the era-1 scale (era 2 divided by the link).

### 4.7 Sensitivities

- **Blur (R6):** the Fourier blur zeroed below 1e-3 instead of the kernel cut at 4σ changes `ln_L` by at most
  0.871 for the mean link and 0.461 for the PW link.
- **Anchors (R4):** multi-year line anchors (`ln_L_hat_multi`), above.
- **Fire and flares (R3):** treating as unidentified the 34 units with the highest legacy
  fire-excess share changes the other units' `ln_L` by a median of 0.041
  (mean link) and 0.008 (PW link).

## 5. Checks of the computation

| check | result |
|---|---|
| the local engine against Earth Engine, the 1.0 statistics of the original DMSP-like dataset (all but `ntl_pw_tv`, which only Earth Engine computes), every unit and year | 0 failures |
| the local engine against Earth Engine's minimum, maximum and SD, every unit and year | largest relative difference 1.7e-12 (SD), 0.0e+00 (maximum) |
| the local engine against the independent implementation, every statistic, unit, department and year | passes |
| the inequality engine against its independent implementation, every inequality statistic, unit, department and year (1e-10) | largest relative difference 7.7e-14 |
| every column of version 2.1, unchanged (`pipelines/regression/v21_columns.py`) | enforced: a difference stops the build |
| membership fingerprints reproduced locally | yes |
| the ported code with legacy options reproduces the legacy links (regression gate) | yes |
| the zonal engine on the images reproduces the reharmonization's headlines | largest relative difference 1.5e-14 (mean), 7.5e-15 (PW) |
| where the image is the source times one factor per unit, every statistic against the original's (times the factor, for a statistic that scales; unchanged, for an inequality statistic) | largest relative difference 2.1e-12 |
| the reharmonized images built in Earth Engine, reduced there, against the panel (all years) | largest relative difference 1.5e-14 (mean link), 8.2e-15 (PW link) |
| the COGs of `rasters/`, reduced locally, against every statistic of the panel | largest relative difference 1.5e-14 (mean link), 7.3e-15 (PW link) |
| the Stata file against the CSV (`check_panel_dta.py`) | every value equal |
| every number of the documents re-derived (`verify_claims.py`) | [CLAIMS.md](CLAIMS.md) |

**The other statistics at the seam (descriptive).** `pipelines/reharmonize/seam_stats.py` sets, for each statistic
that scales with light in the dashboard's menu up to 2.2 (`registry.SEAM_CHECK`, kept when the menu was curated: DECISIONS
D47), the median unit's log change across the seam against the
30 ordinary windows of the same length inside an era (no partial year, not across January 2017), as criterion
C1 does for the two evaluated statistics: z = (seam − ordinary median) / (1.4826 MAD) and the seam's rank p. It is a
description, not part of the frozen evaluation; the results are in [DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam).

## 6. The pixel products

`rasters/mean/` and `rasters/pw/` hold the pixel values of the two images of each year (float64 Cloud-Optimized
GeoTIFF, DEFLATE with a floating-point predictor, the source's grid, NaN outside the units): 6.0 MB and
6.0 MB for 33 years. The files are those of NTL4Bolivia 1.0, unchanged (their
tags still name the 1.0 datasets `dmsp-like-reharmonized-mean` and `dmsp-like-reharmonized-pw`; `rasters/README.md`). The same images are built
in Earth Engine from the source assets, the per-unit factors painted on the unit labels, and exported as public image
collections, `projects/ee-carlosmendez777/assets/ntl4bolivia/rh/dmsp-like-reharmonized-mean` and `.../dmsp-like-reharmonized-pw`.

## 7. The evaluation

The plain mean and the PW mean of the four datasets (eight series) are compared on ten criteria frozen before the run
([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)): continuity at the seam by fifth (C1) and the power of that
test (C2); within-department rank correlations with census changes across the seam (C3), within an era (C4) and with
levels (C5); agreement between the two series (C6); missingness (C7); and, for the reharmonized series, placebo-seam
accuracy (C8), held-out interval coverage (C9) and anchor noise (C10). Version 2.0 publishes them as two statistics of
each dataset (amendment 1 of the criteria, which changes no number). The results are in
[README.md](README.md#what-the-common-evaluation-found) and `evaluation/results/dmsp-like-reharmonized/<statistic>.json`. The other
statistics were not evaluated.
