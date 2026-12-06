# Evaluation criteria for the eight NTL4Bolivia datasets

**Status: FROZEN 2026-12-04 (owner, checkpoint 3), before `evaluation/run.py` first ran.** The SHA-256 of
this file and of `criteria.yaml` (every parameter below, machine-readable) is recorded in
`evaluation/criteria.lock`, and `run.py` refuses to run if either differs. Any later change is a dated
amendment at the end of this file, with the original kept.

## 1. What is evaluated

Eight datasets of Bolivia's 343 units, 1992–2024:

| id | series | kind | measure |
|---|---|---|---|
| `dmsp-like-original-mean` | DMSP-like (Chiovelli et al. 2026) | original | plain mean over land |
| `dmsp-like-original-pw` | DMSP-like | original | population-weighted mean |
| `viirs-like-original-mean` | VIIRS-like (Cheng et al. 2026) | original | plain mean over land |
| `viirs-like-original-pw` | VIIRS-like | original | population-weighted mean |
| `*-reharmonized-mean`, `*-reharmonized-pw` | both | reharmonized | as above, relinked across the seam |

Each series' **seam** is the year pair across which its two eras meet:
- VIIRS-like: 2011 → 2013 (2012 is a partial year, April–December);
- DMSP-like: 2013 → 2014.

An **ordinary window** is a pair of years t → t + L inside one era that crosses neither the seam nor
January 2017 (the VIIRS input step, t < 2017 ≤ t + L) and includes no partial year (VIIRS-like 1992 and
2012). C1 and C2 compare the seam with the ordinary windows of the seam's length L.

**Units** are grouped by the **common fifths** in `datasets/_shared/units.csv`: quintiles of the
`viirs-like-original-pw` mean of levels over 2009–2011, ties broken by `geo_id` (owner, checkpoint 1;
the mean of logs fails for the 36 units with a zero). All criteria use logs of the measure. A unit-year
whose measure is 0 (a dark unit; in the reharmonized datasets flagged `flag_rh_dark`) is missing in
logs, and criterion C7 reports how many there are.

## 2. Purposes

A recommendation is made for each of three uses:

- **L, levels:** a cross-section in one year, such as ranking units or regressing on a level.
- **W, growth within an era:** changes between two years of the same era.
- **S, growth across the seam:** changes between a year before the seam and one after it. This
  includes long differences such as 2001 → 2024 and the census windows.

## 3. Criteria

Each criterion is computed identically for all eight datasets. Where a criterion cannot apply to a
dataset, the scorecard says `n/a` and why.

| | criterion | statistic | purpose |
|---|---|---|---|
| C1 | **Seam continuity by fifth** | For each fifth q: the seam change of the fifth's median log measure, minus the median ordinary change over every same-length window inside one era that does not cross the seam or January 2017; scaled by the MAD of the ordinary changes. Plus the gradient (Q1 − Q5) on the same scale. Reported with the rank of the seam among all windows. | S |
| C2 | **Power of C1** | For the same windows, the share of injected graded seams (Q1 +δ … Q5 0, with δ = 0.25, 0.5, 1.0) that C1 flags at the 5 % rank level. This shows whether a pass in C1 means anything. | S |
| C3 | **Census change across the seam** | Within-department partial Spearman correlation of the unit's log change with the census change, with province-cluster bootstrap 95 % CIs. Windows: 2001 → 2012 (crosses the VIIRS-like seam) and 2012 → 2024 (crosses the DMSP-like seam), in electrification, ln population and the pooled asset index. Holm-adjusted across the family of comparisons between datasets. | S |
| C4 | **Census change within an era** | As C3, for windows inside one era: 1992 → 2001 (both series), and 2001 → 2012 for DMSP-like. | W |
| C5 | **Levels** | Within-department Spearman correlation of the log level with census electrification, ln population density, the asset index and SDSN's IDS, in 2001, 2012 and 2024 (census years), with province-cluster bootstrap CIs. | L |
| C6 | **Agreement between the series** | Spearman correlation of the DMSP-like and VIIRS-like log changes of the same kind and weight, over 1992 → 2024, 2001 → 2024, 1992 → 2011 and 2014 → 2024. | S, W |
| C7 | **Missingness** | Share of unit-years whose measure is 0 or missing, by fifth and era. | L, W, S |
| C8 | **Placebo-seam accuracy** (reharmonized only) | The link's emulation step at placebo seams where the truth is known: VIIRS-like, the 13 backtest origins (1996–2008; the reconstruction emulated two years ahead); DMSP-like, the 9 emulator tasks (train t + 1, emulate t). The median absolute error of ln m by fifth, against persistence (the base year's level carried forward) as the baseline the method must beat. | S |
| C9 | **Interval coverage** (reharmonized only) | Coverage by fifth, in C8's placebo tasks, of the emulation-error part of the published 95 % intervals (the error scale and the common error, ±1.96 √(sd² + common²)), **leave one task out**: the scales are re-estimated without the task whose coverage is measured (the published scales use every task, so in-sample coverage would be circular). The anchors' year-noise part cannot be tested this way (a placebo's truth comes from the same instrument); it is estimated from ordinary within-era windows. The nominal level is 95 %. | S |
| C10 | **Anchor noise** (reharmonized only) | Within-fifth Spearman correlation of the posterior link with the 2013 anchor's own deviation from the unit's neighbouring years (on the reference side: ln m in 2013 minus the mean of 2014 and 2015; VIIRS-like: V*; DMSP-like: the derived series). Values near 0 mean the anchor year's noise does not leak into the reconstructed era. | S |

## 4. Decision rules (fixed before the run)

For each purpose, one **primary criterion**, and **tie-breakers** in order:

| purpose | primary | tie-breakers |
|---|---|---|
| L | C5: mean ρ over benchmarks and census years | C7, then the simpler dataset (original before reharmonized) |
| W | C4: mean ρ | C7, then the simpler dataset |
| S | C3: mean ρ, among datasets that pass C1 (no fifth's seam ranks beyond the 5 % level) where C2's power at δ = 0.5 is at least 0.8 | C8 (beats persistence), C9 (coverage ≥ 0.90 in every fifth), C6, then the simpler dataset |

**No dataset passes the gate.** If no dataset of a series passes the S gate (C1, with C2's power), the
recommendation for growth across the seam is *none* for that series: RECOMMENDATION.md says so and names
what failed (C1 or C2), and the scorecard still reports C3 for every dataset (owner, checkpoint 3).

**Ties.**
- A dataset is **better** than another on a ρ criterion only if the province-cluster bootstrap 95 % CI of the difference excludes 0 after the Holm adjustment.
- Otherwise the two are **tied**, and the tie-breakers decide.

**The recommendation** names, for each purpose:
- one dataset per series;
- one overall, if the two series can be compared on that criterion;
- each dataset that is not recommended, and why (the criterion it lost on).

## 5. Outputs

- `evaluation/scorecard.csv`: one row per dataset × criterion × statistic.
- `evaluation/scorecard.md`: the scorecard, readable.
- `evaluation/RECOMMENDATION.md`: the decision for each purpose, produced by the rules in §4.
- `evaluation/results/*.json`: every number behind them.

A one-command rerun (`uv run python evaluation/run.py`) must reproduce these files byte for byte.

## Amendment 1 (2026-12-05): the eight datasets are the two linked statistics of four datasets

**Status: FROZEN 2026-12-05 (owner, checkpoint 2 of NTL4Bolivia 2.0).** The text above is unchanged:
its first 7,402 bytes keep the SHA-256 frozen on 2026-12-04, recorded in `criteria.lock` with this
amendment's own hashes. The machine-readable form is `evaluation/amendments/2026-12-05.yaml`.

NTL4Bolivia 2.0 publishes four datasets, each with many zonal statistics per unit and year, instead of eight
datasets with one statistic each. Each of the eight evaluated above is one statistic of a 2.0 dataset,
with the same values in the same files:

| frozen label (§1, `criteria.yaml`) | 2.0 dataset | statistic | column |
|---|---|---|---|
| `dmsp-like-original-mean` | `dmsp-like-original` | `ntl_mean` (plain mean over land) | `ntl_mean` |
| `dmsp-like-original-pw` | `dmsp-like-original` | `ntl_pw` (population-weighted mean) | `ntl_pw` |
| `viirs-like-original-mean` | `viirs-like-original` | `ntl_mean` | `ntl_mean` |
| `viirs-like-original-pw` | `viirs-like-original` | `ntl_pw` | `ntl_pw` |
| `dmsp-like-reharmonized-mean` | `dmsp-like-reharmonized` | `ntl_mean`, on the mean link | `ntl_mean_rh` |
| `dmsp-like-reharmonized-pw` | `dmsp-like-reharmonized` | `ntl_pw`, on the PW link | `ntl_pw_rh` |
| `viirs-like-reharmonized-mean` | `viirs-like-reharmonized` | `ntl_mean`, on the mean link | `ntl_mean_rh` |
| `viirs-like-reharmonized-pw` | `viirs-like-reharmonized` | `ntl_pw`, on the PW link | `ntl_pw_rh` |

**What changes.**
- **Labels.** The outputs name each evaluated object `<dataset>/<statistic>`, for example
  `viirs-like-original/ntl_pw`, and its numbers are in `evaluation/results/<dataset>/<statistic>.json`.
  `criteria.yaml` keeps the frozen labels and their order, which fix the Holm families, the `simpler`
  order and the ties; `run.py` computes with them and writes the new names.
- **Where C8–C10 read.** A reharmonized dataset's `validation/placebo_tasks.csv` and `data/links.csv` hold
  the rows of both links, with a first column `family` (`mean` or `pw`). Each reharmonized label reads its
  own family's rows, which are 1.0's rows, unchanged.

**What does not change.** The criteria, their parameters, the decision rules, the seed and every number.
`run.py` checks this each time it runs: with the frozen labels put back, every output is byte-identical to
the 1.0 evaluation, whose SHA-256s are in `evaluation/amendments/2026-12-05.v1.sha256`.

**Not evaluated.** Every other statistic of the four datasets (the minimum, the quantiles, the maximum, the
SD, the CV, the Gini, the lit shares, the population-weighted quantiles and SD, and the rest) is not
evaluated by these criteria, and the documents and the website say so wherever one appears. In particular,
a reharmonized dataset's other statistics use the link fitted on its family's headline (the plain mean or
the PW mean). Whether that link makes, say, the maximum or the 99th percentile continuous across the seam
was not tested by these criteria. A descriptive check outside them (`pipelines/reharmonize/seam_stats.py`, its
numbers in `pipelines/reharmonize/results/seam_stats.json`) shows that it does not in VIIRS-like: at the seam,
the median unit's change in the maximum, the 99th percentile and the SD lies further from the ordinary
changes in the reharmonized dataset than in the original, while the PW link brings the population-weighted
90th percentile and SD in line with ordinary changes.

## Amendment 2 (2026-12-06): the monthly VIIRS-like dataset's seam check

**Status: FROZEN 2026-12-06 (owner, checkpoint 1 of NTL4Bolivia 2.1), before `evaluation/monthly.py` first ran
on the seam** (it had run only at placebo seams, to test the code). Everything above is unchanged: its first
10,895 bytes keep amendment 1's SHA-256, recorded in `criteria.lock` with this amendment's own hashes. The
machine-readable form is `evaluation/amendments/2026-12-06-monthly.yaml`.

NTL4Bolivia 2.1 adds a monthly dataset, `viirs-like-monthly-original`: the zonal statistics of Cheng et al.'s
(2026) monthly VIIRS-like images, April 1992 – December 2024, for the same 343 units on the same grid as the
annual VIIRS-like. Its months up to March 2012 are reconstructed from DMSP; from April 2012 they are VIIRS. This
amendment fixes, before it runs, how the monthly seam is checked, and the rule that decides whether a reharmonized
monthly dataset is built.

**What is checked.**
- **Dataset and statistics:** `viirs-like-monthly-original`, `ntl_mean` (plain mean over land) and `ntl_pw`
  (population-weighted mean), each on its own.
- **Seam:** March 2012 → April 2012.
- **Step:** December 2016 → January 2017 (the VIIRS input step, as in §1).
- **Units:** the common fifths of `datasets/_shared/units.csv`, as in §1.
- **Measure:** logs. A unit-month at 0 is missing in logs.

**Windows and blocks.**
- A **window** is a 12-month change, month t → the same month a year later. Each window compares a month with
  the same calendar month, so the seasons cancel: the rains, and the months without a cloud-free observation that
  the source records as 0.
- A window is **ordinary** if both its months are in one era and it does not cross January 2017
  (t < 2017-01 ≤ t + 12).
- A **seam window** starts in April 2011 … March 2012, so it ends in April 2012 … March 2013 and crosses the seam.
  There are 12.
- A **block** is 12 windows with consecutive start months. Its **statistic for fifth q** is the mean, over its
  12 windows, of the median log change of the fifth's units.
- An **ordinary block** has 12 ordinary windows. The **seam block** is the 12 seam windows: every calendar month
  once, so it is the monthly form of a one-year change across the seam.

**M1. Seam continuity by fifth** (monthly C1). For each fifth, z is the seam block's statistic minus the median of
the ordinary blocks', over 1.4826 times their median absolute deviation. Its rank p is (the number of ordinary
blocks with |z| at least the seam's, plus 1) over (the number of ordinary blocks, plus 1). A fifth fails if
p ≤ 0.05. The gradient, Q1 − Q5, is tested on the same scale. M1 passes if no fifth fails and the gradient does
not fail. The code is C1's (`evaluation/run.py`, `standardize`).

**M2. Power of M1** (monthly C2). Each ordinary block in turn is a placebo seam: fifth q's statistic is shifted
by δ × (1, 0.75, 0.5, 0.25, 0) for q = 1 … 5, with δ = 0.25, 0.5 and 1.0. The other ordinary blocks are the
reference. The power is the share of placebos that M1 flags. The gate is a power of at least 0.8 at δ = 0.5. The
share flagged at δ = 0 is reported as M1's **false-alarm rate**: how often M1 fails a block with no seam.

**M3. The one-month jump, seasonally adjusted.**
- **Adjustment:** each unit's log series has its era's calendar-month profile taken out. For era e and calendar
  month c, the profile is the mean over the era's years of the log measure in month c, centred on the mean of the
  era's 12 monthly means. The two eras get their own profiles because their seasons differ: the VIIRS era's
  rainy months lose light to unobserved pixels the source records as 0; the reconstructed months do not.
- **Test:** the adjusted change March 2012 → April 2012, by fifth, against every other one-month change inside one
  era that does not cross January 2017 (390 changes). z, rank p, the fail rule and the gradient are as in M1.
  M3 passes if no fifth fails and the gradient does not fail.
- **Power and false alarms:** computed as in M2, and reported, not gated.

**M4. The January 2017 step** (descriptive). M1 and M3 at December 2016 → January 2017:
- the 12 windows starting January … December 2016 against the ordinary blocks;
- the adjusted change December 2016 → January 2017 against M3's one-month changes.

M4 is reported but does not decide anything. It shows whether the monthly series carries the step that the annual
reharmonization corrects.

**M5. Annual consistency** (descriptive). The months' yearly means against the annual dataset, unit by unit
(`pipelines/originals/monthly_vs_annual.py`).

**Decision rule** (owner, 2026-12-06): `viirs-like-monthly-reharmonized` is built **unless**, for both `ntl_mean`
and `ntl_pw`:
- M1 passes;
- M2's power at δ = 0.5 is at least 0.8;
- M3 passes.

If either statistic misses any of the three, the monthly dataset is reharmonized, with one link for each family,
as the annual one is.

**What does not change.**
- The annual criteria, the frozen labels, the Holm families, the decision rules, the seed and every number:
  `evaluation/run.py` and its outputs are untouched, and its check against 1.0 still holds byte for byte.
- The monthly datasets are not evaluated by C3–C10, whose benchmarks are annual (censuses, the atlas). They
  receive no recommendation for L, W or S, and the documents and the website say so.
- The seam check's numbers are in `evaluation/results/monthly/<dataset>/<statistic>.json`. Its report is
  `evaluation/MONTHLY.md`.
