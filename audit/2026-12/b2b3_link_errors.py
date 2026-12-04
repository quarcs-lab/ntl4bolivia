"""B-2 and B-3: are link errors independent across units, and unrelated to what users regress on?

B-2  Moran's I (queen contiguity, row-standardised; 999 permutations) of
     - VIIRS-like held-out emulator errors (test 2011, Amendment 1) and their fifth-centred version;
     - the shrinkage residuals ln L^ - prior (VIIRS-like S; DMSP-like S);
     and the across-task spread of the fifth median errors (a component common to every unit of a
     fifth, which independent per-unit redraws leave out).
B-3  Partial correlation, within fifth (fifth dummies as controls), of the posterior ln L with
     census changes 2001 -> 2012 (electrification, ln population) and with VIIRS growth 2013 -> 2024.
     A link correlated with these biases any cross-seam regression on them.
"""
import geopandas as gpd
import numpy as np
import pandas as pd
from esda.moran import Moran
from libpysal.weights import Queen

from lib import DL, OVL, SEED, VL, links, rh_panel, save, val, work

np.random.seed(SEED)
G = gpd.read_file(OVL.parent / 'inputs' / 'boundaries' / 'bolivia343.geojson')[['geo_id', 'geometry']].set_index('geo_id').sort_index()
W = Queen.from_dataframe(G.reset_index(), use_index=False, ids=list(G.index))
W.transform = 'r'
ids = list(G.index)


def moran(series):
    s = series.reindex(ids)
    m = s.notna().values
    if m.all():
        mi = Moran(s.values, W, permutations=999)
    else:
        from libpysal.weights import w_subset
        Ws = w_subset(W, [i for i, k in zip(ids, m) if k])
        Ws.transform = 'r'
        mi = Moran(s.dropna().values, Ws, permutations=999)
    return {'I': float(mi.I), 'p_sim': float(mi.p_sim), 'n': int(m.sum())}


res = {'islands': W.islands}
E = work(VL, 'emulator_unit_errors.csv')
for name, sel in (('test_2011', (E.task == 'test') & (E.target == 2011)), ('amendment1', E.task == 'amendment1')):
    e = E[sel].set_index('geo_id').err
    f = E[sel].set_index('geo_id').fifth
    res[f'moran_viirs_emulator_err_{name}'] = moran(e)
    res[f'moran_viirs_emulator_err_{name}_fifth_centred'] = moran(e - e.groupby(f).transform('median'))
fm = E.dropna(subset=['err']).groupby(['task', 'target', 'fifth']).err.median().unstack('fifth')
res['viirs_fifth_median_err_by_task'] = {f'{t}:{g}': {int(q): float(v) for q, v in r.items()} for (t, g), r in fm.iterrows()}
res['viirs_fifth_median_err_sd_across_tasks'] = {int(q): float(fm[q].std(ddof=1)) for q in fm.columns}

L = links(VL).set_index('geo_id')
res['moran_viirs_shrinkage_resid'] = moran((L.ln_L_hat - L.prior))
Ld = links(DL).set_index('geo_id')
res['moran_dmsp_shrinkage_resid'] = moran((Ld.S_ln_L_hat - Ld.S_prior))


def partial(y, x, f):
    D = pd.get_dummies(f, drop_first=True).astype(float).values
    C = np.c_[np.ones(len(y)), D]
    ry = y - C @ np.linalg.lstsq(C, y, rcond=None)[0]
    rx = x - C @ np.linalg.lstsq(C, x, rcond=None)[0]
    r = float(np.corrcoef(ry, rx)[0, 1])
    n = len(y)
    t = r * np.sqrt((n - C.shape[1] - 1) / (1 - r ** 2))
    from scipy import stats
    return {'r': r, 'n': n, 'p': float(2 * stats.t.sf(abs(t), n - C.shape[1] - 1))}


cb = pd.read_csv(OVL / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str})
c01, c12 = cb[cb.census_year == 2001].set_index('geo_id'), cb[cb.census_year == 2012].set_index('geo_id')
cov = pd.DataFrame({'d_elec': c12.elec_rate - c01.elec_rate, 'd_lnpop': np.log(c12.pop_census) - np.log(c01.pop_census)})
b3 = {}
for pkg, Lk, col, pcol in ((VL, L, 'ln_L', 'ntl_sum_rh'), (DL, Ld, 'S_ln_L', 'ntl_sum_rh')):
    P = rh_panel(pkg)
    w = P.pivot(index='geo_id', columns='year', values=pcol)
    lw = np.log(w.where(w > 0))
    c = cov.copy()
    c['viirs_growth_2013_2024' if pkg == VL else 'derived_growth_2014_2024'] = (lw[2024] - lw[2013]) if pkg == VL else (lw[2024] - lw[2014])
    out = {}
    for v in c.columns:
        d = pd.DataFrame({'lnL': Lk[col], 'x': c[v], 'f': Lk.fifth_2011}).dropna()
        out[v] = partial(d.lnL.values, d.x.values, d.f.values)
    ident = Lk[('ln_L_hat' if pkg == VL else 'S_ln_L_hat')].notna()
    out['identified_only'] = {}
    for v in c.columns:
        d = pd.DataFrame({'lnL': Lk[col], 'x': c[v], 'f': Lk.fifth_2011})[ident].dropna()
        out['identified_only'][v] = partial(d.lnL.values, d.x.values, d.f.values)
    b3[pkg.name] = out
res['B3_link_vs_covariates_within_fifth'] = b3

# B-3b: the link carries the anchor year's noise (VIIRS-like, identified units, within fifth):
# posterior ln L against V* growth from 2013, 2014, 2015, 2016 to 2024, and against the 2013
# deviation of ln V* from the unit's own 2014-2016 mean.
P = rh_panel(VL)
lw = np.log(P.pivot(index='geo_id', columns='year', values='ntl_sum_rh').where(lambda d: d > 0))
ident = L.ln_L_hat.notna()
anchor = {f'vstar_growth_{a}_2024': lw[2024] - lw[a] for a in (2013, 2014, 2015, 2016)}
anchor['dev_2013_from_2014_2016_mean'] = lw[2013] - lw[[2014, 2015, 2016]].mean(axis=1)
b3b = {}
for k, x in anchor.items():
    d = pd.DataFrame({'lnL': L.ln_L, 'x': x, 'f': L.fifth_2011})[ident].dropna()
    b3b[k] = partial(d.lnL.values, d.x.values, d.f.values)
res['B3b_anchor_noise_viirs_identified'] = b3b
save('b2b3_link_errors', res)
for k, v in res.items():
    print(k, v)
