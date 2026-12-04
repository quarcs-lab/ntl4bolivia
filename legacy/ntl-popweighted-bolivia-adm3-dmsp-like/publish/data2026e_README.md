# Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992–2024

**Version 1.0 (2026-12-03)** · Carlos Mendez (Nagoya University) · License: CC BY 4.0

An annual, strongly balanced panel of nighttime light for the 343 municipal-level units of Bolivia's
2024 census: 343 × 33 = 11,319 unit-years. It is built from the harmonized DMSP-like series of
Chiovelli, Michalopoulos, Papaioannou and Regan (2026, *The Economic Journal*): the `bloomtopcode_fix`
file of their data release *Harmonized Nighttime Lights, 1992–2025* (doi:10.5281/zenodo.20558766), in
digital numbers (DN). Each unit-year carries:
- **the light measures:**
  - total light, its area-weighted version and residential light;
  - the mean DN of lit land;
  - a strict lit set (DN > 9);
  - the light above DN 63, which is the top-coding correction at work;
  - the population-weighted mean DN, with the fixed 2024 weight and with the weight of each year for
    2015–2024;
- **the pixel counts behind them,** and light diagnostics: the non-residential share, the night-fire share
  and impervious surface;
- **three population series:** the WorldPop 2024 weight, INE census population interpolated to every year,
  and WorldPop of each year 2015–2024;
- **per-person measures and logarithms,** the instrument (`era`) and the phase of the VIIRS input
  (`vnl_phase`);
- **anomaly-flag summaries.**

The package also includes:
- INE census, household-asset and GDP benchmarks, and SDSN Bolivia's *Atlas ODS 2026*, on the same
  geography;
- a pre-registered audit. It covers the 2013→2014 switch of instrument, 2009–2010, the strict threshold,
  fires and non-residential light, and the validation, each with its decision rule written down before the
  test ran;
- a validation of how credible the levels and the growth rates are.

Every number in the documents that `CLAIMS.md` lists is recomputed from the data files by a script, or
recorded with the run that measured it, and the files can be rebuilt from the shipped code
(`REPLICATION.md`).

> **Read before use.**
> - **1992–2013 is DMSP-OLS; 2014–2024 is VIIRS turned into DMSP-like values** by a model trained on 2013.
>   The national total is continuous at the switch, but unit totals shift by brightness and the lit
>   measures break: the lit area grows 0.236 log points into 2014. Never compare the lit share or the lit
>   mean across 2013→2014. The pre-registered gate found nothing to bridge, and no bridge ships.
> - **Values are digital numbers (DN), not radiance.** Values above 63 are the top-coding correction at
>   work.
> - **2009 carries no top-coding correction in Bolivia:** no pixel exceeds DN 54 that year.
> - **Inside the VIIRS-derived era, dim units step up in January 2017** (`vnl_phase`).
> - **Part of the light is not residential** (gas fields, mines, transport, glow onto empty land):
>   `ntl_sum_res` and `nonres_share`.
> - **"Lit" means DN > 0.** A stricter DN > 9 set ships beside it; it does not resolve the switch.
> - **Many units are dark in the DMSP years** (96 of the 343 have any light in 1992), and pure logs drop
>   them.
> - **Use census population for per-person levels.**
>
> `QUALITY.md` says what the data are good for; `METHODS.md` explains why.

## Contents

| path | what it is |
|---|---|
| `METHODS.md` | **Data and methods, written to be adapted into a paper**: sources, construction (with formulas), credibility of levels and growth, quality assurance, limitations, reproducibility |
| `QUALITY.md` | **Quality statement**: fitness for use, quality dimensions, the limitations register, open questions |
| `DATA_GUIDE.md` | The analyst's reference: files, quick start, full variable dictionary, caveats, anomaly flags, merging the geometry |
| `CLAIMS.md` | **The claims register**: every number in the documentation, recomputed from the data files |
| `REPLICATION.md` | **How to reproduce every file**: levels from checksums to Earth Engine, software versions, provenance, known hazards |
| `DECISIONS.md` | The owner's decisions and the design decisions: who decided, why, and what each costs |
| `AGENTS.md` | Orientation for AI agents and reviewers: reading order, ground rules, build graph, revision protocol |
| `CHANGELOG.md` | What changed, and why |
| `references.bib` | Every source cited |
| `CITATION.cff`, `LICENSE` | How to cite; CC BY 4.0 and the terms of the sources |
| `SHA256SUMS` | SHA-256 of every file in the package (`shasum -a 256 -c SHA256SUMS`) |
| `data/ntl_popw_bolivia343_dmsplike_annual_panel.dta` | **The analysis panel** (Stata 14+, 65 variables, `xtset mun_id year`, labelled and annotated) |
| `data/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv` | The same 65 variables as CSV |
| `data/ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv` | Machine-readable variable dictionary: type, label, units, source, formula, notes |
| `data/ntl_popw_bolivia343_dmsplike_annual_panel_codebook.pdf` / `.log` | The codebook |
| `data/ntl_popw_bolivia343_dmsplike_annual_panel.csv` | The panel as exported by Earth Engine (28 columns, original names) |
| `data/pop_bolivia343_wpr2025a_2015_2024.csv` | WorldPop R2025A by unit and year, 2015–2024 |
| `data/bolivia343_population_annual_census.csv` | Census population by unit and year, 1992–2024 |
| `data/bolivia343_census_benchmarks.csv` | Census population and household electricity, 1992 / 2001 / 2012 / 2024, on the 343 units |
| `data/bolivia343_census_assets.csv` | Household assets and the asset index, 2001 / 2012 / 2024 |
| `data/bolivia343_sdsn_atlas_benchmarks.csv` | SDSN *Atlas ODS 2026* indicators, with the year each value describes |
| `data/bolivia_dept_gdp_ine.csv` | Department real GDP (INE, 1990 prices), 1988–2024 |
| `data/bolivia343_dmsplike_light_diagnostics.csv` | Per unit-year: non-residential and night-fire shares, impervious surface |
| `data/bolivia343_dmsplike_threshold_test.json` | The pre-registered strict-threshold test (PT1) and its outcome |
| `data/bolivia343_dmsplike_seam_tests.json` | The pre-registered tests of the 2013→2014 switch and of 2009–2010 (PT2, PT3) and their outcome: no bridge, no fix |
| `data/bolivia343_dmsplike_measurement_tests.json` | The pre-registered checks of fires (PT4), non-residential light (PT5) and the January 2017 step (VT-F) |
| `data/bolivia343_dmsplike_anomalies.csv` | One row per anomaly flag, from the space-time notebook |
| `data/ntl_popw_bolivia343_annual_boundaries.geojson` | The 343 polygons; merge on `geo_id` |
| `code/` | **The build code**: the Earth Engine script and its diagnostic and probe scripts; the benchmark builder; the test scripts; the Stata do-files; the cross-check; the claims verifier; the notebook builders; the REDATAM readers; the replication and publish scripts; the input tables with their provenance; and the pipeline's own README, primer and exercises (`code/README.md`) |
| `docs/AUDIT.md` | The pre-registered audit: the rules, their amendment, the freeze record, the deviation log, the construction checks, the results and the findings |
| `docs/bolivia343_dmsplike_validation.ipynb` / `.html` | Validation: levels and growth against census population, electricity, assets, the SDSN Atlas and GDP |
| `docs/bolivia343_dmsplike_space_time_anomalies.ipynb` / `.html` | Space-time dynamics and the anomaly inventory |
| `docs/chiovelli2026.md` | A Markdown copy of the light source's paper, Chiovelli et al. (2026), for reference (see `LICENSE`) |

The package is self-contained. Everything needed to rebuild it, short of the Earth Engine assets and INE's
raw census archives, is in `code/`. Paths of the form `gee/exports/ntl-popweighted-bolivia-adm3-dmsp-like/…`
name the build pipeline in the separate `gee` repository, from which this package is published. The two
`.ipynb` files are byte copies of the pipeline's notebooks, so their relative links follow the pipeline's
layout; the `.html` renderings link within the package.

## Quick start

```stata
use "data/ntl_popw_bolivia343_dmsplike_annual_panel.dta", clear
notes                                   // how every variable was built
xtreg lnp_ntl_sum c.year i.vnl_phase if era == 2, fe vce(cluster mun_id)
```

```python
import pandas as pd
p = pd.read_csv('data/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv',
                dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip')
```

```r
p <- readr::read_csv("data/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv",
                     col_types = readr::cols(geo_id = "c", ine_mun_id = "c"))
```

## For reviewers: check the package

One install, then four checks:

```sh
python3 -m pip install -r code/tools/requirements-bolivia343-dmsplike.txt   # once: the pinned packages (+ Jupyter for R2)
shasum -a 256 -c SHA256SUMS                                                 # R0: every file intact
python3 code/verify_bolivia343_dmsplike_claims.py                           # R1: every documented number (0 FAIL expected)
python3 code/check_bolivia343_dmsplike_panel_dta.py                         #     the cross-checks of the .dta (all must pass)
PYTHON=python3 JUPYTER=jupyter \
  code/tools/replicate_downstream.sh /tmp/bolivia343_dmsplike_rebuild       # R2: rebuild everything after Earth Engine, compare
```

R2 looks for Stata on its own. Set `STATA` to your Stata batch binary to choose one, or `STATA=none` to skip
the step; without Stata, R2 says so and compares only the files it rebuilt.

`REPLICATION.md` gives the expected output of each, the software versions, and the remaining levels:
INE's raw census bases, and the Earth Engine export.

## How to cite

> Mendez, C. (2026). *Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities,
> 1992–2024* [data set, version 1.0]. Nagoya University.

Please also cite the sources:
- Chiovelli et al. (2026) and their data release (doi:10.5281/zenodo.20558766);
- Bondarenko et al. (2025) for WorldPop R2025A;
- INE for the censuses and GDP;
- SDSN Bolivia (2025) for the boundaries;
- Andersen and Argandoña (2026) for the Atlas benchmarks.

Entries are in `references.bib`.

**Companion package.** The same 343 units, weight and construction applied to Cheng et al.'s (2026)
VIIRS-like series are in `quarcs-lab/data2026d-bolivia343-nlt-cheng2026`. Its light columns are this
package's yardstick for the switch tests (`code/inputs/yardsticks/`).
