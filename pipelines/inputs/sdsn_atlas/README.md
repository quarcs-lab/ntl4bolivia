# SDSN Atlas ODS 2026 inputs (copied 2026-12-02)

**What:** all 16 tables of the *Atlas de los ODS en Bolivia 2026* (SDSN Bolivia), one row per unit and
nominal point (stored as 2012 and 2024), for the same 343 municipalities and indigenous autonomies as
the panel, each with its Frictionless data package descriptor (`*_datapackage.json`): the overview table
`sdg` (the composite IDS and urbanization) and one table per goal (`sdg01`–`sdg11`, `sdg13`,
`sdg15`–`sdg17`).

**Source:** copied unchanged from the owner's Geo Development Observatory of Bolivia, repository
`quarcs-lab/gdo4bolivia` (local clone `geo4bolivia`), commit `2c8f230fb59352bd842fdd7624a4a4fd2e584907`
(2026-11-27): `data/<table>/map343/<table>.csv` and `data/<table>/datapackage.json`. All 32 files were
compared byte for byte with that commit on 2026-12-02. That repository's `LICENSE-DATA` states that the
Atlas data are licensed by SDSN Bolivia under CC BY 4.0. No download was made.

**License and citation:** CC BY 4.0, licensed by SDSN Bolivia (the `geo:license` field of each
descriptor). Cite the Atlas as: Andersen, L. E., & Argandoña, F. (2026). *Atlas de los ODS en Bolivia
2026: Brechas y tendencias del desarrollo sostenible en las Entidades Territoriales Autónomas,
2012–2024.* La Paz: Universidad Privada Boliviana, SDSN Bolivia. <https://atlasods.sdsnbolivia.org/>

## How the build uses them

`build_bolivia343_benchmarks.py`, section 6, writes `bolivia343_sdsn_atlas_benchmarks.csv`: 68
indicators × 343 units × 2 points = 46,648 rows (346 values missing in the source). The design of the
validation that uses them was written down before it ran (`../../AUDIT.md` §6.2, amendment 5;
DECISIONS D45).
- **Join on `geo_id`, never on `mun_id`.** The Atlas's `geo_id` is the panel's (343 of 343 match, and
  the names agree), but its `mun_id` carries INE's *pre-2024* codes for the seven renumbered units
  (`../ine/README.md`). The build asserts 343 units per indicator and point, and no duplicates.
- **Every indicator is classified, or the build stops.** The Atlas has 81 indicators and the IDS:
  - **kept, 67 benchmarks:** every indicator that measures the municipality itself, 38 from the 2012
    and 2024 censuses (`kind = census`) and 29 from administrative records (`administrative`);
  - **kept, reported separately:** the IDS (`index_sdg`, `kind = composite`). It combines all 81
    indicators, the satellite-based ones included, so it is **not independent of satellite data** and
    is never counted among the benchmarks;
  - **excluded, 14:** 7 satellite-based, 1 built on an undocumented municipal GDP model, and 6 modelled
    indicators whose municipal values vary only through urbanization or spread a department survey
    rate (second table below).
- **Expected signs, fixed before testing:** + where a higher value means better conditions, − for
  deprivation, 0 where there is no prior (38 signed benchmarks, 29 unsigned).
- **The year trap.** The Atlas stores every value at a nominal 2012 or 2024, but many describe other
  years: the electricity-metering indicators (Ministry of Hydrocarbons and Energy) describe 2016 and
  2024, and several are three-year averages. Each benchmark row carries the descriptor's
  `geo:reference_years` (`ref_period`, `ref_start`, `ref_end`, `ref_year`), and light is averaged over
  those years, never matched to the stored year.
- Indicators built partly from electrification (the poverty indices, basic services) overlap the
  census electricity benchmark; their `family` says so.
- `urbanization` (table `sdg`, 2024 only) is not a benchmark: the validation uses it as a control.

Titles are the descriptors' own (`title` of each field); the reference years are their
`geo:reference_years`.

## The 68 indicators kept

| indicator | table | title | kind | family | sign | source | reference years (2012 slot; 2024 slot) |
|---|---|---|---|---|---|---|---|
| `index_sdg` | `sdg` | Sustainable Development Index, IDS (0-100) | composite | composite: all 15 goals | + | Atlas (81 indicators) | ~2012; ~2024 |
| `sdg1_2_mpi` | `sdg01` | Multidimensional poverty index (0-1) | census | poverty (includes electricity) | − | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg1_4_nbi` | `sdg01` | Unsatisfied basic needs (% of population) | census | poverty (includes electricity) | − | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg1_4_ssb` | `sdg01` | Access to the 3 basic services (% of households) | census | basic services (includes electricity) | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg1_4_eep` | `sdg01` | Energy poverty (% of dwellings) | administrative | electricity metering | − | electricity meters, Ministry of Hydrocarbons and Energy | 2016; 2024 |
| `sdg2_3_pac` | `sdg02` | Agricultural production (t per person per year) | administrative | agriculture | 0 | agricultural statistics (SIIP) | average 2013–2015; average 2022–2024 |
| `sdg2_3_rpa` | `sdg02` | Agricultural yield (t per ha per year) | administrative | agriculture | 0 | agricultural statistics (SIIP) | average 2013–2015; average 2022–2024 |
| `sdg2_5_idp` | `sdg02` | Agricultural diversification index (0-1) | administrative | agriculture | 0 | agricultural statistics (SIIP) | average 2013–2015; average 2022–2024 |
| `sdg3_1_cpp` | `sdg03` | Births attended by skilled health personnel (%) | census | health | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg3_3_vih` | `sdg03` | HIV incidence (per million people) | administrative | health | 0 | case notifications, Ministry of Health | average 2011–2013; average 2022–2024 |
| `sdg3_3_tub` | `sdg03` | Tuberculosis incidence (per 100,000 people) | administrative | health | 0 | case notifications, Ministry of Health | average 2011–2013; average 2022–2024 |
| `sdg3_3_vec` | `sdg03` | Vector-borne disease index (0-1) | administrative | health | 0 | case notifications, Ministry of Health | average 2011–2013; average 2022–2024 |
| `sdg3_7_tfa` | `sdg03` | Mean parity of adolescent women 15-19 (children per woman) | census | health | − | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_1_asm` | `sdg04` | Secondary-school dropout rate, girls (%) | administrative | education | − | education statistics (SIE), Ministry of Education | average 2012–2014; average 2022–2023 |
| `sdg4_1_ash` | `sdg04` | Secondary-school dropout rate, boys (%) | administrative | education | − | education statistics (SIE), Ministry of Education | average 2012–2014; average 2022–2024 |
| `sdg4_2_tam` | `sdg04` | Pre-school attendance, girls 4-5 (%) | census | education | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_2_tah` | `sdg04` | Pre-school attendance, boys 4-5 (%) | census | education | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_3_aem` | `sdg04` | Years of education, women 25-35 | census | education | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_3_aeh` | `sdg04` | Years of education, men 25-35 | census | education | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_3_esm` | `sdg04` | Higher education, women 19+ (%) | census | education | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_3_esh` | `sdg04` | Higher education, men 19+ (%) | census | education | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_6_alf` | `sdg04` | Literacy rate, 15+ (%) | census | education | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg4_10_pci` | `sdg04` | Qualified teachers, initial level (%) | administrative | education | + | Ministry of Education | average 2012–2014; average 2022–2024 |
| `sdg4_10_pcs` | `sdg04` | Qualified teachers, secondary level (%) | administrative | education | + | Ministry of Education | average 2012–2014; average 2022–2024 |
| `sdg5_1_pga` | `sdg05` | Gender parity in secondary dropout (boys/girls) | administrative | gender | 0 | education statistics (SIE), Ministry of Education | average 2012–2014; average 2022–2024 |
| `sdg5_1_pgm` | `sdg05` | Gender parity in multidimensional poverty (male/female head) | census | gender | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg5_1_pge` | `sdg05` | Gender parity in years of education, 25-35 (women/men) | census | gender | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg5_1_pgp` | `sdg05` | Gender parity in labour-force participation (women/men) | census | gender | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg5_4_phc` | `sdg05` | Gender parity in domestic and care work, 15-24 (men/women) | census | gender | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg5_5_acm` | `sdg05` | Women among elected councillors (%) | administrative | gender | 0 | Electoral Atlas (OEP) | 2015; 2021 |
| `sdg6_1_cap` | `sdg06` | Drinking-water coverage (% of population) | census | water and sanitation | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg6_2_cas` | `sdg06` | Sanitation coverage (% of population) | census | water and sanitation | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg6_3_tar` | `sdg06` | Wastewater treated (%) | administrative | water and sanitation | + | water regulator (AAPS) | 2013; 2024 |
| `sdg7_1_cep` | `sdg07` | Residential electricity consumption (kWh per person per year) | administrative | electricity metering | + | electricity meters, Ministry of Hydrocarbons and Energy | 2016; 2024 |
| `sdg7_1_cae` | `sdg07` | Electricity coverage (% of population) | census | electrification | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg7_1_mcc` | `sdg07` | Residential meters with zero consumption for 6+ months (%) | administrative | electricity metering | − | electricity meters, Ministry of Hydrocarbons and Energy | 2016; 2024 |
| `sdg7_1_elc` | `sdg07` | Clean cooking energy (% of population) | census | energy | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg8_5_tgm` | `sdg08` | Labour-force participation rate, women 14+ (%) | census | work | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg8_5_tgh` | `sdg08` | Labour-force participation rate, men 14+ (%) | census | work | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg8_6_etm` | `sdg08` | Young women not in education or the labour force, 15-24 (%) | census | work | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg8_6_eth` | `sdg08` | Young men not in education or the labour force, 15-24 (%) | census | work | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg8_9_pot` | `sdg08` | Employment in tourism-related activities (%) | census | work | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg8_10_dsb` | `sdg08` | Financial access points (per 100,000 people) | administrative | finance | + | financial regulator (ASFI) | 2012; 2024 |
| `sdg9_1_vpc` | `sdg09` | Trunk roads crossing the municipality (number) | administrative | infrastructure | 0 | road administration (ABC) | 2012; 2024 |
| `sdg9_8_ci` | `sdg09` | Internet access, fixed or mobile (% of households) | census | connectivity | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg9_8_drb` | `sdg09` | Mobile base stations (per 1,000 people) | administrative | connectivity | + | telecom regulator (ATT) | 2012; 2024 |
| `sdg9_8_tfc` | `sdg09` | Fixed or mobile telephone (% of households) | census | connectivity | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg10_2_esp` | `sdg10` | Population that does not speak Spanish (%) | census | language | − | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg10_2_pel` | `sdg10` | Parity of multidimensional poverty by ethnicity and language (non-indigenous/indigenous) | census | inequality | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg10_2_mre` | `sdg10` | Parity of multidimensional poverty by migration (non-migrant/migrant) | census | inequality | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg10_2_tpm` | `sdg10` | Parity of multidimensional poverty for older people (younger/older head) | census | inequality | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg10_2_gip` | `sdg10` | Gini coefficient of multidimensional poverty (0-1) | census | inequality | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg10_4_gin` | `sdg10` | Gini coefficient of years of education, 25-65 (0-1) | census | inequality | 0 | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg11_1_thm` | `sdg11` | Overcrowded households (%) | census | housing | − | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg11_1_ssb` | `sdg11` | Households without a toilet (%) | census | housing | − | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg11_1_ava` | `sdg11` | Adequate housing (% of dwellings) | census | housing | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg11_2_atc` | `sdg11` | Public-transport seats (per 1,000 people) | administrative | urban services | + | vehicle fleet (INE) | 2012; 2024 |
| `sdg11_6_ipr` | `sdg11` | Public spending on solid waste (Bs per person per year) | administrative | urban services | + | municipal budgets (Fundación Jubileo) | average 2012–2014; average 2022–2024 |
| `sdg11_6_srr` | `sdg11` | Solid-waste collection (% of dwellings) | census | urban services | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg13_1_fec` | `sdg13` | Families affected by extreme climate events (%) | administrative | climate | 0 | civil defence (VIDECI) | average 2011–2013; average 2021–2023 |
| `sdg13_2_ect` | `sdg13` | CO2 emissions from transport (t per person per year) | administrative | transport | + | vehicle fleet and fuel sales | 2015; 2024 |
| `sdg15_1_sap` | `sdg15` | Area declared protected (%) | administrative | land | 0 | protected areas (WCS; SDSN Bolivia) | 2012; 2025 |
| `sdg16_1_thp` | `sdg16` | Homicide rate (per 100,000 people) | administrative | institutions and violence | 0 | citizen-security observatory (OBSCD) | average 2017–2019; average 2022–2024 |
| `sdg16_6_cep` | `sdg16` | Budget execution (%) | administrative | institutions and violence | 0 | public finance (MEFP) | average 2011–2013; average 2021–2023 |
| `sdg16_7_tcs` | `sdg16` | Social conflicts (events per year) | administrative | institutions and violence | 0 | ACLED | average 2018–2020; average 2022–2024 |
| `sdg16_9_nic` | `sdg16` | Children under 5 in the civil registry (%) | census | institutions and violence | + | the 2012 and 2024 censuses (INE) | 2012; 2024 |
| `sdg17_1_iil` | `sdg17` | Municipal revenue from local sources (%) | administrative | public finance | + | public finance (MEFP) | average 2011–2013; average 2021–2023 |
| `sdg17_18_ipc` | `sdg17` | Public investment (Bs per person) | administrative | public finance | 0 | public finance (MEFP) | 2012; 2023 |

## The 14 indicators excluded

| indicator | table | title | why it is excluded |
|---|---|---|---|
| `sdg11_6_ica` | `sdg11` | PM2.5 concentration (µg/m³) | satellite (MODIS PM2.5) |
| `sdg13_1_icc` | `sdg13` | Climate-change vulnerability index (0-3) | satellite inputs (MapBiomas land cover and others) |
| `sdg13_2_epb` | `sdg13` | CO2 emissions from forest loss (t per person per year) | satellite (MapBiomas deforestation) |
| `sdg13_2_eci` | `sdg13` | CO2 emissions from fires (t per person per year) | satellite (GFED fires) |
| `sdg15_2_tpb` | `sdg15` | Forest loss rate (% per year) | satellite (MapBiomas forest loss) |
| `sdg15_5_pbd` | `sdg15` | Biodiversity loss from deforestation (index) | satellite (MapBiomas) |
| `sdg15_5_pbi` | `sdg15` | Biodiversity loss from fires (index) | satellite (MODIS burned area) |
| `sdg8_9_pbt` | `sdg08` | Tourism share of GDP (%) | municipal GDP model undocumented (AR-LAT) |
| `sdg2_2_smu` | `sdg02` | Obesity in women 15-49 (%) | modelled: varies only through urbanization (EDSA) |
| `sdg2_2_dcn` | `sdg02` | Chronic malnutrition in children under 5 (%) | modelled: varies only through urbanization (EDSA) |
| `sdg2_2_osn` | `sdg02` | Overweight in children under 5 (%) | modelled: varies only through urbanization (EDSA) |
| `sdg2_2_pam` | `sdg02` | Anaemia in women 15-49 (%) | modelled: varies only through urbanization (EDSA) |
| `sdg3_2_tmi` | `sdg03` | Infant mortality (per 1,000 live births) | modelled: a department survey rate distributed by census weights (EDSA) |
| `sdg3_2_tmn` | `sdg03` | Under-5 mortality (per 1,000 live births) | modelled: a department survey rate distributed by census weights (EDSA) |

## SHA-256

```
675179c3770f89429eb4df07b931434a869ad41b5810f3f786836dc05cc8b99c  sdg.csv
7f8a33b51175b3d7385f0d5df0577867c29340692ef7c95ec89055626b3668d1  sdg01.csv
d795c81eae9669e49948f377206cd31514b04ee54196ca97d6361e6de9251013  sdg01_datapackage.json
b420b4424168ae7aa01ec9459fb0ca39ee1de26f9a74f3fd0f87d2da35d9737a  sdg02.csv
662ba847647e837134f5a8b2ddd4007ca2d8397f61de147dedaa034147c9d053  sdg02_datapackage.json
7d62e22d91076d8a92cca9dfc473e5bc22de955a2236a96f7fc0f84a35638955  sdg03.csv
8450cb3e3adb418f56a852e8d9dcf5ecde9ba3a80a2ccda7a71581199b207abb  sdg03_datapackage.json
ec6337aa03675d01fd71a646c32b1863a62223611f35dc088f10afa943637bec  sdg04.csv
531e8cf62c756810bd99d3166621c26ebabf33541909463ed7c84c7563322c57  sdg04_datapackage.json
9656778805934ca5c60668035e20cf1cd3a6e4252b38d1346031c3e0fc4a4279  sdg05.csv
755a6ddffc157a50be47ce1dd40371571816abbda88f0b41d6781adf367ebe59  sdg05_datapackage.json
0649c3ef54b52f7a68ecc730537b5ca56c86cc884a06f59f46996dc32eae8c48  sdg06.csv
5d6c63811c906c3bcb7219de821415ce3e5b4a47625343fb354e8e986a216efb  sdg06_datapackage.json
354d245f78bd2df59b6c4a0845a80c40297ebdfe7271ff7b10df73a2d89ea1ad  sdg07.csv
c332a4fdcc367d2cef5312db6e7158b63fd4596e1c94775ac5c19485410e4e79  sdg07_datapackage.json
f6d659d0cd91b9da51f0239c0cefb9a2860ce8e93c442c0cb80cacff3a7a23e6  sdg08.csv
836380ee8dadbe21a8ab72cf6ed726b6534b009d2c346ca9e1eda0638947d016  sdg08_datapackage.json
7bda07e820a33d7bae0bd7ec6e71e4f167e0b667b071c255eb544695199774ba  sdg09.csv
458f26d07cc15dec9a4bca85e5c6b4e9760292c323c17b87bfaa15cff7c16fcf  sdg09_datapackage.json
88280b87d78a35099230f7952934ee871cdf7245a34ee3b0c817494290ab03ae  sdg10.csv
9892abd186030ed9b8bdbf4234204378fc88d0e7af8d8ee436f31c0aa0ebe514  sdg10_datapackage.json
84f901443b7411660fddc2f6c40ddb69b5c3808d01fb5d7b55e7ffd3c7dd00be  sdg11.csv
4008feca980bbee37d45cb968066f09310e1196ea86dd332617ffcff32a3f153  sdg11_datapackage.json
443f72527cf2abf504d1c7b9bad78b6fb013bf86ab74b05e4f488adb85c303d7  sdg13.csv
959712d834ac2d00487da07d8eb4f424e37e0d716a35cf0225bd66b0ca99dabd  sdg13_datapackage.json
b26627108fa688f51b12f4992cf18785e5c549ecd2c0e133352686f57469d2d5  sdg15.csv
54e4bcf7e0fd8700ad3f2b305f5a945dcbf6ce809c2e55b0d9bde2d43235dd61  sdg15_datapackage.json
aa426120612887cb679a8d647bfb0187742ab54312bf2db586bd448d8278e02a  sdg16.csv
7705f9e8a21d9fbf8384665b74ba368af35f9df01f3a6198ffaf3513e3b78436  sdg16_datapackage.json
5f096b67825df5f28b5afcf0886d3ae4b3c4188b21df4e0c71d23be102f1db00  sdg17.csv
bbeb9fa4279415101969d6063d6e6da63167d694d94f8e83ad6ac9aecc3b75a5  sdg17_datapackage.json
b8b2c6bb92f6f65fb7bf2bfaf19ea7f0c79d091d68bfcd70f35d68b3f4520ec2  sdg_datapackage.json
```
