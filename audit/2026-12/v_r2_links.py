"""Re-verification of reviewer R2's F1 and F2 (DMSP-like), independent of R2's scripts.

F1: identified links resting on near-zero 2013 totals (emulated or DMSP below 1 DN.px) and their
    weight in the moment estimate of tau2; tau2 and fifth/department effects without them.
F2: 'growth is the same under both anchors' (README:66-68): national growth of ntl_sum_rh against
    its DMSP-scale twin ntl_sum_rh_ds.
"""
import numpy as np
import pandas as pd

from a3_shrinkage import design, mom
from lib import DL, links, rh_panel, save, val

Ld = links(DL)
s4 = val(DL, 's4_link')
res = {}
for stat in ('S', 'PW'):
    y = Ld[f'{stat}_ln_L_hat'].values.astype(float)
    s2 = Ld[f'{stat}_sigma2'].values.astype(float)
    grp = np.array([s4[stat]['design_groups'][str(q)] for q in Ld.fifth_2011])
    tiny = (np.minimum(Ld[f'{stat}_hat_2013'], Ld[f'{stat}_dmsp_2013']) < 1).values & np.isfinite(y)
    X, names = design(grp, Ld.dept.values)
    t_all = mom(y, s2, X)
    y2 = np.where(tiny, np.nan, y)
    t_drop = mom(y2, s2, X)
    has = np.isfinite(y)
    w = 1 / (t_all + s2[has])
    beta = np.linalg.solve((X[has].T * w) @ X[has], (X[has].T * w) @ y[has])
    r2 = (y[has] - X[has] @ beta) ** 2
    top5 = float(np.sort(r2)[-5:].sum() / r2.sum())
    has2 = np.isfinite(y2)
    w2 = 1 / (t_drop + s2[has2])
    beta2 = np.linalg.solve((X[has2].T * w2) @ X[has2], (X[has2].T * w2) @ y2[has2])
    res[stat] = {'n_identified': int(has.sum()), 'n_tiny_denominator': int(tiny.sum()),
                 'median_abs_lnLhat_tiny': float(np.median(np.abs(y[tiny]))) if tiny.any() else None,
                 'median_abs_lnLhat_rest': float(np.median(np.abs(y[has & ~tiny]))),
                 'tau2_all': t_all, 'tau2_without_tiny': t_drop, 'top5_share_of_sum_sq_resid': top5,
                 'beta_all': dict(zip(names, beta.round(3).tolist())), 'beta_without_tiny': dict(zip(names, beta2.round(3).tolist())),
                 'units_abs_post_lnL_gt_2': int((np.abs(Ld[f'{stat}_ln_L']) > 2).sum())}
# F2
P = rh_panel(DL)
nat = P.groupby('year')[['ntl_sum_rh', 'ntl_sum_rh_ds']].sum()
res['F2_national_log_growth'] = {f'{a}_{b}': {'rh': float(np.log(nat.ntl_sum_rh[b] / nat.ntl_sum_rh[a])),
                                              'ds': float(np.log(nat.ntl_sum_rh_ds[b] / nat.ntl_sum_rh_ds[a]))}
                                 for a, b in ((2014, 2024), (2012, 2024), (1992, 2024))}
u = P[P.year.isin([2014, 2024])].pivot(index='geo_id', columns='year', values=['ntl_sum_rh', 'ntl_sum_rh_ds'])
with np.errstate(divide='ignore', invalid='ignore'):
    g_rh = np.log(u['ntl_sum_rh'][2024] / u['ntl_sum_rh'][2014]); g_ds = np.log(u['ntl_sum_rh_ds'][2024] / u['ntl_sum_rh_ds'][2014])
ok = np.isfinite(g_rh) & np.isfinite(g_ds)
res['F2_unit_growth_max_abs_diff'] = float(np.max(np.abs(g_rh[ok] - g_ds[ok])))
save('v_r2_links', res)
for k, v in res.items():
    print(k, v)
