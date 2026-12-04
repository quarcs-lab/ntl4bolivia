# Quality statement and limitations register: Bolivia 343 DMSP-like nighttime lights

**Dataset version 1.0 (2026-12-03).** This document states, in one place:
- how good the data are;
- what they can and cannot be used for;
- every known limitation, with its evidence and its status.

It is written for external reviewers and for whoever audits the next version, human or AI.

**Bracketed references are evidence:**
- `[AUDIT §3]` and the like point to `../AUDIT.md`: §1 the pre-registered rules, §2 the construction
  checks, §3 the results of the pre-registered tests, §4 the findings;
- `[VAL A1]` points to a section of the validation notebook, `../bolivia343_dmsplike_validation.ipynb`;
- `[ANOM §1b]` points to a section of the anomaly notebook, `../bolivia343_dmsplike_space_time_anomalies.ipynb`;
- `[D27]` is a decision in `DECISIONS.md`.

Every number in the documents that the claims register lists (`CLAIMS.md`), this one included, is
recomputed from the shipped files by `../verify_bolivia343_dmsplike_claims.py`, or recorded with the Earth
Engine run that measured it. The paper-ready version of §1 and §2 is `METHODS.md` §5–§7.

---

## 1. Fitness for use

| use | verdict | evidence |
|---|---|---|
| Cross-sectional **levels**, both eras | **credible where the series sees light** | R² 0.42–0.53 against census population on all lit units, and 0.62–0.77 after 1992 on the 96 units lit in every census year [VAL A1]; net of size, partial r 0.41–0.51 with electricity, 0.52–0.67 with assets, −0.48 to −0.42 with multidimensional poverty and −0.65 to −0.48 with unmet basic needs, all 20 pre-registered tests clearing Holm, also on the 160 units lit in 2001, 2012 and 2024 [VAL A2]; the SDSN Atlas: 35 (2012) and 37 (2024) of 38 signed indicators with the expected sign for the PW mean, 19 and 25 of them significant [VAL C1] |
| Unit-level **growth**, 1992–2013 (DMSP) | **weakly validated** | 1992→2001: the PW mean with the change in electricity access, partial r 0.29 (Holm p 0.007); 2001→2012: nothing clears Holm [VAL B1]; Prais–Winsten trends significant for 85 % of the units lit every year; 95–98 % of those units have a positive slope [VAL B3] |
| Unit-level growth, 2014–2024 (VIIRS-derived) | **precise, weakly validated**: use fitted trends with a `vnl_phase` step | endpoints: light per person with the change in assets, 0.23 (Holm p 0.018), and with unmet basic needs, −0.24 (Holm p 0.039), in the pre-registered family; fitted trends: nothing clears Holm [VAL B1, B1b]; metered electricity use: levels yes, changes no [VAL A3]; 81–86 % of trends significant, 96–97 % of the units with a positive slope [VAL B3]; the January 2017 step [AUDIT §3 VT-F] |
| Anything that spans **2013 → 2014** | **not validated** | the national total is continuous, but unit totals shift by brightness (bridgeable units: dimmest tercile +0.418, brightest −0.100), and the pre-registered gate held only because one placebo pair widens its interval; the lit area grows 0.236 log points [AUDIT §3]; across the switch nothing clears Holm [VAL B1]; the Atlas's changes 2012→2024: 1 of 38 significant [VAL C1] |
| The long run, 1992 → 2024 | **not validated** | partial r with the census changes in population and electricity at most 0.20, none significant [VAL D1] |
| 2009 and 2010 | **no artifact by the pre-registered tests** | every PT3 statistic inside its interval [AUDIT §3]; but 2009 carries no top-coding correction [AUDIT §4] |
| Department-level growth | **not testable** with nine departments | DMSP-era GDP elasticity 0.33, wild-bootstrap p 0.032 (0.25, p 0.044 on residential light); VIIRS-derived era p ≥ 0.58 [VAL B2] |
| Per-person levels with WorldPop (`ntl_pc`, `ntl_pc_wp`) | **not credible unit by unit** | WorldPop 2024 / census population 0.51–1.89 across units (5th–95th percentile); departments −46.7 % to +47.4 % (L13) |
| Per-person levels with the census (`ntl_pc_census`) | **credible, and preferred** | net of urbanization, partial r −0.43 to −0.32 with poverty and 0.40–0.46 with assets [VAL E1] |
| Light growth as a **population-growth** proxy | **no** | the endpoint change in light does not track the census change in population in any window (\|r\| ≤ 0.20, none significant) [VAL B1, D1]; the one significant fitted-trend association, −0.28 with light per person, is mechanical: population is its denominator [VAL B1b] |

---

## 2. Quality dimensions

### 2.1 Completeness

- 343 units × 33 years = 11,319 rows, strongly balanced, no duplicate keys [AUDIT §2].
- No unit-year is unobserved: `n_px_valid` ≥ 29 everywhere.
- **Missing by definition, and only there:**
  - `ntl_mean_lit` in the 4,891 unit-years where no pixel with DN > 0 touches the unit, and
    `ntl_mean_lit_t` in the 8,794 where no pixel with DN > 9 does;
  - pure logs where the measure is 0: 4,876 unit-years for `ntl_sum`, 4,962 for `ntl_pw_mean`;
  - `pop_wp`, `ntl_pw_mean_tv` and `ntl_pc_wp` before 2015 (WorldPop's series starts in 2015);
  - `fire_share` before 2014; `gaia_imperv_px` after 2018;
  - `nonres_share` and `fire_share` where the unit has no light on the light grid. Fifteen of those
    unit-years still carry a sliver of light on the sub-grid, so `ntl_sum_res` is missing there (L15).
- **Zeros are honest:** 4,876 unit-years (43 %) carry no light at all, 3,828 of them in the DMSP years
  (L01). A zero means "observed and dark".

### 2.2 Internal consistency

Three independent layers assert the structure, so a broken invariant stops a build instead of shipping:

| layer | what it asserts | where |
|---|---|---|
| Earth Engine MUST prints | integer DN in every composite; no negative value; one grid for all 33 images; 33 composites 1992→2024; unique keys; non-null fields; the native-grid weight total; the time-varying weight equals the fixed one in 2024; the strict-threshold minimum | `../ntl-popweighted-bolivia-adm3-dmsp-like.js`, every Run [AUDIT §2] |
| Stata build | row counts, constancy within units, the mean identities, the nesting of the light sums (D25), the census, diagnostic and anomaly merges, `datasignature`, format 118 | `../build_bolivia343_dmsplike_panel_dta.do` |
| Python cross-check | re-derives the 65 variables from the source CSVs: **86 of 86 checks pass** | `../check_bolivia343_dmsplike_panel_dta.py` |

### 2.3 Construction accuracy

- **The audit was pre-registered** [AUDIT §1]. Every test was written down with its decision rule before it
  ran. One amendment, from an independent design review, came before any test statistic existed, and the
  rules were frozen in `gee` commit `87a6573`. Every departure from the frozen rules is in the deviation log
  [AUDIT §1.8]; one changed a verdict: applying the frozen benchmark lists, unmet basic needs clears Holm in
  the VIIRS-derived era [VAL B1].
- **Regression gates against the VIIRS-like v3.1 panel** [AUDIT §2]:
  - the unit fields, `Population`, `Area_km2` and `AreaEA_km2` are identical, and `PWObsShare` agrees to
    4.4e-16: same weight, same grid, same units;
  - the national total summed on the 93 m sub-grid is within 0.020–0.026 % of the light-grid sum in every
    year;
  - two independent exports of the light-grid sums (this audit's table H and the VIIRS-like audit's
    diagnostic D6) agree to 2.2e-16 in every unit-year.
- **What was tested and left unchanged, by rule:** the switch (no bridge), 2009–2010 (no fix), fires (no
  value change) [AUDIT §3].

### 2.4 External validity: the benchmarks

All benchmarks are independent of the satellite data: census population, household electricity and a
household asset index; SDSN Bolivia's municipal Atlas, every indicator that measures the municipality (38
from the censuses, 29 from administrative records, including metered residential electricity); and
department GDP [D10]. The Atlas's composite index (IDS) is reported beside them, not among them, because
some of its inputs are satellite-based. The results are in §1. Three consequences:
- **Levels are good, growth rates are weakly validated.** Light tracks how big, how electrified and how
  well-off a municipality is, also net of size, in 2012 (a DMSP year) and in 2024 (a VIIRS-derived year)
  alike [VAL C1]. Unit growth carries a little signal within each era and none across the switch [VAL B1].
- **The dark units are the first limit.** Half the DMSP-era unit-years carry no light (L01), so every log
  statistic rests on the lit subset; `n` is stated with each.
- **Department GDP has no power** with nine departments [VAL B2].

### 2.5 Temporal comparability

- **The 2013 → 2014 switch is a change of instrument and of composition** [AUDIT §4, ANOM §1b].
  - Nationally, total light moves +0.002 log points, while the lit share grows 0.236 and the mean lit DN
    falls 0.233.
  - Unit totals shift by brightness: among the 185 bridgeable units (lit in all four anchor years 2012–2015 in
    both this series and the yardstick) the median change into 2014 is +0.418 in the dimmest tercile and
    −0.100 in the brightest [AUDIT §3].
  - The pre-registered detection gate on total light did not fire, so no bridge was tested [D28]. Its
    interval for that gap is wide because of one placebo pair (2005→2006); without it the gap would lie
    outside (a sensitivity, not pre-registered).
  - The lit measures are not comparable across the switch, at DN > 0 or at DN > 9 [D27].
- **2009** carries no top-coding correction: no pixel in Bolivia exceeds DN 54 that year, so the light
  above DN 63 is zero, against 14.0 % of national light in 2008 and 17.9 % in 2010 (L04).
- **The January 2017 step** of the series' VIIRS input reaches dim units [D30, L06].
- **Inside the DMSP era**, the national composition shifts into 2004 and 1993 are larger than the switch
  [ANOM §1b], and one-year noise is two to three times that of the VIIRS-derived era [ANOM §6] (L05).

### 2.6 Spatial accuracy

- **Border pixels.** Light is summed on WorldPop's 93 m sub-grid, so a border pixel's light goes to the
  side where its cells lie (inherited, VIIRS-like D36). In 162 unit-years less than one pixel-equivalent of
  lit land lies inside a lit unit (L14).
- **Pixel size.** A 30-arc-second pixel is about 922 m north–south and 855–915 m east–west in Bolivia; the
  mean area of a unit's lit pixels ranges from 0.790 km² (south) to 0.843 km² (north) across unit-years, so
  `ntl_sum` tilts levels by 6.7 % across latitude (L12). `ntl_sum_area` removes the tilt.
- **Blooming** is removed by the source (Cao et al. 2019's method, a 7 × 7 window). The correction raises
  the share of unlit pixels, which is part of why so many units are dark (L01).
- **Boundaries.** One 2025 boundary set and the 2024 unit list for all years (L17).

### 2.7 Provenance and reproducibility

- **Earth Engine files.** The panel CSV was exported on 2026-12-03 by the script whose comment-stripped
  code has SHA-256 `106de98cd530daa7157040af646150f1ca4981ad6fddf0e9291182fa033ae229` [AUDIT §2]
  (`REPLICATION.md` §6).
- **Downstream rebuild.** Every file downstream of Earth Engine is rebuilt from scratch by
  `../tools/replicate_downstream.sh` (`REPLICATION.md` §5).
- **Checksums.** Every shipped file has a SHA-256 in `SHA256SUMS`.

---

## 3. Limitations register

**Status codes:**
- **documented:** known, quantified where possible, not changed by decision;
- **mitigated:** a variable or rule removes most of it;
- **open:** not yet settled.

| id | limitation | affects | size, direction | evidence | what users should do | status |
|---|---|---|---|---|---|---|
| L01 | **Dark units in the DMSP years.** The blooming correction removes dim light, and DMSP's detection is coarse, so many rural units read zero | every log statistic; any cross-section before 2014 | 247 of 343 units dark in 1992, 55 in 2024; 50.7 % of DMSP-era unit-years and 27.8 % of VIIRS-derived ones carry no light | VAL A1, ANOM §10 | read `n` with every log statistic; use the lit indicator or the ε-logs for dark units; never treat a zero as missing | documented |
| L02 | **The 2013→2014 switch is a composition break.** Two candidate mechanisms, neither settled (§4, question 1): the model lights up dim pixels that DMSP left dark, and the series' VIIRS input changes configuration between the 2013 training year (`vcmcfg`) and 2014 on (`vcmslcfg`) | `lit_share`, `n_px_lit*`, `ntl_mean_lit` and their strict twins across 2013→2014; unit totals; any change that crosses it | national lit share +0.236 log points, mean lit DN −0.233, national total light +0.002; but unit totals shift by brightness (bridgeable units: dimmest tercile +0.418, brightest −0.100); nothing validates across the switch | AUDIT §3–§4, ANOM §1b, VAL B1, C1 | within-era windows, or era × unit effects; never compare the lit measures across the switch | documented (D28) |
| L03 | **The strict threshold does not resolve the switch.** T = 9 is PT1's fallback: no T in 1–10 passed all three conditions (the national lit-area change inside its interval; the same in all but two evaluated departments; the national number of lit units inside its interval), so the fallback took the T with the smallest standardised national change (\|z\| = 0.04) | the `*_t` columns | at T = 9 the number of strictly lit units falls by 14 at the switch, outside its interval [−8.2, 14.0] | AUDIT §3 PT1 | use the strict columns as a robustness check, not as a fix | documented (D27) |
| L04 | **2009 carries no top-coding correction in Bolivia.** The correction replaces pixels with DN ≥ 55; in 2009 no pixel exceeds 54 | `ntl_sum_gt63`, `n_px_gt63`, and any measure driven by bright cores, in 2009 | light above DN 63: 0 in 2009, against 14.0 % of national light in 2008 and 17.9 % in 2010 | AUDIT §2, §4; VAL F2 | do not read the light above 63 in 2009; PT3 found no artifact in totals, so keep the year | documented (D29) |
| L05 | **The DMSP years are noisy, with composition shifts of their own** | DMSP-era growth, above all endpoint differences | one-year noise of the PW mean 0.205 in the DMSP years against 0.079 in the VIIRS-derived years; national composition shifts into 2004 (lit share +0.378) and 1993 (+0.643) are larger than the switch | ANOM §1b, §6 | use trends over long windows; check results against the 1993 and 2004 shifts | documented |
| L06 | **A step in January 2017 inside the VIIRS-derived era**, upstream of this panel: the series' VIIRS input (EOG's VNL v2) steps for dim units | VIIRS-derived growth of dim units; anything spanning 2016→2017 | dimmest fifth (40 units), median Δln into 2017: PW mean 0.242, outside [−0.093, 0.136]; lit share 0.387, outside [−0.145, 0.236] | AUDIT §3 VT-F | control for `vnl_phase`; never compare the lit measures across 2016→2017 | mitigated (D30) |
| L07 | **Non-residential light**: gas fields, flares, mines, industry, transport, and glow spilling onto empty pixels | every light total; national and department aggregates | 6.0 % (1995) to 12.8 % (2024) of national light on pixels without GHS-POP residents, above 10 % in 9 of 33 years. It rises within each era, 6.9 % → 7.5 % over 1992–2013 (+0.62 points) and 9.1 % → 12.8 % over 2014–2024 (+3.71), and steps up at the switch (+1.54) and into 2017 (+0.75), so compare it within eras. Potosí's share of national light 5.9 % in 2024, 4.4 % of residential light | AUDIT §3 PT5, VAL D3 | report aggregates on both `ntl_sum` and `ntl_sum_res`; `flag_light_pc10` marks the per-person outliers (25 unit-years in 5 units) | mitigated (D31) |
| L08 | **`fire_share` is an upper bound.** The series' VIIRS input already removes fires, and a pixel that saw one fire also carries its town's light | 2014–2024 light totals of fire-prone units | 9.3 % (2017) to 17.2 % (2022) of national light lies in fire-touched pixels; removing it moves a year's rank correlation by up to 0.025 and 31.4 % of 194 unit trends by more than one SE | AUDIT §3 PT4 | use `fire_share` to screen units, never to correct them | documented (D32) |
| L09 | **DN is not radiance.** The values are DMSP-like digital numbers: a relative brightness scale with no physical unit | every level | — | D22 | compare units and years, not physical quantities; do not mix with radiance products | documented |
| L10 | **Values above 63 are model-based.** Raw DMSP saturates at 63; top-coded pixels (DN ≥ 55) are replaced by draws from a truncated Pareto distribution (α 1.5, L 55, H 2,000), assigned by the pixel's rank in the nearest year's radiance-calibrated DMSP | the bright cores: `ntl_sum_gt63`, and every total and mean of the largest towns | light above DN 63 is 1.2–37.9 % of national light in the DMSP years other than 2009, and 40.1–46.4 % in the VIIRS-derived years | VAL F2; METHODS §2.1 | read city levels as modelled; the `gt63` columns show how much of a unit's light is modelled | documented |
| L11 | **2024 lies beyond the span the source paper describes.** The paper builds and validates 1992–2023; the Zenodo release extends to 2025 with the same model | 2024 | untested | METHODS §2.1 | treat 2024 like the other VIIRS-derived years, with this caveat | documented |
| L12 | **Pixel-area tilt of `ntl_sum`** on the 30-arc-second grid | `ntl_sum` levels across latitude | mean lit-pixel area 0.790 km² (south) to 0.843 km² (north) across unit-years, a 6.7 % tilt; ranks barely move (Spearman ≥ 0.99995 in every year) | §2.6 | `ntl_sum_area` for level comparisons | mitigated |
| L13 | **The weight's caveats, inherited from the VIIRS-like panel:** a fixed 2024 weight; WorldPop disagrees with the census unit by unit; WorldPop R2025A uses night lights among its covariates | `ntl_pw_mean`, `pop_2024`, `pop_wp`, `ntl_pc`, `ntl_pc_wp` | WorldPop 2024 / census 0.51–1.89 across units (5th–95th percentile); nationally +8.1 % against the census interpolated to 1 July 2024 (+8.5 % against the 23 March 2024 count); departments −46.7 % (Pando) to +47.4 % (Potosí) | §1; the VIIRS-like QUALITY L04–L06 | read `ntl_pw_mean` as a fixed-weight index; `ntl_pw_mean_tv` (2015–2024) shows reallocation; use `pop_census` for per-person levels | mitigated |
| L14 | **Small units and border pixels** | units under ~100 km², `ntl_mean_lit`, endpoint growth | 162 unit-years with less than one pixel-equivalent of lit land inside a lit unit; 86 unit-years with light but a zero weighted mean (light only on unpopulated cells) | §2.6 | drop sliver unit-years; use trends | documented |
| L15 | **Sub-grid slivers and missing shares.** On the 93 m sub-grid a unit can catch a sliver of a light pixel that Earth Engine gives no weight in the unit on the light grid | `n_px_lit` vs `n_px_lit_w`; `ntl_sum_res` | 15 unit-years with `n_px_lit = 0` but `n_px_lit_w > 0` (at most 0.038 pixel-equivalents); 6 such for the strict set; `ntl_sum_res` missing in the same 15, because `nonres_share` is measured on the light grid | AUDIT §2 | treat these unit-years as dark | documented |
| L16 | **Two Earth Engine reductions of the same pixels differ in the last digits** | `ntl_sum_lit_t` vs `ntl_sum` | up to 4.2e-9 relative, 10 unit-years in Colcapirhua | AUDIT §2 | none: below any analysis precision | documented (D25) |
| L17 | **Boundary vintage**: the 2024 units for every year | all years before 2024 | units created after 1992 are carried back as territories | D04 | describe results as "today's territories" | documented |
| L18 | **Census harmonisation**, inherited from the shared benchmark files | `pop_census` 1992; electricity 1992 and 2001; the 2024 extrapolation | 1992 counts of split units rest on 2001 shares; four question wordings; 1 July 2024 lies 100 days after the census | METHODS §2.4 | treat 1992 values of split units and 1992/2001 electricity as approximate | documented |
| L19 | **Department GDP**: 9 departments; 2017–2024 preliminary; extraction | GDP validation | elasticity SEs 0.14 (1992–2013) and 0.24 (2014–2024); wild-bootstrap p 0.032–0.85 (all units) | VAL B2 | read as consistency checks, not estimates | documented |
| L20 | **Licenses of the sources.** Chiovelli et al.'s release is CC BY 4.0 on its Zenodo record (read 2026-12-03); WorldPop R2025A is CC BY 4.0; the SDSN boundaries and Atlas are CC BY 4.0 per the geo4bolivia data license, and SDSN's own page asks for a citation of the boundaries; GHS-POP is reusable with acknowledgement; INE's data are public | redistribution | — | `references.bib` | cite every source; keep the SDSN citation | documented |
| L21 | **Earth Engine assets live in the author's project.** `dmsp_like_econ` is shared "anyone can read" (verified in the sharing dialog 2026-08-08); the boundary asset's sharing was not verified | replication level R5 | — | `REPLICATION.md` §6 | follow the rebuild-the-assets route in `REPLICATION.md` §6 | open |
| L22 | **Anomaly flags are statistical leads**, calibrated on this panel and not ground-truthed | `anom_*`, `bolivia343_dmsplike_anomalies.csv` | 3,770 distinct flags (4,622 rows, one per flag and window); 723 candidate rows; 56 shortlisted units | ANOM §9 | verify any flag before treating it as an event | documented |
| L23 | **WorldPop R2025A is labelled an alpha release** and may be revised | `pop_2024`, `pop_wp*` | — | METHODS §2.2 | cite the release; re-run R5 if WorldPop revises it | documented |
| L24 | **Claims-register coverage.** The register covers the documentation; the live Earth Engine records (the TRY IT values in the pipeline README and script) are recorded, not recomputed | those records | — | `CLAIMS.md` | — | open: confirm the scope when the register is final |

---

## 4. Open questions for the next audit, in priority order

1. **The 2013→2014 switch (L02).** Locate it pixel by pixel: compare the 2013 and 2014 DN histograms of the
   lit pixels by brightness (the shipped table H gives the unit-level version). This decides between the two
   candidate mechanisms (the model lighting DMSP-dark pixels; the `vcmcfg` → `vcmslcfg` input change), and
   whether a pixel-level threshold, rather than a unit-level one, could separate the instrument change from
   real change.
2. **2009 (L04).** Ask whether the missing top-coding correction in 2009 is specific to Bolivia (no pixel
   ≥ 55) or global. A print-only probe of the asset's 2009 maximum over South America would settle it
   without an export.
3. **Glow or activity (L07).** Split the light on pixels without residents by distance to the nearest
   residential pixel. It decides how much of `nonres_share` is economic activity and how much is
   overglow.
4. **2024 (L11).** When the authors publish a paper or a release note on 2024–2025, check whether their
   validation extends to these years.
5. **Claims coverage (L24).** Bring the remaining live Earth Engine records under the register, where
   they can be recomputed from shipped files.

How to run each check without starting an unapproved export is in `../AGENTS.md` §5.
