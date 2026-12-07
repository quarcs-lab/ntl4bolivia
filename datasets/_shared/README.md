# `datasets/_shared/`: what the six NTL4Bolivia datasets share

The files here are common to the six datasets of NTL4Bolivia 2.2 ([`../../README.md`](../../README.md)), the four
annual ones and the two monthly ones (`viirs-like-monthly-original`, `viirs-like-monthly-reharmonized`): the
units and their common fifths, the census population, the benchmarks, the boundaries, the rasters the pipeline uses
on each light grid, and the cached Earth Engine results from which everything downstream rebuilds. (The series-wide
auxiliaries of 1.0 are now columns of the original datasets' panels.) The dictionary of
the CSV files below is [`variables.csv`](variables.csv) (generated from `pipelines/docs/variables.yaml`).

## Files

| file | content |
|---|---|
| `units.csv` | the 343 units: `geo_id` (key), INE code, names, department, province, unit type, area, the common **fifth** of brightness |
| `bolivia343_census_benchmarks.csv` | INE censuses 1992, 2001, 2012, 2024: population, household electricity |
| `bolivia343_census_assets.csv` | INE censuses 2001, 2012, 2024: household asset index |
| `bolivia343_population_annual_census.csv` | census population interpolated to every year (1 July): the denominator of light per person (`ntl_pc_census`) |
| `bolivia343_sdsn_atlas_benchmarks.csv` | SDSN Atlas of the SDGs in Bolivia 2026: indicators and the composite IDS, 2012 and 2024 |
| `bolivia_dept_gdp_ine.csv` | INE department GDP |
| `boundaries/bolivia343.geojson`, `boundaries/bolivia343_clean_shp.zip` | SDSN Bolivia 2025 municipal limits, key `geo_id` |
| `rasters/units_{15s,30s}.tif` | each light pixel's unit by the exact centre-in-polygon rule |
| `rasters/units_ee_{15s,30s}.tif` | each light pixel's unit as Earth Engine assigns it (used by every computation) |
| `rasters/water_{15s,30s}.tif` | permanent-water mask, one band per year 1992–2024 (`w1992` … `w2024`; 2022–2024 repeat 2021) |
| `rasters/salt_{15s,30s}.tif` | salt-flat share of each light pixel (the physical rule) |
| `rasters/pop2024_{15s,30s}.tif` | WorldPop 2024 people per light pixel (the weight of every people statistic) |
| `rasters/pop{2015..2023}_{15s,30s}.tif` | WorldPop of each year 2015–2023 on the light grid, the same way (2.2): the weight of the yearly-people inequality statistics (`_tv`); 2024's is `pop2024`. In the repository; not mirrored on the website (about 120 MB); the replication kit fetches them |
| `membership/` | Earth Engine's exceptions to the exact rule, and their summary |
| `ee_exports/<series>/<year>.json`, `ee_exports/<series>/stats/<year>.json` | the Earth Engine reductions of the light series, cached: the 1.0 statistics, and the minimum, maximum, SDs and people on lit pixels that check the local engine |
| `ee_exports/viirs-like-monthly/<YYYY-MM>.json`, `ee_exports/viirs-like-monthly/stats/<YYYY-MM>.json` | the same for each month of the monthly VIIRS-like series (2.1) |
| `ee_exports/viirs-like-monthly/flags/<YYYY-MM>.json` | the monthly flags' sources reduced per unit and month: land pixels without a cloud-free VIIRS observation (EOG `cf_cvg`), land pixels on fire (FIRMS), and the light in each |
| `ee_exports/<series>-reharmonized-{mean,pw}/<year>.json` | the reductions of the reharmonized images of each link family in Earth Engine (`_asset`: of the exported public assets) |
| `variables.csv` | the dictionary of the CSV files here |
| `SHA256SUMS` | the SHA-256 of every file here (`shasum -a 256 -c SHA256SUMS`) |

The grids: `15s` is the VIIRS-like grid (15″), `30s` the DMSP-like grid (30″). The monthly VIIRS-like images are on
the `15s` grid, so the monthly datasets use its rasters; a month uses the water band of its year.

## The common fifths

`fifth` ranks the 343 units by the mean of `ntl_pw` of `viirs-like-original` (1.0's `viirs-like-original-pw`) over
2009–2011 and cuts them into five groups of 68 or 69 units (1 = darkest), ties at zero broken by `geo_id`. All six
datasets and the evaluation use this one definition (DECISIONS D07 of any dataset).

## Variables


### `units.csv`

| variable | label | definition |
|---|---|---|
| `geo_id` | Unit key BO-dd-pp-mm (SDSN Bolivia 2025; merge key to boundaries) | The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC). |
| `ine_mun_id` | INE 2024 municipal code (6 digits, string) | The National Institute of Statistics' 2024 code of the municipality or TIOC, six digits, as a string. |
| `mun_name` | Municipality or TIOC name (Spanish, with accents) | The unit's name, in Spanish with accents (SDSN Bolivia 2025, checked against INE's list). |
| `mun_name_ascii` | Unit name without accents | `mun_name` without accents. |
| `dept` | Department | The department (one of nine) the unit belongs to. |
| `dept_code` | Department code (INE, 1-9) | INE's department code. |
| `unit_type` | Unit type: municipality, indigenous autonomy or TIOC | municipality, indigenous_autonomy or tioc (indigenous originary peasant territory). |
| `unit_type_code` | Unit type code | The code of `unit_type`. |
| `area_geod_km2` | Geodesic area of the unit, km2 | The unit's geodesic area from the SDSN 2025 boundary. |
| `prov_id` | Province key BO-dd-pp (113 provinces; the cluster of the evaluation) | The first two levels of `geo_id`; the province, used as the cluster in bootstraps. |
| `fifth` | Common fifth of brightness (1 = darkest; VIIRS-like PW mean 2009-2011) | The unit's fifth of brightness, the same in all four datasets: quintiles of the mean of the PW mean of viirs-like-original (`ntl_pw`) over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation. |
