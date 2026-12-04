# VIIRS-like, original, plain mean: night lights for Bolivia's 343 municipalities, 1992–2024

`viirs-like-original-mean` · NTL4Bolivia 1.0 · **README** · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

This is one of the eight datasets of **NTL4Bolivia 1.0** ([all eight](../../README.md)). For each of Bolivia's
343 municipalities and indigenous territories (SDSN Bolivia 2025 limits) and each year 1992–2024, it gives
the plain mean of the VIIRS-like light value over the unit's land pixels (each 15″ (about 464 m) pixel whose centre is in the unit counts once, a dark pixel as 0; permanent water of that year and salt flats are left out). The light comes from the VIIRS-like series of Cheng et al. (2026).
It is an **original** dataset: the source's values are aggregated as they are. The VIIRS-like series joins two satellite
eras, era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS), so a change across 2011–2013 mixes growth with a change of satellite. The
reharmonized version of this measure is [`viirs-like-reharmonized-mean`](../viirs-like-reharmonized-mean/README.md).

| | |
|---|---|
| units | 343: 335 municipalities, 5 indigenous autonomies and 3 TIOC; key `geo_id` |
| years | 1992–2024, annual: 11,319 unit-years, no gaps |
| measure | `ntl_mean`, in nW/cm²/sr |
| pixels | 15″ (about 464 m), a pixel belongs to the unit that contains its centre |
| mask | permanent water by year (JRC) and salt flats left out |
| eras | era 1, 1992–2011 (reconstructed from DMSP), and era 2, 2012–2024 (VIIRS) |
| zeros | 3.7 % of unit-years are 0 (era 1: 4.9 %; era 2: 2.0 %) |
| version | 1.0, 2026-12-04 |
| license | CC BY 4.0 ([LICENSE.md](LICENSE.md)); the sources' terms in [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license) |

## What the common evaluation found

All eight datasets were evaluated on the same criteria, written and frozen before the run
([`evaluation/CRITERIA.md`](../../evaluation/CRITERIA.md)). The common evaluation recommends this dataset, among the four VIIRS-like datasets, for levels (a cross-section in one year) and growth within an era, and it is the recommended dataset for levels among all eight.

| criterion | this dataset |
|---|---|
| C5 levels: mean within-department rank correlation with census and atlas benchmarks (2001, 2012, 2024) | 0.647 (95 % CI 0.568 to 0.713) |
| C4 growth within an era: the same, for census changes | 0.019 (−0.062 to 0.102) |
| C3 growth across the seam: the same, for census changes that span it | −0.002 (−0.076 to 0.066) |
| C1 continuity at the seam, by fifth of brightness | fails |
| C2 power of C1 to detect a graded seam of 0.5 log points | 0.76 (needed: 0.80) |
| C7 unit-years at zero or missing | 3.7 % |

The scorecard of all eight is [`evaluation/scorecard.md`](../../evaluation/scorecard.md); the recommendation by purpose,
[`evaluation/RECOMMENDATION.md`](../../evaluation/RECOMMENDATION.md).

## Read this before you use it

- **The seam.** VIIRS-like changes satellite between 2011 and 2013. In this dataset the median change across
  the seam is +1.36 log points in the darkest fifth of units and
  +0.09 in the brightest. Do not read a change that spans the seam as growth.
- **Zeros.** 3.7 % of unit-years are 0. A log
  drops them; say how many units a growth rate uses.
- **Nine-month years.** 1992 and 2012 cover April to December only (`partial_year` = 1). Use 1993 and 2013 as endpoints.
- **A step in January 2017.** The VIIRS input of the source changed; dim units step most.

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
W = P.pivot(index='geo_id', columns='year', values='ntl_mean')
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
> `viirs-like-original-mean`, version 1.0]. Nagoya University.

and the sources (Cheng et al. (2026) for the light): [DATA_GUIDE.md §2](DATA_GUIDE.md#2-how-to-cite-and-the-license), [`references.bib`](references.bib), [`CITATION.cff`](CITATION.cff).
