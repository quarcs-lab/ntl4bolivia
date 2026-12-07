# `rasters/`: the reharmonized pixel values of viirs-like-reharmonized (NTL4Bolivia 2.2)

The pixel images from which the panel's statistics of this dataset are computed, one per link family and year:

| folder | image | its statistics in `data/panel.csv` | files | size |
|---|---|---|---|---|
| `mean/` | the mean-link image: era 2 as in METHODS.md §4.1, era 1 times exp(`link_ln_mean`) | every area statistic of the pixels (`ntl_mean_rh`, ...) | 33 | 44.5 MB |
| `pw/` | the PW-link image: era 2 as in METHODS.md §4.1, era 1 times exp(`link_ln_pw`) | every people statistic of the pixels (`ntl_pw_rh`, ...) | 33 | 44.6 MB |

- **Format.** Cloud-Optimized GeoTIFF, one band, float64, DEFLATE with a floating-point predictor; the source's grid
  (15″, about 464 m; EPSG:4326); NaN outside the 343 units.
- **Units.** nW/cm²/sr, as the source.
- **Names and tags.** The files are those of NTL4Bolivia 1.0, unchanged byte for byte: their names
  (`ntl4bolivia_viirs_like_reharmonized_<family>_<year>.tif`) and their tags (`dataset` =
  `viirs-like-reharmonized-mean` or `viirs-like-reharmonized-pw`, `version` = 1.0) name the 1.0 dataset whose headline the image was built for.
  In 2.2 that 1.0 dataset is the mean-link or PW-link family of `viirs-like-reharmonized`, and the image serves every
  statistic of the family.
- **Check.** Reduced locally over the units, every year, each image gives every statistic of its family in the panel
  (`pipelines/reharmonize/rasters.py`): passes for the mean link, passes for the PW link.
- **Earth Engine.** The same images, built from the source assets and the per-unit factors, are public image
  collections: `projects/ee-carlosmendez777/assets/ntl4bolivia/rh/viirs-like-reharmonized-mean` and `.../viirs-like-reharmonized-pw`.

A statistic of a unit is the statistic of the image's pixels whose centre is in the unit (the unit labels are
`datasets/_shared/rasters/units_ee_15s.tif`): taken over the year's land pixels for the area statistics, and
weighted by `datasets/_shared/rasters/pop2024_15s.tif` for the people statistics. Light per person
(`ntl_pc_census_rh`) is the total light (`ntl_sum_rh`) over the census population.
