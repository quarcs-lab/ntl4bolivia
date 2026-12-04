# Boundary inputs: the 343 units (copied 2026-12-02)

These are the files behind the Earth Engine table asset `projects/ee-carlosmendez777/assets/bolivia/bolivia343`,
which every statistic of the panel is reduced over. They are byte copies of `bolivia343/` in the
repository `quarcs-lab/data-quarcs` (commit `39a5a9c`, 2026-12-01), where the boundaries were cleaned
and checked before upload. They are included here, and in the data package, so the geometry's
provenance can be verified without access to that repository.

| file | what it is | SHA-256 |
|---|---|---|
| `bolivia343.geojson` | **The source**: SDSN Bolivia (2025), *Límites Municipales Bolivia 2025*, 343 units, EPSG:4326. Never modified | `19c2f1a4470b0f5642dd78850079d996593a5af64022db764f85a49391a959e3` |
| `clean_bolivia343.py` | The cleaning pipeline and its checks: validity, overlaps, three artifact fixes, densified long edges, INE codes | `697c9d9bd1e9cea972c46154a2297de3d8b2f3b8817acbe429d5254af3a2967d` |
| `QA_REPORT.md` | What was checked and changed, with the results | `b21ed628bcc9cac083e3b708b31591f1420155bd4d09978bb610af79d6ae96a3` |
| `ine_cpv2024_municipio_tioc_codes.csv` | INE's official 2024 list of the 343 codes and names, used to set and verify `ine_mun_id` | `2fe1bbd65c5319592c1e3458088b002786c1c51e0a1f8e28f73e4a2e19d93a6b` |
| `bolivia343_clean_shp.zip` | **The file uploaded to Earth Engine** on 2026-12-01 as `bolivia/bolivia343` (Shapefile, UTF-8) | `aa9476128d788166766657f7e0aaf4162f6e6e1f69ce5ccbbfb2568ac9b446e0` |

**Re-running the cleaning.** Run `python clean_bolivia343.py` in this folder (geopandas ≥ 0.14, shapely
≥ 2.0, pyogrio).
- Step 5 also builds a crosswalk to the 339-unit geography. It reads `../bolivia339/bolivia339.geojson`,
  which is not included: the crosswalk is not used by this panel, whose 2001 and 2012 census figures
  come from INE's own 343-unit tabulations.
- Without that file, the cleaning can be compared output by output with the shipped zip instead.

**Unit types.** The `unit_type` field types the units from labels in their names: 336
municipalities, 4 indigenous autonomies built on a municipality, and 3 TIOCs. INE's own list counts 335
municipios and 8 TIOCs, so one autonomy whose name carries no label is typed `municipality`
(`QA_REPORT.md`, field table). The panel retypes that unit, Uru Chipaya (`040903`), from INE's list as
`indigenous_autonomy` (v3.0, DECISIONS D40), so its `unit_type_code` counts 335 / 5 / 3.

**License.** Read on 2026-12-02 (QUALITY L17): SDSN Bolivia's own page offers the boundary file for
"libre uso público con fines académicos y técnicos" with a mandatory citation, and the `geo4bolivia`
data license gives CC BY 4.0. Cite SDSN Bolivia (2025). The fact sheet
(*Ficha-Limites-municipales.pdf*) is in the source repository and is not redistributed here.
