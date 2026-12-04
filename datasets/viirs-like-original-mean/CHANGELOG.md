# Changelog: VIIRS-like, original, plain mean (NTL4Bolivia)

`viirs-like-original-mean` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · **CHANGELOG** · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1.0 (2026-12-04): first release

The first version of `viirs-like-original-mean`, one of the eight datasets of NTL4Bolivia 1.0.

### Relation to the earlier packages (now in `legacy/`)

The earlier panels had no plain mean; their total light `ntl_sum` corresponds to `ntl_mean` × `n_px` here (shipped as
`ntl_sum` in `datasets/_shared/viirs-like_auxiliaries.csv`). Two rules changed: membership (a pixel counts fully if its
centre is in the unit, instead of by its share on a 3″ sub-grid) and the land mask (permanent water by year and salt
flats left out). Against the legacy `ntl_sum` (VIIRS-like v3.1.1), the log total differs by a median absolute
0.0041; 3.7 % of unit-years differ by more than 0.10. Of that, membership alone gives
a median absolute 0.0032 and the mask 8.6e-11 (the mask matters in the
128 units with masked pixels in 2013).

### What else is new

- One Earth Engine pipeline for the eight datasets, with a local twin and a JavaScript twin (METHODS.md §3.4).
- The common fifths of brightness and the common evaluation (`evaluation/`).
- The audit's patches to the documentation and notebooks (DECISIONS.md D16): unit-trend tests with a small-sample
  correction (F10), LISA outliers with a false-discovery-rate control and the chance count (F33), partial correlations
  with a province bootstrap (F34), σ-convergence within eras (F59), the population of per-capita light named (F60),
  PW growth tests controlled for their own level (F61), and corrected statements about the sources (F31, F57, F58).
