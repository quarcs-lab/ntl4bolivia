# Methods: reharmonizing the DMSP-like night-light series for Bolivia's 343 municipalities, 1992–2024 (v1.0.1)

This document describes the method step by step, so it can be lifted into a paper.

- **Numbers:** each comes from a file under `outputs/validation/`, named next to it. REPLICATION.md
  says how to rebuild every file.
- **Code:** the scripts are in `harmonize/`.
- **Tests:** the pre-specified tests are in PREREGISTRATION.md.
- **Choices:** the choices made along the way, and why, are in DECISIONS.md (M01–M15). Version 1.0.1 (2026-12-04) corrects
  the documents after an independent audit; no value changes (§12, "Errata of v1.0.1").

The method follows the reharmonized VIIRS-like product (`../ntl-reharmonized-bolivia-adm3-viirs-like/`,
"the VIIRS-like product" below): a correction inside each era, then one link per municipality
through an emulated overlap year. The two products use the same brightness fifths, pooling and
shrinkage, and the same kind of tests.

**Contents**

1. Data and notation
2. Diagnosis: the 2013→2014 switch, the 2009 gap and the 2017 step
3. Zonal aggregation, population weights and reproduction of the published panel
4. Within-era corrections: 2009 and January 2017
5. The emulator of the derived era
6. The link across the switch
7. The reharmonized series
8. Validation
9. Results
10. Limitations
11. Guidance for users
12. Research process and pre-specification
13. References

---

## Summary

**The problem.** The DMSP-like series of Chiovelli et al. (2026) has two parts:

- **1992–2013:** DMSP-OLS observations (Li et al. 2020's harmonized series, corrected for blooming
  and top coding);
- **2014–2024:** VIIRS composites mapped to DMSP-like digital numbers (DN) by a model ("derived").

Summed over Bolivia's municipalities, the two parts disagree in a way that depends on how bright a
municipality is. From 2013 to 2014, total light changes by a median of:

- **+0.87 log points** in the second-dimmest fifth;
- **+0.41** in the third;
- **−0.07 and −0.10** in the two brightest.

No municipality of the dimmest fifth is lit by DMSP in 2013. The national total barely moves
(+0.003), which hides the gradient. The model that joins the two parts is trained and tested on
pixels worldwide and validated against development data, including within-unit panels that span
the switch in Africa and Asia. None of its checks asks whether one country's units change across the
switch as they do in ordinary years (§1.5).

There are two more breaks:

- **2009:** the top-coded light is missing: no 2009 pixel exceeds DN 54, for a reason the source
  does not document (§2.3);
- **January 2017:** the derived era's VIIRS input changes.

**What we do.**

1. **2009 (pixel level).** Pixels at the 2009 ceiling that are top-coded in 2008 or 2010 take the
   geometric mean of their 2008 and 2010 values (359 pixels; national 2009 +9.4 %).
2. **January 2017 (municipal level).** The VIIRS-like product measures the 2017 change of the VIIRS
   input as an offset of 0.085 nW/cm²/sr. We carry that offset through an emulator of the derived
   era's VIIRS→DN model. Years from 2017 are scaled by the ratio of the emulated values without and
   with the offset (national factor 0.977).
3. **The overlap year.** The emulator, trained on 2014, emulates the derived DN of 2013 from 2013's
   VIIRS. That gives a derived-scale 2013 next to the real DMSP 2013.
4. **The link.** Each municipality's DMSP years are rescaled by one factor: its emulated derived
   2013 light over its DMSP 2013 light. The factor's variance adds two parts:
   - the emulator's out-of-sample error;
   - DMSP's year-to-year noise, because one DMSP year anchors the factor.

   The factor is shrunk toward brightness-fifth and department means, and comes with a 95 %
   interval.

**What it achieves, and what it does not.**

- **Achieved:**
  - The switch gradient (second fifth minus brightest) falls from +0.97 to +0.23, inside its
    within-era range. Every fifth's 2013→2014 change lies inside its within-era range (B-1, B-2,
    B-3 pass). These tests are weak by construction, and most of the remaining gradient, and the
    B-1s failure below, come from the shrinkage step, not the emulator (§8.2; 2026-12 audit).
  - The January 2017 step is no longer identified: every fifth's 2016→2017 change is ordinary.
  - The 2009 repair passes its pre-registered check on three mimicked years. The check has little
    power: leaving 2009 unrepaired also passes it in 2006 (§4.1).
  - Both parts of the stated link uncertainty pass their pre-registered bar, pooled: 91 % coverage
    (emulator part) and 94 % (DMSP noise part) of nominal 95 % intervals, against a bar of 85 %.
    They are not calibrated in the dim fifths (79 % and 73 %), their errors are heavy-tailed and
    shared within fifths, and they were checked inside the derived era, not across the switch
    (§8.4; corrected after the 2026-12 audit, which found "calibrated" too strong).
- **Not achieved:**
  - Against the derived era's own one-year changes, the third fifth's switch change (+0.36) is
    still just above the range (+0.35): the strict test B-1s fails.
  - The emulator misses one of its accuracy bars. A fifth's median error exceeds ±0.10 on two of
    three test tasks (EM-2).
  - The census benchmark shows no gain. The partial correlation of 2012→2024 light growth with the
    change in electricity coverage is −0.01 for the reharmonized series against +0.03 for the raw
    one. For the population-weighted mean it falls from +0.13 to +0.03.
  - Half of the DMSP-era unit-years (3,833 of 7,546) have no derived-scale value, because DMSP
    reads zero there.

---

## 1. Data and notation

### 1.1 The light source

The source is the DMSP-like series of Chiovelli et al. (2026), file `bloomtopcode_fix` of their
Zenodo release (doi:10.5281/zenodo.20558766), on a 30″ grid (about 928 m).

- **1992–2013:** Li et al. (2020)'s harmonized DMSP-OLS, corrected by Chiovelli et al. for blooming
  and for top coding. Raw DMSP saturates at DN 63. Pixels with DN ≥ 55 are replaced by draws from a
  truncated Pareto distribution, ranked by the radiance-calibrated DMSP composite of the nearest
  year (Chiovelli et al. 2026, §1.1.2). In Bolivia's 2009 file no pixel exceeds DN 54, so the
  top-coded light that other years carry is missing; an uncorrected year would still reach DN 63.
  The source does not document why (corrected after the 2026-12 audit; the earlier text said the
  composites do not exist for 2009, but the correction uses the nearest year's).
- **2014–2024:** EOG's VNL v2 annual VIIRS composites mapped to DN by extremely randomized trees.
  Chiovelli et al. trained the trees on 2013, the one full year both sensors observe. The VIIRS
  input's configuration changes between the training year (`vcmcfg`, 2013) and the years the model
  is applied to (`vcmslcfg`, from 2014; the published package's METHODS §2.1). Over Bolivia the
  change does nothing: the 2026-12 audit compared the two configurations' monthly composites in
  Earth Engine and found them identical over Bolivia (they differ at high latitudes, where the
  stray-light correction applies), and VNL v2's 2013→2014 change by fifth differs from a
  single-configuration change by −0.008 to +0.020 log points.

The values are digital numbers: a relative brightness scale with no physical unit (the published
package's QUALITY L09).

### 1.2 Units and the published panel

The 343 units are Bolivia's municipalities and indigenous territories (TIOCs), on the 2025
boundaries of SDSN Bolivia. The published DMSP-like panel
(`../ntl-popweighted-bolivia-adm3-dmsp-like/`, v1.0) aggregates the source to these units on a 3″
sub-grid (about 93 m). Its total light `ntl_sum` and population-weighted mean `ntl_pw_mean` are
this product's raw series.

### 1.3 The VIIRS input to the emulator

The emulator (§5) learns the derived era's VIIRS→DN model. Its VIIRS input is the VIIRS era
(2012–2024) of the VIIRS-like series of Cheng et al. (2026), averaged from its 15″ grid onto the
30″ grid. That series takes EOG's monthly composites and averages them to years. The derived DN
were computed from EOG's VNL v2 annual composites, a related but different product: their
`average_masked` band removes fires, gas flares, background and outliers, which EOG's monthly
composites do not. So the emulator approximates Chiovelli et al.'s model; it does not reproduce it.
The repository holds no VNL v2 annual composites. Whether the masking difference drives some
extreme links (several sit in fire- or flare-prone units) has not been tested (2026-12 audit).

### 1.4 Notation

| symbol | meaning |
|---|---|
| i, t, p | unit, year, pixel |
| D_t[p] | the DMSP-like image of year t (DN) |
| V_t[p] | the VIIRS-like image of year t, on the 30″ grid (nW/cm²/sr) |
| X[i,t] | a unit statistic: total light S (`ntl_sum`, DN × pixels) or the population-weighted mean PW (`ntl_pw_mean`, DN) |
| era 1, era 2 | 1992–2013 (DMSP) and 2014–2024 (derived) |
| Q1 … Q5 | brightness fifths of the unit's 2011 `ntl_pw_mean` in the published VIIRS-like panel v3.1.1 (Q1 dimmest), the VIIRS-like product's grouping |
| g | the emulator of the derived era's VIIRS→DN model (§5) |
| X_g(V)[i] | the unit statistic of g's output for input V |
| e | a unit error, ln X̂ − ln X, for units with both values positive |
| robust variance | (1.4826 · MAD)², MAD the median absolute deviation from the median |

DMSP cannot rank the dim units, because no Q1 unit is lit in 2013. So the fifths come from the
VIIRS-like panel. Where a statistic by fifth needs at least 10 units and a fifth has fewer, that
fifth is pooled with the next brighter one (in practice Q1 with Q2; DECISIONS M08).

### 1.5 Global calibration and the country scale

Chiovelli et al. (2026) join the two eras with global data:

- **Training:** the extremely randomized trees that map VIIRS to DN are trained on 30″ pixels of
  2013 worldwide. Indicators for broad world regions are among the features.
- **Out-of-sample test:** trained on 2012 and applied to 2013, on the global set of pixels and on
  Africa:
  - RMSE 1.50 DN, against 3.27 and 1.57 for two earlier methods;
  - 95 % of lit pixels predicted lit (recall), but only 53 % of the pixels predicted lit are lit
    (precision): the model lights many pixels that DMSP leaves dark.
- **Validation:**
  - against local development: household surveys in 34 African countries, and census and village
    data in Mozambique, Indonesia and India. Several are within-unit panels that span the switch
    (survey grid cells with cell fixed effects, Mozambique's admin-4 units in 1997, 2007 and 2017,
    Indonesian villages 1996–2018);
  - against GDP, across countries and within countries over time.

**What these checks do not ask.** None asks whether the units of one country change across the
2013→2014 switch as they change in ordinary years. The sub-national validations are in Africa and
Asia. Two kinds of evidence are compatible with a switch that depends on brightness within a
country:

- pixel agreement within one year;
- relations to development or GDP estimated across many places, including within-unit panels: they
  show that changes across the switch track development on average, not that the change at the
  switch is the same for dim and bright units of one country. (Corrected after the 2026-12 audit:
  the earlier text omitted the within-unit panels.)

**Bolivia.** Across the switch (§2.2, §8.1), total light changes by a median of:

- +0.87 log points in the second-dimmest fifth;
- +0.41 in the third;
- −0.07 and −0.10 in the two brightest.

The national total changes by +0.003, inside its ordinary range (raw B-3 passes). A harmonization
that holds for the world, or for a country's total, need not hold for the municipalities of one
country.

**What this product does.** It corrects the join for Bolivia's municipalities:

- with an emulator of the derived era, fitted to Bolivia's own pixels (§5);
- with tests against Bolivia's own within-era changes (§8).

---

## 2. Diagnosis: the 2013→2014 switch, the 2009 gap and the 2017 step

All numbers in this section are in `s0_diagnose.json` (step 0).

### 2.1 At the pixel level, the eras disagree about where the light is

Overlap of the lit pixels (Jaccard index, DN > 0):

| years | Jaccard | correlation of ln(DN + 1) |
|---|---|---|
| 2012 → 2013 (DMSP) | 0.769 | 0.977 |
| **2013 → 2014 (switch)** | **0.606** | **0.928** |
| 2014 → 2015 (derived) | 0.854 | 0.982 |
| 2011 → 2013 (DMSP, two years) | 0.590 | 0.919 |
| 2014 → 2016 (derived, two years) | 0.788 | 0.973 |

Across the switch, the lit pixels overlap about as much as across two DMSP years, and much less than
across two derived years. The derived era lights 27 % more pixels than DMSP 2013 (lit share 1.36 %
against 1.07 %). Above DN 55 it has 918 pixels in 2014, against 600 in 2013.

### 2.2 At the municipal level, the switch is brightness-graded

Median change of ln X by fifth (units with X > 0 at both ends; n in brackets):

| window | measure | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| 2012 → 2013 | S | −0.13 (19) | +0.13 (50) | −0.04 (64) | +0.04 (69) |
| **2013 → 2014** | **S** | **+0.87 (18)** | **+0.41 (41)** | **−0.07 (63)** | **−0.10 (69)** |
| 2014 → 2015 | S | 0.00 (20) | +0.29 (47) | +0.21 (63) | +0.11 (69) |
| **2013 → 2014** | **PW** | **+0.13 (16)** | **+0.29 (41)** | **−0.19 (62)** | **−0.18 (69)** |

- **The dim fifths gain** and the bright fifths lose. The national total barely moves (+0.3 %).
- **Q1 cannot be measured.** All 69 Q1 units are dark in DMSP 2013, and 67 in 2014. Dark units in
  2013 by fifth: 69, 48, 18, 3, 0.
- **The derived era's own growth** is larger in dim fifths too (2014→2015 Q3 +0.29). So part of the
  switch change is growth, and the test bands below (§8) use each fifth's own ordinary changes.

### 2.3 The 2009 gap

The 2009 file carries no top-coding correction: no pixel exceeds DN 54 (the published package's
QUALITY L04). The source does not say why. Its correction ranks the pixels to replace by the
radiance-calibrated composite of the nearest year, so the absence of a 2009 composite does not
explain it, and an uncorrected year would still reach the sensor's DN 63 (corrected after the
2026-12 audit).

- **Pixels:** no 2009 pixel reaches DN 55; the 2009 maximum is 54. Other years have 190 (2008) to
  600 (2013) pixels at DN ≥ 55, holding 15–40 % of the light.
- **National total light** (pixels): 117,468 (2008), 109,401 (2009), 153,398 (2010). In logs,
  −0.07 then +0.34.
- **The pixels next to the ceiling:** in 2009, 340 pixels inside the units have a top-coded
  neighbour year (DN ≥ 55 in 2008 or 2010). Their 2009 values are at the ceiling: median 54, 5th
  percentile 48.

### 2.4 The January 2017 step inside the derived era

The derived era's input, EOG's VNL v2, changes in January 2017. The VIIRS-like product finds an
additive offset of +0.085 nW/cm²/sr on lit pixels from then on.

- **Fifth changes, 2016→2017 (S):** Q2 +0.30, Q3 +0.39, Q4 +0.20, Q5 +0.08. For Q3 this is the
  largest of its ten derived-era one-year changes (others −0.01 to +0.29).
- **National lit pixels:** +17.4 % (log) in 2016→2017, against +0.6 % to +15.2 % in other years.
- **The step statistic κ** (the VIIRS-like product's rule; DECISIONS M04):
  - definition: the per-unit step at 2017 in a linear trend model over 2014–2024, median by fifth;
  - placebo band: the largest absolute fifth median of placebo steps at 2015 and 2020, over fifths
    with at least 10 units;
  - result (S): κ = 0.354 (Q2), 0.382 (Q3), 0.129 (Q4), 0.066 (Q5), against a band of 0.233;
  - so the step is identified in Q2 and Q3.

### 2.5 DMSP's year-to-year noise

DMSP's municipal values are noisy. The noise is measured by centred residuals,
e_t = ln X_t − (ln X_{t−1} + ln X_{t+1})/2, whose variance for white noise is 1.5 σ². Over centres
2005–2012 (exploratory window), σ for S is 0.65 (Q2), 0.53 (Q3), 0.27 (Q4) and 0.14 (Q5). The
pre-registered estimate, over 1994–2012, is in §6.2.

### 2.6 Consequences for the design

- **Link per municipality, not per pixel (DECISIONS M02).** The eras put dim light in different
  pixels, so pixel values do not correspond across the switch.
- **Link through an emulated year, not through a fitted fifth curve.** The raw links spread widely
  within each fifth (IQR 1.39 log points in Q2, 0.24 in Q5; §6.1). A fifth-level correction leaves
  that spread.
- **One DMSP year anchors the link.** Its noise (§2.5) is as large as the emulator's error in dim
  fifths, so it enters the link's variance (DECISIONS M06).
- **Anchor on the derived scale (DECISIONS M01).** It is the VIIRS-based scale, as in the VIIRS-like
  product. Its year-to-year changes are far less noisy, and the published 2014–2024 values stay
  as they are (apart from 2017).

---

## 3. Zonal aggregation, population weights and reproduction of the published panel

**Inputs (step 1, `s1_inputs_and_weights.py`).** 72 inputs are checked against their published
SHA-256. Any mismatch stops the pipeline.

- the 66 DMSP-like and VIIRS-like rasters (the repository's `rasters/SHA256SUMS`);
- the published DMSP-like panel, boundaries and two census tables (that package's `SHA256SUMS`);
- the published VIIRS-like panel, for the fifths (its `SHA256SUMS`);
- the WorldPop 2024 grid (the checksum recorded at download, in the VIIRS-like product's
  `inputs/README.md`).

**Zonal weights.** Each 30″ light pixel is split into 10 × 10 cells of 3″, WorldPop's grid, which
the published panel sums on; the 30″ grid nests it exactly. Each cell goes to the unit containing
its centre. A unit's total light is Σ_p f[i,p]·x[p], where f[i,p] is the share of pixel p's cells
inside unit i. The weights hold 1,361,557 (unit, pixel) pairs.

**Population weights.** Each populated WorldPop 2024 cell (R2025A, constrained, 100 m, the
published panel's weight) goes to the unit containing its centre and reads the light pixel
containing its centre:

  PW[i] = Σ_c w_c · max(x[p(c)], 0) / Σ_c w_c.

Dark cells count as zero, as in the published panel.

**Reproduction** (`s1_inputs_and_weights.json`). Over all 33 years:

| statistic | national gap | median unit gap | 95th percentile | zero/positive agreement |
|---|---|---|---|---|
| `ntl_sum` | ≤ 0.002 % | 0.01 % | 0.47 % | 99.87 % |
| `ntl_pw_mean` | — | 0.02 % | 0.85 % | 99.89 % |
| lit pixel count | — | 0.01 % | 0.31 % | — |
| population | +0.003 % (12,326,898 against 12,326,589) | — | — | — |

The largest relative gaps (100 %) are unit-years where one method reads a sliver of a lit pixel and
the other does not (the published package's QUALITY L15). The reharmonized panel and the published
one aggregate alike.

---

## 4. Within-era corrections: 2009 and January 2017

### 4.1 The 2009 top-coding repair

**Rule (pre-registered; step 2, `s2_repair2009.py`).** For every pixel p with D₂₀₀₉[p] ≥ 45 and
max(D₂₀₀₈[p], D₂₀₁₀[p]) ≥ 55:

  D\*₂₀₀₉[p] = max(D₂₀₀₉[p], √(D₂₀₀₈[p] · D₂₀₁₀[p])).

Every other pixel and year is unchanged.

- **Why the adjacent-year condition:** only pixels top-coded in 2008 or 2010 are treated as capped.
  The source corrects exactly those pixels in other years.
- **Why ≥ 45:** the capped pixels sit at the 2009 ceiling (§2.3: median 54, 5th percentile 48). The
  margin keeps out pixels that are genuinely dimmer.
- **Why the geometric mean and the max:** the geometric mean of the two neighbours is the log-linear
  interpolation. The max never lowers a pixel.

**Check TC-1 (pre-registered).** Mimic 2009 in 2006, 2011 and 2012: cap that year's pixels ≥ 55
at 54, apply the rule with the year's own neighbours, and compare municipal totals with the true
year. Bars, on each year: national error within ±10 %, and median |e| ≤ 0.05 over the units that
contain a capped pixel.

| mimicked year | units with a capped pixel | pixels repaired | national error, capped → repaired | median abs error, capped → repaired | max abs error after |
|---|---|---|---|---|---|
| 2006 | 10 | 299 | −8.2 % → +0.2 % | 0.031 → 0.024 | 0.106 |
| 2011 | 13 | 615 | −17.4 % → −2.3 % | 0.034 → 0.033 | 0.178 |
| 2012 | 17 | 820 | −24.6 % → −5.6 % | 0.038 → 0.040 | 0.220 |

TC-1 passes on all three years (`s2_repair2009.json`). The repair restores the national level. It
does not improve the median unit error, which is small before and after: the capped light sits in
a few bright units.

**TC-1 has little power** (2026-12 audit). Leaving the year unrepaired also passes both bars in 2006
(national −8.2 %, median 0.031), and passes the unit bar in all three years. In 2012 the repair
raises the median error slightly (0.038 → 0.040).

**Effect on 2009.** 359 pixels are repaired (351 raised). National 2009 total light rises 9.4 %,
from 108,272 to 118,402 (municipal sums). Nine units change, by a median of +0.052 log points and
at most +0.321. The repaired 2009 lies between 2008 (116,369) and 2010 (152,031), still 0.116 log
points below their log-linear interpolation (133,010). Part of the 2008→2010 rise may be real, so
the remaining gap is not necessarily an artifact.

### 4.2 The January 2017 offset transfer

The VIIRS-like product estimates the January 2017 change of the VIIRS input as an additive offset,
c0 = 0.08525 nW/cm²/sr on pixels with V > 0 (its `s2_step2017.json`). The derived era maps VIIRS to
DN with a non-linear model, so the offset cannot be subtracted from DN. It is carried through the
emulator g (§5; the application model, trained on 2014). For t ≥ 2017 and X ∈ {S, PW}:

  X^c[i,t] = X[i,t] · X_g(V_t − c0)[i] / X_g(V_t)[i].

- V_t − c0 is applied to positive pixels on the 15″ grid, before averaging to 30″.
- The factor is 1 where X_g(V_t)[i] = 0, and in every year up to 2016.

**Effect** (`s3_emulator.json`, `s5_products.json`):

- **National factor** on S: 0.977 in 2017, falling to 0.973 in 2024.
- **Median factor by fifth, 2017:** Q2 0.75, Q3 0.84, Q4 0.90, Q5 0.97. The offset matters most
  where light is dim.
- **The 2016→2017 change** of the corrected S: Q2 +0.09, Q3 +0.19, Q4 +0.09, Q5 +0.06. Each lies
  inside the fifth's other derived-era one-year changes (V-1d).
- **κ** falls to 0.171, 0.187, 0.041, 0.025, against a band of 0.202. The step is no longer
  identified (§8.3).

Alternatives (DECISIONS M04, exploration x1):

- **None:** the published values (κ identified; Q3's 2016→2017 change outside its range).
- **The full corrected input V\*** of the VIIRS-like product (offset removed and its 0.18 nW common
  floor): this also changes 2014–2016 (median factors 0.86–1.00 in 2014), and κ stays identified
  (Q3 0.260 against a band of 0.223).

The offset-only transfer is the smallest change that removes the step.

**At the unit level the factor can be large** (2026-12 audit). Its 5 % quantile over 2017–2024 is
0.12; 110 units have a factor below 0.5 in some year; 4 era-2 unit-years with positive derived
light become 0. It is a ratio of two emulator outputs near the detection threshold and carries no
uncertainty (§10, item 7). V-1d and κ for S informed the choice among the alternatives (x1), so
they are not independent tests of it; κ for PW is.

---

## 5. The emulator of the derived era

### 5.1 Model

**Features (13 per pixel, step 3, `s3_emulator.py`):**

- V and ln(V + 0.05);
- ln(K_σ ∗ V + 0.05) for Gaussian blurs σ ∈ {1, 2, 4, 8} pixels;
- ln(max over a k × k window of V + 0.05) for k ∈ {3, 7, 15};
- the share of pixels with V > 0.4 in k × k windows, k ∈ {7, 15}.

The neighbourhood features let g reproduce what Chiovelli et al.'s model does: spread dim VIIRS
light into DMSP-like blooming, and give bright cores their top-coding-corrected values (derived DN
are not capped at 63: in Bolivia 793 pixels exceed 63 in 2014, up to DN 321). (Corrected after the
2026-12 audit: the earlier text said "saturate".)

**Model:** extremely randomized trees (scikit-learn `ExtraTreesRegressor`, 60 trees,
`min_samples_leaf` 5, `max_features` 0.6, `random_state` 1). It is trained on every Bolivian pixel
of year t + 1 to emulate year t: backward, one year ahead, as in the application (2014 → 2013).

**Why trees (DECISIONS M03, exploration x2).** A monotone (isotonic) map of blurred VIIRS, the
simplest emulator, was fitted on 2014 and applied forward to 2015–2017. Its best version (blur
σ 1.5 px) had a median municipal error of 0.15–0.20. Its fifth biases were large: Q2 +0.42 to
+0.73. The trees, on the same tasks, had a median error of 0.10–0.14 and fifth biases of −0.18 to
−0.01.

### 5.2 Tasks and bars (pre-registered)

| task | train → emulate | role |
|---|---|---|
| tuning | 2015 → 2014 | the emulator variance σ²_emu,Q |
| test | 2016 → 2015, 2019 → 2018, 2024 → 2023 | bars EM-1 to EM-4 |
| application | 2014 → 2013 | X̂₂₀₁₃, the link's emulated side |

Bars on each test task, evaluated for S (reported for PW):

- **EM-1:** median |e| ≤ 0.10;
- **EM-2:** the median e of every fifth with at least 10 units lies within ±0.10;
- **EM-3:** the median |e| is below persistence's (X̂_t = X_{t+1});
- **EM-4:** the national total is within ±5 %.

### 5.3 Results (`s3_emulator.json`)

| task | median abs error S (persistence) | national | fifth medians of e (n) | EM-1 | EM-2 | EM-3 | EM-4 |
|---|---|---|---|---|---|---|---|
| tuning 2015 → 2014 | 0.090 (0.208) | −1.0 % | Q2 −0.003 (24), Q3 +0.016, Q4 −0.020, Q5 −0.037 | ✓ | ✓ | ✓ | ✓ |
| test 2016 → 2015 | 0.076 (0.175) | +3.7 % | **Q2 +0.146 (24)**, Q3 +0.085, Q4 +0.016, Q5 +0.011 | ✓ | ✗ | ✓ | ✓ |
| test 2019 → 2018 | 0.066 (0.103) | +1.4 % | Q2 −0.009 (39), Q3 −0.014, Q4 +0.001, Q5 +0.002 | ✓ | ✓ | ✓ | ✓ |
| test 2024 → 2023 | 0.073 (0.099) | −1.5 % | **Q1 −0.126 (28)**, Q2 −0.049, Q3 −0.065, Q4 −0.050, Q5 −0.035 | ✓ | ✗ | ✓ | ✓ |

- **EM-1, EM-3 and EM-4 pass** on every test task.
- **EM-2 fails on two of three:**
  - Q2 is over-emulated by 0.146 in 2016→2015;
  - Q1, which first has 10 or more lit units in the later years, is under-emulated by 0.126 in
    2024→2023.
- **Population-weighted mean:** median errors 0.055–0.076 (persistence 0.058–0.121). EM-2 fails on
  2016→2015 (Q2 +0.178).

By the pre-registered rule, the emulator is not "accurate" in every fifth. Its fifth biases of
about ±0.15 are a known error in the link of dim units. The test bands of §8 and the link variance
of §6.2 carry it.

### 5.4 The emulator variance

From the tuning task's unit errors, robust, by pooled fifth (Q1 pooled with Q2):

| | Q1 + Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|
| σ²_emu, S (n) | 0.103 (26) | 0.065 (49) | 0.015 (64) | 0.004 (69) |
| σ²_emu, PW (n) | 0.128 (25) | 0.040 (49) | 0.017 (63) | 0.003 (69) |

### 5.5 The emulated 2013

g trained on 2014, applied to V₂₀₁₃:

- **National S:** 194,437, 9.6 % below DMSP 2013's 215,044.
- **Lit units:** S > 0 in 231 units (DMSP: 205).

The emulated image is `work/emulated/derived_hat_2013.tif`.

**What the national gap means.** Chiovelli et al. trained their model on 2013. So on 2013's own
input, their model reproduces DMSP 2013 on average over its training pixels. The emulator instead
learns the mapping as applied in 2014, and finds that 2013's VIIRS would give 0.10 log points less
light than DMSP 2013 (−9.6 %). That matches VIIRS's own national growth from 2013 to 2014, +0.095 log
points in the VIIRS-like series (its published panel: 256,920 to 282,461; corrected after the
2026-12 audit, which could not reproduce the earlier figures, 64,187 and 70,574, though their log
change agrees). The published derived 2014, by contrast, is only 0.2 % above DMSP 2013.

One explanation is that the mapping as applied from 2014 differs from the one fitted in 2013.
Another fits the same facts: a global model trained on 2013 may under-predict Bolivia by about 10 %
on its own training year, which the 2013 DMSP values would not show. Neither the −9.6 % nor the
2013→2014 growth has a stated uncertainty (the emulator's national errors on its test tasks range
from −1.5 % to +3.7 %). The change of the VIIRS input's configuration (§1.1), one of the two
candidate mechanisms in the published package's QUALITY L02, is ruled out over Bolivia. (Corrected
after the 2026-12 audit: the earlier text said the two facts fit together "only if" the mapping
changed.) The national level of era 1 therefore depends on which year's mapping defines "the
derived scale".

- **Our convention:** the derived scale is the scale of the 2014–2024 values, which is what users of
  the derived era have (DECISIONS M01).
- **The alternative:** the DMSP-scale twin (`_ds`).
- **What does not depend on the choice:** the two anchors differ by one factor per unit, so every
  unit's growth rate is the same under both. Growth of a sum is not: the anchors weight units
  differently. National growth 2014→2024 is +0.489 log points on the derived scale and +0.588 on
  the DMSP scale; 1992→2024 +2.313 and +2.399 (corrected after the 2026-12 audit).

---

## 6. The link across the switch

### 6.1 The link

For each unit, separately for S and PW (step 4, `s4_link.py`):

  ln L̂[i] = ln X̂[i,2013] − ln D-X[i,2013],

identified where both are positive. D-X is DMSP 2013's statistic, recomputed here from the source
raster (§3), which needs no repair. (Corrected after the 2026-12 audit: the earlier text, and
PREREGISTRATION, said "published"; two units differ in zero status from the published panel.)

**Identified links:**

- S: 199 of 343 (Q2 19, Q3 46, Q4 65, Q5 69);
- PW: 196 (Q2 17, Q3 46, Q4 64, Q5 69).

**The raw links (S), median and interquartile range by fifth:**

| | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|
| median ln L̂ | +0.07 | −0.03 | −0.16 | −0.19 |
| IQR | 1.39 | 0.93 | 0.54 | 0.24 |

Bright units are scaled down (the derived scale is dimmer than DMSP there), and dim units are
scaled up a little. The spread within a fifth is wide, and it is the reason for a link per unit.

### 6.2 Measurement variance

σ²_i = σ²_emu,Q(i) + σ²_ε,Q(i).

- **σ²_emu,Q:** the emulator variance (§5.4).
- **σ²_ε,Q:** DMSP's transient year noise. It enters because one DMSP year, 2013, anchors the link.
  - Estimation: centred residuals e_t = ln X_t − (ln X_{t−1} + ln X_{t+1})/2;
  - centres: 1994–2012, without 2008–2010 (they touch 2009);
  - units with X > 0 in all three years;
  - σ²_ε,Q = robust variance / 1.5.

| | Q1 + Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|
| σ_ε, S (units, residuals) | 0.526 (21, 121) | 0.559 (50, 415) | 0.299 (66, 823) | 0.151 (69, 1079) |
| σ_ε, PW | 0.557 | 0.549 | 0.296 | 0.156 |
| σ_i, S = √(σ²_emu + σ²_ε) | 0.62 | 0.61 | 0.32 | 0.16 |

In dim fifths, DMSP's noise is the larger part of the link's error.

### 6.3 Hierarchical (empirical-Bayes) shrinkage

**Model:**

  ln L̂[i] = x[i]′β + u[i] + ε[i],  u ~ N(0, τ²),  ε ~ N(0, σ²_i),

with x[i] an intercept, pooled-fifth dummies and department dummies (DECISIONS M09).

**Estimation** (`common.shrink`, as in the VIIRS-like product):

- β by weighted least squares with weights 1/(τ² + σ²_i);
- τ² by the method of moments, mean(r² − σ²_i) over identified units, floored at 10⁻⁴;
- iterated to convergence.

**Posterior:**

- identified unit: mean w·ln L̂ + (1 − w)·x′β, with w = τ²/(τ² + σ²_i), and variance
  (1/τ² + 1/σ²_i)⁻¹;
- unit without an identified link: the prior x′β, with variance τ² + x′Var(β̂)x.

**Estimates** (`s4_link.json`):

| | S | PW |
|---|---|---|
| τ² | 1.057 | 0.865 |
| fifth effects (Q3, Q4, Q5 against Q1 + Q2; s.e. ≈ 0.32–0.34) | −0.71, −0.75, −0.60 | −0.50, −0.50, −0.51 |
| department effects against Beni | +0.18 (La Paz) to +1.18 (Chuquisaca) | +0.19 (La Paz) to +0.88 (Chuquisaca) |

The department effects are large. The DMSP→derived relation differs across regions, perhaps
through DMSP's blooming over different terrain and settlement patterns. The data do not say which.

**Posterior links (S) by fifth:**

| | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| identified units | 0 | 19 | 46 | 65 | 69 |
| median ln L (all units) | +0.22 | +0.22 | −0.02 | −0.15 | −0.20 |
| median weight w (identified) | — | 0.74 | 0.74 | 0.91 | 0.98 |
| median sd, identified units | — | 0.53 | 0.53 | 0.31 | 0.16 |
| median sd, prior units | 1.09 | 1.08 | 1.08 | 1.05 | — |

The sd of a prior link is large because τ² is large: unit links differ a lot even within a fifth
and department.

**Seven links drive τ²** (added after the 2026-12 audit). Seven of the 199 identified S links rest
on a 2013 total below 1 DN·px (emulated or DMSP). Their median |ln L̂| is 4.17, against 0.27 for
the rest; the five largest squared residuals hold 58 % of the sum that sets τ². Without the seven,
τ² is 0.26 instead of 1.06, the fifth effects −0.36, −0.64, −0.61 instead of −0.71, −0.75, −0.60,
and the department effects +0.28 to +0.68 instead of +0.18 to +1.18. So the prior links, and their
s.d. of about 1.1, are set largely by these seven units; 11 units have a posterior |ln L| above 2.
The pre-registered model is kept; a minimum light for identification, or a heavy-tailed model,
would be a new method (§10, item 12).

---

## 7. The reharmonized series

Step 5 (`s5_products.py`) builds the panel. For X ∈ {S, PW}:

| years | value (derived scale) | 95 % interval | DMSP-scale twin (`_ds`) |
|---|---|---|---|
| 2014–2016 | X (recomputed, §3) | = value | X / L[i] |
| 2017–2024 | X^c (offset transfer, §4.2) | = value | X^c / L[i] |
| 1992–2013 | X^r · L[i] | X^r · exp(ln L ± 1.96 sd) | X^r |

- X^r is the DMSP value, with 2009 repaired (§4.1). L[i] = exp(posterior ln L).
- **Missing values:** unit-years with X^r = 0 are missing and flagged (`flag_rh_missing`,
  `flag_pw_rh_missing`). Zero in DMSP means below its detection, and a ratio cannot turn a zero into
  a level (DECISIONS M10). The twin keeps them as zeros.
- **Counts:** of 7,546 era-1 unit-years, 3,833 are missing for S and 3,880 for PW. By year, S is
  missing in 247 units in 1992, 182 in 2001, 152 in 2009 and 138 in 2013.
- **Prior links:** 210 era-1 values of S (5.7 %) and 202 of PW use a prior link. Their units are
  lit in some DMSP year, but dark in DMSP 2013 or in the emulated 2013.
- **Per person:** `ntl_pc_rh` divides `ntl_sum_rh` by the census population (the published panel's
  `pop_census`).

The units dark in DMSP 2013 hold only 0.02 % of 2014's derived light, so the national sums of era 1
leave out little light near the switch. Further back they leave out more: the 247 units missing in
1992 hold 4.5 % of 2014's derived light (182 units in 2001, 1.4 %), so early national sums on the
derived scale are a few per cent low, and growth from them a little high (2026-12 audit).

### What the link changes and what it does not

- **It changes** each unit's DMSP-era level, by one factor for all 22 years.
- **It does not change** growth inside 1992–2013, apart from the 2009 repair. DMSP's own dynamics,
  including its noise and its composition shifts (the published package's QUALITY L05), are kept.
- **It does not change** the derived era, apart from the 2017 offset transfer.

---

## 8. Validation

Step 6 (`s6_validate.py`) runs every pre-registered test and records PREREGISTRATION.md's SHA-256
in `s6_validate.json`.

### 8.1 Summary of tests

| test | what it asks | S | PW |
|---|---|---|---|
| TC-1 | the 2009 rule on mimicked years (§4.1) | **pass** | — |
| EM-1 … EM-4 | emulator accuracy (§5.3) | **EM-2 fails** on 2 of 3 tasks; the rest pass | reported: EM-2 fails on 1 of 3 |
| B-1 | each fifth's 2013→2014 change within its within-era one-year range | **pass** (raw: fail) | **pass** (raw: pass) |
| B-1s | the same against derived-era windows only | **fail:** Q3 +0.358 > +0.355 | **fail:** Q3 +0.392 > +0.288 |
| B-2 | gradient Q2 − Q5 within the within-era range | **pass:** +0.23 (raw +0.97, fail) | **pass:** −0.04 (raw +0.31, pass) |
| B-3 | national change within the within-era range | **pass:** +0.114 (raw +0.003, pass) | — |
| V-1d (reported) | each fifth's 2016→2017 change within its other derived-era changes | **pass** (raw: Q3 fails) | **pass** (raw: pass) |
| LC-1 | coverage of 1.96·σ_emu on the test tasks ≥ 0.85 | **0.908** | **0.933** |
| NC-1 | coverage of 1.96·σ_ε·√1.5 on held-out centres 2011–2012 ≥ 0.85 | **0.942** | **0.947** |

### 8.2 Reading the seam tests

**The bands.** The within-era windows are 1992→1993 … 2012→2013 and 2014→2015 … 2023→2024,
without the two windows that touch 2009. DMSP's one-year changes are noisy, so the bands are wide.
For S, the ranges are:

| | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|
| within-era range | −0.21 to +0.70 | −0.94 to +1.05 | −0.30 to +1.40 | −0.13 to +0.63 |
| derived-era range (B-1s) | −0.08 to +0.54 | −0.04 to +0.35 | −0.08 to +0.27 | −0.04 to +0.15 |

**The 2013→2014 change by fifth, S:**

| | Q2 | Q3 | Q4 | Q5 | gradient |
|---|---|---|---|---|---|
| raw | **+0.87** | +0.41 | −0.07 | −0.10 | **+0.97** |
| rh | +0.32 | +0.36 | +0.10 | +0.10 | +0.23 |

- **B-1 and B-2 discriminate for S.** The raw series fails them (Q2 +0.87 above +0.70; gradient
  +0.97 above +0.60), and rh passes.
- **For PW they do not discriminate.** The raw series passes them too. Only the strict test sees
  the raw PW switch: Q3 +0.29 is above its derived-era maximum of +0.26, and Q4 −0.19 and Q5 −0.18
  are below their minimums of −0.07 and −0.05. The rh series passes Q4 and Q5, and fails Q3.
- **B-1s fails for rh in Q3, for both measures.** Q3 gains a little more at the switch than in any
  derived-era year. The raw Q3 change (+0.41) was also above that range.
- **The tests are weak by construction** (stated in the pre-registration). Without shrinkage, a
  unit's rh change at the switch would be the emulator's predicted one-year change of the derived
  scale, ln X₂₀₁₄ − ln X̂₂₀₁₃. So B-1 to B-3 only show that the link creates no abnormal jump. The
  link's accuracy is what LC-1 and NC-1 test.
- **Shrinkage brings part of the switch back** (corrected after the 2026-12 audit). With shrinkage,
  an identified unit's change is the emulator's prediction plus (1 − w)(ln L̂ − x′β): with w about
  0.74 in Q2–Q3, a quarter of each unit's deviation from its prior returns. The fifth medians of the
  emulator's prediction alone are +0.15 (Q2) and +0.21 (Q3), inside the strict range; those of the
  rh series are +0.32 and +0.36. So most of the remaining gradient (+0.23) and the B-1s failure in
  Q3 come from the shrinkage step, with its prior set largely by seven extreme links (§6.3).

### 8.3 The 2017 step

| S | Q2 | Q3 | Q4 | Q5 | band |
|---|---|---|---|---|---|
| 2016→2017 change, raw | +0.30 | **+0.39** | +0.20 | +0.08 | |
| 2016→2017 change, rh | +0.09 | +0.19 | +0.09 | +0.06 | |
| κ, raw | **0.354** | **0.382** | 0.129 | 0.066 | 0.233 |
| κ, rh | 0.171 | 0.187 | 0.041 | 0.025 | 0.202 |

For PW: κ raw 0.184, 0.219, 0.112, 0.037 against a band of 0.185 (identified in Q3). κ rh is 0.144,
0.037, 0.029, 0.019 against 0.182 (not identified).

### 8.4 Calibration of the link uncertainty (LC-1, NC-1)

The link's variance has two parts, and each is checked on data it was not estimated from.

- **LC-1 (emulator part):** on the three test tasks pooled, 90.8 % of unit errors (n 743) lie
  within ±1.96·σ_emu,Q; for PW 93.3 % (n 733).
  - By task: 86 % (2016→2015), 90 % (2019→2018), 95 % (2024→2023).
  - By fifth: Q1 79 %, Q2 93 %, Q3 91 %, Q4 95 %, Q5 87 %.
- **NC-1 (DMSP noise part):** σ_ε is re-estimated on centres 1994–2007 only. On the held-out
  centres 2011 and 2012, 94.2 % of residuals (n 382) lie within ±1.96·σ_ε·√1.5; for PW 94.7 %.
  - By fifth: Q1 + Q2 73 %, Q3 95 %, Q4 96 %, Q5 96 %.

Both pass the 85 % bar, pooled. The stated uncertainty is too small in Q1 (emulator part, 79 %)
and in Q1 + Q2 (noise part, 73 %). The intervals of dim units should be read as lower bounds of
the uncertainty.

**What the checks do not show** (added after the 2026-12 audit):

- **Heavy tails.** Covering 95 % of the held-out emulator errors needs 1.96 σ_emu multiplied by
  1.53 overall, 2.73 in Q1 and 2.22 in Q5 (PW: 1.30; Q1 3.45).
- **Shared errors.** The fifth-median error changes from task to task (pooled +0.03, −0.00, −0.05),
  so errors are partly common to a fifth. (Spatial correlation of the shrinkage residuals is weak:
  Moran's I 0.08, p = 0.06.)
- **Where they were checked.** The test tasks are one-year steps inside the derived era (2016→2015,
  2019→2018, 2024→2023). The link's own task, 2014 → 2013, crosses the switch and cannot be
  checked.
- **What the intervals cover.** The link only: they do not include DMSP's noise in the year whose
  level they bound, so they are not intervals for a unit's true derived-scale level in that year.

### 8.5 External benchmark (reported, no bar)

The partial correlation of Δln X over 2012→2024, a window that crosses the switch, with the census
changes 2012→2024 in electricity coverage and in a household-asset index. Controls: electricity
coverage 2012, raw ln X₂₀₁₂, ln census population 2024 and ln area. Paired bootstrap of the
difference: 2,000 draws, seed 20261202.

| measure (n) | census change | raw | rh | rh − raw, 95 % CI |
|---|---|---|---|---|
| S (215) | electricity | +0.028 | −0.013 | [−0.250, +0.166] |
| S (215) | assets | +0.085 | +0.091 | [−0.096, +0.119] |
| PW (211) | electricity | +0.130 | +0.033 | [−0.207, +0.007] |
| PW (211) | assets | +0.116 | +0.102 | [−0.104, +0.074] |

The reharmonization does not improve agreement with census change. Every interval contains zero.
For PW and electricity the point estimate falls, and the interval nearly excludes zero. Two
reasons are likely:

- the benchmark units are those lit in DMSP 2012, mostly bright, where the switch was small;
- 2012→2024 growth is dominated by the derived era, which both series share.

The benchmark cannot show that the link is right. It can only fail to show that it helps.

### 8.6 Reported diagnostics

- **National effects:**
  - the 2009 repair: +9.4 %;
  - the offset transfer: −2.3 % (2017) to −2.7 % (2024);
  - the link: national 2013 on the derived scale is 192,307, 10.6 % below DMSP's 215,044.
- **Prior links:** 5.7 % of era-1 values of S (5.5 % of PW).
- **Missing unit-years:** 3,833 (S), 3,880 (PW).

---

## 9. Results

### 9.1 National series

National total light, sum over units with a value (thousand DN × pixels; `s5_products.json`):

| | 1992 | 2001 | 2009 | 2012 | 2013 | 2014 | 2017 | 2024 |
|---|---|---|---|---|---|---|---|---|
| raw | 39.7 | 121.0 | 108.3 | 206.7 | 215.0 | 215.6 | 287.8 | 361.1 |
| rh (derived scale) | 34.8 | 105.9 | 107.8 | 184.2 | 192.3 | 215.6 | 281.2 | 351.5 |
| DMSP-scale twin | 39.7 | 121.0 | 118.4 | 206.7 | 215.0 | 242.8 | 321.2 | 437.2 |

- **Era 1 sits 9–13 % lower** on the derived scale (rh over the twin, 0.874–0.912 by year). §5.5
  explains why the national level depends on the anchor. The national 2013→2014 change becomes +0.114,
  in line with the derived era's own growth (2014→2015 +0.126), instead of +0.003.
- **The 2009 dip is reduced:** 2008→2009 +0.03 and 2009→2010 +0.25 (raw −0.07 and +0.34). The
  repaired 2009 is still 0.12 log points below the log-linear path between 2008 and 2010 (§4.1).
- **Era-1 national sums leave out the dark units.** Their derived-scale light is not identified.
  Near the switch they hold almost no light (0.02 % of 2014's).

### 9.2 By brightness fifth

The median ln S of the units lit in each year changes little in level for the bright fifths, by
their link (Q5 about −0.2), and rises for the dim ones (Q2 about +0.2). The paths of Q2 and Q3 in
era 1 remain noisy: that is DMSP's noise, which the link does not touch (fig. 4).

### 9.3 Figures (`outputs/figures/`)

1. **`fig1_switch_by_fifth.png`:** the 2013→2014 change by fifth, raw and rh, for S and PW, against
   each fifth's derived-era range.
2. **`fig2_national.png`:** national total light 1992–2024, raw and rh, with the sum of the units'
   95 % bounds. The sum of bounds is conservative, because unit errors are not perfectly correlated.
3. **`fig3_step2017.png`:** the 2016→2017 change by fifth against each fifth's other derived-era
   changes, raw and rh.
4. **`fig4_fifth_paths.png`:** the median ln S by fifth over 1992–2024, raw and rh.

---

## 10. Limitations

1. **The emulator is an approximation.** Its input is Cheng et al.'s VIIRS (EOG monthly composites
   averaged to years), not the VNL v2 annual composites behind the derived DN. It misses its fifth
   bar EM-2 on two of three test tasks, with fifth biases up to about ±0.15.
2. **One year anchors each link.** The link uses 2013 only. DMSP's noise in that year enters the link
   in full, and the noise part of the variance is under-stated for the dimmest units (NC-1: 73 %
   coverage in Q1 + Q2). Within fifths, a unit's posterior ln L correlates −0.48 with its derived
   growth 2014→2024 (2026-12 audit), which a smoothed DMSP anchor would reduce.
3. **The emulator is trained one year away.** It emulates 2013 from a model of 2014. Any change in
   Chiovelli et al.'s model inputs between years is not seen.
4. **The switch tests are weak.** They show that no abnormal jump is created, not that the level is
   right. The strict test B-1s fails in Q3, because of the shrinkage (§8.2). The census benchmark
   shows no gain.
5. **Missing values.** Half of the era-1 unit-years have no derived-scale value. Any analysis of
   dim units before 2014 rests on the units DMSP lit, a selected sample (the published package's
   QUALITY L01).
6. **DMSP's own dynamics are kept.** Growth inside 1992–2013 is DMSP's, with its noise (σ about 0.5
   log points a year in dim fifths) and its composition shifts.
7. **The 2017 correction carries no stated uncertainty.** The offset c0 is an estimate of the
   VIIRS-like product, and the emulator transfers it. The era-2 bounds equal the value.
8. **The 2009 repair** restores the national level on mimicked years, but its unit errors in the
   repaired units reach 0.18–0.22 log points.
9. **The inherited caveats of the source and the published panel** remain: DN is not radiance
   (QUALITY L09); values above DN 63 are modelled (L10); 2024 lies beyond the source paper's span
   (L11); the population weight is fixed at 2024 (L13).
10. **The national level of era 1 is a convention.** The derived scale is defined by the 2014–2024
    mapping, which gives 2013 about 10 % less light than DMSP (§5.5). Levels on the DMSP scale
    (`_ds`) are about 10 % higher in era 1. Each unit's growth is the same under both; the growth of
    sums is not (national 2014→2024: +0.49 against +0.59).
11. **The method is not independent of the VIIRS-like product.** It uses the VIIRS-like product's
    brightness fifths, its 2017 offset and the VIIRS era of the VIIRS-like series. An error in those
    carries into both products.
12. **Seven extreme links set the prior** (§6.3; added after the 2026-12 audit). Links that rest on
    a 2013 total below 1 DN·px raise τ² from 0.26 to 1.06. Every prior link, its s.d., and the
    shrinkage weights depend on them.
13. **The intervals cover the link only, and their errors are shared** (§8.4). They do not include
    DMSP's noise in the year bounded, they are heavy-tailed, and errors are partly common to a
    fifth.

---

## 11. Guidance for users

- **Levels across 1992–2024:** use `ntl_sum_rh` or `ntl_pw_rh`, with their 95 % intervals
  (`_lo`, `_hi`) for the DMSP years. Do not read a dim unit's level before 2014 as precise. In Q2
  and Q3 the median interval spans a factor of about 8; in Q5, about 1.9. The intervals cover the
  link only, not DMSP's noise in that year, and are too narrow in Q1 and Q5 (§8.4).
- **Growth across the switch** (a window that contains 2013→2014): use the rh series. Report the
  link uncertainty, for example by redrawing each unit's link from N(link_ln, link_sd²) and
  recomputing. Add a draw common to each fifth (errors are partly shared, §8.4), or the redraws
  will understate the uncertainty of any sum or average.
- **Sums across the anchor choice:** a unit's growth is the same on both scales, but national and
  departmental growth is not (§5.5). Report both if the conclusion depends on aggregate growth.
- **Growth inside 1992–2013:** the rh and raw series give the same growth (apart from 2009). The
  link does not help, and DMSP's noise argues for multi-year averages.
- **Growth inside 2014–2024:** use the rh series, which removes the January 2017 step.
- **Dark units:** a missing rh value means DMSP saw no light. It does not mean no light.
  `ntl_sum_rh_ds` keeps the zeros on the DMSP scale. Do not fill the gaps with zeros on the derived
  scale.
- **Prior links** (`link_source` = prior) carry the uncertainty of the prior. Consider dropping
  them in unit-level analyses.
- **Compare with the VIIRS-like product** by growth or rank, not level. The two series measure
  different things (DN against radiance).

---

## 12. Research process and pre-specification

**Order of work** (CHANGELOG.md):

1. **Diagnosis.** Exploratory scripts, consolidated in step 0.
2. **Exploration of design choices:**
   - x1: three treatments of the 2017 step;
   - x2: isotonic against tree emulators, applied forward.
3. **A first 2009 rule** was tried on mimicked years. It replaced every capped pixel. The
   pre-registered rule adds the adjacent-year condition and the DN ≥ 45 margin, and had not been run
   when the pre-registration was written.
4. **PREREGISTRATION.md.** Written before the emulator's tuning and test tasks, the population
   weights, the link, the shrinkage, any reharmonized value, the calibration checks and the external
   benchmark.
5. **Steps 2–6** ran once as pre-registered. No amendment has been made. Every failure (EM-2,
   B-1s, the benchmark) is reported as it came out.

**Corrections to the pre-registration's background.** Its list of what had been seen contains two
imprecise figures:

- "400–600 per year in 2006–2013" pixels at DN ≥ 55: the true range is 190–600 (2008: 190);
- the 2009→2010 national rise of "34 %": this is 34 log points, +40 %.

Neither enters a rule or a test. The pre-registration is left unedited, since its SHA-256 is
recorded.

**Errata of v1.0.1 (2026-12-04).** An independent technical audit (`AUDIT_2026-12.md`; scripts in
`audit/2026-12/`) reran every step and recomputed the main results in separate code. Every product
value and every pre-registered result was reproduced; none changes. Corrected statements, marked
"2026-12 audit" in the text:

1. **The 2009 cause** (§1.1, §2.3; DECISIONS M05; README): the source ranks the pixels to replace
   by the nearest year's radiance-calibrated composite; the missing 2009 correction is not explained
   by the absence of a 2009 composite.
2. **"Calibrated"** (Summary, §8.4; README): the coverage bars pass pooled; the intervals are not
   calibrated in the dim fifths, are heavy-tailed, share errors within fifths, and cover the link
   only.
3. **Shrinkage and the switch** (§8.2): the rh switch change is the emulator's prediction only
   without shrinkage; the B-1s failure comes from the shrinkage step.
4. **Seven extreme links** (§6.3, §10 item 12): they set τ² and the priors.
5. **Growth under the two anchors** (§5.5, §10 item 10, §11; DECISIONS M01; README): equal for
   units, not for sums.
6. **"Only if"** (§5.5): one explanation among others; the VIIRS configuration change is ruled out
   over Bolivia (Earth Engine).
7. **Chiovelli et al.'s checks** (Summary, §1.5): they include within-unit panels across the switch;
   precision 0.53.
8. **"Published" statistics** (§6.1, §7; PREREGISTRATION's "D-X is the published statistic"): they
   are recomputed here.
9. **TC-1's power and "the 2009 dip is gone"** (§4.1, §9.1).
10. **The 2017 factor at unit level** (§4.2).
11. **Numbers:** σ_i for Q3 is 0.61 (§6.2); the 95th percentile of the unit gap is 0.47 % (§3); the
    VIIRS-like national totals of §5.5; derived DN are not capped at 63 (§5.1).
12. **The emulator's input** (§1.3): the masking difference.
13. **Unit sets:** EM-4's national total and B-3's national change use only units lit in both years
    of the pair (`s3_emulator.py`, `s6_validate.py`). On all units EM-4's 2016 → 2015 error is +4.1 %
    instead of +3.7 %; it passes either way.


**Limits of the pre-specification:** as in the VIIRS-like product, it is internal. It was written by
the analyst within the same working session and not deposited with an external registry. Step 6
records its SHA-256; the git history protects it from the first commit. In a paper it should be
described as a pre-specified analysis plan, not as a registered report.

---

## 13. References

- Chiovelli, G., Michalopoulos, S., Papaioannou, E., and Regan, T. (2026). Illuminating the Global
  South. *The Economic Journal*. https://doi.org/10.1093/ej/ueaf134
- Chiovelli, G., Michalopoulos, S., Papaioannou, E., and Regan, T. (2026). DMSP-like annual
  nighttime lights, 1992–2025 (data). Zenodo. https://doi.org/10.5281/zenodo.20558766 (replication
  package https://doi.org/10.5281/zenodo.17915327)
- Li, X., Zhou, Y., Zhao, M., and Zhao, X. (2020). A harmonized global nighttime light dataset
  1992–2018. *Scientific Data*, 7, 168. https://doi.org/10.1038/s41597-020-0510-y
- Cheng, H., Geng, M., Li, X., Li, S., Zhao, M., Lin, C., Wang, J., Gong, P., and Zhou, Y. (2026).
  A temporally consistent global 500 m-resolution monthly VIIRS-like nighttime light dataset
  (1992–2024). *Earth System Science Data*, 18, 3449. https://doi.org/10.5194/essd-18-3449-2026
- Elvidge, C. D., Zhizhin, M., Ghosh, T., Hsu, F.-C., and Taneja, J. (2021). Annual time series of
  global VIIRS nighttime lights derived from monthly averages: 2012 to 2019. *Remote Sensing*, 13(5),
  922. https://doi.org/10.3390/rs13050922
- Bondarenko, M., et al. (2025). Constrained estimates of 2015–2030 total number of people per grid
  square, R2025A v1. WorldPop. https://doi.org/10.5258/SOTON/WP00839
- Mendez, C. (2026). Population-weighted DMSP-like nighttime lights for Bolivia's 343
  municipalities, 1992–2024, v1.0. (`ntl-popweighted-bolivia-adm3-dmsp-like/`)
- Mendez, C. (2026). Reharmonized VIIRS-like night lights for Bolivia's 343 municipalities,
  1992–2024. (`ntl-reharmonized-bolivia-adm3-viirs-like/`)
- INE (2012, 2024). Censo Nacional de Población y Vivienda. Instituto Nacional de Estadística,
  Bolivia.
- SDSN Bolivia (2025). Límites Municipales Bolivia 2025.

**Methods used, for the paper's own reference list** (standard results; no code is taken from
them):

- extremely randomized trees: Geurts, Ernst and Wehenkel (2006), *Machine Learning* 63(1), 3–42;
- empirical-Bayes shrinkage: Efron and Morris (1975), *JASA* 70(350), 311–319; Morris (1983),
  *JASA* 78(381), 47–55.
