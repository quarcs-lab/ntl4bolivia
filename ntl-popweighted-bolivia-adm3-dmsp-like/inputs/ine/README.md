# INE inputs: census and department GDP (obtained 2026-12-02; v3.0 additions the same day)

Raw inputs of `../../build_bolivia343_benchmarks.py`. Everything here comes from Bolivia's Instituto
Nacional de Estadística (INE). INE data are public; cite INE.

## `gdp/`: department GDP at constant 1990 prices (committed)

These are ten Excel tables downloaded from INE's *Producto Interno Bruto Departamental* page:
<https://www.ine.gob.bo/index.php/estadisticas-economicas/pib-y-cuentas-nacionales/producto-interno-bruto-departamental/producto-interno-bruto-departamental/>

| file | table |
|---|---|
| `010101.xlsx` … `090101.xlsx` | Cuadro Nº 0X.01.01, *<DEPARTMENT>: Producto Interno Bruto a precios constantes, según actividad económica, 1988–2024*, thousands of bolivianos of 1990, departments 01 Chuquisaca … 09 Pando |
| `100101.xlsx` | Cuadro Nº 10.01.01, *Bolivia: Producto Interno Bruto, según departamento, 1988–2024*. Used only to cross-check the nine tables |

2017–2024 are marked preliminary, "(p)". In a department table, a blank activity cell means the activity
does not exist there (La Paz has no hydrocarbons), and the build reads it as zero.

## `census/`: municipal census tables (committed)

Each table has one row per municipality.

| file | census | geography | how it was obtained |
|---|---|---|---|
| `cpv1992_population_by_municipio339_redatam.csv` | 1992 | 339 units, old code list | INE REDATAM web server, base `PHCCEN92ESP`: Frecuencias → De Personas, `PERSONA.SEXO`, area break `MUNIC`. Read off the result page |
| `cpv1992_electricity_by_municipio339_redatam.csv` | 1992 | same | same base, Frecuencias → De Vivienda, `VIVIENDA.ALUMBRA` ("Tiene energía eléctrica": Sí / No) |
| `cpv2001_population_by_municipio339_redatam.csv` | 2001 | 339 units, old code list | base `CPV2001COM`, `PERSONA.SEXO` by `MUNIC`. Used only to validate the 343-unit 2001 base and to derive the 1992 bridge |
| `cpv2001_343m_population_electricity.csv` | 2001 | **343 units** | INE base "CPV2001 343M", read by `../../tools/redatam_counts.py`: persons, and `V15` "¿Usa energía eléctrica para alumbrar?" (5 = Sí, 6 = No) |
| `cpv2012_343m_population_electricity.csv` | 2012 | **343 units** | INE base "CPV2012 343M", read the same way: persons, and `P11` "¿De dónde proviene la energía eléctrica?" (1 grid, 2 generator, 3 solar, 4 other, 5 none) |
| `cpv2024_population_by_municipio_redatam.csv` | 2024 | 343 units | REDATAM base `PHCCEN24ESPV1`, `PERSONA.SEXO` by `MUNIC` |
| `cpv2024_electricity_by_municipio_redatam.csv` | 2024 | 343 units | same base, `VIVIENDA.ALUMBRA` ("¿De dónde proviene la energía eléctrica…?", the same 5 categories as 2012) |
| `cpv2001_343m_households_assets.csv` | 2001 | **343 units** (v3.0) | INE base "CPV2001 343M", read by `../../tools/redatam_households.py`: households (`V15` answered) and the number holding each asset (radio, TV, bicycle, motorcycle, vehicle, fridge, phone) or housing condition (floor, walls, roof, water source and distribution, toilet, sewage, cooking fuel, kitchen, tenure, urban), plus crowding. Variable widths come from the base's own `.dicX` |
| `cpv2012_343m_households_assets.csv` | 2012 | **343 units** (v3.0) | INE base "CPV2012 343M", the same reader (households: `P11` answered); computer and internet in place of the fridge |
| `cpv2024_housing_by_municipio_redatam_long_A.csv` | 2024 | 343 units + a national block (v3.0) | REDATAM base `PHCCEN24ESPV1`, Frecuencias → De Vivienda by `MUNIC`, long format (`variable`, `ine_mun_id`, `category`, `cases`): `V3` walls, `V5` roof, `V6` floor, `V7` water source, `V8` water distribution, `V9` electricity (its "Total" = households), `V10` cooking fuel. Read off the result page |
| `cpv2024_housing_by_municipio_redatam_long_B.csv` | 2024 | same (v3.0) | same base: `V12` kitchen, `V15` toilet, `V16` sewage, `V17` tenure, `V18.1`–`V18.3` and `V18.6` (bicycle, motorcycle, vehicle, fridge), `V19.1`–`V19.4` (radio, TV, computer, …), `INET` internet, `FONO` phone |

REDATAM server: <https://redatam.ine.gob.bo/>. Result tables were read from the rendered page; nothing
was downloaded from it. REDATAM omits categories with zero cases, so the 2024 long tables have no zero
rows; the build splits the national block from the municipal rows by position, after the first
"Total" row that follows the last municipality.

**The asset index (v3.0)** is built by `build_bolivia343_benchmarks.py` (section 5) from the items
worded alike in all three censuses: TV, vehicle, motorcycle, bicycle, earth floor, brick or block
walls, straw roof, piped network water, water inside the dwelling, toilet, sewer, cooking with gas or
electricity, kitchen. Electricity is left out (it is a separate benchmark), and so are the phone items
(device in 2001, service later). Weights: the first principal component of the pooled 2001/2012/2024
shares; each census's own loadings must have a Tucker congruence of at least 0.95 with the pooled
ones (pre-registered; `AUDIT.md` §6.2.1). Output: `bolivia343_census_assets.csv`.

**National totals:**

| census | population | households (electricity universe) |
|---|---|---|
| 1992 | 6,420,792 | 1,444,817 |
| 2001 | 8,274,325 | 1,977,665 answering |
| 2012 | 10,059,856 | — |
| 2024 | 11,365,333 | 3,623,711 |

The build script asserts each of the four population totals.

**INE code renumbering.** The 1992 and 2001 online bases use INE's older code list, in which seven
units carry different codes than in 2024:

| old code | municipality | 2024 code |
|---|---|---|
| 020203 | Chua Cocani | 020206 |
| 020204 | Huarina | 020203 |
| 020205 | Santiago de Huata | 020204 |
| 020206 | Huatajata | 020205 |
| 071103 | San Ramón | 071105 |
| 071104 | San Julián | 071103 |
| 071105 | San Antonio de Lomerío | 071104 |

This was verified by matching names within each department, and since v3.0 the build re-checks it on
every run: each pair's 1992 and 2024 names must agree (`AUDIT.md` §6.3, B1). A further 35 units carry updated official
names under the same code, for example Muyupampa → Villa Vaca Guzmán and Independencia → Ayopaya.

## `raw/`: REDATAM archives (NOT committed; git-ignored, 1.4 GB with extractions)

| file | source | size | SHA-256 |
|---|---|---|---|
| `CPV2001_343M.rar` ("CPV2001 343M.rar") | <https://nube.ine.gob.bo/index.php/s/3X9rZTENwQknVTP/download> | 118,421,806 B | `e5c7d491ca20db76e9a6e8265b19017a356ab84fbc38b074b7f195cacb917023` |
| `CPV2012_343M.rar` ("CPV2012 343M.rar") | <https://nube.ine.gob.bo/index.php/s/46UABj4SVDuhK7a/download> | 172,483,210 B | `a2e3992af17db4f6c8d69e48009bb449eac4d4989e2e63783526baf52da19840` |

Both are linked from INE's census page (<https://www.ine.gob.bo/index.php/censos-y-banco-de-datos/censos/>)
as "Censo … Base REDATAM (343 Municipios)". To rebuild:
1. Extract them with `bsdtar -xf` into `raw/x2001/` and `raw/x2012/`.
2. Rename the folders to `cpv2001_343m/` and `cpv2012_343m/`.
3. Run, from the pipeline folder:

```
~/miniforge3/bin/python tools/redatam_counts.py inputs/ine/raw/x2001/cpv2001_343m/baser 2001 inputs/ine/census/cpv2001_343m_population_electricity.csv
~/miniforge3/bin/python tools/redatam_counts.py inputs/ine/raw/x2012/cpv2012_343m/baser 2012 inputs/ine/census/cpv2012_343m_population_electricity.csv
~/miniforge3/bin/python tools/redatam_households.py inputs/ine/raw/x2001/cpv2001_343m/baser 2001 inputs/ine/census/cpv2001_343m_households_assets.csv
~/miniforge3/bin/python tools/redatam_households.py inputs/ine/raw/x2012/cpv2012_343m/baser 2012 inputs/ine/census/cpv2012_343m_households_assets.csv
```

`redatam_households.py` reproduces the household totals and the electrified households of the two
`*_population_electricity.csv` files exactly, which ties it to the reader validated in `../../AUDIT.md` §2.

The CRAN package `redatamx` 1.3.0 opens these bases but crashes on every query on macOS, which is why
`redatam_counts.py` reads the files directly. The decoding is validated in `../../AUDIT.md` §2.

## SHA-256 of the committed inputs

```
bb9ae5570780003f604a4419f0d61940506cdbd170306cc19f03ab93fa21b423  gdp/010101.xlsx
986c5c40dacbc3b0b1677ff67eabdd9b4a61946314abacc9b1d94775febd33bc  gdp/020101.xlsx
0241fa7f37ccfbefed82c493f8d4069c555b3e04b0df06148995ae56d86489fb  gdp/030101.xlsx
255e26d177c5583336566ffa16216c431b02b33cbaadb7574f7ba56bbb559193  gdp/040101.xlsx
8762f374ac9e0dc15c34751b87de07a000317c815c78cc28478c6b07a6eaa5e1  gdp/050101.xlsx
cf4b2d5c4271c3f15ae0bc773956ecc18fab31dc786a2fdf228221fa1f85fc33  gdp/060101.xlsx
88e140fc49840b54b2abfff6ad5b6dbf64fefc09f57310d85a794cc551e821d9  gdp/070101.xlsx
3fc1d5616e6e2808eb37b598f4c0964a56b681d15323e4b1365969ece9cf19bb  gdp/080101.xlsx
7cd3798bb3a8e57eec25f80019643f372e728b1528d84c79bbf51526ddceb864  gdp/090101.xlsx
1d9d531271c804cc4fc6c57aa23134526684169512d62957f299403f20875375  gdp/100101.xlsx
cd95ea9f1fc2af32962776c0078a7f34e224cc8c4645d3b685688d0862ae569a  census/cpv1992_electricity_by_municipio339_redatam.csv
83a9190bbbdac038d0230879bc504126470931f08fb3812b8e2ecec026b99bdc  census/cpv1992_population_by_municipio339_redatam.csv
c20dd408a3cce092312077233a8c6aaf01b0977a2570e64a2d9b1068ed464a14  census/cpv2001_343m_population_electricity.csv
bbc6b5f583406b0c1ed92e1da9a7acc034b3db5358ae7225d228b7ffb3c6b1f2  census/cpv2001_population_by_municipio339_redatam.csv
95ddbce3f1ee67a45910d723c09aaa3e4a8408bac97e05c9dffcbde6afe23e10  census/cpv2001_343m_households_assets.csv
818fcdd558bd8633b64b45455e3aa88b76559c99b05a3de9880b534409281dc5  census/cpv2012_343m_households_assets.csv
eb019585bc8fc51816b448ba7e9edd44ad228579a14c0f531d660a7088e524b1  census/cpv2012_343m_population_electricity.csv
8beefac808ce9ae24d76b6910194c484e41e53b7d56debe677a2dc00dd55e996  census/cpv2024_electricity_by_municipio_redatam.csv
de0431d961e22537be8828273d3658bc28f474a4a884ec95d4ea5e4b203d320e  census/cpv2024_housing_by_municipio_redatam_long_A.csv
0d79734bba7e8c1f84f30b92e4174cd29f44d4d678adf9701c4f58d5f52aa2d0  census/cpv2024_housing_by_municipio_redatam_long_B.csv
cb054f0185338132b32dc97e1db2a8fea33948038edc0b8621fecf4051503386  census/cpv2024_population_by_municipio_redatam.csv
```
