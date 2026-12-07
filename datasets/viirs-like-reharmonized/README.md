# VIIRS-like, reharmonized: night lights for Bolivia's 343 municipalities, 1992–2024

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · **README** · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

> **NTL4Bolivia 2.2** adds 61 statistics of how unequal the light is inside each unit
> ([INEQUALITY.md](INEQUALITY.md)): in three views (the land, the people, light per person), between its
> settlements, and, for departments and Bolivia, split into the part within units and the part between them. Every
> column of version 2.1 is unchanged ([CHANGELOG.md](CHANGELOG.md)). Version 2.1 added two monthly datasets,
> [`viirs-like-monthly-original`](../viirs-like-monthly-original/README.md) and [`viirs-like-monthly-reharmonized`](../viirs-like-monthly-reharmonized/README.md).

This is one of the four annual datasets of **NTL4Bolivia 2.2** ([all six](../../README.md)). For each of
Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits) and each year 1992–2024, it gives
**83 zonal statistics** of the VIIRS-like light of Cheng et al. (2026): 15 over the unit's land pixels
(the plain mean, the total, the minimum, percentiles, the maximum, the spread, ...),
7 over its pixels weighted by where people live (the population-weighted mean, the light of the median
resident, ...) and 61 of how unequal the light is inside the unit (24 of them in 2015–2024 only).
[DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics) lists them all; [INEQUALITY.md](INEQUALITY.md) explains the
inequality statistics.

It is a **reharmonized** dataset: the VIIRS-like series joins two satellite eras, era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS). Here
era 1 is rescaled, unit by unit, by a link estimated where the eras meet, so that a change across the seam
(2011 to 2013) is measured on one scale. There are two links per unit: the **mean link** rescales
every area statistic and the **PW link** every people statistic. Each era-1 value of the two linked statistics comes
with a 95 % interval that carries the link's uncertainty. A link rescales light, so it cannot fix a count or a share:
the 7 statistics of that kind (lit pixels and the people in them, lit shares) are only in the
original dataset, [`viirs-like-original`](../viirs-like-original/README.md). The inequality statistics do not change when light is
rescaled; this dataset computes them on its own images ([INEQUALITY.md](INEQUALITY.md)).

| | |
|---|---|
| units | 343: 335 municipalities, 5 indigenous autonomies and 3 TIOC; key `geo_id` |
| years | 1992–2024, annual: 11,319 unit-years, no gaps; departments and Bolivia in `data/aggregates.csv` |
| statistics | 83: area statistics over the year's land pixels (permanent water by year and salt flats left out), people statistics over all of the unit's pixels, weighted by WorldPop R2025A 2024 (fixed for all years), and inequality statistics in both ([INEQUALITY.md](INEQUALITY.md)) |
| evaluated | `ntl_mean_rh` (the plain mean) and `ntl_pw_rh` (the PW mean), each with a 95 % interval in era 1 (`_lo`, `_hi`); the other statistics were not evaluated |
| pixels | 15″ (about 464 m), a pixel belongs to the unit that contains its centre |
| eras | era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS) |
| zeros | `ntl_mean_rh` is 0 in 3.7 % of unit-years (era 1: 4.9 %; era 2: 2.0 %); `ntl_pw_rh` is 0 in 6.0 % of unit-years (era 1: 8.6 %; era 2: 2.1 %) |
| version | 2.2, 2026-12-07 |
| license | CC BY 4.0 ([LICENSE.md](LICENSE.md)); the sources' terms in [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license) |

## What the common evaluation found

The plain mean and the PW mean of the four datasets, eight series in all, were evaluated on the same criteria,
written and frozen before the run ([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)). The other statistics
were not evaluated.
- The common evaluation does not recommend the plain mean of this dataset (`ntl_mean_rh`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.
- The common evaluation does not recommend the PW mean of this dataset (`ntl_pw_rh`) for any of the three purposes: for each, another VIIRS-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

| criterion | `ntl_mean_rh` | `ntl_pw_rh` |
|---|---|---|
| C5 levels: mean within-department rank correlation with census and atlas benchmarks (2001, 2012, 2024) | 0.654 (95 % CI 0.580 to 0.716) | 0.613 (95 % CI 0.535 to 0.678) |
| C4 growth within an era: the same, for census changes | 0.019 (−0.062 to 0.102) | 0.021 (−0.063 to 0.096) |
| C3 growth across the seam: the same, for census changes that span it | 0.025 (−0.044 to 0.088) | 0.050 (−0.021 to 0.112) |
| C1 continuity at the seam, by fifth of brightness | passes | fails |
| C2 power of C1 to detect a graded seam of 0.5 log points (needed: 0.80) | 0.64 | 1.00 |
| C7 unit-years at zero or missing | 3.7 % | 6.0 % |
| C8 placebo seams: median absolute error of the method, and of persistence | 0.172 and 0.231 | 0.200 and 0.235 |
| C9 held-out coverage of the 95 % intervals, lowest fifth | 94.3 % | 94.4 % |

The scorecard of all eight series is [`evaluation/scorecard.md`](../../evaluation/scorecard.md); the recommendation by
purpose, [`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## Read this before you use it

- **Pick a statistic, and name it.** The statistics answer different questions: the plain mean describes the
  territory, the PW mean the places where people live, the maximum a unit's brightest spot. Many are 0 in most units
  (the minimum and the lower percentiles: most land pixels are dark); [DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics)
  says which, and `notebooks/statistics.html` shows them side by side. Only `ntl_mean_rh` and `ntl_pw_rh` were evaluated.
- **The links are estimates.** Era-1 values are the source's era-1 values times exp(`link_ln_mean`) (area statistics)
  or exp(`link_ln_pw`) (people statistics). For 34 of the 343 units the mean link, and for
  46 the PW link, could not be measured from the unit's own light: the link is a prior predicted from
  similar units, and their intervals are wide. Use `ntl_mean_rh_lo`/`_hi` and `ntl_pw_rh_lo`/`_hi`, and the family's
  `link_common_sd` for aggregates.
- **A residual seam in the darkest fifth of the PW mean.** The evaluation finds that the darkest fifth still steps by
  +0.54 log points across the seam (C1 fails for `ntl_pw_rh`). This is a
  known limitation of version 1.0, unchanged in 2.2 ([QUALITY.md](QUALITY.md), L01).
- **The other statistics were linked, not tested.** A link was fitted so that its own headline (the plain mean, or the
  PW mean) continues across the seam. The other statistics of a family are multiplied by the same factor; whether
  each is continuous was not part of the evaluation. In the descriptive check of the seam
  ([QUALITY.md §2.7](QUALITY.md#27-the-statistics-that-were-not-evaluated)),
  `ntl_max` and `ntl_sd` change across the seam more than in any ordinary window of the same length.
- **Zeros.** A log drops a zero; say how many units a growth rate uses.
- **Nine-month years.** 1992 and 2012 cover April to December only (`partial_year` = 1). Use 1993 and 2013 as endpoints.
- **A step in January 2017.** The VIIRS input of the source changed; dim units step most. This dataset corrects it with a per-pixel offset (c0).
- **The people weight is fixed at 2024.** A people statistic moves only with light, never with where people live
  (the `_tv` inequality statistics, 2015–2024 only, use each year's WorldPop).
- **Inequality of light is not inequality of income.** Where many people live in dark pixels, the inequality
  statistics of the people mostly measure who has light; their `_lit` versions measure inequality among the lit.
  Compare years within one era: a change of satellite changes how light is spread ([INEQUALITY.md](INEQUALITY.md) §5).

The full list is [DATA_GUIDE.md §8](DATA_GUIDE.md#8-caveats-read-before-you-regress).

## Files

| file | content |
|---|---|
| `data/panel.csv` | the panel: one row per unit and year, every statistic, UTF-8 |
| `data/panel.dta` | the same in Stata 14+ format, labelled, `xtset mun_id year` |
| `data/aggregates.csv` | the same statistics for the 9 departments and Bolivia (exact zonal statistics, not averages of units) |
| `data/variables.csv` | the variable dictionary of every file of this dataset |
| `data/codebook.pdf` | Stata's describe, notes and codebook |
| `data/links.csv` | the links of each unit, one row per unit and family (`mean`, `pw`): anchors, raw link, error variance, posterior, prior, weight |
| `validation/placebo_tasks.csv` | the backtest errors of the method and of persistence, by family (evaluation C8, C9) |
| `rasters/mean/`, `rasters/pw/` | the reharmonized pixel values of each family, one GeoTIFF (COG, float64) per year; also on Earth Engine |
| `validation/anomalies.csv` | unit-years flagged by the anomaly screens on `ntl_mean_rh` and `ntl_pw_rh` (column `statistic`) |
| `notebooks/statistics.ipynb`, `.html` | every statistic at a glance: zeros, rank agreement, Bolivia over time, the seam |
| `notebooks/inequality.ipynb`, `.html` | the inequality statistics: the electrification margin, the median unit over time, Bolivia within and between units |
| `notebooks/validation_<statistic>.ipynb`, `.html` | the validation notebooks of `ntl_mean` and `ntl_pw`, executed |
| `notebooks/anomalies_<statistic>.ipynb`, `.html` | the anomaly notebooks of `ntl_mean` and `ntl_pw`, executed |
| `validation/claims.json` | every number in these documents, for `verify_claims.py` |
| `SHA256SUMS` | checksums of every file |

Shared files (boundaries, census and atlas benchmarks, the census population, the common fifths) are in
[`datasets/_shared/`](../_shared/README.md).

## Quick start

```python
import pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='year', values='ntl_pw_rh')    # or any statistic's column
```

```stata
use data/panel.dta, clear        // already xtset mun_id year
```

```r
P <- read.csv("data/panel.csv", colClasses = c(geo_id = "character", ine_mun_id = "character"))
```

Map it with the boundaries: `datasets/_shared/boundaries/bolivia343.geojson`, merged on `geo_id`.

## Cite

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `viirs-like-reharmonized`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719

and name the statistic you use. Cite also the sources (Cheng et al. (2026) for the light, WorldPop for the people
weight): [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license), [`references.bib`](references.bib), [`CITATION.cff`](CITATION.cff).
