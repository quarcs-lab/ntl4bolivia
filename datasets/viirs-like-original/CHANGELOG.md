# Changelog: VIIRS-like, original (NTL4Bolivia)

`viirs-like-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · **CHANGELOG** · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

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

- **39 inequality statistics per unit and year** (37 new, with `ntl_gini` and `ntl_cv` of 2.0): the Gini, CV,
  Theil T, Atkinson, Hoover and top shares of light in three views (the land; the people, each with the light of
  the pixel they live in; light per person), the same among the lit only, the Night Light Development Index, the
  clusters of lit land, the share of the light and of the people in the brightest, Moran's I, and inequality between
  the unit's settlements.
- **24 more in 2015–2024**: the statistics weighted by people, again with each year's WorldPop (columns
  ending in `_tv`, with `pop_share_lit_tv`); WorldPop 2024 stays the weight of the other columns. The
  yearly WorldPop rasters (2015–2023) are now in `datasets/_shared/rasters/` (D25, amended; D46).
- **Departments and Bolivia** (`data/aggregates.csv`): every inequality statistic over the zone's own pixels and, for
  each view, the Theil T and the MLD of the lit split into a part within units and a part between them.
- **Documents**: INEQUALITY.md, new; the statistics in [DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics), the
  checks in METHODS.md and AUDIT.md, a limitation in QUALITY.md, an exercise in EXERCISES.md, and
  `notebooks/inequality.ipynb`.
- The common evaluation and its results are unchanged: the inequality statistics were not evaluated.

## 2.1 (2026-12-06): the monthly datasets

NTL4Bolivia 2.1 adds two monthly datasets, [`viirs-like-monthly-original`](../viirs-like-monthly-original/README.md) and [`viirs-like-monthly-reharmonized`](../viirs-like-monthly-reharmonized/README.md), built
from Cheng et al.'s monthly VIIRS-like images with this dataset's grid, masks, weights and statistics. This dataset
does not change: its data files are those of version 2.0, byte for byte, and so are its numbers; its README
gains a note pointing to the monthly datasets, and this entry. The common evaluation and its results are unchanged;
amendment 2 of its criteria adds the monthly seam check ([`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)).

## 2.0 (2026-12-05): four datasets, each with many statistics

NTL4Bolivia 2.0 has four datasets, one per series and kind, instead of the eight of 1.0 (DECISIONS.md D18).
`viirs-like-original` brings together 1.0's `viirs-like-original-mean` and `viirs-like-original-pw` and the series' auxiliaries of 1.0
(`datasets/_shared/viirs-like_auxiliaries.csv`), and adds 17 statistics.

### What did not change

- **Every value of 1.0.** Each column of 1.0's files is in this dataset (below) with the same text, cell by cell:
  `pipelines/regression/v1_columns.py` checks it against a hash of each 1.0 column. The two headlines are 1.0's
  datasets: `ntl_mean` is `viirs-like-original-mean`, and `ntl_pw` is `viirs-like-original-pw`.
- **The evaluation.** Its criteria and every number of its results; amendment 1 of the criteria relabels its eight
  series as two statistics of each dataset (`evaluation/results/viirs-like-original/<statistic>.json`; D20).
- **Every number of 1.0's documents.** `pipelines/docs/check_v1_claims.py` recomputes each of the claims of 1.0's
  documents and main findings on the 2.0 files and gets the same text.

### What is new

- **29 zonal statistics per unit and year** ([DATA_GUIDE.md §7](DATA_GUIDE.md#7-the-statistics)): 19 of the
  land pixels (area) and 10 of the people. New in 2.0: `ntl_min`, `ntl_p10`, `ntl_p25`, `ntl_p50`, `ntl_p75`, `ntl_p90`, `ntl_p99`, `ntl_max`, `ntl_sd`, `ntl_cv`, `ntl_gini`, `ntl_pw_p10`, `ntl_pw_p50`, `ntl_pw_p90`, `ntl_pw_sd`, `pop_lit` and `pop_share_lit`. Computed exactly by a local zonal engine and checked against Earth
  Engine and an independent implementation (METHODS.md §3.4–3.5; D21, D24).
- **Departments and Bolivia** (`data/aggregates.csv`): the same statistics for the 9 departments and the country,
  each taken over all its member pixels.
- **Notebooks per evaluated statistic** (`notebooks/validation_<statistic>`, `notebooks/anomalies_<statistic>`), and
  `notebooks/statistics` on all statistics: their zeros, how they rank the units, and the seam.
- **A descriptive seam check** of the menu statistics ([DATA_GUIDE.md §8.8](DATA_GUIDE.md#88-the-other-statistics-at-the-seam); D26).

### Where 1.0's columns are

| 1.0 file | 2.0 file | columns with the same name | renamed |
|---|---|---|---|
| `viirs-like-original-mean/data/panel.csv` | `data/panel.csv` | `geo_id`, `year`, `era`, `viirs_phase`, `partial_year`, `ntl_mean`, `n_px`, `n_px_all`, `flag_mask_change`, `ln_ntl_mean`, `ine_mun_id`, `mun_name` and `dept` | none |
| `viirs-like-original-pw/data/panel.csv` | `data/panel.csv` | `geo_id`, `year`, `era`, `viirs_phase`, `partial_year`, `ntl_pw`, `ntl_pw_tv`, `pop_wp_2024`, `n_px_all`, `ln_ntl_pw`, `ine_mun_id`, `mun_name` and `dept` | none |
| `_shared/viirs-like_auxiliaries.csv` | `data/panel.csv` | `geo_id`, `year`, `era`, `viirs_phase`, `partial_year`, `ntl_sum`, `n_px_lit`, `ntl_sum_lit`, `ntl_mean_lit`, `share_lit`, `ntl_pc_census` and `flag_light_pc10` | none |
| `_shared/viirs-like_auxiliaries.csv` | `datasets/_shared/bolivia343_population_annual_census.csv` | `pop_census` | none |

The series-wide auxiliaries of 1.0 (`datasets/_shared/viirs-like_auxiliaries.csv`) are now columns of this panel;
the census population stays in `datasets/_shared/`.
The anomaly flags of both statistics share one file, `validation/anomalies.csv`, whose column `measure` is now
`statistic`.

## 1.0 (2026-12-05): first release

`viirs-like-original-mean` and `viirs-like-original-pw` were two of the eight datasets of NTL4Bolivia 1.0.

### Relation to the earlier packages (now in `legacy/`)

**The PW mean.** The closest earlier measure is the population-weighted mean (`ntl_pw_mean`) of the VIIRS-like panel v3.1.1.
Two rules changed: membership (a pixel now counts fully if its centre is in the unit; before, each light pixel was
integrated by its share inside the unit on a 3″ sub-grid) and the weights (people are now summed into each light pixel;
before, light was read at each 3″ WorldPop cell). Unit by unit and year by year, ln `ntl_pw` − ln `ntl_pw_mean` has a
median absolute value of 0.0143; 8.2 % of the
10,610 unit-years with both above 0 differ by more than 0.10, mostly very dim ones (above the 25th
percentile of light, 2.0 %).

**The plain mean.** The earlier panels had no plain mean; their total light `ntl_sum` corresponds to `ntl_sum` here
(`ntl_mean` × `n_px`). Two rules changed: membership (a pixel counts fully if its centre is in the unit, instead of
by its share on a 3″ sub-grid) and the land mask (permanent water by year and salt flats left out). Against the legacy
`ntl_sum` (VIIRS-like v3.1.1), the log total differs by a median absolute
0.0041; 3.7 % of unit-years differ by more than 0.10. Of that, membership alone gives
a median absolute 0.0032 and the mask 8.6e-11 (the mask matters in the
128 units with masked pixels in 2013).

### What else was new in 1.0

- One Earth Engine pipeline for the eight datasets, with a local twin and a JavaScript twin.
- The common fifths of brightness and the common evaluation (`evaluation/`).
- The audit's patches to the documentation and notebooks (DECISIONS.md D16): unit-trend tests with a small-sample
  correction (F10), LISA outliers with a false-discovery-rate control and the chance count (F33), partial correlations
  with a province bootstrap (F34), σ-convergence within eras (F59), the population of per-capita light named (F60),
  PW growth tests controlled for their own level (F61), and corrected statements about the sources (F31, F57, F58).
