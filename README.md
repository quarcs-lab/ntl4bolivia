# NTL4Bolivia: nighttime lights for Bolivia's 343 municipalities, 1992–2024

This repository holds two audited municipal panels of nighttime light for Bolivia, their full
documentation, and the website that presents them.

| | VIIRS-like | DMSP-like |
| --- | --- | --- |
| Folder | [`ntl-popweighted-bolivia-adm3-viirs-like/`](ntl-popweighted-bolivia-adm3-viirs-like/) | [`ntl-popweighted-bolivia-adm3-dmsp-like/`](ntl-popweighted-bolivia-adm3-dmsp-like/) |
| Version | 3.1.1 | 1.0 |
| Light source | Cheng et al. (2026), [doi:10.5194/essd-18-3449-2026](https://doi.org/10.5194/essd-18-3449-2026) | Chiovelli et al. (2026), [doi:10.1093/ej/ueaf134](https://doi.org/10.1093/ej/ueaf134) |
| Unit, pixel | radiance (nW/cm²/sr), about 464 m | digital number (DN), about 928 m |
| Eras | reconstructed from DMSP 1992–2011, VIIRS 2012–2024 | DMSP 1992–2013, derived from VIIRS 2014–2024 |

Both panels cover the 343 units of INE's 2024 census (335 municipalities, 5 indigenous autonomies built
on a municipality and 3 indigenous territories) over 33 years, 11,319 rows each, and are weighted by
where people live (WorldPop R2025A).

## What is where

- **The two pipelines** are the source of truth: Earth Engine scripts, the panels (CSV and Stata),
  dictionaries, benchmarks, executed notebooks and the documentation (DATA_GUIDE, METHODS, QUALITY,
  REPLICATION, PRIMER, EXERCISES, AUDIT, CLAIMS, DECISIONS, CHANGELOG). Each folder's `AGENTS.md` sets
  the rules for revising it.
- **`site/`** is the NTL4Bolivia website (Astro, MapLibre GL, Observable Plot). It reads the pipelines,
  checks every file against their `SHA256SUMS`, and renders their documentation unchanged. Start with
  [`site/DESIGN.md`](site/DESIGN.md).
- **`notebooks/`** holds four quick-start notebooks (Python, geopandas, comparing the series, R) that
  read the data from the website and open in Google Colab.
- **`.github/workflows/pages.yml`** builds the site on every push and deploys it to GitHub Pages once
  deployment is switched on.

Not in the repository: the raw INE census archives (see each pipeline's `inputs/ine/README.md` to
download them) and the full texts of the two source papers (the site links to their DOIs and
summarises them).

## Build the site

```sh
cd site
npm install
npm run data     # integrity checks, web data, downloads, docs
npm run build    # static site in site/dist
npm run preview  # http://localhost:4321
```

The data build needs [uv](https://docs.astral.sh/uv/) (Python) and Node 22 or later.

## Licence and citation

Both data sets and their documentation are released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cite the data set you use (its
`publish/CITATION.cff`) and its light source. The sources keep their own terms; each pipeline's
QUALITY.md (limitation on licences) lists them.

Carlos Mendez, Nagoya University.
