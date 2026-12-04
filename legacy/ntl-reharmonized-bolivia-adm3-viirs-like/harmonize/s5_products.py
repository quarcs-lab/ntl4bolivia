"""Step 5: build the products.

The reharmonized municipal series (PREREGISTRATION.md, Amendment 2, product B'):
    2012-2024  S*[i,t]          municipal total of V* (step 2: January-2017 offset removed, common floor)
    1992-2011  R[i,t] x L[i]    reconstruction times the unit's link factor
    ln L^[i] = ln S*[i,2013] - ln S^[i,2013]       (S^: municipal total of the emulated 2013 reconstruction)
    L[i]: empirical-Bayes shrinkage of ln L^ toward fifth + department means (common.shrink), with
          measurement variance sigma2_Q = the emulator's horizon-2 error variance in the unit's
          brightness fifth, robust (1.4826 MAD)^2, on the tuning task (2007 -> 2009).
    95 % interval: R x exp(ln L +- 1.96 sd). Unit-years with R = 0 are missing (flag_rh_missing).
    Reconstruction-scale twin: R for 1992-2011, S* / L for 2012-2024.

v1.1 (Amendment 3): the same construction for the population-weighted mean (WorldPop 2024 weights):
    2012-2024  PW(V*_t); 1992-2011 PW(R_t) x L_pw[i], ln L^_pw = ln PW(V*_2013) - ln PW(R^_2013), with
    sigma2_pw,Q from the emulator's PW errors on the tuning task. Its columns follow v1.0's.

Also built, for the record (outputs/validation/preregistered_products.csv):
    A  (pre-registered)  R for 1992-2011, municipal totals of H(V*) for 2012-2024
    B  (pre-registered)  S* for 2012-2024; R x L_H before, L_H = sum_W S* / sum_W H(V*), W = 2013-2016,
                         shrunk the same way with sigma2 = var_t ln(S*/H) / |W|

Outputs: outputs/panel/ntl_reharmonized_bolivia343_panel.csv and _panel_variables.csv,
         outputs/rasters/ntl_viirslike_vstar_bolivia_{2012..2024}.tif,
         outputs/validation/preregistered_products.csv, links.csv, s5_products.json.
"""
import shutil

import numpy as np
import pandas as pd

from common import (LIT, OUT, PARTIAL, PW, RECON, STEP_YEAR, VAL, VIIRS, WORK, YEARS, Zonal, design, fifths, panel,
                    read, record, shrink, viirs_path)

Z = Zonal()
PWop = PW()
pan = panel()
Q = fifths(pan, Z.geo_id)
info = pan[pan.year == 2011].set_index('geo_id').reindex(Z.geo_id)
dept = info.dept.values
X, xnames = design(Q, dept)
ones = np.ones(Z.mask.size, bool).reshape(read(viirs_path(2013)).shape)

# ---- municipal totals ---------------------------------------------------------------------------
raw, raw_lit_n, raw_lit_s, pw_raw = {}, {}, {}, {}
for y in YEARS:
    x = read(viirs_path(y))
    raw[y], raw_lit_n[y], raw_lit_s[y] = Z.sum(x), Z.count(x > LIT), Z.sum(np.where(x > LIT, x, 0))
    pw_raw[y] = PWop.mean(x)
valid = Z.count(ones)
vs, vs_lit_n, vs_lit_s, hh, pw_vs = {}, {}, {}, {}, {}
for y in VIIRS:
    x = read(WORK / 'vstar' / f'vstar_{y}.tif')
    vs[y], vs_lit_n[y], vs_lit_s[y] = Z.sum(x), Z.count(x > LIT), Z.sum(np.where(x > LIT, x, 0))
    pw_vs[y] = PWop.mean(x)
    hh[y] = Z.sum(read(WORK / 'a' / f'a_{y}.tif'))
rhat13_img = read(WORK / 'emulated' / 'recon_hat_2013.tif')
rhat13 = Z.sum(rhat13_img)
pw_rhat13 = PWop.mean(rhat13_img)
rhat12 = Z.sum(read(WORK / 'emulated' / 'recon_hat_2012.tif'))
R = {y: raw[y] for y in RECON}

# ---- amended B': link through the emulated overlap year ------------------------------------------------
err = pd.read_csv(WORK / 'emulator_unit_errors.csv', dtype={'geo_id': str})
tun = err[(err.task == 'tuning') & (err.horizon == 2)].dropna(subset=['err'])
sig2_Q = {int(q): float((1.4826 * np.median(np.abs(g.err - g.err.median()))) ** 2) for q, g in tun.groupby('fifth')}
ok = (vs[2013] > 0) & (rhat13 > 0)
lnL_hat = np.where(ok, np.log(np.where(ok, vs[2013], 1)) - np.log(np.where(ok, rhat13, 1)), np.nan)
s2 = np.array([sig2_Q[q] for q in Q])
sh = shrink(lnL_hat, s2, X)
print(f"B' link: {ok.sum()} identified of {Z.n}; tau2 {sh['tau2']:.3f}; sigma2_Q { {q: round(v, 3) for q, v in sig2_Q.items()} }")

# diagnostics of the unshrunk link (reported): spread by fifth, and agreement with the link one could
# have taken through 2012 instead (2012 is a partial year on the VIIRS side: April-December)
ok12 = (vs[2012] > 0) & (rhat12 > 0) & ok
with np.errstate(divide='ignore', invalid='ignore'):
    d12 = (np.log(vs[2012]) - np.log(rhat12) - lnL_hat)[ok12]
iqr = lambda a: float(np.subtract(*np.percentile(a, [75, 25])))
link_diag = dict(raw_median_by_fifth={int(q): float(np.median(lnL_hat[ok & (Q == q)])) for q in range(1, 6)},
                 raw_iqr_by_fifth={int(q): iqr(lnL_hat[ok & (Q == q)]) for q in range(1, 6)},
                 via_2012_minus_via_2013=dict(n=int(ok12.sum()), median=float(np.median(d12)),
                                              mad=float(np.median(np.abs(d12 - np.median(d12))))),
                 units_vstar2013_zero=int((vs[2013] == 0).sum()), units_emulated2013_zero=int((rhat13 == 0).sum()),
                 units_recon2011_zero=int((R[2011] == 0).sum()))

# ---- v1.1 (Amendment 3): the population-weighted link -------------------------------------------------
tun_pw = err[(err.task == 'tuning') & (err.horizon == 2)].dropna(subset=['err_pw'])
sig2_pw_Q = {int(q): float((1.4826 * np.median(np.abs(g.err_pw - g.err_pw.median()))) ** 2) for q, g in tun_pw.groupby('fifth')}
okp = (pw_vs[2013] > 0) & (pw_rhat13 > 0)
lnLpw_hat = np.where(okp, np.log(np.where(okp, pw_vs[2013], 1)) - np.log(np.where(okp, pw_rhat13, 1)), np.nan)
s2pw = np.array([sig2_pw_Q[q] for q in Q])
shP = shrink(lnLpw_hat, s2pw, X)
print(f"PW link: {okp.sum()} identified of {Z.n}; tau2 {shP['tau2']:.3f}; sigma2_pw,Q { {q: round(v, 3) for q, v in sig2_pw_Q.items()} }")

# ---- pre-registered B: link through H, window 2013-2016 -------------------------------------------------
W = [2013, 2014, 2015, 2016]
okH = np.all([(vs[t] > 0) & (hh[t] > 0) for t in W], axis=0)
with np.errstate(divide='ignore', invalid='ignore'):
    lr = np.stack([np.log(vs[t]) - np.log(hh[t]) for t in W], axis=1)
    lnLH_hat = np.where(okH, np.log(sum(vs[t] for t in W)) - np.log(sum(hh[t] for t in W)), np.nan)
s2H = np.where(okH, np.maximum(np.nanvar(lr, axis=1, ddof=1) / len(W), 1e-4), 1.0)
shH = shrink(lnLH_hat, s2H, X)

# ---- the variables dictionary (one row per panel column, in order) ------------------------------------
U = 'nW/cm2/sr x pixels'
DICT = [
    ('geo_id', 'SDSN 2025 unit key BO-dd-pp-mm', '', '', 'As in the published panel; merge key to its boundary files.'),
    ('ine_mun_id', 'INE 2024 census code (6-digit text, leading zero)', '', '', 'As in the published panel. Keep it a string.'),
    ('mun_name', 'Municipality / TIOC name', '', '', 'As in the published panel.'),
    ('dept', 'Department', '', '', ''),
    ('unit_type', 'Unit type (source string)', '', '', ''),
    ('year', 'Year', '', '', '1992-2024.'),
    ('era', 'Light-source era: 1 reconstruction (1992-2011), 2 VIIRS (2012-2024)', '', '', 'Era 1: Cheng et al. (2026) reconstruction from DMSP-OLS, re-expressed on the VIIRS scale by the link (METHODS 7). Era 2: VIIRS after the step-2 corrections.'),
    ('viirs_phase', 'VIIRS phase: 0 none, 1 = 2012-2016, 2 = 2017-2024', '', '', 'The January 2017 step is removed from ntl_sum_rh as an additive offset (METHODS 4); a residual remains for the dimmest fifth (V-1).'),
    ('partial_year', '1992 or 2012: April-December mean', '', '', 'Growth into or out of a partial year mixes seasons; avoid in growth windows.'),
    ('fifth_2011', 'Brightness fifth, 1 (dimmest) to 5, from the published 2011 ntl_pw_mean', '', 'quintile of rank(ntl_pw_mean 2011)', 'The grouping used by every test (PREREGISTRATION, common definitions).'),
    ('ntl_sum_rh', 'Reharmonized total light, VIIRS scale', U,
     '2012-2024: sum of V*; 1992-2011: R x exp(link_ln)',
     'The product of this pipeline (B-prime). One scale for all 33 years. Missing where the reconstruction is 0 (flag_rh_missing).'),
    ('ntl_sum_rh_lo', 'Lower 95 % bound of ntl_sum_rh', U, '1992-2011: R x exp(link_ln - 1.96 link_sd); 2012-2024: = ntl_sum_rh',
     'Uncertainty of the link only (one factor per unit, the same in every year of era 1): bounds move together across years.'),
    ('ntl_sum_rh_hi', 'Upper 95 % bound of ntl_sum_rh', U, '1992-2011: R x exp(link_ln + 1.96 link_sd); 2012-2024: = ntl_sum_rh', 'See ntl_sum_rh_lo.'),
    ('ntl_sum_rh_rs', 'Reharmonized total light, reconstruction scale (twin)', U, '1992-2011: R; 2012-2024: sum of V* / exp(link_ln)',
     'The same series expressed in era-1 units. Ratios over time are identical to ntl_sum_rh.'),
    ('ln_ntl_sum_rh', 'ln(ntl_sum_rh)', 'log', 'ln(ntl_sum_rh) where > 0', ''),
    ('pop_census', 'Population, census-based, interpolated to 1 July', 'persons', '', 'Copied from the published panel.'),
    ('ntl_pc_rh', 'Reharmonized total light per person', U + ' per person', 'ntl_sum_rh / pop_census', ''),
    ('ntl_sum_raw', 'Total light of the source rasters, recomputed (step 1)', U, 'sum over pixels of x', 'Reproduces the published ntl_sum (METHODS 3). Not harmonized.'),
    ('ntl_sum_panel', 'Published ntl_sum (v3.1.1), for comparison', U, '', 'Copied from the published panel.'),
    ('lit_share_raw', 'Lit share of the unit, source rasters (> 0.4 nW)', 'share (0-1)', 'n_lit_w / n_valid_w', 'As the published lit_share; not harmonized across 2011-2012.'),
    ('ntl_mean_lit_raw', 'Mean radiance of lit land, source rasters', 'nW/cm2/sr', 'sum of lit x / n_lit_w', 'Missing if no lit land.'),
    ('lit_share_v', 'Lit share of the unit, V* (> 0.4 nW), 2012-2024', 'share (0-1)', 'n_lit_w / n_valid_w on V*',
     'After the 2017 offset; comparable across 2016-2017 but not with era 1 (no lit measure is linked across the seam).'),
    ('ntl_mean_lit_v', 'Mean radiance of lit land, V*, 2012-2024', 'nW/cm2/sr', 'sum of lit V* / n_lit_w', 'Missing in era 1 and where no land is lit.'),
    ('link_ln', 'Link factor, ln L (posterior mean)', 'log', 'w ln L_hat + (1 - w) x prior',
     'ln L_hat = ln S*(2013) - ln S_hat(2013), S_hat the emulated 2013 reconstruction; shrunk toward fifth and department means (METHODS 7).'),
    ('link_sd', 'Posterior s.d. of link_ln', 'log', 'sqrt(1 / (1 / tau2 + 1 / sigma2_Q)); prior-only: sqrt(tau2 + x Var(beta) x)', ''),
    ('link_weight', 'Shrinkage weight of the unit\'s own link estimate', '0-1', 'tau2 / (tau2 + sigma2_Q)', '0 where the link is not identified.'),
    ('link_source', 'shrunk (own estimate, shrunk) or prior (not identified: S* or S_hat zero in 2013)', '', '', ''),
    ('flag_rh_missing', '1 = reconstruction is 0 this year: ntl_sum_rh missing', '', '', 'Below the reconstruction\'s detection; a level on the VIIRS scale is not identified.'),
    # v1.1 (Amendment 3): the population-weighted mean
    ('ntl_pw_rh', 'Reharmonized population-weighted mean radiance, VIIRS scale (v1.1)', 'nW/cm2/sr',
     '2012-2024: PW of V*; 1992-2011: PW of R x exp(link_pw_ln)',
     'WorldPop 2024 weights over all populated 3" cells, dark cells 0 (as the published ntl_pw_mean). Missing where PW of R is 0.'),
    ('ntl_pw_rh_lo', 'Lower 95 % bound of ntl_pw_rh', 'nW/cm2/sr', '1992-2011: PW(R) x exp(link_pw_ln - 1.96 link_pw_sd); 2012-2024: = ntl_pw_rh', 'Link uncertainty only.'),
    ('ntl_pw_rh_hi', 'Upper 95 % bound of ntl_pw_rh', 'nW/cm2/sr', '1992-2011: PW(R) x exp(link_pw_ln + 1.96 link_pw_sd); 2012-2024: = ntl_pw_rh', ''),
    ('ntl_pw_rh_rs', 'Reharmonized population-weighted mean, reconstruction scale (twin)', 'nW/cm2/sr', '1992-2011: PW(R); 2012-2024: PW(V*) / exp(link_pw_ln)', ''),
    ('ln_ntl_pw_rh', 'ln(ntl_pw_rh)', 'log', 'ln(ntl_pw_rh) where > 0', ''),
    ('ntl_pw_raw', 'Population-weighted mean of the source rasters, recomputed (step 1)', 'nW/cm2/sr', 'WorldPop 2024 weights',
     'Reproduces the published ntl_pw_mean (METHODS 3). Not harmonized.'),
    ('ntl_pw_panel', 'Published ntl_pw_mean (v3.1.1), for comparison', 'nW/cm2/sr', '', 'Copied from the published panel.'),
    ('link_pw_ln', 'Population-weighted link, ln L_pw (posterior mean)', 'log', 'w ln L_hat_pw + (1 - w) x prior',
     'ln L_hat_pw = ln PW(V*, 2013) - ln PW(R_hat, 2013); shrunk as link_ln (METHODS 7.6).'),
    ('link_pw_sd', 'Posterior s.d. of link_pw_ln', 'log', 'as link_sd, with the emulator\'s PW error variance', ''),
    ('link_pw_weight', 'Shrinkage weight of the unit\'s own PW link estimate', '0-1', 'tau2 / (tau2 + sigma2_pw,Q)', ''),
    ('link_pw_source', 'shrunk or prior, population-weighted link', '', '', ''),
    ('flag_pw_rh_missing', '1 = PW of the reconstruction is 0 this year: ntl_pw_rh missing', '', '', ''),
]

# ---- assemble ------------------------------------------------------------------------------------------
pl = pan.set_index(['geo_id', 'year'])
rows, prer = [], []
for y in YEARS:
    p = pl.xs(y, level='year').reindex(Z.geo_id)
    era = 1 if y <= 2011 else 2
    if era == 1:
        r = R[y]
        miss = r <= 0
        v = np.where(miss, np.nan, r * np.exp(sh['post']))
        lo = np.where(miss, np.nan, r * np.exp(sh['post'] - 1.96 * sh['sd']))
        hi = np.where(miss, np.nan, r * np.exp(sh['post'] + 1.96 * sh['sd']))
        rs = np.where(miss, np.nan, r)
        lit_n, lit_s = np.full(Z.n, np.nan), np.full(Z.n, np.nan)
        a_val, b_val = r, np.where(miss, np.nan, r * np.exp(shH['post']))
        pr = pw_raw[y]
        pmiss = pr <= 0
        pv = np.where(pmiss, np.nan, pr * np.exp(shP['post']))
        plo = np.where(pmiss, np.nan, pr * np.exp(shP['post'] - 1.96 * shP['sd']))
        phi = np.where(pmiss, np.nan, pr * np.exp(shP['post'] + 1.96 * shP['sd']))
        prs = np.where(pmiss, np.nan, pr)
    else:
        miss = np.zeros(Z.n, bool)
        v = lo = hi = vs[y]
        rs = vs[y] / np.exp(sh['post'])
        lit_n, lit_s = vs_lit_n[y], vs_lit_s[y]
        a_val, b_val = hh[y], vs[y]
        pmiss = np.zeros(Z.n, bool)
        pv = plo = phi = pw_vs[y]
        prs = pw_vs[y] / np.exp(shP['post'])
    with np.errstate(divide='ignore', invalid='ignore'):
        rows.append(pd.DataFrame(dict(
            geo_id=Z.geo_id, ine_mun_id=info.ine_mun_id.values, mun_name=info.mun_name.values, dept=dept,
            unit_type=info.unit_type.values, year=y, era=era, viirs_phase=0 if era == 1 else (1 if y < STEP_YEAR else 2),
            partial_year=int(y in PARTIAL), fifth_2011=Q,
            ntl_sum_rh=v, ntl_sum_rh_lo=lo, ntl_sum_rh_hi=hi, ntl_sum_rh_rs=rs,
            ln_ntl_sum_rh=np.where(v > 0, np.log(np.where(v > 0, v, 1)), np.nan),
            pop_census=p.pop_census.values, ntl_pc_rh=v / p.pop_census.values,
            ntl_sum_raw=raw[y], ntl_sum_panel=p.ntl_sum.values,
            lit_share_raw=raw_lit_n[y] / valid, ntl_mean_lit_raw=np.where(raw_lit_n[y] > 0, raw_lit_s[y] / np.maximum(raw_lit_n[y], 1e-12), np.nan),
            lit_share_v=lit_n / valid, ntl_mean_lit_v=np.where(lit_n > 0, lit_s / np.where(lit_n > 0, lit_n, 1), np.nan),
            link_ln=sh['post'], link_sd=sh['sd'], link_weight=sh['weight'],
            link_source=np.where(sh['identified'], 'shrunk', 'prior'), flag_rh_missing=miss.astype(int),
            ntl_pw_rh=pv, ntl_pw_rh_lo=plo, ntl_pw_rh_hi=phi, ntl_pw_rh_rs=prs,
            ln_ntl_pw_rh=np.where(pv > 0, np.log(np.where(pv > 0, pv, 1)), np.nan),
            ntl_pw_raw=pw_raw[y], ntl_pw_panel=p.ntl_pw_mean.values,
            link_pw_ln=shP['post'], link_pw_sd=shP['sd'], link_pw_weight=shP['weight'],
            link_pw_source=np.where(shP['identified'], 'shrunk', 'prior'), flag_pw_rh_missing=pmiss.astype(int))))
        prer.append(pd.DataFrame(dict(geo_id=Z.geo_id, year=y, fifth_2011=Q, ntl_sum_A=a_val, ntl_sum_B=b_val,
                                      link_ln_B=shH['post'], link_sd_B=shH['sd'], ntl_sum_raw=raw[y])))
P = pd.concat(rows, ignore_index=True)
(OUT / 'panel').mkdir(parents=True, exist_ok=True)
P.to_csv(OUT / 'panel' / 'ntl_reharmonized_bolivia343_panel.csv', index=False, float_format='%.10g')
pd.DataFrame(DICT, columns=['variable', 'label', 'units', 'formula', 'notes']).to_csv(
    OUT / 'panel' / 'ntl_reharmonized_bolivia343_panel_variables.csv', index=False)
assert [d[0] for d in DICT] == list(P.columns), 'dictionary and panel columns differ'
pd.concat(prer, ignore_index=True).to_csv(VAL / 'preregistered_products.csv', index=False, float_format='%.10g')
pd.DataFrame(dict(geo_id=Z.geo_id, fifth_2011=Q, dept=dept, ln_L_hat=lnL_hat, sigma2=s2, ln_L=sh['post'], sd=sh['sd'],
                  weight=sh['weight'], prior=sh['prior'], S_vstar_2013=vs[2013], S_emulated_2013=rhat13,
                  ln_LH_hat=lnLH_hat, ln_LH=shH['post'], sd_H=shH['sd'],
                  pw_ln_L_hat=lnLpw_hat, pw_sigma2=s2pw, pw_ln_L=shP['post'], pw_sd=shP['sd'], pw_weight=shP['weight'],
                  pw_prior=shP['prior'], PW_vstar_2013=pw_vs[2013], PW_emulated_2013=pw_rhat13)).to_csv(VAL / 'links.csv', index=False, float_format='%.10g')

# ---- rasters: the corrected VIIRS era ------------------------------------------------------------------
rd = OUT / 'rasters'
rd.mkdir(parents=True, exist_ok=True)
for y in VIIRS:
    shutil.copyfile(WORK / 'vstar' / f'vstar_{y}.tif', rd / f'ntl_viirslike_vstar_bolivia_{y}.tif')

res = dict(
    n_rows=len(P), n_units=Z.n,
    link=dict(identified=int(ok.sum()), by_fifth={int(q): int((ok & (Q == q)).sum()) for q in range(1, 6)},
              sigma2_by_fifth=sig2_Q, tuning_errors_n={int(q): int(n) for q, n in tun.groupby('fifth').size().items()},
              tau2=sh['tau2'], beta=dict(zip(xnames, sh['beta'])), beta_se=dict(zip(xnames, sh['beta_se'])),
              median_ln_L_by_fifth={int(q): float(np.median(sh['post'][Q == q])) for q in range(1, 6)},
              median_sd_by_fifth={int(q): float(np.median(sh['sd'][Q == q])) for q in range(1, 6)},
              median_weight_by_fifth={int(q): float(np.median(sh['weight'][(Q == q) & ok])) for q in range(1, 6)}),
    link_preregistered_B=dict(identified=int(okH.sum()), tau2=shH['tau2'],
                              median_ln_L_by_fifth={int(q): float(np.median(shH['post'][Q == q])) for q in range(1, 6)}),
    link_diagnostics=link_diag,
    missing_unit_years=int(P.flag_rh_missing.sum()),
    link_pw=dict(identified=int(okp.sum()), by_fifth={int(q): int((okp & (Q == q)).sum()) for q in range(1, 6)},
                 sigma2_by_fifth=sig2_pw_Q, tau2=shP['tau2'], beta=dict(zip(xnames, shP['beta'])), beta_se=dict(zip(xnames, shP['beta_se'])),
                 raw_median_by_fifth={int(q): float(np.median(lnLpw_hat[okp & (Q == q)])) for q in range(1, 6)},
                 raw_iqr_by_fifth={int(q): iqr(lnLpw_hat[okp & (Q == q)]) for q in range(1, 6)},
                 median_ln_L_by_fifth={int(q): float(np.median(shP['post'][Q == q])) for q in range(1, 6)},
                 median_sd_by_fifth={int(q): float(np.median(shP['sd'][Q == q])) for q in range(1, 6)},
                 median_weight_by_fifth={int(q): float(np.median(shP['weight'][(Q == q) & okp])) for q in range(1, 6)}),
    missing_unit_years_pw=int(P.flag_pw_rh_missing.sum()),
    national=dict(rh={int(y): float(g.ntl_sum_rh.sum()) for y, g in P.groupby('year')},
                  raw={int(y): float(g.ntl_sum_raw.sum()) for y, g in P.groupby('year')}),
)
record('s5_products', res, inputs=[WORK / 'zonal_weights_15s.npz', WORK / 'emulator_unit_errors.csv'] +
       [WORK / 'vstar' / f'vstar_{y}.tif' for y in VIIRS] + [WORK / 'a' / f'a_{y}.tif' for y in VIIRS] +
       [WORK / 'emulated' / f'recon_hat_{y}.tif' for y in (2012, 2013)])
print(f"panel: {len(P):,} rows; missing unit-years (R = 0) {res['missing_unit_years']}")
print('median ln L by fifth:', {q: round(v, 3) for q, v in res['link']['median_ln_L_by_fifth'].items()},
      '| sd', {q: round(v, 3) for q, v in res['link']['median_sd_by_fifth'].items()},
      '| weight', {q: round(v, 2) for q, v in res['link']['median_weight_by_fifth'].items()})
print('national rh 2011, 2013:', round(res['national']['rh'][2011]), round(res['national']['rh'][2013]),
      '| raw', round(res['national']['raw'][2011]), round(res['national']['raw'][2013]))
