# VIIRS-like, reharmonized, plain mean: night lights for Bolivia's 343 municipalities, 1992–2024

`viirs-like-reharmonized-mean` · NTL4Bolivia 1.0 · **README** · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This is one of the eight datasets of **NTL4Bolivia 1.0** ([all eight](../../README.md)). For each of Bolivia's
343 municipalities and indigenous territories (SDSN Bolivia 2025 limits) and each year 1992–2024, it gives
the plain mean of the VIIRS-like light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out). The light comes from the VIIRS-like series of Cheng et al. (2026).
It is a **reharmonized** dataset: the VIIRS-like series joins two satellite eras, era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS). Here
era 1 is rescaled, unit by unit, by a link estimated where the eras meet, so that a change across the seam
(2011 to 2013) is measured on one scale. Each era-1 value comes with a 95 % interval that carries the
link's uncertainty. The original measure, without the link, is [`viirs-like-original-mean`](../viirs-like-original-mean/README.md).

| | |
|---|---|
| units | 343: 335 municipalities, 5 indigenous autonomies and 3 TIOC; key `geo_id` |
| years | 1992–2024, annual: 11,319 unit-years, no gaps |
| measure | `ntl_mean_rh`, in nW/cm²/sr, with `ntl_mean_rh_lo` and `ntl_mean_rh_hi` (95 % interval, era 1) |
| pixels | 15″ (about 464 m), a pixel belongs to the unit that contains its centre |
| mask | permanent water by year (JRC) and salt flats left out |
| eras | era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS) |
| zeros | 3.7 % of unit-years are 0 (era 1: 4.9 %; era 2: 2.0 %) |
| version | 1.0, 2026-12-04 |
| license | CC BY 4.0 ([LICENSE.md](LICENSE.md)); the sources' terms in [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license) |

## What the common evaluation found

All eight datasets were evaluated on the same criteria, written and frozen before the run
([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)). The common evaluation does not recommend this dataset for any of the three purposes: for each, another VIIRS-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies.

| criterion | this dataset |
|---|---|
| C5 levels: mean within-department rank correlation with census and atlas benchmarks (2001, 2012, 2024) | 0.654 (95 % CI 0.580 to 0.716) |
| C4 growth within an era: the same, for census changes | 0.019 (−0.062 to 0.102) |
| C3 growth across the seam: the same, for census changes that span it | 0.025 (−0.044 to 0.088) |
| C1 continuity at the seam, by fifth of brightness | passes |
| C2 power of C1 to detect a graded seam of 0.5 log points | 0.64 (needed: 0.80) |
| C7 unit-years at zero or missing | 3.7 % |
| C8 placebo seams: median absolute error of the method, and of persistence | 0.172 and 0.231 |
| C9 held-out coverage of the 95 % intervals, lowest fifth | 94.3 % |

The scorecard of all eight is [`evaluation/scorecard.md`](../../evaluation/scorecard.md); the recommendation by purpose,
[`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## Read this before you use it

- **The link is an estimate.** Era-1 values are the source's era-1 values times exp(`link_ln`). For
  34 of the 343 units the unit's own link could not be measured, and the link is a prior predicted from
  similar units; their intervals are wide. Use `ntl_mean_rh_lo` and `ntl_mean_rh_hi`, and `link_common_sd` for aggregates.
- **Zeros.** 3.7 % of unit-years are 0. A log
  drops them; say how many units a growth rate uses.
- **Nine-month years.** 1992 and 2012 cover April to December only (`partial_year` = 1). Use 1993 and 2013 as endpoints.
- **A step in January 2017.** The VIIRS input of the source changed; dim units step most. This dataset corrects it with a per-pixel offset (c0).

The full list is [DATA_GUIDE.md §8](DATA_GUIDE.md#8-caveats-read-before-you-regress).

## Files

| file | content |
|---|---|
| `data/panel.csv` | the panel: one row per unit and year, UTF-8 |
| `data/panel.dta` | the same in Stata 14+ format, labelled, `xtset mun_id year` |
| `data/variables.csv` | the variable dictionary of every file of this dataset |
| `data/codebook.pdf` | Stata's describe, notes and codebook |
| `data/links.csv` | the link of each unit: anchors, raw link, error variance, posterior, prior, weight |
| `validation/placebo_tasks.csv` | the backtest errors of the method and of persistence (evaluation C8, C9) |
| `rasters/ntl4bolivia_viirs_like_reharmonized_mean_<year>.tif` | the reharmonized pixel values, one GeoTIFF (COG, float64) per year; also on Earth Engine |
| `validation/anomalies.csv` | unit-years flagged by the anomaly screens (spikes, level shifts, spatial outliers) |
| `notebooks/validation.ipynb`, `.html` | the validation notebook, executed |
| `notebooks/anomalies.ipynb`, `.html` | the anomaly notebook, executed |
| `validation/claims.json` | every number in these documents, for `verify_claims.py` |
| `SHA256SUMS` | checksums of every file |

Shared files (boundaries, census and atlas benchmarks, the common fifths, series-wide auxiliaries such as total
light) are in [`datasets/_shared/`](../_shared/README.md).

## Quick start

```python
import pandas as pd
P = pd.read_csv('data/panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
W = P.pivot(index='geo_id', columns='year', values='ntl_mean_rh')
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
> `viirs-like-reharmonized-mean`, version 1.0]. Nagoya University.

and the sources (Cheng et al. (2026) for the light): [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license), [`references.bib`](references.bib), [`CITATION.cff`](CITATION.cff).
