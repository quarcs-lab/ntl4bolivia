# `datasets/_shared/`: what the eight NTL4Bolivia datasets share

The files here are common to the eight datasets of NTL4Bolivia 1.0 ([`../../README.md`](../../README.md)): the
units and their common fifths, series-wide auxiliaries, the benchmarks, the boundaries, the rasters the pipeline uses
on each light grid, and the cached Earth Engine results from which everything downstream rebuilds. The dictionary of
the CSV files below is [`variables.csv`](variables.csv) (generated from `pipelines/docs/variables.yaml`).

## Files

| file | content |
|---|---|
| `units.csv` | the 343 units: `geo_id` (key), INE code, names, department, province, unit type, area, the common **fifth** of brightness |
| `viirs-like_auxiliaries.csv`, `dmsp-like_auxiliaries.csv` | series-wide measures by unit and year: total light over land, lit pixels, lit share, lit-land mean, census population, light per census person |
| `bolivia343_census_benchmarks.csv` | INE censuses 1992, 2001, 2012, 2024: population, household electricity |
| `bolivia343_census_assets.csv` | INE censuses 2001, 2012, 2024: household asset index |
| `bolivia343_population_annual_census.csv` | census population interpolated to every year (1 July) |
| `bolivia343_sdsn_atlas_benchmarks.csv` | SDSN Atlas of the SDGs in Bolivia 2026: indicators and the composite IDS, 2012 and 2024 |
| `bolivia_dept_gdp_ine.csv` | INE department GDP |
| `boundaries/bolivia343.geojson`, `boundaries/bolivia343_clean_shp.zip` | SDSN Bolivia 2025 municipal limits, key `geo_id` |
| `rasters/units_{15s,30s}.tif` | each light pixel's unit by the exact centre-in-polygon rule |
| `rasters/units_ee_{15s,30s}.tif` | each light pixel's unit as Earth Engine assigns it (used by every computation) |
| `rasters/water_{15s,30s}.tif` | permanent-water mask, one band per year 1992–2024 (`w1992` … `w2024`; 2022–2024 repeat 2021) |
| `rasters/salt_{15s,30s}.tif` | salt-flat share of each light pixel (the physical rule) |
| `rasters/pop2024_{15s,30s}.tif` | WorldPop 2024 people per light pixel (the PW weight) |
| `membership/` | Earth Engine's exceptions to the exact rule, and their summary |
| `ee_exports/<series or dataset>/<year>.json` | the Earth Engine reductions, cached: the input of every rebuild without credentials |
| `variables.csv` | the dictionary of the CSV files here |
| `SHA256SUMS` | the SHA-256 of every file here (`shasum -a 256 -c SHA256SUMS`) |

The grids: `15s` is the VIIRS-like grid (15″), `30s` the DMSP-like grid (30″).

## The common fifths

`fifth` ranks the 343 units by the mean of `viirs-like-original-pw` over 2009–2011 and cuts them into five groups of
68 or 69 units (1 = darkest), ties at zero broken by `geo_id`. All eight datasets and the evaluation use this one
definition (DECISIONS D07 of any dataset).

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
| `fifth` | Common fifth of brightness (1 = darkest; viirs-like-original-pw 2009-2011) | The unit's fifth of brightness, the same in all eight datasets: quintiles of the mean of viirs-like-original-pw over 2009-2011 (69, 69, 68, 69, 68 units), ties at zero broken by `geo_id`. Used for error scales, shrinkage groups and the evaluation. |

### `viirs-like_auxiliaries.csv`

| variable | label | definition |
|---|---|---|
| `geo_id` | Unit key BO-dd-pp-mm (SDSN Bolivia 2025; merge key to boundaries) | The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC). |
| `year` | Calendar year of the annual composite | The year of the annual light composite, 1992 to 2024. |
| `era` | Satellite era: 1 = reconstructed from DMSP (1992-2011), 2 = VIIRS (2012-2024) | The era of the VIIRS-like series: 1 = reconstructed from DMSP, 1992-2011; 2 = VIIRS, 2012-2024. The two eras come from different satellites; in the original datasets a change across 2011 to 2013 mixes growth with the change of source. |
| `viirs_phase` | Input phase: 0 = 1992-2011, 1 = 2012-2016, 2 = 2017-2024 | The input phase of the VIIRS-like series: 0 = reconstructed from DMSP (1992-2011); 1 = VIIRS 2012-2016; 2 = VIIRS 2017-2024, when the source changed its VIIRS input (a step in January 2017, largest in dim units). |
| `partial_year` | 1 = nine-month composite (1992, 2012): April to December | 1 in 1992 and 2012, whose VIIRS-like composites cover April to December only; 0 otherwise. Avoid them as endpoints of a growth rate (use 1993 and 2013). |
| `ntl_sum` | Total light over land pixels: ntl_mean x n_px, nW/cm²/sr x pixel | The sum of the light value over the unit's land pixels (the plain mean's members); `ntl_mean` x `n_px`. |
| `n_px_lit` | Lit land pixels (value above the lit threshold) | Land pixels whose value is above the lit threshold (VIIRS-like: above 0.4 nW; DMSP-like: above 0 DN). |
| `ntl_sum_lit` | Light summed over lit land pixels | The sum of the light value over the lit land pixels. |
| `ntl_mean_lit` | Mean light of lit land pixels (missing if none) | `ntl_sum_lit` / `n_px_lit`; missing where no land pixel is lit. |
| `share_lit` | Share of land pixels that are lit | `n_px_lit` / `n_px`. |
| `pop_census` | Census population, interpolated between censuses (INE 1992-2024) | INE census population (censuses of 1992, 2001, 2012 and 2024), interpolated geometrically between the census dates and evaluated at 1 July of each year (`bolivia343_population_annual_census.csv`). |
| `ntl_pc_census` | Total light per person (census population): ntl_sum / pop_census | `ntl_sum` / `pop_census`: light per person with the census population (not WorldPop). |
| `flag_light_pc10` | 1 = light per person above 10 x the national ratio that year | 1 if `ntl_pc_census` exceeds ten times the national ratio of light to census population that year: light without matching residents, such as industrial sites. |

### `dmsp-like_auxiliaries.csv`

| variable | label | definition |
|---|---|---|
| `geo_id` | Unit key BO-dd-pp-mm (SDSN Bolivia 2025; merge key to boundaries) | The SDSN Bolivia 2025 key of the unit, BO-dd-pp-mm (department, province, municipality in SDSN order, not INE order). The boundary files carry the same key: merge geometry on it. 343 units: 335 municipalities, 5 indigenous autonomies and 3 indigenous originary peasant territories (TIOC). |
| `year` | Calendar year of the annual composite | The year of the annual light composite, 1992 to 2024. |
| `era` | Satellite era: 1 = DMSP-OLS (1992-2013), 2 = derived from VIIRS (2014-2024) | The era of the DMSP-like series: 1 = DMSP-OLS, 1992-2013; 2 = derived from VIIRS, 2014-2024. The two eras come from different satellites; in the original datasets a change across 2013 to 2014 mixes growth with the change of source. |
| `vnl_phase` | Input phase: 0 = DMSP 1992-2013, 1 = 2014-2016, 2 = 2017-2024 | The input phase of the DMSP-like series: 0 = DMSP-OLS (1992-2013); 1 = derived from VIIRS 2014-2016; 2 = derived from VIIRS 2017-2024, when the VIIRS input changed (a step in January 2017). |
| `ntl_sum` | Total light over land pixels: ntl_mean x n_px, DN x pixel | The sum of the light value over the unit's land pixels (the plain mean's members); `ntl_mean` x `n_px`. |
| `n_px_lit` | Lit land pixels (value above the lit threshold) | Land pixels whose value is above the lit threshold (VIIRS-like: above 0.4 nW; DMSP-like: above 0 DN). |
| `ntl_sum_lit` | Light summed over lit land pixels | The sum of the light value over the lit land pixels. |
| `ntl_mean_lit` | Mean light of lit land pixels (missing if none) | `ntl_sum_lit` / `n_px_lit`; missing where no land pixel is lit. |
| `share_lit` | Share of land pixels that are lit | `n_px_lit` / `n_px`. |
| `n_px_litt` | Land pixels above 9 DN | Land pixels whose value is above 9 DN (a stricter lit threshold, robust to the DMSP-OLS background). |
| `ntl_sum_litt` | Light summed over land pixels above 9 DN | The sum over land pixels above 9 DN. |
| `ntl_mean_litt` | Mean light of land pixels above 9 DN (missing if none) | `ntl_sum_litt` / `n_px_litt`. |
| `share_litt` | Share of land pixels above 9 DN | `n_px_litt` / `n_px`. |
| `n_px_gt63` | Land pixels above 63 DN (above the DMSP-OLS top code) | Land pixels whose value is above 63 DN, the DMSP-OLS top code (possible only in the derived era). |
| `ntl_sum_gt63` | Light summed over land pixels above 63 DN | The sum over land pixels above 63 DN. |
| `ntl_mean_gt63` | Mean light of land pixels above 63 DN (missing if none) | `ntl_sum_gt63` / `n_px_gt63`. |
| `share_gt63` | Share of land pixels above 63 DN | `n_px_gt63` / `n_px`. |
| `pop_census` | Census population, interpolated between censuses (INE 1992-2024) | INE census population (censuses of 1992, 2001, 2012 and 2024), interpolated geometrically between the census dates and evaluated at 1 July of each year (`bolivia343_population_annual_census.csv`). |
| `ntl_pc_census` | Total light per person (census population): ntl_sum / pop_census | `ntl_sum` / `pop_census`: light per person with the census population (not WorldPop). |
| `flag_light_pc10` | 1 = light per person above 10 x the national ratio that year | 1 if `ntl_pc_census` exceeds ten times the national ratio of light to census population that year: light without matching residents, such as industrial sites. |
