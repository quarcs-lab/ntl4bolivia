# Inputs of the Bolivia 343 DMSP-like panel

Everything the build reads that is not produced by this pipeline, with its provenance. The owner chose **own
copies, with SHA-256** (DECISIONS D13), so the package stands alone.

| folder | what | origin |
|---|---|---|
| `boundaries/` | the SDSN Bolivia 2025 boundary source, its cleaning script and QA report, and the zip uploaded to Earth Engine as `bolivia/bolivia343` | copied unchanged from the VIIRS-like panel's inputs |
| `ine/` | INE census tables (1992, 2001, 2012, 2024) and the ten department-GDP workbooks; `raw/` is not committed | copied unchanged from the VIIRS-like panel's inputs |
| `sdsn_atlas/` | the SDSN *Atlas ODS 2026* tables used as benchmarks | copied unchanged from the VIIRS-like panel's inputs |
| `ee_diagnostics/` | the four Earth Engine diagnostic tables of this audit (H, N, F, V), the GAIA table (a copy), and the print-only probe of each unit's maximum DN | this audit, except the GAIA copy (`ee_diagnostics/README.md`) |
| `yardsticks/` | yardstick C of the switch tests: the VIIRS-like panel's light, version 3.1 | copied as text from the VIIRS-like panel's CSV twin (`yardsticks/README.md`) |

**The copies come from** the `gee` repository, `exports/ntl-popweighted-bolivia-adm3-viirs-like/inputs/`.
They are byte-identical to their originals, and so are the five benchmark files the build writes from them
(`../AUDIT.md` §2). The three sub-READMEs of `boundaries/`, `ine/` and `sdsn_atlas/` are copied unchanged too:
where they cite `AUDIT.md` §2 or §6, they mean the **VIIRS-like** panel's audit, which validated those
inputs.

## The freeze

The 62 input files copied before the rules were frozen are hashed together in `../AUDIT.md` §1.8:
`87d0c12cf48f7e0c2993007c75244fe45df5a83ee3fd97e86fd3eeb6419a0b1e`. The recipe: for each file under `inputs/`
outside `yardsticks/`, in sorted path order, feed the path (UTF-8) and then the file's binary SHA-256 into one
SHA-256. Files added after the freeze are left out: this README, `ee_diagnostics/README.md`, the four
`ee_diagnostics/diag_dmsplike_*` tables and the two `ee_diagnostics/probe_*` files. To check it, from the
pipeline folder:

```python
import hashlib, pathlib
late = {'inputs/README.md', 'inputs/ee_diagnostics/README.md'}
files = sorted(p for p in pathlib.Path('inputs').rglob('*') if p.is_file() and 'yardsticks' not in p.parts
               and str(p) not in late and not p.name.startswith(('diag_dmsplike_', 'probe_', '.')))
h = hashlib.sha256()
for p in files:
    h.update(str(p).encode()); h.update(hashlib.sha256(p.read_bytes()).digest())
print(len(files), h.hexdigest())   # 62 87d0c12cf48f7e0c2993007c75244fe45df5a83ee3fd97e86fd3eeb6419a0b1e
```

It reproduced on 2026-12-03, after every test had run.

## SHA-256 of every input file

Produced by the command below, never typed by hand (READMEs left out):

```sh
# from inputs/
find . -type f ! -name 'README.md' ! -name '.DS_Store' | LC_ALL=C sort | xargs shasum -a 256
```

```
b21ed628bcc9cac083e3b708b31591f1420155bd4d09978bb610af79d6ae96a3  ./boundaries/QA_REPORT.md
19c2f1a4470b0f5642dd78850079d996593a5af64022db764f85a49391a959e3  ./boundaries/bolivia343.geojson
aa9476128d788166766657f7e0aaf4162f6e6e1f69ce5ccbbfb2568ac9b446e0  ./boundaries/bolivia343_clean_shp.zip
697c9d9bd1e9cea972c46154a2297de3d8b2f3b8817acbe429d5254af3a2967d  ./boundaries/clean_bolivia343.py
2fe1bbd65c5319592c1e3458088b002786c1c51e0a1f8e28f73e4a2e19d93a6b  ./boundaries/ine_cpv2024_municipio_tioc_codes.csv
375423765b8cb160e3596d9edf4ee46527caf326e790bed1106f176842cf4534  ./ee_diagnostics/diag_dmsplike_bolivia343_F_fire.csv
68d6860849b55e227e0d9623928973a51be07f39e8749a628517363ddb33ddf7  ./ee_diagnostics/diag_dmsplike_bolivia343_H_hist.csv
6368c91d352c23279298d1ad64d41f81ed7df36c5fa078461898536e6085a535  ./ee_diagnostics/diag_dmsplike_bolivia343_N_nonres.csv
3bbfec33c6fd4408ef1caaac764e470129ab404d57352c65326408392e0c114a  ./ee_diagnostics/diag_dmsplike_bolivia343_V_vnl.csv
a55c87f1b7d2c1289adeb623b4290b254b8c096a09b830a806cad5eae0f761cc  ./ee_diagnostics/diag_v3_bolivia343_D6_gaia.csv
741bd63632b8a04a29135e6bb812a1505108971fcad8fcfae70ff040cb93951f  ./ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.csv
3fc01a7d994055cf98aaba2c0f1b069dfec982e21138c6fe2c49c37557e789be  ./ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.txt
cd95ea9f1fc2af32962776c0078a7f34e224cc8c4645d3b685688d0862ae569a  ./ine/census/cpv1992_electricity_by_municipio339_redatam.csv
83a9190bbbdac038d0230879bc504126470931f08fb3812b8e2ecec026b99bdc  ./ine/census/cpv1992_population_by_municipio339_redatam.csv
95ddbce3f1ee67a45910d723c09aaa3e4a8408bac97e05c9dffcbde6afe23e10  ./ine/census/cpv2001_343m_households_assets.csv
c20dd408a3cce092312077233a8c6aaf01b0977a2570e64a2d9b1068ed464a14  ./ine/census/cpv2001_343m_population_electricity.csv
bbc6b5f583406b0c1ed92e1da9a7acc034b3db5358ae7225d228b7ffb3c6b1f2  ./ine/census/cpv2001_population_by_municipio339_redatam.csv
818fcdd558bd8633b64b45455e3aa88b76559c99b05a3de9880b534409281dc5  ./ine/census/cpv2012_343m_households_assets.csv
eb019585bc8fc51816b448ba7e9edd44ad228579a14c0f531d660a7088e524b1  ./ine/census/cpv2012_343m_population_electricity.csv
8beefac808ce9ae24d76b6910194c484e41e53b7d56debe677a2dc00dd55e996  ./ine/census/cpv2024_electricity_by_municipio_redatam.csv
de0431d961e22537be8828273d3658bc28f474a4a884ec95d4ea5e4b203d320e  ./ine/census/cpv2024_housing_by_municipio_redatam_long_A.csv
0d79734bba7e8c1f84f30b92e4174cd29f44d4d678adf9701c4f58d5f52aa2d0  ./ine/census/cpv2024_housing_by_municipio_redatam_long_B.csv
cb054f0185338132b32dc97e1db2a8fea33948038edc0b8621fecf4051503386  ./ine/census/cpv2024_population_by_municipio_redatam.csv
bb9ae5570780003f604a4419f0d61940506cdbd170306cc19f03ab93fa21b423  ./ine/gdp/010101.xlsx
986c5c40dacbc3b0b1677ff67eabdd9b4a61946314abacc9b1d94775febd33bc  ./ine/gdp/020101.xlsx
0241fa7f37ccfbefed82c493f8d4069c555b3e04b0df06148995ae56d86489fb  ./ine/gdp/030101.xlsx
255e26d177c5583336566ffa16216c431b02b33cbaadb7574f7ba56bbb559193  ./ine/gdp/040101.xlsx
8762f374ac9e0dc15c34751b87de07a000317c815c78cc28478c6b07a6eaa5e1  ./ine/gdp/050101.xlsx
cf4b2d5c4271c3f15ae0bc773956ecc18fab31dc786a2fdf228221fa1f85fc33  ./ine/gdp/060101.xlsx
88e140fc49840b54b2abfff6ad5b6dbf64fefc09f57310d85a794cc551e821d9  ./ine/gdp/070101.xlsx
3fc1d5616e6e2808eb37b598f4c0964a56b681d15323e4b1365969ece9cf19bb  ./ine/gdp/080101.xlsx
7cd3798bb3a8e57eec25f80019643f372e728b1528d84c79bbf51526ddceb864  ./ine/gdp/090101.xlsx
1d9d531271c804cc4fc6c57aa23134526684169512d62957f299403f20875375  ./ine/gdp/100101.xlsx
675179c3770f89429eb4df07b931434a869ad41b5810f3f786836dc05cc8b99c  ./sdsn_atlas/sdg.csv
7f8a33b51175b3d7385f0d5df0577867c29340692ef7c95ec89055626b3668d1  ./sdsn_atlas/sdg01.csv
d795c81eae9669e49948f377206cd31514b04ee54196ca97d6361e6de9251013  ./sdsn_atlas/sdg01_datapackage.json
b420b4424168ae7aa01ec9459fb0ca39ee1de26f9a74f3fd0f87d2da35d9737a  ./sdsn_atlas/sdg02.csv
662ba847647e837134f5a8b2ddd4007ca2d8397f61de147dedaa034147c9d053  ./sdsn_atlas/sdg02_datapackage.json
7d62e22d91076d8a92cca9dfc473e5bc22de955a2236a96f7fc0f84a35638955  ./sdsn_atlas/sdg03.csv
8450cb3e3adb418f56a852e8d9dcf5ecde9ba3a80a2ccda7a71581199b207abb  ./sdsn_atlas/sdg03_datapackage.json
ec6337aa03675d01fd71a646c32b1863a62223611f35dc088f10afa943637bec  ./sdsn_atlas/sdg04.csv
531e8cf62c756810bd99d3166621c26ebabf33541909463ed7c84c7563322c57  ./sdsn_atlas/sdg04_datapackage.json
9656778805934ca5c60668035e20cf1cd3a6e4252b38d1346031c3e0fc4a4279  ./sdsn_atlas/sdg05.csv
755a6ddffc157a50be47ce1dd40371571816abbda88f0b41d6781adf367ebe59  ./sdsn_atlas/sdg05_datapackage.json
0649c3ef54b52f7a68ecc730537b5ca56c86cc884a06f59f46996dc32eae8c48  ./sdsn_atlas/sdg06.csv
5d6c63811c906c3bcb7219de821415ce3e5b4a47625343fb354e8e986a216efb  ./sdsn_atlas/sdg06_datapackage.json
354d245f78bd2df59b6c4a0845a80c40297ebdfe7271ff7b10df73a2d89ea1ad  ./sdsn_atlas/sdg07.csv
c332a4fdcc367d2cef5312db6e7158b63fd4596e1c94775ac5c19485410e4e79  ./sdsn_atlas/sdg07_datapackage.json
f6d659d0cd91b9da51f0239c0cefb9a2860ce8e93c442c0cb80cacff3a7a23e6  ./sdsn_atlas/sdg08.csv
836380ee8dadbe21a8ab72cf6ed726b6534b009d2c346ca9e1eda0638947d016  ./sdsn_atlas/sdg08_datapackage.json
7bda07e820a33d7bae0bd7ec6e71e4f167e0b667b071c255eb544695199774ba  ./sdsn_atlas/sdg09.csv
458f26d07cc15dec9a4bca85e5c6b4e9760292c323c17b87bfaa15cff7c16fcf  ./sdsn_atlas/sdg09_datapackage.json
88280b87d78a35099230f7952934ee871cdf7245a34ee3b0c817494290ab03ae  ./sdsn_atlas/sdg10.csv
9892abd186030ed9b8bdbf4234204378fc88d0e7af8d8ee436f31c0aa0ebe514  ./sdsn_atlas/sdg10_datapackage.json
84f901443b7411660fddc2f6c40ddb69b5c3808d01fb5d7b55e7ffd3c7dd00be  ./sdsn_atlas/sdg11.csv
4008feca980bbee37d45cb968066f09310e1196ea86dd332617ffcff32a3f153  ./sdsn_atlas/sdg11_datapackage.json
443f72527cf2abf504d1c7b9bad78b6fb013bf86ab74b05e4f488adb85c303d7  ./sdsn_atlas/sdg13.csv
959712d834ac2d00487da07d8eb4f424e37e0d716a35cf0225bd66b0ca99dabd  ./sdsn_atlas/sdg13_datapackage.json
b26627108fa688f51b12f4992cf18785e5c549ecd2c0e133352686f57469d2d5  ./sdsn_atlas/sdg15.csv
54e4bcf7e0fd8700ad3f2b305f5a945dcbf6ce809c2e55b0d9bde2d43235dd61  ./sdsn_atlas/sdg15_datapackage.json
aa426120612887cb679a8d647bfb0187742ab54312bf2db586bd448d8278e02a  ./sdsn_atlas/sdg16.csv
7705f9e8a21d9fbf8384665b74ba368af35f9df01f3a6198ffaf3513e3b78436  ./sdsn_atlas/sdg16_datapackage.json
5f096b67825df5f28b5afcf0886d3ae4b3c4188b21df4e0c71d23be102f1db00  ./sdsn_atlas/sdg17.csv
bbeb9fa4279415101969d6063d6e6da63167d694d94f8e83ad6ac9aecc3b75a5  ./sdsn_atlas/sdg17_datapackage.json
b8b2c6bb92f6f65fb7bf2bfaf19ea7f0c79d091d68bfcd70f35d68b3f4520ec2  ./sdsn_atlas/sdg_datapackage.json
6657ba5b01d8e35b9f42be37989c2eb0313a42cfd44e62e4fa4d545920c0d895  ./yardsticks/viirs_like_v31_ntl.csv
```
