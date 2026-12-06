* build_panel_dta.do: the Stata file and codebook of one NTL4Bolivia dataset.
*
* Run by pipelines/stata/build_dta.py, never by hand: the wrapper makes a scratch folder holding
*   panel.csv   the dataset's panel (datasets/<id>/data/panel.csv)
*   labels.do   variable labels, formats, value labels and notes (from pipelines/docs/variables.yaml)
*   meta.do     the dataset label and the dataset notes
* runs  stata -b do build_panel_dta.do  in it, deletes Stata's batch log at once (it carries the
* licence's serial number), checks the codebook text for absolute paths, and moves
*   panel.dta      Stata 14+ format (118), xtset mun_id year (a monthly dataset: xtset mun_id ym, ym = the
*                  Stata monthly date of year and month, %tm)
*   codebook.pdf   describe, notes and codebook, from an SMCL log opened with nomsg (no path, no date)
* to datasets/<id>/data/.

version 17
clear all
set more off
set linesize 120

import delimited using "panel.csv", varnames(1) case(preserve) encoding("utf-8") stringcols(_all) clear
* every column arrives as text: the four text columns stay so; the rest become numbers (double, then
* compress keeps them exact)
* a monthly dataset (a column month) also keeps its text key period, and gains ym
local text "geo_id ine_mun_id mun_name dept"
local t year
capture confirm variable month
if !_rc local text "`text' period"
ds `text', not
destring `r(varlist)', replace
generate long mun_id = real(ine_mun_id)
order mun_id
assert !missing(mun_id)
capture confirm variable month
if !_rc {
    generate int ym = ym(year, month)
    order mun_id ym
    assert !missing(ym)
    local t ym
}

do labels.do
do meta.do

compress
sort mun_id `t'
xtset mun_id `t'
isid mun_id `t'

* the codebook, before the file is saved (so describe names no file)
log using "codebook.smcl", replace smcl name(cb) nomsg
describe
notes _dta
notes
codebook, compact
codebook
log close cb
log using "codebook_text.log", replace text name(cbt) nomsg
describe
notes
codebook
log close cbt
translate "codebook.smcl" "codebook.pdf", replace translator(smcl2pdf)
erase "codebook.smcl"

saveold "panel.dta", version(14) replace
