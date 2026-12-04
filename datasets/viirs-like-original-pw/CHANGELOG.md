# Changelog: VIIRS-like, original, population-weighted mean (NTL4Bolivia)

`viirs-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · **CHANGELOG** · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1.0 (2026-12-04): first release

The first version of `viirs-like-original-pw`, one of the eight datasets of NTL4Bolivia 1.0.

### Relation to the earlier packages (now in `legacy/`)

The closest earlier measure is the population-weighted mean (`ntl_pw_mean`) of the VIIRS-like panel v3.1.1.
Two rules changed: membership (a pixel now counts fully if its centre is in the unit; before, each light pixel was
integrated by its share inside the unit on a 3″ sub-grid) and the weights (people are now summed into each light pixel;
before, light was read at each 3″ WorldPop cell). Unit by unit and year by year, ln `ntl_pw` − ln `ntl_pw_mean` has a
median absolute value of 0.0143; 8.2 % of the
10,610 unit-years with both above 0 differ by more than 0.10, mostly very dim ones (above the 25th
percentile of light, 2.0 %).

### What else is new

- One Earth Engine pipeline for the eight datasets, with a local twin and a JavaScript twin (METHODS.md §3.4).
- The common fifths of brightness and the common evaluation (`evaluation/`).
- The audit's patches to the documentation and notebooks (DECISIONS.md D16): unit-trend tests with a small-sample
  correction (F10), LISA outliers with a false-discovery-rate control and the chance count (F33), partial correlations
  with a province bootstrap (F34), σ-convergence within eras (F59), the population of per-capita light named (F60),
  PW growth tests controlled for their own level (F61), and corrected statements about the sources (F31, F57, F58).
