# Inputs downloaded for v1.1

v1.0 used only files already in the repository (`rasters/`, the published panels, the census
tables). v1.1 adds two downloaded inputs (PREREGISTRATION Amendment 3). Both are checked against
the SHA-256 below before use. Step 1 checks WorldPop; step 7 checks the crops against
`cheng_monthly/SHA256SUMS`.

## `worldpop/bol_pop_2024_CN_100m_R2025A_v1.tif`

The population weights of the population-weighted mean (`ntl_pw_rh`). It is the same grid as the
published panels' weight, there read through Earth Engine (`WorldPop/GP/100m/R2025A/v1/pop`).

| | |
|---|---|
| source | WorldPop, Global 2015–2030, R2025A v1, constrained, 100 m (3″), Bolivia, 2024 |
| URL | https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2024/BOL/v1/100m/constrained/bol_pop_2024_CN_100m_R2025A_v1.tif |
| DOI | https://doi.org/10.5258/SOTON/WP00839 |
| licence | CC BY 4.0 |
| size | 28,811,649 bytes |
| SHA-256 | `1c681661e0a41fc1e92e4d96d9a9c36db4307c900061c4fb47f1268cfec37d82` |
| grid | 14,628 × 15,873 pixels, origin (−69.644167, −9.67), 0.000833° (3″), EPSG:4326 |
| downloaded | 2026-12-03 |

To fetch it again:

```sh
curl -o inputs/worldpop/bol_pop_2024_CN_100m_R2025A_v1.tif \
  https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2024/BOL/v1/100m/constrained/bol_pop_2024_CN_100m_R2025A_v1.tif
shasum -a 256 inputs/worldpop/bol_pop_2024_CN_100m_R2025A_v1.tif
```

## `cheng_monthly/`: Cheng et al.'s monthly reconstruction, January–March 2011 and 2012

These files are the input of check CM (step 7). Cheng et al.'s released files contain no
reconstructed 2012 or 2013 year. Their released monthly reconstruction runs from April 1992 to
March 2012, so January–March 2012 is the only released reconstruction after 2011.

| | |
|---|---|
| source | Cheng, Zhou and Li (2026), HKU Data Hub, https://doi.org/10.25442/hku.31321315.v2 |
| licence | CC BY 4.0 |
| archives | `2011.zip` (figshare file 61858504, 3,162,963,435 bytes) and `2012.zip` (figshare file 61858477, 2,063,004,603 bytes) |
| members read | `2011/SVDNB_npp_simulated_201101..03.tif`, `2012/SVDNB_npp_simulated_201201..03.tif` |
| bytes transferred | the six members only, 1,594,373,036 bytes compressed (each 256.99–276.76 MB), by HTTP range requests |
| kept | the Bolivia window of each member: `cheng_simulated_bolivia_YYYYMM.tif`, float32, deflate, 0.83–0.92 MB each |
| window | columns 26,485–29,411, rows 20,321–23,498 of the global 15″ grid (2,927 × 3,178 pixels), identical to the VIIRS-like rasters' grid |
| units | nW/cm²/sr |
| fetched | 2026-12-03 |

- **Checksums.** `fetch_log.json` records, for each member: the zip, the member's CRC-32 (checked
  by Python's `zipfile` while streaming), its compressed and uncompressed size, the global grid,
  the window, and the crop's minimum, maximum, mean and SHA-256. `SHA256SUMS` lists the crops.
- **Temporary files.** The full members (about 290–310 MB each, uncompressed) were streamed to a
  temporary folder outside the repository, cropped and deleted.

To fetch them again (about 30 minutes here; needs about 320 MB of temporary space):

```sh
cd inputs/cheng_monthly
uv run --project ../.. python -I fetch_cheng_monthly.py /path/to/empty/tmpdir
shasum -a 256 -c SHA256SUMS
```

`httprange.py` gives the fetcher a seekable file over HTTP range requests, so `zipfile` reads only
the central directory and the six members. It re-resolves figshare's signed download URL when one
expires.
