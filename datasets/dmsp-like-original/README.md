# DMSP-like, original: night lights for Bolivia's 343 municipalities, 1992–2024

`dmsp-like-original` · NTL4Bolivia 2.2 · **README** · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

> **NTL4Bolivia 2.2** adds 61 statistics of how unequal the light is inside each unit
> ([INEQUALITY.md](INEQUALITY.md)): in three views (the land, the people, light per person), between its
> settlements, and, for departments and Bolivia, split into the part within units and the part between them. Every
> column of version 2.1 is unchanged ([CHANGELOG.md](CHANGELOG.md)). Version 2.1 added two monthly datasets,
> [`viirs-like-monthly-original`](../viirs-like-monthly-original/README.md) and [`viirs-like-monthly-reharmonized`](../viirs-like-monthly-reharmonized/README.md).

This is one of the four annual datasets of **NTL4Bolivia 2.2** ([all six](../../README.md)). For each of
Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits) and each year 1992–2024, it gives
**99 zonal statistics** of the DMSP-like light of Chiovelli et al. (2026): 27 over the unit's land pixels
(the plain mean, the total, the minimum, percentiles, the maximum, the spread, lit pixels and their share, ...),
11 over its pixels weighted by where people live (the population-weighted mean, the light of the median
resident, ...) and 61 of how unequal the light is inside the unit (24 of them in 2015–2024 only).
[DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics) lists them all; [INEQUALITY.md](INEQUALITY.md) explains the
inequality statistics.

It is an **original** dataset: the source's values are reduced as they are. The DMSP-like series joins two satellite
eras, era 1, 1992–2013 (DMSP-OLS), and era 2, 2014–2024 (derived from VIIRS), so a change across 2013–2014 mixes growth with a change of satellite. The
reharmonized version of this dataset is [`dmsp-like-reharmonized`](../dmsp-like-reharmonized/README.md).

| | |
|---|---|
| units | 343: 335 municipalities, 5 indigenous autonomies and 3 TIOC; key `geo_id` |
| years | 1992–2024, annual: 11,319 unit-years, no gaps; departments and Bolivia in `data/aggregates.csv` |
| statistics | 99: area statistics over the year's land pixels (permanent water by year and salt flats left out), people statistics over all of the unit's pixels, weighted by WorldPop R2025A 2024 (fixed for all years), and inequality statistics in both ([INEQUALITY.md](INEQUALITY.md)) |
| evaluated | `ntl_mean` (the plain mean) and `ntl_pw` (the PW mean); the other statistics were not evaluated |
| pixels | 30″ (about 928 m), a pixel belongs to the unit that contains its centre |
| eras | era 1, 1992–2013 (DMSP-OLS), and era 2, 2014–2024 (derived from VIIRS) |
| zeros | `ntl_mean` is 0 in 44.0 % of unit-years (era 1: 51.6 %; era 2: 28.9 %); `ntl_pw` is 0 in 44.5 % of unit-years (era 1: 52.0 %; era 2: 29.5 %) |
| version | 2.2, 2026-12-07 |
| license | CC BY 4.0 ([LICENSE.md](LICENSE.md)); the sources' terms in [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license) |

## What the common evaluation found

The plain mean and the PW mean of the four datasets, eight series in all, were evaluated on the same criteria,
written and frozen before the run ([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)). The other statistics
were not evaluated.
- The common evaluation recommends the plain mean of this dataset (`ntl_mean`), among the four evaluated DMSP-like series, for levels (a cross-section in one year) and growth within an era.
- The common evaluation does not recommend the PW mean of this dataset (`ntl_pw`) for any of the three purposes: for each, another DMSP-like series is as good or better by the frozen rules, or (across the seam) none qualifies.

| criterion | `ntl_mean` | `ntl_pw` |
|---|---|---|
| C5 levels: mean within-department rank correlation with census and atlas benchmarks (2001, 2012, 2024) | 0.675 (95 % CI 0.594 to 0.739) | 0.627 (95 % CI 0.526 to 0.700) |
| C4 growth within an era: the same, for census changes | 0.149 (0.051 to 0.236) | 0.131 (0.037 to 0.222) |
| C3 growth across the seam: the same, for census changes that span it | 0.195 (0.107 to 0.273) | 0.212 (0.116 to 0.297) |
| C1 continuity at the seam, by fifth of brightness | passes | passes |
| C2 power of C1 to detect a graded seam of 0.5 log points (needed: 0.80) | 0.10 | 0.10 |
| C7 unit-years at zero or missing | 44.0 % | 44.5 % |

The scorecard of all eight series is [`evaluation/scorecard.md`](../../evaluation/scorecard.md); the recommendation by
purpose, [`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## Read this before you use it

- **Pick a statistic, and name it.** The statistics answer different questions: the plain mean describes the
  territory, the PW mean the places where people live, the maximum a unit's brightest spot. Many are 0 in most units
  (the minimum and the lower percentiles: most land pixels are dark); [DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics)
  says which, and `notebooks/statistics.html` shows them side by side. Only `ntl_mean` and `ntl_pw` were evaluated.
- **The seam.** DMSP-like changes satellite between 2013 and 2014. Across it, the median change is
  – log points in the darkest fifth of units and −0.10 in the brightest for the plain mean,
  – log points in the darkest fifth of units and −0.19 in the brightest for the PW mean.
  Do not read a change that spans the seam as growth.
- **Zeros.** A log drops a zero; say how many units a growth rate uses. DMSP-OLS leaves dim places dark.
- **A step in January 2017.** The VIIRS input of the source changed; dim units step most.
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
| `validation/anomalies.csv` | unit-years flagged by the anomaly screens on `ntl_mean` and `ntl_pw` (column `statistic`) |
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
W = P.pivot(index='geo_id', columns='year', values='ntl_pw')    # or any statistic's column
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
> `dmsp-like-original`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719

and name the statistic you use. Cite also the sources (Chiovelli et al. (2026) for the light, WorldPop for the people
weight): [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license), [`references.bib`](references.bib), [`CITATION.cff`](CITATION.cff).
