# QA report: Bolivia 343 boundaries for zonal statistics in Google Earth Engine

**Source:** SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*. The fact sheet is `Ficha-Limites-municipales.pdf`, and the data is in `bolivia343.geojson` (343 units, EPSG:4326, coordinates at 1e-6°). The source file is never modified.

**Reproduce:** `python clean_bolivia343.py`, using an environment with geopandas ≥ 0.14, shapely ≥ 2.0 and pyogrio. This rebuilds every output and then runs the checks. `python clean_bolivia343.py --check` re-runs only the checks on the files on disk.

## 1. Short answer

- **No polygon is a lake.** All 343 features are named territorial units: 336 municipalities, 4 indigenous autonomies built on a municipality, and 3 TIOCs. This matches the INE 2024 census list of 343 units.
- **Lakes and salt flats are holes in the coverage, not features.** The Salar de Uyuni, Lake Poopó and Lake Uru Uru lie inside the country but belong to no unit. Lake Titicaca and the Salar de Coipasa are cut out along the border. **They were kept that way** (land-only units, as the official source draws them). Their pixels are therefore not counted in zonal stats.
- **The topology was already sound.** Every geometry is valid, no two units overlap, and no unit has holes. Three tiny digitizing artifacts were fixed (§3).
- **For GEE specifically**, long straight edges were densified (§3.4). GEE reads uploaded EPSG:4326 edges as geodesic curves, and on edges up to 139 km long that would have shifted borders by up to ~100 m.

## 2. Outputs

| File | Content |
|---|---|
| `bolivia343_clean_shp.zip` | **The file to upload to GEE.** One Shapefile (`.shp .shx .dbf .prj .cpg`, UTF-8). |
| `bolivia343_clean.geojson` | The same data as GeoJSON (RFC 7946, EPSG:4326, 6 decimals), for QGIS, Python or R. |
| `bolivia343_to_bolivia339_crosswalk.csv` | Area-weighted crosswalk to `../bolivia339` (§6). |
| `gee_zonal_stats.js`, `gee_zonal_stats.py` | Zonal-stats templates for GEE (§7). |
| `ine_cpv2024_municipio_tioc_codes.csv` | Official INE 2024 list of the 343 codes and names (§5), used to set and verify `ine_mun_id`. |
| `clean_bolivia343.py` | The pipeline and checks. |

## 3. What was checked and what changed

| Check | Source | Cleaned |
|---|---|---|
| Features / unique `geo_id` | 343 / 343 | 343 / 343 |
| Invalid or empty geometries | 0 | 0 |
| Pairwise overlaps between units | 0 | 0 (945 touching pairs; maximum overlap 0 m²) |
| Holes inside a unit | 0 | 0 |
| Unassigned interior gaps | 5 (3 water bodies + 2 slivers) | **3 (water bodies only)** |
| Land-locked fragments < 1 ha | 1 | **0** |
| Polygon / MultiPolygon | 330 / 13 | 331 / 12 |
| Island or detached parts | 94 | 93 (all real) |
| Vertices (total / max per unit) | 164,675 / 2,723 | 193,538 / 3,044 |
| Longest edge | 138.8 km | **1.1 km** |
| Total land area (equal-area, ESRI:102033) | 1,068,782.544 km² | 1,068,782.566 km² (+0.022 km²) |

### 3.1 Sliver gaps filled

Each gap was given to the neighbour sharing the longest border with it.

| Gap | Location (lon, lat) | Neighbours | Given to |
|---|---|---|---|
| 21,931 m² (2.2 ha) | −66.37908, −15.56891 | San Ignacio, Santa Ana, TIOC-TIM (Beni) | **San Ignacio** (BO-03-06-01) |
| 1.2 m² | −65.88302, −19.96616 | TIOC-Jatun Ayllu Yura, Caiza "D", Cotagaita (Potosí) | **TIOC-Jatun Ayllu Yura** (BO-07-02-04) |

### 3.2 Land-locked fragment moved

| Fragment | Location (lon, lat) | From | To |
|---|---|---|---|
| 6.7 m² | −65.91149, −18.82550 | Ocurí (BO-07-04-02) | **Colquechaca** (BO-07-04-01) |

The fragment lies between Colquechaca and San Pedro de Macha, far from any water. It is probably left over from the Colquechaca / San Pedro de Macha split. The rule used: a non-main part under 1 ha with more than 50% of its perimeter on other units. Only this fragment met it.

Only these 4 units changed. The check confirms that every other unit is bit-identical to the source after the shared densify/round step.

### 3.3 Kept on purpose

**Water bodies.** These stay unassigned. Areas exclude the islands inside them.

| Water body | Area | Bordering units |
|---|---|---|
| Salar de Uyuni | 9,382.4 km² | Uyuni, Tahua, Llica, Colcha "K", Salinas de Garci Mendoza |
| Lake Poopó | 1,284.4 km² | Challapata, Santuario de Quillacas, El Choro, Pampa Aullagas, Pazña, Poopó, Toledo, Santiago de Huari, Andamarca |
| Lake Uru Uru | 114.8 km² | El Choro, Oruro, Machacamarca |

Lake Titicaca and the Salar de Coipasa sit on the national border, so they appear as notches in the outline rather than holes.

**Islands and detached parts (93).** These are islands in Titicaca (Copacabana, Puerto Pérez, Tiquina, Puerto Acosta, …) and in the salt flats (Tahua 46 parts, Coipasa, Llica, Colcha "K", …). Two parts touch other units, and both are real: a 970 ha part of San Pedro de Tiquina, and a 375 km² part of Tahua on the edge of the Salar de Uyuni.

### 3.4 Densification, precision and orientation

- **Densification.** A vertex was added at least every 0.01° (~1.1 km) along the existing straight edges. New points are interpolated from the lexicographically smaller endpoint of each segment, so the two units sharing a border get bit-identical points.
  - Why it matters: GEE treats shapefile edges in EPSG:4326 as **geodesic** by default ([table upload guide](https://developers.google.com/earth-engine/guides/table_upload)), while GIS software draws them straight in lon/lat. On 100+ km edges the two differ by up to ~100 m; on 1.1 km edges by millimetres.
- **Precision and orientation.** Coordinates were rounded to 1e-6° (~0.1 m, the source resolution). Rings are counter-clockwise exteriors per RFC 7946; the Shapefile writer applies its own convention.

## 4. Attributes

| Field | Description |
|---|---|
| `geo_id` | **Unique key**, unchanged from the source (`BO-dd-pp-mm`, SDSN department/province/unit order). Use it for joins: 9 names repeat across departments (e.g. San Pedro ×3, El Puente, Entre Ríos, San Javier, San Lorenzo, San Ramón, Santa Rosa, Totora). |
| `name` | Unchanged official name, UTF-8. |
| `name_ascii` | `name` without accents or quotes, e.g. `Colcha K`, `Pazna`. |
| `dept` | Department, from the `geo_id` code. Verified against bolivia339 for every unit. Note that the `geo_id` department order is not INE's. |
| `unit_type` | `municipality` (336), `indigenous_autonomy` (4: Huacaya, Salinas de Garci Mendoza, Charagua, Gutiérrez), `tioc` (3: Raqaypampa, Territorio Indígena Multiétnico, Jatun Ayllu Yura). Taken from the labels in the names. INE counts 335 municipios + 8 TIOCs, so one autonomy whose name carries no label is typed `municipality` here. |
| `ine_mun_id` | Official 6-digit INE code (department + province + municipality), as a **string** with the leading zero kept, e.g. `031304`. See §5. |
| `area_km2` | Land area in km², South America Albers Equal Area (ESRI:102033), excluding water bodies. |

## 5. INE codes

- **Source:** INE Bolivia, Censo de Población y Vivienda 2024, REDATAM web server (database *CPV BOLIVIA 2024*, output level "Municipio/TIOC"): <https://redatam.ine.gob.bo/binbol/RpWebEngine.exe/Portal?BASE=PHCCEN24ESPV1>.
  - To reproduce the list: open any indicator, set the output level to Municipio/TIOC and run it.
  - The INE data catalogue states that Bolivia has 343 municipios/TIOCs and that the code is IDEP(2)+IPROV(2)+IMUN(2): <https://anda.ine.gob.bo/index.php/catalog/132/variable/F15/V720?name=MUN_RES_COD>.
- **Method.** Each unit is matched to the INE list by department and exact name. Four Santa Cruz names differ only by a suffix and were matched uniquely by a looser rule:

  | Source name | INE name |
  |---|---|
  | San José de Chiquitos | San José |
  | Santa Rosa del Sara | Santa Rosa |
  | San Ignacio de Velasco | San Ignacio |
  | San Miguel de Velasco | San Miguel |

  All 343 codes are unique, and each SDSN province maps one-to-one onto an INE province.
- **New units** (no counterpart code in bolivia339):

  | Unit | INE code |
  |---|---|
  | TIOC-Raqaypampa | `031304` |
  | San Pedro de Macha | `050405` |
  | TIOC-Jatun Ayllu Yura | `051204` |
  | TIOC-Territorio Indígena Multiétnico | `080901` (INE puts it in its own province, 0809) |

### ⚠️ Problems found in `../bolivia339`

The script compares each unit's INE 2024 code with the `mun_id` of the bolivia339 polygon it overlaps. Of the 339 units that exist in both files, 326 agree. **For 13 they do not:**

- **Codes swapped between same-named municipalities of different departments (6 units).**

  | bolivia339 polygon | Code it carries | Code prefix belongs to | Correct INE code |
  |---|---|---|---|
  | San Javier (Beni) | `71102` | Santa Cruz | `080102` |
  | San Javier (Santa Cruz) | `80102` | Beni | `071102` |
  | Santa Rosa (Beni) | `90401` | Pando | `080303` |
  | Santa Rosa (Pando) | `80303` | Beni | `090401` |
  | El Puente (Santa Cruz) | `60502` | Tarija | `071503` |
  | El Puente (Tarija) | `71503` | Santa Cruz | `060502` |

  In each case the polygon's `dep` field is right but its code's department prefix is wrong. In bolivia339 the attribute values on those rows seem to follow the code, not the polygon. For example, the Beni San Javier polygon has `population_2020` = 16,027. **The bolivia339 / hccBolivia data for these three pairs may therefore be attached to the wrong polygons.** Worth checking before using those rows.
- **Different numbering inside a province (7 units).**
  - Omasuyos (La Paz): Chua Cocani, Huarina, Huatajata, Santiago de Huata.
  - Ñuflo de Chávez (Santa Cruz): San Antonio de Lomerío, San Julián, San Ramón.

  The codes are permuted relative to INE 2024. This may be an INE renumbering between censuses; I could not confirm which.
- **Spelling and alias differences.** These are the same units under another name and are accepted explicitly in the script: Villa Vaca Guzmán / Muyupampa, Ayopaya / Independencia, Toco / Toko, Villa Gualberto Villarroel / Cuchumuela, Puerto Mayor de Carabuco / Puerto Carabuco.

The crosswalk (§6) links polygons by geometry, so it is not affected by the code problems. `mun_id_339` in it is bolivia339's own value, kept so it joins to that dataset.

## 6. Crosswalk `bolivia343_to_bolivia339_crosswalk.csv`

The two files use different boundary sources (bolivia339 is geoBoundaries-based). The crosswalk is built from the overlay of the cleaned 343 units with the 339 polygons, in an equal-area projection.

| Column | Meaning |
|---|---|
| `geo_id`, `name_343`, `dept_343` | 343 unit |
| `mun_id_339`, `mun_339`, `dep_339` | bolivia339 unit (its own code format, e.g. `10201`) |
| `overlap_km2` | Area of the intersection |
| `raw_share_343`, `raw_share_339` | Overlap as a share of each unit's area, before filtering |
| `w_343` | Share of the 343 unit assigned to that 339 unit. **Sums to 1 per `geo_id`.** |
| `w_339` | Share of the 339 unit assigned to that 343 unit. **Sums to 1 per `mun_id_339`.** |
| `dominant_343`, `dominant_339` | This row is that unit's largest overlap. |

**Use:**

- **343 → 339 for counts** (population, light sums): `value_339 = Σ value_343 × w_343`, grouped by `mun_id_339`.
- **339 → 343 for counts:** `value_343 = Σ value_339 × w_339`, grouped by `geo_id`.
- **Rates and means:** use weights proportional to `overlap_km2`.

**Which overlaps are kept: 344 rows.** A row is kept if it is either unit's main match, or if it covers ≥ 20% of either unit. The other 1,821 overlaps are slivers caused by the two sources digitizing the same border differently, and are dropped before renormalizing.

The plan said 2%, but at 2% 36 such slivers would have survived. That happens because a small unit loses a large share to a slightly shifted border: 9.8% of Huachacalla (21 km²) falls in bolivia339's Cruz de Machacamarca. The only real overlap that is not a main match, TIOC-TIM × Santa Ana (39% / 12%), is far above 20%. With this rule, 342 of the 343 units map to a single 339 unit, and the 5 real splits come out exactly:

| bolivia339 unit | Splits into (`w_339`) |
|---|---|
| Mizque | Mizque 0.70 + TIOC-Raqaypampa 0.30 |
| Colquechaca | Colquechaca 0.39 + San Pedro de Macha 0.61 |
| Tomave | Tomave 0.75 + TIOC-Jatun Ayllu Yura 0.25 |
| San Ignacio de Moxos | San Ignacio 0.84 + TIOC-TIM 0.16 |
| Santa Ana de Yacuma | Santa Ana 0.88 + TIOC-TIM 0.12 |

**Worth a look:**

- TIOC-Jatun Ayllu Yura overlaps bolivia339's **Porco** by 81 km² (3.8% of Yura, 7.5% of Porco). It is dropped as boundary noise, but it is far larger than any other dropped sliver and may be a real border change.
- Puerto Pérez, Copacabana, San Pedro de Tiquina and Coipasa are only 60–89% covered by their bolivia339 counterpart. The rest is lakeshore or islands that bolivia339 draws as water, and their weights are renormalized to 1.

## 7. GEE templates

`gee_zonal_stats.js` (Code Editor) and `gee_zonal_stats.py` (Python API) do the same thing. They export a wide CSV, one row per unit, with columns `geo_id, ine_mun_id, name, dept, area_km2` followed by:

| Columns | Dataset | Years |
|---|---|---|
| `ntl_sum_YYYY`, `ntl_mean_YYYY` | VIIRS VNL v2 annual, `NOAA/VIIRS/DNB/ANNUAL_V21` + `_V22`, band `average_masked` (setting) | 2013–2021 + 2022–latest |
| `pop_sum_YYYY` | WorldPop GP 100 m, `WorldPop/GP/100m/pop` (country `BOL`) | 2000–2020 |
| `pop25_sum_YYYY` | WorldPop R2025A 100 m, `WorldPop/GP/100m/R2025A/v1/pop` (country `BOL`) | 2015–2030 |

**Steps:**

1. Upload `bolivia343_clean_shp.zip`: Code Editor > Assets > NEW > Shape files. The GEE uploader accepts Shapefile or CSV, not a GeoJSON file.
2. Set `ASSET` (and `PROJECT` in Python).
3. Run, then start or monitor the Drive export.

**Notes:**

- Years are read from the collections at run time, so new VIIRS years are picked up automatically.
- **Which WorldPop to use.** The catalog marks `WorldPop/GP/100m/pop` as deprecated and superseded by R2025A. R2025A is settlement-constrained and adjusted to national totals, so it uses a different method. The templates export both under different prefixes; don't splice them into one series. Either can be switched off.
- **`average_masked` vs `average`.** `average_masked` sets unlit background (and fires/outliers) to 0 rather than masking it. Means therefore include those zeros, which gives the mean over each unit's land area. Set `NTL_BAND = 'average'` for unfiltered radiance.
- **Pixel weighting.** Reducers run at each dataset's native resolution (~463.8 m VIIRS, ~92.8 m WorldPop) with GEE's default weighted reducers. Each pixel counts by the fraction of it inside the unit, and pixels at least ~0.4% inside are included ([reduceRegion guide](https://developers.google.com/earth-engine/guides/reducers_reduce_region)). Border pixels are therefore split between neighbours, not double-counted.
- **Small units are fine.** The smallest unit, Tito Yupanqui (12.9 km²), still holds ~60 VIIRS pixels and ~1,500 WorldPop pixels.
- **Not tested on GEE.** The templates were checked for syntax only (`node --check`, `py_compile`) and were not run on GEE. Dataset IDs, bands and year ranges were checked against the GEE catalog.

## 8. Limitations

- The fact sheet notes that boundary disputes persist in almost every municipality. These are the latest official limits, not settled ones.
- Water bodies are excluded by design. If a variable should include them, such as total area for a density, use the official surface area instead of `area_km2`.
