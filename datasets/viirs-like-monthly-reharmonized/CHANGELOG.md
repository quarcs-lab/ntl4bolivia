# Changelog: VIIRS-like monthly, reharmonized (NTL4Bolivia)

`viirs-like-monthly-reharmonized` · NTL4Bolivia 2.1 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · **CHANGELOG** · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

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

The four annual datasets keep every data file of version 2.0, byte for byte; their documents gain a note pointing
to the monthly datasets. The common evaluation of the annual series and its results are unchanged; amendment 2 adds
the monthly seam check ([`evaluation/MONTHLY.md`](../../evaluation/MONTHLY.md)).
