# Methods: reharmonizing the VIIRS-like night-light series for Bolivia's 343 municipalities, 1992–2024 (v1.1)

This document describes the method step by step. It is written so it can be lifted into a paper.
Every number in it comes from a file under `outputs/validation/`. The file is named next to the
number, and REPLICATION.md says how to rebuild it. The scripts are in `harmonize/`. The
pre-specified tests and their amendments are in PREREGISTRATION.md. The choices made along the
way, and why, are in DECISIONS.md (H01–H20).

**Version 1.1** adds, under PREREGISTRATION Amendment 3, two things:

- the population-weighted mean (§3, §7.6, §8.7);
- check CM, against Cheng et al.'s own January–March 2012 reconstruction (§5.5).

Every v1.0 method and number is unchanged.

**Contents**

1. Data and notation
2. Diagnosis: what goes wrong at the 2011→2012 seam
3. Zonal aggregation and reproduction of the published panel
4. Inside the VIIRS era: the January 2017 step and the detection floor
5. Bridging the seam with DMSP: emulating the reconstruction in 2012–2013
6. A forward operator from VIIRS to the reconstruction, and why it fails
7. The reharmonized series: a per-municipality link through the emulated overlap year
8. Validation
9. Results
10. Limitations
11. Guidance for users
12. Research process and pre-specification
13. References

---

## Summary

**The problem.** The VIIRS-like series of Cheng et al. (2026) has two parts:

- **1992–2011:** a reconstruction that a neural network makes from DMSP-OLS images;
- **2012–2024:** VIIRS observations.

The two parts are calibrated to agree at the global and pixel level (§1.5). Summed over Bolivia's
municipalities, though, they disagree in a way that depends on how bright a municipality is. From
2011 to 2013:

- the dimmest fifth of municipalities gains a median **+1.35 log points**;
- the brightest fifths change by **−0.10 to +0.09**;
- in an ordinary two-year window inside either era, the dimmest fifth changes by −0.15 to +0.67.

A second, smaller break sits inside the VIIRS era, in January 2017, when the upstream VIIRS inputs
change.

**What we do.** We correct the VIIRS era and then link the two eras unit by unit.

1. **The VIIRS era (pixel level).** We remove an additive offset of +0.085 nW/cm²/sr that appears
   on lit pixels from 2017. We then apply one detection floor, 0.18 nW, to every VIIRS year.
2. **The overlap year.** The DMSP record continues to 2013. We use it as a *transfer standard*: an
   emulator learns, on 1993–2011, how the reconstruction changes when DMSP changes. It then carries
   each municipality's 2011 reconstruction forward to 2013 with the observed DMSP change. This gives
   an emulated 2013 reconstruction, which sits beside the real 2013 VIIRS image.
3. **The link.** Each municipality's reconstruction-era series is rescaled by one factor: the ratio
   of its VIIRS light to its emulated reconstruction light in 2013. The factor is shrunk toward
   brightness-fifth and department means, with an empirical-Bayes model. Its measurement error
   variance is taken from the emulator's own out-of-sample errors.

The result is a single series on the VIIRS scale for 1992–2024, with a 95 % interval for every
reconstruction-era value.

**What it achieves, and what it does not.**

- **Achieved:**
  - The brightness-graded seam is gone. The 2011→2013 change of every fifth now lies inside its
    ordinary within-era range: Q1 −0.04, Q4 +0.02, gradient −0.06 against a raw +1.45.
  - The stated link uncertainty is close to calibrated: 85.5 % coverage of nominal 95 % intervals on
    held-out emulator tasks, against a pre-set bar of 85 %.
  - The 2001→2013 change of the reharmonized series agrees better with census changes in household
    assets: partial r 0.247 against 0.146 for the raw series, 95 % CI of the difference [0.008,
    0.200].
- **Not achieved:**
  - The seam tests are weak by construction. Each unit's 2011→2013 change is the emulator's
    DMSP-driven prediction, and that prediction has a municipal error of about 0.17–0.20 log points.
  - The dimmest fifth still jumps in January 2017: +0.42, against an ordinary range of −0.14 to
    +0.30.
  - Within 1992–2011 the series keeps the reconstruction's own municipal dynamics. For the dimmest
    fifth these contradict the census: the census shows electrification rising by 42 points while
    the reconstruction's light falls.
  - The two pre-registered alternatives, a forward operator H and a link through H, failed their
    seam tests and are not published as products.

**Version 1.1.**

- **The population-weighted mean** (`ntl_pw_rh`) is reharmonized by the same link.
  - Its seam is far larger than total light's: Q1 +5.90 log points from 2011 to 2013. In the
    reharmonized series every fifth is ordinary (+0.04 at most).
  - Its stated link uncertainty is too narrow: 80 % coverage of nominal 95 % intervals, against a
    bar of 85 % (LC-1pw fails).
- **Check CM.** Cheng et al. publish no reconstructed 2012 or 2013. Their January–March 2012 months
  are the only reconstruction after 2011. Against them, the emulator's 2011→2012 prediction beats
  persistence, narrowly: median error 0.249 against 0.268, correlation 0.33.

---

## 1. Data and notation

### 1.1 The light source

**VIIRS-like annual composites** (Cheng et al. 2026; data: Cheng, Zhou and Li 2026, v2), on a
15″ grid (~464 m), in nW/cm²/sr:

- **1992–2011 (era 1):** each year is the mean of monthly images reconstructed from DMSP-OLS by the
  NightNet model. The model was trained on global DMSP–VIIRS pairs for 2013, with Landsat and
  impervious-surface inputs.
- **2012–2024 (era 2):** each year is the mean of EOG monthly VIIRS composites, gap-filled and
  outlier-capped.
- **Partial years:** 1992 and 2012 average April–December only.

We use the 33 annual GeoTIFFs cropped to Bolivia's bounding box (`rasters/viirs-like/`, 2,927 ×
3,178 pixels, no nodata). These are the files the published panel was built from, and each is
verified against its published SHA-256 (§3).

### 1.2 Units and the published panel

**Units:** the 343 municipalities and indigenous territories (TIOC) of the 2024 census, on SDSN
Bolivia's 2025 boundaries (`geo_id`).

**Published panel:** *Population-weighted nighttime lights for Bolivia's 343 municipalities,
1992–2024* (Mendez 2026, v3.1.1; `ntl-popweighted-bolivia-adm3-viirs-like/`). It aggregates the same
rasters on WorldPop's 93 m sub-grid. Its claims register documents the brightness-graded seam
(claims SEAM-02 and SEAM-04) and earlier attempts to bridge it (BRG-01 to BRG-05).

Three things are taken from the published panel:

- the 2011 population-weighted mean `ntl_pw_mean`, which defines the brightness fifths;
- census population `pop_census`;
- the census benchmarks of electricity coverage and household assets (INE 2001, 2012).

### 1.3 The transfer standard

**DMSP-like annual composites** (Chiovelli et al. 2026), 1992–2024, on a 30″ grid (~928 m), in
digital numbers (DN). The years we use, 1993–2013, are DMSP-OLS observations; the series' 2014–2024
values are derived from VIIRS. The DMSP satellite changes in 2010 (F16 → F18), so 2010–2013 are
all F18.

The 30″ grid is offset from the 15″ grid by half a 15″ pixel, so the two grids do not nest. DMSP is
therefore resampled to the 15″ grid by area-weighted averaging (`rasterio`, `Resampling.average`).

### 1.4 Notation

| symbol | meaning |
|---|---|
| p, i, t | pixel (15″), unit (municipality/TIOC), year |
| x[p,t] | source raster value: reconstruction R[p,t] for t ≤ 2011, VIIRS V[p,t] for t ≥ 2012 |
| V′, V\* | VIIRS after the 2017 offset; after the offset and the common floor (§4) |
| D̃[p,t] | DMSP-like on the 15″ grid, optionally Gaussian-blurred |
| R̂[p,τ] | emulated reconstruction for τ = 2012, 2013 (§5) |
| f[i,p] | share of pixel p lying in unit i (§3) |
| S[i,t] = Σ_p f[i,p] x[p,t] | a unit's total light (S\*, Ŝ, R for V\*, R̂, R) |
| Q(i) ∈ {1..5} | brightness fifth of unit i: quintile of its 2011 `ntl_pw_mean` (1 dimmest) |
| L[i] | unit i's link factor from the reconstruction scale to the VIIRS scale (§7) |
| "lit" | x > 0.4 nW/cm²/sr, the published panel's lit threshold |

**Test conventions** (PREREGISTRATION.md, common definitions):

- **Change of a fifth:** the median over units of Δln S, on units with S > 0 at both ends.
- **Within-era two-year range:** the minimum and maximum of a fifth's change over the windows
  1993→1995 … 2009→2011 and 2013→2015 … 2022→2024 (27 windows; partial years excluded).
- **Gradient:** the change of Q1 minus the change of Q4.

### 1.5 Global calibration and the country scale

Cheng et al. (2026) join the two eras with global data:

- **Training:** NightNet is trained on tiles cut from the global 2013 DMSP and VIIRS images.
- **Calibration over time:** the reconstructed months are aligned with the observed VIIRS months of
  April 2012 to April 2013 (the stretching method of Chen et al. 2021). The reconstructed annual
  values are calibrated to the 2013 annual VIIRS composite.
- **Evaluation:**
  - agreement in levels in 2012, per pixel and per city, for the globe, by continent and for ten
    countries (Canada, the United States, Germany, Australia, Japan, China, South Africa, Mexico,
    Brazil and India);
  - continuity over time, shown with global and continental monthly totals.

**What these checks do not ask.** None asks whether the units of one country change across the
join as they change in ordinary years. Two kinds of evidence are compatible with a join that
depends on brightness within a country:

- agreement in levels within one year (a pixel or city R²);
- smooth totals over large regions, where gains in dim places and losses in bright ones cancel.

**Bolivia.** Bolivia is not among the countries checked, and its municipalities do not join (§2.3,
§8.1). From 2011 to 2013:

- the national total changes by +0.179 log points, inside its range of ordinary two-year changes
  (−0.065 to +0.224);
- the dimmest fifth changes by +1.35, against an ordinary range of −0.15 to +0.67.

A harmonization that holds for the world, or for a country's total, need not hold for the
municipalities of one country.

**What this product does.** It corrects the join for one country, at the municipal scale:

- with that country's own data: DMSP's continuation to 2013 is the transfer standard (§5);
- with tests against that country's own within-era changes (§8).

---

## 2. Diagnosis: what goes wrong at the 2011→2012 seam

The numbers below are from `harmonize/s0_diagnose.py` (`s0_diagnose.json`). They are measured
inside Bolivia, on 5.23 million pixels.

### 2.1 At the pixel level, the two eras disagree about where the dim light is

**Agreement between years.** Pixel agreement drops at the seam. The table shows the correlation of
ln(x + 0.1) and the overlap of lit pixels (Jaccard index):

| pair | r | Jaccard (lit) |
|---|---|---|
| 2009 → 2011 (reconstruction) | 0.925 | 0.704 |
| 2013 → 2015 (VIIRS) | 0.949 | 0.747 |
| 2011 → 2013 (across the seam) | 0.821 | 0.506 |

**Blur explains only part of it.** Blurring VIIRS 2013 with a Gaussian raises its correlation with
the 2011 reconstruction from 0.821 to at most 0.875 (σ = 2 px, ~0.9 km). The rest is not blur.

**Calibration curves.** Binning pixels by one image and reading the other, 2011 against 2013:

- **Bright pixels agree.** Where VIIRS 2013 is ≥ 10 nW, the reconstruction is lit in 99 % of
  pixels, with a median of 12.0 (VIIRS bin 10–30) and 33.9 nW (VIIRS bin ≥ 30).
- **Dim lit pixels mostly disagree:**
  - Where VIIRS 2013 is 0.4–1 nW, the reconstruction is lit in only 40.8 % of pixels.
  - Conversely, 104,136 pixels carry reconstruction values of 0.05–0.4 nW: a dim haze holding
    6.5 % of the reconstruction's light. VIIRS sees light above 0.4 nW in only 8.6 % of them.
- **VIIRS finds dim light the reconstruction lacks:** 42,337 pixels at 0.05–0.4 nW, holding 3.3 %
  of 2013 light. The reconstruction is lit in only 12.2 % of them.

### 2.2 What DMSP can and cannot see

DMSP 2013 against VIIRS 2013, by VIIRS bin:

| VIIRS 2013 | DMSP reads zero | median DN |
|---|---|---|
| < 0.4 nW | 99.4 % | — |
| 0.4–1 nW | 40 % | 1 |
| 1–3 nW | 20 % | 5.7 |
| 3–10 nW | 5.4 % | 21 |
| ≥ 10 nW | 2.4 % | 52.3 |

**Two biases of the DMSP sensor:**

- **It misses dim light.** It reads zero in 40 % of the pixels that VIIRS sees at 0.4–1 nW.
- **It spreads light around bright sources (blooming).** 52.1 % of the pixels DMSP sees as lit
  are dark to VIIRS (< 0.4 nW).

The reconstruction inherits both, despite its land-cover inputs. This is why the dim haze around
towns of §2.1 is lit in the reconstruction and dark in VIIRS, and why scattered dim settlements are
lit in VIIRS and dark in the reconstruction.

### 2.3 At the municipal level, the seam is brightness-graded

**Median Δln S by fifth** (Q1 dimmest), using the published panel's totals:

| window | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| 2009 → 2011 (reconstruction) | −0.14 | +0.09 | +0.15 | +0.16 | +0.17 |
| 2011 → 2012 (seam) | **+1.16** | +0.29 | −0.18 | −0.27 | −0.11 |
| 2011 → 2013 (seam) | **+1.35** | +0.45 | −0.05 | −0.10 | +0.09 |

**Interpretation.** Dim municipalities, whose light is scattered dim settlements, are much
brighter in VIIRS than in the reconstruction. Bright ones, whose reconstruction carries a blooming
halo, are a little dimmer. The national total, which bright places dominate, shows no break:
+5.3 % into 2012 and +19.6 % (0.179 log points) to 2013, inside its ordinary two-year range.

### 2.4 Consequences for the design

1. **Pixel-level smoothing cannot repair the seam.** The two eras do not measure the same thing
   with different noise. They place dim light in different pixels, in a pattern that depends on
   the surroundings (§6 shows that even a calibrated spatial operator cannot reproduce it).
   Smoothing a pixel's time series across 2011–2012 would blend two different maps.
2. **Within an era, pixel-level corrections are sound.** The January 2017 change is a change of the
   same sensor's processing, visible as a shift of the same pixels (§4).
3. **Across the seam, the correction must be per municipality.** A municipality's error is a
   stable property of its settlement pattern. A correction that depends only on brightness, such as
   a fifth-level or brightness-curve adjustment, leaves the within-fifth spread untouched; that
   spread has an IQR of 0.28–2.0 log points (§7).
4. **There is no overlap year.** The series contains no year observed by both sources. An overlap
   must be built, and the DMSP record, which runs to 2013, is the only bridge that crosses 2011–2013
   with one instrument (§5).

---

## 3. Zonal aggregation and reproduction of the published panel

`harmonize/s1_inputs_and_weights.py` (`s1_inputs_and_weights.json`).

### Inputs

All 70 inputs are verified against their published SHA-256:

- 66 rasters (`rasters/SHA256SUMS`);
- the panel CSV, the boundaries, and the two census tables (the package's `SHA256SUMS`).

v1.1 adds a 71st, the WorldPop 2024 grid, checked against the SHA-256 recorded at download
(`inputs/README.md`).

A mismatch stops the pipeline.

### Weights

Each 15″ pixel is split into 5 × 5 cells of 3″ (~93 m, WorldPop's grid, which the published panel
uses). Each cell is assigned to the unit containing its centre: units are rasterized at 3″ in
strips, with `rasterio.features.rasterize`. Then

  f[i,p] = (cells of p inside i) / 25,  S[i,t] = Σ_p f[i,p] x[p,t].

The resulting weights cover 5,324,764 unit–pixel pairs on 5,232,107 pixels, and no cell is
assigned twice.

### Reproduction of the published panel

Applied to the source rasters, these weights reproduce the published panel, which was computed in
Earth Engine:

- **national total:** the largest gap in any year is 0.031 %;
- **unit-year ntl_sum:** median absolute gap 0.23 %, 95th percentile 4.25 % (10,931 unit-years with
  positive light);
- **unit-years with ntl_sum > 10:** median gap 0.20 %, 95th percentile 3.35 %, largest 17 %; larger
  relative gaps occur only on near-zero totals;
- **lit light, lit area and valid area** (ntl_sum_lit, n_px_lit_w, n_px_valid_w): median gaps 0.08 %,
  0.14 % and 0.008 %.

The reharmonized panel therefore aggregates like the published one, so any difference between them
comes from the reharmonization.

### Population weights (v1.1)

The population-weighted mean uses the published panel's weight: WorldPop 2024 (R2025A,
constrained, 100 m; doi:10.5258/SOTON/WP00839), downloaded as Bolivia's 3″ grid.

- **Assignment:** each populated cell q goes to the unit containing its centre, and reads the 15″
  light pixel containing its centre (the 3″ grid nests the 15″ grid exactly). The weights hold
  551,511 unit–pixel pairs.
- **The operator:**

    PW[i](x) = Σ_q w_q · max(x[p(q)], 0) / Σ_q w_q,

  with w_q the people in cell q. Dark pixels count as zero, as in the published panel.

**Reproduction** of the published `ntl_pw_mean`, over 10,623 unit-years with a positive value:

- median absolute gap 0.02 %, 95th percentile 0.45 %;
- zero/positive status agrees in 99.99 %;
- population: 12,326,898 against 12,326,589 (+0.003 %).

---

## 4. Inside the VIIRS era: the January 2017 step and the detection floor

`harmonize/s2_step2017.py` (`s2_step2017.json`). DECISIONS H02, H03, H05, H07.

### 4.1 Pixel model and split-year estimation

**Domain.** Pixels inside Bolivia that are positive in some VIIRS year: 185,185 pixels.

**Model.** For the full VIIRS years t = 2013..2024,

  V[p,t] = a[p] + b[p](t − t̄) + c[p]·1[t ≥ 2017] + e[p,t].

**Why the estimation splits the years.** If pixels were classed by brightness in the same years
used to fit c[p], regression to the mean would bias c[p], negatively for bright classes and
positively for dim ones. So:

- each pixel is classed by **B[p] = mean(V 2013, V 2015)**;
- c[p] is fitted by OLS on the **even years 2014–2024** only.

**Placebo fits.** These class pixels by 2013 and fit 2014–2024 with dummies at 2015, 2017 and
2020. They show in which brightness bins the linear-trend model can identify a step at all.

### 4.2 Identification and the offset

**Median step by brightness bin** (nW/cm²/sr; B in nW):

| B bin | pixels | step at 2017 (split-year) | placebo 2015 | placebo 2020 |
|---|---|---|---|---|
| 0.05–0.1 | 12,672 | +0.089 | −0.022 | +0.044 |
| 0.1–0.2 | 24,632 | +0.086 | −0.025 | +0.034 |
| 0.2–0.4 | 20,631 | +0.091 | −0.023 | +0.019 |
| 0.4–1 | 18,927 | +0.071 | −0.015 | +0.004 |
| 1–2 | 8,339 | +0.047 | +0.005 | −0.087 |
| 2–5 | 6,468 | +0.042 | +0.168 | −0.297 |
| 5–10 | 3,246 | +0.225 | +0.668 | −0.869 |
| ≥ 10 | 6,409 | ≈ +1.06 | +1.96 to +4.27 | −1.77 to −5.41 |

**Identification bins.** These are the bins where both placebos are within ±0.05 nW:
**B ∈ [0.05, 1)**, 76,862 pixels. In brighter bins the trend model does not fit, and placebo steps
are as large as the 2017 step, so no step is identified there. Pixels dark in both 2013 and 2015
(B < 0.05) are excluded, because their "step" mixes newly detected pixels with mask changes
(median −0.17; DECISIONS H05).

**The offset.** c0 is the median of c[p] over the identification bins: **c0 = +0.0852 nW/cm²/sr.**

**Checks:**

- **Out of sample.** c0 is estimated on one department-stratified half of the units (seed
  20261202) and applied to the other. It is 0.0891 and 0.0806 on the two halves, and the median
  residual step on the held-out half is −0.005 and +0.010 nW.
- **By department.** Medians range from 0.014 (Beni) to 0.123 (Pando); seven of the nine are
  0.07–0.11.

**Correction.** V′[p,t] = max(V[p,t] − c0, 0) for t ≥ 2017 where V > 0, and V′ = V before 2017.

### 4.3 The common floor

**The problem.** VIIRS's smallest reported values rise through the era, because EOG's background
masking tightens:

- the minimum positive value is 0.05 in 2012–2016 and 0.148 in 2017;
- after the offset, the 0.1 % quantile of positive values rises from 0.05 (2012) to 0.175 (2023).

A threshold that changes over time is itself a source of spurious change.

**The rule.** F is the smallest 0.01-nW value at or above every year's 0.1 % quantile of positive
V′: **F = 0.18 nW.**

**The correction.** V\*[p,t] = V′[p,t] if V′ ≥ F, else 0, for every t = 2012..2024.

**Light removed** as a share of each year's total:

| years | share removed |
|---|---|
| 2012–2016 | 0.9–1.2 % |
| 2017–2019 | 0.5–0.8 % |
| 2020–2021 | 0.2 % |
| 2022–2024 | ≤ 0.05 % |

### 4.4 Municipal check for a remaining step (diagnostic)

From 2017 more faint pixels pass the upstream mask, and which ones are artefacts cannot be told
pixel by pixel. A remaining step is therefore looked for on municipal totals:

  ln S\*[i,t] = a[i] + b[i](t − t̄) + k[i]·1[t ≥ 2017] + e[i,t],  t = 2013..2024,

on the 328 units positive in every year.

**Fifth medians of the step:** κ_Q = −0.050, +0.038, −0.005, −0.025, +0.025 for Q1..Q5.

**Placebo band.** The placebo dummies at 2015 and 2020 give fifth medians up to 0.127 in absolute
value.

**Rule H07.** A municipal correction is applied only if some |κ_Q| exceeds the pooled placebo band.
None does, so **no municipal correction is applied**. (H07 was revised once, before any product
existed; see DECISIONS.)

### 4.5 Result and residual

**National lit area, 2016→2017:**

- raw: +0.343 log points;
- after correction: +0.194;
- ordinary one-year changes: −0.026 to +0.151.

**Test V-1, the fifths' 2016→2017 change against the range of their other one-year changes
(2013→2024):**

| fifth | raw | corrected (V\*) | range of other years (corrected) |
|---|---|---|---|
| Q1 | +0.56 | **+0.42** | −0.14 to +0.30 |
| Q2 | +0.43 | **+0.25** | −0.13 to +0.24 |
| Q3 | +0.26 | +0.17 | −0.03 to +0.23 |
| Q4 | +0.21 | +0.15 | −0.02 to +0.19 |
| Q5 | +0.09 | +0.06 | −0.00 to +0.12 |

**Conclusion.** The correction brings Q3–Q5 inside their ranges. Q1 and Q2 stay above.

**Raising the floor does not help** (`harmonize/explore/x1_floor.py`, `explore_x1_floor.json`):

- Q1's 2016→2017 change stays above its range for every floor from 0.17 to 0.40 nW.
- It falls inside only at F = 0.5, where Q1 keeps a median 29 % of its 2013 light.

Q1's growth over the VIIRS era is in any case steep: +1.84 log points from 2013 to 2024, in line
with rural electrification. Part of its 2017 jump may be real. The residual is reported as a
limitation (§10) and flagged by `viirs_phase`.

---

## 5. Bridging the seam with DMSP: emulating the reconstruction in 2012–2013

`harmonize/s3_emulator.py` (`s3_emulator.json`). PREREGISTRATION step 3 and Amendment 1.
DECISIONS H06.

### 5.1 Idea

A year of the reconstruction is a function of DMSP in that year plus slowly changing land cover.
On 1993–2011 we learn how the reconstruction responds to a change in DMSP. We then carry the 2011
reconstruction forward with the change DMSP actually observed from 2011 to 2012 and to 2013.

The emulated 2013 image R̂₂₀₁₃ is an estimate of what the reconstruction would have shown in 2013.
It is the overlap with VIIRS 2013 that the series lacks.

### 5.2 Candidates

The base year is b and the target year τ. D̃ is DMSP-like on the 15″ grid, blurred by σs pixels.

| candidate | rule |
|---|---|
| **E0** (persistence) | R̂[p,τ] = R[p,b] |
| **E1** (multiplicative) | R̂[p,τ] = R[p,b]·(D̃[p,τ] + k)/(D̃[p,b] + k) |
| **E2** (additive increment) | R̂[p,τ] = max(R[p,b] + h(D̃[p,τ]) − h(D̃[p,b]), 0) |
| **E3** | E1 where R[p,b] > 0, E2 elsewhere |

**The response function h** is the isotonic conditional mean of R given D̃, pooled over the
training years:

- bins: one bin for D̃ = 0, then 100 quantile bins of D̃ > 0;
- each bin's mean of R, made monotone by pool-adjacent-violators weighted by bin counts;
- interpolated linearly in D̃.

**All candidates**, like the reconstruction, set values below 0.05 nW to 0.

**Grid:** k ∈ {1, 3, 10}, σs ∈ {0, 1, 2} px.

### 5.3 Selection and pre-registered test

**Tuning task.** Base 2007 → targets 2008 and 2009, with h fitted on 1993–2007. The criterion is
the mean over the two targets of the median absolute municipal error |ln Ŝ − ln S|.

**Selected: E2 with σs = 1 px**, score 0.151, against 0.218 for persistence.

**Test task** (pre-registered). Base 2009 → target 2011, with h fitted on 1993–2009:

| bar | result | |
|---|---|---|
| EM-1: median absolute error ≤ 0.10 | 0.200 | fail |
| EM-2: every fifth's median error within ±0.10 | +0.127, −0.051, +0.021, +0.055, +0.149 | fail |
| EM-3: beats persistence | 0.200 < 0.227 | pass |
| EM-4: national error within ±5 % | +5.4 % | fail |

Pixel correlation of ln(x + 0.05) is 0.928.

**Amendment 1: a within-satellite check.** The test task crosses DMSP's F16→F18 change of 2010;
the application (2011 → 2012, 2013) stays on F18. So a within-F18 check, base 2010 → 2011, was
added after the test ran. It fails too:

- median absolute error 0.167 (persistence 0.253);
- fifth errors −0.175 to +0.045;
- national −5.0 %.

**Conclusion.** The reconstruction's year-to-year municipal changes are only partly driven by
DMSP. A municipality's emulated change carries an error of about 0.17–0.20 log points, and the fifth
biases change sign between tasks. That error is the main source of uncertainty in the link (§7),
and it is carried into the intervals.

### 5.4 Application

Base 2011, targets 2012 and 2013, h fitted on 1993–2011. National emulated totals:

| year | emulated total | change from 2011 (214,776) | DMSP's own change from 2011 |
|---|---|---|---|
| 2012 | 229,866 | +7.0 % | +16.0 % |
| 2013 | 234,296 | +9.1 % | +20.7 % |

The response function passes on about half of DMSP's proportional change. That is the
reconstruction's response to DMSP over 1993–2011.

### 5.5 Check CM: the emulator against Cheng et al.'s January–March 2012 (v1.1)

`harmonize/s7_cheng_monthly.py` (`s7_cheng_monthly.json`; PREREGISTRATION Amendment 3(a)).

**Why a substitute.** v1.0 planned to replace the emulated 2013 with Cheng et al.'s own 2012–2013
reconstruction (DECISIONS H06). Their release has none:

- the annual reconstruction ends in 2011;
- the monthly reconstruction runs from April 1992 to March 2012;
- VIIRS starts in April 2012, so no month is covered by both.

The direct test is impossible. What can be tested is whether the emulator's 2011→2012 prediction
points the way the reconstruction itself moved.

**Data.** The monthly reconstructions of January–March 2011 and 2012, cropped to the Bolivia
window after checking that the grids align (`inputs/README.md`). R_Q1,y is the mean of the three
months.

**Statistics,** on units with every quantity > 0 (n = 328; 15 units excluded):

- the reconstruction's change: a[i] = ln S(R_Q1,2012)[i] − ln S(R_Q1,2011)[i];
- the emulator's predicted change: p[i] = ln Ŝ₂₀₁₂[i] − ln S(R₂₀₁₁)[i] (§5.4);
- persistence's prediction: 0;
- **bar CM-1:** median |p − a| < median |a|.

**Results:**

| fifth (n) | median a | median p | median abs error, emulator | median abs error, persistence |
|---|---|---|---|---|
| Q1 (54) | +0.02 | 0.00 | 0.399 | 0.378 |
| Q2 (68) | −0.01 | 0.00 | 0.260 | 0.296 |
| Q3 (69) | +0.18 | +0.00 | 0.269 | 0.324 |
| Q4 (68) | −0.01 | +0.06 | 0.231 | 0.191 |
| Q5 (69) | +0.07 | +0.07 | 0.167 | 0.222 |
| **all (328)** | | | **0.249** | **0.268** |

- **CM-1 passes, narrowly.** The correlation of p and a is 0.33.
- **National:** the reconstruction's first-quarter change is +0.115; the emulator's annual
  change is +0.068.
- **Sanity check:** across units, ln S of the January–March 2011 mean correlates 0.995 with the
  annual 2011 value. Nationally it is 86 % of it.

**Reading:**

- The emulator's prediction carries some information about where the reconstruction moved.
- It is noisy at the unit level: 0.25 log points, against 0.17–0.20 on its annual test tasks
  (§5.3). Part of that is the mismatch the amendment fixed in advance: a is a first-quarter change,
  p an annual one, and Cheng et al.'s temporal calibration applies only to the annual files.
- In Q1–Q3 the emulator predicts no change for most units, because DMSP is dark there in both
  years. The reconstruction's first quarter moves anyway, by +0.18 in Q3.
- The check changes no product. It supports the link weakly and cannot validate it (fig. 7).

---

## 6. A forward operator from VIIRS to the reconstruction, and why it fails

`harmonize/s4_operator.py` (`s4_operator.json`); exploration `harmonize/explore/x2_twoscale.py`.
PREREGISTRATION step 4 and Amendment 2. DECISIONS H08, H10.

This was the pre-registered route. It is reported because its failure is the evidence for the
design of §7.

### 6.1 The operator

**Form.** H(V) = T(K ∗ V).

**The kernel K** is a normalised Gaussian mixture, (1 − w)G(σ1) + wG(σ2), applied by FFT with
4σ padding.

**The map T:**

- the binned conditional mean of R̂₂₀₁₃ given K ∗ V\*₂₀₁₃, over 200 quantile bins of positive values,
  made monotone by pool-adjacent-violators;
- interpolated linearly in ln(K ∗ V) between bin centres;
- proportional above the last bin;
- T(0) is the mean of R̂ where K ∗ V = 0 (0.0004).

**Kernel selection.** The kernel was chosen on a pre-specified grid of 42 kernels, by the
pixel-level mean squared error of ln(x + 0.05) in 2013:

- selected: **σ1 = 2.5 px (1.16 km), w = 0.2, σ2 = 5 px (2.32 km)**, MSE 0.0421;
- without blur: MSE 0.0715.

**Pre-registered products built from H:**

- **A:** the reconstruction for 1992–2011 and H(V\*) for 2012–2024, a consistent series on the
  reconstruction's scale.
- **B:** V\* for 2012–2024, with the reconstruction before rescaled by L_H[i] = Σ_W S\*/Σ_W H(V\*),
  W = 2013–2016, shrunk as in §7.

### 6.2 Results

| | R² (ln S) | slope | national | fifth median errors Q1..Q5 |
|---|---|---|---|---|
| in sample, 2013 | 0.813 | 1.107 | +8.3 % | +1.13, +0.26, −0.21, −0.22, −0.01 |
| out of sample, 2012 | 0.815 | 1.065 | −2.6 % | +0.95, +0.03, −0.34, −0.42, −0.14 |

**Bars:**

- OP-1 (R² ≥ 0.80): passed.
- OP-2 (slope in [0.8, 1.2]): passed.
- OP-3 (every fifth within ±0.15): failed.

**National totals.** H keeps V\*'s total (H(V\*)/V\* = 0.98–1.00 in every year). Against the
emulated reconstruction it is +8.3 % in sample, because T is interpolated in ln U across the wide
top bins, which over-predicts there (PREREGISTRATION erratum). Out of sample it is −2.6 %.

**The fifth errors are the seam's own pattern.** In sample they are +1.13 against the raw seam's
+1.35 for Q1. An operator that sees only VIIRS explains about 81 % of the variance of the
reconstruction's municipal ln S, but none of its brightness-graded allocation (figure 5).

**A two-scale variant did not help.** T was conditioned on local brightness and on neighbourhood
brightness at σ = 4–32 px (1.9–15 km). Its Q1 in-sample error stayed at +0.80 to +1.07, and its
pixel MSE was worse (0.064–0.066).

**Interpretation.** The reconstruction's allocation errors come from DMSP's detection limits and
blooming and from the network's land-cover inputs. They are municipality-specific and persistent,
and they are not a function of VIIRS, so no operator applied to VIIRS can reproduce them.

**Consequence.** Products A and B inherit the seam (§8). This led to Amendment 2.

---

## 7. The reharmonized series: a per-municipality link through the emulated overlap year

`harmonize/s5_products.py` (`s5_products.json`, `links.csv`). PREREGISTRATION Amendment 2.
DECISIONS H09, H11–H13.

### 7.1 The link

The emulated 2013 image carries each municipality's own reconstruction level forward from 2011, and
VIIRS 2013 observes the same municipality in the same year. Their ratio is the factor that puts that
municipality's reconstruction on the VIIRS scale:

  ln L̂[i] = ln S\*[i,2013] − ln Ŝ[i,2013].

**Why 2013 and not 2012.** 2012 is a partial year on the VIIRS side (April–December). A link taken
through 2012 would sit lower: median difference −0.18, MAD 0.13, on 314 units. This is a
systematic uncertainty of the national level of era 1 on the VIIRS scale (§10).

**Identification.** ln L̂ is identified for **319 of the 343 units**: Q1 48, Q2 66, Q3 68, Q4 68,
Q5 69. It is not identified where S\*₂₀₁₃ = 0 (14 units) or Ŝ₂₀₁₃ = 0 (11 units).

**Spread within fifths.** The raw links differ widely within fifths. Medians by fifth are +1.08,
+0.17, −0.09, −0.20, −0.13, with IQRs of 2.00, 1.21, 1.01, 0.48 and 0.28. This spread is the reason
the link is per unit and not per fifth.

### 7.2 Measurement variance

The error of ln L̂[i] is dominated by the emulator's error in carrying unit i from 2011 to 2013, a
two-year horizon. It is measured on the tuning task (2007 → 2009, horizon 2), separately for each
brightness fifth, with a robust estimator:

  σ²_Q = (1.4826 · MAD of the unit errors in fifth Q)².

| fifth | σ²_Q | σ_Q | units |
|---|---|---|---|
| Q1 | 0.259 | 0.51 | 51 |
| Q2 | 0.194 | 0.44 | 66 |
| Q3 | 0.082 | 0.29 | 69 |
| Q4 | 0.044 | 0.21 | 68 |
| Q5 | 0.013 | 0.11 | 69 |

The test task and Amendment 1's task are kept out of this estimate, to check calibration (LC-1,
§8.4).

### 7.3 Hierarchical (empirical-Bayes) shrinkage

**Model:**

  ln L̂[i] = x[i]′β + u[i] + ε[i],  u[i] ~ N(0, τ²),  ε[i] ~ N(0, σ²_Q(i)),

where x[i] holds an intercept, dummies for Q2..Q5, and dummies for eight departments (Beni is the
reference).

**Estimation** (`harmonize/common.py`, `shrink`):

1. Start from τ² = var(ln L̂) − mean(σ²).
2. Iterate: weighted least squares for β, with weights 1/(τ² + σ²_i); then the method-of-moments
   update τ² = mean(r_i² − σ²_i), floored at 10⁻⁴.
3. Stop when τ² changes by less than 10⁻¹⁰.

**Estimates:**

- τ² = 0.812 (τ = 0.90).
- Fifth effects relative to Q1: −1.07 (Q2), −1.46 (Q3), −1.45 (Q4), −1.32 (Q5), each with s.e.
  about 0.20.
- Department effects relative to Beni: +0.25 (Pando) to +1.25 (Tarija). Relative to VIIRS, the
  reconstruction is brightest in Beni.

**Posterior for identified units:**

- weight w_i = τ²/(τ² + σ²_i);
- ln L[i] = w_i ln L̂[i] + (1 − w_i) x[i]′β̂;
- variance (1/τ² + 1/σ²_i)⁻¹.

Median weights by fifth are 0.76, 0.81, 0.91, 0.95 and 0.98. The dim units, whose emulator errors
are largest, are shrunk most.

**Units without an identified link** (24: 21 in Q1, 2 in Q2, 1 in Q3) take the prior, x[i]′β̂, with
variance τ² + x[i]′Var(β̂)x[i]. They hold 4.4 % of the reconstruction-era values.

**Posterior s.d. of ln L, median by fifth:** 0.44, 0.40, 0.27, 0.20, 0.11.

### 7.4 The series

**The product (B′):**

  ntl_sum_rh[i,t] = S\*[i,t] for t = 2012..2024,
  ntl_sum_rh[i,t] = R[i,t]·L[i] for t = 1992..2011, where L[i] = exp(ln L[i]).

**Intervals.** For 1992–2011 the 95 % interval is R[i,t]·exp(ln L[i] ± 1.96 sd_i). It is one
factor per unit, so all of a unit's era-1 bounds move together. VIIRS-era values carry no interval.

**Missing values.** Where R[i,t] = 0, a VIIRS-scale level is not identified: zero times any factor
is zero, but zero in the reconstruction means "below DMSP's detection", not "no light". These
unit-years are left missing and flagged (`flag_rh_missing`): 307 unit-years in 36 units, 233 of
them in Q1 (DECISIONS H11).

**Reconstruction-scale twin.** `ntl_sum_rh_rs` is R for 1992–2011 and S\*/L for 2012–2024. It is
the same series in era-1 units, with identical growth rates.

### 7.5 What the link changes and what it does not

- **Within 1992–2011,** each unit's growth rates are exactly the published ones: L is constant over
  the era. National growth changes, because units are re-weighted (1993→2011: raw +0.544, B′
  +0.660).
- **Within 2012–2024,** growth is V\*'s: the published series minus the 2017 offset and below-floor
  light (2013→2024 national: raw +0.556, B′ +0.538).
- **Across the seam,** a unit's 2011→2013 change is, when its weight is 1, the emulator's prediction
  ln Ŝ₂₀₁₃ − ln R₂₀₁₁. The cross-seam change is therefore carried by DMSP.

### 7.6 The population-weighted mean (v1.1)

PREREGISTRATION Amendment 3(b); the operator PW is defined in §3.

**The product** (`ntl_pw_rh`):

- 2012–2024: PW(V\*_t).
- 1992–2011: PW(R_t) · L_pw[i], with ln L̂_pw[i] = ln PW(V\*₂₀₁₃)[i] − ln PW(R̂₂₀₁₃)[i]. R̂₂₀₁₃ is
  the emulated 2013 reconstruction (§5.4). Each unit has its own PW link, separate from its
  total-light link.
- **Variance:** σ²_pw,Q, the robust variance of the emulator's PW errors on the tuning task
  (2007 → 2009, horizon 2): 0.261 (Q1), 0.179, 0.153, 0.039, 0.013 (Q5).
- **Shrinkage, intervals, prior and twin** (`ntl_pw_rh_rs`) as for total light (§7.3–7.4).
- **Missing values:** unit-years with PW(R_t) = 0 are missing and flagged (`flag_pw_rh_missing`):
  609, against 307 for total light.

**The links (`s5_products.json`):** 307 of 343 units are identified (Q1 36, Q2 66, Q3 68, Q4 68,
Q5 69); τ² = 1.117.

| | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| raw ln L̂_pw, median | +5.77 | +1.77 | +0.69 | +0.41 | +0.26 |
| raw, IQR | 3.45 | 1.13 | 0.69 | 0.36 | 0.40 |
| posterior ln L_pw, median | +5.55 | +1.73 | +0.64 | +0.42 | +0.27 |
| posterior sd, median | 0.46 | 0.39 | 0.37 | 0.19 | 0.11 |

**The PW links are far larger than the total-light links in dim units.** Where people live in a
dim municipality, the reconstruction has almost no light. In 2013 its emulated PW is a median
e^5.8 ≈ 300 times smaller than VIIRS's in Q1. The raw seam shows the same: the published PW
changes by +5.90 in Q1 from 2011 to 2013. So the era-1 PW of a dim unit is mostly the link; its
level rests on the emulator and on one year.

---

## 8. Validation

`harmonize/s6_validate.py` (`s6_validate.json`; figures in `outputs/figures/`). The tests and bars
were fixed in PREREGISTRATION.md before steps 3–6 ran. Amendment 2 added B′, test LC-1, and the
note that B′'s seam tests are weak.

### 8.1 Summary of tests

| test | series | statistic | result | |
|---|---|---|---|---|
| A-1 | A | every fifth's 2011→2013 change inside its within-era range | Q1 +1.13 [−0.15, +0.48]; Q3, Q4 below | **fail** |
| A-2 | A | gradient inside within-era range | +1.29 [−0.41, +0.20] | **fail** |
| A-3 | A | national change inside range | +0.167 [−0.065, +0.212] | pass |
| A-4 | A | every fifth's 2016→2017 change inside range | Q1 +0.27 [−0.09, +0.25] | **fail** |
| B-1 | B | as A-1 | Q1 +1.02 [−0.15, +0.54]; Q3, Q4 below | **fail** |
| B-2 | B | as A-2 | +1.17 [−0.41, +0.34] | **fail** |
| B′-1 | B′ | as A-1 | Q1..Q5: −0.04, +0.00, −0.01, +0.02, +0.10, all inside | pass (weak by construction) |
| B′-2 | B′ | as A-2 | −0.06 [−0.41, +0.34] | pass (weak by construction) |
| V-1 | V\* (= B′ in era 2) | as A-4 (reported) | Q1 +0.42 [−0.14, +0.30]; Q2 +0.25 [−0.13, +0.24] | **fail** |
| SB-1 | B (method) | back-cast error ≤ 0.15 at horizons 1–8 | 0.029–0.081 | pass |
| SB-2 | B (method) | 95 % interval coverage ≥ 0.85 | 0.294 | **fail** |
| LC-1 | B′ | coverage of ±1.96 σ_Q on held-out emulator tasks ≥ 0.85 | 0.855 (n = 655) | pass |

For comparison, the raw series: Q1 +1.35 [−0.15, +0.67]; gradient +1.45 [−0.41, +0.42]; national
+0.179 [−0.065, +0.224].

### 8.2 Reading the seam tests

**A and B fail.** They are anchored on H, which cannot reproduce the reconstruction's allocation
(§6).

**B′ passes, but this is weak evidence.** Its 2011→2013 change is the emulator's prediction, so its
seam tests show only that the link creates no abnormal jump. They do not show that the link is
accurate. The accuracy of the change is the emulator's, measured out of sample in §5.3 (median
absolute error 0.17–0.20; fifth biases up to 0.18 in absolute value). Its uncertainty is the subject of LC-1.

**National seam change.** B′'s national 2011→2013 change is +0.085 log points, inside the
within-era range [−0.038, +0.224]. It inherits the emulator's national error, which was +5.4 % and
−5.0 % on the two held-out tasks.

### 8.3 Synthetic back-cast (SB-1, SB-2)

**Setup.** Inside the VIIRS era, where the truth is known, the H-based link is estimated on
2021–2024 and 2013–2020 are back-cast from A:

- the median absolute log error grows from 0.029 (1 year) to 0.081 (8 years), passing SB-1;
- the intervals, built from the year-to-year variance of the ratio, cover only 29 % of outcomes,
  failing SB-2.

**What this shows:**

- **Positive:** a municipality's ratio between VIIRS and its smoothed transform is stable over eight
  years (time invariance holds within an instrument).
- **Negative:** interval widths cannot be taken from within-window variation. This is why B′'s
  variance is taken from the emulator's out-of-sample errors instead.

### 8.4 Calibration of the link uncertainty (LC-1)

The held-out tasks are the pre-registered test (2009 → 2011) and Amendment 1 (2010 → 2011). There,
|emulator error| ≤ 1.96 σ_Q holds for **85.5 %** of 655 unit-tasks:

| breakdown | coverage |
|---|---|
| test task | 83.2 % |
| Amendment 1 task | 87.8 % |
| fifths Q1..Q5 | 86 %, 83 %, 86 %, 92 %, 80 % |

**Reading.** The intervals are close to calibrated but somewhat narrow, more so across a satellite
change and for the brightest fifth. A user who wants nominal 95 % coverage can widen them by about
20 % (§11).

### 8.5 External benchmark (reported, no bar)

**Setup.** The partial correlation of Δln S over 2001→2013 with census changes 2001→2012. Controls
are 2001 electricity coverage, ln S₂₀₀₁, ln population 2012 and ln area, as in the published v3.0
bridge test. n = 314. The CIs come from a paired bootstrap with 2,000 draws (seed 20261202).

| | raw | A | B | B′ | B′ − raw, 95 % CI |
|---|---|---|---|---|---|
| Δ electricity coverage | 0.193 | 0.159 | 0.153 | 0.177 | [−0.131, +0.104] |
| Δ household-asset index | 0.146 | 0.152 | 0.139 | **0.247** | **[+0.008, +0.200]** |

**Reading.** B′ agrees better with asset change, and the CI of the difference excludes zero. It
does no better with electrification. The benchmark's power is known to be low (published claim
BRG-03), so this is supporting evidence, not a test.

### 8.6 Reported diagnostics

**Cross-seam pixel overlap of lit pixels (Jaccard):**

| comparison | Jaccard |
|---|---|
| raw 2011→2013 | 0.506 |
| A 2011→2013 | 0.556 |
| reconstruction 2009→2011 | 0.704 |
| A 2013→2015 | 0.802 |

**Median Δln S by fifth:**

| fifth | census Δ electricity 2001→2012 (points) | reconstruction 2001→2011 | V\* 2013→2024 | A 2013→2024 |
|---|---|---|---|---|
| Q1 | +42 | −0.21 | +1.84 | +1.50 |
| Q2 | +36 | +0.42 | +1.61 | +1.38 |
| Q3 | +32 | +0.58 | +1.40 | +1.28 |
| Q4 | +30 | +0.53 | +0.91 | +0.89 |
| Q5 | +20 | +0.60 | +0.63 | +0.59 |

**The dimmest fifth's two eras disagree.** Q1 electrified most between the 2001 and 2012 censuses,
and it grows fastest in the VIIRS era. Yet its reconstruction-era light falls. This is consistent
with DMSP's blindness to dim light (§2.2): the reconstruction does not see the electrification of
scattered rural settlements. The link cannot repair it, because it changes levels and not
within-era dynamics (§10).

### 8.7 Tests of v1.1: the population-weighted mean and check CM

PREREGISTRATION Amendment 3; same definitions and windows as for total light.

| test | statistic | result | |
|---|---|---|---|
| B-1pw | every fifth's 2011→2013 change of `ntl_pw_rh` inside its within-era range | Q1..Q5: +0.04, −0.01, +0.01, +0.01, +0.04, all inside | pass (weak by construction) |
| B-2pw | gradient inside the within-era range | +0.03 [−0.33, +0.20] | pass (weak by construction) |
| V-1pw (reported) | every fifth's 2016→2017 change of PW(V\*) inside its range | +0.10, +0.05, +0.04, +0.02, +0.00, all inside | pass |
| LC-1pw | coverage of ±1.96·σ_pw,Q on held-out tasks ≥ 0.85 | 0.801 (n = 618) | **fail** |
| CM-1 | the emulator beats persistence on Cheng et al.'s Jan–Mar change (§5.5) | 0.249 against 0.268 (n = 328) | pass, narrowly |

- **The raw PW seam:** Q1..Q5 +5.90, +1.76, +0.68, +0.45, +0.40, all outside their ranges;
  gradient +5.44.
- **LC-1pw by task:** 79 % (test, 2009 → 2011) and 81 % (Amendment 1, 2010 → 2011).
- **LC-1pw by fifth:** Q1 64 %, Q2 75 %, Q3 84 %, Q4 83 %, Q5 87 %. The stated PW intervals are too
  narrow, most of all in the dim fifths.
- **External benchmark, PW** (Δln PW over 2001→2013; ln PW₂₀₀₁ raw among the controls; n = 303):

  | | raw | rh | rh − raw, 95 % CI |
  |---|---|---|---|
  | Δ electricity coverage | 0.233 | 0.155 | [−0.226, +0.060] |
  | Δ household-asset index | 0.152 | 0.212 | [−0.064, +0.164] |

  The direction matches total light's (assets better, electricity worse), but neither interval
  excludes zero.
- **Prior links:** 4.1 % of the era-1 PW values.

---

## 9. Results

### 9.1 National series

National total light, the sum of the 343 units (thousand nW/cm²/sr × pixels):

| year | published (raw) | reharmonized B′ | B′ bounds* |
|---|---|---|---|
| 1992 (Apr–Dec) | 83.9 | 85.1 | 65.9–111.4 |
| 2001 | 151.1 | 159.5 | 124.1–207.3 |
| 2011 | 214.8 | 233.7 | 183.3–300.9 |
| 2012 (Apr–Dec) | 226.2 | 223.6 | — |
| 2013 | 257.0 | 254.4 | — |
| 2017 | 367.1 | 356.2 | — |
| 2024 | 448.0 | 435.5 | — |

*\*Sum of unit 95 % bounds: a conservative envelope, not a 95 % interval for the national total
(unit link errors are not perfectly correlated).*

**Growth in log points:**

| window | raw | B′ |
|---|---|---|
| 1993→2011 | +0.544 | +0.660 |
| 2011→2013 | +0.179 | +0.085 |
| 2013→2024 | +0.556 | +0.538 |
| 1993→2024 | +1.279 | +1.283 |

Over the whole period, national growth is almost unchanged. The reharmonization moves growth out of
the seam and into era 1 (figure 2).

### 9.2 By brightness fifth

Figure 4 shows the median ln total light by fifth:

- **Published series:** the dimmest fifth jumps by about 1.2 log points at the seam, and the fifths
  cross.
- **Reharmonized series:** the fifths join without a jump. In era 1, Q1's level is raised (median
  link +1.19) and Q4–Q5's lowered (−0.21, −0.13).

The flat-to-falling era-1 path of Q1 remains, for the reason given in §8.6.

### 9.3 Figures (`outputs/figures/`)

| file | content |
|---|---|
| `fig1_seam_by_fifth.png` | 2011→2013 change by fifth: raw, A, B′; grey = B′'s within-era range |
| `fig2_national.png` | national totals, raw and B′, with the envelope of unit bounds |
| `fig3_step2017.png` | the 2017 step and placebos by pixel brightness; the offset removed |
| `fig4_fifth_paths.png` | median ln total light by fifth, raw against B′ |
| `fig5_operator_by_fifth.png` | the operator's fifth errors against the raw seam |
| `fig6_pw_seam_by_fifth.png` | v1.1: the 2011→2013 change of the population-weighted mean by fifth, raw and rh |
| `fig7_cheng_monthly_check.png` | v1.1: check CM, the emulator's predicted 2011→2012 change against the reconstruction's January–March change |

---

## 10. Limitations

1. **Time-invariant link.** One factor per unit for the whole of 1992–2011 assumes that a unit's
   ratio between VIIRS-scale and reconstruction-scale light is constant over the era. This cannot
   be tested inside era 1, where there is no VIIRS. Within VIIRS the analogous ratio is stable over
   eight years (§8.3). Inside the reconstruction, however, lit pixels change more between years
   (two-year Jaccard 0.70 against VIIRS's 0.75–0.77), so the assumption weakens with distance from
   2011.
2. **The intervals cover the link only.** They describe the uncertainty of L. They do not cover the
   reconstruction's own year-to-year errors, which the emulator's partial fit suggests are large at
   the municipal level (§5.3). They are close to calibrated but narrow (LC-1: 85.5 %, 83 % across a
   satellite change).
3. **Seam tests are weak by construction** (§8.2). The accuracy of each unit's cross-seam change is
   the emulator's: about 0.17–0.20 log points median absolute error, with fifth biases that change
   sign between tasks.
4. **National level of era 1.** It depends on the choice of overlap year: a link through 2012 would
   be lower by a median 0.18. The emulator's national errors on held-out tasks were ±5 %.
5. **Dim units in era 1.** The reconstruction's municipal dynamics are kept. For the dimmest fifth
   they contradict the census: light falls while electrification rises by 42 points (§8.6).
   Long-run growth of dim municipalities measured from a pre-2012 base should not be read as
   evidence about their electrification. In addition:
   - 21 of Q1's 69 units have no identified link and take the prior;
   - 17 % of Q1's era-1 unit-years are missing (R = 0).
6. **The January 2017 residual.** Q1 and Q2 still jump in 2016→2017 (V-1). Growth windows that span
   2016→2017 overstate the dimmest units' growth by up to about 0.1–0.2 log points.
7. **Scope.** Only total light (and per person) is reharmonized:
   - **Lit area and lit-mean measures are not linked across the seam.** A lit pixel in the
     reconstruction and in VIIRS are different objects (§2.1).
   - **The population-weighted mean** was not reharmonized in v1.0. v1.1 adds it (§7.6), with the
     limitation in item 10.
   - **The DMSP-like panel** is treated in its own package, `../ntl-reharmonized-bolivia-adm3-dmsp-like/`.
8. **Emulator inputs.** The emulator uses the DMSP-like series of Chiovelli et al. (2026), not the
   inputs NightNet actually used. Cheng et al.'s own DMSP-based reconstruction of 2012–2013 would
   be a better overlap and would allow a direct test of the link, but their release does not
   contain it. Check CM (§5.5) uses the only reconstructed months after 2011, January–March 2012,
   and supports the emulator only weakly.
9. **Pre-specification is internal** (§12).
10. **The population-weighted link** (v1.1) is too confident. Its intervals cover 80 % of held-out
    errors, not 95 % (64 % in Q1). In Q1 it scales era-1 values by a median factor of about 250
    (§7.6), so their era-1 PW levels rest on the emulator and on 2013.

---

## 11. Guidance for users

**Which column to use:**

- **`ntl_sum_rh` for levels and growth across the whole period** (or `ntl_pc_rh`, per person).
  Treat era-1 values as estimates with the interval [`ntl_sum_rh_lo`, `ntl_sum_rh_hi`].
- **Uncertainty in regressions.** Because the link is one factor per unit, its uncertainty is a
  unit-level error in the era-1 level, perfectly correlated across a unit's era-1 years:
  - unit fixed effects absorb it within era 1;
  - for a cross-seam growth rate, the relevant s.e. is `link_sd`.
- **Wider intervals.** For conservative inference, widen the intervals by about 20 % (LC-1), or
  report results with and without units whose `link_source` is `prior`.
- **Windows to avoid:**
  - windows starting or ending in a partial year (`partial_year` = 1);
  - for the dimmest fifths, windows spanning 2016→2017.
- **Robustness check.** Report growth of dim municipalities from a pre-2012 base next to the census
  electrification change. The reconstruction is blind to much of it (§10, item 5).
- **Missing values.** Do not fill them with zeros: they mean "below the reconstruction's
  detection".
- **Reconstruction units.** For work in the reconstruction's scale, for example to compare with
  other DMSP-based studies, use `ntl_sum_rh_rs`.
- **Lit-based measures.** For lit share or lit mean, use the published panel within one era, or
  `lit_share_v` / `ntl_mean_lit_v` within 2012–2024.
- **The population-weighted mean (v1.1):**
  - use `ntl_pw_rh`, with its own link columns (`link_pw_*`);
  - widen its intervals: they cover about 80 % of held-out errors, not 95 % (LC-1pw);
  - for dim municipalities, prefer total light for comparisons that reach back before 2012. In Q1
    their era-1 PW levels are scaled by a median factor of about 250.

---

## 12. Research process and pre-specification

**Order of work** (CHANGELOG.md has the times):

1. **Diagnosis.** The seam was first diagnosed in exploratory scripts, recomputed in step 0.
2. **Steps 1–2.**
3. **PREREGISTRATION.md.** Written after steps 1–2 and before steps 3–6 existed. It fixes:
   - the emulator candidates, tuning and test tasks, and bars;
   - the operator's form and grid, and its bars;
   - the products A and B and their seam, step and synthetic tests;
   - the external benchmark.
4. **Step 3 failed** its bars, leading to Amendment 1, a within-satellite check reported next to
   the original test.
5. **Step 4 failed OP-3,** leading to Amendment 2, the link through the emulated 2013 (B′), with
   its own calibration test LC-1. Its weakness was stated before step 6 ran.
6. **The pre-registered products** A and B were still built and tested, and their failures are
   reported.

**Post-hoc revisions before any product existed** (all in DECISIONS.md):

- step 2's offset was first a brightness-dependent function, and became the constant c0 (H02);
- the floor rule (H03);
- the placebo rule H07.

**Version 1.1.** Amendment 3 was written before any of its analyses ran. When it was written, the
WorldPop grid had not been downloaded and no monthly file of Cheng et al. had been read. Its
analyses ran once:

- **LC-1pw fails.**
- **CM-1 passes, narrowly.**

One figure label was corrected after the first run (fig. 6's title named the wrong window).

**Limits of the pre-specification:**

- It is internal. It was written by the analyst within the same working session and was not
  deposited with an external registry before the data were analysed.
- Step 6 records its SHA-256, and the git history protects it from the first commit onward. Before
  that commit, the order of work rests on this account and on CHANGELOG.md. The run times in each
  step's JSON (`meta.written_utc`) show only the latest run of each step, not the order in which
  the steps were first written.

In a paper it should be described as a pre-specified analysis plan with documented amendments, not
as a registered report.

---

## 13. References

- Cheng, H., Geng, M., Li, X., Li, S., Zhao, M., Lin, C., Wang, J., Gong, P., and Zhou, Y. (2026).
  A temporally consistent global 500 m-resolution monthly VIIRS-like nighttime light dataset
  (1992–2024). *Earth System Science Data*, 18, 3449. https://doi.org/10.5194/essd-18-3449-2026
- Cheng, H., Zhou, Y., and Li, X. (2026). The world's first long-term global 500 m-resolution
  monthly VIIRS nighttime lights dataset (1992–present), annual composites, version 2.
  https://doi.org/10.25442/hku.31321315.v2
- Chen, Z., Yu, B., Yang, C., Zhou, Y., Yao, S., Qian, X., Wang, C., Wu, B., and Wu, J. (2021).
  An extended time series (2000–2018) of global NPP-VIIRS-like nighttime light data from a
  cross-sensor calibration. *Earth System Science Data*, 13, 889–906.
  https://doi.org/10.5194/essd-13-889-2021 (Chen et al. 2021b in Cheng et al. 2026)
- Chiovelli, G., Michalopoulos, S., Papaioannou, E., and Regan, T. (2026). Illuminating the Global
  South. *The Economic Journal*. https://doi.org/10.1093/ej/ueaf134
- Elvidge, C. D., Zhizhin, M., Ghosh, T., Hsu, F.-C., and Taneja, J. (2021). Annual time series of
  global VIIRS nighttime lights derived from monthly averages: 2012 to 2019. *Remote Sensing*, 13(5),
  922. https://doi.org/10.3390/rs13050922
- Li, X., and Zhou, Y. (2017). A stepwise calibration of global DMSP/OLS stable nighttime light data
  (1992–2013). *Remote Sensing*, 9(6), 637. https://doi.org/10.3390/rs9060637
- Mendez, C. (2026). Population-weighted nighttime lights for Bolivia's 343 municipalities,
  1992–2024, v3.1.1. (`ntl-popweighted-bolivia-adm3-viirs-like/`)
- Bondarenko, M., et al. (2025). Constrained estimates of 2015–2030 total number of people per grid
  square, R2025A v1. WorldPop. https://doi.org/10.5258/SOTON/WP00839
- INE (2001, 2012). Censo Nacional de Población y Vivienda. Instituto Nacional de Estadística,
  Bolivia.
- SDSN Bolivia (2025). Límites Municipales Bolivia 2025.

**Methods used, for the paper's own reference list** (standard results; no code is taken from
them):

- empirical-Bayes shrinkage: Efron and Morris (1975), *JASA* 70(350), 311–319; Morris (1983),
  *JASA* 78(381), 47–55;
- isotonic regression by pool-adjacent-violators: Barlow, Bartholomew, Bremner and Brunk (1972),
  *Statistical Inference under Order Restrictions*, Wiley;
- the transfer-standard idea is standard in radiometric cross-calibration of satellite sensors.
