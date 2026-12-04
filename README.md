# NTL4Bolivia: nighttime lights for Bolivia's 343 municipalities, 1992–2024

This repository holds nighttime light for Bolivia's 343 municipalities, 1992–2024:

- two audited municipal panels built from two global night-light series, as their authors harmonized
  them (the **original panels**);
- two **reharmonized panels**, which correct how each series joins its two satellite eras for
  Bolivia's municipalities;
- their full documentation, a replication kit, and the website that presents them.

## Why a reharmonization

Both light sources are global products that join two satellite eras. Their authors train the join
on data from around the world and check it with global, continental and selected-country data:

- per pixel and per city in one year;
- in totals over large areas;
- for the DMSP-like series, against development data, including within-unit panels in Africa and
  Asia that span the join. These show that changes across the join track development on average,
  not that dim and bright units of one country cross it alike.

A harmonization that holds for the world need not hold for the municipalities of one country. In
Bolivia it does not. Across the change of sensor, the dimmest municipalities jump far more than in
any ordinary window, while the national total changes as in any ordinary window:

| series (source) | join | national change | dimmest fifth with light |
| --- | --- | --- | --- |
| VIIRS-like (Cheng et al. 2026) | 2011→2013 | +0.18, ordinary | Q1 +1.35, against an ordinary maximum of +0.67 |
| DMSP-like (Chiovelli et al. 2026) | 2013→2014 | +0.003, ordinary | Q2 +0.87, against an ordinary maximum of +0.70 |

(Log points of total light.)

**The contribution** of this project, and of the paper it supports, is to correct this for Bolivia.
The reharmonized panels:

- put each series on one scale from 1992 to 2024, with one link per municipality and a 95 %
  interval;
- use Bolivia's own data and tests fixed in advance;
- report every result, failures included;
- can be rebuilt from the original data with one command.

Each package's METHODS.md (§1.5) states what each source calibrates and checks, and at what scale.
The website's Methods page presents the whole argument.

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
- **The two reharmonized packages** correct each panel's join for Bolivia, so that its two eras can
  be compared on one scale. Each has a pre-registration, every test result (passed or failed) and a one-command
  rebuild:
  - [`ntl-reharmonized-bolivia-adm3-viirs-like/`](ntl-reharmonized-bolivia-adm3-viirs-like/) (v1.1.1)
    links the reconstructed years to VIIRS across the 2011→2012 seam and removes the January 2017
    step, for total light and the population-weighted mean;
  - [`ntl-reharmonized-bolivia-adm3-dmsp-like/`](ntl-reharmonized-bolivia-adm3-dmsp-like/) (v1.0.1)
    links the DMSP years to the VIIRS-derived ones across the 2013→2014 switch, and repairs 2009 and
    the January 2017 step.

  Start with each package's README; its METHODS.md is written to be used in a paper. An independent
  technical audit of both packages, the original panels, the website and the notebooks is in
  [`AUDIT_2026-12.md`](AUDIT_2026-12.md), with its code in [`audit/2026-12/`](audit/2026-12/). The website's
  replication kit (`site/scripts/replication_kit/`) zips both packages with the original data they
  start from, and rebuilds and checks both with one command.
- **`site/`** is the NTL4Bolivia website (Astro, MapLibre GL, Observable Plot). It reads the pipelines,
  checks every file against their `SHA256SUMS`, and renders their documentation unchanged. Start with
  [`site/DESIGN.md`](site/DESIGN.md).
- **`rasters/`** holds the annual night-light images the panels are built from: one Cloud-Optimized
  GeoTIFF per year, 1992–2024, for each series (66 files, 36 MB), cropped to Bolivia's bounding box on
  the source's own grid, values unchanged. `fetch_rasters.py` reads them from Earth Engine; see
  [`rasters/README.md`](rasters/README.md).
- **`notebooks/`** holds five notebooks that read the data from the website and open in Google Colab:
  quick starts in Python and R, maps with geopandas, comparing the series, and zonal statistics from
  the rasters with rasterio and exactextract, checked against the panel.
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
