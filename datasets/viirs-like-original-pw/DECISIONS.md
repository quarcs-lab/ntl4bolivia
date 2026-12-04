# Design decisions: VIIRS-like, original, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-original-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · **DECISIONS** · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

The decisions behind NTL4Bolivia 1.0, in one list shared by the eight datasets (each says which datasets it
concerns). Decisions marked **owner** were taken by the project's owner at a checkpoint, with the evidence listed;
the others are design choices of the pipeline. Rows that concern this dataset are in the first table.


## 1. Decisions that concern this dataset

| id | decision | by | why |
|---|---|---|---|
| D01 | Eight datasets: DMSP-like and VIIRS-like, original and reharmonized, plain mean and population-weighted mean; each in its own folder with the full documentation suite, all at version 1.0. The four earlier packages move unchanged to `legacy/`. | owner, plan | Evaluate the two sources for Bolivia and propose six alternatives under one evaluation. |
| D05 | The weight is WorldPop R2025A 2024, fixed for every year, summed into each light pixel (cells split by area); no water or salt mask. | owner, plan | A fixed weight makes the measure move only with light; summing people into light pixels avoids reading light at a finer grid than it has. |
| D06 | A new Earth Engine pipeline in this repository is the source of truth (Python, with a JavaScript twin that must give the same numbers within 1e-12, relative); the earlier Code Editor scripts are not modified. | owner, plan | One pipeline for eight datasets, testable end to end. |
| D07 | Common fifths of brightness: quintiles of the mean of viirs-like-original-pw over 2009–2011, in levels, ties broken by `geo_id`. | owner, checkpoint 1 | One definition for error scales, shrinkage groups and the evaluation; levels, because some units are 0 in those years and have no log. |
| D08 | The legacy-only diagnostics (residential share, fire share, GAIA impervious pixels, monthly dispersion) are not carried over; they stay in `legacy/`. | owner, checkpoint 1 | They described the legacy measures, not these. |
| D14 | One common evaluation, its criteria and parameters frozen (SHA-256 in `evaluation/criteria.lock`) before it ran; if no dataset passes the seam gate (C1 and C2), none is recommended for growth across the seam. | owner, checkpoint 3 | Criteria fixed after seeing results would favour the method that wrote them. |
| D16 | The audit's proposed patches for the original panels (Appendix A: F09, F10, F31, F33, F34, F57–F61) are applied once, in the shared dictionary, templates and notebook builders. | pipeline | AUDIT_2026-12.md, Appendix A. |

## 2. The other decisions of NTL4Bolivia 1.0

| id | concerns | decision | by | why |
|---|---|---|---|---|
| D02 | mean | The plain mean is Earth Engine's mean reducer, unweighted: a light pixel counts fully if its centre is in the unit; a dark pixel counts as 0. | owner, plan | The owner asked for the mean reducer; the unweighted rule lets a local twin reproduce Earth Engine: every count exactly, every value within 1e-9 (relative). |
| D03 | mean | Water: JRC Yearly Water Classification, permanent water on at least half of the observed area, by year; unobserved pixels carry the last observed year; 2022–2024 use 2021; `flag_mask_change` when `n_px` moves by more than 1 %. | owner, checkpoint 1 | Water bodies change from year to year (Lake Poopó dried out in 2015–2016 and refilled); a fixed mask would average open water in some years and leave out dry land in others. |
| D04 | mean | Salt flats: the physical rule (MODIS albedo ≥ 0.35, NDVI < 0.10, slope < 0.5°, above 3,500 m), not GLWD v2's salt-pan class. | owner, checkpoint 1 | Probe P4 (`pipelines/ee/probes/results/p4_salt.json`): on the VIIRS-like grid GLWD's class masks 155 pixels lit in 2013, the rule 4; the rule masks bright, barren, flat Altiplano surfaces. |
| D09 | reharmonized | Reharmonization keeps the method family of the legacy packages (per-unit links, empirical-Bayes shrinkage, intervals) on each dataset's own measure and adopts the audit's recommendations R1–R7; no pre-registration and no per-dataset test battery: the common evaluation replaces them. | owner, plan | AUDIT_2026-12.md found intervals too narrow and seam tests that passed by construction. |
| D10 | reharmonized | Anchors: one year (2013) on both sides, with each side's year-to-year noise added to the link's error variance; multi-year line anchors only as a sensitivity. | owner, checkpoint 2 | Multi-year anchors widened the spread of the raw links in the bright fifths (`pipelines/reharmonize/results/r4_anchor.json`). |
| D11 | reharmonized | Error scale: the empirical 95th percentile of the absolute idiosyncratic error divided by 1.96, by fifth; the Student-t fit kept as a diagnostic. | owner, checkpoint 2 | Coverage of the backtest errors close to 95 % in every fifth. |
| D12 | reharmonized | τ² by the Li–Lahiri adjusted likelihood (τ² stays above 0); era-1 unit-years whose source mean is 0 get the value 0 and `flag_rh_dark` = 1. | owner, checkpoint 2 | The plain likelihood put τ² at its lower bound in some fifth groups (`pipelines/reharmonize/results/r2_shrinkage.json`), which would make those links equal to their prior. |
| D13 | reharmonized | The reharmonized pixel values ship as float64 Cloud-Optimized GeoTIFFs and as public Earth Engine image collections built from the source assets and per-unit factors (no product upload). | owner, checkpoint 2 | Pixel values exact to the panel (doubles); about 100 MB for the four datasets. |
| D15 | viirs-like-reharmonized-pw | The residual seam of viirs-like-reharmonized-pw in the darkest fifth is accepted for 1.0 and documented (QUALITY.md L01); the prior is not refitted after the evaluation. A darkness covariate in the prior is the first candidate for 1.1. | owner, checkpoint 3 | Refitting after seeing the evaluation would tune the method to the test. |
| D17 | reharmonized | The emulator's blur is a Gaussian kernel cut at 4σ (R6); a unit is identified if both anchors have m × N ≥ 1 unit·px and at least 2 lit pixels (R3); the DMSP-like 2017 factor is 1 where the emulated total is below 1 DN·px and at least 0.5 elsewhere (R7). | pipeline | AUDIT_2026-12.md, recommendations R3, R6, R7. |

The evidence for each owner decision is in the pipeline's results (`pipelines/*/results/`), the probes
(`pipelines/ee/probes/results/`) and the evaluation (`evaluation/`).
