"""A-1, A-4, A-8: interval calibration on held-out emulator errors; what B' does across the seam;
units whose link is not identified.  (AUDIT_2026-12.md, sections on the reharmonized packages.)

A-1  For each held-out task the packages score |e| <= 1.96 sigma (LC-1). Here: the empirical factor
     by which 1.96 sigma must be multiplied to cover 95 % of held-out errors, by fifth; coverage of
     the stated sigma; tails (kurtosis); mean error by task (common bias).
A-4  VIIRS-like B': per unit, ln S*_2013 - ln(R_2011 L) = [ln S^_2013 - ln R_2011] + (1 - w)(ln L^ - prior).
     So B''s 2011->2013 change is the emulator's change, plus a shrinkage term. Count units where the
     emulated change is exactly 0 (DMSP dark in 2011 and 2013 -> E2 adds h(0) - h(0) = 0).
A-8  Units without an identified link: what they show across the seam.
"""
import numpy as np
import pandas as pd
from scipy import stats

from lib import DL, VL, links, rh_panel, robust_var, save, val, work

res = {}

# ------------------------------------------------------------------------------------------------ A-1
def calib(e, sig, fifth):
    z = e / sig
    out = {'n': int(len(z)), 'coverage_1.96': float((np.abs(z) <= 1.96).mean()),
           'q95_abs_z': float(np.quantile(np.abs(z), 0.95)),
           'inflation_for_95': float(np.quantile(np.abs(z), 0.95) / 1.96),
           'excess_kurtosis_z': float(stats.kurtosis(z)), 'mean_z': float(np.mean(z))}
    out['by_fifth'] = {}
    for q in sorted(np.unique(fifth)):
        m = fifth == q
        out['by_fifth'][int(q)] = {'n': int(m.sum()), 'coverage_1.96': float((np.abs(z[m]) <= 1.96).mean()),
                                   'inflation_for_95': float(np.quantile(np.abs(z[m]), 0.95) / 1.96),
                                   'median_e': float(np.median(e[m]))}
    return out


# VIIRS-like: sigma_Q from the tuning task (horizon 2), as s5; held out = test (target 2011) + amendment1
E = work(VL, 'emulator_unit_errors.csv')
s5 = val(VL, 's5_products')
for stat, col, key in (('S', 'err', 'link'), ('PW', 'err_pw', 'link_pw')):
    tun = E[(E.task == 'tuning') & (E.horizon == 2)].dropna(subset=[col])
    sig2 = {int(q): robust_var(g[col]) for q, g in tun.groupby('fifth')}
    shipped = {int(k): v for k, v in s5[key]['sigma2_by_fifth'].items()}
    held = E[((E.task == 'test') & (E.target == 2011)) | (E.task == 'amendment1')].dropna(subset=[col])
    sig = held.fifth.map(lambda q: np.sqrt(sig2[q])).values
    r = calib(held[col].values, sig, held.fifth.values)
    r['sigma2_recomputed'] = sig2
    r['sigma2_shipped'] = shipped
    r['sigma2_max_abs_diff'] = max(abs(sig2[q] - shipped[q]) for q in sig2)
    r['by_task'] = {t: {'coverage_1.96': float((np.abs(g[col].values / np.sqrt(g.fifth.map(sig2).values)) <= 1.96).mean()),
                        'mean_e': float(g[col].mean()), 'median_e': float(g[col].median())}
                    for t, g in held.groupby('task')}
    # same test, but with the error centred on its task-fifth median (what sigma_Q actually measures)
    c = held.copy()
    c['ec'] = c[col] - c.groupby(['task', 'fifth'])[col].transform('median')
    r['coverage_if_bias_removed'] = float((np.abs(c.ec.values / sig) <= 1.96).mean())
    # tuning task horizon 1 vs 2: is sigma horizon-specific?
    t1 = E[(E.task == 'tuning') & (E.horizon == 1)].dropna(subset=[col])
    r['sigma2_tuning_h1'] = {int(q): robust_var(g[col]) for q, g in t1.groupby('fifth')}
    res[f'viirs_{stat}'] = r

# DMSP-like: sigma_emu from the tuning task (train 2015 -> 2014) by pooled group, as s3; held out = 3 test tasks
Ed = work(DL, 'emulator_unit_errors.csv')
s3d = val(DL, 's3_emulator')
s4d = val(DL, 's4_link')
for stat in ('S', 'PW'):
    sub = Ed[Ed.stat == stat].dropna(subset=['err'])
    byf = {int(q): v for q, v in s3d['sigma2_emu'][stat]['by_fifth'].items()}
    held = sub[sub.task == 'test']
    sig = held.fifth.map(lambda q: np.sqrt(byf[q])).values
    r = calib(held.err.values, sig, held.fifth.values)
    r['by_task'] = {f'{a}->{b}': {'coverage_1.96': float((np.abs(g.err.values / np.sqrt(g.fifth.map(byf).values)) <= 1.96).mean()),
                                  'median_e': float(g.err.median())} for (a, b), g in held.groupby(['train', 'target'])}
    # the link's stated variance is sigma2_emu + sigma2_eps; does the sum cover the emulator errors plus
    # DMSP noise? (no held-out data contain both; reported: share of variance from each part)
    eps = {int(q): v for q, v in s4d[stat]['sigma2_eps']['by_fifth'].items()}
    r['sigma2_emu_by_fifth'] = byf
    r['sigma2_eps_by_fifth'] = eps
    res[f'dmsp_{stat}'] = r

# ------------------------------------------------------------------------------------------------ A-4
L = links(VL)
P = rh_panel(VL)
R11 = P[P.year == 2011].set_index('geo_id').ntl_sum_raw.reindex(L.geo_id).values
S13 = L.S_vstar_2013.values
Sh13 = L.S_emulated_2013.values
ok = (R11 > 0) & (S13 > 0) & (Sh13 > 0)
with np.errstate(divide='ignore', invalid='ignore'):
    emu_change = np.log(Sh13) - np.log(R11)
    bprime_change = np.log(S13) - np.log(R11 * np.exp(L.ln_L.values))
    shrink_term = (1 - L.weight.values) * (L.ln_L_hat.values - L.prior.values)
ident = ok & np.isfinite(L.ln_L_hat.values)
a4 = {'n_identified_with_R2011_pos': int(ident.sum()),
      'max_abs_identity_error': float(np.nanmax(np.abs(bprime_change[ident] - emu_change[ident] - shrink_term[ident]))),
      'units_emulated_change_exactly_0': int((np.abs(emu_change[ok]) < 1e-12).sum()),
      'by_fifth': {}}
for q in range(1, 6):
    m = ident & (L.fifth_2011.values == q)
    a4['by_fifth'][q] = {'n': int(m.sum()),
                         'median_Bprime_change': float(np.median(bprime_change[m])),
                         'median_emulated_change': float(np.median(emu_change[m])),
                         'share_emulated_change_exactly_0': float((np.abs(emu_change[m]) < 1e-12).mean()),
                         'corr_Bprime_vs_emulated': float(np.corrcoef(bprime_change[m], emu_change[m])[0, 1])}
res['viirs_A4_Bprime_mechanics'] = a4

# ------------------------------------------------------------------------------------------------ A-8
def seam_for(mask, P, lo, hi):
    w = P.pivot(index='geo_id', columns='year', values='ntl_sum_rh')
    g = w.loc[mask]
    with np.errstate(divide='ignore', invalid='ignore'):
        ch = np.log(g[hi]) - np.log(g[lo])
    return {'n': int(len(g)), 'n_with_change': int(np.isfinite(ch).sum()),
            'median_change': float(np.nanmedian(ch)) if np.isfinite(ch).any() else None}

Li = L.set_index('geo_id')
not_ident = Li.index[~np.isfinite(Li.ln_L_hat)]
vs0 = Li.index[(Li.S_vstar_2013 == 0)]
emu0 = Li.index[(Li.S_emulated_2013 == 0) & (Li.S_vstar_2013 > 0)]
w = P.pivot(index='geo_id', columns='year', values='ntl_sum_rh')
res['viirs_A8_unidentified'] = {
    'n_not_identified': int(len(not_ident)),
    'vstar2013_zero': {'n': int(len(vs0)), 'fifths': Li.loc[vs0, 'fifth_2011'].value_counts().to_dict(),
                        'median_rh_2011': float(w.loc[vs0, 2011].median()),
                        'median_rh_2013_to_2016_mean': float(w.loc[vs0, [2013, 2014, 2015, 2016]].mean(axis=1).median()),
                        'n_rh2011_gt_max_vstar_2013_2016': int((w.loc[vs0, 2011] > w.loc[vs0, [2013, 2014, 2015, 2016]].max(axis=1)).sum())},
    'emulated2013_zero': {'n': int(len(emu0)), 'fifths': Li.loc[emu0, 'fifth_2011'].value_counts().to_dict(),
                          'seam_2011_2013': seam_for(emu0, P, 2011, 2013),
                          'seam_2011_2014': seam_for(emu0, P, 2011, 2014)},
    'identified_Q1_seam_2011_2013': seam_for(Li.index[np.isfinite(Li.ln_L_hat) & (Li.fifth_2011 == 1)], P, 2011, 2013),
}

p = save('a1_intervals', res)
print(p)
for k in ('viirs_S', 'viirs_PW', 'dmsp_S', 'dmsp_PW'):
    r = res[k]
    print(k, 'cov', round(r['coverage_1.96'], 3), 'inflation', round(r['inflation_for_95'], 2),
          {q: (round(v['coverage_1.96'], 2), round(v['inflation_for_95'], 2)) for q, v in r['by_fifth'].items()})
print('A4', {q: (v['median_Bprime_change'], v['median_emulated_change'], v['share_emulated_change_exactly_0']) for q, v in a4['by_fifth'].items()})
print('A8', res['viirs_A8_unidentified'])
