# VIIRS-like monthly, reharmonized: night lights for Bolivia's 343 municipalities, month by month, April 1992 – December 2024

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · **README** · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

> **NTL4Bolivia 2.2** adds 10 statistics of how unequal the light is inside each unit, a core set of the
> annual datasets' ([INEQUALITY.md](INEQUALITY.md)). Every column of version 2.1 is unchanged
> ([CHANGELOG.md](CHANGELOG.md)).

This is one of the two **monthly** datasets of NTL4Bolivia, new in version 2.1 ([all six datasets](../../README.md)).
For each of Bolivia's 343 municipalities and indigenous territories (SDSN Bolivia 2025 limits) and each month from
April 1992 to December 2024, it gives **32 zonal statistics** of the light of Cheng et al.'s (2026)
monthly VIIRS-like series: 15 over the unit's land pixels, 7 over its pixels weighted by where people
live and 10 of how unequal the light is inside the unit. They are statistics of the annual dataset
[`viirs-like-reharmonized`](../viirs-like-reharmonized/README.md) (all of its area and people statistics, and a core set of its
inequality statistics), computed in the same way, one month at a time. What the months add is what a year averages away: the seasons, and changes that last a few
weeks.

It is a **reharmonized** dataset. The series joins two satellite eras, era 1, 1992-04–2012-03 (reconstructed from DMSP), and era 2, 2012-04–2024-12 (VIIRS). The frozen seam check of the
monthly data ([`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)) found that the original monthly dataset breaks at
the seam, so here every era-1 month is rescaled, unit by unit, by a link estimated on the yearly means of the months.
There are two links per unit: the **mean link** rescales every area statistic and the **PW link** every people
statistic. A link rescales light, so it cannot fix a count or a share: the 6 statistics of that kind are
only in the original monthly dataset, [`viirs-like-monthly-original`](../viirs-like-monthly-original/README.md). The inequality statistics do not
change when light is rescaled; this dataset computes them on its own images ([INEQUALITY.md](INEQUALITY.md)). **The seam is smaller here but not
gone** (below).

| | |
|---|---|
| units | 343: 335 municipalities, 5 indigenous autonomies and 3 TIOC; key `geo_id` |
| months | April 1992 – December 2024, 393 months: 134,799 unit-months, no gaps (key `geo_id`, `period` = YYYY-MM); departments and Bolivia in `data/aggregates.csv` |
| statistics | 32, of those of [`viirs-like-reharmonized`](../viirs-like-reharmonized/DATA_GUIDE.md#7-the-statistics): area statistics over the land pixels of the month's year, people statistics weighted by WorldPop R2025A 2024, and inequality statistics in both ([INEQUALITY.md](INEQUALITY.md)) |
| headline statistics | `ntl_mean_rh` (the plain mean) and `ntl_pw_rh` (the PW mean), each with a 95 % interval in era 1 (`_lo`, `_hi`); judged at the seam only, not against census benchmarks |
| quality flags | `flag_obs_gap` (clouds), `flag_fire` (fires), `flag_repeat_months` (repeated reconstructed months), `flag_viirs_2012` (the first VIIRS months), with the shares behind them |
| pixels | 15″ (about 464 m), a pixel belongs to the unit that contains its centre |
| eras | era 1, 1992-04–2012-03 (reconstructed from DMSP), and era 2, 2012-04–2024-12 (VIIRS) |
| zeros | `ntl_mean_rh` is 0 in 3.8 % of unit-months (era 1: 4.6 %; era 2: 2.4 %); `ntl_pw_rh` is 0 in 6.1 % of unit-months (era 1: 8.5 %; era 2: 2.4 %) |
| version | 2.2, 2026-12-07 (new in NTL4Bolivia 2.1) |
| license | CC BY 4.0 ([LICENSE.md](LICENSE.md)); the sources' terms in [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license) |

## What the seam check found

The annual datasets were judged by the common evaluation; its census and atlas criteria are annual and were not
applied to months. The monthly data were judged at the seam only, by amendment 2 of the frozen criteria
([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md#amendment-2-2026-12-06-the-monthly-viirs-like-datasets-seam-check), written and frozen before it ran). Its test
compares, in each fifth of brightness, the change of the log over the twelve 12-month windows that straddle the seam
(same calendar month at both ends, so the seasons cancel) with every other block of twelve such windows inside one
era. The rule was: reharmonize unless both headline statistics pass. **Both failed** (M1 and M3), so
`viirs-like-monthly-reharmonized` was built.

How far the seam block's change lies from the ordinary blocks' median, in log points, by fifth of brightness
(`pipelines/reharmonize/results/seam_stats_monthly.json`; the annual datasets' seam, 2011 to 2013 against the ordinary
two-year changes, for comparison):

| statistic | series | fifth 1 (darkest) | 2 | 3 | 4 | 5 (brightest) |
|---|---|---|---|---|---|---|
| the plain mean | monthly original | +0.93 | −0.05 | −0.23 | −0.41 | −0.15 |
| the plain mean | monthly reharmonized (this dataset) | −0.13 | −0.32 | −0.20 | −0.21 | −0.03 |
| the plain mean | annual original | +1.38 | +0.40 | −0.12 | −0.24 | −0.02 |
| the plain mean | annual reharmonized | +0.24 | −0.01 | −0.09 | −0.11 | +0.06 |
| the PW mean | monthly original | +5.03 | +1.00 | +0.31 | +0.11 | +0.11 |
| the PW mean | monthly reharmonized (this dataset) | +0.33 | −0.44 | −0.26 | −0.29 | −0.15 |
| the PW mean | annual original | +5.48 | +1.74 | +0.55 | +0.35 | +0.27 |
| the PW mean | annual reharmonized | +0.50 | −0.03 | −0.05 | −0.02 | −0.02 |


The links remove most of the darkest fifth's seam. In the second to fourth fifths a seam of the other sign remains:
the months after the seam sit lower, relative to those before, than ordinary growth would put them. For the PW mean
this is an over-correction (the original's seam there was positive); for the plain mean the original's seam in the
third and fourth fifths was negative already. Part of it comes from the source: its first VIIRS months, April to December 2012, sit low against the rest of the VIIRS era in every fifth
(`flag_viirs_2012`). The annual reharmonized dataset over-corrects less (−0.09 and
−0.11 in the third and fourth fifths for the plain mean). The owner chose to publish this dataset with its
residual seam documented rather than tune the link to the test (DECISIONS.md, D33).

## Read this before you use it

- **Compare a month with the same month.** Light has a seasonal cycle. In the VIIRS era (2013–2024), Bolivia's plain
  mean is lowest in January–March (0.88, 0.89 and 0.89 times its average month) and highest in August
  (1.10). Part of the cycle is not a change of light on the ground: clouds (below) and fires (below). Use
  12-month changes (same calendar month), or a 12-month mean.
- **Cloudy months read dark.** Where VIIRS saw a pixel through no cloud-free night of the month, the source's value is
  0. `obs_none_share` and `obs_none_light_share` measure this; `flag_obs_gap` = 1 when more than 10 % of the unit's
  usual light was unobserved (1,353 unit-months of 270 units, 332 of them in January and
  226 in December). Before April 2012 the source does not say.
- **Fires add light.** The source screens no fires; `flag_fire` = 1 when more than 10 % of the month's light lies in
  pixels with a MODIS active fire (3,968 unit-months, most in August–October: 985 in September).
- **The links are estimates, and the seam is not gone.** Era-1 values are the source's era-1 values times
  exp(`link_ln_mean`) (area statistics) or exp(`link_ln_pw`) (people statistics). For 36 units the mean link,
  and for 47 the PW link, is a prior. Carry the intervals (`_lo`, `_hi`), and see the residual seam above.
- **The first VIIRS months sit low.** April–December 2012 (`flag_viirs_2012` = 1) are low against the VIIRS era's
  trend in every fifth, in the source itself. Do not use them as a base month.
- **A step in January 2017.** The source's VIIRS input changed; dim units step up. This dataset subtracts an offset c0 from every
  pixel from January 2017, as the annual one does; in the months that reduces the step of the dim fifths but does
  not remove it (DATA_GUIDE §8.4).
- **Reconstructed months.** Era 1 is reconstructed from DMSP-OLS by a model. In 5,730 unit-months the unit's
  image repeats another month of the same year exactly (`flag_repeat_months`): there the month-to-month change was
  not observed.
- **The people weight is fixed at 2024.** A people statistic moves only with light.
- **Inequality of light is not inequality of income.** Where many people live in dark pixels, the inequality
  statistics of the people mostly measure who has light; `ntl_pw_gini_lit_rh` measures inequality among the lit.
  Compare months within one era ([INEQUALITY.md](INEQUALITY.md) §5).

The full list is [DATA_GUIDE.md §8](DATA_GUIDE.md#8-caveats-read-before-you-regress) and [QUALITY.md](QUALITY.md#3-limitations-register).

## Files

| file | content |
|---|---|
| `data/panel.csv` | the panel: one row per unit and month, every statistic and flag, UTF-8 |
| `data/panel.dta` | the same in Stata 14+ format, labelled, `xtset mun_id ym` (`ym` is a monthly date, `%tm`) |
| `data/aggregates.csv` | the same statistics for the 9 departments and Bolivia, every month (exact zonal statistics) |
| `data/variables.csv` | the variable dictionary of every file of this dataset |
| `data/codebook.pdf` | Stata's describe, notes and codebook |
| `data/links.csv` | the links of each unit, one row per unit and family (`mean`, `pw`) |
| `validation/placebo_tasks.csv` | the backtest errors of the method and of persistence, by family |
| `validation/claims.json` | every number in these documents, for `verify_claims.py` |
| `validation/notebook_summary.json` | every number the notebook's text quotes, written by the notebook |
| `notebooks/monthly.ipynb`, `.html` | the months, executed: Bolivia month by month, the seasons of each era, clouds and fires, the seam by fifth, the months against the annual dataset |
| `notebooks/inequality.ipynb`, `.html` | the inequality statistics: the electrification margin, the median unit over time, Bolivia within and between units |
| `SHA256SUMS` | checksums of every file |

The monthly source images over Bolivia are in [`rasters/viirs-like-monthly/`](../../rasters/README.md), one GeoTIFF
per month; the reharmonized pixel values are not stored, and `pipelines/reharmonize/monthly_rh.py` rebuilds any month.
Shared files (boundaries, units and fifths, census population) are in [`datasets/_shared/`](../_shared/README.md).

## Quick start

```python
import numpy as np, pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='period', values='ntl_pw_rh')   # 343 units x 393 months
g = np.log(W['2024-06']) - np.log(W['2023-06'])                       # a 12-month change: same calendar month
```

```stata
use data/panel.dta, clear        // already xtset mun_id ym
generate d12 = S12.ln_ntl_pw_rh     // the 12-month change of the log
```

```r
P <- read.csv("data/panel.csv", colClasses = c(geo_id = "character", ine_mun_id = "character", period = "character"))
```

## Cite

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set
> `viirs-like-monthly-reharmonized`, version 2.2]. Nagoya University. https://doi.org/10.5281/zenodo.24919719

and name the statistic you use. Cite also the sources (Cheng et al., 2026, for the light; WorldPop for the people
weight; EOG and FIRMS for the flags): [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license),
[`references.bib`](references.bib), [`CITATION.cff`](CITATION.cff).
