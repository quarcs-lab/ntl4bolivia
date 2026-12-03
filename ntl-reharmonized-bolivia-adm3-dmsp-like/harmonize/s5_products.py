"""Step 5: the reharmonized panel (PREREGISTRATION step 4, products).

For X in {S, PW}:
  2014-2024 (era 2): the derived value, with the January 2017 offset transfer for t >= 2017:
      X_c[i,t] = X[i,t] * X_g(V_t - c0)[i] / X_g(V_t)[i]   (factor 1 where X_g(V_t) = 0)
  1992-2013 (era 1): the DMSP value (2009 repaired) times the unit's posterior link exp(ln L);
      missing where the DMSP value is 0 (below DMSP's detection).
  95 % bounds in era 1: exp(ln L +- 1.96 sd); in era 2 the bounds equal the value.
  The DMSP-scale twin (_ds) divides by exp(ln L) in every year.

Outputs: outputs/panel/ntl_reharmonized_dmsplike_bolivia343_panel.csv and its variables
dictionary; outputs/validation/s5_products.json
"""
import numpy as np
import pandas as pd

from common import (OUT, PW, STEP_YEAR, VAL, WORK, YEARS, Zonal, dmsp_path, fifths, panel, read, record)

Z = Zonal(); P = PW()
Q = fifths(Z.geo_id)
pan = panel()
info = pan.drop_duplicates('geo_id').set_index('geo_id').reindex(Z.geo_id)
L = pd.read_csv(VAL / 'links.csv', dtype={'geo_id': str}).set_index('geo_id').reindex(Z.geo_id)
OT = pd.read_csv(WORK / 'offset_transfer.csv', dtype={'geo_id': str})
r9 = read(WORK / 'dmsp_2009_repaired.tif')


def factor(num, den):
    return np.where(den > 0, num / np.where(den > 0, den, 1), 1.0)


U = 'DN x pixels'
DICT = [
    ('geo_id', 'SDSN 2025 unit key BO-dd-pp-mm', '', '', 'As in the published panel; merge key to its boundary files.'),
    ('ine_mun_id', 'INE municipal code (text, 6 digits)', '', '', 'Read as text to keep the leading zero.'),
    ('mun_name', 'Unit name', '', '', ''),
    ('dept', 'Department', '', '', ''),
    ('unit_type', 'Unit type (municipality or TIOC)', '', '', ''),
    ('year', 'Year', '', '', '1992-2024.'),
    ('era', 'Era: 1 = DMSP-OLS (1992-2013), 2 = VIIRS-derived (2014-2024)', '', '', 'The switch is between 2013 and 2014.'),
    ('vnl_phase', 'VIIRS input phase: 0 DMSP era, 1 = 2014-2016, 2 = 2017-2024', '', '',
     'The January 2017 change of the VIIRS input is removed from the rh series by the offset transfer (METHODS 4.2).'),
    ('fifth_2011', 'Brightness fifth, 1 (dimmest) to 5, from the VIIRS-like panel\'s 2011 ntl_pw_mean', '',
     'quintile of rank(ntl_pw_mean 2011, VIIRS-like v3.1.1)', 'The grouping of every test; the same as the reharmonized VIIRS-like product.'),
    ('ntl_sum_rh', 'Reharmonized total light, derived (VIIRS-based) DN scale', U,
     '2014-2024: derived sum x adj_2017_sum; 1992-2013: DMSP sum (2009 repaired) x exp(link_ln)',
     'One scale for all 33 years. Missing where DMSP is 0 (flag_rh_missing).'),
    ('ntl_sum_rh_lo', 'Lower 95 % bound of ntl_sum_rh', U, '1992-2013: DMSP sum x exp(link_ln - 1.96 link_sd); 2014-2024: = ntl_sum_rh',
     'Uncertainty of the link only (one factor per unit, the same in every era-1 year): bounds move together across years.'),
    ('ntl_sum_rh_hi', 'Upper 95 % bound of ntl_sum_rh', U, '1992-2013: DMSP sum x exp(link_ln + 1.96 link_sd); 2014-2024: = ntl_sum_rh', 'See ntl_sum_rh_lo.'),
    ('ntl_sum_rh_ds', 'Reharmonized total light, DMSP scale (twin)', U, '1992-2013: DMSP sum (2009 repaired); 2014-2024: ntl_sum_rh / exp(link_ln)',
     'The same series in era-1 units. Ratios over time are identical to ntl_sum_rh where both exist; zeros of DMSP stay zeros.'),
    ('ln_ntl_sum_rh', 'ln(ntl_sum_rh)', 'log', 'ln(ntl_sum_rh) where > 0', ''),
    ('pop_census', 'Population, census-based, interpolated to 1 July', 'persons', '', 'Copied from the published panel.'),
    ('ntl_pc_rh', 'Reharmonized total light per person', U + ' per person', 'ntl_sum_rh / pop_census', ''),
    ('ntl_pw_rh', 'Reharmonized population-weighted mean DN, derived scale', 'DN',
     '2014-2024: derived PW x adj_2017_pw; 1992-2013: DMSP PW (2009 repaired) x exp(link_pw_ln)',
     'WorldPop 2024 weights over all populated cells, dark cells 0. Missing where DMSP PW is 0 (flag_pw_rh_missing).'),
    ('ntl_pw_rh_lo', 'Lower 95 % bound of ntl_pw_rh', 'DN', '1992-2013: DMSP PW x exp(link_pw_ln - 1.96 link_pw_sd); 2014-2024: = ntl_pw_rh', 'Link uncertainty only.'),
    ('ntl_pw_rh_hi', 'Upper 95 % bound of ntl_pw_rh', 'DN', '1992-2013: DMSP PW x exp(link_pw_ln + 1.96 link_pw_sd); 2014-2024: = ntl_pw_rh', ''),
    ('ntl_pw_rh_ds', 'Reharmonized population-weighted mean, DMSP scale (twin)', 'DN', '1992-2013: DMSP PW; 2014-2024: ntl_pw_rh / exp(link_pw_ln)', ''),
    ('ln_ntl_pw_rh', 'ln(ntl_pw_rh)', 'log', 'ln(ntl_pw_rh) where > 0', ''),
    ('ntl_sum_raw', 'Total light of the source rasters, recomputed (step 1)', U, 'sum over pixels of DN',
     'Reproduces the published ntl_sum (METHODS 3). Not harmonized; 2009 not repaired.'),
    ('ntl_sum_panel', 'Published ntl_sum (DMSP-like v1.0), for comparison', U, '', 'Copied from the published panel.'),
    ('ntl_pw_raw', 'Population-weighted mean of the source rasters, recomputed (step 1)', 'DN', 'WorldPop 2024 weights',
     'Reproduces the published ntl_pw_mean. Not harmonized.'),
    ('ntl_pw_panel', 'Published ntl_pw_mean (DMSP-like v1.0), for comparison', 'DN', '', 'Copied from the published panel.'),
    ('adj_2009_sum', '2009 top-coding repair factor on total light', 'ratio', 'repaired / raw DMSP sum in 2009; 1 otherwise', 'METHODS 4.1.'),
    ('adj_2009_pw', '2009 top-coding repair factor on the population-weighted mean', 'ratio', 'repaired / raw PW in 2009; 1 otherwise', ''),
    ('adj_2017_sum', 'January 2017 offset-transfer factor on total light', 'ratio', 'S_g(V - c0) / S_g(V) for 2017-2024; 1 otherwise',
     'g the emulator trained on 2014 (METHODS 4.2).'),
    ('adj_2017_pw', 'January 2017 offset-transfer factor on the population-weighted mean', 'ratio', 'PW_g(V - c0) / PW_g(V) for 2017-2024; 1 otherwise', ''),
    ('link_ln', 'Link factor for total light, ln L (posterior mean)', 'log', 'w ln L_hat + (1 - w) x prior',
     'ln L_hat = ln S_hat(2013) - ln S_dmsp(2013), S_hat the emulated derived 2013; shrunk toward fifth and department means (METHODS 6).'),
    ('link_sd', 'Posterior s.d. of link_ln', 'log', 'sqrt(1 / (1 / tau2 + 1 / sigma2)); prior-only: sqrt(tau2 + x Var(beta) x)',
     'sigma2 = emulator variance + DMSP year noise, by fifth.'),
    ('link_weight', 'Shrinkage weight of the unit\'s own link estimate', '0-1', 'tau2 / (tau2 + sigma2)', '0 where the link is not identified.'),
    ('link_source', 'shrunk (own estimate, shrunk) or prior (not identified: DMSP or emulated 2013 total is 0)', '', '', ''),
    ('link_pw_ln', 'Link factor for the population-weighted mean, ln L_pw (posterior mean)', 'log', 'as link_ln, with PW', ''),
    ('link_pw_sd', 'Posterior s.d. of link_pw_ln', 'log', 'as link_sd', ''),
    ('link_pw_weight', 'Shrinkage weight, population-weighted link', '0-1', 'as link_weight', ''),
    ('link_pw_source', 'shrunk or prior, population-weighted link', '', '', ''),
    ('flag_rh_missing', '1 = DMSP total is 0 this year: ntl_sum_rh missing', '', '', 'Below DMSP\'s detection; a level on the derived scale is not identified.'),
    ('flag_pw_rh_missing', '1 = DMSP PW is 0 this year: ntl_pw_rh missing', '', '', 'No populated cell in a lit DMSP pixel.'),
]

pl = pan.set_index(['geo_id', 'year'])
src = lambda k: np.where(L[f'{k}_identified'].values == 1, 'shrunk', 'prior')
rows = []
for y in YEARS:
    p = pl.xs(y, level='year').reindex(Z.geo_id)
    d = read(dmsp_path(y))
    s_raw, pw_raw = Z.sum(d), P.mean(d)
    s_src, pw_src = (Z.sum(r9), P.mean(r9)) if y == 2009 else (s_raw, pw_raw)
    a9s, a9p = factor(s_src, s_raw), factor(pw_src, pw_raw)
    era = 1 if y <= 2013 else 2
    out = {}
    if y >= STEP_YEAR:
        o = OT[OT.year == y].set_index('geo_id').reindex(Z.geo_id)
        a17s, a17p = factor(o.S_g_c0.values, o.S_g.values), factor(o.PW_g_c0.values, o.PW_g.values)
    else:
        a17s = a17p = np.ones(Z.n)
    for k, base, a17 in (('sum', s_src, a17s), ('pw', pw_src, a17p)):
        kk = 'S' if k == 'sum' else 'PW'
        ln, sd = L[f'{kk}_ln_L'].values, L[f'{kk}_sd'].values
        if era == 1:
            miss = base <= 0
            v = np.where(miss, np.nan, base * np.exp(ln))
            lo = np.where(miss, np.nan, base * np.exp(ln - 1.96 * sd))
            hi = np.where(miss, np.nan, base * np.exp(ln + 1.96 * sd))
            ds = base
        else:
            miss = np.zeros(Z.n, bool)
            v = lo = hi = base * a17
            ds = v / np.exp(ln)
        out[k] = dict(v=v, lo=lo, hi=hi, ds=ds, miss=miss)
    with np.errstate(divide='ignore', invalid='ignore'):
        rows.append(pd.DataFrame(dict(
            geo_id=Z.geo_id, ine_mun_id=info.ine_mun_id.values, mun_name=info.mun_name.values, dept=info.dept.values,
            unit_type=info.unit_type.values, year=y, era=era, vnl_phase=0 if era == 1 else (1 if y < STEP_YEAR else 2), fifth_2011=Q,
            ntl_sum_rh=out['sum']['v'], ntl_sum_rh_lo=out['sum']['lo'], ntl_sum_rh_hi=out['sum']['hi'], ntl_sum_rh_ds=out['sum']['ds'],
            ln_ntl_sum_rh=np.where(out['sum']['v'] > 0, np.log(out['sum']['v']), np.nan),
            pop_census=p.pop_census.values, ntl_pc_rh=out['sum']['v'] / p.pop_census.values,
            ntl_pw_rh=out['pw']['v'], ntl_pw_rh_lo=out['pw']['lo'], ntl_pw_rh_hi=out['pw']['hi'], ntl_pw_rh_ds=out['pw']['ds'],
            ln_ntl_pw_rh=np.where(out['pw']['v'] > 0, np.log(out['pw']['v']), np.nan),
            ntl_sum_raw=s_raw, ntl_sum_panel=p.ntl_sum.values, ntl_pw_raw=pw_raw, ntl_pw_panel=p.ntl_pw_mean.values,
            adj_2009_sum=a9s, adj_2009_pw=a9p, adj_2017_sum=a17s, adj_2017_pw=a17p,
            link_ln=L.S_ln_L.values, link_sd=L.S_sd.values, link_weight=L.S_weight.values, link_source=src('S'),
            link_pw_ln=L.PW_ln_L.values, link_pw_sd=L.PW_sd.values, link_pw_weight=L.PW_weight.values, link_pw_source=src('PW'),
            flag_rh_missing=out['sum']['miss'].astype(int), flag_pw_rh_missing=out['pw']['miss'].astype(int))))
PN = pd.concat(rows, ignore_index=True)
assert [d[0] for d in DICT] == list(PN.columns), 'dictionary and panel columns differ'
(OUT / 'panel').mkdir(parents=True, exist_ok=True)
PN.to_csv(OUT / 'panel' / 'ntl_reharmonized_dmsplike_bolivia343_panel.csv', index=False, float_format='%.10g')
pd.DataFrame(DICT, columns=['variable', 'label', 'units', 'formula', 'notes']).to_csv(
    OUT / 'panel' / 'ntl_reharmonized_dmsplike_bolivia343_panel_variables.csv', index=False)

era1 = PN[PN.era == 1]
res = dict(n_rows=len(PN), n_units=Z.n,
           missing_unit_years=dict(sum=int(PN.flag_rh_missing.sum()), pw=int(PN.flag_pw_rh_missing.sum())),
           era1_prior_unit_years=dict(sum=int(((era1.link_source == 'prior') & (era1.flag_rh_missing == 0)).sum()),
                                      pw=int(((era1.link_pw_source == 'prior') & (era1.flag_pw_rh_missing == 0)).sum())),
           era1_observed_unit_years=dict(sum=int((era1.flag_rh_missing == 0).sum()), pw=int((era1.flag_pw_rh_missing == 0).sum())),
           national=dict(rh={int(y): float(g.ntl_sum_rh.sum()) for y, g in PN.groupby('year')},
                         raw={int(y): float(g.ntl_sum_raw.sum()) for y, g in PN.groupby('year')},
                         ds={int(y): float(g.ntl_sum_rh_ds.sum()) for y, g in PN.groupby('year')}),
           adj_2017_national_sum={int(y): float((g.ntl_sum_rh.sum()) / (g.ntl_sum_raw.sum())) for y, g in PN[PN.year >= STEP_YEAR].groupby('year')},
           adj_2017_by_fifth_median={int(y): {int(q): float(v) for q, v in g.groupby('fifth_2011').adj_2017_sum.median().items()}
                                     for y, g in PN[PN.year.isin([2017, 2020, 2024])].groupby('year')})
record('s5_products', res, inputs=[VAL / 'links.csv', WORK / 'offset_transfer.csv', WORK / 'dmsp_2009_repaired.tif'] +
       [dmsp_path(y) for y in YEARS])
print(f"panel: {len(PN):,} rows; missing unit-years: sum {res['missing_unit_years']['sum']}, pw {res['missing_unit_years']['pw']}; "
      f"era-1 unit-years on a prior link: {res['era1_prior_unit_years']}")
print('national rh 2013, 2014:', round(res['national']['rh'][2013]), round(res['national']['rh'][2014]),
      '| raw', round(res['national']['raw'][2013]), round(res['national']['raw'][2014]))
