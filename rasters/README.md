# Annual night-light rasters of Bolivia, 1992–2024

These are the images the two NTL4Bolivia panels are built from: one GeoTIFF per year for each series,
cropped to the bounding box of Bolivia's 343 municipalities and indigenous territories (TIOC). The
pixel values are unchanged.

They feed the website's satellite views and are inputs for your own analysis. The notebook
[`05_zonal_statistics.ipynb`](https://colab.research.google.com/github/quarcs-lab/ntl4bolivia/blob/main/notebooks/05_zonal_statistics.ipynb)
uses them to compute zonal statistics with rasterio and exactextract, and checks the results against
the published panel.

## Files

| folder | file | values | grid |
| --- | --- | --- | --- |
| `viirs-like/` | `ntl_viirslike_bolivia_{year}.tif` | float32, radiance in nW/cm²/sr | 15″ (~464 m), 2,927 × 3,178 px |
| `dmsp-like/` | `ntl_dmsplike_bolivia_{year}.tif` | uint16, digital numbers (DN) | 30″ (~928 m), 1,464 × 1,589 px |

All the files share these properties:

- **33 years:** 1992–2024 for each series, 66 files in all.
- **Format:** Cloud-Optimized GeoTIFF, compressed with DEFLATE in 512-px tiles, with no overviews.
- **Coordinates:** EPSG:4326, on the source's own pixel grid.
- **Band:** a single band, named `y{year}`.
- **No nodata value:** no pixel is masked inside the box in any year (checked on every fetch), so every
  pixel is an observation, and 0 means dark.
- **Embedded tags:** each file records its year, units, source, licence and Earth Engine image.
- **Checksums:** every file's SHA-256 is in `SHA256SUMS`; the image behind every file is in
  `fetch_log.json`.

On the website the files sit at
`https://quarcs-lab.github.io/ntl4bolivia/data/{viirs-like,dmsp-like}/rasters/`. The Data page of each
series lists them.

## Where they come from

`fetch_rasters.py` reads the two annual image collections the panels use
(`projects/ee-carlosmendez777/assets/viirs_like_annual` and `…/dmsp_like_econ`) with Earth Engine's
`computePixels`. Each request asks for the asset's own grid, cut to Bolivia's box in whole pixels,
and the script checks that the returned grid matches. Nothing is resampled.

- **VIIRS-like:** Cheng et al. (2026), *Earth System Science Data* 18, 3449–3479,
  [doi:10.5194/essd-18-3449-2026](https://doi.org/10.5194/essd-18-3449-2026). The data are the annual
  composites, [doi:10.25442/hku.31321315.v2](https://doi.org/10.25442/hku.31321315.v2), CC BY 4.0.
- **DMSP-like:** Chiovelli, Michalopoulos, Papaioannou and Regan (2026), *The Economic Journal*,
  [doi:10.1093/ej/ueaf134](https://doi.org/10.1093/ej/ueaf134). The data are the `bloomtopcode_fix`
  file of the release *Harmonized Nighttime Lights, 1992–2025*,
  [doi:10.5281/zenodo.20558766](https://doi.org/10.5281/zenodo.20558766), CC BY 4.0.

Both sources are CC BY 4.0, and so are these crops. Cite the source above and NTL4Bolivia.

## Read them

```python
import rasterio
url = "https://quarcs-lab.github.io/ntl4bolivia/data/viirs-like/rasters/ntl_viirslike_bolivia_2013.tif"
with rasterio.open(url) as src:
    radiance = src.read(1)          # nW/cm²/sr, float32
    print(src.crs, src.res, src.tags()["source"])
```

```r
library(terra)
r <- rast("/vsicurl/https://quarcs-lab.github.io/ntl4bolivia/data/viirs-like/rasters/ntl_viirslike_bolivia_2013.tif")
```

In QGIS, choose Layer → Add Raster Layer and paste the URL. A log or quantile stretch shows the
faint light: half of the VIIRS-like pixels with any light are below 0.3 nW.

## How they relate to the panel

The panel's light measures are zonal statistics of these images.

- **Thresholds:**
  - VIIRS-like counts a pixel as lit above 0.4 nW/cm²/sr.
  - DMSP-like counts a pixel as lit above DN 0, and also gives a strict share above DN 9.
- **Border pixels:** the panel splits each light pixel into WorldPop's 93 m cells, so a border pixel's
  light goes to the side where its cells lie. Coverage-weighted zonal statistics (exactextract) come
  closest to this. For 2013, VIIRS-like:
  - coverage-weighted: national total light is 256,958 against the panel's 256,920 (+0.015 %), with a
    median gap of 0.16 % per municipality;
  - whole pixels: +0.05 %, with a median gap of 0.26 %.
- **Weighting by population:** the population-weighted measures (`ntl_pw_mean`) also need WorldPop's
  population grid, which is not included here. The panel has them.

Read the same cautions as the panel:

- **Seams:** levels are comparable within one era only. VIIRS-like changes source at 2011 → 2012, and
  DMSP-like at 2013 → 2014.
- **Partial years:** VIIRS-like 1992 and 2012 are April–December means.
- **January 2017:** the VIIRS input changes in that month.
- **DMSP-like above DN 63:** values above 63 are modelled (top-code correction).

See *Quality and limitations* on the website.
