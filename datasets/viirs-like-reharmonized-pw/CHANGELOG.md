# Changelog: VIIRS-like, reharmonized, population-weighted mean (NTL4Bolivia)

`viirs-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · **CHANGELOG** · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1.0 (2026-12-04): first release

The first version of `viirs-like-reharmonized-pw`, one of the eight datasets of NTL4Bolivia 1.0.

### Relation to the earlier packages (now in `legacy/`)

The earlier reharmonized package (VIIRS-like v1.1.1, now in `legacy/`) linked the legacy measures with the same
method family. This version links this dataset's own measure, with the audit's recommendations R1–R7 (METHODS.md §4)
and the owner's choices of checkpoint 2 (DECISIONS.md D10–D13). Against the legacy links of the corresponding measure:
correlation of the posterior links 0.934, of the raw links of the
294 units identified in both 0.941; median absolute
difference of the posterior links 0.286. The intervals are wider in the dark fifths
(median `link_sd` in the darkest fifth 2.187, legacy
0.460), as the audit asked.

### What else is new

- One Earth Engine pipeline for the eight datasets, with a local twin and a JavaScript twin (METHODS.md §3.4).
- The common fifths of brightness and the common evaluation (`evaluation/`).
- The audit's patches to the documentation and notebooks (DECISIONS.md D16): unit-trend tests with a small-sample
  correction (F10), LISA outliers with a false-discovery-rate control and the chance count (F33), partial correlations
  with a province bootstrap (F34), σ-convergence within eras (F59), the population of per-capita light named (F60),
  PW growth tests controlled for their own level (F61), and corrected statements about the sources (F31, F57, F58).
