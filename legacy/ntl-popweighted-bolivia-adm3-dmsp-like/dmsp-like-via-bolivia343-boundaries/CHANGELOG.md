# Changelog: Bolivia 343 DMSP-like population-weighted nighttime-light panel

Versions follow `MAJOR.MINOR`. A MAJOR version changes the value or the meaning of a delivered variable; a
MINOR version only adds or documents (`../AGENTS.md` §4 has the release protocol). Each entry says what
changed, why, and how to recover the previous value where that is possible. The audit behind version 1.0 is
in `../AUDIT.md`.

---

## 1.0 — 2026-12-03 (first release)

**What it is.** A strongly balanced annual panel of population-weighted nighttime lights for Bolivia's 343
municipalities / TIOCs, 1992–2024 (11,319 unit-years, 65 variables), built from the harmonized DMSP-like
series of Chiovelli, Michalopoulos, Papaioannou and Regan (2026): the `bloomtopcode_fix` file of their Zenodo
release *Harmonized Nighttime Lights, 1992–2025* (doi:10.5281/zenodo.20558766), uploaded unchanged to Earth
Engine as `dmsp_like_econ`.

**How it relates to the VIIRS-like panel.** It is a twin of the VIIRS-like panel, version 3.1 (`gee`
repository, `exports/ntl-popweighted-bolivia-adm3-viirs-like/`). It uses the same units, boundaries, population
weight, Earth Engine rules, benchmarks and Stata variable names; only the light source differs (DECISIONS D05,
D14). Its unit fields, population and areas are identical to the VIIRS-like panel's (`../AUDIT.md` §2).

**What is new against the VIIRS-like schema:**
- values in digital numbers (DN), not radiance (D22);
- `era` = 1 DMSP (1992–2013), 2 VIIRS-derived (2014–2024); no partial-year indicators (D24);
- a strict lit set at DN > 9, chosen by the pre-registered test PT1: `n_px_lit_t`, `n_px_lit_t_w`,
  `ntl_sum_lit_t`, `ntl_mean_lit_t`, `lit_share_t` and their pure logs (D06, D27);
- the light above DN 63, which exists only through the source's top-coding correction: `n_px_gt63`,
  `ntl_sum_gt63` (D07);
- `vnl_phase`, for the January 2017 step of the series' VIIRS input, shipped by the pre-registered test VT-F
  (D30);
- `fire_share`, an upper bound of fire-touched light, 2014–2024 (D32).

**Dropped from the VIIRS-like schema** (no counterpart in this source): the VIIRS-phase and partial-year
indicators, the monthly-precision diagnostics and the fire-excess share (D24).

**The audit was pre-registered** (`../AUDIT.md` §1). Every test was written down with its decision rule
before it ran; one amendment, from an independent design review, came before any test statistic existed; the
rules were frozen in `gee` commit `87a6573`. The results (AUDIT §3):
- **PT1:** no lit threshold resolves the 2013→2014 switch; DN > 9 was chosen by the fallback rule;
- **PT2:** the pre-registered gate on total light did not fire, so no bridge was tested; the national total is
  continuous, but unit totals shift by brightness (D28, D41);
- **PT3:** no 2009 or 2010 artifact qualified, so no fix was tested;
- **PT4:** fires are "not excluded"; `fire_share` ships and no value changes;
- **PT5:** non-residential light is material; aggregates are reported on both totals;
- **VT-F:** the January 2017 step is found; `vnl_phase` ships.

No adjustment of the authors' values ships: every main column carries the source's values.

**Corrections before release.** The claims register and an independent cold read found the validation code
departing from the frozen rules, and each fix is in the deviation log (`../AUDIT.md` §1.8):
- Holm now runs within each pre-registered family, with the frozen benchmark lists (D38, D39);
- the pre-registered fixed-sample and lit-indicator tests that had not run now run (D40);
- PT2's report gains its tercile medians, a sensitivity and clarification c4 (D41).

One verdict changed: light per person with the change in unmet basic needs over 2014→2024 clears Holm.

**Exports.** The panel CSV (task `QEVQMUCEVCIDQOZXGM4FV7MC`, 16 min, 59,853.88 EECU-seconds) and four
diagnostic tables, each approved by the owner (REPLICATION §6.1).

**Validation** (`../bolivia343_dmsplike_validation.ipynb`, METHODS §5): levels are credible wherever the
series sees light; unit growth is weakly validated within each era; growth across the switch, and over
1992–2024, is not validated.

**Checks:** every Earth Engine MUST print; every Stata assertion; 86 of 86 cross-checks; the claims register
(`CLAIMS.md`).
