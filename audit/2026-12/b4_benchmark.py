"""B-4: the VIIRS-like external benchmark (census changes 2001 -> 2012 vs light changes 2001 -> 2013).

The package (s6) reports partial r of d_elec and d_asset with each series' change, controls elec01,
raw ln S2001, ln pop 2012, ln area, and a unit bootstrap CI (2,000 draws, seed 20261202) of
r(series) - r(raw). Only B' - raw for the asset index excludes 0 ([0.008, 0.200]).
Here, recomputed independently, then:
 1. bootstrap p-values and Holm over the family of six S comparisons (A, B, B' x two benchmarks);
 2. province-cluster bootstrap (re-partialling every draw);
 3. decomposition of B' - raw: raw uses the published VIIRS 2013, B' uses V*2013 (2017 offset and
    floor corrected) divided by L. Comparators: V*-only (ln V*13 - ln R01, no link), prior-only
    (V*-only minus the unit's fifth+department prior), reconstruction-only (ln R11 - ln R01),
    within-cell permutation of the posterior
    ln L (fifth x department; 999 permutations), emulator-only (ln S^13 - ln R01);
 4. the same with the series' own ln S2001 as control, and with department fixed effects.
"""
import numpy as np
import pandas as pd

from lib import OVL, SEED, VL, links, orig_panel, rh_panel, save

P = rh_panel(VL)
PR = pd.read_csv(VL / 'outputs' / 'validation' / 'preregistered_products.csv', dtype={'geo_id': str})
L = links(VL).set_index('geo_id')
piv = lambda df, c: df.pivot(index='geo_id', columns='year', values=c)
lg = lambda w: np.log(w.where(w > 0))
S = {'raw': piv(P, 'ntl_sum_raw'), 'A': piv(PR, 'ntl_sum_A'), 'B': piv(PR, 'ntl_sum_B'), "B'": piv(P, 'ntl_sum_rh')}
ids = S['raw'].index
cb = pd.read_csv(OVL / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str})
ab = pd.read_csv(OVL / 'bolivia343_census_assets.csv', dtype={'geo_id': str})
c01, c12 = cb[cb.census_year == 2001].set_index('geo_id'), cb[cb.census_year == 2012].set_index('geo_id')
a01, a12 = ab[ab.census_year == 2001].set_index('geo_id'), ab[ab.census_year == 2012].set_index('geo_id')
O = orig_panel('viirs')
area = O[O.year == 2011].set_index('geo_id').area_ea_km2
C = pd.DataFrame({'d_elec': c12.elec_rate - c01.elec_rate, 'd_asset': a12.asset_index - a01.asset_index,
                  'elec01': c01.elec_rate, 'l01': lg(S['raw'])[2001], 'lpop': np.log(c12.pop_census),
                  'larea': np.log(area)}).reindex(ids)
D = pd.DataFrame({k: lg(v)[2013] - lg(v)[2001] for k, v in S.items()})
# comparators
Ll = L.reindex(ids)
vstar13 = Ll.S_vstar_2013
D['vstar_only'] = np.log(vstar13.where(vstar13 > 0)) - lg(S['raw'])[2001]
D['prior_only'] = D.vstar_only - Ll.prior
D['emulator_only'] = np.log(Ll.S_emulated_2013.where(Ll.S_emulated_2013 > 0)) - lg(S['raw'])[2001]
D['recon_only_2001_2011'] = lg(S['raw'])[2011] - lg(S['raw'])[2001]      # never crosses the seam
m = C.notna().all(axis=1) & D[['raw', 'A', 'B', "B'"]].notna().all(axis=1)
n = int(m.sum())
prov = pd.Series(ids.str[:8], index=ids)[m].values
dept = Ll.dept[m].values
fifth = Ll.fifth_2011[m].values


def partial_r(y, x, Cm):
    Cm = np.c_[np.ones(len(Cm)), Cm]
    ry = y - Cm @ np.linalg.lstsq(Cm, y, rcond=None)[0]
    rx = x - Cm @ np.linalg.lstsq(Cm, x, rcond=None)[0]
    return float(np.corrcoef(ry, rx)[0, 1])


Cm = C.loc[m, ['elec01', 'l01', 'lpop', 'larea']].values
res = {'n': n}
# 0. reproduce the shipped point estimates
for b in ('d_elec', 'd_asset'):
    y = C.loc[m, b].values
    res[b] = {k: partial_r(y, D.loc[m, k].values, Cm) for k in ('raw', 'A', 'B', "B'")}

# 1. unit bootstrap as shipped, with p-values; Holm over the six comparisons
rng = np.random.default_rng(SEED)
draws = [rng.integers(0, n, n) for _ in range(2000)]
pv = {}
for b in ('d_elec', 'd_asset'):
    y = C.loc[m, b].values
    for k in ('A', 'B', "B'"):
        x, x0 = D.loc[m, k].values, D.loc[m, 'raw'].values
        d = np.array([partial_r(y[i], x[i], Cm[i]) - partial_r(y[i], x0[i], Cm[i]) for i in draws])
        pv[f'{b}:{k}'] = {'ci': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
                          'p_boot': float(min(1, 2 * min((d <= 0).mean(), (d >= 0).mean())))}
order = sorted(pv, key=lambda k: pv[k]['p_boot'])
running = 0
for j, k in enumerate(order):
    running = max(running, min(1, (len(order) - j) * pv[k]['p_boot']))
    pv[k]['p_holm'] = running
res['unit_bootstrap_holm'] = pv

# 2. province-cluster bootstrap of r(B') - r(raw) and of r(B') alone
up = np.unique(prov)
idx_by = {p_: np.where(prov == p_)[0] for p_ in up}
rngc = np.random.default_rng(SEED)
clus = {}
for b in ('d_elec', 'd_asset'):
    y = C.loc[m, b].values
    x, x0 = D.loc[m, "B'"].values, D.loc[m, 'raw'].values
    dd = []
    for _ in range(2000):
        pick = rngc.choice(up, len(up), replace=True)
        i = np.concatenate([idx_by[p_] for p_ in pick])
        dd.append(partial_r(y[i], x[i], Cm[i]) - partial_r(y[i], x0[i], Cm[i]))
    dd = np.array(dd)
    clus[b] = {'ci': [float(np.percentile(dd, 2.5)), float(np.percentile(dd, 97.5))],
               'p_boot': float(min(1, 2 * min((dd <= 0).mean(), (dd >= 0).mean()))), 'n_provinces': int(len(up))}
res['province_cluster_bootstrap_Bprime_minus_raw'] = clus

# 3. decomposition with link-free comparators and a within-cell permutation of ln L
mm = m & D[['vstar_only', 'prior_only']].notna().all(axis=1)
Cmm = C.loc[mm, ['elec01', 'l01', 'lpop', 'larea']].values
dec = {'n': int(mm.sum())}
cells = (Ll.fifth_2011.astype(str) + '|' + Ll.dept)[mm].values
lnL = Ll.ln_L[mm].values
base = D.loc[mm, 'vstar_only'].values
rngp = np.random.default_rng(SEED)
for b in ('d_elec', 'd_asset'):
    y = C.loc[mm, b].values
    r = {k: partial_r(y, D.loc[mm, k].values, Cmm) for k in ('raw', "B'", 'vstar_only', 'prior_only')}
    em = mm & D.emulator_only.notna()
    r['emulator_only'] = partial_r(C.loc[em, b].values, D.loc[em, 'emulator_only'].values, C.loc[em, ['elec01', 'l01', 'lpop', 'larea']].values)
    r['emulator_only_n'] = int(em.sum())
    ro = mm & D.recon_only_2001_2011.notna()
    r['recon_only_2001_2011'] = partial_r(C.loc[ro, b].values, D.loc[ro, 'recon_only_2001_2011'].values, C.loc[ro, ['elec01', 'l01', 'lpop', 'larea']].values)
    r['recon_only_n'] = int(ro.sum())
    perm = []
    for _ in range(999):
        pl = lnL.copy()
        for c in np.unique(cells):
            j = np.where(cells == c)[0]
            pl[j] = pl[rngp.permutation(j)]
        perm.append(partial_r(y, base - pl, Cmm))
    perm = np.array(perm)
    r['permuted_lnL_within_cells'] = {'mean': float(perm.mean()), 'p95': float(np.percentile(perm, 95)),
                                      'share_ge_Bprime': float((perm >= r["B'"]).mean())}
    dec[b] = r
res['decomposition'] = dec

# 4. own-level control; department fixed effects
alt = {}
for b in ('d_elec', 'd_asset'):
    y = C.loc[m, b].values
    out = {}
    for k in ('raw', "B'"):
        own = lg(S[k])[2001].reindex(ids)[m].values
        out[f'{k}_own_l01'] = partial_r(y, D.loc[m, k].values, np.c_[C.loc[m, ['elec01', 'lpop', 'larea']].values, own])
        Dd = pd.get_dummies(pd.Series(dept), drop_first=True).values.astype(float)
        out[f'{k}_dept_FE'] = partial_r(y, D.loc[m, k].values, np.c_[Cm, Dd])
    alt[b] = out
res['alternative_controls'] = alt
save('b4_benchmark', res)
print('point', {b: {k: round(v, 4) for k, v in res[b].items()} for b in ('d_elec', 'd_asset')})
print('holm', {k: (round(v['ci'][0], 3), round(v['ci'][1], 3), round(v['p_boot'], 4), round(v['p_holm'], 4)) for k, v in pv.items()})
print('cluster', clus)
print('decomp', dec)
print('alt', alt)
