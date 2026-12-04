# NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024

NTL4Bolivia 1.0 is a set of **eight municipal night-light datasets** for Bolivia's 343 municipalities and indigenous
territories (SDSN Bolivia 2025 limits; 335 municipalities, 5 indigenous autonomies and 3 TIOC), every year 1992–2024,
with one **common evaluation** that says which to use for what.

The project evaluates the two global night-light series available for this period, as their authors built them, for
Bolivia's municipalities, and proposes six alternatives:

| | plain mean (Earth Engine mean reducer) | population-weighted mean (WorldPop 2024 weight) |
|---|---|---|
| **DMSP-like**, original | [`dmsp-like-original-mean`](datasets/dmsp-like-original-mean/README.md) | [`dmsp-like-original-pw`](datasets/dmsp-like-original-pw/README.md) |
| **VIIRS-like**, original | [`viirs-like-original-mean`](datasets/viirs-like-original-mean/README.md) | [`viirs-like-original-pw`](datasets/viirs-like-original-pw/README.md) |
| **DMSP-like**, reharmonized | [`dmsp-like-reharmonized-mean`](datasets/dmsp-like-reharmonized-mean/README.md) | [`dmsp-like-reharmonized-pw`](datasets/dmsp-like-reharmonized-pw/README.md) |
| **VIIRS-like**, reharmonized | [`viirs-like-reharmonized-mean`](datasets/viirs-like-reharmonized-mean/README.md) | [`viirs-like-reharmonized-pw`](datasets/viirs-like-reharmonized-pw/README.md) |

- **The two series.** VIIRS-like (Cheng et al., 2026; radiance, 15″ pixels) reconstructs 1992–2011 from DMSP-OLS and
  uses VIIRS from 2012. DMSP-like (Chiovelli et al., 2026; digital numbers, 30″ pixels) uses DMSP-OLS until 2013 and
  derives DMSP-like values from VIIRS from 2014. Each joins two satellite eras at a **seam**.
- **The two aggregations.** The plain mean averages the light of a unit's land pixels (permanent water by year and
  salt flats left out), each pixel counted once by its centre. The population-weighted mean weights each pixel by the
  people living in it in 2024 (WorldPop R2025A), the same weight in every year.
- **Original and reharmonized.** The original datasets aggregate the source as it is. The reharmonized ones link, unit by
  unit, the older era to the newer one where they meet, with a 95 % interval for the link, and correct the January
  2017 step of the VIIRS input.

## Which dataset for what

The eight datasets were evaluated on ten criteria written and frozen before the evaluation ran
([`evaluation/CRITERIA.md`](evaluation/CRITERIA.md)): continuity at the seam and the power of that test, within-department
correlations with census and atlas benchmarks for levels and for changes, agreement between the series, missingness,
and, for the reharmonized datasets, placebo accuracy, interval coverage and anchor noise. The result is in
[`evaluation/RECOMMENDATION.md`](evaluation/RECOMMENDATION.md) and [`evaluation/scorecard.md`](evaluation/scorecard.md). In short:

- **Levels** (a cross-section in one year): the original plain means; overall, `viirs-like-original-mean`.
- **Growth within an era**: the original plain mean of each series.
- **Growth across the seam**: no dataset is recommended in version 1.0. The original VIIRS-like datasets fail the seam
  test, with large brightness-dependent jumps in the dim fifths; the reharmonized VIIRS-like plain mean passes it, but
  the test lacks the required power; the reharmonized VIIRS-like PW mean keeps a seam in its darkest fifth (a known
  limitation, the first candidate for 1.1); and for DMSP-like the test has too little power to tell, because few dim
  units are lit in DMSP-OLS.

Read a dataset's README, then its DATA_GUIDE (caveats) before using it.

**Main findings.** [`FINDINGS.md`](FINDINGS.md) states what the project found in 22 findings (the evaluation, what the
light shows within each era, the problems found in the data, the methods in brief), every number re-derived by
independent code; the same findings, structured, are in
[`pipelines/docs/results/findings.json`](pipelines/docs/results/findings.json).

**For AI tools.** The website publishes [`llms.txt`](https://quarcs-lab.github.io/ntl4bolivia/llms.txt), a JSON API
(`/api/v1/`) and a local MCP server (`mcp/`) so that AI assistants can read the findings and query the data; see the
[AI & LLMs page](https://quarcs-lab.github.io/ntl4bolivia/ai/).

## What is where

- **[`datasets/`](datasets/)**: the eight datasets, each with its panel (CSV and Stata), dictionary, codebook, documents
  (README, DATA_GUIDE, METHODS, QUALITY, CLAIMS, DECISIONS, CHANGELOG, REPLICATION, PRIMER, EXERCISES, AUDIT), executed
  notebooks and, for the reharmonized ones, the per-unit links and the pixel rasters; and
  [`datasets/_shared/`](datasets/_shared/README.md): units and fifths, benchmarks, boundaries, the masks and weights, and
  the cached Earth Engine results.
- **[`pipelines/`](pipelines/)**: the one pipeline that builds all eight: Earth Engine (Python and a JavaScript twin),
  the original datasets, the reharmonization, the dictionary, the Stata files, the documents (every number generated
  and re-derived), the notebooks. `pipelines/run_all.sh --downstream` rebuilds everything after Earth Engine without
  credentials.
- **[`evaluation/`](evaluation/)**: the frozen criteria, the code that applies them, the scorecard and the
  recommendation.
- **[`rasters/`](rasters/README.md)**: the source night-light images, one Cloud-Optimized GeoTIFF per year and series,
  cropped to Bolivia on the source's grid (`fetch_rasters.py` reads them from Earth Engine).
- **[`legacy/`](legacy/README.md)**: the four earlier packages (two original panels, two reharmonized packages),
  unchanged, for reference.
- **[`AUDIT_2026-12.md`](AUDIT_2026-12.md)** and [`audit/2026-12/`](audit/2026-12/): the independent audit of the earlier
  packages, whose findings shaped this version.
- **[`mcp/`](mcp/README.md)**: a local MCP server that lets AI assistants query the eight datasets and the findings.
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

> Mendez, C. (2026). *NTL4Bolivia: night lights for Bolivia's 343 municipalities, 1992–2024* [data set, version 1.0].
> Nagoya University.

Carlos Mendez, Nagoya University.
