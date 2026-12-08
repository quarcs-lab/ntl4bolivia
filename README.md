# NTL4Bolivia: The Subnational Nighttime Lights Atlas of Bolivia

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24919719.svg)](https://doi.org/10.5281/zenodo.24919719)

NTL4Bolivia 2.2 is a set of **six municipal night-light datasets** for Bolivia's 343 municipalities and indigenous
territories (SDSN Bolivia 2025 limits; 335 municipalities, 5 indigenous autonomies and 3 TIOC): four **annual**
datasets, every year 1992–2024, and two **monthly** ones, every month from April 1992 to December 2024 (new in 2.1).
Each carries **many zonal statistics** of the light (the plain mean, the population-weighted mean, the total, the
percentiles, the brightest pixel, the spread, the share of people in lit pixels, ...) for every municipality, every
department and the country, and (new in 2.2) **many indicators of how unequal the light is inside each
municipality**. One **common evaluation** says which of the two headline statistics to use for what. With the
**daily** nights of NASA's Black Marble, every night since January 2012 in a
[Google Earth Engine app](https://carlos-mendez.projects.earthengine.app/view/ntl4bolivia-black-marble-daily) (a viewer,
not one of the datasets; [`gee-apps/`](gee-apps/README.md)), the atlas covers three time scales: yearly, monthly and
daily.

The project takes the two global night-light series available for this period, as their authors built them, and
reharmonizes each for Bolivia's municipalities:

| | original | reharmonized |
|---|---|---|
| **VIIRS-like** | [`viirs-like-original`](datasets/viirs-like-original/README.md) | [`viirs-like-reharmonized`](datasets/viirs-like-reharmonized/README.md) |
| **DMSP-like** | [`dmsp-like-original`](datasets/dmsp-like-original/README.md) | [`dmsp-like-reharmonized`](datasets/dmsp-like-reharmonized/README.md) |
| **VIIRS-like, monthly** (2.1) | [`viirs-like-monthly-original`](datasets/viirs-like-monthly-original/README.md) | [`viirs-like-monthly-reharmonized`](datasets/viirs-like-monthly-reharmonized/README.md) |

- **The two series.** VIIRS-like (Cheng et al., 2026; radiance, 15″ pixels) reconstructs 1992–2011 from DMSP-OLS and
  uses VIIRS from 2012. DMSP-like (Chiovelli et al., 2026; digital numbers, 30″ pixels) uses DMSP-OLS until 2013 and
  derives DMSP-like values from VIIRS from 2014. Each joins two satellite eras at a **seam**.
- **Two families of statistics.** The area statistics describe a unit's land pixels (permanent water by year and salt
  flats left out), each pixel counted once by its centre; the plain mean is the headline. The people statistics weight
  each pixel by the people living in it in 2024 (WorldPop R2025A), the same weight in every year; the
  population-weighted (PW) mean is the headline. Every statistic is computed exactly over the unit's pixels and checked
  against an independent implementation and, where Earth Engine computes it, against Earth Engine.
- **Original and reharmonized.** The original datasets aggregate the source as it is. The reharmonized ones link, unit by
  unit, the older era to the newer one where they meet, with a 95 % interval for the link, and correct the January
  2017 step of the VIIRS input. Each unit has two links, one for the area statistics and one for the people
  statistics; counts and shares, which a link cannot rescale, are only in the original datasets.
- **Inequality inside each municipality (2.2).** In every dataset, every year (or month): the Gini, Theil, Atkinson,
  Hoover and top-share indices of the light over the unit's land, over its people (each with the light of the pixel
  they live in) and as light per person, each also among the lit only; the Night Light Development Index; the number
  of separate lit places, the brightest one's share of the light and of the people, and Moran's I; and the inequality
  between the unit's lit settlements. The annual datasets add the people-weighted ones with each year's WorldPop for
  2015–2024, and the departments' and the country's Theil indices split into the part inside the units and the part
  between them. The monthly datasets carry a core set. Each dataset's
  [`INEQUALITY.md`](datasets/viirs-like-original/INEQUALITY.md) defines them and says what they can and cannot tell:
  where many people live in the dark, the inequality among people mostly measures who has light; light is not income.
- **The monthly datasets (2.1).** Cheng et al.'s monthly VIIRS-like images (April 1992 to December 2024; VIIRS from
  April 2012), on the same units, grid, masks, weights and statistics as `viirs-like-original`, month by month, with
  three flags: months without a cloud-free VIIRS observation, light in fire pixels (MODIS), and repeated
  reconstructed months. A frozen check (amendment 2 of the criteria) found a seam in March to April 2012, so the
  reharmonized monthly dataset re-fits the VIIRS-like links on the yearly means of the months. It removes most of the
  darkest units' seam but leaves a downward one in the second to fourth fifths; its documents say so. Use the months
  for the seasons and short shocks, and the annual datasets for years.
- **Version 1.0** had eight datasets, one per series, kind and headline. They are the two headlines of the four 2.0
  datasets, with every value unchanged; each dataset's CHANGELOG maps every 1.0 column. The 1.0 packages are kept in
  the GitHub release `v1.0`. Version 2.1 adds the monthly datasets and leaves every data file of the four annual
  ones unchanged. Version 2.2 adds the inequality statistics as new columns and leaves every column of 2.1 unchanged
  (a check of the build compares each one's text).

## Which dataset and statistic for what

The plain mean and the PW mean of the four datasets, eight series in all, were evaluated on ten criteria written and
frozen before the evaluation ran ([`evaluation/CRITERIA.md`](evaluation/CRITERIA.md)): continuity at the seam and the
power of that test, within-department correlations with census and atlas benchmarks for levels and for changes,
agreement between the series, missingness, and, for the reharmonized series, placebo accuracy, interval coverage and
anchor noise. Version 2.0 relabels the eight 1.0 datasets as these eight series and changes no number (amendment 1 of
the criteria). The result is in [`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md) and
[`evaluation/scorecard.md`](evaluation/scorecard.md). In short:

- **Levels** (a cross-section in one year): the plain mean of the original datasets; overall,
  `viirs-like-original/ntl_mean`.
- **Growth within an era**: the plain mean of each series' original dataset.
- **Growth across the seam**: no series is recommended. The original VIIRS-like series fail the seam test, with large
  brightness-dependent jumps in the dim fifths; the reharmonized VIIRS-like plain mean passes it, but the test lacks
  the required power; the reharmonized VIIRS-like PW mean keeps a seam in its darkest fifth (a known limitation of
  1.0, kept in 2.0); and for DMSP-like the test has too little power to tell, because few dim units are lit in
  DMSP-OLS.
- **The other statistics** were not evaluated. They are exact and checked, and each dataset's DATA_GUIDE says which
  of them say little (most land pixels are dark, so the minimum and most percentiles are 0 in most units) and which
  jump at the seam.
- **The monthly datasets** were judged at the seam only ([`evaluation/MONTHLY.md`](evaluation/MONTHLY.md)): the
  census and atlas benchmarks are annual. Growth across March to April 2012 is not recommended from either.

Read a dataset's README, then its DATA_GUIDE (caveats) before using it, and name the statistic you use.

**Main findings.** [`FINDINGS.md`](FINDINGS.md) states what the project found in 31 findings (the evaluation, what the
light shows within each era, the problems found in the data, the monthly datasets, inequality inside the units, the
methods in brief), every number re-derived by
independent code; the same findings, structured, are in
[`pipelines/docs/results/findings.json`](pipelines/docs/results/findings.json).

**For AI tools.** The website publishes [`llms.txt`](https://quarcs-lab.github.io/ntl4bolivia/llms.txt), a JSON API
(`/api/v2/`) and a local MCP server (`mcp/`) so that AI assistants can read the findings and query the data; see the
[AI & LLMs page](https://quarcs-lab.github.io/ntl4bolivia/ai/).

## In the GeoDevelopment Observatory of Bolivia

The six datasets are also part of [GDO-Bolivia](https://quarcs-lab.github.io/gdo4bolivia/), the GeoDevelopment
Observatory of Bolivia ([its page on the atlas](https://quarcs-lab.github.io/gdo4bolivia/projects/ntl4bolivia/)), on
its 343-unit map (`map343`: the same units and geometry), with every statistic and NTL4Bolivia's own department and
country values. Its Python package, [geo4bolivia](https://quarcs-lab.github.io/geo4bolivia/) (0.10 and later), loads
them by the GDO's ids and keeps NTL4Bolivia's variable names (`ntl_mean`, `ntl_pw`, ...; `_rh` in the reharmonized
datasets), with the logs of the headlines (`ln_ntl_mean`, `ln_ntl_pw`); the monthly panels have integer `year` and
`month` columns. `geo.breaks("ntl_viirs")` lists the seams, the January 2017 step and the partial years, and
geo4bolivia warns (`BreakWarning`) when a comparison crosses one
([breaks and monthly data](https://quarcs-lab.github.io/geo4bolivia/articles/time-breaks.html)).

geo4bolivia's documentation (0.11) has four articles on using and analysing the six datasets:
[which dataset, which statistic](https://quarcs-lab.github.io/geo4bolivia/articles/ntl-guide.html) (the choices this
README and the evaluation describe, made with the package),
[a case study, 1992–2024](https://quarcs-lab.github.io/geo4bolivia/articles/case-study-ntl.html) (levels, clusters,
growth, convergence, mobility and inequality, each in three windows),
[the lights and development](https://quarcs-lab.github.io/geo4bolivia/articles/ntl-development.html) (against the
SDG Atlas 2026's index, poverty and population) and
[seasons and shocks](https://quarcs-lab.github.io/geo4bolivia/articles/ntl-monthly.html) (the monthly datasets, their
flags and their anomalies).

| dataset | GDO id | page in GDO-Bolivia | data in GDO-Bolivia |
|---|---|---|---|
| `viirs-like-original` | `ntl_viirs` | [municipalities343-ntl-viirs](https://quarcs-lab.github.io/gdo4bolivia/indicators/municipalities343-ntl-viirs/) | [`data/ntl_viirs`](https://github.com/quarcs-lab/gdo4bolivia/tree/main/data/ntl_viirs) |
| `viirs-like-reharmonized` | `ntl_viirs_rh` | [municipalities343-ntl-viirs-rh](https://quarcs-lab.github.io/gdo4bolivia/indicators/municipalities343-ntl-viirs-rh/) | [`data/ntl_viirs_rh`](https://github.com/quarcs-lab/gdo4bolivia/tree/main/data/ntl_viirs_rh) |
| `dmsp-like-original` | `ntl_dmsp` | [municipalities343-ntl-dmsp](https://quarcs-lab.github.io/gdo4bolivia/indicators/municipalities343-ntl-dmsp/) | [`data/ntl_dmsp`](https://github.com/quarcs-lab/gdo4bolivia/tree/main/data/ntl_dmsp) |
| `dmsp-like-reharmonized` | `ntl_dmsp_rh` | [municipalities343-ntl-dmsp-rh](https://quarcs-lab.github.io/gdo4bolivia/indicators/municipalities343-ntl-dmsp-rh/) | [`data/ntl_dmsp_rh`](https://github.com/quarcs-lab/gdo4bolivia/tree/main/data/ntl_dmsp_rh) |
| `viirs-like-monthly-original` | `ntl_viirs_m` | [municipalities343-ntl-viirs-m](https://quarcs-lab.github.io/gdo4bolivia/indicators/municipalities343-ntl-viirs-m/) | [`data/ntl_viirs_m`](https://github.com/quarcs-lab/gdo4bolivia/tree/main/data/ntl_viirs_m) |
| `viirs-like-monthly-reharmonized` | `ntl_viirs_m_rh` | [municipalities343-ntl-viirs-m-rh](https://quarcs-lab.github.io/gdo4bolivia/indicators/municipalities343-ntl-viirs-m-rh/) | [`data/ntl_viirs_m_rh`](https://github.com/quarcs-lab/gdo4bolivia/tree/main/data/ntl_viirs_m_rh) |

```python
!pip install -q "geo4bolivia>=0.10"
import geo4bolivia as geo

# Guide: https://quarcs-lab.github.io/geo4bolivia/articles/ntl-guide.html
df = geo.load("ntl_viirs", variables="ln_ntl_mean", years=[2013, 2024])
dep = geo.load("ntl_viirs", scale="department")  # NTL4Bolivia's own values
geo.map(df, "ln_ntl_mean", year=[2013, 2024])  # both years, common classes
```

The map compares two years of the VIIRS era in common classes, and warns that they straddle the January 2017 step.
For DMSP-like, use 2014 and 2024; for a monthly dataset, `periods=["2013-12", "2024-12"]` in `geo.load` and
`year=["2013-12", "2024-12"]` in `geo.map`; in a reharmonized dataset, `ln_ntl_mean_rh`. Each dataset's page on the
website has its own version (the geo4bolivia tab), and the GDO's
[notebook on the atlas](https://colab.research.google.com/github/quarcs-lab/gdo4bolivia/blob/main/notebooks/ntl_atlas.ipynb)
analyses the six datasets with geo4bolivia in Colab.

> **2.2.2: data unchanged.** Release 2.2.2 adds the links to geo4bolivia's articles on the six datasets (here, on
> each dataset page's GDO-Bolivia card and geo4bolivia tab, on the AI page and in the llms files). Every data file is
> byte-identical to 2.2.

> **2.2.1: data unchanged.** Release 2.2.1 adds these links (here, on the website and in the archive's metadata),
> together with what changed on the website and in the documents since 2.2 (the Dictionary, the daily Black Marble
> app, the timeline, the Zenodo DOI in every citation). Every data file is byte-identical to 2.2, so the data version
> stays 2.2.

## What is where

- **[`datasets/`](datasets/)**: the six datasets, each with its panel (CSV and Stata), the department and national
  aggregates, dictionary, codebook, documents (README, DATA_GUIDE, METHODS, INEQUALITY, QUALITY, CLAIMS, DECISIONS,
  CHANGELOG, REPLICATION, PRIMER, EXERCISES, AUDIT), executed notebooks and, for the reharmonized ones, the per-unit links and
  the pixel rasters; and
  [`datasets/_shared/`](datasets/_shared/README.md): units and fifths, benchmarks, boundaries, the masks and weights, and
  the cached Earth Engine results.
- **[`pipelines/`](pipelines/)**: the one pipeline that builds all six: Earth Engine (Python and a JavaScript twin),
  the zonal engine and the inequality engine with their independent checks, the original datasets, the reharmonization, the checks against 1.0, the dictionary, the Stata files, the documents (every number generated
  and re-derived), the notebooks. `pipelines/run_all.sh --downstream` rebuilds everything after Earth Engine without
  credentials.
- **[`evaluation/`](evaluation/)**: the frozen criteria, the code that applies them, the scorecard and the
  recommendation; the monthly seam check (amendment 2) in [`MONTHLY.md`](evaluation/MONTHLY.md).
- **[`rasters/`](rasters/README.md)**: the source night-light images, one Cloud-Optimized GeoTIFF per year and series
  (and per month for the monthly series), cropped to Bolivia on the source's grid (`fetch_rasters.py` reads them from
  Earth Engine).
- **[`legacy/`](legacy/README.md)**: the four earlier packages (two original panels, two reharmonized packages),
  unchanged, for reference.
- **[`AUDIT_2026-12.md`](AUDIT_2026-12.md)** and [`audit/2026-12/`](audit/2026-12/): the independent audit of the earlier
  packages, whose findings shaped this version.
- **[`gee-apps/`](gee-apps/README.md)**: four Google Earth Engine apps, one per dataset: the dataset's light images
  on a map, and on a click the plain or PW mean in rings of 1, 5 and 10 km around the point, every year, computed
  in Earth Engine; checked against the panels. The website embeds them on its
  [GEE Apps](https://quarcs-lab.github.io/ntl4bolivia/gee-apps/) page.
- **[`mcp/`](mcp/README.md)**: a local MCP server that lets AI assistants query the four datasets, their statistics and
  the findings.
- **`site/`**: the NTL4Bolivia website; **`notebooks/`**: notebooks that read the data from the website and open in
  Google Colab.

## Rebuild

```sh
cd pipelines
./run_all.sh --downstream     # everything after Earth Engine, from datasets/_shared/ee_exports
./run_all.sh --ee             # the Earth Engine part (needs an account with access to the assets)
```

Needs [uv](https://docs.astral.sh/uv/) (Python ≥ 3.12); Stata 14+ for the `.dta` files; Node for the JavaScript twin.
Each dataset's REPLICATION.md gives the levels of replication and what to expect.

## License and citation

Everything in this repository is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): the data,
the documents and the code (the pipelines, the evaluation, the website, the MCP server, the notebooks and the legacy
archive). The legal code is in [LICENSE](LICENSE). Cite the dataset you use (its `CITATION.cff`) and its light source;
the sources keep their own terms (each dataset's DATA_GUIDE §2).

> Mendez, C. (2026). *NTL4Bolivia: The Subnational Nighttime Lights Atlas of Bolivia* [data set, version 2.2].
> Nagoya University. https://doi.org/10.5281/zenodo.24919719

and name the dataset and the statistic you use. Zenodo archives every release of this repository: the DOI above
(all versions) always resolves to the latest, and each version has its own DOI (2.2:
[10.5281/zenodo.24919720](https://doi.org/10.5281/zenodo.24919720); 2.2.1, the same data with links to GDO-Bolivia:
[10.5281/zenodo.24961597](https://doi.org/10.5281/zenodo.24961597); 2.2.2, the same data with links to geo4bolivia's
articles: [10.5281/zenodo.24963680](https://doi.org/10.5281/zenodo.24963680)), listed on the
[Zenodo record](https://doi.org/10.5281/zenodo.24919719). The project took its name, *The Subnational Nighttime Lights
Atlas of Bolivia*, on 8 December 2026; the archives of 2.2 and earlier carry the former title, *NTL4Bolivia: night
lights for Bolivia's 343 municipalities, 1992–2024*.

Carlos Mendez, Nagoya University.
