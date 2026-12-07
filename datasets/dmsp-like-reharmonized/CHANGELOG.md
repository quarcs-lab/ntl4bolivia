# Changelog: DMSP-like, reharmonized (NTL4Bolivia)

`dmsp-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · **CHANGELOG** · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 2.2 (2026-12-07): inequality within the units

**Website update (2026-12-07, after the release; no data file changed).** The dashboard's menu is curated (DECISIONS.md
D47): it now offers the Gini of the light people live under, the same among the people with light, the Gini of light per
person and the brightest settlement's share of the light; the 99th percentile,
the SDs, the lit share, the PW 90th percentile and the land CV and Gini, which restate a menu statistic or mostly say
how much of the land is dark, moved to the Explorer's list of all statistics.

NTL4Bolivia 2.2 adds statistics of how unequal the light is **inside** each unit to all six datasets
([INEQUALITY.md](INEQUALITY.md); DECISIONS.md D39–D46). Every column of version 2.1 is kept, with the same text,
cell by cell (`pipelines/regression/v21_columns.py` checks it against a hash of each 2.1 column); the new
statistics are new columns.

- **39 inequality statistics per unit and year**: the Gini, CV,
  Theil T, Atkinson, Hoover and top shares of light in three views (the land; the people, each with the light of
  the pixel they live in; light per person), the same among the lit only, the Night Light Development Index, the
  clusters of lit land, the share of the light and of the people in the brightest, Moran's I, and inequality between
  the unit's settlements.
- **24 more in 2015–2024**: the statistics weighted by people, again with each year's WorldPop (columns
  ending in `_tv_rh`); WorldPop 2024 stays the weight of the other columns. The
  yearly WorldPop rasters (2015–2023) are now in `datasets/_shared/rasters/` (D25, amended; D46).
- **Computed on this dataset's images**, with the lit pixels of the source image (D42): wherever the image is the
  source times one factor per unit they equal [`dmsp-like-original`](../dmsp-like-original/INEQUALITY.md)'s. `ntl_gini_rh`
  and `ntl_cv_rh` are new here: in 2.0 the Gini and the CV were in the original datasets only. They entered
  this dataset's menu on the website, as in the original's (D44), until the curated menu (D47).
- **Departments and Bolivia** (`data/aggregates.csv`): every inequality statistic over the zone's own pixels and, for
  each view, the Theil T and the MLD of the lit split into a part within units and a part between them.
- **Documents**: INEQUALITY.md, new; the statistics in [DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics), the
  checks in METHODS.md and AUDIT.md, a limitation in QUALITY.md, an exercise in EXERCISES.md, and
  `notebooks/inequality.ipynb`.
- The common evaluation and its results are unchanged: the inequality statistics were not evaluated.

## 2.1 (2026-12-06): the monthly datasets

NTL4Bolivia 2.1 adds two monthly datasets, [`viirs-like-monthly-original`](../viirs-like-monthly-original/README.md) and [`viirs-like-monthly-reharmonized`](../viirs-like-monthly-reharmonized/README.md), built
from Cheng et al.'s monthly VIIRS-like images. This dataset
does not change: its data files are those of version 2.0, byte for byte, and so are its numbers; its README
gains a note pointing to the monthly datasets, and this entry. The common evaluation and its results are unchanged;
amendment 2 of its criteria adds the monthly seam check ([`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)).

## 2.0 (2026-12-05): four datasets, each with many statistics

NTL4Bolivia 2.0 has four datasets, one per series and kind, instead of the eight of 1.0 (DECISIONS.md D18).
`dmsp-like-reharmonized` brings together 1.0's `dmsp-like-reharmonized-mean` and `dmsp-like-reharmonized-pw`, and adds 18 statistics.

### What did not change

- **Every value of 1.0.** Each column of 1.0's files is in this dataset (below) with the same text, cell by cell:
  `pipelines/regression/v1_columns.py` checks it against a hash of each 1.0 column. The two headlines are 1.0's
  datasets: `ntl_mean_rh` is `dmsp-like-reharmonized-mean`, and `ntl_pw_rh` is `dmsp-like-reharmonized-pw`.
- **The evaluation.** Its criteria and every number of its results; amendment 1 of the criteria relabels its eight
  series as two statistics of each dataset (`evaluation/results/dmsp-like-reharmonized/<statistic>.json`; D20).
- **Every number of 1.0's documents.** `pipelines/docs/check_v1_claims.py` recomputes each of the claims of 1.0's
  documents and main findings on the 2.0 files and gets the same text.
- **The links and the pixel products.** The two links of each unit, their intervals and the reharmonized images are
  1.0's; the images moved to `rasters/mean/` and `rasters/pw/` with their bytes unchanged (D27).

### What is new

- **20 zonal statistics per unit and year** ([DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics)): 13 of the
  land pixels (area) and 7 of the people. New in 2.0: `n_px`, `n_px_all`, `pop_wp_2024`, `ntl_sum`, `ntl_min`, `ntl_p10`, `ntl_p25`, `ntl_p50`, `ntl_p75`, `ntl_p90`, `ntl_p99`, `ntl_max`, `ntl_pc_census`, `ntl_sd`, `ntl_pw_p10`, `ntl_pw_p50`, `ntl_pw_p90` and `ntl_pw_sd`. Computed exactly by a local zonal engine and checked against Earth
  Engine and an independent implementation (METHODS.md §3.4–3.5; D21, D24).
- **Two families.** Every area statistic comes from the mean-link image, every people statistic from the PW-link
  image (D19). The statistics that a link cannot rescale (`ntl_cv`, `ntl_gini`, `n_px_lit`, `share_lit`, `ntl_sum_lit`, `ntl_mean_lit`, `n_px_litt`, `share_litt`, `ntl_sum_litt`, `ntl_mean_litt`, `n_px_gt63`, `share_gt63`, `ntl_sum_gt63`, `ntl_mean_gt63`, `pop_lit` and `pop_share_lit`) and `ntl_pw_tv`
  (Earth Engine's only; D25) are only in [`dmsp-like-original`](../dmsp-like-original/README.md).
- **Departments and Bolivia** (`data/aggregates.csv`): the same statistics for the 9 departments and the country,
  each taken over all its member pixels.
- **Notebooks per evaluated statistic** (`notebooks/validation_<statistic>`, `notebooks/anomalies_<statistic>`), and
  `notebooks/statistics` on all statistics: their zeros, how they rank the units, and the seam.
- **A descriptive seam check** of the menu statistics ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam); D26).

### Where 1.0's columns are

| 1.0 file | 2.0 file | columns with the same name | renamed |
|---|---|---|---|
| `dmsp-like-reharmonized-mean/data/panel.csv` | `data/panel.csv` | `geo_id`, `year`, `era`, `vnl_phase`, `ntl_mean_rh`, `ntl_mean_rh_lo`, `ntl_mean_rh_hi`, `ntl_mean_rh_ds`, `ln_ntl_mean_rh`, `ine_mun_id`, `mun_name`, `dept` and `fifth` | `flag_rh_dark` → `flag_rh_dark_mean`, `link_ln` → `link_ln_mean`, `link_sd` → `link_sd_mean`, `link_common_sd` → `link_common_sd_mean`, `link_weight` → `link_weight_mean`, `link_identified` → `link_identified_mean`, `adj_2017` → `adj_2017_mean` |
| `dmsp-like-reharmonized-mean/data/links.csv` | `data/links.csv` (rows with `family` = `mean`) | `geo_id`, `fifth`, `dept`, `a_derived`, `a_dmsp`, `ln_L_hat`, `sigma2`, `ln_L`, `sd_posterior`, `common_sd`, `sd`, `weight`, `lam`, `prior`, `identified`, `group` and `ln_L_hat_multi` | none |
| `dmsp-like-reharmonized-mean/validation/placebo_tasks.csv` | `validation/placebo_tasks.csv` (rows with `family` = `mean`) | `geo_id`, `task`, `target_year`, `fifth`, `err` and `err_persistence` | none |
| `dmsp-like-reharmonized-pw/data/panel.csv` | `data/panel.csv` | `geo_id`, `year`, `era`, `vnl_phase`, `ntl_pw_rh`, `ntl_pw_rh_lo`, `ntl_pw_rh_hi`, `ntl_pw_rh_ds`, `ln_ntl_pw_rh`, `ine_mun_id`, `mun_name`, `dept` and `fifth` | `flag_rh_dark` → `flag_rh_dark_pw`, `link_ln` → `link_ln_pw`, `link_sd` → `link_sd_pw`, `link_common_sd` → `link_common_sd_pw`, `link_weight` → `link_weight_pw`, `link_identified` → `link_identified_pw`, `adj_2017` → `adj_2017_pw` |
| `dmsp-like-reharmonized-pw/data/links.csv` | `data/links.csv` (rows with `family` = `pw`) | `geo_id`, `fifth`, `dept`, `a_derived`, `a_dmsp`, `ln_L_hat`, `sigma2`, `ln_L`, `sd_posterior`, `common_sd`, `sd`, `weight`, `lam`, `prior`, `identified`, `group` and `ln_L_hat_multi` | none |
| `dmsp-like-reharmonized-pw/validation/placebo_tasks.csv` | `validation/placebo_tasks.csv` (rows with `family` = `pw`) | `geo_id`, `task`, `target_year`, `fifth`, `err` and `err_persistence` | none |

`links.csv` and `validation/placebo_tasks.csv` are now long: one block of rows per family, in 1.0's order within each.
The anomaly flags of both statistics share one file, `validation/anomalies.csv`, whose column `measure` is now
`statistic`.

## 1.0 (2026-12-05): first release

`dmsp-like-reharmonized-mean` and `dmsp-like-reharmonized-pw` were two of the eight datasets of NTL4Bolivia 1.0.

### Relation to the earlier packages (now in `legacy/`)

The earlier reharmonized package (DMSP-like v1.0.1, now in `legacy/`) linked the legacy measures with the same
method family. Version 1.0 linked its own two headlines, with the audit's recommendations R1–R7 (METHODS.md §4) and
the owner's choices of checkpoint 2 (DECISIONS.md D10–D13). Against the legacy links of the corresponding measure:

| | mean link | PW link |
|---|---|---|
| correlation of the posterior links | 0.378 | 0.668 |
| units identified in both | 188 | 191 |
| correlation of their raw links | 0.991 | 0.987 |
| median absolute difference of the posterior links | 0.244 | 0.172 |
| median `link_sd` in the darkest fifth, new (legacy) | 1.167 (1.092) | 1.654 (0.997) |

The intervals are wider in the dark fifths, as the audit asked.

### What else was new in 1.0

- One Earth Engine pipeline for the eight datasets, with a local twin and a JavaScript twin.
- The common fifths of brightness and the common evaluation (`evaluation/`).
- The audit's patches to the documentation and notebooks (DECISIONS.md D16): unit-trend tests with a small-sample
  correction (F10), LISA outliers with a false-discovery-rate control and the chance count (F33), partial correlations
  with a province bootstrap (F34), σ-convergence within eras (F59), the population of per-capita light named (F60),
  PW growth tests controlled for their own level (F61), and corrected statements about the sources (F31, F57, F58).
