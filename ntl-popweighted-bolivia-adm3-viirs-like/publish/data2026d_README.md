# Population-weighted nighttime lights for Bolivia's 343 municipalities, 1992–2024

**Version 3.1.1 (2026-12-03; build folder renamed, values as in 3.0)** · Carlos Mendez (Nagoya University) · License: CC BY 4.0

An annual, strongly balanced panel of nighttime light for the 343 municipal-level units of Bolivia's
2024 census: 343 × 33 = 11,319 unit-years. It is built from the VIIRS-like annual composites of Cheng
et al. (2026). Each unit-year carries:
- six light measures: total, total above the lit threshold, area-weighted total, residential total,
  mean radiance of lit land, and the population-weighted mean (fixed 2024 weight, and the weight of each
  year for 2015–2024);
- the pixel counts behind them, and light diagnostics: non-residential and night-fire shares,
  impervious surface, the precision of each annual value;
- three population series: the WorldPop 2024 weight, INE census population interpolated to every
  year, and WorldPop of each year 2015–2024;
- per-person measures and logarithms;
- anomaly-flag summaries.

INE census, household-asset and GDP benchmarks and SDSN Bolivia's *Atlas ODS 2026* on the same
geography are included, together with a pre-registered audit of the construction (version 3.0) and a
validation of how credible the levels and growth rates are. Every number in the documentation is recomputed from the
data files by a script (`CLAIMS.md`), and the files can be rebuilt from the shipped code
(`REPLICATION.md`).

> **Read before use.**
> - **1992–2011 is a model-based reconstruction from DMSP-OLS; 2012–2024 is VIIRS.** No measure is
>   comparable across 2011 → 2012 for a cross-section of municipalities.
> - **1992 and 2012 are April–December means**, and 1992 is anomalously low: start reconstructed-era
>   growth in 1993.
> - **Inside the VIIRS era, dim units step up in January 2017** (`viirs_phase`).
> - **Part of the light is not residential** (gas fields, mines, transport, glow onto empty land):
>   `ntl_sum_res` and `nonres_share` (version 3.0).
> - "Lit" means radiance > 0.4 nW/cm²/sr (version 3.0).
> - Use census population for per-person levels.
> - Use pure logs (`lnp_*`) and fitted trends for growth.
>
> `QUALITY.md` §1 says what the data are good for; `METHODS.md` §5 and §7 explain why.

## Contents

| path | what it is |
|---|---|
| `METHODS.md` | **Data and methods, written to be adapted into a paper**: sources, construction (with formulas), credibility of levels and growth, quality assurance, limitations, reproducibility |
| `QUALITY.md` | **Quality statement**: fitness for use, quality dimensions, the limitations register (L01–L26), open questions for the next audit |
| `DATA_GUIDE.md` | The analyst's reference: files, quick start, full variable dictionary, caveats, anomaly flags, merging the geometry |
| `CLAIMS.md` | **The claims register**: every number in the documentation, recomputed from the data files (191 PASS, 0 FAIL, 19 RECORDED, of 210) |
| `REPLICATION.md` | **How to reproduce every file**: six levels from checksums to Earth Engine, software versions, provenance, known hazards |
| `DECISIONS.md` | The design decisions (D01–D47): who decided, why, and what each costs |
| `AGENTS.md` | Orientation for AI agents and reviewers: reading order, ground rules, build graph, revision protocol |
| `CHANGELOG.md` | What changed in each version, and why |
| `references.bib` | Every source cited, DOIs checked |
| `CITATION.cff`, `LICENSE` | How to cite; CC BY 4.0 and the terms of the sources |
| `SHA256SUMS` | SHA-256 of every file in the package (`shasum -a 256 -c SHA256SUMS`) |
| `data/ntl_popw_bolivia343_annual_panel.dta` | **The analysis panel** (Stata 14+, 60 variables, `xtset mun_id year`, labelled and annotated) |
| `data/ntl_popw_bolivia343_annual_panel_full.csv` | The same 60 variables as CSV |
| `data/ntl_popw_bolivia343_annual_panel_variables.csv` | Machine-readable variable dictionary: type, label, units, source, formula, notes |
| `data/ntl_popw_bolivia343_annual_panel_codebook.pdf` / `.log` | The codebook |
| `data/ntl_popw_bolivia343_annual_panel.csv` | The panel as exported by Earth Engine (22 columns, original names) |
| `data/pop_bolivia343_wpr2025a_2015_2024.csv` | WorldPop R2025A by unit and year, 2015–2024 |
| `data/bolivia343_population_annual_census.csv` | Census population by unit and year, 1992–2024 |
| `data/bolivia343_census_benchmarks.csv` | Census population and household electricity, 1992 / 2001 / 2012 / 2024, on the 343 units |
| `data/bolivia343_census_assets.csv` | Household assets and the asset index, 2001 / 2012 / 2024 |
| `data/bolivia343_sdsn_atlas_benchmarks.csv` | SDSN *Atlas ODS 2026* indicators, with the year each value describes |
| `data/bolivia343_light_diagnostics.csv` | Per unit-year: non-residential and night-fire shares, impervious surface, monthly precision |
| `data/bolivia343_seam_bridge_tests.json` | The pre-registered seam-bridge tests and their outcome (no bridge) |
| `data/bolivia_dept_gdp_ine.csv` | Department real GDP (INE, 1990 prices), 1988–2024 |
| `data/bolivia343_anomalies.csv` | One row per anomaly flag, from the space-time notebook |
| `data/ntl_popw_bolivia343_annual_boundaries.geojson` (+ `.shp/.shx/.dbf/.prj/.cpg`) | The 343 polygons; merge on `geo_id`. The Shapefile `.dbf` is Latin-1 |
| `code/` | **The build code**: the Earth Engine script, the INE benchmark builder, the Stata do-file, the cross-check, the claims verifier, the notebook builders, the REDATAM reader, the Earth Engine audit probes, the replication and publish scripts, the INE input tables, the boundary source with its cleaning script, and the pipeline's own README, primer and exercises (`code/README.md`) |
| `archive/v1.0/`, `archive/v2.1/` | The version-1.0 and version-2.1 files, so that every earlier value stays recoverable and the claims about earlier versions can be recomputed |
| `docs/AUDIT.md` | The construction audit behind v2.0, the documentation audit of v2.1, and the pre-registered v3.0 audit (§6) |
| `docs/bolivia343_validation.html` | Validation: levels and growth against census population, electricity, assets, the SDSN Atlas and GDP |
| `docs/bolivia343_space_time_anomalies.html` | Space-time dynamics and the anomaly inventory |
| `docs/cheng2026_mvnl_essd.md` | The light source's paper, Cheng et al. (2026), *ESSD* 18, 3449–3479 (CC BY 4.0) |

The package is self-contained: everything needed to rebuild it, short of the Earth Engine assets and
INE's raw census archives, is in `code/`. Paths of the form `gee/exports/ntl-popweighted-bolivia-adm3-viirs-like/…`
name the build pipeline in the separate `gee` repository, from which this package is published.

## Quick start

```stata
use "data/ntl_popw_bolivia343_annual_panel.dta", clear
notes                                   // how every variable was built
xtreg lnp_ntl_sum c.year i.viirs_phase if era == 2 & partial_year == 0, fe vce(cluster mun_id)
```

```python
import pandas as pd
p = pd.read_csv('data/ntl_popw_bolivia343_annual_panel_full.csv',
                dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip')
```

```r
p <- readr::read_csv("data/ntl_popw_bolivia343_annual_panel_full.csv",
                     col_types = readr::cols(geo_id = "c", ine_mun_id = "c"))
```

## For reviewers: check the package in three commands

```sh
python3 -m pip install -r code/tools/requirements-bolivia343.txt      # once: the pinned packages (+ Jupyter for R2)
shasum -a 256 -c SHA256SUMS                                           # R0: every file intact
python3 code/verify_bolivia343_claims.py                              # R1: every documented number (0 FAIL expected)
python3 code/check_bolivia343_panel_dta.py                            #     the cross-checks of the .dta (all must pass)
PYTHON=python3 JUPYTER=jupyter STATA=/path/to/stata-se \
  code/tools/replicate_downstream.sh /tmp/bolivia343_rebuild          # R2: rebuild everything after Earth Engine, compare
```

Without Stata, R2 skips the Stata step and says so; it then compares only the files it rebuilt.

`REPLICATION.md` gives the expected output of each, the software versions, and the remaining levels:
INE's raw census bases, and the Earth Engine export.

## How to cite

> Mendez, C. (2026). *Population-weighted nighttime lights for Bolivia's 343 municipalities,
> 1992–2024* [data set, version 3.1.1]. Nagoya University.

Please also cite the sources: Cheng et al. (2026), Bondarenko et al. (2025) for WorldPop R2025A, INE
for the censuses and GDP, SDSN Bolivia (2025) for the boundaries, and Andersen and Argandoña (2026)
for the Atlas benchmarks. The audit's DMSP-like reference series is Chiovelli et al. (2026). Entries are
in `references.bib`.
