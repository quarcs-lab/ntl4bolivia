/*******************************************************************************
  build_bolivia343_panel_dta.do                                    VERSION 3.1

  Builds the documented Stata long panel
      viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel.dta
  from the delivered Earth Engine CSV and the benchmark files, and writes its codebook as a text log
  and a PDF, plus a CSV twin of the .dta for R / Python users.

  WHAT THE PANEL IS
    Nighttime light for Bolivia's 343 municipalities / TIOCs (INE 2024 census list), one row per
    unit and year, 1992-2024: 343 x 33 = 11,319 rows, strongly balanced. Light measures (total,
    total above the lit threshold, area-weighted total, residential total, mean over lit land, and
    the population-weighted mean with a fixed 2024 weight and, for 2015-2024, a time-varying one),
    the pixel counts behind them, population (fixed 2024 weight; yearly census-based; yearly WorldPop
    2015-2024), two areas, light diagnostics (non-residential share, fire share, impervious surface,
    monthly precision), derived measures (shares, per person, two kinds of log, a VIIRS phase and an
    outlier flag) and per-unit-year anomaly-flag counts.

  INPUTS (all in viirs-like-via-bolivia343-boundaries/)
    ntl_popw_bolivia343_annual_panel.csv     - the panel exported by ntl-popweighted-bolivia-adm3-viirs-like.js
    bolivia343_population_annual_census.csv  - census population by year (build_bolivia343_benchmarks.py)
    pop_bolivia343_wpr2025a_2015_2024.csv    - WorldPop R2025A by year (ntl-popweighted-bolivia-adm3-viirs-like.js)
    bolivia343_light_diagnostics.csv         - light diagnostics by unit-year (tools/build_light_diagnostics.py)
    bolivia343_anomalies.csv                 - the flag inventory of bolivia343_space_time_anomalies.ipynb

  OUTPUTS (same folder)
    ntl_popw_bolivia343_annual_panel.dta           - Stata 14+ (.dta format 118), xtset, signed
    ntl_popw_bolivia343_annual_panel_full.csv      - every variable of the .dta, codes not labels
    ntl_popw_bolivia343_annual_panel_codebook.log  - describe / notes / chars / codebook (text)
    ntl_popw_bolivia343_annual_panel_codebook.pdf  - the same, from the SMCL log
    ntl_popw_bolivia343_annual_panel_variables.csv - one row per variable: type, label, units, source,
                                                     formula, CSV name, epsilon, notes (v2.1)

  HOW TO RUN
    In Stata 16 or later, with the working directory set to the folder that holds this do-file
    (exports/ntl-popweighted-bolivia-adm3-viirs-like/):
        do build_bolivia343_panel_dta.do
    Batch (macOS): /Applications/Stata/StataSE.app/Contents/MacOS/stata-se -b do build_bolivia343_panel_dta.do
    Every step asserts what it expects, so a changed input stops the build instead of shipping a
    silently different file. Built with Stata 19 SE; the .dta is format 118 (Stata 14 and later).
    A Python cross-check of the result: check_bolivia343_panel_dta.py (same folder).
    The rebuild order of the whole dataset is in README.md (section 13) and METHODS.md (section 8).

  HOW TO CITE THE PANEL
    Mendez, C. (2026). Population-weighted nighttime lights for Bolivia's 343 municipalities,
    1992-2024 [data set, version 3.1]. Nagoya University.
    ... and the sources it is built from (METHODS.md, references.bib).

  LICENSE
    The panel is released under CC BY 4.0. Users must also respect the terms of the source data.

  CHANGES: CHANGELOG.md in the data folder. Version 3.1 (2026-12-03) corrects documentation only: it
  cites the audit's DMSP-like reference series. Version 3.0 CHANGED VALUES (the v3.0 audit, AUDIT.md
  section 6): "lit" now means radiance > 0.4 nW/cm2/sr; light sums are taken on WorldPop's 93 m
  sub-grid; the weighted mean and pop_2024 use WorldPop's native grid; Uru Chipaya's unit type follows
  INE's list. The version 2.1 files are kept in archive/v2.1/ of the data package.

  Author: Carlos Mendez (Nagoya University), 2026
*******************************************************************************/

version 16
clear all
set more off
set varabbrev off          // a mistyped variable name must be an error, never a silent match

* ------------------------------------------------------------------------------
* 0. Paths and constants
* ------------------------------------------------------------------------------
local data      "viirs-like-via-bolivia343-boundaries"
local csv       "`data'/ntl_popw_bolivia343_annual_panel.csv"
local popcen    "`data'/bolivia343_population_annual_census.csv"
local popwp     "`data'/pop_bolivia343_wpr2025a_2015_2024.csv"
local anomcsv   "`data'/bolivia343_anomalies.csv"
local diagcsv   "`data'/bolivia343_light_diagnostics.csv"
local out       "`data'/ntl_popw_bolivia343_annual_panel"
local version   "3.1 (2026-12-03)"
local N_UNITS   343
local N_YEARS   33
local N_VARS    60
local LIT_T     0.4                  // the lit threshold, nW/cm2/sr (LIT_THRESHOLD in the EE script)
local POP_TOTAL 12326588.92          // measured national total of the fixed weight, native grid (v3.0)
* Measured on the delivered v3.0 panel (AUDIT.md section 6.4); a rebuilt input that differs stops here.
local N_NOLIT        2394            // unit-years with no pixel above LIT_T: ntl_mean_lit is blank
local N_DARK         388             // unit-years with no positive light at all: ntl_sum = 0
local MAX_W_OVER     0.1             // tolerance; the largest excess of a sub-grid weighted count over its
                                     // whole-pixel count is 0.080 (Pocoata 2020), from the sub-grid's edge rounding
local N_SLIVER0      1               // unit-years with a lit sliver on the sub-grid but n_px_lit = 0 (Pasorapa 1997)
local MISS_SHARE_LIT 2               // unit-years with ntl_sum > 0 but no light on the light grid

capture confirm file "`csv'"
if _rc {
    display as error "Run this do-file from exports/ntl-popweighted-bolivia-adm3-viirs-like/ (cannot find `csv')."
    exit 601
}
confirm file "`popcen'"
confirm file "`popwp'"
confirm file "`anomcsv'"
confirm file "`diagcsv'"

* ==============================================================================
* 1. Import the delivered panel
* ==============================================================================
* geo_id (col 1), ine_mun_id (col 2) and date (col 8) are read as STRINGS: ine_mun_id is a 6-digit
* code with a leading zero ('011002') that a numeric import would destroy. asdouble keeps the
* radiance sums at full precision; case(preserve) keeps the CSV names for the rename map below.
* stringcols() is POSITIONAL, so the next lines assert the exact column order by NAME (v3.0): a
* column added or moved upstream stops the build here instead of reading a number as text.
import delimited using "`csv'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2 8) asdouble clear

assert _N == `N_UNITS' * `N_YEARS'
quietly describe, varlist
assert "`r(varlist)'" == "geo_id ine_mun_id name name_ascii dept unit_type year date Sum_NTL Mean_NTL PWMean_NTL N_Lit N_Valid PWObsShare Population Area_km2 AreaEA_km2 SumArea_NTL N_LitW N_ValidW SumLit_NTL PWMeanTV_NTL"
confirm string variable geo_id ine_mun_id name name_ascii dept unit_type date
confirm numeric variable year Sum_NTL Mean_NTL PWMean_NTL N_Lit N_Valid PWObsShare Population ///
    Area_km2 AreaEA_km2 SumArea_NTL N_LitW N_ValidW SumLit_NTL PWMeanTV_NTL

* `date' is the year again, as a sortable 'YYYY' string. Prove it, then drop it.
assert date == string(year)
drop date

* ==============================================================================
* 2. Rename to descriptive names; record each CSV name as a characteristic
* ==============================================================================
* The boundary GeoJSON / Shapefile keep the CSV names (Population, Area_km2, AreaEA_km2) and the
* key geo_id, which is NOT renamed, so the geometry always merges on geo_id.
local renames  name:mun_name name_ascii:mun_name_ascii Sum_NTL:ntl_sum Mean_NTL:ntl_mean_lit  ///
               PWMean_NTL:ntl_pw_mean N_Lit:n_px_lit N_Valid:n_px_valid PWObsShare:pw_obs_share ///
               Population:pop_2024 Area_km2:area_geod_km2 AreaEA_km2:area_ea_km2                 ///
               SumArea_NTL:ntl_sum_area N_LitW:n_px_lit_w N_ValidW:n_px_valid_w                  ///
               SumLit_NTL:ntl_sum_lit PWMeanTV_NTL:ntl_pw_mean_tv
foreach pair of local renames {
    gettoken old new : pair, parse(":")
    local new = substr("`new'", 2, .)
    rename `old' `new'
    char `new'[csv_name] `old'
}
foreach v in geo_id ine_mun_id dept unit_type year {
    char `v'[csv_name] `v'
}

* ==============================================================================
* 3. Identifiers: numeric panel id, department and unit-type codes
* ==============================================================================
assert ustrregexm(ine_mun_id, "^[0-9]{6}$")
assert ustrregexm(geo_id, "^BO-[0-9]{2}-[0-9]{2}-[0-9]{2}$")

* mun_id: the INE code as a number. %06.0f displays it with its leading zero (11002 -> 011002).
generate long mun_id = real(ine_mun_id)
assert !missing(mun_id)
format mun_id %06.0f

* dept_code: INE department code = the first two digits of ine_mun_id (IDEP+IPROV+IMUN).
* (geo_id numbers departments in SDSN's own order, which is NOT the INE order.)
generate byte dept_code = real(substr(ine_mun_id, 1, 2))
label define dept_lbl 1 "Chuquisaca" 2 "La Paz" 3 "Cochabamba" 4 "Oruro" 5 "Potosí" ///
                      6 "Tarija" 7 "Santa Cruz" 8 "Beni" 9 "Pando"
label values dept_code dept_lbl
decode dept_code, generate(_dept_chk)
assert _dept_chk == dept                       // the INE prefix and the department name agree everywhere
drop _dept_chk

* unit_type_code: the source's three unit types (QA_REPORT of data-quarcs/bolivia343), with ONE
* correction made in the Earth Engine script (v3.0, QUALITY.md L24): Uru Chipaya (040903), which INE
* lists among its eight TIOC-type units but whose name carries no label, is an indigenous autonomy.
generate byte unit_type_code = .
replace unit_type_code = 1 if unit_type == "municipality"
replace unit_type_code = 2 if unit_type == "indigenous_autonomy"
replace unit_type_code = 3 if unit_type == "tioc"
assert !missing(unit_type_code)
assert unit_type == "indigenous_autonomy" if ine_mun_id == "040903"
label define unit_type_lbl 1 "Municipality" 2 "Indigenous autonomy (AIOC) on a municipality" ///
                           3 "TIOC (indigenous territory)"
label values unit_type_code unit_type_lbl
preserve
    bysort ine_mun_id: keep if _n == 1
    quietly count if unit_type_code == 1
    assert r(N) == 335
    quietly count if unit_type_code == 2
    assert r(N) == 5
    quietly count if unit_type_code == 3
    assert r(N) == 3
restore

* Panel structure: 343 units x 33 years, each unit-year exactly once, keys mutually consistent.
isid mun_id year
isid geo_id year
bysort mun_id (year): assert _N == `N_YEARS'
bysort mun_id (year): assert geo_id == geo_id[1] & mun_name == mun_name[1] & dept == dept[1]
bysort geo_id (year): assert mun_id == mun_id[1]
quietly levelsof year
assert r(r) == `N_YEARS'
summarize year, meanonly
assert r(min) == 1992 & r(max) == 2024

* ==============================================================================
* 4. Light-source era and partial years (Cheng et al. 2026, Sect. 3.4; AUDIT.md P2, P2b)
* ==============================================================================
generate byte era = cond(year <= 2011, 1, 2)
label define era_lbl 1 "Reconstructed 1992-2011 (NightNet from DMSP)" ///
                     2 "VIIRS 2012-2024 (EOG monthly composites)"
label values era era_lbl

label define yesno_lbl 0 "No" 1 "Yes"
generate byte viirs_partial_yr = (year == 2012)
label values viirs_partial_yr yesno_lbl
* v2.0: 1992 is ALSO an April-December mean (the reconstruction's monthly DMSP inputs start in
* April 1992). partial_year marks both.
generate byte partial_year = inlist(year, 1992, 2012)
label values partial_year yesno_lbl

* v3.0 (AUDIT.md section 6, finding R2): inside the VIIRS era the dim units step up in January 2017,
* in EOG's own annual product as well, so the step is upstream of this panel. Nothing is adjusted;
* viirs_phase lets a user control for it, or drop one phase.
generate byte viirs_phase = cond(year <= 2011, 0, cond(year <= 2016, 1, 2))
label define viirs_phase_lbl 0 "Reconstructed era (no VIIRS input)" 1 "VIIRS 2012-2016" ///
                             2 "VIIRS 2017-2024 (after the January 2017 step)"
label values viirs_phase viirs_phase_lbl

* ==============================================================================
* 5. Checks on the delivered measures
* ==============================================================================
* Constants must be constant within a unit; the weight total must be the measured one.
foreach v in pop_2024 area_geod_km2 area_ea_km2 n_px_valid {
    bysort mun_id (year): assert `v' == `v'[1]
}
* The coverage-weighted count is a floating sum recomputed every year: constant up to rounding.
bysort mun_id (year): assert reldif(n_px_valid_w, n_px_valid_w[1]) < 1e-12
preserve
    bysort mun_id: keep if _n == 1
    quietly summarize pop_2024
    assert abs(r(sum) - `POP_TOTAL') < 0.01
restore

* Blanks: ntl_mean_lit, exactly where no pixel was lit (a mean over zero lit pixels is undefined),
* and ntl_pw_mean_tv outside 2015-2024 (no WorldPop raster). Every other measure is complete; every
* unit was fully observed.
assert missing(ntl_mean_lit) == (n_px_lit == 0)
quietly count if missing(ntl_mean_lit)
assert r(N) == `N_NOLIT'
assert missing(ntl_pw_mean_tv) == !inrange(year, 2015, 2024)
foreach v in ntl_sum ntl_sum_area ntl_sum_lit ntl_pw_mean n_px_lit n_px_valid n_px_lit_w n_px_valid_w ///
             pw_obs_share pop_2024 area_geod_km2 area_ea_km2 {
    assert !missing(`v')
}
assert n_px_valid > 0 & n_px_valid_w > 0
assert abs(pw_obs_share - 1) < 1e-12
assert ntl_sum >= 0 & ntl_sum_area >= 0 & ntl_sum_lit >= 0 & ntl_pw_mean >= 0 & n_px_lit <= n_px_valid
* The light above the threshold is part of all positive light.
assert ntl_sum_lit <= ntl_sum * (1 + 1e-12) + 1e-12
* The coverage-weighted counts (v3.0: on the 93 m sub-grid) are positive exactly when the whole-pixel
* counts (on the light grid) are, and exceed them by at most the sub-grid's rounding at the unit's
* edge (MAX_W_OVER, measured).
assert n_px_lit_w <= n_px_lit + `MAX_W_OVER' & n_px_valid_w <= n_px_valid + `MAX_W_OVER'
assert n_px_lit_w > 0 if n_px_lit > 0
* One unit-year (Pasorapa, 1997) holds a lit sliver on the sub-grid, 0.0055 pixel-equivalents, that Earth
* Engine's whole-pixel count rounds to zero: its ntl_mean_lit is blank (AUDIT.md section 6.6).
quietly count if n_px_lit == 0 & n_px_lit_w > 0
assert r(N) == `N_SLIVER0'
assert n_px_lit_w < 0.01 if n_px_lit == 0
* v3.0 definition of the lit-land mean: the light above the threshold over the coverage-weighted
* count of the pixels above it, both on the sub-grid.
assert reldif(ntl_mean_lit, ntl_sum_lit / n_px_lit_w) < 1e-12 if !missing(ntl_mean_lit)
assert ntl_mean_lit > `LIT_T' if !missing(ntl_mean_lit)
* The time-varying weight equals the fixed one in the weight year (the same raster, the same grid).
assert reldif(ntl_pw_mean_tv, ntl_pw_mean) < 1e-12 if year == 2024

* ==============================================================================
* 6. Yearly population: census-based (all years) and WorldPop R2025A (2015-2024)
* ==============================================================================
tempfile panelwork popc popw
save `panelwork'

import delimited using "`popcen'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2) asdouble clear
assert _N == `N_UNITS' * `N_YEARS'
isid geo_id year
rename ine_mun_id _ine_c
keep geo_id year pop_census pop_census_method _ine_c
save `popc'

import delimited using "`popwp'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2) asdouble clear
assert _N == `N_UNITS' * 10
quietly describe, varlist
assert "`r(varlist)'" == "geo_id ine_mun_id year Population PopPixels"
isid geo_id year
* v3.0: the series is summed on WorldPop's native grid, like pop_2024 (v2 had a light-grid column
* and a native one, PopNative; the native one is now the only one).
rename (Population ine_mun_id) (pop_wp _ine_w)
keep geo_id year pop_wp _ine_w
save `popw'

use `panelwork', clear
merge 1:1 geo_id year using `popc', assert(match) nogenerate
assert _ine_c == ine_mun_id
merge 1:1 geo_id year using `popw', assert(master match) nogenerate
assert _ine_w == ine_mun_id if !missing(_ine_w)
drop _ine_c _ine_w
assert !missing(pop_census) & pop_census > 0
assert missing(pop_wp) == !inrange(year, 2015, 2024)
* The WorldPop series' 2024 row IS the fixed weight: the same raster, the same grid (AUDIT.md).
assert pop_wp == pop_2024 if year == 2024

label define popmeth_lbl 1 "Interpolated: geometric between census dates, at 1 July" ///
                         2 "Extrapolated: beyond the 2024 census at the 2012-2024 rate"
label values pop_census_method popmeth_lbl

* ==============================================================================
* 6b. Light diagnostics (v3.0): non-residential and fire shares, impervious surface, precision
* ==============================================================================
* From Earth Engine diagnostic tables (inputs/ee_diagnostics/, exported with the owner's approval)
* by tools/build_light_diagnostics.py. Diagnostics, not corrections: no measure above is altered.
tempfile panelwork1b diagf
save `panelwork1b'
import delimited using "`diagcsv'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2) asdouble clear
assert _N == `N_UNITS' * `N_YEARS'
quietly describe, varlist
assert "`r(varlist)'" == "geo_id ine_mun_id year fire_excess_share nonres_share gaia_imperv_px month_n month_rse"
isid geo_id year
rename ine_mun_id _ine_d
save `diagf'
use `panelwork1b', clear
merge 1:1 geo_id year using `diagf', assert(match) nogenerate
assert _ine_d == ine_mun_id
drop _ine_d
assert missing(fire_excess_share) if year < 2012
assert missing(gaia_imperv_px) == (year > 2018)
assert inlist(month_n, 9, 12) & (month_n == 9) == inlist(year, 1992, 2012)
assert inrange(nonres_share, 0, 1 + 1e-12) if !missing(nonres_share)
assert inrange(fire_excess_share, 0, 1) if !missing(fire_excess_share)
* The two shares are measured on the ~464 m light grid, the panel's sums on the 93 m sub-grid: a
* share is blank where the light grid saw no light (MISS_SHARE_LIT unit-years carry a positive
* ntl_sum all the same: a lit pixel's sliver that only the sub-grid assigns to the unit).
quietly count if missing(nonres_share) & ntl_sum > 0
assert r(N) == `MISS_SHARE_LIT'

* ==============================================================================
* 7. Derived measures
* ==============================================================================
* v2.0: the lit share is the ratio of the COVERAGE-WEIGHTED counts (v1 used the whole-pixel counts,
* which count a border pixel fully: AUDIT.md finding A3).
generate double lit_share     = n_px_lit_w / n_px_valid_w
generate double ntl_pc        = ntl_sum / pop_2024
generate double ntl_pc_census = ntl_sum / pop_census
generate double ntl_pc_wp     = ntl_sum / pop_wp

* v3.0 (AUDIT.md section 6, PR9): residential light = the light on pixels where GHS-POP places
* residents. PR9 found the rest material (over 10 % of national light in most years), so the panel
* carries both: ntl_sum stays TOTAL light. Zero where there is no light; blank where the share is
* undefined although ntl_sum > 0 (see 6b).
generate double ntl_sum_res = cond(ntl_sum == 0, 0, ntl_sum * (1 - nonres_share))
assert missing(ntl_sum_res) == (missing(nonres_share) & ntl_sum > 0)
assert ntl_sum_res <= ntl_sum * (1 + 1e-12) if !missing(ntl_sum_res)

* v3.0 (PR9): a transparent outlier flag. Light per census person above ten times the national level
* of the same year (national = the sum of ntl_sum over the sum of pop_census): gas fields, mines,
* transit corridors and other units whose light is not their residents'.
bysort year: egen double _nat_light = total(ntl_sum)
bysort year: egen double _nat_pop   = total(pop_census)
generate byte flag_light_pc10 = ntl_pc_census > 10 * _nat_light / _nat_pop
drop _nat_light _nat_pop
label values flag_light_pc10 yesno_lbl

* (a) ln(x + eps), eps = 0.1 x the median of the measure's POSITIVE values over the whole panel
* (the anomaly notebook's rule). Kept from v1.0 for the detectors. Its eps is pooled over both
* eras, so it COMPRESSES growth where x is small (40 % of 1992-2011 ntl_pw_mean values lie below
* it): use the pure logs (b) for growth rates and convergence (AUDIT.md finding A2).
* summarize's p50 averages the two middle values of an even count, as pandas' median does.
foreach pair in ntl_pw_mean:ln_ntl_pw_mean ntl_pc:ln_ntl_pc ntl_mean_lit:ln_ntl_mean_lit ///
                lit_share:ln_lit_share {
    gettoken x lnx : pair, parse(":")
    local lnx = substr("`lnx'", 2, .)
    quietly summarize `x' if `x' > 0, detail
    scalar eps_`x' = 0.1 * r(p50)                    // a scalar keeps full double precision
    generate double `lnx' = ln(`x' + scalar(eps_`x'))
    local eps_txt : display %21.15g scalar(eps_`x')
    local eps_short : display %9.4g scalar(eps_`x')
    char `lnx'[epsilon] `=strtrim("`eps_txt'")'
    char `lnx'[formula] ln(`x' + eps), eps = 0.1 x median of `x' over its positive panel values = `=strtrim("`eps_short'")'
    quietly count if `x' < scalar(eps_`x') & era == 1
    local below1 = r(N)
    quietly count if era == 1
    char `lnx'[share_below_eps_1992_2011] `: display %5.3f `below1' / r(N)'
}
assert missing(ln_ntl_mean_lit) == missing(ntl_mean_lit)

* (b) Pure logs, ln(x), missing where x = 0 (and where x is missing). For growth rates and
* convergence: a difference is exactly a log change.
foreach x in ntl_sum ntl_pw_mean ntl_pc ntl_pc_census ntl_pc_wp ntl_mean_lit lit_share {
    generate double lnp_`x' = ln(`x') if `x' > 0 & !missing(`x')
    char lnp_`x'[formula] ln(`x'), missing where `x' = 0 or missing
}
quietly count if missing(lnp_ntl_sum)
assert r(N) == `N_DARK'                            // exactly the dark unit-years (ntl_sum = 0)

* ==============================================================================
* 8. Anomaly-flag counts per unit-year (from the notebook's flag inventory)
* ==============================================================================
* bolivia343_anomalies.csv has one row per flag and window. Here a FLAG is one distinct
* (measure x anomaly kind) at a unit-year: a flag found in several windows counts once, and it
* counts as a candidate if any window left it untagged ('candidate').
* v2.0 FIX (AUDIT.md finding A4): the spatial-change types carry their window in the type string
* ("LISA HL (change 2012→2024)" vs "... 2013→2024"), so v1 counted a flag found in both VIIRS
* windows TWICE. The window is now stripped before the de-duplication.
tempfile panelwork2 anomraw short flags
save `panelwork2'

import delimited using "`anomcsv'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2) bindquote(strict) clear
confirm variable geo_id year measure era window anomaly_type context_tag corroboration
quietly count
local n_anom_rows = r(N)
save `anomraw'

* The shortlist: units with at least one VIIRS-era (2012+) candidate flag that 3 or more of the
* 4 measures corroborate within +/- 1 year (notebook section 9).
keep if era != "reconstructed" & context_tag == "candidate" & corroboration >= 3
keep geo_id
duplicates drop
quietly count
local n_short = r(N)
save `short'

* The per-unit-year counts.
use `anomraw', clear
generate str7 family = ""
replace family = "spike"   if inlist(anomaly_type, "spike", "dip")
replace family = "break"   if inlist(anomaly_type, "level shift", "trend change")
replace family = "spatial" if strpos(anomaly_type, "LISA ") == 1 | ///
                              strpos(anomaly_type, "change out of line with neighbours") == 1
assert family != ""
generate kind = ustrregexra(anomaly_type, " \([0-9]{4}→[0-9]{4}\)$", "")    // out-of-line: drop "(a→b)"
replace  kind = ustrregexra(kind, "change [0-9]{4}→[0-9]{4}", "change")       // LISA change: drop the years
assert !ustrregexm(kind, "[0-9]{4}→")
generate byte cand = context_tag == "candidate"

collapse (max) cand corroboration, by(geo_id year measure kind family)
generate byte one     = 1
generate byte f_spike = family == "spike"
generate byte f_break = family == "break"
generate byte f_spat  = family == "spatial"
collapse (sum) anom_n=one anom_n_cand=cand anom_n_spike=f_spike anom_n_break=f_break ///
               anom_n_spatial=f_spat (max) anom_corrob=corroboration, by(geo_id year)
save `flags'

use `panelwork2', clear
merge 1:1 geo_id year using `flags', assert(master match) nogenerate
foreach v in anom_n anom_n_cand anom_n_spike anom_n_break anom_n_spatial anom_corrob {
    replace `v' = 0 if missing(`v')
}
assert anom_n == anom_n_spike + anom_n_break + anom_n_spatial
assert anom_n_cand <= anom_n & inrange(anom_corrob, 0, 4)

merge m:1 geo_id using `short', assert(master match)
generate byte anom_shortlist = (_merge == 3)
drop _merge
label values anom_shortlist yesno_lbl
preserve
    bysort mun_id: keep if _n == 1
    quietly count if anom_shortlist
    assert r(N) == `n_short'
restore
display as text "anomaly rows read: `n_anom_rows'; shortlist units: `n_short'"

* ==============================================================================
* 9. Labels, notes and characteristics
* ==============================================================================
* --- variable labels (<= 80 characters) ---
label variable mun_id          "Panel id: INE 2024 municipal code as a number (display %06.0f)"
label variable geo_id          "SDSN 2025 unit key BO-dd-pp-mm (merge key to the boundary files)"
label variable ine_mun_id      "INE 2024 census code IDEP+IPROV+IMUN (6-digit text, leading zero)"
label variable mun_name        "Municipality / TIOC name (official, with accents)"
label variable mun_name_ascii  "Municipality / TIOC name, ASCII transliteration"
label variable dept            "Department name"
label variable dept_code       "Department (INE code 1-9)"
label variable unit_type       "Unit type (source string)"
label variable unit_type_code  "Unit type"
label variable year            "Year of the annual light composite"
label variable era             "Light-source era: 1 reconstructed (1992-2011), 2 VIIRS (2012-2024)"
label variable viirs_phase     "VIIRS phase: 0 none (1992-2011), 1 = 2012-2016, 2 = 2017-2024"
label variable viirs_partial_yr "2012: first VIIRS year, April-December mean only"
label variable partial_year    "1992 or 2012: annual value averages April-December only"
label variable ntl_pw_mean     "Population-weighted mean radiance, nW/cm2/sr (fixed 2024 weights)"
label variable ntl_pw_mean_tv  "Pop-weighted mean radiance, weights of the same year (2015-2024)"
label variable ntl_sum         "Total light: radiance summed over pixels > 0 (nW/cm2/sr x pixels)"
label variable ntl_sum_area    "Total light, area-weighted: radiance x km2 over pixels > 0"
label variable ntl_sum_lit     "Light above the lit threshold (> 0.4 nW/cm2/sr), radiance x pixels"
label variable ntl_sum_res     "Residential light: ntl_sum on pixels with residents (GHS-POP)"
label variable ntl_mean_lit    "Mean radiance of lit land (> 0.4 nW/cm2/sr), nW/cm2/sr (. if none)"
label variable n_px_lit        "Lit pixels (radiance > 0.4 nW/cm2/sr), whole-pixel count"
label variable n_px_valid      "Pixels with a valid observation, whole-pixel count"
label variable n_px_lit_w      "Lit pixels (> 0.4), coverage-weighted pixel-equivalents (93 m grid)"
label variable n_px_valid_w    "Observed pixels, coverage-weighted pixel-equivalents (93 m grid)"
label variable pw_obs_share    "Share of the unit's population on observed pixels (0-1)"
label variable pop_2024        "Population 2024, WorldPop R2025A, native 93 m sum (fixed, all years)"
label variable pop_census      "Population, census-based, interpolated to 1 July (INE 1992-2024)"
label variable pop_census_method "How pop_census was obtained for this year"
label variable pop_wp          "Population, WorldPop R2025A of this year, native 93 m sum (2015-2024)"
label variable area_ea_km2     "Land area km2, equal-area ESRI:102033 (source; use for densities)"
label variable area_geod_km2   "Area km2, Earth Engine geodesic (0.25-0.41% above area_ea_km2)"
label variable lit_share       "Lit share of the unit's land (> 0.4) = n_px_lit_w / n_px_valid_w"
label variable nonres_share    "Share of light on pixels with no residents (GHS-POP), light grid"
label variable fire_excess_share "Share of light that is night-fire excess (VNP14A1), 2012-2024"
label variable gaia_imperv_px  "Impervious surface, GAIA pixel-equivalents (~30 m), 1992-2018"
label variable month_n         "Monthly composites behind the annual value (12; 9 in 1992, 2012)"
label variable month_rse       "Relative standard error of the annual value from its months"
label variable flag_light_pc10 "Light per census person above 10x the national level of the year"
label variable ntl_pc          "Total light per person, fixed 2024 pop = ntl_sum / pop_2024"
label variable ntl_pc_census   "Total light per person, census pop = ntl_sum / pop_census"
label variable ntl_pc_wp       "Total light per person, WorldPop of the year = ntl_sum / pop_wp"
label variable ln_ntl_pw_mean  "ln(ntl_pw_mean + eps), eps in char epsilon (detectors, not growth)"
label variable ln_ntl_pc       "ln(ntl_pc + eps), eps in char epsilon (detectors, not growth)"
label variable ln_ntl_mean_lit "ln(ntl_mean_lit + eps), eps in char epsilon (detectors)"
label variable ln_lit_share    "ln(lit_share + eps), eps in char epsilon (detectors, not growth)"
label variable lnp_ntl_sum     "ln(ntl_sum), . if 0 (use for growth rates)"
label variable lnp_ntl_pw_mean "ln(ntl_pw_mean), . if 0 (use for growth rates)"
label variable lnp_ntl_pc      "ln(ntl_pc), . if 0 (use for growth rates)"
label variable lnp_ntl_pc_census "ln(ntl_pc_census), . if 0 (use for growth rates)"
label variable lnp_ntl_pc_wp   "ln(ntl_pc_wp), . if 0 or outside 2015-2024"
label variable lnp_ntl_mean_lit "ln(ntl_mean_lit), . if no lit pixel"
label variable lnp_lit_share   "ln(lit_share), . if 0 (use for growth rates)"
label variable anom_n          "Anomaly flags at this unit-year (all types)"
label variable anom_n_cand     "Anomaly flags not explained by any context tag ('candidate')"
label variable anom_n_spike    "Anomaly flags: one-year spikes and dips"
label variable anom_n_break    "Anomaly flags: level shifts and trend changes"
label variable anom_n_spatial  "Anomaly flags: spatial outliers (LISA HL/LH, out of line)"
label variable anom_corrob     "Max # of the 4 measures flagging within +/-1 year (0 = no flag)"
label variable anom_shortlist  "Unit on the shortlist of corroborated VIIRS-era candidates"

* --- units and sources, as characteristics ---
foreach v in ntl_pw_mean ntl_pw_mean_tv ntl_mean_lit {
    char `v'[units] nW/cm2/sr (radiance)
}
foreach v in ntl_sum ntl_sum_lit ntl_sum_res {
    char `v'[units] nW/cm2/sr x pixels (sum of pixel radiance)
}
char ntl_sum_area[units] nW/cm2/sr x km2 (radiance x pixel area, summed)
foreach v in ntl_pc ntl_pc_census ntl_pc_wp {
    char `v'[units] nW/cm2/sr x pixels per person
}
foreach v in n_px_lit n_px_valid {
    char `v'[units] pixels (15 arc-seconds: about 461 m N-S x 427-457 m E-W in Bolivia), whole-pixel count
}
foreach v in n_px_lit_w n_px_valid_w {
    char `v'[units] pixel-equivalents (each light pixel split into 93 m cells; the cells inside the unit counted)
}
foreach v in pw_obs_share lit_share nonres_share fire_excess_share month_rse {
    char `v'[units] share (0-1)
}
char gaia_imperv_px[units] pixel-equivalents of GAIA's ~30 m grid (proportional to impervious area)
char month_n[units] months
foreach v in pop_2024 pop_census pop_wp {
    char `v'[units] persons
}
char area_ea_km2[units] km2
char area_geod_km2[units] km2
foreach v in ntl_pw_mean ntl_pw_mean_tv ntl_sum ntl_sum_area ntl_sum_lit ntl_mean_lit n_px_lit n_px_valid n_px_lit_w n_px_valid_w pw_obs_share {
    char `v'[source] Cheng et al. (2026) annual VIIRS-like composite v2, reduced by ntl-popweighted-bolivia-adm3-viirs-like.js (v3.0)
}
char pop_2024[source] WorldPop Global2 R2025A, 2024, Bolivia raster (WorldPop/GP/100m/R2025A/v1/pop), native grid
char pop_wp[source] WorldPop Global2 R2025A of each year 2015-2024, native grid (pop_bolivia343_wpr2025a_2015_2024.csv)
char ntl_sum_res[source] ntl_sum and nonres_share (bolivia343_light_diagnostics.csv)
char nonres_share[source] GHS-POP R2023A (JRC/GHSL/P2023A/GHS_POP, nearest 5-year epoch) x the annual composite; bolivia343_light_diagnostics.csv
char fire_excess_share[source] NASA VNP14A1 v002 (night detections) x viirs_like_monthly; bolivia343_light_diagnostics.csv
char gaia_imperv_px[source] GAIA v10 (Tsinghua/FROM-GLC/GAIA/v10, Gong et al. 2020); bolivia343_light_diagnostics.csv
foreach v in month_n month_rse {
    char `v'[source] viirs_like_monthly (Cheng et al. 2026) unit totals by month; bolivia343_light_diagnostics.csv
}
char flag_light_pc10[source] ntl_sum and pop_census
char pop_census[source] INE Censo de Poblacion y Vivienda 1992, 2001, 2012, 2024 (bolivia343_population_annual_census.csv)
char area_ea_km2[source] SDSN Bolivia (2025) Limites Municipales, field area_km2 (ESRI:102033)
char area_geod_km2[source] Earth Engine geometry.area(maxError 30 m) of the reduced polygon
foreach v in anom_n anom_n_cand anom_n_spike anom_n_break anom_n_spatial anom_corrob anom_shortlist {
    char `v'[source] bolivia343_anomalies.csv, from bolivia343_space_time_anomalies.ipynb
}
char lit_share[formula] n_px_lit_w / n_px_valid_w (lit = radiance > 0.4 nW/cm2/sr)
char ntl_pc[formula] ntl_sum / pop_2024
char ntl_pc_census[formula] ntl_sum / pop_census
char ntl_pc_wp[formula] ntl_sum / pop_wp
char ntl_sum_res[formula] ntl_sum x (1 - nonres_share); 0 if ntl_sum = 0
char flag_light_pc10[formula] ntl_pc_census > 10 x (sum of ntl_sum / sum of pop_census over the 343 units, same year)
char month_rse[formula] SD / (sqrt(month_n) x mean) of the unit's monthly light totals
char viirs_phase[formula] 0 if year <= 2011; 1 if 2012-2016; 2 if 2017-2024
char ntl_mean_lit[formula] ntl_sum_lit / n_px_lit_w (v3.0; v2.x was ntl_sum / n_px_lit_w with lit = radiance > 0; v1.0 ntl_sum / n_px_lit)
char pop_census[formula] P(t) = P(c0) x (P(c1)/P(c0))^((t - c0)/(c1 - c0)), t = 1 July, c = census dates

* --- variable notes: construction, units, missing values ---
notes mun_id: The INE 2024 code (ine_mun_id) as a number, unique for each of the 343 units; use it with xtset. format %06.0f shows the leading zero.
notes geo_id: SDSN Bolivia 2025 key BO-dd-pp-mm (SDSN department order, not INE order). The boundary GeoJSON and Shapefile carry the same geo_id: merge the geometry on it.
notes ine_mun_id: Official INE Censo 2024 municipio/TIOC code, 6-digit text with leading zero (IDEP 2 + IPROV 2 + IMUN 2). Use it to join INE 2024 census tables. Keep it a string. CAUTION: INE's older (1992/2001/2012 online) code list numbers seven units differently (four around Lake Titicaca, three in Santa Cruz): join older INE tables by name, or use bolivia343_census_benchmarks.csv (METHODS 2.4).
notes mun_name: Eight names are shared by 17 units, each time in different departments (San Pedro x3, El Puente, Entre Rios, San Javier, San Lorenzo, San Ramon, Santa Rosa, Totora): a name is a label, never a key.
notes dept_code: INE department code taken from the first two digits of ine_mun_id; the build asserts that it matches dept everywhere.
notes unit_type_code: From the source field unit_type, corrected once from INE's list (v3.0): 335 municipalities, 5 indigenous autonomies built on a municipality, 3 TIOCs. The source's types come from labels in the unit names (boundary QA report); INE lists eight TIOC-type units, and the eighth, Uru Chipaya (040903), carries no label in its name, so the Earth Engine script types it indigenous_autonomy (QUALITY.md L24, DECISIONS.md D40).
notes era: Cheng et al. (2026, Sect. 3.4). 1992-2011: each year is the mean of the monthly images that the NightNet super-resolution model reconstructed from DMSP-OLS, calibrated to the EOG 2013 VIIRS annual composite. 2012-2024: each year is the mean of EOG monthly VIIRS composites, gap-filled and outlier-capped.
notes era: Never difference a level across 2011->2012, in ANY measure. Nationally the switch is a composition shift (v3.0, lit = radiance > 0.4 nW: lit share -13.1%, mean lit radiance x1.25, total light +5.3%), but unit by unit the break depends on how dim the unit was: into 2012, total light rises by a median 1.16 log points in the dimmest fifth (by 2011 ntl_pw_mean) and falls 0.27 in the fourth fifth (pure logs; 1.15 and 0.28 for light per census person). A growth or convergence regression spanning the seam manufactures convergence. Use within-era windows, or era x unit interactions.
notes viirs_partial_yr: VIIRS monthly composites begin in April 2012, so the 2012 value averages April-December only. In the notebook 2012 is a one-year reversal in 129 unit-measures (17 of them lit-share dips); the 2013-2024 window drops it.
notes partial_year: 1992 and 2012 average April-December only: the reconstruction's monthly inputs begin in April 1992, VIIRS monthly composites in April 2012 (verified against the monthly asset, AUDIT.md P2/P2b). An April-December mean runs 1-6% above the full-year mean (measured 2011, 2013, 2020), so growth measured FROM 2012 is slightly understated. 1992 is moreover anomalously LOW: the median unit's total light rises 0.210 log points into 1993, against 0.037 in a typical reconstructed year (AUDIT.md section 6.3, R3), so growth measured FROM 1992 is overstated: start reconstructed-era growth in 1993.
notes ntl_pw_mean: Sum over the unit's 93 m WorldPop cells of pop x the radiance of the light pixel that holds the cell (max(radiance,0)), divided by the sum of pop: how bright the night is where the 2024 population lives. v3.0: on WorldPop's native grid (v2.x first moved the weight to the light grid). Dark populated cells count as 0. Weight fixed at 2024 in every year (Laspeyres-type): it cannot see migration; ntl_pw_mean_tv uses each year's own weight, 2015-2024.
notes ntl_pw_mean: The weight's METHOD matters: R2025A is building-constrained. Swapping to the unconstrained WorldPop GP raster moved 2013 values by 23-64% in big cities (re-measured on v3.0; pipeline README section 6.2). R2025A lists night lights among its covariates, but a GHS-POP weight, which does not, gives a higher weighted mean (QUALITY.md L06).
notes ntl_sum: Sum of radiance over pixels with radiance > 0 (all positive light), on WorldPop's 93 m sub-grid (v3.0): each light pixel is split into the 93 m cells it contains, and a unit takes the cells it covers, coverage-weighted at its boundary, so a border pixel's light goes to the side where its cells lie. Extensive: it adds up across units. Equal to 0 in 388 unit-years with no light at all. A sum of PIXEL values: pixels shrink southwards, so for level comparisons across latitude prefer ntl_sum_area. ntl_sum_lit is the part above the lit threshold; ntl_sum_res the residential part.
notes ntl_sum_area: Sum over pixels with radiance > 0 of radiance x area (km2), on the same 93 m cells: the physically scaled total. Removes the latitude tilt of ntl_sum (Pando's lit pixels are 6.6% larger than Tarija's on the 15-arc-second grid). ln(ntl_sum_area) - ln(ntl_sum) is nearly constant within a unit (on the sub-grid it moves by at most 0.0054 as the lit cells change), so growth rates are practically identical.
notes ntl_mean_lit: v3.0 definition: ntl_sum_lit / n_px_lit_w, the mean radiance of the lit land, where lit = radiance > 0.4 nW/cm2/sr (the VIIRS detection floor reaches the 0.4 nW bin by 2022; AUDIT.md section 6.5, PR1). Numerator and denominator are both coverage-weighted on the 93 m sub-grid. v2.x counted any radiance > 0 as lit; v1.0 also divided by the whole-pixel count. Recover v2.1 values from archive/v2.1/ of the data package.
notes ntl_mean_lit: Missing (.) in 2,394 unit-years where no pixel above 0.4 nW touches the unit (n_px_lit = 0), among them one (Pasorapa, 1997) with a lit sliver of 0.0055 pixel-equivalents on the sub-grid. Its denominator is endogenous: a pixel that crosses the threshold dimly LOWERS it; report ntl_sum_lit and n_px_lit_w alongside it. In 156 unit-years less than one pixel-equivalent of lit land lies inside the unit (0 < n_px_lit_w < 1): the value is then the radiance of a pixel mostly OUTSIDE the unit; consider dropping n_px_lit_w < 1. It steps down in January 2017 (-25% nationally), when newly lit dim pixels enter the mean: control for viirs_phase (QUALITY.md L25).
notes n_px_lit: Whole-pixel count of light pixels with radiance > 0.4 nW/cm2/sr (v3.0; v2.x: > 0) touching the unit, on the light grid: a pixel counts once even if only a sliver lies inside. Use n_px_lit_w for shares and means.
notes n_px_valid: Whole-pixel count of light pixels with a valid observation. Minimum 89 in this panel; every unit-year is observed. Exceeds the coverage-weighted count n_px_valid_w by 0.5-43.9% (median 4.6%; most in small and lakeshore units).
notes n_px_lit_w: Coverage-weighted count of lit pixels (radiance > 0.4 nW), in light-pixel equivalents on the 93 m sub-grid (v3.0): each cell counts by its share of its light pixel and by its coverage inside the unit. n_px_lit_w x pixel area approximates the lit land area. It can exceed n_px_lit by at most 0.08 (the sub-grid's edge rounding).
notes n_px_valid_w: Coverage-weighted count of observed pixels, in light-pixel equivalents on the 93 m sub-grid (v3.0). Constant within a unit.
notes pw_obs_share: Population on observed pixels / pop_2024. Equal to 1 in every unit-year of this panel (annual composites have no gaps over Bolivia).
notes pop_2024: Sum of WorldPop R2025A 2024 (Bolivia raster, building-constrained, adjusted to UN totals) over the unit's 93 m cells, on WorldPop's native grid (v3.0; v2.x first moved it to the light grid). National total 12,326,588.92, 8.5% above the 2024 census count (11,365,333). Constant within a unit. It is the DENOMINATOR of ntl_pw_mean.
notes pop_census: INE census counts (1992, 2001, 2012, 2024) on the 343 units, interpolated geometrically between census dates and evaluated at 1 July. 2001 and 2012 come from INE's 343-unit re-tabulations; 1992 from INE's 339-unit tabulation, shared out to the 343 units with 2001 shares (METHODS 2.4). Census coverage differs between rounds; treat changes in pop_census as census-based, not as error-free.
notes pop_census_method: 1 = interpolated between two census dates (1992-2023); 2 = 2024, 100 days after the last census, extrapolated at the 2012-2024 rate.
notes pop_wp: WorldPop R2025A of that year on its native grid, like pop_2024 (pop_wp = pop_2024 in 2024, asserted). Missing outside 2015-2024 (R2025A starts in 2015). Never splice with pop_census or with older WorldPop releases.
notes area_ea_km2: Land area from the source boundary file (ESRI:102033 equal-area). Lakes and salt flats (Salar de Uyuni, Lake Poopo, Lake Uru Uru) belong to no unit. Use this area for densities.
notes area_geod_km2: Earth Engine's geodesic area of the polygon it reduced over. It is 0.25-0.41% above area_ea_km2 on every unit, consistent with integration on a sphere. Do not mix the two areas in one density.
notes lit_share: v3.0: n_px_lit_w / n_px_valid_w with lit = radiance > 0.4 nW/cm2/sr, on the 93 m sub-grid: the share of the unit's land that is lit. Falls 13.1% nationally into 2012 (the seam; v2.x, with lit = > 0, it halved); compare levels only within an era. It also steps in January 2017 (+41% nationally), when the VIIRS inputs lift dim pixels across the threshold: control for viirs_phase (QUALITY.md L25).
notes ntl_pc: ntl_sum / pop_2024: light per person with the FIXED 2024 population. Its time shape is exactly ntl_sum's. Not a brightness (units: radiance x pixels per person).
notes ntl_pc_census: ntl_sum / pop_census: light per person with a population that changes every year (census-based). Use for per-person growth over 1992-2024 within each era.
notes ntl_pc_wp: ntl_sum / pop_wp: light per person with WorldPop of the same year, 2015-2024 only.
notes ln_ntl_pw_mean: ln(ntl_pw_mean + eps), eps = 0.1 x median positive ntl_pw_mean over the panel (char epsilon). Built for the anomaly detectors. eps is pooled over both eras; 40% of 1992-2011 values lie below it, where the transform flattens growth: over 1993->2011, on the 301 units positive in both years, median growth is 0.038/yr on this scale against 0.060/yr in pure logs, and the convergence slope +0.001/yr against -0.013/yr (METHODS 5.4). Use lnp_ntl_pw_mean for growth.
notes ln_ntl_pc: ln(ntl_pc + eps), eps = 0.1 x median positive ntl_pc (char epsilon). For growth use lnp_ntl_pc.
notes ln_ntl_mean_lit: ln(ntl_mean_lit + eps), eps = 0.1 x median positive ntl_mean_lit (char epsilon). Missing where ntl_mean_lit is missing.
notes ln_lit_share: ln(lit_share + eps), eps = 0.1 x median positive lit_share (char epsilon). For growth use lnp_lit_share.
notes lnp_ntl_sum: ln(ntl_sum); missing in the 388 dark unit-years. Pure logs drop zeros, which are concentrated in 1992-2011 dim units: state the sample when reporting growth.
notes anom_n: Count of distinct (measure x anomaly kind) flags at this unit-year in bolivia343_anomalies.csv, over the 4 measures ntl_pw_mean, ntl_pc_census (v3.0; v2.x used ntl_pc), ntl_mean_lit, lit_share and the windows 1992-2024, 2012-2024, 2013-2024 (breaks and spatial changes), all years (spikes) and 2024 (LISA on levels). A flag found in several windows counts once. anom_n = anom_n_spike + anom_n_break + anom_n_spatial.
notes anom_n: Detectors (notebook sections 6-7): spikes/dips = one-year reversal >= 25% and |robust z| > 5 against the era's noise; breaks = ruptures PELT piecewise-linear, penalty 6 sigma2 log T, level shift >= 25% or slope change >= 0.08/yr; spatial = LISA HL/LH (p < 0.05) on the 2024 level and on 2012->2024 / 2013->2024 change, or change out of line with neighbours (|robust z| > 3.5). All on ln(x + eps).
notes anom_n_cand: Flags not explained by any context tag: seam (2011-2013), system-step (2016-2018, the January 2017 input step; v3.0), dark/zero (a dark year within +/-1), low-signal (median n_px_lit < 25), small-unit (smallest 10% by area), window-edge (first/last admissible break year).
notes anom_corrob: For the flags at this unit-year: the largest number of the 4 measures that flag the same unit within +/-1 year. 0 if there is no flag.
notes anom_shortlist: Time-invariant. 1 for the units with at least one VIIRS-era (2012+) candidate flag that 3 or more measures corroborate: the notebook's shortlist to ground-truth first. Statistical leads, not explained events.

notes viirs_phase: 0 = 1992-2011 (no VIIRS input); 1 = 2012-2016; 2 = 2017-2024. In January 2017 the VIIRS inputs step up, upstream of this panel (EOG's own masked annual product steps too). The dimmest fifth's ntl_sum rises a median 0.57 log points into 2017, against 0.09 in a typical VIIRS year. Under the 0.4 nW lit threshold the step also lifts dim pixels across the threshold, so EVERY unit's lit share and lit mean step: nationally lit share +41% and lit mean radiance -25% into 2017 (AUDIT.md section 6.7, CR1; QUALITY.md L25). Nothing is adjusted: control for viirs_phase with every light measure in VIIRS-era work.
notes ntl_pw_mean_tv: The population-weighted mean with each year's own WorldPop R2025A weight, 2015-2024 (missing before 2015). Equal to ntl_pw_mean in 2024 (the same raster, asserted). ntl_pw_mean_tv - ntl_pw_mean is the part of a change due to people moving rather than light changing (AUDIT.md section 6.5).
notes ntl_sum_lit: Light above the lit threshold: the sum of radiance over pixels with radiance > 0.4 nW/cm2/sr, on the 93 m sub-grid (v3.0). The numerator of ntl_mean_lit, and a total free of the rising VIIRS detection floor; ntl_sum keeps all positive light, because the faint light still predicts the benchmarks (AUDIT.md section 6.5, PR1).
notes ntl_sum_res: Residential light = ntl_sum x (1 - nonres_share): the part of the light on pixels where GHS-POP places residents (v3.0, AUDIT.md section 6.5, PR9). 0 where ntl_sum = 0; missing in the 2 unit-years with a positive ntl_sum but no light on the light grid, where the share is undefined. Use it beside ntl_sum for national and department aggregates.
notes nonres_share: Share of the unit's light on light-grid pixels with no residents in GHS-POP R2023A (nearest 5-year epoch; fewer than 0.5 persons per pixel): gas fields and flares, mines, industry, transport, and glow spilling from towns onto empty neighbouring pixels. Nationally 37.8% at its 1994 peak, 7.0% in 2012 and 14.3% in 2024 (AUDIT.md section 6.5, PR9). Measured on the ~464 m light grid. Missing where the unit has no light on that grid.
notes fire_excess_share: 2012-2024: the share of the unit's light (its total on the ~464 m light grid, diagnostic D1) that is the night-fire excess (NASA VNP14A1 v002 night detections, dilated one light pixel; each fire pixel-month's excess over the pixel's median of its non-fire months, from the monthly asset). Not material for the panel's uses and not subtracted (AUDIT.md section 6.5, PR2); large only in a few gas-flaring units (up to 0.917, Huacaya 2019). Missing before 2012 and where the unit has no light on the light grid.
notes gaia_imperv_px: 1992-2018: GAIA v10 impervious surface inside the unit, in pixel-equivalents of GAIA's ~30 m grid (proportional to impervious area): the reconstruction's own land-cover input (AUDIT.md section 6.5, PR7). Missing after 2018.
notes month_n: The number of monthly composites behind the annual value: 12, and 9 in 1992 and 2012 (April-December).
notes month_rse: 2012-2024 only: the precision of the annual value, SD / (sqrt(month_n) x mean) of the unit's monthly light totals (light grid; monthly asset). Months are treated as independent draws, so seasonality counts as noise. Missing before 2012, because many reconstructed months are gap-filled copies (90 unit-years have twelve identical months), and where the annual or the monthly total light is zero (v3.0 cold read, AUDIT.md section 6.7, CR7).
notes flag_light_pc10: 1 where light per census person (ntl_pc_census) exceeds ten times the national level of the same year (the sum of ntl_sum over the sum of pop_census): 52 unit-years in 10 units, gas fields above all. A robustness flag for per-person work (AUDIT.md section 6.5, PR9).
* --- dataset label, notes and characteristics ---
label data "Bolivia 343 municipalities: pop-weighted nighttime lights 1992-2024, v3.1"
notes _dta: CONTENT. Long panel of nighttime light for Bolivia's 343 municipalities / TIOCs (INE Censo 2024 list), one row per unit-year, 1992-2024 (343 x 33 = 11,319 rows, strongly balanced). xtset mun_id year. Version `version'; changes from 1.0 in CHANGELOG.md.
notes _dta: CITE THE PANEL AS: Mendez, C. (2026). Population-weighted nighttime lights for Bolivia's 343 municipalities, 1992-2024 [data set, version 3.1]. Nagoya University. LICENSE: CC BY 4.0; users must also respect the terms of the sources. Full references: references.bib; data and methods text: METHODS.md.
notes _dta: SOURCE 1 (LIGHTS): Cheng, H., Geng, M., Li, X., Li, S., Zhao, M., Lin, C., Wang, J., Gong, P. and Zhou, Y. (2026). A temporally consistent global 500 m-resolution monthly VIIRS-like nighttime light dataset (1992-2024). Earth System Science Data 18(5), 3449-3479, doi:10.5194/essd-18-3449-2026. Data: annual composites v2, doi:10.25442/hku.31321315.v2. 15 arc-seconds, nW/cm2/sr.
notes _dta: SOURCE 2 (POPULATION): WorldPop Global2 R2025A (Earth Engine WorldPop/GP/100m/R2025A/v1/pop), Bolivia raster, building-constrained, on its native 3-arc-second grid: 2024 for the fixed weight, each year 2015-2024 for pop_wp and ntl_pw_mean_tv. INE Censos de Poblacion y Vivienda 1992, 2001, 2012, 2024 for pop_census. SOURCE 3 (BOUNDARIES): SDSN Bolivia (2025), Limites Municipales Bolivia 2025, 343 units matching the INE Censo 2024 codes.
notes _dta: ERAS (Cheng et al. 2026, Sect. 3.4): 1992-2011 reconstructed from DMSP-OLS by the NightNet super-resolution model, calibrated to EOG 2013; 2012-2024 EOG monthly VIIRS, gap-filled and averaged. 1992 and 2012 average April-December only. Variables era, partial_year and viirs_partial_yr encode this. Do not difference levels across 2011->2012 in any measure.
notes _dta: CONSTRUCTION: Google Earth Engine, ntl-popweighted-bolivia-adm3-viirs-like.js v3.0 (repository gee, exports/ntl-popweighted-bolivia-adm3-viirs-like/). Per year, two pinned reductions, each passing a raster's own projection and no metre scale: on the light raster's 15-arc-second grid, the whole-pixel counts (n_px_lit, n_px_valid); on WorldPop's 3-arc-second grid, each 93 m cell reading the radiance of the light pixel that holds it, the population-weighted means and every light sum and coverage-weighted count (the cell carries its light pixel's value times its share of that pixel's area). Lit = radiance > 0.4 nW/cm2/sr; totals and the weighted means keep all positive light. Population zero-filled outside the raster. Every rule was decided by a test pre-registered in AUDIT.md section 6. v3.0 panel, WorldPop series and boundary files exported 2026-12-02 by the script with file SHA-256 adad94328dba2546c896b71acee9321a47bde8da72f12fcecd71bf27e6c89251 (the shipped script differs only in comments: code SHA-256 c8af09f33d0f720e8b5c6cecbcb78d0ee6c23edf7be30175c4af48a8e0554125, claim EE-21).
notes _dta: GEOMETRY: not included. Merge on geo_id with ntl_popw_bolivia343_annual_boundaries.geojson (UTF-8) or .shp (its .dbf is Latin-1 although the .cpg says UTF-8); both carry geo_id, ine_mun_id, names, pop and both areas. In Stata (tested): spshape2dta ntl_popw_bolivia343_annual_boundaries, saving(bolivia343); then, with this panel in memory, merge m:1 geo_id using bolivia343, keepusing(_ID _CX _CY) assert(match); xtset _ID year; spset. Do not take names from the Shapefile: its Latin-1 .dbf garbles the accents.
notes _dta: CREDIBILITY (METHODS.md section 5, bolivia343_validation.ipynb): levels and growth are benchmarked against INE census population, household electricity and a household asset index, SDSN Bolivia's Atlas ODS 2026 (poverty, literacy, telecom, residential electricity metering) and INE department GDP, with province-clustered and spatial standard errors, a wild-cluster bootstrap for the nine departments and Holm adjustments. Read that section before using a measure as a proxy.
notes _dta: BUILT BY build_bolivia343_panel_dta.do from ntl_popw_bolivia343_annual_panel.csv, bolivia343_population_annual_census.csv, pop_bolivia343_wpr2025a_2015_2024.csv, bolivia343_light_diagnostics.csv and bolivia343_anomalies.csv; cross-checked by check_bolivia343_panel_dta.py. Variable names are renamed from the CSVs; each EE variable's CSV name is in char csv_name (char list). Analyst documentation: DATA_GUIDE.md.
notes _dta: QUALITY AND REPLICATION: QUALITY.md (quality statement and limitations register), CLAIMS.md (every number in the documentation recomputed from the files by verify_bolivia343_claims.py), REPLICATION.md (how to reproduce the files, software versions, checksums), DECISIONS.md (design decisions and why), AGENTS.md (orientation for AI agents and reviewers), AUDIT.md (the v2.0 construction audit, and the pre-registered v3.0 audit in section 6).
notes _dta: VERSIONS: 1.0 (2026-12-01/02) first release; 2.0 (2026-12-02) audit release, Mean_NTL and lit_share redefined on coverage-weighted counts, census population, WorldPop series, pure logs; 2.1 (2026-12-02) documentation and reproducibility release; 3.0 (2026-12-02) audit release with new values: lit threshold 0.4 nW, the 93 m sub-grid, the native population grid, one unit type, ten new variables (the 2.1 files are in archive/v2.1/ of the data package); 3.1 (2026-12-03) documentation release, values unchanged: the audit's DMSP-like reference series is cited (Chiovelli et al. 2026, The Economic Journal, doi:10.1093/ej/ueaf134). Details: CHANGELOG.md.

char _dta[title]    Population-weighted nighttime lights for Bolivia's 343 municipalities, 1992-2024
char _dta[version]  `version'
char _dta[author]   Carlos Mendez, Nagoya University
char _dta[license]  CC BY 4.0
char _dta[builder]  build_bolivia343_panel_dta.do

* ==============================================================================
* 10. Organise, xtset, sign and save
* ==============================================================================
order mun_id geo_id ine_mun_id mun_name mun_name_ascii dept dept_code unit_type unit_type_code ///
      year era viirs_phase partial_year viirs_partial_yr                                          ///
      ntl_pw_mean ntl_pw_mean_tv ntl_sum ntl_sum_area ntl_sum_lit ntl_sum_res ntl_mean_lit        ///
      n_px_lit n_px_valid n_px_lit_w n_px_valid_w pw_obs_share                                    ///
      pop_2024 pop_census pop_census_method pop_wp area_ea_km2 area_geod_km2                      ///
      lit_share ntl_pc ntl_pc_census ntl_pc_wp                                                    ///
      nonres_share fire_excess_share gaia_imperv_px month_n month_rse flag_light_pc10             ///
      ln_ntl_pw_mean ln_ntl_pc ln_ntl_mean_lit ln_lit_share                                       ///
      lnp_ntl_sum lnp_ntl_pw_mean lnp_ntl_pc lnp_ntl_pc_census lnp_ntl_pc_wp lnp_ntl_mean_lit     ///
      lnp_lit_share                                                                               ///
      anom_n anom_n_cand anom_n_spike anom_n_break anom_n_spatial anom_corrob anom_shortlist
sort mun_id year
xtset mun_id year, yearly
assert r(balanced) == "strongly balanced"
quietly describe
assert r(k) == `N_VARS' & r(N) == `N_UNITS' * `N_YEARS'

compress
datasignature set, reset
saveold "`out'.dta", version(14) replace
dtaversion "`out'.dta"
assert r(version) == 118

* The CSV twin: every variable, value-label CODES (not text), FULL precision. Without datafmt Stata
* writes a double with fewer digits than it carries (measured: up to 5e-12 relative), so give every
* double a 17-significant-digit display format first. (The .dta is already saved with its own formats.)
quietly ds, has(type double)
format `r(varlist)' %24.17g
format mun_id %8.0f
export delimited using "`out'_full.csv", replace nolabel quote datafmt

* ==============================================================================
* 11. Codebook: text log and PDF
* ==============================================================================
use "`out'.dta", clear
datasignature confirm

log using "`out'_codebook.smcl", replace smcl name(cb_smcl)
log using "`out'_codebook.log",  replace text name(cb_txt)

display as text "CODEBOOK - ntl_popw_bolivia343_annual_panel.dta (version `version')"
display as text "Built by build_bolivia343_panel_dta.do. See DATA_GUIDE.md and METHODS.md for the full documentation."
datasignature confirm
describe, fullnames
notes
char list
codebook, compact
codebook
xtdescribe
xtsum ntl_pw_mean ntl_sum ntl_sum_area ntl_mean_lit lit_share ntl_pc ntl_pc_census lnp_ntl_sum lnp_ntl_pw_mean lnp_ntl_pc_census
tabulate era partial_year
tabulate pop_census_method
tabulate dept_code unit_type_code if year == 2024
tabulate anom_shortlist if year == 2024

log close cb_txt
log close cb_smcl
translate "`out'_codebook.smcl" "`out'_codebook.pdf", replace translator(smcl2pdf)
erase "`out'_codebook.smcl"

* ==============================================================================
* 12. Machine-readable variable dictionary (v2.1; unchanged in v3.0)
* ==============================================================================
* One row per variable, in the panel's order, read back from the saved .dta itself, so the dictionary
* can never disagree with the file: name, storage type, display format, label, value label, and the
* characteristics units / source / formula / csv_name / epsilon, plus every note joined by " || ".
use "`out'.dta", clear
local nvar = c(k)
local i 0
foreach v of varlist _all {
    local ++i
    local m_var`i' `v'
    local m_typ`i' : type `v'
    local m_fmt`i' : format `v'
    local m_lab`i' : variable label `v'
    local m_vl`i'  : value label `v'
    local m_u`i'   : char `v'[units]
    local m_s`i'   : char `v'[source]
    local m_fo`i'  : char `v'[formula]
    local m_c`i'   : char `v'[csv_name]
    local m_e`i'   : char `v'[epsilon]
    local nn       : char `v'[note0]
    local m_n`i' ""
    if "`nn'" != "" {
        forvalues k = 1/`nn' {
            local x : char `v'[note`k']
            local m_n`i' `"`m_n`i''`=cond(`k' > 1, " || ", "")'`x'"'
        }
    }
}
clear
set obs `nvar'
generate int position = _n
foreach c in variable type format label value_label units source formula csv_name epsilon notes {
    generate strL `c' = ""
}
forvalues i = 1/`nvar' {
    quietly {
        replace variable    = "`m_var`i''"     in `i'
        replace type        = "`m_typ`i''"     in `i'
        replace format      = "`m_fmt`i''"     in `i'
        replace label       = `"`m_lab`i''"'   in `i'
        replace value_label = "`m_vl`i''"      in `i'
        replace units       = `"`m_u`i''"'     in `i'
        replace source      = `"`m_s`i''"'     in `i'
        replace formula     = `"`m_fo`i''"'    in `i'
        replace csv_name    = "`m_c`i''"       in `i'
        replace epsilon     = "`m_e`i''"       in `i'
        replace notes       = `"`m_n`i''"'     in `i'
    }
}
assert _N == `N_VARS'
export delimited using "`out'_variables.csv", replace quote

display as result "Done: `out'.dta, `out'_full.csv, `out'_codebook.log, `out'_codebook.pdf, `out'_variables.csv"
