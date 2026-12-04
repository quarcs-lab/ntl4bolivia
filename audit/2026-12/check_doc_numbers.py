"""C-3: every number the 2026-12 audit wrote into the documents, checked against the result it comes from.

Each check names a document, the exact text the document must contain, and the values (from
`results/*.json` or a package's `outputs/validation/*.json`) that the text's numbers are formatted
from. A check fails if the formatted text is not in the document, so a number that drifts from its
source, or a document edited without its source, is caught.

    uv run python check_doc_numbers.py        # exit 0 = every check passes
"""
import json
import sys

from lib import DL, HERE, ROOT, VL

R = HERE / 'results'
MINUS = '−'


def j(path):
    return json.loads(path.read_text(encoding='utf-8'))


def num(x, nd=2, sign=False, pct=False):
    """Format like the documents: Unicode minus, optional sign, `nd` decimals, optional ×100."""
    x = x * 100 if pct else x
    s = f'{abs(x):.{nd}f}'
    if x < 0 and float(s) != 0:
        return MINUS + s
    return ('+' + s) if sign else s


r = {k: j(R / f'{k}.json') for k in ('a1_intervals', 'a2_backtest_viirs', 'a3_shrinkage', 'a6_fifths_rtm', 'b2b3_link_errors',
                                     'b4_benchmark', 'b5_range_tests', 'v_r1_blur', 'v_r1_misc', 'v_r2_links', 'a7_ee_vcm')}
a1, a2, a3, b2, b4, blur, misc, r2 = (r[k] for k in ('a1_intervals', 'a2_backtest_viirs', 'a3_shrinkage', 'b2b3_link_errors',
                                                    'b4_benchmark', 'v_r1_blur', 'v_r1_misc', 'v_r2_links'))
VM, VR, DM, DR = VL / 'METHODS.md', VL / 'README.md', DL / 'METHODS.md', DL / 'README.md'
lc = misc['LC1_by_task_target']
inf = a1['viirs_S']['by_fifth']
holm = b4['unit_bootstrap_holm']["d_asset:B'"]
clus = b4['province_cluster_bootstrap_Bprime_minus_raw']['d_asset']
dec = b4['decomposition']['d_asset']
alt = b4['alternative_controls']['d_asset']
cm = misc['CM1']
q1 = misc['Q1_change_2001_2011']
wb = misc['window_bounds']
pk, f3, nd = blur['package_1e-9'], blur['fft_1e-3'], blur['ndimage_4sigma']
reml, rob = a3['viirs_S']['tau2_by_group_reml'], a3['viirs_S']['tau2_by_fifth_robust']
b3b = b2['B3b_anchor_noise_viirs_identified']
ds, dp = a1['dmsp_S'], a1['dmsp_PW']
F2 = r2['F2_national_log_growth']

CHECKS = [
    # VIIRS-like: LC-1 by task, backtest, inflation factors (METHODS §8.4, §11; README)
    (VM, f"coverage is {num(lc['test:2011']['coverage'], 1, pct=True)} %, below the bar"),
    (VM, f"coverage is {num(lc['test:2010']['coverage'], 1, pct=True)} %."),
    (VM, f"covered {num(a2['truth=posterior']['held_out_origins']['pooled'], 1, pct=True)} % of the truths (Q5: "
         f"{num(a2['truth=posterior']['held_out_origins']['by_fifth_group']['Q5_identified']['coverage'], 0, pct=True)} %)"),
    (VM, f"by {num(a1['viirs_S']['inflation_for_95'])} overall, and by {num(inf['1']['inflation_for_95'])}, {num(inf['2']['inflation_for_95'])}, "
         f"{num(inf['3']['inflation_for_95'])}, {num(inf['4']['inflation_for_95'])} and {num(inf['5']['inflation_for_95'])} in Q1..Q5"),
    (VM, f"needs about {num(a1['viirs_PW']['inflation_for_95'], 1)} times the half-width overall, {num(a1['viirs_PW']['by_fifth']['1']['inflation_for_95'], 1)} in Q1 "
         f"and {num(a1['viirs_PW']['by_fifth']['2']['inflation_for_95'], 1)} in Q2"),
    (VM, f"(s.d. across tasks {num(min(b2['viirs_fifth_median_err_sd_across_tasks'].values()))}–{num(max(b2["viirs_fifth_median_err_sd_across_tasks"].values()))} by fifth)"),
    # VIIRS-like: benchmark (METHODS §8.5; README)
    (VM, f"Holm correction the asset difference has p = {num(holm['p_holm'])} (bootstrap p {num(holm['p_boot'], 3)}; province-cluster bootstrap\n"
         f"  p {num(clus['p_boot'], 3)}, CI [{num(clus['ci'][0], 3, True)}, {num(clus['ci'][1], 3, True)}])"),
    (VM, f"gives r = {num(dec['emulator_only'], 3)}"),
    (VM, f"(the reconstruction alone) {num(dec['recon_only_2001_2011'], 3)}. The V\\* correction alone does not help ({num(dec['vstar_only'], 3)})."),
    (VM, f"never reaches B′'s r ({int(round(dec['permuted_lnL_within_cells']['share_ge_Bprime'] * 999))} of 999)"),
    (VM, f"department fixed effects ({num(alt['B\'_dept_FE'], 3)} against {num(alt['raw_dept_FE'], 3)})"),
    (VR, f"Holm p {num(holm['p_holm'])}"),
    # VIIRS-like: CM-1 (Summary, §8.7; README)
    (VM, f"CI of [{num(cm['diff_ci95'][0], 3)}, {num(cm['diff_ci95'][1], 3, True)}]"),
    (VM, f"closer in {num(cm['share_units_emulator_closer'], 1, pct=True)} % of units and tied in {num(cm['share_tied'], 1, pct=True)} %"),
    (VR, f"(95 % CI of the difference {num(cm['diff_ci95'][0], 3)} … {num(cm['diff_ci95'][1], 3, True)})"),
    # VIIRS-like: grouping, window bounds (§8.6, §8.2)
    (VM, f"the same reconstruction change is {num(q1['pw_2001']['1'], 2, True)} for Q1, and {num(q1['pw_mean_1999_2003']['1'], 2, True)} with the 1999–2003\nmean; with VIIRS 2014 it is {num(q1['pw_2014']['1'])}."),
    (VM, f"raw Q1 upper bound ({num(wb['raw']['1']['max'], 3, True)}) and the raw gradient's\n({num(wb['raw']['gradient']['max'], 3, True)})"),
    (VM, f"they are {num(wb['raw']['1']['max_without_2017_spanning'], 3, True)} and {num(wb['raw']['gradient']['max_without_2017_spanning'], 3, True)}"),
    (VM, f"except Q2's ({num(wb["B'"]['2']['max'], 3, True)},\n2015→2017; {num(wb["B'"]['2']['max_without_2017_spanning'], 3, True)} without)"),
    # VIIRS-like: blur threshold (§5.2, §10 item 4)
    (VM, f"{num(pk['share_pixels_positive_2013'], 0, pct=True)} % of Bolivia's\npixels in 2013 count as D̃ > 0, against {num(f3['share_pixels_positive_2013'], 1, pct=True)} % with a threshold of 10⁻³ DN and "
         f"{num(nd['share_pixels_positive_2013'], 1, pct=True)} % with a kernel\ntruncated at 4σ"),
    (VM, f"is {num(f3['national_hat_2013'] / pk['national_hat_2013'] - 1, 1, pct=True)} % or {num(nd['national_hat_2013'] / pk['national_hat_2013'] - 1, 1, pct=True)} % higher and the test task's national error "
         f"{num(f3['test_2011']['national_rel_err_positive_units'], 0, True, True)} % or {num(nd['test_2011']['national_rel_err_positive_units'], 0, True, True)} % instead of "
         f"{num(pk['test_2011']['national_rel_err_positive_units'], 0, True, True)} %"),
    # VIIRS-like: tau2 by fifth (§10 item 11)
    (VM, f"τ² is {', '.join(num(reml[q]) for q in '1234')} and {num(reml['5'])} for Q1..Q5"),
    (VM, f"robust estimate by fifth gives {', '.join(num(rob[q]) for q in '1234')} and {num(rob['5'])}"),
    (VM, f"excess kurtosis {num(a3['viirs_S']['std_resid']['excess_kurtosis'], 1)}"),
    (VM, f"(s.d. {num(a3['viirs_S']['baseline']['1']['median_sd_prior'])}, where fifth-specific variances give"),
    # VIIRS-like: the 14 units (§10 item 12), anchor noise (§10 item 13)
    (VM, f"median of {num(a1['viirs_A8_unidentified']['vstar2013_zero']['median_rh_2011'])}, against a median\n    of {num(a1['viirs_A8_unidentified']['vstar2013_zero']['median_rh_2013_to_2016_mean'])} "
         f"for their 2013–2016 mean, and {a1['viirs_A8_unidentified']['vstar2013_zero']['n_rh2011_gt_max_vstar_2013_2016']} of the 14"),
    (VM, f"correlates {num(b3b['vstar_growth_2013_2024']['r'])} with its V\\* growth 2013→2024, fading to\n    {num(b3b['vstar_growth_2016_2024']['r'])} for 2016→2024, and "
         f"{num(b3b['dev_2013_from_2014_2016_mean']['r'], 2, True)} with its 2013 deviation"),
    # DMSP-like (METHODS §5.5, §6.3, §8.4, §10; README)
    (DM, f"National growth 2014→2024 is {num(F2['2014_2024']['rh'], 3, True)} log points on the derived scale and {num(F2['2014_2024']['ds'], 3, True)} on\n  the DMSP scale; "
         f"1992→2024 {num(F2['1992_2024']['rh'], 3, True)} and {num(F2['1992_2024']['ds'], 3, True)}"),
    (DR, f"national 2014→2024 {num(F2['2014_2024']['rh'], 2, True)}\n   against {num(F2['2014_2024']['ds'], 2, True)}"),
    (DM, f"Their median |ln L̂| is {num(r2['S']['median_abs_lnLhat_tiny'])}, against {num(r2['S']['median_abs_lnLhat_rest'])} for\nthe rest; the five largest squared residuals hold "
         f"{num(r2['S']['top5_share_of_sum_sq_resid'], 0, pct=True)} % of the sum that sets τ². Without the seven,\nτ² is {num(r2['S']['tau2_without_tiny'])} instead of {num(r2['S']['tau2_all'])}"),
    (DM, f"multiplied by\n  {num(ds['inflation_for_95'])} overall, {num(ds['by_fifth']['1']['inflation_for_95'])} in Q1 and {num(ds['by_fifth']['5']['inflation_for_95'])} in Q5 "
         f"(PW: {num(dp['inflation_for_95'])}; Q1 {num(dp['by_fifth']['1']['inflation_for_95'])})"),
    (DM, f"Moran's I {num(b2['moran_dmsp_shrinkage_resid']['I'])}, p = {num(b2['moran_dmsp_shrinkage_resid']['p_sim'])}"),
    (DM, f"correlates {num(b2['B3_link_vs_covariates_within_fifth'][DL.name]['derived_growth_2014_2024']['r'])} with its derived\n   growth 2014→2024"),
    (DM, f"{r2['S']['units_abs_post_lnL_gt_2']} units have a posterior |ln L| above 2"),
]


def main():
    bad = 0
    for path, text in CHECKS:
        ok = text in path.read_text(encoding='utf-8')
        bad += not ok
        if not ok:
            print(f'MISSING in {path.relative_to(ROOT)}:\n    {text!r}')
    print(f'{len(CHECKS) - bad} of {len(CHECKS)} keyed numbers match their source')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
