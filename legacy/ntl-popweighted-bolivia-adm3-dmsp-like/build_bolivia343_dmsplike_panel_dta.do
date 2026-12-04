/*******************************************************************************
  build_bolivia343_dmsplike_panel_dta.do                           VERSION 1.0

  Builds the documented Stata long panel
      dmsp-like-via-bolivia343-boundaries/ntl_popw_bolivia343_dmsplike_annual_panel.dta
  from the delivered Earth Engine CSV and the benchmark files, and writes its codebook as a text log
  and a PDF, plus a CSV twin of the .dta for R / Python users.

  WHAT THE PANEL IS
    The DMSP-like twin of the Bolivia 343 panel: nighttime light from the harmonized series of
    Chiovelli, Michalopoulos, Papaioannou and Regan (2026), in DIGITAL NUMBERS (DN), for Bolivia's
    343 municipalities / TIOCs (INE 2024 census list), one row per unit and year, 1992-2024:
    343 x 33 = 11,319 rows, strongly balanced. Light measures (total; total above DN 0 and above
    the stricter threshold; area-weighted total; residential total; the light above DN 63; means
    over lit land; the population-weighted mean with a fixed 2024 weight and, for 2015-2024, a
    time-varying one), the pixel counts behind them, population (fixed 2024 weight; yearly
    census-based; yearly WorldPop 2015-2024), two areas, light diagnostics (non-residential share,
    fire share, impervious surface), derived measures (shares, per person, two kinds of log, the
    era and an outlier flag) and per-unit-year anomaly-flag counts. It is built by the machinery of
    the VIIRS-like panel's version 3.1 (../ntl-popweighted-bolivia-adm3-viirs-like/), whose variable
    names it keeps wherever the concept is the same.

  INPUTS (all in dmsp-like-via-bolivia343-boundaries/)
    ntl_popw_bolivia343_dmsplike_annual_panel.csv - the panel exported by ntl-popweighted-bolivia-adm3-dmsp-like.js
    bolivia343_population_annual_census.csv       - census population by year (build_bolivia343_benchmarks.py)
    pop_bolivia343_wpr2025a_2015_2024.csv         - WorldPop R2025A by year (copied from the VIIRS-like folder)
    bolivia343_dmsplike_light_diagnostics.csv     - light diagnostics by unit-year (tools/build_light_diagnostics.py)
    bolivia343_dmsplike_anomalies.csv             - the flag inventory of bolivia343_dmsplike_space_time_anomalies.ipynb

  OUTPUTS (same folder)
    ntl_popw_bolivia343_dmsplike_annual_panel.dta           - Stata 14+ (.dta format 118), xtset, signed
    ntl_popw_bolivia343_dmsplike_annual_panel_full.csv      - every variable of the .dta, codes not labels
    ntl_popw_bolivia343_dmsplike_annual_panel_codebook.log  - describe / notes / chars / codebook (text)
    ntl_popw_bolivia343_dmsplike_annual_panel_codebook.pdf  - the same, from the SMCL log
    ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv - one row per variable: type, label, units,
                                                              source, formula, CSV name, epsilon, notes

  HOW TO RUN
    In Stata 16 or later, with the working directory set to the folder that holds this do-file
    (exports/ntl-popweighted-bolivia-adm3-dmsp-like/):
        do build_bolivia343_dmsplike_panel_dta.do
    Batch (macOS): /Applications/Stata/StataSE.app/Contents/MacOS/stata-se -b do build_bolivia343_dmsplike_panel_dta.do
    The batch log prints the Stata licence serial number: never commit it (it is git-ignored).
    Every step asserts what it expects, so a changed input stops the build instead of shipping a
    silently different file. Built with Stata 19 SE; the .dta is format 118 (Stata 14 and later).
    A Python cross-check of the result: check_bolivia343_dmsplike_panel_dta.py (same folder).

  HOW TO CITE THE PANEL
    Mendez, C. (2026). Population-weighted DMSP-like nighttime lights for Bolivia's 343
    municipalities, 1992-2024 [data set, version 1.0]. Nagoya University.
    ... and the sources it is built from, above all Chiovelli, Michalopoulos, Papaioannou and Regan
    (2026), The Economic Journal, doi:10.1093/ej/ueaf134 (METHODS.md, references.bib).

  LICENSE
    The panel is released under CC BY 4.0. Users must also respect the terms of the source data.

  Author: Carlos Mendez (Nagoya University), 2026
*******************************************************************************/

version 16
clear all
set more off
set varabbrev off          // a mistyped variable name must be an error, never a silent match

* ------------------------------------------------------------------------------
* 0. Paths and constants
* ------------------------------------------------------------------------------
local data      "dmsp-like-via-bolivia343-boundaries"
local csv       "`data'/ntl_popw_bolivia343_dmsplike_annual_panel.csv"
local popcen    "`data'/bolivia343_population_annual_census.csv"
local popwp     "`data'/pop_bolivia343_wpr2025a_2015_2024.csv"
local anomcsv   "`data'/bolivia343_dmsplike_anomalies.csv"
local diagcsv   "`data'/bolivia343_dmsplike_light_diagnostics.csv"
local out       "`data'/ntl_popw_bolivia343_dmsplike_annual_panel"
local version   "1.0 (2026-12-03)"
local N_UNITS   343
local N_YEARS   33
local N_VARS    65
local LIT_T     0                    // lit = DN > 0 (LIT_THRESHOLD in the Earth Engine script)
local LIT_TS    9                    // strictly lit = DN > 9 (LIT_THRESHOLD_STRICT, chosen by PT1)
local POP_TOTAL 12326588.92          // the fixed weight's national total, native grid (as the VIIRS-like panel)
* Measured on the delivered panel; a rebuilt input that differs stops here.
local N_NOLIT        4891             // unit-years with no lit pixel (DN > 0): ntl_mean_lit is blank
local N_NOLIT_T      8794             // unit-years with no strictly lit pixel (DN > 9): ntl_mean_lit_t is blank
local N_DARK         4876             // unit-years with no positive light at all: ntl_sum = 0
local MAX_W_OVER     0.1             // tolerance for a sub-grid weighted count above its whole-pixel count
local N_SLIVER0      15              // unit-years with a lit sliver on the sub-grid but n_px_lit = 0
local SLIVER_MAX     0.04            // the largest such sliver is 0.038 pixel-equivalents
local MISS_SHARE_LIT 15             // unit-years with ntl_sum > 0 but no light on the light grid

capture confirm file "`csv'"
if _rc {
    display as error "Run this do-file from exports/ntl-popweighted-bolivia-adm3-dmsp-like/ (cannot find `csv')."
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
* code with a leading zero ('011002') that a numeric import would destroy. asdouble keeps the sums at
* full precision; case(preserve) keeps the CSV names for the rename map below. stringcols() is
* POSITIONAL, so the next lines assert the exact column order by NAME.
import delimited using "`csv'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2 8) asdouble clear

assert _N == `N_UNITS' * `N_YEARS'
quietly describe, varlist
assert "`r(varlist)'" == "geo_id ine_mun_id name name_ascii dept unit_type year date Sum_NTL Mean_NTL PWMean_NTL N_Lit N_Valid PWObsShare Population Area_km2 AreaEA_km2 SumArea_NTL N_LitW N_ValidW SumLit_NTL PWMeanTV_NTL N_LitT N_LitTW Mean_NTL_T SumLit_NTL_T N_Gt63 SumGt63_NTL"
confirm string variable geo_id ine_mun_id name name_ascii dept unit_type date
confirm numeric variable year Sum_NTL Mean_NTL PWMean_NTL N_Lit N_Valid PWObsShare Population ///
    Area_km2 AreaEA_km2 SumArea_NTL N_LitW N_ValidW SumLit_NTL PWMeanTV_NTL ///
    N_LitT N_LitTW Mean_NTL_T SumLit_NTL_T N_Gt63 SumGt63_NTL

assert date == string(year)
drop date

* ==============================================================================
* 2. Rename to descriptive names; record each CSV name as a characteristic
* ==============================================================================
local renames  name:mun_name name_ascii:mun_name_ascii Sum_NTL:ntl_sum Mean_NTL:ntl_mean_lit  ///
               PWMean_NTL:ntl_pw_mean N_Lit:n_px_lit N_Valid:n_px_valid PWObsShare:pw_obs_share ///
               Population:pop_2024 Area_km2:area_geod_km2 AreaEA_km2:area_ea_km2                 ///
               SumArea_NTL:ntl_sum_area N_LitW:n_px_lit_w N_ValidW:n_px_valid_w                  ///
               SumLit_NTL:ntl_sum_lit PWMeanTV_NTL:ntl_pw_mean_tv                                ///
               N_LitT:n_px_lit_t N_LitTW:n_px_lit_t_w Mean_NTL_T:ntl_mean_lit_t                  ///
               SumLit_NTL_T:ntl_sum_lit_t N_Gt63:n_px_gt63 SumGt63_NTL:ntl_sum_gt63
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

generate long mun_id = real(ine_mun_id)
assert !missing(mun_id)
format mun_id %06.0f

generate byte dept_code = real(substr(ine_mun_id, 1, 2))
label define dept_lbl 1 "Chuquisaca" 2 "La Paz" 3 "Cochabamba" 4 "Oruro" 5 "Potosí" ///
                      6 "Tarija" 7 "Santa Cruz" 8 "Beni" 9 "Pando"
label values dept_code dept_lbl
decode dept_code, generate(_dept_chk)
assert _dept_chk == dept
drop _dept_chk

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
* 4. The two instruments (Chiovelli et al. 2026, section 1; the authors' code)
* ==============================================================================
generate byte era = cond(year <= 2013, 1, 2)
label define era_lbl 1 "DMSP-OLS 1992-2013 (de-bloomed, top-coding corrected)" ///
                     2 "VIIRS-derived 2014-2024 (model-converted to DMSP-like DN)"
label values era era_lbl
label define yesno_lbl 0 "No" 1 "Yes"

* The 2017 VNL step (AUDIT.md VT-F): in the dimmest fifth of units the weighted mean and the lit share
* rise far outside their placebo intervals into 2017, so vnl_phase ships (pre-registered consequence).
generate byte vnl_phase = cond(year <= 2013, 0, cond(year <= 2016, 1, 2))
label define vnl_phase_lbl 0 "DMSP years (no VNL input)" 1 "VIIRS-derived 2014-2016" ///
                           2 "VIIRS-derived 2017-2024 (after the January 2017 VNL step)"
label values vnl_phase vnl_phase_lbl

* ==============================================================================
* 5. Checks on the delivered measures
* ==============================================================================
foreach v in pop_2024 area_geod_km2 area_ea_km2 n_px_valid {
    bysort mun_id (year): assert `v' == `v'[1]
}
bysort mun_id (year): assert reldif(n_px_valid_w, n_px_valid_w[1]) < 1e-12
preserve
    bysort mun_id: keep if _n == 1
    quietly summarize pop_2024
    assert abs(r(sum) - `POP_TOTAL') < 0.01
restore

* Blanks: the two lit means exactly where no pixel above their threshold touches the unit, and
* ntl_pw_mean_tv outside 2015-2024 (no WorldPop raster). Every other measure is complete.
assert missing(ntl_mean_lit) == (n_px_lit == 0)
quietly count if missing(ntl_mean_lit)
assert r(N) == `N_NOLIT'
assert missing(ntl_mean_lit_t) == (n_px_lit_t == 0)
quietly count if missing(ntl_mean_lit_t)
assert r(N) == `N_NOLIT_T'
assert missing(ntl_pw_mean_tv) == !inrange(year, 2015, 2024)
foreach v in ntl_sum ntl_sum_area ntl_sum_lit ntl_sum_lit_t ntl_sum_gt63 ntl_pw_mean n_px_lit n_px_lit_t ///
             n_px_gt63 n_px_valid n_px_lit_w n_px_lit_t_w n_px_valid_w pw_obs_share pop_2024 area_geod_km2 area_ea_km2 {
    assert !missing(`v')
}
assert n_px_valid > 0 & n_px_valid_w > 0
assert abs(pw_obs_share - 1) < 1e-12
assert ntl_sum >= 0 & ntl_sum_area >= 0 & ntl_pw_mean >= 0 & n_px_lit <= n_px_valid
* Lit = DN > 0 is exactly "positive light", so the light above the lit threshold IS all the light.
assert reldif(ntl_sum_lit, ntl_sum) < 1e-12
* The strict set and the light above 63 are parts of it. The first bound needs 1e-8: in Colcapirhua every lit
* pixel is strictly lit (n_px_lit_t_w == n_px_lit_w), so both sums cover the same pixels, yet the two EE
* reductions differ by up to 4.2e-9 relative in 10 unit-years (floating point, not a different pixel set).
assert ntl_sum_lit_t <= ntl_sum * (1 + 1e-8) & ntl_sum_gt63 <= ntl_sum_lit_t * (1 + 1e-12) + 1e-12
assert n_px_lit_t <= n_px_lit & n_px_gt63 <= n_px_lit_t
assert n_px_lit_t_w <= n_px_lit_w * (1 + 1e-12) + 1e-12
assert n_px_lit_w <= n_px_lit + `MAX_W_OVER' & n_px_valid_w <= n_px_valid + `MAX_W_OVER'
assert n_px_lit_t_w <= n_px_lit_t + `MAX_W_OVER'
assert n_px_lit_w > 0 if n_px_lit > 0
quietly count if n_px_lit == 0 & n_px_lit_w > 0
assert r(N) == `N_SLIVER0'
assert n_px_lit_w < `SLIVER_MAX' if n_px_lit == 0
assert reldif(ntl_mean_lit, ntl_sum_lit / n_px_lit_w) < 1e-12 if !missing(ntl_mean_lit)
assert reldif(ntl_mean_lit_t, ntl_sum_lit_t / n_px_lit_t_w) < 1e-12 if !missing(ntl_mean_lit_t)
* A mean of whole numbers above T is at least T + 1 (coverage weights do not change that).
assert ntl_mean_lit >= 1 - 1e-9 if !missing(ntl_mean_lit)
assert ntl_mean_lit_t >= `LIT_TS' + 1 - 1e-9 if !missing(ntl_mean_lit_t)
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
* The WorldPop series' 2024 row IS the fixed weight: the same raster, the same grid.
assert pop_wp == pop_2024 if year == 2024

label define popmeth_lbl 1 "Interpolated: geometric between census dates, at 1 July" ///
                         2 "Extrapolated: beyond the 2024 census at the 2012-2024 rate"
label values pop_census_method popmeth_lbl

* ==============================================================================
* 6b. Light diagnostics: fire and non-residential shares, impervious surface
* ==============================================================================
tempfile panelwork1b diagf
save `panelwork1b'
import delimited using "`diagcsv'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2) asdouble clear
assert _N == `N_UNITS' * `N_YEARS'
quietly describe, varlist
assert "`r(varlist)'" == "geo_id ine_mun_id year fire_share nonres_share gaia_imperv_px"
isid geo_id year
rename ine_mun_id _ine_d
save `diagf'
use `panelwork1b', clear
merge 1:1 geo_id year using `diagf', assert(match) nogenerate
assert _ine_d == ine_mun_id
drop _ine_d
assert missing(fire_share) if year < 2014
assert missing(gaia_imperv_px) == (year > 2018)
assert inrange(nonres_share, 0, 1 + 1e-12) if !missing(nonres_share)
assert inrange(fire_share, 0, 1 + 1e-12) if !missing(fire_share)
* The shares are measured on the 30" light grid, the panel's sums on the 93 m sub-grid: a share is
* blank where the light grid saw no light, even if a lit pixel's sliver gives the unit a positive ntl_sum.
quietly count if missing(nonres_share) & ntl_sum > 0
assert r(N) == `MISS_SHARE_LIT'

* ==============================================================================
* 7. Derived measures
* ==============================================================================
generate double lit_share     = n_px_lit_w / n_px_valid_w
generate double lit_share_t   = n_px_lit_t_w / n_px_valid_w
generate double ntl_pc        = ntl_sum / pop_2024
generate double ntl_pc_census = ntl_sum / pop_census
generate double ntl_pc_wp     = ntl_sum / pop_wp

* Residential light: the light on pixels where GHS-POP places residents (ntl_sum stays TOTAL light).
generate double ntl_sum_res = cond(ntl_sum == 0, 0, ntl_sum * (1 - nonres_share))
assert missing(ntl_sum_res) == (missing(nonres_share) & ntl_sum > 0)
assert ntl_sum_res <= ntl_sum * (1 + 1e-12) if !missing(ntl_sum_res)

* A transparent outlier flag: light per census person above ten times the national level of the year.
bysort year: egen double _nat_light = total(ntl_sum)
bysort year: egen double _nat_pop   = total(pop_census)
generate byte flag_light_pc10 = ntl_pc_census > 10 * _nat_light / _nat_pop
drop _nat_light _nat_pop
label values flag_light_pc10 yesno_lbl

* (a) ln(x + eps), eps = 0.1 x the median of the measure's POSITIVE values over the whole panel (the
* anomaly notebook's rule). The detectors compute their own inputs from the panel CSV, and per person they
* use CENSUS population, so ln_ntl_pc (per WorldPop-2024 person) is not one of them. Pooled over both eras, so it compresses growth where x
* is small: use the pure logs (b) for growth rates and convergence.
foreach pair in ntl_pw_mean:ln_ntl_pw_mean ntl_pc:ln_ntl_pc ntl_mean_lit:ln_ntl_mean_lit ///
                lit_share:ln_lit_share {
    gettoken x lnx : pair, parse(":")
    local lnx = substr("`lnx'", 2, .)
    quietly summarize `x' if `x' > 0, detail
    scalar eps_`x' = 0.1 * r(p50)
    generate double `lnx' = ln(`x' + scalar(eps_`x'))
    local eps_txt : display %21.15g scalar(eps_`x')
    local eps_short : display %9.4g scalar(eps_`x')
    char `lnx'[epsilon] `=strtrim("`eps_txt'")'
    char `lnx'[formula] ln(`x' + eps), eps = 0.1 x median of `x' over its positive panel values = `=strtrim("`eps_short'")'
    quietly count if `x' < scalar(eps_`x') & era == 1
    local below1 = r(N)
    quietly count if era == 1
    char `lnx'[share_below_eps_1992_2013] `: display %5.3f `below1' / r(N)'
}
assert missing(ln_ntl_mean_lit) == missing(ntl_mean_lit)

* (b) Pure logs, ln(x), missing where x = 0 (and where x is missing). For growth rates and convergence.
foreach x in ntl_sum ntl_pw_mean ntl_pc ntl_pc_census ntl_pc_wp ntl_mean_lit lit_share ntl_mean_lit_t lit_share_t {
    generate double lnp_`x' = ln(`x') if `x' > 0 & !missing(`x')
    char lnp_`x'[formula] ln(`x'), missing where `x' = 0 or missing
}
quietly count if missing(lnp_ntl_sum)
assert r(N) == `N_DARK'

* ==============================================================================
* 8. Anomaly-flag counts per unit-year (from the notebook's flag inventory)
* ==============================================================================
* One row per flag and window in the CSV. A FLAG here is one distinct (measure x anomaly kind) at a
* unit-year: found in several windows it counts once, and it is a candidate if any window left it
* untagged. The window is stripped from the spatial-change type strings before de-duplication.
tempfile panelwork2 anomraw short flags
save `panelwork2'

import delimited using "`anomcsv'", varnames(1) case(preserve) encoding("utf-8") ///
    stringcols(1 2) bindquote(strict) clear
confirm variable geo_id year measure era window anomaly_type context_tag corroboration
quietly count
local n_anom_rows = r(N)
save `anomraw'

* The shortlist: units with at least one candidate flag that 3 or more of the 4 measures corroborate
* within +/- 1 year (notebook section 9). Both eras are observations here, so both count.
keep if context_tag == "candidate" & corroboration >= 3
keep geo_id
duplicates drop
quietly count
local n_short = r(N)
save `short'

use `anomraw', clear
generate str7 family = ""
replace family = "spike"   if inlist(anomaly_type, "spike", "dip")
replace family = "break"   if inlist(anomaly_type, "level shift", "trend change")
replace family = "spatial" if strpos(anomaly_type, "LISA ") == 1 | ///
                              strpos(anomaly_type, "change out of line with neighbours") == 1
assert family != ""
generate kind = ustrregexra(anomaly_type, " \([0-9]{4}→[0-9]{4}\)$", "")
replace  kind = ustrregexra(kind, "change [0-9]{4}→[0-9]{4}", "change")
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
include build_bolivia343_dmsplike_panel_dta_notes.do

* ==============================================================================
* 10. Organise, xtset, sign and save
* ==============================================================================
order mun_id geo_id ine_mun_id mun_name mun_name_ascii dept dept_code unit_type unit_type_code ///
      year era vnl_phase                                                                         ///
      ntl_pw_mean ntl_pw_mean_tv ntl_sum ntl_sum_area ntl_sum_lit ntl_sum_res ntl_sum_lit_t        ///
      ntl_sum_gt63 ntl_mean_lit ntl_mean_lit_t                                                     ///
      n_px_lit n_px_lit_t n_px_gt63 n_px_valid n_px_lit_w n_px_lit_t_w n_px_valid_w pw_obs_share   ///
      pop_2024 pop_census pop_census_method pop_wp area_ea_km2 area_geod_km2                       ///
      lit_share lit_share_t ntl_pc ntl_pc_census ntl_pc_wp                                         ///
      nonres_share fire_share gaia_imperv_px flag_light_pc10                                       ///
      ln_ntl_pw_mean ln_ntl_pc ln_ntl_mean_lit ln_lit_share                                        ///
      lnp_ntl_sum lnp_ntl_pw_mean lnp_ntl_pc lnp_ntl_pc_census lnp_ntl_pc_wp lnp_ntl_mean_lit      ///
      lnp_lit_share lnp_ntl_mean_lit_t lnp_lit_share_t                                             ///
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

display as text "CODEBOOK - ntl_popw_bolivia343_dmsplike_annual_panel.dta (version `version')"
display as text "Built by build_bolivia343_dmsplike_panel_dta.do. See DATA_GUIDE.md and METHODS.md for the full documentation."
datasignature confirm
describe, fullnames
notes
char list
codebook, compact
codebook
xtdescribe
xtsum ntl_pw_mean ntl_sum ntl_sum_area ntl_mean_lit lit_share lit_share_t ntl_pc ntl_pc_census lnp_ntl_sum lnp_ntl_pw_mean lnp_ntl_pc_census
tabulate era vnl_phase
tabulate pop_census_method
tabulate dept_code unit_type_code if year == 2024
tabulate anom_shortlist if year == 2024

log close cb_txt
log close cb_smcl
translate "`out'_codebook.smcl" "`out'_codebook.pdf", replace translator(smcl2pdf)
erase "`out'_codebook.smcl"

* ==============================================================================
* 12. Machine-readable variable dictionary
* ==============================================================================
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
