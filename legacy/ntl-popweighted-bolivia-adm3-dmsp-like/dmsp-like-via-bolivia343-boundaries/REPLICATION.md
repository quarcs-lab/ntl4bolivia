# Replication guide: Bolivia 343 DMSP-like population-weighted nighttime lights

**Dataset version 1.0 (2026-12-03).** This guide is for external reviewers and for whoever revises the data
set, human or AI. It explains how to check that the shipped files are intact, that every number in the
documentation follows from them, and that they can be rebuilt from their inputs. Each level states:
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
| **R0** integrity | every shipped file is the released one | `shasum` | seconds | recorded at release: the publish script writes `SHA256SUMS` in both layouts and verifies them |
| **R1** claims | every number in the documentation follows from the data files | Python + pandas, numpy, scipy, statsmodels (geopandas and libpysal for the spatial claims) | about a minute | recorded at release: `CLAIMS.md` must report 0 FAIL, which the publish script enforces |
| **R2** downstream rebuild | benchmarks → probe table → light diagnostics → PT1 → PT4, PT5, VT-F → PT2, PT3 → anomaly notebook → Stata panel → cross-check → validation notebook → claims, from the Earth Engine CSVs, the diagnostic tables and the committed input tables | R1 + Jupyter and the packages of `../tools/requirements-bolivia343-dmsplike.txt`; Stata 16+ (optional) | about 2 minutes | recorded at release, in this table and in `CHANGELOG.md` |
| **R3** census from INE's raw bases | the 2001 and 2012 census tables from INE's REDATAM archives | the two RAR archives (291 MB), `bsdtar`, Python | ~2 min | not re-run for this package: its census tables are byte-identical copies of the VIIRS-like panel's inputs (`../inputs/README.md`), whose R3 rebuilt them byte-identically on 2026-12-02 |
| **R4** INE tables from the web | the 1992/2024 census tables (REDATAM web server) and the GDP workbooks | a browser; manual | ~1 h | as obtained (`../inputs/ine/README.md`) |
| **R5** Earth Engine | the panel CSV from the rasters | an Earth Engine account with access to the assets (§6) | ~5 min + task time (the panel task took 16 min) | 2026-12-03: the delivered panel; its regression gates against the VIIRS-like panel pass (`../AUDIT.md` §2) |

R0–R2 need nothing beyond the package and the software of §3. R3 needs INE's two archives. R4 and R5 depend
on external services that may change; §6 and §7 say how to tell a changed source from a broken build.

---

## 2. The two layouts: data package and build pipeline

The same files exist in two places:
- **the data package** (`data2026e-bolivia343-nlt-chiovelli2026`): what users and reviewers receive;
- **the build pipeline** (`gee/exports/ntl-popweighted-bolivia-adm3-dmsp-like/`): where the files are made.

The build scripts expect the pipeline layout. In the package, `code/tools/replicate_downstream.sh` assembles
that layout in a work directory and runs them there (R2); the claims register and the `.dta` cross-check also
run in place, in either layout.

| what | data package | build pipeline |
|---|---|---|
| data files | `data/` | `dmsp-like-via-bolivia343-boundaries/` |
| documentation (METHODS, DATA_GUIDE, QUALITY, DECISIONS, REPLICATION, CLAIMS, CHANGELOG, references.bib) | package root | `dmsp-like-via-bolivia343-boundaries/` |
| build scripts, `tools/`, input tables (`inputs/`), the pipeline's README / primer / exercises, the publish script | `code/` | the folder itself |
| audit, notebooks, the source paper's text copy | `docs/` (notebooks as `.ipynb` and HTML) | the folder itself (`AUDIT.md`, `.ipynb`, `.html`) and `docs/` |
| orientation for AI agents and reviewers | `AGENTS.md` | `AGENTS.md` |

---

## 3. Software

The shipped files were produced on 2026-12-03 with:

| component | version |
|---|---|
| Operating system | macOS 26.6.2, x86_64 |
| Python | 3.10.13 (miniforge) |
| Python packages | pinned in `../tools/requirements-bolivia343-dmsplike.txt`: numpy 2.1.3, pandas 2.3.3, scipy 1.15.2, statsmodels 0.14.6, patsy 1.0.1, geopandas 0.14.1 + pyogrio 0.10.0, shapely 2.0.7, libpysal 4.12.1, esda 2.7.0, giddy 2.3.6, mapclassify 2.8.1, ruptures 1.1.10, matplotlib 3.10.8, seaborn 0.13.2, openpyxl 3.1.5, nbformat 5.10.4, nbconvert 7.16.6, nbclient 0.10.4, ipykernel 6.29.5, defusedxml 0.7.1 |
| Stata | Stata/SE 19 (`c(born_date)` 06 Oct 2025). The `.dta` is format 118 |
| Earth Engine | JavaScript API in the Code Editor, project `ee-carlosmendez777`, 2026-12-03 |
| Shell tools | `shasum`, `bsdtar` (libarchive), bash 3.2 |

Other versions will usually reproduce the numbers to the documented rounding (R1). A rebuild identical byte
for byte (R2), except the `.dta`, whose header carries a time stamp, is only expected with the versions above.

---

## 4. Files and checksums

`SHA256SUMS` (package root; in the pipeline, the data folder) lists the SHA-256 of every shipped file. The
data files, their roles and the scripts that write them:

| file | role | written by |
|---|---|---|
| `ntl_popw_bolivia343_dmsplike_annual_panel.csv` | Earth Engine panel: 11,319 × 28 | `../ntl-popweighted-bolivia-adm3-dmsp-like.js` (R5) |
| `pop_bolivia343_wpr2025a_2015_2024.csv` | WorldPop R2025A by unit and year | the VIIRS-like panel's script (R5 there); copied byte-identical, because the weight and the units are the same |
| `ntl_popw_bolivia343_annual_boundaries.geojson` | the 343 polygons | the VIIRS-like panel's script; copied byte-identical |
| `bolivia343_census_benchmarks.csv`, `bolivia343_population_annual_census.csv`, `bolivia_dept_gdp_ine.csv`, `bolivia343_census_assets.csv`, `bolivia343_sdsn_atlas_benchmarks.csv` | census, Atlas and GDP benchmarks on the 343 units | `../build_bolivia343_benchmarks.py` (R2); byte-identical to the VIIRS-like panel's |
| `bolivia343_dmsplike_light_diagnostics.csv` | diagnostics of the light, by unit and year | `../tools/build_light_diagnostics.py`, from `../inputs/ee_diagnostics/` (R2) |
| `bolivia343_dmsplike_threshold_test.json` | PT1, the strict lit threshold | `../tools/build_threshold_test_dmsplike.py` (R2) |
| `bolivia343_dmsplike_measurement_tests.json` | PT4, PT5 and VT-F | `../tools/build_measurement_tests_dmsplike.py` (R2) |
| `bolivia343_dmsplike_seam_tests.json` | PT2 and PT3 | `../tools/build_seam_tests_dmsplike.py` (R2), after `../tools/build_probe_max55.py` |
| `bolivia343_dmsplike_anomalies.csv` | anomaly flags | the anomaly notebook (R2) |
| `ntl_popw_bolivia343_dmsplike_annual_panel.dta`, `_full.csv`, `_codebook.log/.pdf`, `_variables.csv` | the analysis panel, its CSV twin, codebook and machine-readable variable dictionary | `../build_bolivia343_dmsplike_panel_dta.do` (R2) |

**SHA-256 of the data files.** The table below is produced by the command that precedes it, never typed by
hand, and is regenerated with that command at release. `SHA256SUMS`, which the publish script writes at
release, is the authority.

```sh
# from dmsp-like-via-bolivia343-boundaries/ (2026-12-03)
shasum -a 256 ntl_popw_bolivia343_dmsplike_annual_panel.csv \
  pop_bolivia343_wpr2025a_2015_2024.csv \
  ntl_popw_bolivia343_annual_boundaries.geojson \
  bolivia343_census_benchmarks.csv \
  bolivia343_population_annual_census.csv \
  bolivia_dept_gdp_ine.csv \
  bolivia343_census_assets.csv \
  bolivia343_sdsn_atlas_benchmarks.csv \
  bolivia343_dmsplike_light_diagnostics.csv \
  bolivia343_dmsplike_threshold_test.json \
  bolivia343_dmsplike_measurement_tests.json \
  bolivia343_dmsplike_seam_tests.json \
  bolivia343_dmsplike_anomalies.csv \
  ntl_popw_bolivia343_dmsplike_annual_panel.dta \
  ntl_popw_bolivia343_dmsplike_annual_panel_full.csv \
  ntl_popw_bolivia343_dmsplike_annual_panel_codebook.log \
  ntl_popw_bolivia343_dmsplike_annual_panel_codebook.pdf \
  ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv
```

```
c0a6664d17f259df15f7581f898368abeb2704416f0b5d92dee3273b069f940a  ntl_popw_bolivia343_dmsplike_annual_panel.csv
427822f616ff4c0feacb5f2a8c99d2812e59e07ad00432d5c3a0657706f01200  pop_bolivia343_wpr2025a_2015_2024.csv
44541dc15724059fc9552a3f33d2e6cd64d4c57bab90bd5d5511b86f76c2b56c  ntl_popw_bolivia343_annual_boundaries.geojson
8bb3663b0410a7104f5c742eec0bb620f715ce6663d07258ea001c094b330254  bolivia343_census_benchmarks.csv
d2dbded3c5cd911e8daaf9cd00c6e818bc85928621bb87c9ec039a8cabad9e4a  bolivia343_population_annual_census.csv
86ee8659f93f773d8d7d3663ae4840dcd4da6c72224a194e47b92a10c4582515  bolivia_dept_gdp_ine.csv
edb24877e02d0b74ea0f95cf78d4d529f73049fd86496a8c3cac30634d065f35  bolivia343_census_assets.csv
490e006b8726e87ccf986507223217001b8cce91869a9c7fe76835ffa3cf28f6  bolivia343_sdsn_atlas_benchmarks.csv
a17403af752d91d002e008d84c615c41dfb21d55a78ae23e5b41f7c7b2299e45  bolivia343_dmsplike_light_diagnostics.csv
f442a241a87d1bc8d6a85efc6250802566b49b9a63cadb12fe7cf4dd8ee4a5fc  bolivia343_dmsplike_threshold_test.json
d5b071f2dabf64c0a42dfac0d2759ed7136690a8acc0cdf33b291dd0a7b7d4b9  bolivia343_dmsplike_measurement_tests.json
eeb1c902bce2d9b0f1a3f9df7d7ce9c036c1231aba05d3902e2ca7d00909542f  bolivia343_dmsplike_seam_tests.json
cbf8d572373b8bdab68b7efa6f4aa6c62d8cc42877964087428ab2eafe2e8b09  bolivia343_dmsplike_anomalies.csv
5243cad1a97aa7a71ec2f69de5f845c03077b0f0ed1891a9e34ad8944d27a4b4  ntl_popw_bolivia343_dmsplike_annual_panel.dta
3f94b6bf9b8eaef6ac7ca2bee698f256ef24c1a7f518ca5e6f774e14af9a955a  ntl_popw_bolivia343_dmsplike_annual_panel_full.csv
569adeac71e68baec8f8585d7ccefc964175f7951447bd18343a396d89dea6db  ntl_popw_bolivia343_dmsplike_annual_panel_codebook.log
503f6ec9873e1c0fa8aca1a98a46744736172d9ac253c5eb27680c7db5346138  ntl_popw_bolivia343_dmsplike_annual_panel_codebook.pdf
8613f44e702d97097d60ed5fb13a76e9ca7bbea4cca2c5bfb7d92ab984364779  ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv
```

---

## 5. Levels R0–R4: commands and expected results

### Setup (once)

```sh
python3 -m pip install -r code/tools/requirements-bolivia343-dmsplike.txt    # data package
python3 -m pip install -r tools/requirements-bolivia343-dmsplike.txt         # build pipeline
```

R0 needs only `shasum`. R1 needs numpy, pandas, scipy and statsmodels; geopandas (with pyogrio) and libpysal
for the spatial claims. R2 needs the full list plus Jupyter, and Stata 16 or later for its Stata step. Use the
interpreter you installed into wherever the commands below say `python3`.

### R0: integrity

```sh
# data package, from its root
shasum -a 256 -c SHA256SUMS
# build pipeline, from dmsp-like-via-bolivia343-boundaries/
shasum -a 256 -c SHA256SUMS
```

Expected: every line ends `OK`.

### R1: the claims register

```sh
# data package
python3 code/verify_bolivia343_dmsplike_claims.py
python3 code/check_bolivia343_dmsplike_panel_dta.py       # the 86 cross-checks of the .dta, in place
# build pipeline, from exports/ntl-popweighted-bolivia-adm3-dmsp-like/
python3 verify_bolivia343_dmsplike_claims.py
python3 check_bolivia343_dmsplike_panel_dta.py
```

The register recomputes every number stated in the documentation from the data files alone, compares it with
the documented value at the printed rounding, and exits 1 on any FAIL. `--markdown FILE` writes the register,
which is how `CLAIMS.md` is produced. **RECORDED claims** are numbers measured in Earth Engine (the print-only
Runs, the export tasks) or taken from the source paper; their sources are named in `CLAIMS.md`. The cross-check
must print `86 of 86 checks passed.`

### R2: rebuild everything downstream of Earth Engine

```sh
# data package (from code/) or build pipeline (from exports/ntl-popweighted-bolivia-adm3-dmsp-like/);
# WORKDIR must be new or empty
PYTHON=python3 JUPYTER=jupyter  tools/replicate_downstream.sh WORKDIR
# Stata is found on its own; set STATA=<your Stata batch binary> to choose one, or STATA=none to skip the step
```

The script copies the build code, the committed input tables (INE, the Atlas, the Earth Engine diagnostic
tables, the raw print of the probe, the yardstick) and the Earth Engine deliverables into `WORKDIR`, then
rebuilds, in order:
1. the benchmarks (census, assets, Atlas, GDP);
2. the probe table (`tools/build_probe_max55.py`, which checks the raw print against its SHA-256);
3. the light diagnostics;
4. PT1, the strict threshold;
5. PT4, PT5 and VT-F;
6. PT2 and PT3;
7. the anomaly notebook (executed);
8. the Stata panel (if Stata is found; otherwise the shipped `.dta`, CSV twin and variable dictionary are
   copied in, and the step is reported as SKIPPED);
9. the Python cross-check;
10. the validation notebook (executed);
11. the claims register.

It then compares every rebuilt file with the shipped one.

**If a comparison fails,** `tools/compare_outputs.py` names the columns and the largest relative difference:
- below 1e-12: formatting, not a replication failure;
- above: compare package versions with §3 first.

**The Stata batch log** (`WORKDIR/build_bolivia343_dmsplike_panel_dta.log`) prints the licence serial number.
It stays in `WORKDIR`: never copy it into the pipeline or a package.

### R3: census tables from INE's raw REDATAM bases

The census inputs are byte-identical copies of the VIIRS-like panel's (`../inputs/README.md`), so its R3
applies unchanged. INE's 343-unit re-tabulations of the 2001 and 2012 censuses:

| archive | URL | bytes | SHA-256 |
|---|---|---|---|
| `CPV2001 343M.rar` | <https://nube.ine.gob.bo/index.php/s/3X9rZTENwQknVTP/download> | 118,421,806 | `e5c7d491ca20db76e9a6e8265b19017a356ab84fbc38b074b7f195cacb917023` |
| `CPV2012 343M.rar` | <https://nube.ine.gob.bo/index.php/s/46UABj4SVDuhK7a/download> | 172,483,210 | `a2e3992af17db4f6c8d69e48009bb449eac4d4989e2e63783526baf52da19840` |

```sh
# from the build pipeline folder (in the package: from code/); X = a new directory
mkdir -p X/x2001 X/x2012
bsdtar -xf "CPV2001 343M.rar" -C X/x2001     # yields X/x2001/<folder>/baser
bsdtar -xf "CPV2012 343M.rar" -C X/x2012
python3 -I tools/redatam_counts.py X/x2001/<folder>/baser 2001 r3_2001.csv
python3 -I tools/redatam_counts.py X/x2012/<folder>/baser 2012 r3_2012.csv
cmp r3_2001.csv inputs/ine/census/cpv2001_343m_population_electricity.csv
cmp r3_2012.csv inputs/ine/census/cpv2012_343m_population_electricity.csv
python3 -I tools/redatam_households.py X/x2001/<folder>/baser 2001 r3h_2001.csv
python3 -I tools/redatam_households.py X/x2012/<folder>/baser 2012 r3h_2012.csv
cmp r3h_2001.csv inputs/ine/census/cpv2001_343m_households_assets.csv
cmp r3h_2012.csv inputs/ine/census/cpv2012_343m_households_assets.csv
```

Expected: no output from `cmp` (identical).

### R4: INE tables obtained by hand

These are not scripted, and INE may revise them: the 1992 and 2024 census tables and the 2001 339-unit table,
read off INE's REDATAM web server, and the ten GDP workbooks of INE's *PIB departamental* page.
`../inputs/ine/README.md` gives, for each one, the base, the menu path, the variable and the area break, and
its SHA-256. National totals must equal 6,420,792 (1992) and 11,365,333 (2024).

---

## 6. Level R5: Earth Engine, and the provenance of the Earth Engine files

### 6.1 Provenance of the shipped Earth Engine files

| item | value |
|---|---|
| script | `ntl-popweighted-bolivia-adm3-dmsp-like.js`, version 1.0. The copy pasted into the Code Editor for the export had file SHA-256 `b8419391a3ce7b1fa11a02076e688aa2277d696a150e7091ca30fa38e38bcdf8`, with `LIT_THRESHOLD_STRICT = 9`. With comments stripped (block and line comments removed, trailing spaces and blank lines dropped), its code SHA-256 is `106de98cd530daa7157040af646150f1ca4981ad6fddf0e9291182fa033ae229`, and so is the shipped file's: every later edit is a comment (the TRY IT records) |
| the panel task (X2) | Code Editor, Cloud project `ee-carlosmendez777`. Task `ntl_popw_bolivia343_dmsplike_annual_panel`, id `QEVQMUCEVCIDQOZXGM4FV7MC`, started 2026-12-03 10:21:22 +0900, completed in 16 min on attempt 1, 59,853.88 EECU-seconds, written to Drive folder `gee`. The file has SHA-256 `c0a6664d17f259df15f7581f898368abeb2704416f0b5d92dee3273b069f940a` and 2,856,158 bytes |
| the diagnostic tasks (X1) | `tools/ee_diagnostics_bolivia343_dmsplike.js`, run with `QUEUE = true` (the stored file has `QUEUE = false`, one character away). Four tasks, H, N, F and V, approved by the owner and exported on 2026-12-03 to Drive folder `gee`, then copied unchanged into `../inputs/ee_diagnostics/`. All four completed on attempt 1, as read from the Code Editor's Tasks panel: N `HXR3RH76QZEDD74Y7KVCZTUA` (started 10:10:23 +0900, 1 min, 11,783.84 EECU-s); F `QVDIXULWZQJGBTF2IS4ZXLET` (10:10:23, 31 s, 8,692.31 EECU-s); V `NY2L7RIV5ETB6EIYTKMDCFFW` (10:10:57, 14 s, 613.08 EECU-s); H `J3IUOE4CHI3RJF6J7A4OHKLM` (10:11:14, 43 s, 682.97 EECU-s) |
| the print-only probe | `tools/ee_probe_dmsplike_max55.js`, a print-only Code Editor Run on 2026-12-03 (no task). Its one printed string was copied in chunks and checked against a SHA-256 computed in the page (`tools/build_probe_max55.py` asserts it) |
| light asset | `projects/ee-carlosmendez777/assets/dmsp_like_econ`: 34 images 1992–2025, band `b1`, integer DN, EPSG:4326 at 30″ (native scale 927.66 m). Chiovelli et al.'s (2026) Zenodo `bloomtopcode_fix` file (doi:10.5281/zenodo.20558766), uploaded unchanged (owner's statement). Shared "anyone can read" (verified in the sharing dialog 2026-08-08) |
| boundary asset | `projects/ee-carlosmendez777/assets/bolivia/bolivia343`, the VIIRS-like panel's (`../inputs/boundaries/`, which ships the uploaded zip with its SHA-256). Its sharing setting was not verified (QUALITY L21) |
| population | `WorldPop/GP/100m/R2025A/v1/pop` (public Earth Engine catalog), `country = 'BOL'`, band `population`, year 2024 for the weight and 2015–2024 for the time-varying mean |

**The print-only checks that identify the inputs** (`../AUDIT.md` §2) must hold on a re-run: 343 units; 33
composites 1992 → 2024; integer DN with no negative value; native scale 927.66 m; population total
12,326,588.92.

**Fingerprint of the Earth Engine panel** (sums over the 343 units; a re-run must reproduce these). The table
was produced by a command over the delivered CSV, not typed:

| year | Σ `Sum_NTL` | Σ `SumArea_NTL` | Σ `N_Lit` | Σ `N_LitW` | Σ `N_LitT` | Σ `N_Gt63` | Σ `SumGt63_NTL` | national `PWMean_NTL` |
|---|---|---|---|---|---|---|---|---|
| 1992 | 39,699.466 | 32,387.498 | 3,470 | 3,180.473 | 1,202 | 31 | 3,423.800 | 13.114 |
| 2001 | 120,996.080 | 98,742.880 | 9,801 | 8,971.544 | 2,725 | 210 | 39,943.302 | 36.650 |
| 2008 | 116,367.217 | 94,894.766 | 12,158 | 11,132.053 | 3,243 | 183 | 16,316.770 | 27.989 |
| 2009 | 108,270.089 | 88,274.217 | 11,607 | 10,579.313 | 3,278 | 0 | 0.000 | 23.885 |
| 2010 | 152,028.233 | 123,985.650 | 14,378 | 13,154.334 | 4,162 | 282 | 27,166.469 | 33.598 |
| 2013 | 215,039.992 | 175,400.300 | 15,095 | 13,918.197 | 4,651 | 559 | 81,435.656 | 56.914 |
| 2014 | 215,558.159 | 175,729.679 | 19,210 | 17,614.933 | 4,844 | 800 | 88,286.402 | 52.880 |
| 2016 | 272,067.274 | 221,828.185 | 22,761 | 20,922.702 | 5,652 | 1,044 | 126,289.665 | 66.584 |
| 2017 | 287,773.122 | 234,615.776 | 27,107 | 24,899.183 | 5,917 | 1,068 | 128,691.652 | 66.977 |
| 2024 | 361,090.744 | 294,431.317 | 38,743 | 35,700.763 | 7,465 | 1,296 | 152,120.739 | 72.679 |

Time-invariant (constant within units; `N_ValidW` to 1e-12):
- Σ `N_Valid` = 1,362,497;
- Σ `N_ValidW` = 1,305,505.689;
- Σ `Population` = 12,326,588.92;
- Σ `AreaEA_km2` = 1,068,782.568;
- Σ `Area_km2` = 1,072,371.413.

**WorldPop series totals** (Σ `Population` of `pop_bolivia343_wpr2025a_2015_2024.csv`, native grid): 10,929,902.1 (2015), 11,750,563.4 (2020), 12,326,588.9 (2024).

The national `PWMean_NTL` is Σ(`PWMean_NTL` × `Population`) / Σ `Population`.

### 6.2 How to re-run it

1. **Access.**
   - Sign in to the Earth Engine Code Editor with a Cloud project.
   - The light asset is shared "anyone can read".
   - If the boundary asset is not readable for you, upload `../inputs/boundaries/bolivia343_clean_shp.zip` as
     your own table asset and set `BOUNDARY_ASSET` to it. That route is **untested**: compare the unit count
     (343), the population total and the fingerprint before trusting a re-run.
   - If the light asset ever becomes unreadable, download the `bloomtopcode_fix` file from the Zenodo record
     and upload its 1992–2024 years as an ImageCollection, with `system:time_start` on 1 January of each year
     and band `b1`.
2. **A run that queues nothing.**
   - Paste the script, set `CLASS_MODE = true` or `VERIFY_ASSETS = true`, and Run.
   - Every `MUST` print in the Console must hold.
3. **Export.**
   - Restore the defaults and Run. Start the task `ntl_popw_bolivia343_dmsplike_annual_panel` in the Tasks tab.
     It writes to the Drive folder `gee` and takes about 16 minutes.
4. **Compare** the downloaded CSV with the shipped one: `python3 tools/compare_outputs.py <shipped>.csv
   <new>.csv`. Expected: `IDENTICAL` or `EQUAL` (all cells within 1e-12 relative).

**If R5 disagrees:**
- Compare the fingerprint year by year.
- A change in one year only suggests the light asset was revised. A change in `Population` suggests WorldPop
  R2025A was revised (it is labelled an alpha release, QUALITY L23).
- A change everywhere suggests the grid or the script.
- Never adjust the shipped files to match. Record the finding in `../AUDIT.md`, and decide on a version bump
  (`../AGENTS.md` §4).

---

## 7. Determinism, tolerances and known hazards

**Determinism:**
- The anomaly notebook fixes its random seed (`SEED = 20261201`, for the Moran and LISA permutation tests);
  the validation notebook and the seam tests fix theirs (`SEED = 20261202`, for the permutations, the
  bootstraps and the department-stratified halves, the same halves as the VIIRS-like audit's).
- Every other step is deterministic.
- A rebuild with the versions of §3 is expected to reproduce every file byte for byte, except the `.dta`,
  whose header carries a time stamp: it is compared by value (R2).

**Tolerances:**
- The claims register compares at the documented rounding.
- File comparison accepts 1e-12 relative, the round-trip precision of a CSV double.
- One construction bound needs 1e-8: two Earth Engine reductions of the same pixels differ by up to 4.2e-9
  (DECISIONS D25).

**Known hazards, each of which has bitten this project once:**

| hazard | symptom | remedy |
|---|---|---|
| pandas' default CSV float parser | values off by up to 1e-13 relative | `float_precision='round_trip'` |
| numeric read of `ine_mun_id` | the leading zero is lost (`011002` → `11002`) | read `geo_id` and `ine_mun_id` as text |
| Stata's `export delimited` | doubles written with too few digits (5e-12 relative) | `%24.17g` format and `datafmt` (done in the do-file) |
| `pandas.read_stata` on `year` | `%ty` read as a date | `convert_dates=False` |
| geopandas 0.14 + fiona 1.10 | files fail to open | `engine='pyogrio'` |
| INE's older code lists | seven units renumbered between the 1992/2001 lists and 2024 | join old INE tables by name, or use `bolivia343_census_benchmarks.csv` |
| Earth Engine reducers | a `sum` is coverage-weighted, a `count` is whole-pixel | divide sums by coverage-weighted counts (done) |
| a count raster read at a coarser scale | Earth Engine samples it instead of summing it | pin `crs` to the source's own projection, never a metre scale |
| copying a Code Editor print | a long string is truncated in tool output | copy in chunks and check a SHA-256 computed in the page (`tools/build_probe_max55.py`) |
| Stata batch logs | the log header prints the Stata licence serial number | never commit a batch `.log` other than the codebook |
