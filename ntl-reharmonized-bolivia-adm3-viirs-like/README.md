# Reharmonized VIIRS-like night lights for Bolivia's 343 municipalities, 1992–2024 (v1.1.1)

This is a municipal panel of night light for Bolivia, built so that the years 1992–2011 and
2012–2024 can be compared on one scale. It starts from the same source as the published panel
(`../ntl-popweighted-bolivia-adm3-viirs-like/`, v3.1.1): the VIIRS-like series of Cheng et al.
(2026). It reharmonizes total light and, since v1.1, the population-weighted mean. It removes the
two breaks that make that series hard to use for long-run municipal comparisons:

- **The 2011→2012 seam.** The source changes there, from a reconstruction made from DMSP-OLS to
  VIIRS observations. At the seam:
  - the dimmest fifth of municipalities jumps a median +1.35 log points (2011→2013);
  - the second fifth +0.45;
  - the three brightest fifths change by −0.09 to +0.09.
- **The January 2017 step.** The VIIRS inputs change upstream. The dimmest fifth then rises +0.56
  in one year, against at most +0.25 in its other one-year changes.

**How each break is removed:**

- **The 2017 step:** an additive offset (+0.085 nW/cm²/sr) is removed on the pixels, and one
  detection floor (0.18 nW) is applied to every VIIRS year.
- **The seam:** each municipality's 1992–2011 values are put on the VIIRS scale by one factor: its
  VIIRS light divided by an emulated reconstruction of 2013. That emulation carries the 2011
  reconstruction forward with the change that DMSP, which continues to 2013, actually observed. The
  factors are shrunk toward brightness-fifth and department means, and each comes with a 95 %
  interval.

![The seam by brightness fifth](outputs/figures/fig1_seam_by_fifth.png)

## Status: what passes and what does not

| | result |
|---|---|
| **Seam by fifth** (pre-specified test B-1) | **passes:** 2011→2013 changes −0.04 … +0.10, all inside ordinary two-year ranges. Weak by construction: a link that sets every change to zero passes too (see below). |
| **Seam gradient** Q1 − Q4 (B-2) | **passes:** −0.06, against +1.45 in the published series |
| **Link uncertainty** (LC-1, bar 85 %) | **passes, narrowly, pooled:** 85.5 % coverage of nominal 95 % intervals on held-out tasks; 83 % at the link's two-year horizon and in a backtest of the published intervals. Too narrow: widen them (METHODS §11) |
| **Agreement with census asset change**, 2001→2013 | **higher, not significant after correction:** partial r 0.247 against 0.146; 95 % CI of the difference [0.008, 0.200], Holm p 0.21; series that never cross the seam do as well |
| **Agreement with census electrification change** | **unchanged:** 0.177 against 0.193 |
| **2017 step, dimmest two fifths** (V-1) | **fails:** Q1 +0.42 against an ordinary range of −0.14 … +0.30; Q2 +0.25 against −0.13 … +0.24 |
| **The emulator's own accuracy** (EM-1, EM-2, EM-4) | **fails:** median municipal error 0.17–0.20 log points, carried into the intervals |
| **Pre-registered alternatives A and B** (forward operator) | **fail** the seam tests; built and reported, not published as products |
| **v1.1: population-weighted mean,** seam (B-1pw, B-2pw) | **passes:** every fifth +0.04 or less, against +5.90 (Q1) in the published series. Weak by construction |
| **v1.1: its link uncertainty** (LC-1pw, bar 85 %) | **fails:** 80 % coverage (64 % in Q1); widen its intervals |
| **v1.1: check against Cheng et al.'s own Jan–Mar 2012** (CM-1) | **passes, within noise:** the emulator's median error 0.249 against persistence's 0.268 (95 % CI of the difference −0.059 … +0.007); r = 0.33 |

**Read before use:**

1. **The seam tests are weak by construction.** Each municipality's 2011→2013 change is the
   emulator's DMSP-driven prediction, accurate to about 0.2 log points, plus, in the dim fifths,
   part of the unit's own raw jump that shrinkage returns. Where DMSP is dark in both years, the
   prediction is no change, so every range test is passed by construction; a link that sets every
   change to zero passes too.
2. **Era-1 growth is the reconstruction's own.** Within 1992–2011 each municipality's growth is
   exactly the published reconstruction's. For the dimmest fifth that growth contradicts the census:
   light grows the least of any fifth while electrification rises 42 points, the most. With fifths
   formed on 2011 the light falls; formed on 2001 it rises a little (+0.19), so whether it falls
   depends on the grouping year (METHODS §8.6).
3. **Scope.** Total light (and per person) and, since v1.1, the population-weighted mean are
   reharmonized. Lit area and lit mean are not.
4. **The population-weighted mean of dim units before 2012** rests almost entirely on the link. In
   the dimmest fifth the link multiplies the reconstruction's value by a median of about 250, and
   its intervals are too narrow (LC-1pw).
5. **The intervals are too narrow, and their errors are shared** (2026-12 audit). To cover 95 % of
   held-out errors, the half-width of the link's interval must be multiplied by about 2.1 in the two
   dimmest fifths, 1.6 in Q3, 1.2 in Q4 and 1.4 in Q5. The errors are partly common to a fifth and
   spatially correlated, so sums of unit bounds, not independent redraws, bound an aggregate. The
   link also carries the noise of its single anchor year, VIIRS 2013.

METHODS.md §10–11 gives the limitations and guidance in full. v1.1.1 corrects the documents after
an independent audit (`../AUDIT_2026-12.md`); no value changes.

## Files

| path | content |
|---|---|
| `outputs/panel/ntl_reharmonized_bolivia343_panel.csv` | **the panel:** 343 units × 33 years = 11,319 rows, 40 columns (v1.0's 28, then 12 for the population-weighted mean) |
| `outputs/panel/ntl_reharmonized_bolivia343_panel_variables.csv` | variable dictionary: label, units, formula, notes |
| `outputs/rasters/ntl_viirslike_vstar_bolivia_{2012..2024}.tif` | the corrected VIIRS era V\* (15″, float32, nW/cm²/sr, COG) |
| `outputs/validation/links.csv` | every unit's raw and shrunk links (total light; `pw_*` population-weighted), variance, weight, prior |
| `outputs/validation/s*_*.json`, `explore_*.json` | each step's results and provenance (versions, input SHA-256) |
| `outputs/validation/preregistered_products.csv` | the pre-registered products A and B, for the record |
| `outputs/figures/fig1…fig7_*.png` | the figures of METHODS §9 |
| `outputs/SHA256SUMS` | checksums of every output |
| `METHODS.md` | the method, step by step, written to be used in a paper |
| `PREREGISTRATION.md` | the tests and bars fixed before steps 3–6, three amendments, one erratum |
| `DECISIONS.md` | every judgement call (H01–H21), with reasons and rejected alternatives |
| `REPLICATION.md` | environment, commands, run time, inputs and outputs |
| `CHANGELOG.md` | what was done, in order |
| `harmonize/` | the code: `common.py`, steps `s0`–`s7`, `explore/` |
| `inputs/` | v1.1's downloaded inputs (WorldPop 2024; Cheng et al.'s six monthly crops), their sources, sizes and checksums |
| `run_all.sh` | rebuilds everything from the inputs |

## Main columns

| column | meaning |
|---|---|
| `ntl_sum_rh` | **reharmonized total light, VIIRS scale** (nW/cm²/sr × pixels) |
| `ntl_sum_rh_lo`, `ntl_sum_rh_hi` | 95 % interval, 1992–2011 (link uncertainty) |
| `ntl_pc_rh` | per person (census population) |
| `ntl_sum_rh_rs` | the same series on the reconstruction's scale |
| `link_ln`, `link_sd`, `link_source` | the unit's link factor, its uncertainty, and whether it is estimated or the prior |
| `flag_rh_missing` | reconstruction is 0: no VIIRS-scale level (307 unit-years) |
| `fifth_2011`, `viirs_phase`, `partial_year` | the grouping used by the tests; the 2017 phase; April–December years |
| `ntl_sum_raw`, `ntl_sum_panel` | the source totals recomputed here, and the published values |
| `ntl_pw_rh` (+ `_lo`, `_hi`, `_rs`) | **v1.1: reharmonized population-weighted mean** (nW/cm²/sr), WorldPop 2024 weights |
| `link_pw_ln`, `link_pw_sd`, `link_pw_source` | its link, uncertainty and source |
| `ntl_pw_raw`, `ntl_pw_panel`, `flag_pw_rh_missing` | the source PW recomputed here, the published `ntl_pw_mean`, and the missing flag (609 unit-years) |

Merge with the published panel or its boundaries on `geo_id`, or with INE tables on `ine_mun_id`
(read it as text).

## Rebuild

Requires `uv`, the repository's `rasters/` and published panel folder, and `inputs/` (WorldPop and
the monthly crops; `inputs/README.md` says how to fetch them again).

```sh
./run_all.sh
```

This takes about 6 minutes and needs about 7 GB of memory. REPLICATION.md has the details.

## Cite

Cite this panel together with its source and the published panel:

- Cheng et al. (2026), *ESSD*, https://doi.org/10.5194/essd-18-3449-2026 (the light source);
- Chiovelli et al. (2026), *The Economic Journal*, https://doi.org/10.1093/ej/ueaf134 (the DMSP-like
  series used as transfer standard);
- WorldPop (2025), https://doi.org/10.5258/SOTON/WP00839 (population weights, v1.1);
- Cheng, Zhou and Li (2026), HKU Data Hub, https://doi.org/10.25442/hku.31321315.v2 (the monthly
  reconstruction of check CM, v1.1);
- Mendez (2026), the published panel v3.1.1.

The full list is in METHODS.md §13.
