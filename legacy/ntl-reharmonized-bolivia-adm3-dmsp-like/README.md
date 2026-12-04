# Reharmonized DMSP-like night lights for Bolivia's 343 municipalities, 1992–2024 (v1.0.1)

This is a municipal panel of night light for Bolivia, built so that the years 1992–2013 and
2014–2024 can be compared on one scale. It starts from the same source as the published DMSP-like
panel (`../ntl-popweighted-bolivia-adm3-dmsp-like/`, v1.0): the DMSP-like series of Chiovelli et
al. (2026). It reharmonizes two measures, **total light** and the **population-weighted mean**.

**What it fixes:**

- **The 2013→2014 switch.** The source changes from DMSP-OLS observations (1992–2013) to VIIRS
  mapped to DMSP-like numbers by a model ("derived", 2014–2024). At the switch, total light of the
  second-dimmest fifth of municipalities jumps a median +0.87 log points, while the brightest fifth
  falls −0.10. No municipality of the dimmest fifth is lit by DMSP in 2013.
- **The January 2017 change of the VIIRS input.** The third fifth's 2016→2017 change, +0.39, is the
  largest of its derived-era years.
- **The missing 2009 top-coding correction.** No 2009 pixel reaches DN 55, against 190–600 a year in
  2005–2013; the source does not say why. The national total falls 7 % in 2008→2009 and then rises
  40 %.

**How each is fixed:**

- **The switch:** each municipality's DMSP years are put on the derived scale by one factor. The
  factor is its emulated derived light of 2013 divided by its DMSP light of 2013. An emulator of the
  derived era's VIIRS→DN model, trained on 2014, gives "what the derived series would have shown in
  2013". The factors are shrunk toward brightness-fifth and department means, and each comes with a
  95 % interval.
- **The 2017 change:** the January 2017 offset of the VIIRS input, estimated by the reharmonized
  VIIRS-like product (0.085 nW/cm²/sr), is carried through the same emulator. Years from 2017 are
  scaled by the ratio of the emulated values without and with the offset.
- **2009:** pixels at the 2009 ceiling that are top-coded in 2008 or 2010 take the geometric mean of
  their 2008 and 2010 values.

![The switch by brightness fifth](outputs/figures/fig1_switch_by_fifth.png)

## Status: what passes and what does not

All tests were fixed in `PREREGISTRATION.md` before they ran.

| | result |
|---|---|
| **Switch by fifth,** total light (B-1) | **passes:** 2013→2014 changes +0.10 to +0.36, inside each fifth's range of one-year changes |
| **Switch by fifth, strict** (B-1s: derived-era range only) | **fails, narrowly:** Q3 +0.36 against a derived-era maximum of +0.35, because of the shrinkage step (the emulator alone gives +0.21). Q2, Q4 and Q5 pass |
| **Switch gradient** Q2 − Q5 (B-2) | **passes:** +0.23, against +0.97 in the published series |
| **National change at the switch** (B-3) | **passes:** +0.11, inside the national one-year range |
| **Population-weighted mean:** B-1pw, B-2pw | **pass** (gradient −0.04 against +0.31 raw), but the raw series passes them too. B-1spw **fails** (Q3 +0.39 against +0.29); raw fails it in three fifths |
| **2017 change** (V-1d, reported) | **removed:** every fifth's 2016→2017 change is inside its other one-year changes; the step statistic is no longer identified |
| **2009 repair** (TC-1) | **passes:** on three mimicked years, national error falls from −8 … −25 % to +0.2 … −5.6 %. Weak: no repair also passes in 2006 |
| **Link uncertainty** (LC-1, NC-1, bar 85 %) | **pass, pooled:** 91 % (emulator) and 94 % (DMSP year noise) coverage of nominal 95 % intervals; too narrow in the dimmest fifths (79 %, 73 %) and heavy-tailed |
| **The emulator's accuracy** (EM-1 to EM-4) | **3 of 4 pass:** median municipal error 0.066–0.076. EM-2 fails on two of three tasks (Q2 +0.146, Q1 −0.126) |
| **Agreement with census change** 2012→2024 | **no gain:** electricity −0.01 against +0.03; assets +0.09 against +0.09. Population-weighted, electricity falls from +0.13 to +0.03 (difference CI [−0.21, +0.01]) |

**Read before use:**

1. **The switch tests are weak by construction.** A municipality's 2013→2014 change is the
   emulator's prediction of one derived-era year of growth. The link's accuracy is what LC-1 and
   NC-1 test, and the census benchmark does not show an improvement.
2. **Links of dim municipalities are very uncertain.** One DMSP year anchors each link, and DMSP's
   year-to-year noise in dim municipalities is about 0.5 log points. Over the DMSP-era values, the
   median 95 % interval spans a factor of about 8 in the second and third fifths, against about 1.9
   in the brightest. The 22 values of the dimmest fifth all rest on a prior link (a factor of
   about 77). The prior and its width are set largely by seven links that rest on a near-zero 2013
   total (METHODS §6.3).
3. **Half of the DMSP years are missing on the derived scale.** In 3,833 of the 7,546 unit-years
   of 1992–2013, DMSP reads zero, and a ratio cannot turn a zero into a level. The DMSP-scale twin
   (`ntl_sum_rh_ds`) keeps them as zeros.
4. **Growth inside the DMSP era is DMSP's own,** apart from 2009. The reharmonization changes levels
   across the switch, not trends within 1992–2013.
5. **The national level of the DMSP years is a convention.** It is set by the 2014–2024 mapping,
   which puts them about 10 % below DMSP. The DMSP-scale twin (`_ds`) is the other anchor. Each
   unit's growth is the same under both; the growth of sums is not (national 2014→2024 +0.49
   against +0.59; METHODS §5.5).
6. **The intervals cover the link only** (2026-12 audit). They do not include DMSP's noise in the
   year they bound, their errors are partly shared within a fifth, and they are too narrow in Q1 and
   Q5. Redraw links with a common draw per fifth, not independently (METHODS §8.4, §11).

METHODS.md §10–11 gives the limitations and guidance in full. v1.0.1 corrects the documents after
an independent audit (`../AUDIT_2026-12.md`); no value changes.

## Files

| path | content |
|---|---|
| `outputs/panel/ntl_reharmonized_dmsplike_bolivia343_panel.csv` | **the panel:** 343 units × 33 years = 11,319 rows, 39 columns |
| `outputs/panel/ntl_reharmonized_dmsplike_bolivia343_panel_variables.csv` | variable dictionary: label, units, formula, notes |
| `outputs/validation/links.csv` | every unit's raw and shrunk links (total and population-weighted), variances, weights, priors |
| `outputs/validation/s*_*.json`, `explore_*.json` | each step's results and provenance (versions, input SHA-256) |
| `outputs/figures/fig1…fig4_*.png` | the figures of METHODS §9 |
| `outputs/SHA256SUMS` | checksums of every output |
| `METHODS.md` | the method, step by step, written to be used in a paper |
| `PREREGISTRATION.md` | the tests and pass bars, fixed before the link, the products and the tests were run (exploratory emulator fits and the raw link's fifth medians had been seen; its opening section lists them) |
| `DECISIONS.md` | every judgement call (M01–M15), with reasons and rejected alternatives |
| `REPLICATION.md` | environment, commands, run time, inputs and outputs |
| `CHANGELOG.md` | what was done, in order |
| `harmonize/` | the code: `common.py`, steps `s0`–`s6`, `explore/` |
| `run_all.sh` | rebuilds everything from the inputs |

## Main columns

| column | meaning |
|---|---|
| `ntl_sum_rh` | **reharmonized total light, derived scale** (DN × pixels) |
| `ntl_sum_rh_lo`, `ntl_sum_rh_hi` | 95 % interval, 1992–2013 (link uncertainty) |
| `ntl_sum_rh_ds` | the same series on the DMSP scale |
| `ntl_pw_rh` (+ `_lo`, `_hi`, `_ds`) | **reharmonized population-weighted mean** (DN), WorldPop 2024 weights |
| `ntl_pc_rh` | total light per person (census population) |
| `link_ln`, `link_sd`, `link_source` | the unit's link, its uncertainty, and whether it is its own (shrunk) or the prior; `link_pw_*` for PW |
| `adj_2009_*`, `adj_2017_*` | the 2009 repair and the 2017 offset-transfer factors |
| `flag_rh_missing`, `flag_pw_rh_missing` | DMSP is zero: no derived-scale level |
| `fifth_2011`, `era`, `vnl_phase` | the grouping of the tests; DMSP or derived; the 2017 phase |
| `ntl_sum_raw`, `ntl_pw_raw`, `*_panel` | the source values recomputed here, and the published ones |

Merge with the published panel or its boundaries on `geo_id`, or with INE tables on `ine_mun_id`
(read it as text).

## Rebuild

Requires `uv`, the repository's `rasters/`, the published DMSP-like and VIIRS-like panel folders,
and the reharmonized VIIRS-like package next to this one. That package supplies the WorldPop input,
the 2017 offset and, for one exploration, its corrected rasters.

```sh
../ntl-reharmonized-bolivia-adm3-viirs-like/run_all.sh   # first, if its outputs are not there
./run_all.sh
```

This takes about 4 minutes, after the VIIRS-like package's 6. REPLICATION.md has the details.

## Cite

Cite this panel together with its source and the published panel:

- Chiovelli et al. (2026), *The Economic Journal*, https://doi.org/10.1093/ej/ueaf134, and their data
  (Zenodo, https://doi.org/10.5281/zenodo.20558766);
- Cheng et al. (2026), *ESSD*, https://doi.org/10.5194/essd-18-3449-2026 (the VIIRS input of the
  emulator);
- WorldPop (2025), https://doi.org/10.5258/SOTON/WP00839 (population weights);
- Mendez (2026), the published DMSP-like panel v1.0.

The full list is in METHODS.md §13.
