# Design decisions: Bolivia 343 population-weighted nighttime-light panel

**Dataset version 3.1 (2026-12-03; documentation only, values as in 3.0).** This is the register of the choices that shaped the data set:
what was decided, by whom, why, and what it costs. Its purpose is to stop a later reviewer, human or
AI, from "fixing" a deliberate choice, and to show which choices are open to revision.

**Who decided:**
- **owner:** the data set's author (Carlos Mendez), in a recorded question round before the work was
  done;
- **build:** a rule of the build pipeline, adopted because a measurement showed the alternative to be
  wrong. The measurement is cited.

**How to change a decision.** An owner decision is reverted only with the owner's agreement. A build
decision is reverted only with a new measurement showing it wrong. Either way, record the change here
(a new row; never delete the old one), in `CHANGELOG.md`, and in `AUDIT.md` if a value changes.

Evidence IDs refer to:
- `CLAIMS.md` (STR-, POP-, LEV-, GRO-, SEAM-, LOG-, MEAS-, ANOM-, EE-, A6-, VAL-, BRG-, CHG-, STEP-,
  CITY-, DIAG-, PART- claims);
- `AUDIT.md` (A1–A14 and probes P1–P6 of v2.0; findings R1–R7 and B1–B12, probes P7–P12b, diagnostics
  D1–D8 and the cold read's CR1–CR18 of v3.0);
- `QUALITY.md` (limitations L01–L26).

---

## 1. Scope: what the panel measures, where and when

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D01 | **Units: the 343 units of INE's 2024 census list** (typed from name labels as 336 municipalities, 4 indigenous autonomies on a municipality and 3 TIOCs; 335 / 5 / 3 since v3.0, D40), with SDSN Bolivia's *Límites Municipales Bolivia 2025* polygons. Lakes and salt flats are holes, not units | owner, 2026-12-01 | The newest official list, and the one the 2024 census tabulates; one-to-one with INE codes | Earlier years describe today's territories, not the municipalities that existed then (L14). Older INE tables need the code bridge (A10). The unit types come from name labels, not INE's classification (L24). **v3.0: one type corrected from INE's list (D40)** |
| D02 | **One unit list for all 33 years**: no historical boundaries | owner, 2026-12-01 | A balanced panel on fixed territories is what space-time analysis needs | Same as D01 |
| D03 | **Light: `viirs_like_annual`, the authors' annual composites, release v2, of Cheng et al. (2026)**, uploaded unchanged to Earth Engine | owner, 2026-12-01 (confirmed 2026-12-02) | The only product that is VIIRS-like over the whole of 1992–2024 | Two sources joined at 2012 (L01); the reconstructed era is model-based (L02) |
| D04 | **Annual grain only**: no monthly panel | owner, 2026-12-01 | Annual means average away monthly masking and noise | Seasonality and within-year events are invisible |
| D05 | **Full span, 1992–2024, including the partial years 1992 and 2012** (April–December means), flagged by `partial_year` | owner / build, 2026-12-02 | Dropping them would lose the first reconstructed year and the first VIIRS year; the flag lets users exclude them | Growth from 1992 or 2012 is slightly understated (L03). **v3.0: 1992 is anomalously low, so growth from 1992 is overstated (AUDIT §6.3, R3; L03 restated)** |

## 2. Construction in Earth Engine

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D06 | **Every reduction pinned to the light raster's own projection** (`crs: ntlProj`), no metre scale | build | A rounded 500 m scale moved small units' population by +1 % to +19 % (EE-11) | None measured. **v3.0:** the light sums are pinned to WorldPop's 93 m grid (D36) and the population and weighted mean to its native grid (D33); every reduction is still pinned to a source's own projection, never to a metre scale |
| D07 | **Weight: WorldPop R2025A, 2024, Bolivia raster only, building-constrained**, held fixed in every year | owner, 2026-12-01 | Newest WorldPop; the census year; constrained to buildings. The unconstrained raster moved big-city `ntl_pw_mean` by −23 % to −64 % (EE-12) | Fixed-weight index (L04); WorldPop disagrees with the census unit by unit (L05) |
| D08 | **Population moved to the light grid by a conserving density round trip**, zero-filled (not masked) outside the raster and over water | build | A count raster resampled by sum loses or double-counts people; masked edges leave fractional weights | Small units move −7.8 % to +14.4 % against a native sum (L09, POP-10). **Superseded in v3.0 by D33** (native grid for the weighted mean and `pop_2024`) |
| D09 | **Lit = radiance > 0.** A unit observed but dark gets `ntl_sum = 0` and a blank `ntl_mean_lit`; a blank is never a zero | build | Honest nulls: 0 means "observed and dark", blank means "undefined" | The lit share inherits the source's detection floor (L12). **Superseded in v3.0 by D29** (lit = radiance > 0.4 nW); the honest-null rule stands |
| D10 | **Mean lit radiance and lit share divide by coverage-weighted counts** (v2.0). Whole-pixel counts are still exported | owner, 2026-12-02 | Earth Engine weights a border pixel by its coverage in a sum but counts it whole in a count; v1.0's ratio was biased low (A3, MEAS-03) | v1.0 values of `ntl_mean_lit` and `lit_share` changed; recoverable as `ntl_sum / n_px_lit` and `n_px_lit / n_px_valid` |
| D11 | **Add an area-weighted total** (`ntl_sum_area`) and keep `ntl_sum` | owner, 2026-12-02 | Northern pixels are 6.6 % larger than southern ones (MEAS-07, GEO-05) | Two totals; use `ntl_sum_area` for level comparisons across latitude |
| D12 | **Keep the source's equal-area area** (`area_ea_km2`) beside Earth Engine's geodesic area (`area_geod_km2`) | build, 2026-12-01 | EE's area is 0.25–0.41 % larger (POP-14) | Never mix the two in one density |

## 3. Population, benchmarks and derived measures

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D13 | **Three population series, never spliced**: fixed WorldPop 2024 (the weight), INE census interpolated to every year, WorldPop of each year 2015–2024 | owner, 2026-12-02 | Splicing two sources would create a break in 2015; the census is the official count | Users must choose; per-person levels should use the census (QUALITY.md §2.4) |
| D14 | **Census population on the 343 units**: 2024 native; 2001 and 2012 from INE's own 343-unit REDATAM bases; 1992 carried from 339 units with each old unit's 2001 split, i.e. the children's shares at their first separate census | owner, 2026-12-02 | INE's own re-tabulations are the best available; the 2001 split is the closest observed partition to 1992 | 1992 unit counts for split units rest on 2001 shares (L15) |
| D15 | **Census interpolation: geometric between census dates, evaluated at 1 July**; 2024 extrapolated 100 days at the 2012–2024 rate | owner / build, 2026-12-02 | Constant growth rate between censuses is the standard demographic assumption | Intercensal paths are smooth by construction: they carry no annual information |
| D16 | **Electricity access harmonised to "electricity from any source"** across four differently worded census questions; grid-only kept for 2012 and 2024 | build, 2026-12-02 | The only definition all four censuses support | 1992/2001 wording differs (L15) |
| D17 | **Benchmarks are economic only**: INE census population and electricity, INE department GDP. No other satellite products, no fire test | owner, 2026-12-02 | The benchmarks must share nothing with the satellite product | The reconstructed era is not compared with raw DMSP or other harmonised products (L02); fires untested (L13). **Reopened by the owner for v3.0**: fire test (D31), reconstruction test (D38) and new non-satellite benchmarks (D43) |
| D18 | **GDP: INE departmental accounts at constant 1990 prices**; non-extractive = basic-price GDP minus "extraction of mines and quarries"; a blank activity cell is zero | build, 2026-12-02 | INE's own long series; extraction is the known wedge between light and output | 2017–2024 preliminary; nine departments only (L16) |
| D19 | **Two kinds of log**: pure logs `lnp_*` for growth (v2.0), and `ln(x + ε)`, ε = 0.1 × median positive value, kept under their old names for the anomaly detectors | owner, 2026-12-02 | The pooled ε compresses 1990s growth and flips the β-convergence sign (LOG-04) | Pure logs drop zero-light unit-years, which cluster in the 1990s |
| D20 | **The 2011→2012 seam is documented, never bridged or adjusted** | owner, 2026-12-02 | Any bridge imposes a model of its own; the era indicators let each analysis choose | No series is comparable across the seam for a cross-section (L01). **Confirmed in v3.0 by test (D37)** |

## 4. Anomaly screening

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D21 | **Detectors on `ln(x + ε)`, one ε per measure**, era-specific robust noise scales, one-year reversals at robust z > 5 and an effect ≥ 25 % | build, 2026-12-01 | `log1p` silenced the per-capita measure; the tails are heavy (z > 3.5 flagged too much) | Flags depend on these thresholds |
| D22 | **Breaks: `ruptures` PELT, penalty 6·σ²·ln T, segments ≥ 3 years**, level shift ≥ 25 % or slope change ≥ 0.08 per year; a `window-edge` tag | build, 2026-12-01 | A BIC-like penalty (≈ 3) found breaks in 90 % of units | Same |
| D23 | **Spatial outliers: LISA (999 permutations, seed 20261201)** on the 2024 level and the VIIRS-era change, plus "out of line with neighbours" at robust z > 3.5 | build, 2026-12-01 | Fixed seed for reproducibility | Same |
| D24 | **Flags are leads, not events**: the panel carries per-unit-year counts and a shortlist (99 units in v2.x, 35 in v3.0, D44), not adjusted values | owner, 2026-12-01 | Nothing has been ground-truthed | Users must verify any flag before using it (L19) |

## 5. Distribution

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D25 | **Stata panel as the analysis file**: snake_case English names, labels, notes and characteristics, format 118 (Stata 14+), `mun_id` = numeric INE code, plain `.` for missing; a full CSV twin for R and Python | owner, 2026-12-02 | Colleagues analyse in Stata; the CSV twin serves everyone else | CSV names differ from Stata names; the map is in `char [csv_name]` and the variable dictionary |
| D26 | **Versioning MAJOR.MINOR** with a CHANGELOG. 2.1 is a documentation and reproducibility release with values identical to 2.0 | owner, 2026-12-02 | Users must know when values change | — |
| D27 | **Build in the `gee` repository; publish a self-contained package to `quarcs-lab/data2026d-bolivia343-nlt-cheng2026`**, including the boundaries (license caveat stated) and, from 2.1, the build code, the pipeline's documentation, the boundary source with its cleaning script, and the small INE input tables | owner, 2026-12-02 | External reviewers must be able to rebuild and check everything from the package alone | The raw REDATAM archives (290 MB; 1.4 GB extracted) are not shipped; their URLs and SHA-256 are |
| D28 | **License CC BY 4.0; cite "Mendez, C. (2026) … Nagoya University", with no URL** while the repositories are private | owner, 2026-12-02 | — | Add a URL or DOI when the package becomes public |

## 6. The v3.0 audit (AUDIT.md §6)

Every row below applies a rule that was written down before its test ran (AUDIT §6.2 and its
amendments, §6.2.1). The evidence IDs are claims (A6-…) recomputed from the shipped diagnostic tables.

| id | decision | by, when | why | cost or consequence |
|---|---|---|---|---|
| D29 | **Lit = radiance > 0.4 nW/cm²/sr**, in all years, for the lit counts, the lit share and the lit mean (`n_px_lit`, `n_px_lit_w`, `lit_share`, `ntl_mean_lit`, `ntl_sum_lit`). Supersedes D09 for these measures | build (rule PR1), 2026-12-02 | The VIIRS detection floor rises to the 0.4 nW bin by 2022 in some departments (A6-08); below it, the lit share tracks the floor, not the ground | Lit counts and the lit share fall in every year; light between 0 and 0.4 nW no longer counts as "lit" |
| D30 | **Totals and the weighted mean keep all positive light**; the light above the threshold ships separately as `ntl_sum_lit` | build (rule PR1), 2026-12-02 | Light below 0.4 nW still predicts census population, electricity and assets, given the light above it (Holm, A6-09) | `ntl_sum` still carries the rising floor; `ntl_sum_lit` is the floor-free alternative |
| D31 | **No fire mask**; `fire_excess_share` ships as a diagnostic | build (rule PR2), 2026-12-02 | Night-fire light is not material for the paper's uses: rank ρ ≥ 0.996, 1 of 328 trends moved, department shares ≤ 0.38 points (A6-12) | A few gas-flaring unit-years carry most of their light as fire excess (up to 91.7 %) |
| D32 | **The annual composites stay the VIIRS-era definition** (B0, the median of months, rejected) | build (rule B0), 2026-12-02 | B0 barely moves the seam gradient (1.50 → 1.47, A6-11) | — |
| D33 | **The weighted mean and `pop_2024` on WorldPop's native 93 m grid**, light read by nearest neighbour. Supersedes D08 for these two | build (rule PR3), 2026-12-02 | Exact by construction; the light-grid round trip moved unit-years by −62.7 % to +37.2 % (1st–99th percentile, A6-06) | `ntl_pw_mean` and `pop_2024` change for small and border units |
| D34 | **The fixed weight stays 2024** (D07 confirmed) | build (rule PR4), 2026-12-02 | No 2013–2024 trend moves by more than one SE under a 2020 or 2015 weight (A6-07) | — |
| D35 | **A time-varying weighted mean, 2015–2024** (`ntl_pw_mean_tv`), blank before 2015, beside the fixed one | owner, 2026-12-02 | Lets users see population reallocation; R2025A starts in 2015 | It differs from the fixed mean by −3.1 % to +0.3 % (5th–95th percentile of unit-years 2015–2023, median −0.5 %; 2024 is equal by construction; A6-07, POP-22) |
| D36 | **Every light sum and coverage-weighted count on the 93 m sub-grid** (`LIGHT_SUBGRID`) | build (rule PR5), 2026-12-02 | In 2024 the sub-grid moves 56 of the 339 lit units by more than 1 % (−9.4 % to +5.0 %), against the rule's 18 of 343 (A6-17) | Border units change. **The rule's premise did not hold** (v3.0 cold read, CR5): the coverage weights do not overlap, since each unit's weighted count matches its own area (PART-01); the gap P12 measured was the union reduction falling short. The decision stands as taken under its rule; which allocation is closer for the 56 units is untested (L08) |
| D37 | **No seam bridge** (D20 confirmed by test) | owner rule, tested 2026-12-02 (PR6) | No candidate passed all three out-of-sample tests (AUDIT §6.5) | The seam stays: within-era analysis only (L01) |
| D38 | **The reconstruction is documented, not replaced** | owner (pre-registered), 2026-12-02 (PR7) | Against the 1992/2001 censuses it adds population information but not electrification beyond `dmsp_like_econ` (A6-14); GAIA adds nothing (A6-15) | L02 restated with the evidence |
| D39 | **Non-residential light is material**: `ntl_sum` stays total light; residential light (`ntl_sum_res`), the non-residential share (`nonres_share`) and an outlier flag (`flag_light_pc10`) ship | build (rule PR9), 2026-12-02 | Light on pixels with no GHS-POP residents is above 10 % of national light in 25 of 33 years and moves department shares by up to 6.0 points (A6-16) | The share also counts glow spilling from towns onto empty neighbouring pixels (L13) |
| D40 | **Uru Chipaya (`040903`) typed `indigenous_autonomy`**, from INE's list (`UNIT_TYPE_OVERRIDE` in the Earth Engine script) | build, 2026-12-02 | INE lists eight TIOC-type units; the eighth carries no label in its name (L24) | Unit types 335 / 5 / 3 |
| D41 | **Anomaly screening: per-person light on census population; a `system-step` context tag for 2016–2018** | build (amendment 4), 2026-12-02 | QUALITY rates WorldPop per-person levels "not credible" unit by unit; the 2017 step is upstream (R2) | Flags and shortlist change |
| D42 | **Validation inference**: province-clustered SEs, Conley SEs at 50/100/200 km, Moran's I, wild-cluster bootstrap (Webb, nine departments), Prais–Winsten unit trends, Holm within each family, every sample stated | build (rule PR8), 2026-12-02 | HC1 and iid trend SEs overstated precision (B8, R4, R5) | Several v2.x verdicts are weaker |
| D43 | **New benchmarks**: a census asset index 2001/2012/2024 (pooled principal component, Tucker congruence ≥ 0.95, the pre-registered bar) and the SDSN *Atlas ODS 2026* (non-satellite indicators only, joined on `geo_id`) | owner, 2026-12-02 | Electricity access saturates; assets and poverty vary where light does | The Atlas stores values at nominal years; each is matched to its reference years. "Non-satellite indicators only" holds for the 67 benchmarks; the composite IDS, reported beside them, combines all 81 Atlas indicators, satellite-based ones included (D45) |
| D44 | **Anomaly tags after the threshold**: `dark/zero` keeps its meaning per measure (no light at all for `ntl_pw_mean` and per-person light, no pixel above 0.4 nW for the lit mean and lit share); `low-signal` counts pixels above 0.4 nW | build, 2026-12-02, after the v3.0 run (not pre-registered; AUDIT §6.2 deviation log) | Through v2.1 "no lit pixel" and "no light" were the same unit-years; D29 split them, and the tag had silently changed meaning. Pixels below the floor are not signal (L12) | `dark/zero` tags 784 → 402 flags; `low-signal` units 36 → 171 (1992–2024); with D41, the shortlist falls from 99 to 35 units |
| D45 | **The Atlas validation** (amendment 5): every Atlas indicator that measures the municipality (38 census, 29 administrative), expected signs fixed beforehand for 38, light averaged over each indicator's reference years, tested in 2012, in 2024 and for the change, province-clustered p, Holm over the 67 in each comparison; the IDS reported beside them | owner, 2026-12-02 | The owner asked for the validation against the Atlas in 2012, in 2024 and for the change between them | Levels validate in both years, changes barely do (VAL-20); 14 indicators excluded as satellite-based, modelled or of undocumented method (`inputs/sdsn_atlas/README.md`) |
| D46 | **Partial correlations tested with province-clustered errors** (the slope of one standardised residual on the other), in the notebook and the claims register alike | build, 2026-12-02 (v3.0 cold read, CR2) | The iid t-test ignored the spatial clustering that A4 measures (Moran's I 0.26–0.45) | VIIRS-era growth tests weaker: against Δ assets and Δ NBI only light per person clears Holm (VAL-07); the level tests stay below Holm p 0.001 (VAL-04) |
| D47 | **`month_rse` only where it is a precision**: 2012–2024, and blank where the unit has no light | build, 2026-12-02 (v3.0 cold read, CR7) | 90 reconstructed unit-years have twelve identical monthly values (gap-filled copies), which gave a spurious 0; 60 values sat on unit-years whose annual total is zero | 6,943 blanks, 4,376 values (DIAG-01, DIAG-02) |
