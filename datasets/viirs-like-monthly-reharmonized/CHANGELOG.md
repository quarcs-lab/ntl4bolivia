# Changelog: VIIRS-like monthly, reharmonized (NTL4Bolivia)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [INEQUALITY](INEQUALITY.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · **CHANGELOG** · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 2.2 (2026-12-07): inequality within the units

**Website update (2026-12-07, after the release; no data file changed).** The dashboard's menu is curated (DECISIONS.md
D47): it now offers the Gini of the light people live under, the same among the people with light and the Gini of light per
person; the 99th percentile,
the SDs, the lit share, the PW 90th percentile and the land CV and Gini, which restate a menu statistic or mostly say
how much of the land is dark, moved to the Explorer's list of all statistics.

NTL4Bolivia 2.2 adds statistics of how unequal the light is **inside** each unit to all six datasets
([INEQUALITY.md](INEQUALITY.md); DECISIONS.md D39–D46). Every column of version 2.1 is kept, with the same text,
cell by cell (`pipelines/regression/v21_columns.py` checks it against a hash of each 2.1 column); the new
statistics are new columns, written to 6 significant digits so that the panel stays under GitHub's 100 MB limit.

- **10 inequality statistics per unit and month**, with `ntl_gini_rh` and `ntl_cv_rh` (12): a core set of
  the annual datasets' (D39): the Gini, Theil T and top shares of light in three views (the land; the people, each
  with the light of the pixel they live in; light per person), the Gini of light among the lit people, and the Night
  Light Development Index.
- **Computed on this dataset's images**, with the lit pixels of the source image (D42): wherever the image is the
  source times one factor per unit they equal [`viirs-like-monthly-original`](../viirs-like-monthly-original/INEQUALITY.md)'s. `ntl_gini_rh`
  and `ntl_cv_rh` are new here; they entered this dataset's menu on the website, as in the original's (D44), until
  the curated menu (D47).
- **Departments and Bolivia** (`data/aggregates.csv`): every inequality statistic over the zone's own pixels and, for
  each view, the Theil T split into a part within units and a part between them.
- **Documents**: INEQUALITY.md, new; the statistics in DATA_GUIDE.md, the checks in METHODS.md and AUDIT.md, a
  limitation in QUALITY.md; `notebooks/inequality.ipynb`.

## 2.1 (2026-12-06): a new dataset

`viirs-like-monthly-reharmonized` is new in NTL4Bolivia 2.1, one of two monthly datasets added next to the four annual ones
(DECISIONS.md D28). It exists because the frozen seam check of the original monthly dataset failed (D31); it was
built by the annual reharmonization re-fitted on the yearly means of the months (D32) and published with its residual
seam documented (D33).

### What it holds

- **20 zonal statistics per unit and month**, 393 months from April 1992 to December 2024
  (134,799 unit-months), with the 9 departments and Bolivia in `data/aggregates.csv`: the statistics of
  [`viirs-like-reharmonized`](../viirs-like-reharmonized/README.md), computed in the same way from the source's monthly images.
- **Quality flags** for clouds (`obs_none_share`, `obs_none_light_share`, `flag_obs_gap`), fires (`fire_share`,
  `fire_light_share`, `flag_fire`), repeated reconstructed months (`flag_repeat_months`) and the first VIIRS months
  (`flag_viirs_2012`) (D29, D33).
- **Two links per unit** (`data/links.csv`) and 95 % intervals of the era-1 headline values, as in the annual
  reharmonized dataset.
- **A Stata file** keyed by `mun_id` and the monthly date `ym` (D36), its codebook, and the variable dictionary.
- **Documents** in the format of the annual datasets; every number is re-derived by `pipelines/docs/verify_claims.py`.

### What did not change elsewhere

In 2.1 the four annual datasets kept every data file of version 2.0, byte for byte; their documents gained a
note pointing to the monthly datasets. The common evaluation of the annual series and its results are unchanged; amendment 2 adds
the monthly seam check ([`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)).
