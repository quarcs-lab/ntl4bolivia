# Replication guide: Bolivia 343 population-weighted nighttime lights

**Dataset version 3.1 (2026-12-03; documentation only, values as in 3.0).** This guide is for external reviewers
and for whoever revises the data set, human or AI. It explains how to check that the shipped files
are intact, that every number in the documentation follows from them, and that they can be rebuilt
from their inputs. Each level states:
- the command;
- what it needs;
- how long it takes;
- the result expected;
- the result obtained the last time it was run.

Contents:
1. Replication levels at a glance
2. The two layouts: data package and build pipeline
3. Software
4. Files and checksums
5. Levels R0–R4: commands and expected results
6. Level R5: Earth Engine, and the provenance of the Earth Engine files
7. Determinism, tolerances and known hazards

---

## 1. Replication levels at a glance

| level | reproduces | needs | time | last run, result |
|---|---|---|---|---|
| **R0** integrity | every shipped file is the released one | `shasum` | seconds | 2026-12-02: all OK |
| **R1** claims | every number in the documentation follows from the data files | Python + pandas, numpy, scipy, statsmodels (geopandas for eight claims, libpysal for one of them) | ~40 s | 2026-12-02: **191 PASS, 0 FAIL, 19 RECORDED** of 210 (`CLAIMS.md`) |
| **R2** downstream rebuild | benchmarks → light diagnostics → anomaly notebook → Stata panel → cross-check → seam-bridge tests → validation notebook → claims, from the Earth Engine CSVs, the diagnostic tables and the committed input tables | R1 + Jupyter, the packages in `../tools/requirements-bolivia343.txt`; Stata 16+ (optional) | 5–10 min | 2026-12-02, in a new WORKDIR: benchmarks, light diagnostics, anomaly table, bridge report, CSV twin and variable dictionary **byte-identical**; `.dta` equal value by value; **78 of 78** checks; claims 0 FAIL |
| **R3** census from INE's raw bases | the 2001 and 2012 census tables from INE's REDATAM archives | the two RAR archives (290 MB, URLs below), `bsdtar`, Python | ~2 min | 2026-12-02, from archives re-downloaded that day (SHA-256 as below): all four tables, population and electricity and household assets for 2001 and 2012, **byte-identical** |
| **R4** INE tables from the web | the 1992/2024 census tables (REDATAM web server) and the GDP workbooks | a browser; manual | ~1 h | 2026-12-02: as obtained (see `../inputs/ine/README.md`) |
| **R5** Earth Engine | the panel CSV, the WorldPop series and the boundary files from the rasters | an Earth Engine account with access to the assets (§6) | ~5 min + task time (the panel task took 35 min) | 2026-12-02: the v3.0 re-export reproduced every v2.1 column it did not change [CHG-01] |

R0–R2 need nothing beyond the package and the software of §3. R3 needs INE's two archives (a 290 MB
download). R4 and R5 depend on external services that may change; §6 and
§7 say how to tell a changed source from a broken build.

---

## 2. The two layouts: data package and build pipeline

The same files exist in two places:
- **the data package** (`data2026d-bolivia343-nlt-cheng2026`): what users and reviewers receive;
- **the build pipeline** (`gee/exports/ntl-popweighted-bolivia-adm3-viirs-like/`): where the files are made.

The scripts find their inputs in either layout.

| what | data package | build pipeline |
|---|---|---|
| data files | `data/` | `viirs-like-via-bolivia343-boundaries/` |
| documentation (METHODS, DATA_GUIDE, QUALITY, DECISIONS, REPLICATION, CLAIMS, CHANGELOG) | package root | `viirs-like-via-bolivia343-boundaries/` |
| build scripts, `tools/`, INE input tables, boundary source and cleaning (`inputs/boundaries/`), the pipeline's README / primer / exercises, the publish script | `code/` | the folder itself |
| audit, notebooks | `docs/` (notebooks as HTML) | the folder itself (`.ipynb` and `.html`) |
| version-1.0 and version-2.1 files, for the regression and historical claims | `archive/v1.0/`, `archive/v2.1/` | git history, commits `8650ebd` and `009576e` (read automatically) |
| orientation for AI agents and reviewers | `AGENTS.md` | `AGENTS.md` |

---

## 3. Software

The shipped files were produced on 2026-12-02 with:

| component | version |
|---|---|
| Operating system | macOS 26.6.2, x86_64 |
| Python | 3.10.13 (miniforge) |
| Python packages | pinned in `../tools/requirements-bolivia343.txt`: numpy 2.1.3, pandas 2.3.3, scipy 1.15.2, statsmodels 0.14.6, patsy 1.0.1, geopandas 0.14.1 + pyogrio 0.10.0, shapely 2.0.7, libpysal 4.12.1, esda 2.7.0, giddy 2.3.6, mapclassify 2.8.1, ruptures 1.1.10, matplotlib 3.10.8, seaborn 0.13.2, openpyxl 3.1.5, nbformat 5.10.4, nbconvert 7.16.6, defusedxml 0.7.1 |
| Stata | Stata/SE 19.0 (revision 06 Oct 2025). The `.dta` is format 118 and was opened and its signature confirmed in Stata 18.0 |
| Earth Engine | JavaScript API in the Code Editor, project `ee-carlosmendez777`, 2026-12-02 |
| Shell tools | `shasum`, `bsdtar` (libarchive), bash 3.2 |

Other versions will usually reproduce the numbers to the documented rounding (R1). A byte-identical
rebuild (R2) is only expected with the versions above.

---

## 4. Files and checksums

`SHA256SUMS` (package root; in the pipeline, the data folder) lists the SHA-256 of every shipped file.
The data files, their roles and the scripts that write them:

| file | role | written by |
|---|---|---|
| `ntl_popw_bolivia343_annual_panel.csv` | Earth Engine panel: 11,319 × 22 | `../ntl-popweighted-bolivia-adm3-viirs-like.js` (R5) |
| `pop_bolivia343_wpr2025a_2015_2024.csv` | WorldPop R2025A by unit and year | same (R5) |
| `ntl_popw_bolivia343_annual_boundaries.geojson`, `.shp/.shx/.dbf/.prj/.cpg` | the 343 polygons | same (exported 2026-12-02; the Shapefile's geometry parts are unchanged since 2026-12-01) |
| `bolivia343_census_benchmarks.csv`, `bolivia343_population_annual_census.csv`, `bolivia_dept_gdp_ine.csv`, `bolivia343_census_assets.csv`, `bolivia343_sdsn_atlas_benchmarks.csv` | census, Atlas and GDP benchmarks on the 343 units | `../build_bolivia343_benchmarks.py` (R2) |
| `bolivia343_light_diagnostics.csv` | diagnostics of the light, by unit and year | `../tools/build_light_diagnostics.py`, from `../inputs/ee_diagnostics/` (R2) |
| `bolivia343_anomalies.csv` | anomaly flags | the anomaly notebook (R2) |
| `bolivia343_seam_bridge_tests.json` | the seam-bridge tests | `../tools/build_seam_bridge.py` (R2) |
| `ntl_popw_bolivia343_annual_panel.dta`, `_full.csv`, `_codebook.log/.pdf`, `_variables.csv` | the analysis panel, its CSV twin, codebook and machine-readable variable dictionary | `../build_bolivia343_panel_dta.do` (R2) |

---

## 5. Levels R0–R4: commands and expected results

### Setup (once)

```sh
python3 -m pip install -r code/tools/requirements-bolivia343.txt    # data package
python3 -m pip install -r tools/requirements-bolivia343.txt         # build pipeline
```

R0 needs only `shasum`. R1 needs numpy, pandas, scipy and statsmodels; geopandas (with pyogrio) for
eight claims (GEO-01–GEO-05, PART-01, VAL-02, VAL-03) and libpysal for one (VAL-03). Without them those
claims are RECORDED as skipped, never failed. R2 needs the full list plus Jupyter, and Stata 16 or later
for its Stata step. Use the
interpreter you installed into wherever the commands below say `python3`.

### R0: integrity

```sh
# data package, from its root
shasum -a 256 -c SHA256SUMS
# build pipeline, from viirs-like-via-bolivia343-boundaries/
shasum -a 256 -c SHA256SUMS
```

Expected: every line ends `OK`.

### R1: the claims register

```sh
# data package
python3 code/verify_bolivia343_claims.py
python3 code/check_bolivia343_panel_dta.py        # the 78 cross-checks of the .dta, in place
# build pipeline, from exports/ntl-popweighted-bolivia-adm3-viirs-like/
python3 verify_bolivia343_claims.py
python3 check_bolivia343_panel_dta.py
```

Expected last line: `CLAIMS: 191 PASS, 0 FAIL, 19 RECORDED (not recomputable from the files) of 210`.
The script recomputes every number stated in the documentation from the data files alone, compares it
with the documented value at the printed rounding, and exits 1 on any FAIL. Claims DOC-01 and DOC-02
also check that the documents and the Stata notes state the recomputed values. `--markdown FILE` writes
the register, which is how `CLAIMS.md` is produced.

**RECORDED claims** are those measured by Earth Engine probes (EE-01 to EE-12, EE-18, EE-19) or taken
from the source paper and from steps outside the files (EE-13 to EE-17). Their sources are named in
`CLAIMS.md`. The probe scripts are in `../tools/audit_probes/`, and the probe records are in
`AUDIT.md` §3 and §6.4.

**Historical claims.** `AUDIT.md` §1–§5, CHANGELOG 1.0–2.1 and README §13 describe version 2.1. Their
numbers are recomputed on the v2.1 files (`archive/v2.1/` in the package; git commit `009576e` in the
pipeline), and where a v2.1 number differs from its v3.0 value the claim carries the suffix `h`.

### R2: rebuild everything downstream of Earth Engine

```sh
# data package (from its root) or build pipeline (from exports/ntl-popweighted-bolivia-adm3-viirs-like/);
# WORKDIR must be new or empty
PYTHON=python3 JUPYTER=jupyter STATA=/path/to/stata-se  code/tools/replicate_downstream.sh WORKDIR   # package
PYTHON=python3 JUPYTER=jupyter STATA=/path/to/stata-se  tools/replicate_downstream.sh WORKDIR        # pipeline
```

The script copies the build code, the committed input tables (INE, the Atlas, the Earth Engine
diagnostic tables) and the Earth Engine deliverables into `WORKDIR`, then rebuilds:
1. the benchmarks (census, assets, Atlas, GDP);
2. the light diagnostics;
3. the anomaly notebook (executed);
4. the Stata panel (if Stata is found; otherwise the shipped `.dta` is checked instead, and the step
   is reported as SKIPPED);
5. the Python cross-check;
6. the seam-bridge tests;
7. the validation notebook (executed);
8. the claims register.

It then compares every rebuilt file with the shipped one.

**Expected output** (obtained 2026-12-02 with the versions of §3, in a new WORKDIR):

```
78 of 78 checks passed.
CLAIMS: 191 PASS, 0 FAIL, 19 RECORDED (not recomputable from the files) of 210
IDENTICAL (bytes)       bolivia343_census_benchmarks.csv
IDENTICAL (bytes)       bolivia343_population_annual_census.csv
IDENTICAL (bytes)       bolivia_dept_gdp_ine.csv
IDENTICAL (bytes)       bolivia343_census_assets.csv
IDENTICAL (bytes)       bolivia343_sdsn_atlas_benchmarks.csv
IDENTICAL (bytes)       bolivia343_light_diagnostics.csv
IDENTICAL (bytes)       bolivia343_anomalies.csv
IDENTICAL (bytes)       bolivia343_seam_bridge_tests.json
IDENTICAL (bytes)       ntl_popw_bolivia343_annual_panel_full.csv
EQUAL (values, ≤1e-12) ntl_popw_bolivia343_annual_panel.dta  (bytes differ: formatting or row order)
IDENTICAL (bytes)       ntl_popw_bolivia343_annual_panel_variables.csv
REPLICATION: every compared file matches.
```

The Earth Engine script is copied into WORKDIR but not run: the register checks its code fingerprint
(EE-21), so the counts equal the pipeline's.

**Without Stata,** the Stata step is reported as SKIPPED. The shipped `.dta`, its CSV twin and the
variable dictionary are then neither rebuilt nor compared, and the comparison lists only the other
files. The cross-check (step 4) still tests the shipped `.dta` against the rebuilt inputs.

**If a comparison fails,** `tools/compare_outputs.py` (`code/tools/` in the package) names the columns
and the largest relative difference:
- below 1e-12: formatting, not a replication failure;
- above: compare package versions with §3 first.

### R3: census tables from INE's raw REDATAM bases

INE's 343-unit re-tabulations of the 2001 and 2012 censuses:

| archive | URL | bytes | SHA-256 |
|---|---|---|---|
| `CPV2001 343M.rar` | <https://nube.ine.gob.bo/index.php/s/3X9rZTENwQknVTP/download> | 118,421,806 | `e5c7d491ca20db76e9a6e8265b19017a356ab84fbc38b074b7f195cacb917023` |
| `CPV2012 343M.rar` | <https://nube.ine.gob.bo/index.php/s/46UABj4SVDuhK7a/download> | 172,483,210 | `a2e3992af17db4f6c8d69e48009bb449eac4d4989e2e63783526baf52da19840` |

```sh
# from the build pipeline folder (in the package: from code/); X = a new directory
mkdir -p X/x2001 X/x2012
bsdtar -xf "CPV2001 343M.rar" -C X/x2001     # yields X/x2001/<folder>/baser
bsdtar -xf "CPV2012 343M.rar" -C X/x2012
python -I tools/redatam_counts.py X/x2001/<folder>/baser 2001 r3_2001.csv
python -I tools/redatam_counts.py X/x2012/<folder>/baser 2012 r3_2012.csv
cmp r3_2001.csv inputs/ine/census/cpv2001_343m_population_electricity.csv
cmp r3_2012.csv inputs/ine/census/cpv2012_343m_population_electricity.csv
```

Expected: no output from `cmp` (identical). The reader prints `343 units, persons 8,274,325` for
2001 and `persons 10,059,856` for 2012.

The household asset and housing tables come from the same two bases, through a second reader that
reuses the first one's bit unpacker:

```sh
python -I tools/redatam_households.py X/x2001/<folder>/baser 2001 r3h_2001.csv
python -I tools/redatam_households.py X/x2012/<folder>/baser 2012 r3h_2012.csv
cmp r3h_2001.csv inputs/ine/census/cpv2001_343m_households_assets.csv
cmp r3h_2012.csv inputs/ine/census/cpv2012_343m_households_assets.csv
```

Expected: no output from `cmp`. The household reader prints `1,977,665 households` for 2001 and
`2,803,982 households` for 2012.

The CRAN package `redatamx` 1.3.0 opens these bases but crashed on every query on macOS, which is
why a direct reader was written. `AUDIT.md` §2 records how its decoding was validated.

### R4: INE tables obtained by hand

These are not scripted, and INE may revise them:
- **The 1992 and 2024 census tables, and the 2001 339-unit table.** These were read off INE's
  REDATAM web server (<https://redatam.ine.gob.bo/>). `../inputs/ine/README.md` gives, for each one,
  the base (`PHCCEN92ESP`, `CPV2001COM`, `PHCCEN24ESPV1`), the menu path, the variable and the area
  break.
- **The ten GDP workbooks.** These were downloaded from INE's *PIB departamental* page, which the
  same README links.

To check a re-obtained table, compare it with the committed copy in `../inputs/ine/` and with the
SHA-256 listed in that README. National totals must equal 6,420,792 (1992) and 11,365,333 (2024)
[POP-02].

---

## 6. Level R5: Earth Engine, and the provenance of the Earth Engine files

### 6.1 Provenance of the shipped Earth Engine files

| item | value |
|---|---|
| script | `ntl-popweighted-bolivia-adm3-viirs-like.js`, version 3.0. The file that ran has SHA-256 `adad94328dba2546c896b71acee9321a47bde8da72f12fcecd71bf27e6c89251`. The shipped file (SHA-256 `f0d3228c4ca37bca289b97a0035fe9884e6c61b36bc8c5ea03d23fd72d72d8b2`) differs from it in comments only, because the TRY IT texts were re-measured after the export. With comments stripped, both have the code SHA-256 `c8af09f33d0f720e8b5c6cecbcb78d0ee6c23edf7be30175c4af48a8e0554125`, which claim EE-21 recomputes. Committed with v3.0 in the `gee` repository, as `ntl-popweighted-bolivia-adm3.js` in `exports/ntl-popweighted-bolivia-adm3/` (renamed in 3.1.1, content unchanged) |
| run | Code Editor, Cloud project `ee-carlosmendez777`, 2026-12-02 about 16:43 JST. Default configuration (`LIT_THRESHOLD = 0.4`, `LIGHT_SUBGRID = true`, `PW_GRID = 'native'`) |
| tasks | Drive folder `gee`: `ntl_popw_bolivia343_annual_panel` (35 min, 59,904 EECU-seconds); `pop_bolivia343_wpr2025a_2015_2024` (7 s, 0.4 EECU-seconds); `ntl_popw_bolivia343_annual_boundaries` (GeoJSON, 14 s, 1.2 EECU-seconds) and `…_shp` (45 s, 1.0 EECU-seconds). For comparison, the v1.0 panel task took 56 s and 10,039 EECU-seconds: the 93 m grids cost about six times as much |
| boundary files | re-exported 2026-12-02 by the v3.0 run, because `unit_type` changed for one unit. The Shapefile's `.shp/.shx/.prj/.cpg` are the 2026-12-01 files: Earth Engine rewrote the `.dbf` only, and the geometry is unchanged (verified) |
| light asset | `projects/ee-carlosmendez777/assets/viirs_like_annual`: 33 images `viirs_like_annual_1992` … `_2024`, band `b1`, float32, EPSG:4326 at 1/240°, native scale 463.83 m [EE-01]. Uploaded unchanged from Cheng et al. (2026), annual composites v2, doi:10.25442/hku.31321315.v2. Shared "anyone can read" (verified 2026-08-08) |
| boundary asset | `projects/ee-carlosmendez777/assets/bolivia/bolivia343`, uploaded 2026-12-01 from `bolivia343_clean_shp.zip` (2,035,213 bytes, SHA-256 `aa9476128d788166766657f7e0aaf4162f6e6e1f69ce5ccbbfb2568ac9b446e0`; repository `quarcs-lab/data-quarcs`, `bolivia343/`), itself SDSN Bolivia's *Límites Municipales Bolivia 2025* cleaned and checked. The zip, the SDSN source, the cleaning script and its QA report are shipped in `../inputs/boundaries/`. Fields `geo_id`, `ine_mun_id` (string), `name`, `name_ascii`, `dept`, `unit_type`, `area_km2`. Its sharing setting was not verified (L18) |
| population | `WorldPop/GP/100m/R2025A/v1/pop` (public Earth Engine catalog), `country = 'BOL'`, band `population`, year 2024 for the weight and 2015–2024 for the series |

**Fingerprint of the Earth Engine panel** (sums over the 343 units; a re-run must reproduce these):

| year | Σ `Sum_NTL` | Σ `SumArea_NTL` | Σ `SumLit_NTL` | Σ `N_Lit` | Σ `N_LitW` | national `PWMean_NTL` |
|---|---|---|---|---|---|---|
| 1992 | 83,905.590 | 17,094.120 | 75,816.323 | 20,727 | 19,887.662 | 4.872 |
| 2001 | 151,094.484 | 30,801.822 | 141,545.444 | 27,362 | 26,177.323 | 10.865 |
| 2011 | 214,709.400 | 43,757.237 | 200,851.270 | 41,181 | 39,314.381 | 14.715 |
| 2012 | 226,142.816 | 46,069.244 | 218,796.329 | 35,815 | 34,165.766 | 18.645 |
| 2013 | 256,919.900 | 52,340.594 | 248,480.584 | 42,176 | 40,248.230 | 20.356 |
| 2018 | 376,803.274 | 76,761.928 | 365,610.023 | 72,744 | 69,701.878 | 27.021 |
| 2024 | 447,907.676 | 91,273.584 | 439,000.812 | 124,266 | 119,458.296 | 28.160 |

Time-invariant:
- Σ `N_Valid` = 5,339,334;
- Σ `N_ValidW` = 5,222,011.516;
- Σ `Population` = 12,326,588.92;
- Σ `AreaEA_km2` = 1,068,782.568.

The national `PWMean_NTL` is Σ(`PWMean_NTL` × `Population`) / Σ `Population`.

**WorldPop series totals** (Σ `Population`, native grid): 10,929,902.1 (2015), 11,750,563.4 (2020),
12,326,588.9 (2024).

### 6.2 How to re-run it

1. **Access.**
   - Sign in to the Earth Engine Code Editor with a Cloud project.
   - The light asset is shared "anyone can read".
   - If the boundary asset is not readable for you, upload `../inputs/boundaries/bolivia343_clean_shp.zip`
     as your own table asset. It is the very file the original asset was ingested from (SHA-256
     above), so the CONFIG needs only `BOUNDARY_ASSET` set to your asset's id.
   - ⚠️ That route is **untested**. Earth Engine's ingestion settings are not recorded beyond the
     defaults, so compare the unit count (343), the population total and the fingerprint below before
     trusting a re-run.
   - The exported boundary files in `data/` are a fallback only. Their `.dbf` is Latin-1 although the
     `.cpg` says UTF-8, and their area field is named `AreaEA_km2` (set `SRC_AREA_FIELD` accordingly).
   - If the light asset ever becomes unreadable, upload the 33 annual GeoTIFFs of the HKU record as an
     ImageCollection, with `system:time_start` on 1 January of each year and band `b1`.
2. **A run that queues nothing.**
   - Paste the script, set `CLASS_MODE = true` or `VERIFY_ASSETS = true`, and Run.
   - Every `MUST` print in the Console must hold.
   - The prints that identify the inputs must match §6.1: 343 units; 33 composites 1992 → 2024; one
     grid; native scale 463.83 m; population total 12,326,589.
3. **Export.**
   - Restore the defaults and Run. Then start the two tasks `ntl_popw_bolivia343_annual_panel` and
     `pop_bolivia343_wpr2025a_2015_2024` in the Tasks tab. They write to the Drive folder `gee`. The
     panel task takes about 35 minutes.
   - Do not start the boundary tasks unless the boundaries are being rebuilt.
4. **Compare** each downloaded CSV with the shipped one:
   `python3 tools/compare_outputs.py <shipped>.csv <new>.csv` (`code/tools/` in the package). Expected: `IDENTICAL` or `EQUAL` (all
   cells within 1e-12 relative). The v3.0 re-export reproduced every v2.1 column it did not change:
   exactly, and `PWObsShare` to 4.4 × 10⁻¹⁶ [CHG-01].

**If R5 disagrees:**
- Compare the fingerprint year by year.
- A change in one year only suggests the light asset was revised. A change in `Population`
  suggests WorldPop R2025A was revised (it is labelled an alpha release, L21).
- A change everywhere suggests the grid or the script.
- Never adjust the shipped files to match. Record the finding in `AUDIT.md`, and decide on a version
  bump (`AGENTS.md` §4).

---

## 7. Determinism, tolerances and known hazards

**Determinism:**
- The anomaly notebook fixes its random seed (`SEED = 20261201`, for the Moran and LISA permutation
  tests); the validation notebook and the seam-bridge tests fix theirs (`SEED = 20261202`, for the
  permutations and the bootstraps).
- Every other step is deterministic.
- A rebuild with the versions of §3 is byte-identical (R2).

**Tolerances:**
- The claims register compares at the documented rounding.
- File comparison accepts 1e-12 relative, which is the round-trip precision of a CSV double.

**Known hazards, each of which has bitten this project once:**

| hazard | symptom | remedy |
|---|---|---|
| pandas' default CSV float parser | values off by up to 1e-13 relative | `float_precision='round_trip'` |
| numeric read of `ine_mun_id` | the leading zero is lost (`011002` → `11002`) | read `geo_id` and `ine_mun_id` as text |
| Stata's `export delimited` | doubles written with too few digits (5e-12 relative) | `%24.17g` format and `datafmt` (done in the do-file) |
| `pandas.read_stata` on `year` | `%ty` read as a date | `convert_dates=False` |
| Shapefile `.dbf` | accented names garbled: Latin-1 despite a UTF-8 `.cpg` | `encoding='latin1'`, or use the GeoJSON |
| geopandas 0.14 + fiona 1.10 | files fail to open | `engine='pyogrio'` |
| INE's older code lists | seven units renumbered between the 1992/2001 lists and 2024 | join old INE tables by name, or use `bolivia343_census_benchmarks.csv` |
| `redatamx` 1.3.0 on macOS | crashes on the 343-unit bases | `tools/redatam_counts.py` |
| Earth Engine reducers | a `sum` is coverage-weighted, a `count` is whole-pixel | divide sums by coverage-weighted counts (done since v2.0) |
| Stata batch logs | the log header prints the Stata licence serial number | never commit a batch `.log` other than the codebook |
