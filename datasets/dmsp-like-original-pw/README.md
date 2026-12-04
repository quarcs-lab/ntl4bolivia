# DMSP-like, original, population-weighted mean: night lights for Bolivia's 343 municipalities, 1992–2024

`dmsp-like-original-pw` · NTL4Bolivia 1.0 · **README** · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This is one of the eight datasets of **NTL4Bolivia 1.0** ([all eight](../../README.md)). For each of Bolivia's
343 municipalities and indigenous territories (SDSN Bolivia 2025 limits) and each year 1992–2024, it gives
the population-weighted mean of the DMSP-like light value over the 30″ (about 928 m) pixels whose centre is in the unit, each pixel weighted by the WorldPop 2024 population inside it (the same weight in every year). The light comes from the DMSP-like series of Chiovelli et al. (2026).
It is an **original** dataset: the source's values are aggregated as they are. The DMSP-like series joins two satellite
eras, era 1, 1992–2013 (DMSP-OLS), and era 2, 2014–2024 (derived from VIIRS), so a change across 2013–2014 mixes growth with a change of satellite. The
reharmonized version of this measure is [`dmsp-like-reharmonized-pw`](../dmsp-like-reharmonized-pw/README.md).

| | |
|---|---|
| units | 343: 335 municipalities, 5 indigenous autonomies and 3 TIOC; key `geo_id` |
| years | 1992–2024, annual: 11,319 unit-years, no gaps |
| measure | `ntl_pw`, in DN |
| pixels | 30″ (about 928 m), a pixel belongs to the unit that contains its centre |
| weight | WorldPop R2025A, 2024, summed into each light pixel; fixed for all years |
| eras | era 1, 1992–2013 (DMSP-OLS), and era 2, 2014–2024 (derived from VIIRS) |
| zeros | 44.5 % of unit-years are 0 (era 1: 52.0 %; era 2: 29.5 %) |
| version | 1.0, 2026-12-04 |
| license | CC BY 4.0 ([LICENSE.md](LICENSE.md)); the sources' terms in [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license) |

## What the common evaluation found

All eight datasets were evaluated on the same criteria, written and frozen before the run
([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)). The common evaluation does not recommend this dataset for any of the three purposes: for each, another DMSP-like dataset is as good or better by the frozen rules, or (across the seam) none qualifies.

| criterion | this dataset |
|---|---|
| C5 levels: mean within-department rank correlation with census and atlas benchmarks (2001, 2012, 2024) | 0.627 (95 % CI 0.526 to 0.700) |
| C4 growth within an era: the same, for census changes | 0.131 (0.037 to 0.222) |
| C3 growth across the seam: the same, for census changes that span it | 0.212 (0.116 to 0.297) |
| C1 continuity at the seam, by fifth of brightness | passes |
| C2 power of C1 to detect a graded seam of 0.5 log points | 0.10 (needed: 0.80) |
| C7 unit-years at zero or missing | 44.5 % |

The scorecard of all eight is [`evaluation/scorecard.md`](../../evaluation/scorecard.md); the recommendation by purpose,
[`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## Read this before you use it

- **The seam.** DMSP-like changes satellite between 2013 and 2014. In this dataset the median change across
  the seam is – log points in the darkest fifth of units and
  −0.19 in the brightest. Do not read a change that spans the seam as growth.
- **Zeros.** 44.5 % of unit-years are 0: DMSP-OLS leaves dim places dark. A log
  drops them; say how many units a growth rate uses.
- **A step in January 2017.** The VIIRS input of the source changed; dim units step most.
- **The weight is fixed at 2024.** The measure moves only with light, never with where people live.

The full list is [DATA_GUIDE.md §8](DATA_GUIDE.md#8-caveats-read-before-you-regress).

## Files

| file | content |
|---|---|
| `data/panel.csv` | the panel: one row per unit and year, UTF-8 |
| `data/panel.dta` | the same in Stata 14+ format, labelled, `xtset mun_id year` |
| `data/variables.csv` | the variable dictionary of every file of this dataset |
| `data/codebook.pdf` | Stata's describe, notes and codebook |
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
W = P.pivot(index='geo_id', columns='year', values='ntl_pw')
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
> `dmsp-like-original-pw`, version 1.0]. Nagoya University.

and the sources (Chiovelli et al. (2026) for the light, WorldPop for the weight): [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license), [`references.bib`](references.bib), [`CITATION.cff`](CITATION.cff).
