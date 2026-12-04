"""PT4 (fires), PT5 (non-residential light) and VT-F (the 2016->2017 VNL step) of the DMSP-like panel:
AUDIT.md §1.2 and §1.5 as amended by §1.7 (items 4, 8 and 10), frozen in gee commit 87a6573.

VT-F runs before the downstream build because its outcome decides whether `vnl_phase` ships (and whether
the anomaly notebook's `system-step` tag is on). PT4 and PT5 decide documentation only: fire_share,
ntl_sum_res and nonres_share ship either way.

  PT4  fire_share (an upper bound) is applied as ntl_sum x (1 - fire_share), 2014-2024. "Not excluded" if
       that changes any year's cross-sectional Spearman rank of ntl_sum by more than 0.01, or moves the
       2014-2024 Prais-Winsten trend of >= 5 % of units by more than one SE, or moves a department's share
       of national light by more than 1 point; otherwise "not material".
  PT5  Material if non-residential light exceeds 10 % of national light in any year, or moves any
       department's share of national light by more than 1 point.
  VT-F In the dimmest fifth of the units with ntl_sum > 0 in every year 2014-2019 (by their 2014-2016 mean
       ntl_pw_mean), the median dln over 2016->2017 of ntl_pw_mean, of the lit share (DN > 0) and of the
       strict lit share (DN > 9) — the shares among units lit in both years — each against the 95 %
       prediction interval of the same statistic at the placebo pairs 2014->15, 2015->16, 2017->18,
       2018->19, 2019->20. vnl_phase ships if any of the three lies outside.

Output: <data>/bolivia343_dmsplike_measurement_tests.json
Usage: python tools/build_measurement_tests_dmsplike.py [data folder]
Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like audit tooling.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

DATA = Path(sys.argv[1] if len(sys.argv) > 1 else 'dmsp-like-via-bolivia343-boundaries')
pan = pd.read_csv(DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.csv', float_precision='round_trip',
                  dtype={'geo_id': str, 'ine_mun_id': str})
dg = pd.read_csv(DATA / 'bolivia343_dmsplike_light_diagnostics.csv', float_precision='round_trip',
                 dtype={'geo_id': str, 'ine_mun_id': str})
pan = pan.merge(dg[['geo_id', 'year', 'fire_share', 'nonres_share']], on=['geo_id', 'year'], validate='1:1')
W = lambda v: pan.pivot(index='geo_id', columns='year', values=v)


def pi(vals):
    v = np.asarray(vals, float); k = len(v)
    m, s = v.mean(), v.std(ddof=1)
    h = stats.t.ppf(0.975, k - 1) * s * math.sqrt(1 + 1 / k)
    return {'k': k, 'mean': m, 'sd': s, 'lo': m - h, 'hi': m + h}


report ={'rules': 'AUDIT.md §1.2 PT4, PT5 and §1.5 VT-F, as amended by §1.7 items 4, 8 and 10 (gee commit 87a6573)'}

# ===================================================================== VT-F, the 2016 -> 2017 step
S, PW = W('Sum_NTL'), W('PWMean_NTL')
LS, LST = W('N_LitW') / W('N_ValidW'), W('N_LitTW') / W('N_ValidW')
ok = (S.loc[:, 2014:2019] > 0).all(axis=1)
base = PW.loc[ok, [2014, 2015, 2016]].mean(axis=1)
q = pd.qcut(base.rank(method='first'), 5, labels=False)
dim = q.index[q == 0]
PAIRS = [(2014, 2015), (2015, 2016), (2017, 2018), (2018, 2019), (2019, 2020)]


def med_dln(X, a, b, units):
    u = [i for i in units if X.at[i, a] > 0 and X.at[i, b] > 0]
    return float((np.log(X.loc[u, b]) - np.log(X.loc[u, a])).median()), len(u)


vtf = {'n_units_lit_2014_2019': int(ok.sum()), 'n_dimmest_fifth': len(dim)}
any_out = False
for lab, X in [('ntl_pw_mean', PW), ('lit_share', LS), ('lit_share_t', LST)]:
    st, n = med_dln(X, 2016, 2017, dim)
    pl = [med_dln(X, a, b, dim)[0] for a, b in PAIRS]
    P = pi(pl)
    out = not (P['lo'] <= st <= P['hi'])
    any_out |= out
    vtf[lab] = {'median_dln_2016_2017': st, 'n': n, 'placebos': pl, 'pi': P, 'outside': bool(out)}
vtf['vnl_phase_ships'] = bool(any_out)
report['VT_F'] = vtf

# ===================================================================== PT5, non-residential light
nat = pan.groupby('year').Sum_NTL.sum()
nonres = (pan.Sum_NTL * pan.nonres_share.fillna(0)).groupby(pan.year).sum()
nonres_nat_share = nonres / nat
res = pan.Sum_NTL * (1 - pan.nonres_share.fillna(0))
dep_raw = pan.groupby(['year', 'dept']).Sum_NTL.sum() / pan.groupby('year').Sum_NTL.sum()
dep_res = res.groupby([pan.year, pan.dept]).sum() / res.groupby(pan.year).sum()
dshift = (dep_res - dep_raw).abs()
pt5 = {'national_nonres_share': {int(k): float(v) for k, v in nonres_nat_share.items()},
       'max_national_share': float(nonres_nat_share.max()), 'year_of_max': int(nonres_nat_share.idxmax()),
       'max_dept_share_shift_points': float(100 * dshift.max()),
       'where': list(map(str, dshift.idxmax()))}
pt5['material'] = bool(pt5['max_national_share'] > 0.10 or pt5['max_dept_share_shift_points'] > 1.0)
report['PT5'] = pt5

# ===================================================================== PT4, fires (an upper bound)
v = pan[pan.year >= 2014].copy()
v['corr'] = v.Sum_NTL * (1 - v.fire_share.fillna(0))
rank_change = {int(y): float(1 - stats.spearmanr(g.Sum_NTL, g['corr'])[0]) for y, g in v.groupby('year')}
dep_r = v.groupby(['year', 'dept']).Sum_NTL.sum() / v.groupby('year').Sum_NTL.sum()
dep_c = v.groupby(['year', 'dept'])['corr'].sum() / v.groupby('year')['corr'].sum()
dsh = (dep_c - dep_r).abs()
# Trends 2014-2024 on units lit every year: Prais-Winsten with a pooled AR(1) (as the validation's B3)
Sw = v.pivot(index='geo_id', columns='year', values='Sum_NTL')
Cw = v.pivot(index='geo_id', columns='year', values='corr')
keep = (Sw > 0).all(axis=1) & (Cw > 0).all(axis=1)
t = np.arange(11, dtype=float); Xc = np.c_[np.ones(11), t]
def pw_slopes(M):
    Y = np.log(M.values)
    res_ = Y - (Xc @ np.linalg.lstsq(Xc, Y.T, rcond=None)[0]).T
    rho = float(np.sum(res_[:, 1:] * res_[:, :-1]) / np.sum(res_[:, :-1] ** 2))
    out = []
    Xs = np.r_[[np.sqrt(1 - rho ** 2) * Xc[0]], Xc[1:] - rho * Xc[:-1]]
    for yy in Y:
        ys = np.r_[np.sqrt(1 - rho ** 2) * yy[0], yy[1:] - rho * yy[:-1]]
        r = sm.OLS(ys, Xs).fit()
        out.append((r.params[1], r.bse[1]))
    return np.array(out), rho
sr, rho_r = pw_slopes(Sw[keep]); sc, _ = pw_slopes(Cw[keep])
moved = np.abs(sc[:, 0] - sr[:, 0]) > sr[:, 1]
pt4 = {'max_rank_change': float(max(rank_change.values())), 'rank_change_by_year': rank_change,
       'units_with_trends': int(keep.sum()), 'share_trend_moved_gt_1se': float(moved.mean()), 'pooled_rho': rho_r,
       'max_dept_share_shift_points': float(100 * dsh.max()), 'where': list(map(str, dsh.idxmax())),
       'national_fire_share_by_year': {int(y): float((g.Sum_NTL * g.fire_share.fillna(0)).sum() / g.Sum_NTL.sum())
                                       for y, g in v.groupby('year')},
       'max_unit_fire_share': float(v.fire_share.max())}
pt4['verdict'] = ('not excluded' if (pt4['max_rank_change'] > 0.01 or pt4['share_trend_moved_gt_1se'] >= 0.05
                                     or pt4['max_dept_share_shift_points'] > 1.0) else 'not material')
report['PT4'] = pt4

out = DATA / 'bolivia343_dmsplike_measurement_tests.json'
out.write_text(json.dumps(report, indent=1, default=float) + '\n', encoding='utf-8')
for lab in ('ntl_pw_mean', 'lit_share', 'lit_share_t'):
    r = vtf[lab]
    print(f"VT-F {lab}: median dln 2016->17 {r['median_dln_2016_2017']:+.3f} (n {r['n']}), PI [{r['pi']['lo']:+.3f}, {r['pi']['hi']:+.3f}] -> outside {r['outside']}")
print('VT-F: vnl_phase ships:', vtf['vnl_phase_ships'])
print(f"PT5: max national non-residential share {pt5['max_national_share']:.3f} ({pt5['year_of_max']}); max dept shift {pt5['max_dept_share_shift_points']:.2f} pts {pt5['where']} -> material {pt5['material']}")
print(f"PT4: max rank change {pt4['max_rank_change']:.4f}; trends moved > 1 SE {100 * pt4['share_trend_moved_gt_1se']:.1f}% of {pt4['units_with_trends']}; "
      f"max dept shift {pt4['max_dept_share_shift_points']:.2f} pts -> {pt4['verdict']}")
print('wrote', out)
