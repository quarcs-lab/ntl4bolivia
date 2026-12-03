* build_bolivia343_dmsplike_panel_dta_notes.do — section 9 of build_bolivia343_dmsplike_panel_dta.do
* (labels, characteristics and notes), kept in its own file because it is long and every number in it is a
* claim (verify_bolivia343_dmsplike_claims.py, DOC-02). Included by the main do-file; never run alone.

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
label variable era             "Instrument: 1 DMSP-OLS (1992-2013), 2 VIIRS-derived (2014-2024)"
label variable vnl_phase       "VNL phase: 0 DMSP years, 1 = 2014-2016, 2 = 2017-2024"
label variable ntl_pw_mean     "Population-weighted mean DN (fixed 2024 weights)"
label variable ntl_pw_mean_tv  "Population-weighted mean DN, weights of the same year (2015-2024)"
label variable ntl_sum         "Total light: DN summed over pixels with DN > 0 (DN x pixels)"
label variable ntl_sum_area    "Total light, area-weighted: DN x km2 over pixels with DN > 0"
label variable ntl_sum_lit     "Light of lit pixels (DN > 0): equal to ntl_sum here"
label variable ntl_sum_res     "Residential light: ntl_sum on pixels with residents (GHS-POP)"
label variable ntl_sum_lit_t   "Light of strictly lit pixels (DN > 9), DN x pixels"
label variable ntl_sum_gt63    "Light of pixels above DN 63 (the top-coding correction), DN x pixels"
label variable ntl_mean_lit    "Mean DN of lit land (DN > 0) (. if none)"
label variable ntl_mean_lit_t  "Mean DN of strictly lit land (DN > 9) (. if none)"
label variable n_px_lit        "Lit pixels (DN > 0), whole-pixel count"
label variable n_px_lit_t      "Strictly lit pixels (DN > 9), whole-pixel count"
label variable n_px_gt63       "Pixels above DN 63, whole-pixel count"
label variable n_px_valid      "Pixels with a valid observation, whole-pixel count"
label variable n_px_lit_w      "Lit pixels (DN > 0), coverage-weighted pixel-equivalents (93 m grid)"
label variable n_px_lit_t_w    "Strictly lit pixels (DN > 9), coverage-weighted (93 m grid)"
label variable n_px_valid_w    "Observed pixels, coverage-weighted pixel-equivalents (93 m grid)"
label variable pw_obs_share    "Share of the unit's population on observed pixels (0-1)"
label variable pop_2024        "Population 2024, WorldPop R2025A, native 93 m sum (fixed, all years)"
label variable pop_census      "Population, census-based, interpolated to 1 July (INE 1992-2024)"
label variable pop_census_method "How pop_census was obtained for this year"
label variable pop_wp          "Population, WorldPop R2025A of this year, native 93 m sum (2015-2024)"
label variable area_ea_km2     "Land area km2, equal-area ESRI:102033 (source; use for densities)"
label variable area_geod_km2   "Area km2, Earth Engine geodesic (0.25-0.41% above area_ea_km2)"
label variable lit_share       "Lit share of the unit's land (DN > 0) = n_px_lit_w / n_px_valid_w"
label variable lit_share_t     "Strictly lit share (DN > 9) = n_px_lit_t_w / n_px_valid_w"
label variable nonres_share    "Share of light on pixels with no residents (GHS-POP), light grid"
label variable fire_share      "Upper bound: share of light on night-fire pixels, 2014-2024"
label variable gaia_imperv_px  "Impervious surface, GAIA pixel-equivalents (~30 m), 1992-2018"
label variable flag_light_pc10 "Light per census person above 10x the national level of the year"
label variable ntl_pc          "Total light per person, fixed 2024 pop = ntl_sum / pop_2024"
label variable ntl_pc_census   "Total light per person, census pop = ntl_sum / pop_census"
label variable ntl_pc_wp       "Total light per person, WorldPop of the year = ntl_sum / pop_wp"
label variable ln_ntl_pw_mean  "ln(ntl_pw_mean + eps), eps in char epsilon (detectors, not growth)"
label variable ln_ntl_pc       "ln(ntl_pc + eps), eps in char epsilon (not for growth)"
label variable ln_ntl_mean_lit "ln(ntl_mean_lit + eps), eps in char epsilon (detectors)"
label variable ln_lit_share    "ln(lit_share + eps), eps in char epsilon (detectors, not growth)"
label variable lnp_ntl_sum     "ln(ntl_sum), . if 0 (use for growth rates)"
label variable lnp_ntl_pw_mean "ln(ntl_pw_mean), . if 0 (use for growth rates)"
label variable lnp_ntl_pc      "ln(ntl_pc), . if 0 (use for growth rates)"
label variable lnp_ntl_pc_census "ln(ntl_pc_census), . if 0 (use for growth rates)"
label variable lnp_ntl_pc_wp   "ln(ntl_pc_wp), . if 0 or outside 2015-2024"
label variable lnp_ntl_mean_lit "ln(ntl_mean_lit), . if no lit pixel"
label variable lnp_lit_share   "ln(lit_share), . if 0 (use for growth rates)"
label variable lnp_ntl_mean_lit_t "ln(ntl_mean_lit_t), . if no strictly lit pixel"
label variable lnp_lit_share_t "ln(lit_share_t), . if 0"
label variable anom_n          "Anomaly flags at this unit-year (all types)"
label variable anom_n_cand     "Anomaly flags not explained by any context tag ('candidate')"
label variable anom_n_spike    "Anomaly flags: one-year spikes and dips"
label variable anom_n_break    "Anomaly flags: level shifts and trend changes"
label variable anom_n_spatial  "Anomaly flags: spatial outliers (LISA HL/LH, out of line)"
label variable anom_corrob     "Max # of the 4 measures flagging within +/-1 year (0 = no flag)"
label variable anom_shortlist  "Unit on the shortlist of corroborated candidates (both eras)"

* --- units and sources, as characteristics ---
foreach v in ntl_pw_mean ntl_pw_mean_tv ntl_mean_lit ntl_mean_lit_t {
    char `v'[units] DN (digital number, DMSP-like scale; the top-coding correction puts values above 63)
}
foreach v in ntl_sum ntl_sum_lit ntl_sum_res ntl_sum_lit_t ntl_sum_gt63 {
    char `v'[units] DN x pixels (sum of pixel DN)
}
char ntl_sum_area[units] DN x km2 (DN x pixel area, summed)
foreach v in ntl_pc ntl_pc_census ntl_pc_wp {
    char `v'[units] DN x pixels per person
}
foreach v in n_px_lit n_px_lit_t n_px_gt63 n_px_valid {
    char `v'[units] pixels (30 arc-seconds: about 922 m N-S x 855-915 m E-W in Bolivia), whole-pixel count
}
foreach v in n_px_lit_w n_px_lit_t_w n_px_valid_w {
    char `v'[units] pixel-equivalents (each light pixel split into 93 m cells; the cells inside the unit counted)
}
foreach v in pw_obs_share lit_share lit_share_t nonres_share fire_share {
    char `v'[units] share (0-1)
}
char gaia_imperv_px[units] pixel-equivalents of GAIA's ~30 m grid (proportional to impervious area)
foreach v in pop_2024 pop_census pop_wp {
    char `v'[units] persons
}
char area_ea_km2[units] km2
char area_geod_km2[units] km2
foreach v in ntl_pw_mean ntl_pw_mean_tv ntl_sum ntl_sum_area ntl_sum_lit ntl_sum_lit_t ntl_sum_gt63 ntl_mean_lit ntl_mean_lit_t n_px_lit n_px_lit_t n_px_gt63 n_px_valid n_px_lit_w n_px_lit_t_w n_px_valid_w pw_obs_share {
    char `v'[source] Chiovelli et al. (2026) harmonized DMSP-like series (bloomtopcode_fix, Zenodo doi:10.5281/zenodo.20558766), reduced by ntl-popweighted-bolivia-adm3-dmsp-like.js (v1.0)
}
char pop_2024[source] WorldPop Global2 R2025A, 2024, Bolivia raster (WorldPop/GP/100m/R2025A/v1/pop), native grid
char pop_wp[source] WorldPop Global2 R2025A of each year 2015-2024, native grid (pop_bolivia343_wpr2025a_2015_2024.csv)
char ntl_sum_res[source] ntl_sum and nonres_share (bolivia343_dmsplike_light_diagnostics.csv)
char nonres_share[source] GHS-POP R2023A (JRC/GHSL/P2023A/GHS_POP, nearest 5-year epoch) x the annual DN composite; bolivia343_dmsplike_light_diagnostics.csv
char fire_share[source] NASA VNP14A1 v002 (night detections) x the annual DN composite; bolivia343_dmsplike_light_diagnostics.csv
char gaia_imperv_px[source] GAIA v10 (Tsinghua/FROM-GLC/GAIA/v10, Gong et al. 2020); bolivia343_dmsplike_light_diagnostics.csv
char flag_light_pc10[source] ntl_sum and pop_census
char pop_census[source] INE Censo de Poblacion y Vivienda 1992, 2001, 2012, 2024 (bolivia343_population_annual_census.csv)
char area_ea_km2[source] SDSN Bolivia (2025) Limites Municipales, field area_km2 (ESRI:102033)
char area_geod_km2[source] Earth Engine geometry.area(maxError 30 m) of the reduced polygon
foreach v in anom_n anom_n_cand anom_n_spike anom_n_break anom_n_spatial anom_corrob anom_shortlist {
    char `v'[source] bolivia343_dmsplike_anomalies.csv, from bolivia343_dmsplike_space_time_anomalies.ipynb
}
char lit_share[formula] n_px_lit_w / n_px_valid_w (lit = DN > 0)
char lit_share_t[formula] n_px_lit_t_w / n_px_valid_w (strictly lit = DN > 9)
char ntl_pc[formula] ntl_sum / pop_2024
char ntl_pc_census[formula] ntl_sum / pop_census
char ntl_pc_wp[formula] ntl_sum / pop_wp
char ntl_sum_res[formula] ntl_sum x (1 - nonres_share); 0 if ntl_sum = 0
char flag_light_pc10[formula] ntl_pc_census > 10 x (sum of ntl_sum / sum of pop_census over the 343 units, same year)
char era[formula] 1 if year <= 2013; 2 if year >= 2014
char vnl_phase[formula] 0 if year <= 2013; 1 if 2014-2016; 2 if 2017-2024
char ntl_mean_lit[formula] ntl_sum_lit / n_px_lit_w (lit = DN > 0)
char ntl_mean_lit_t[formula] ntl_sum_lit_t / n_px_lit_t_w (strictly lit = DN > 9)
char pop_census[formula] P(t) = P(c0) x (P(c1)/P(c0))^((t - c0)/(c1 - c0)), t = 1 July, c = census dates

* --- variable notes: construction, units, missing values (every number measured on the delivered panel) ---
notes mun_id: The INE 2024 code (ine_mun_id) as a number, unique for each of the 343 units; use it with xtset. format %06.0f shows the leading zero.
notes geo_id: SDSN Bolivia 2025 key BO-dd-pp-mm (SDSN department order, not INE order). The boundary GeoJSON and Shapefile carry the same geo_id: merge the geometry on it.
notes ine_mun_id: Official INE Censo 2024 municipio/TIOC code, 6-digit text with leading zero (IDEP 2 + IPROV 2 + IMUN 2). Use it to join INE 2024 census tables. Keep it a string. CAUTION: INE's older (1992/2001/2012 online) code list numbers seven units differently (four around Lake Titicaca, three in Santa Cruz): join older INE tables by name, or use bolivia343_census_benchmarks.csv (METHODS 2.4).
notes mun_name: Eight names are shared by 17 units, each time in different departments (San Pedro x3, El Puente, Entre Rios, San Javier, San Lorenzo, San Ramon, Santa Rosa, Totora): a name is a label, never a key.
notes dept_code: INE department code taken from the first two digits of ine_mun_id; the build asserts that it matches dept everywhere.
notes unit_type_code: From the source field unit_type, corrected once from INE's list: 335 municipalities, 5 indigenous autonomies built on a municipality, 3 TIOCs. Uru Chipaya (040903) carries no label in its name and is typed indigenous_autonomy from INE's list, as in the VIIRS-like panel.
notes era: Chiovelli et al. (2026, section 1). 1992-2013: DMSP-OLS annual composites (Li et al. 2020's inter-calibrated series), with blooming removed and top-coded pixels (DN >= 55) replaced by truncated-Pareto draws assigned by rank. 2014-2024: EOG's annual VIIRS (VNL v2, average_masked) turned into DMSP-like digital numbers by an extremely randomised trees model trained on 2013. Two instruments. Nationally the switch is a composition shift: total light +0.24% into 2014, but lit share +26.6% and mean lit DN x0.79. The pre-registered gate on total light did not fire, so nothing was bridged (AUDIT.md PT2); the national total is continuous, but unit totals shift by brightness, and the lit measures are not comparable across 2013->2014.
notes ntl_pw_mean: Sum over the unit's 93 m WorldPop cells of pop x the DN of the light pixel that holds the cell, divided by the sum of pop: how bright the night is where the 2024 population lives, in digital numbers. Dark populated cells count as 0. Weight fixed at 2024 in every year (Laspeyres-type): it cannot see migration; ntl_pw_mean_tv uses each year's own weight, 2015-2024.
notes ntl_sum: Sum of DN over pixels with DN > 0 (all positive light), on WorldPop's 93 m sub-grid: each 30-arc-second light pixel is split into the 93 m cells it contains, and a unit takes the cells it covers, coverage-weighted at its boundary. Extensive: it adds up across units. Equal to 0 in 4,876 unit-years with no light at all, 3,828 of them in the DMSP years. Units: DN x pixels, not radiance.
notes ntl_sum_area: Sum over pixels with DN > 0 of DN x area (km2), on the same 93 m cells. Removes the latitude tilt of ntl_sum; growth rates are practically identical.
notes ntl_sum_lit: Equal to ntl_sum in this panel: lit means DN > 0, which is all positive light. Kept so that the variable list matches the VIIRS-like panel's.
notes ntl_sum_lit_t: The light of strictly lit pixels, DN > 9 (DN >= 10), on the 93 m sub-grid. The stricter threshold was chosen by the pre-registered test PT1 (AUDIT.md section 3): no threshold from 1 to 10 passed all three conditions (the national lit-area change inside its placebo interval, the same in all but two evaluated departments, and the national number of lit units inside its interval), so the frozen fallback picked 9, the threshold with the smallest standardised national change (|z| = 0.04). It does not resolve the switch.
notes ntl_sum_gt63: The light of pixels above DN 63, the sensor's saturation: their values come from the authors' top-coding correction (truncated-Pareto draws assigned by rank, Chiovelli et al. 2026 section 1.1.2), not from an observation. Its share of ntl_sum says how much of a unit's light is modelled rather than measured.
notes ntl_mean_lit: ntl_sum_lit / n_px_lit_w, the mean DN of the lit land (DN > 0). Missing (.) in 4,891 unit-years where no lit pixel touches the unit (n_px_lit = 0). It falls at the 2013->2014 switch (national mean lit DN x0.79), when dim pixels dark in 2013 are lit in 2014 and enter the mean.
notes ntl_mean_lit_t: ntl_sum_lit_t / n_px_lit_t_w, the mean DN of the strictly lit land (DN > 9). Missing (.) in 8,794 unit-years where no strictly lit pixel touches the unit.
notes n_px_lit: Whole-pixel count of light pixels with DN > 0 touching the unit, on the 30-arc-second light grid: a pixel counts once even if only a sliver lies inside. Use n_px_lit_w for shares and means.
notes n_px_valid: Whole-pixel count of light pixels with a valid observation; every unit-year is observed.
notes n_px_lit_w: Coverage-weighted count of lit pixels (DN > 0), in light-pixel equivalents on the 93 m sub-grid.
notes n_px_valid_w: Coverage-weighted count of observed pixels, in light-pixel equivalents on the 93 m sub-grid. Constant within a unit.
notes pw_obs_share: Population on observed pixels / pop_2024. Equal to 1 in every unit-year of this panel.
notes pop_2024: Sum of WorldPop R2025A 2024 (Bolivia raster, building-constrained, adjusted to UN totals) over the unit's 93 m cells, on WorldPop's native grid. National total 12,326,588.92, 8.5% above the 2024 census count (11,365,333). Identical to the VIIRS-like panel's. It is the DENOMINATOR of ntl_pw_mean.
notes pop_census: INE census counts (1992, 2001, 2012, 2024) on the 343 units, interpolated geometrically between census dates and evaluated at 1 July (METHODS 2.4).
notes pop_census_method: 1 = interpolated between two census dates (1992-2023); 2 = 2024, 100 days after the last census, extrapolated at the 2012-2024 rate.
notes pop_wp: WorldPop R2025A of that year on its native grid, like pop_2024 (pop_wp = pop_2024 in 2024, asserted). Missing outside 2015-2024. Never splice with pop_census.
notes area_ea_km2: Land area from the source boundary file (ESRI:102033 equal-area). Lakes and salt flats belong to no unit. Use this area for densities.
notes area_geod_km2: Earth Engine's geodesic area of the polygon it reduced over, 0.25-0.41% above area_ea_km2 on every unit. Do not mix the two areas in one density.
notes lit_share: n_px_lit_w / n_px_valid_w with lit = DN > 0, on the 93 m sub-grid: the share of the unit's land that is lit. It jumps at the 2013->2014 switch, when dim pixels dark in 2013 (DMSP) are lit in 2014 (VIIRS-derived; AUDIT.md PT1): compare levels within an era.
notes lit_share_t: n_px_lit_t_w / n_px_valid_w with strictly lit = DN > 9. Less affected by the switch nationally, but not free of it (AUDIT.md PT1).
notes ntl_pc: ntl_sum / pop_2024: light per person with the FIXED 2024 population. Its time shape is exactly ntl_sum's.
notes ntl_pc_census: ntl_sum / pop_census: light per person with a population that changes every year (census-based).
notes ntl_pc_wp: ntl_sum / pop_wp: light per person with WorldPop of the same year, 2015-2024 only.
notes ln_ntl_pw_mean: ln(ntl_pw_mean + eps), eps = 0.1 x median positive ntl_pw_mean over the panel (char epsilon). Built for the anomaly detectors; use lnp_ntl_pw_mean for growth.
notes ln_ntl_pc: ln(ntl_pc + eps), eps = 0.1 x median positive ntl_pc (char epsilon). For growth use lnp_ntl_pc. Not an input of the anomaly detectors: per person they use census population, while ntl_pc divides by the 2024 WorldPop weight, which is not credible unit by unit (QUALITY.md).
notes ln_ntl_mean_lit: ln(ntl_mean_lit + eps), eps = 0.1 x median positive ntl_mean_lit (char epsilon). Missing where ntl_mean_lit is missing.
notes ln_lit_share: ln(lit_share + eps), eps = 0.1 x median positive lit_share (char epsilon). For growth use lnp_lit_share.
notes lnp_ntl_sum: ln(ntl_sum); missing in the 4,876 dark unit-years. Pure logs drop zeros, which are concentrated in the DMSP years' dim units: state the sample when reporting growth.
notes anom_n: Count of distinct (measure x anomaly kind) flags at this unit-year in bolivia343_dmsplike_anomalies.csv, over the 4 measures ntl_pw_mean, ntl_pc_census, ntl_mean_lit, lit_share and the windows 1992-2024, 1992-2013, 2014-2024. A flag found in several windows counts once. anom_n = anom_n_spike + anom_n_break + anom_n_spatial.
notes anom_n_cand: Flags not explained by any context tag: switch (2013-2015), sensor-2009 (2008-2011), system-step (2016-2018), dark/zero, low-signal, small-unit, window-edge.
notes anom_corrob: For the flags at this unit-year: the largest number of the 4 measures that flag the same unit within +/-1 year. 0 if there is no flag.
notes anom_shortlist: Time-invariant. 1 for the units with at least one candidate flag that 3 or more measures corroborate, in either era (both are observations): the notebook's shortlist to ground-truth first.
notes ntl_pw_mean_tv: The population-weighted mean with each year's own WorldPop R2025A weight, 2015-2024 (missing before 2015). Equal to ntl_pw_mean in 2024 (the same raster, asserted).
notes ntl_sum_res: Residential light = ntl_sum x (1 - nonres_share): the part of the light on pixels where GHS-POP places residents. 0 where ntl_sum = 0; missing where the share is undefined although ntl_sum > 0.
notes nonres_share: Share of the unit's light on light-grid pixels with no residents in GHS-POP R2023A (nearest 5-year epoch; fewer than 0.5 persons per 30-arc-second pixel): gas fields, mines, industry, transport, and glow on empty pixels beside towns. Nationally 6.9% in 1992, 7.5% in 2013 and 12.8% in 2024, its peak (AUDIT.md PT5: material). Measured on the 30-arc-second light grid. Missing where the unit has no light on that grid.
notes fire_share: 2014-2024: the share of the unit's light (light grid) on pixels with at least one NIGHT fire detection that year (NASA VNP14A1 v002, dilated one light pixel). An UPPER BOUND: the series' VIIRS input (EOG VNL v2 average_masked) already removes fires, and a pixel that saw one fire also carries its town's light: nationally 9.3-17.2% of light by this bound (AUDIT.md PT4: not excluded). Missing before 2014 and where the unit has no light on the light grid.
notes vnl_phase: 0 = 1992-2013 (DMSP, no VNL input); 1 = 2014-2016; 2 = 2017-2024. In January 2017 the series' VIIRS input (EOG's VNL v2) steps up, as in the VIIRS-like panel: the dimmest fifth's population-weighted mean rises a median 0.242 log points into 2017 and its lit share 0.387, both outside the prediction intervals of the other VIIRS-derived years (AUDIT.md VT-F). Nothing is adjusted: control for vnl_phase in VIIRS-derived-era work.
notes gaia_imperv_px: 1992-2018: GAIA v10 impervious surface inside the unit, in pixel-equivalents of GAIA's ~30 m grid. Missing after 2018.
notes flag_light_pc10: 1 where light per census person (ntl_pc_census) exceeds ten times the national level of the same year: 25 unit-years in 5 units. A robustness flag for per-person work.

* --- dataset label, notes and characteristics ---
label data "Bolivia 343: pop-weighted DMSP-like nighttime lights 1992-2024, v1.0"
notes _dta: CONTENT. Long panel of nighttime light in DMSP-like digital numbers for Bolivia's 343 municipalities / TIOCs (INE Censo 2024 list), one row per unit-year, 1992-2024 (343 x 33 = 11,319 rows, strongly balanced). xtset mun_id year. Version `version'.
notes _dta: CITE THE PANEL AS: Mendez, C. (2026). Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992-2024 [data set, version 1.0]. Nagoya University. LICENSE: CC BY 4.0; users must also respect the terms of the sources. Full references: references.bib; data and methods text: METHODS.md.
notes _dta: SOURCE 1 (LIGHTS): Chiovelli, G., Michalopoulos, S., Papaioannou, E. and Regan, T. (2026). Illuminating the Global South. The Economic Journal, doi:10.1093/ej/ueaf134. Data: Harmonized Nighttime Lights, 1992-2025, file bloomtopcode_fix, Zenodo doi:10.5281/zenodo.20558766 (CC BY 4.0). 30 arc-seconds, digital numbers.
notes _dta: SOURCE 2 (POPULATION): WorldPop Global2 R2025A (Earth Engine WorldPop/GP/100m/R2025A/v1/pop), Bolivia raster, building-constrained, on its native 3-arc-second grid: 2024 for the fixed weight, each year 2015-2024 for pop_wp and ntl_pw_mean_tv. INE Censos de Poblacion y Vivienda 1992, 2001, 2012, 2024 for pop_census. SOURCE 3 (BOUNDARIES): SDSN Bolivia (2025), Limites Municipales Bolivia 2025, 343 units matching the INE Censo 2024 codes.
notes _dta: ERAS: 1992-2013 DMSP-OLS (de-bloomed, top-coding corrected); 2014-2024 VIIRS turned into DMSP-like values by a model trained on 2013. Variable era encodes this. The switch changes lit area much more than total light (AUDIT.md PT1, PT2).
notes _dta: CONSTRUCTION: Google Earth Engine, ntl-popweighted-bolivia-adm3-dmsp-like.js v1.0 (repository gee, exports/ntl-popweighted-bolivia-adm3-dmsp-like/), a configuration fork of the VIIRS-like panel's script (version 3.1). Per year, two pinned reductions, each passing a raster's own projection and no metre scale: on the 30-arc-second light grid, the whole-pixel counts; on WorldPop's 3-arc-second grid, each 93 m cell reading the DN of the light pixel that holds it, the population-weighted means and every light sum and coverage-weighted count. Lit = DN > 0; strictly lit = DN > 9. Population zero-filled outside the raster.
notes _dta: GEOMETRY: not included. Merge on geo_id with ntl_popw_bolivia343_annual_boundaries.geojson (UTF-8), the VIIRS-like panel's boundary file, copied unchanged (it carries geo_id, ine_mun_id, names, pop and both areas).
notes _dta: CREDIBILITY (METHODS.md section 5, bolivia343_dmsplike_validation.ipynb): levels and growth are benchmarked against INE census population, household electricity and a household asset index, SDSN Bolivia's Atlas ODS 2026 and INE department GDP, with province-clustered standard errors and Holm adjustments, under rules pre-registered in AUDIT.md section 1.
notes _dta: BUILT BY build_bolivia343_dmsplike_panel_dta.do from ntl_popw_bolivia343_dmsplike_annual_panel.csv, bolivia343_population_annual_census.csv, pop_bolivia343_wpr2025a_2015_2024.csv, bolivia343_dmsplike_light_diagnostics.csv and bolivia343_dmsplike_anomalies.csv; cross-checked by check_bolivia343_dmsplike_panel_dta.py. Analyst documentation: DATA_GUIDE.md.
notes _dta: QUALITY AND REPLICATION: QUALITY.md, CLAIMS.md (every number in the documentation recomputed by verify_bolivia343_dmsplike_claims.py), REPLICATION.md, DECISIONS.md, AGENTS.md, AUDIT.md (the pre-registered tests, their results, and the cold read).
notes _dta: VERSIONS: 1.0 (2026-12-03) first release. Details: CHANGELOG.md.

char _dta[title]    Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992-2024
char _dta[version]  `version'
char _dta[author]   Carlos Mendez, Nagoya University
char _dta[license]  CC BY 4.0
char _dta[builder]  build_bolivia343_dmsplike_panel_dta.do
