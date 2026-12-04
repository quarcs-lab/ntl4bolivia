"""Builds exports/ntl-popweighted-bolivia-adm3-dmsp-like/bolivia343_dmsplike_validation.ipynb (dataset v1.0).

How credible are the LEVELS and the GROWTH RATES of the DMSP-like panel (Chiovelli et al. 2026's harmonized
series, in digital numbers) against the same benchmarks as the VIIRS-like panel: INE census population,
household electricity and assets, SDSN Bolivia's Atlas ODS 2026 and INE department GDP? Every test was
PRE-REGISTERED in AUDIT.md §1.5 (the VIIRS-like panel's rules, applied to this series) and amended in §1.7
before it ran; this notebook executes them and reports every statistic with its sample, standard error and CI.

Inference as in the VIIRS-like validation: partial correlations with PROVINCE-clustered p-values and CIs
(113 clusters), Conley SEs (50/100/200 km) and Moran's I as checks, Holm within each pre-registered family,
the wild-cluster restricted bootstrap (Webb) for the 9 departments, Prais-Winsten trends with a pooled AR(1).

Code cells live here; the markdown narrative is read from a JSON file written by
validation_notebook_narrative.py AFTER an execution. Run from exports/ntl-popweighted-bolivia-adm3-dmsp-like/:
    ~/miniforge3/bin/python tools/validation_notebook_narrative.py /tmp/vnarr.json
    ~/miniforge3/bin/python tools/build_validation_notebook.py bolivia343_dmsplike_validation.ipynb /tmp/vnarr.json
    ~/miniforge3/bin/jupyter nbconvert --to notebook --execute --inplace bolivia343_dmsplike_validation.ipynb
    ~/miniforge3/bin/jupyter nbconvert --to html bolivia343_dmsplike_validation.ipynb
Author: Carlos Mendez (Nagoya University), 2026. A fork of the VIIRS-like panel's builder (version 3.1).
"""
import json
import sys
from pathlib import Path

import nbformat as nbf

OUT = Path(sys.argv[1])
NARR = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')) if len(sys.argv) > 2 else {}
cells = []


def md(key, default='*(narrative pending)*'):
    cells.append(nbf.v4.new_markdown_cell(NARR.get(key, default)))


def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip('\n')))


md('title', '# Bolivia 343, DMSP-like — how credible are the levels and the growth rates? (v1.0)')

code(r'''
import json, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests
import libpysal
from esda.moran import Moran

warnings.filterwarnings('ignore')
pd.set_option('display.width', 180); pd.set_option('display.max_columns', 40); pd.set_option('display.precision', 3)
plt.rcParams.update({'figure.dpi': 85, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titlesize': 10, 'axes.labelsize': 9, 'xtick.labelsize': 8, 'ytick.labelsize': 8,
                     'legend.fontsize': 8})
SEED = 20261202
DATA = Path('dmsp-like-via-bolivia343-boundaries')
p   = pd.read_csv(DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel_full.csv', dtype={'geo_id': str, 'ine_mun_id': str},
                  float_precision='round_trip')
cb  = pd.read_csv(DATA / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str})
ab  = pd.read_csv(DATA / 'bolivia343_census_assets.csv', dtype={'geo_id': str, 'ine_mun_id': str})
at  = pd.read_csv(DATA / 'bolivia343_sdsn_atlas_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str})
gdp = pd.read_csv(DATA / 'bolivia_dept_gdp_ine.csv')
gdf = gpd.read_file(DATA / 'ntl_popw_bolivia343_annual_boundaries.geojson', engine='pyogrio').sort_values('geo_id')
SEAM = json.loads((DATA / 'bolivia343_dmsplike_seam_tests.json').read_text())
THR  = json.loads((DATA / 'bolivia343_dmsplike_threshold_test.json').read_text())
MEAS = json.loads((DATA / 'bolivia343_dmsplike_measurement_tests.json').read_text())
BRIDGED = SEAM['PT2']['shipped'] is not None
SWITCH = 2014                                              # first VIIRS-derived year
assert len(p) == 343 * 33 and p.geo_id.nunique() == 343
assert len(cb) == 343 * 4 and len(ab) == 343 * 3 and len(gdp) == 9 * 37
units = p.drop_duplicates('geo_id').set_index('geo_id')[['ine_mun_id', 'mun_name', 'dept', 'dept_code', 'area_ea_km2']]
units['prov'] = units.ine_mun_id.str[:4]                     # INE province: the main cluster (113)
cen = gdf.set_index('geo_id').to_crs('ESRI:102033').geometry.centroid
XY = np.c_[cen.x.reindex(units.index), cen.y.reindex(units.index)] / 1000.0
D_KM = np.sqrt(((XY[:, None, :] - XY[None, :, :]) ** 2).sum(-1))
W = libpysal.weights.Queen.from_dataframe(gdf.set_index('geo_id').loc[units.index].reset_index(), use_index=False)
if W.islands:
    knn = libpysal.weights.KNN.from_array(XY, k=1)
    W = libpysal.weights.w_union(W, knn)
W.transform = 'r'
print('panel', p.shape, '| provinces', units.prov.nunique(), '| bridge shipped:', SEAM['PT2']['shipped'],
      '| PT3 shipped:', SEAM['PT3']['shipped'], '| vnl_phase:', MEAS['VT_F']['vnl_phase_ships'])


def conley_se(X, e, cut):
    K = np.clip(1 - D_SUB / cut, 0, None)
    Xe = X * e[:, None]
    bread = np.linalg.inv(X.T @ X)
    return np.sqrt(np.diag(bread @ (Xe.T @ K @ Xe) @ bread))


def ols(df, y, xs, label=None):
    """OLS of y on xs (+constant). Province-clustered SE (main) and Conley SE at 50/100/200 km."""
    global D_SUB
    d = df[[y] + xs].replace([np.inf, -np.inf], np.nan).dropna()
    idx = units.index.get_indexer(d.index)
    D_SUB = D_KM[np.ix_(idx, idx)]
    X = sm.add_constant(d[xs].values.astype(float)); Y = d[y].values.astype(float)
    r = sm.OLS(Y, X).fit(cov_type='cluster', cov_kwds={'groups': units.prov.values[idx]})
    out = {'b': r.params[1], 'se_prov': r.bse[1], 'p_prov': r.pvalues[1], 'R2': r.rsquared, 'n': int(r.nobs)}
    for cut in (50, 100, 200):
        out[f'se_conley{cut}'] = conley_se(X, r.resid, cut)[1]
    out['rho_spearman'] = stats.spearmanr(d[xs[0]], d[y])[0]
    return pd.Series(out, name=label)


def moran_of(series):
    s = series.reindex(units.index)
    ok = s.notna().values
    Ws = libpysal.weights.w_subset(W, [i for i, k in enumerate(ok) if k]) if not ok.all() else W
    Ws.transform = 'r'
    np.random.seed(SEED)
    m = Moran(s.values[ok], Ws, permutations=999)
    return pd.Series({'moran_I': m.I, 'p_sim': m.p_sim, 'n': int(ok.sum())})


def partial_r(df, y, x, controls):
    """Partial r of y and x given controls; p and 95 % CI from the province-clustered regression of the
    standardised residuals (the VIIRS-like validation's method, its cold read CR2)."""
    d = df[[y, x] + controls].replace([np.inf, -np.inf], np.nan).dropna()
    C = sm.add_constant(d[controls].values.astype(float))
    ry = d[y] - C @ np.linalg.lstsq(C, d[y], rcond=None)[0]
    rx = d[x] - C @ np.linalg.lstsq(C, d[x], rcond=None)[0]
    zy, zx = (ry - ry.mean()) / ry.std(ddof=0), (rx - rx.mean()) / rx.std(ddof=0)
    f = sm.OLS(zy.values, sm.add_constant(zx.values)).fit(cov_type='cluster', cov_kwds={'groups': units.prov.reindex(d.index).values})
    r, n = float(np.corrcoef(ry, rx)[0, 1]), len(d)
    lo, hi = f.conf_int()[1]
    Rk = d.rank()
    Ck = sm.add_constant(Rk[controls].values.astype(float))
    rr = np.corrcoef(Rk[y] - Ck @ np.linalg.lstsq(Ck, Rk[y], rcond=None)[0],
                     Rk[x] - Ck @ np.linalg.lstsq(Ck, Rk[x], rcond=None)[0])[0, 1]
    return pd.Series({'partial_r': r, 'ci_lo': max(lo, -1.0), 'ci_hi': min(hi, 1.0), 'p': float(f.pvalues[1]),
                      'partial_rank_r': rr, 'n': n})


def holm(df, col='p'):
    df = df.copy(); df['p_holm'] = multipletests(df[col].values, method='holm')[1]; return df


def wide(var):
    return p.pivot(index='geo_id', columns='year', values=var).reindex(units.index)


cbw = {y: cb[cb.census_year == y].set_index('geo_id') for y in (1992, 2001, 2012, 2024)}
ass = {y: ab[ab.census_year == y].set_index('geo_id') for y in (2001, 2012, 2024)}
atw = at.pivot_table(index='geo_id', columns=['indicator', 'atlas_year'], values='value')
REFY = at.drop_duplicates(['indicator', 'atlas_year']).set_index(['indicator', 'atlas_year']).ref_year
LPC = wide('ntl_sum_area') / wide('pop_census')               # light per census person (DN x km2 per person)
LPW = wide('ntl_pw_mean')
''')

# ------------------------------------------------------------------------------------------------
md('sA')

code(r'''
# A1. LEVELS vs census population: light of the census year (1992 is a full DMSP year here); the next
# year's light as robustness (2023 for 2024: the panel ends in 2024). All units with light, and the fixed
# sample of units lit in all four census years (amendment 1, item 4).
lit_all = (wide('ntl_sum_area')[[1992, 2001, 2012, 2024]] > 0).all(axis=1)
rows = {}
for cy, ly in [(1992, 1992), (2001, 2001), (2012, 2012), (2024, 2024), (1992, 1993), (2001, 2002), (2012, 2013), (2024, 2023)]:
    d = pd.DataFrame({'lpop': np.log(cbw[cy].pop_census), 'lsum': np.log(wide('ntl_sum_area')[ly].where(lambda s: s > 0))})
    rows[(f'census {cy} / light {ly}', 'all lit units')] = ols(d, 'lsum', ['lpop'])
    if cy == ly:
        rows[(f'census {cy} / light {ly}', 'fixed sample')] = ols(d[lit_all], 'lsum', ['lpop'])
A1 = pd.DataFrame(rows).T
print('units lit in all four census years:', int(lit_all.sum()))
A1
''')

code(r'''
# A2. DEVELOPMENT NET OF SIZE: partial r of light per person (census) and of the PW mean with each
# benchmark, net of ln population and ln area. The PRE-REGISTERED family (AUDIT §1.5 A2) is electricity access,
# the asset index, NBI and MPI (light of the slot's census year: 2012 is DMSP, 2024 VIIRS-derived). Holm runs
# within it, per sample: all lit units, and the FIXED sample of units lit in all three compared years (amendment
# 1 item 4). The asset index without TV, literacy and mobile base stations come from the VIIRS-like
# implementation; they form their own family, A2x, outside the pre-registered one (deviation log, item 10).
FIX_A2 = units.index[(wide('ntl_sum').reindex(units.index)[[2001, 2012, 2024]] > 0).all(axis=1)]
tests, extra = [], []
for cy in (2001, 2012, 2024):
    base = pd.DataFrame({'lpop': np.log(cbw[cy].pop_census), 'larea': np.log(units.area_ea_km2),
                         'lpc': np.log(LPC[cy].where(lambda s: s > 0)), 'lpw': np.log(LPW[cy].where(lambda s: s > 0)),
                         'elec': cbw[cy].elec_rate, 'asset': ass[cy].asset_index, 'asset_ne': ass[cy].asset_index_noelec})
    for b in ['elec', 'asset', 'asset_ne']:
        for x in ['lpc', 'lpw']:
            if b == 'asset_ne':
                extra.append((f'{cy}', b, x, partial_r(base, b, x, ['lpop', 'larea'])))
                continue
            for sample, idx in [('all lit units', base.index), ('fixed: lit in 2001, 2012 and 2024', FIX_A2)]:
                tests.append((sample, f'{cy}', b, x, partial_r(base.reindex(idx), b, x, ['lpop', 'larea'])))
for slot in (2012, 2024):
    base = pd.DataFrame({'lpop': np.log(cbw[slot].pop_census), 'larea': np.log(units.area_ea_km2),
                         'lpc': np.log(LPC[slot].where(lambda s: s > 0)), 'lpw': np.log(LPW[slot].where(lambda s: s > 0))})
    for ind in ['sdg1_2_mpi', 'sdg1_4_nbi', 'sdg4_6_alf', 'sdg9_8_drb']:
        base[ind] = atw[(ind, slot)]
        for x in ['lpc', 'lpw']:
            lab = f'Atlas {slot} (ref {REFY[(ind, slot)]})'
            if ind in ('sdg4_6_alf', 'sdg9_8_drb'):
                extra.append((lab, ind, x, partial_r(base, ind, x, ['lpop', 'larea'])))
                continue
            for sample, idx in [('all lit units', base.index), ('fixed: lit in 2001, 2012 and 2024', FIX_A2)]:
                tests.append((sample, lab, ind, x, partial_r(base.reindex(idx), ind, x, ['lpop', 'larea'])))
A2 = pd.DataFrame([dict(sample=s_, year=a, benchmark=b, light=x, **s.to_dict()) for s_, a, b, x, s in tests])
A2 = pd.concat([holm(g) for _, g in A2.groupby('sample', sort=False)]).sort_index()
A2x = holm(pd.DataFrame([dict(year=a, benchmark=b, light=x, **s.to_dict()) for a, b, x, s in extra]))
print('A2, the pre-registered family (Holm per sample); fixed sample:', len(FIX_A2), 'units')
display(A2)
print('A2x, inherited from the VIIRS-like implementation (its own Holm family, not pre-registered here)')
A2x
''')

code(r'''
# A2b. THE LIT INDICATOR on all 343 units (its own Holm family, amendment 1 item 4): is the unit lit at all
# (any lit pixel-equivalent: DN > 0; and DN > 9), against electricity, assets, NBI and MPI, net of ln
# population and ln area.
tests = []
for cy in (2001, 2012, 2024):
    base = pd.DataFrame({'lpop': np.log(cbw[cy].pop_census), 'larea': np.log(units.area_ea_km2),
                         'lit0': (wide('n_px_lit_w')[cy] > 0).astype(float), 'lit9': (wide('n_px_lit_t_w')[cy] > 0).astype(float),
                         'elec': cbw[cy].elec_rate, 'asset': ass[cy].asset_index})
    if cy in (2012, 2024):
        base['nbi'] = atw[('sdg1_4_nbi', cy)]; base['mpi'] = atw[('sdg1_2_mpi', cy)]
    for b in [c for c in ['elec', 'asset', 'nbi', 'mpi'] if c in base]:
        for x in ['lit0', 'lit9']:
            if base[x].nunique() > 1:
                tests.append((f'{cy}', b, x, float(base[x].mean()), partial_r(base, b, x, ['lpop', 'larea'])))
A2b = holm(pd.DataFrame([dict(year=a, benchmark=b, indicator=x, share_lit=s_, **s.to_dict()) for a, b, x, s_, s in tests]))
A2b
''')

code(r'''
# A3. RESIDENTIAL ELECTRICITY METERING (Ministry of Hydrocarbons and Energy, via the Atlas): kWh per
# person against light per person, 2016 and 2024 (both VIIRS-derived years), levels and the change.
kwh = atw['sdg7_1_cep']
# The fixed sample (amendment 1 item 4): units lit in both meter years; the change rows already need both.
FIX_A3 = units.index[(wide('ntl_sum').reindex(units.index)[[2016, 2024]] > 0).all(axis=1)]
rows = {}
for slot, ly in [(2012, 2016), (2024, 2024)]:
    popy = p[p.year == ly].set_index('geo_id').pop_census
    d = pd.DataFrame({'lkwh': np.log(kwh[slot].where(kwh[slot] > 0)),
                      'lpc': np.log((wide('ntl_sum_area')[ly] / popy).where(lambda s: s > 0)),
                      'lpw': np.log(LPW[ly].where(lambda s: s > 0))})
    rows[f'kWh/person {ly} on ln light per person {ly}'] = ols(d, 'lkwh', ['lpc'])
    rows[f'kWh/person {ly} on ln PW mean {ly}'] = ols(d, 'lkwh', ['lpw'])
    rows[f'kWh/person {ly} on ln light per person {ly}, fixed: lit in 2016 and 2024'] = ols(d.reindex(FIX_A3), 'lkwh', ['lpc'])
    rows[f'kWh/person {ly} on ln PW mean {ly}, fixed: lit in 2016 and 2024'] = ols(d.reindex(FIX_A3), 'lkwh', ['lpw'])
dk = pd.DataFrame({'dkwh': np.log(kwh[2024] / kwh[2012]),
                   'dpc': np.log(LPC[2024] / LPC[2016]), 'dpw': np.log(LPW[2024] / LPW[2016])})
rows['change 2016->2024: dln kWh/person on dln light per person'] = ols(dk, 'dkwh', ['dpc'])
rows['change 2016->2024: dln kWh/person on dln PW mean'] = ols(dk, 'dkwh', ['dpw'])
A3 = pd.DataFrame(rows).T
A3
''')

code(r'''
# A4. Spatial dependence of the A1 residuals (Moran's I, queen contiguity, 999 permutations).
rows = {}
for cy in (1992, 2001, 2012, 2024):
    d = pd.DataFrame({'lpop': np.log(cbw[cy].pop_census), 'lsum': np.log(wide('ntl_sum_area')[cy].where(lambda s: s > 0))}).dropna()
    rows[f'census {cy} / light {cy}'] = moran_of(smf.ols('lsum ~ lpop', d).fit().resid)
A4 = pd.DataFrame(rows).T
A4
''')

# ------------------------------------------------------------------------------------------------
md('sB')

code(r'''
# B1. GROWTH against census changes, era by era and across the switch (families B1-DMSP, B1-VD, B1-X,
# Holm within each). Controls: the benchmark's initial level, the light measure's initial level, ln
# population and ln area. Each family also runs on the fixed sample of units lit at both ends.
def growth_family(a, b, cy0, cy1, benches, lab, bridged=False):
    lpc0 = np.log(LPC[a].where(lambda s: s > 0)); lpw0 = np.log(LPW[a].where(lambda s: s > 0))
    G = pd.DataFrame({'dlpc': np.log(LPC[b] / LPC[a]), 'dlpw': np.log(LPW[b] / LPW[a]),
                      'lpc0': lpc0, 'lpw0': lpw0, 'lpop': np.log(cbw[cy0].pop_census), 'larea': np.log(units.area_ea_km2)})
    if bridged:
        br = pd.read_csv(DATA / 'bolivia343_dmsplike_seam_bridge.csv', dtype={'geo_id': str}).pivot(index='geo_id', columns='year', values='ntl_sum_br')
        G['dlpc'] = np.log((br[b] / wide('ntl_sum')[b] * wide('ntl_sum_area')[b] / wide('pop_census')[b]) / LPC[a])
    for k in benches:
        if k == 'delec':  G['delec'], G['b0_delec'] = cbw[cy1].elec_rate - cbw[cy0].elec_rate, cbw[cy0].elec_rate
        if k == 'dasset': G['dasset'], G['b0_dasset'] = ass[cy1].asset_index - ass[cy0].asset_index, ass[cy0].asset_index
        if k == 'dnbi':   G['dnbi'], G['b0_dnbi'] = atw[('sdg1_4_nbi', 2024)] - atw[('sdg1_4_nbi', 2012)], atw[('sdg1_4_nbi', 2012)]
        if k == 'dmpi':   G['dmpi'], G['b0_dmpi'] = atw[('sdg1_2_mpi', 2024)] - atw[('sdg1_2_mpi', 2012)], atw[('sdg1_2_mpi', 2012)]
        if k == 'dlpop':  G['dlpop'] = np.log(cbw[cy1].pop_census / cbw[cy0].pop_census)
    out = []
    for sample in ['all', 'fixed']:
        Gs = G if sample == 'all' else G[(wide('ntl_sum')[a] > 0) & (wide('ntl_sum')[b] > 0)]
        tests = []
        for k in benches:
            for x, x0 in [('dlpc', 'lpc0'), ('dlpw', 'lpw0')]:
                ctrl = ([f'b0_{k}'] if k != 'dlpop' else []) + [x0, 'lpop', 'larea']
                tests.append(dict(family=lab, sample=sample, window=f'{a}->{b}', benchmark=k, light=x,
                                  **partial_r(Gs, k, x, ctrl).to_dict()))
        out.append(pd.DataFrame(tests))
    return pd.concat(out, ignore_index=True)    # Holm is applied per FAMILY and sample, below

B1 = pd.concat([
    growth_family(1992, 2001, 1992, 2001, ['delec', 'dlpop'], 'B1-DMSP'),
    growth_family(2001, 2012, 2001, 2012, ['delec', 'dasset', 'dlpop'], 'B1-DMSP'),
    growth_family(2014, 2024, 2012, 2024, ['delec', 'dasset', 'dnbi', 'dmpi', 'dlpop'], 'B1-VD'),
    growth_family(2012, 2024, 2012, 2024, ['delec', 'dasset', 'dnbi', 'dmpi', 'dlpop'], 'B1-X (across the switch)'),
], ignore_index=True)
if BRIDGED:
    B1 = pd.concat([B1, growth_family(2012, 2024, 2012, 2024, ['delec', 'dasset', 'dnbi', 'dmpi', 'dlpop'],
                                      'B1-X bridged (electricity, assets: used for selection)', bridged=True)], ignore_index=True)
# Holm within each pre-registered FAMILY (B1-DMSP pools its two windows) and sample (deviation log, item 9:
# the first execution adjusted within each window). The frozen VIIRS-derived list (AUDIT §1.5 B) is electricity,
# assets, NBI and ln population, and the cross-switch window uses the same census changes. MPI comes from the
# VIIRS-like implementation: it is reported as its own family, B1x, outside the pre-registered ones (item 10).
# The 'fixed' sample equals 'all' by construction: a log change needs light at both ends.
isx = B1.benchmark.eq('dmpi')
B1x = pd.concat([holm(g) for _, g in B1[isx].groupby('sample', sort=False)]).sort_index()
B1 = pd.concat([holm(g) for _, g in B1[~isx].groupby(['family', 'sample'], sort=False)]).sort_index()
display(B1[B1['sample'] == 'all'])
print('B1x, MPI (inherited from the VIIRS-like implementation; its own Holm family, not pre-registered here)')
B1x[B1x['sample'] == 'all']
''')

code(r'''
# B1c. THE LIT INDICATOR on all 343 units (amendment 1 item 4: VT-B adds it as its own Holm family). The change
# in being lit (any lit pixel-equivalent: DN > 0; DN > 9), from -1 (went dark) to +1 (became lit), against each
# pre-registered benchmark change, net of the benchmark's initial level, the initial lit indicator, ln population
# and ln area. Not run in the first execution (deviation log, item 11).
LIT = {'DN > 0': (wide('n_px_lit_w') > 0).astype(float), 'DN > 9': (wide('n_px_lit_t_w') > 0).astype(float)}
def bench(k, cy0, cy1):
    if k == 'delec':  return cbw[cy1].elec_rate - cbw[cy0].elec_rate, cbw[cy0].elec_rate
    if k == 'dasset': return ass[cy1].asset_index - ass[cy0].asset_index, ass[cy0].asset_index
    if k == 'dnbi':   return atw[('sdg1_4_nbi', 2024)] - atw[('sdg1_4_nbi', 2012)], atw[('sdg1_4_nbi', 2012)]
    if k == 'dlpop':  return np.log(cbw[cy1].pop_census / cbw[cy0].pop_census), None
tests = []
for a, b, cy0, cy1, benches, era in [(1992, 2001, 1992, 2001, ['delec', 'dlpop'], 'DMSP'),
                                    (2001, 2012, 2001, 2012, ['delec', 'dasset', 'dlpop'], 'DMSP'),
                                    (2014, 2024, 2012, 2024, ['delec', 'dasset', 'dnbi', 'dlpop'], 'VIIRS-derived'),
                                    (2012, 2024, 2012, 2024, ['delec', 'dasset', 'dnbi', 'dlpop'], 'across the switch')]:
    for thr, L in LIT.items():
        L = L.reindex(units.index)
        for k in benches:
            y, y0 = bench(k, cy0, cy1)
            G = pd.DataFrame({'dlit': L[b] - L[a], 'lit_a': L[a], 'lpop': np.log(cbw[cy0].pop_census),
                              'larea': np.log(units.area_ea_km2), k: y})
            ctrl = ['lit_a', 'lpop', 'larea']
            if y0 is not None:
                G['b0'] = y0; ctrl = ['b0'] + ctrl
            tests.append(dict(era=era, window=f'{a}->{b}', threshold=thr, benchmark=k,
                              share_changed=float((G.dlit != 0).mean()), **partial_r(G, k, 'dlit', ctrl).to_dict()))
B1c = holm(pd.DataFrame(tests))
B1c
''')

code(r'''
# B1b. THE VIIRS-DERIVED ERA ON FITTED TRENDS: the OLS trend of ln light over 2014-2024 (with a
# vnl_phase dummy for 2017-2024 if VT-F shipped it) times 10, instead of the endpoint difference; the
# units with light in every year.
def fitted_change(var_wide, a, b, step=None):
    X = np.log(var_wide.loc[:, a:b].where(var_wide.loc[:, a:b] > 0))
    X = X[np.isfinite(X).all(axis=1)]
    t = np.arange(a, b + 1, dtype=float)
    cols = [np.ones(len(t)), t - t.mean()] + ([(t >= step).astype(float)] if step else [])
    beta = np.linalg.lstsq(np.c_[tuple(cols)], X.values.T, rcond=None)[0]
    return pd.Series(beta[1] * (b - a), index=X.index)
STEP = 2017 if MEAS['VT_F']['vnl_phase_ships'] else None
GT = pd.DataFrame({'dlpc': fitted_change(LPC, 2014, 2024, STEP), 'dlpw': fitted_change(LPW, 2014, 2024, STEP),
                   'lpc0': np.log(LPC[2014].where(lambda s: s > 0)), 'lpw0': np.log(LPW[2014].where(lambda s: s > 0)),
                   'lpop': np.log(cbw[2012].pop_census), 'larea': np.log(units.area_ea_km2),
                   'delec': cbw[2024].elec_rate - cbw[2012].elec_rate, 'b0_delec': cbw[2012].elec_rate,
                   'dasset': ass[2024].asset_index - ass[2012].asset_index, 'b0_dasset': ass[2012].asset_index,
                   'dnbi': atw[('sdg1_4_nbi', 2024)] - atw[('sdg1_4_nbi', 2012)], 'b0_dnbi': atw[('sdg1_4_nbi', 2012)],
                   'dmpi': atw[('sdg1_2_mpi', 2024)] - atw[('sdg1_2_mpi', 2012)], 'b0_dmpi': atw[('sdg1_2_mpi', 2012)],
                   'dlpop': np.log(cbw[2024].pop_census / cbw[2012].pop_census)})
tests = []
for k in ['delec', 'dasset', 'dnbi', 'dmpi', 'dlpop']:
    for x, x0 in [('dlpc', 'lpc0'), ('dlpw', 'lpw0')]:
        ctrl = ([f'b0_{k}'] if k != 'dlpop' else []) + [x0, 'lpop', 'larea']
        tests.append(dict(benchmark=k, light=x, **partial_r(GT, k, x, ctrl).to_dict()))
tests = pd.DataFrame(tests)
# The frozen family (electricity, assets, NBI, ln population); MPI, inherited, is reported outside it (item 10).
B1b = holm(tests[tests.benchmark != 'dmpi'])
display(B1b)
print('MPI on fitted trends (inherited; its own Holm family, not pre-registered here)')
holm(tests[tests.benchmark == 'dmpi'])
''')

code(r'''
# B2. DEPARTMENT GDP (9 departments): within-era FE elasticity of GDP to department light (sum of
# ntl_sum_area), wild-cluster restricted bootstrap (Webb weights, 9,999 draws); also without the four
# gas-field units of the VIIRS-like audit's finding R1, and on RESIDENTIAL light, because PT5 found the
# non-residential share material (AUDIT §1.2 PT5: then department statistics are reported on both totals).
# Residential = ntl_sum_area x (1 - nonres_share); a unit-year without a share (no light on the light grid) keeps all.
GAS = ['Yapacaní', 'Colpa Bélgica', 'Buena Vista']
gas_ids = set(units.index[units.mun_name.isin(GAS)]) | set(units.index[(units.mun_name == 'Entre Ríos') & (units.dept == 'Cochabamba')])
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
import patsy
def wcr(df, y, B=9999):
    Xd = patsy.dmatrix('ll + C(dept_code) + C(year)', df, return_type='dataframe')
    X, Xr = np.asarray(Xd), np.asarray(patsy.dmatrix('C(dept_code) + C(year)', df, return_type='dataframe'))
    j = list(Xd.columns).index('ll')
    Y = df[y].values.astype(float); n, k = X.shape
    cl = df.dept_code.values; ucl = np.unique(cl); G = len(ucl)
    C = (cl[None, :] == ucl[:, None]).astype(float)
    XtXi = np.linalg.inv(X.T @ X); w = X @ XtXi[j]
    cr1 = G / (G - 1) * (n - 1) / (n - k)
    def tstat(Ym):
        b = XtXi @ (X.T @ Ym); U = C @ (w[:, None] * (Ym - X @ b))
        return b[j] / np.sqrt(cr1 * (U ** 2).sum(0)), b[j], np.sqrt(cr1 * (U ** 2).sum(0))
    t0, b0, se0 = (v[0] for v in tstat(Y[:, None]))
    br = np.linalg.lstsq(Xr, Y, rcond=None)[0]; fr, er = Xr @ br, Y - Xr @ br
    rng = np.random.default_rng(SEED)
    V = np.vstack([rng.choice(WEBB, G) for _ in range(B)])[:, np.searchsorted(ucl, cl)].T
    tb = tstat(fr[:, None] + er[:, None] * V)[0]
    return pd.Series({'elasticity': b0, 'se_cr1': se0, 'p_t8': 2 * stats.t.sf(abs(t0), G - 1),
                      'p_wild': float(np.mean(np.abs(tb) >= abs(t0))), 'clusters': G, 'n': n, 'draws': B})
rows = {}
p['res_area'] = p.ntl_sum_area * (1 - p.nonres_share.fillna(0))
for lab, drop, col in [('all units', set(), 'ntl_sum_area'), ('without the gas-field units', gas_ids, 'ntl_sum_area'),
                       ('residential light (PT5)', set(), 'res_area')]:
    Ld = p[~p.geo_id.isin(drop)].groupby(['dept_code', 'year'])[col].sum().rename('L').reset_index()
    dg = gdp.merge(Ld, on=['dept_code', 'year']).assign(ly=lambda t: np.log(t.gdp_mp), lne=lambda t: np.log(t.gdp_nonextractive_bp),
                                                       ll=lambda t: np.log(t.L))
    for a, z in [(1992, 2013), (2014, 2024)]:
        s = dg[dg.year.between(a, z)]
        rows[(lab, f'{a}-{z}', 'GDP')] = wcr(s, 'ly')
        rows[(lab, f'{a}-{z}', 'non-extractive GDP')] = wcr(s, 'lne')
B2 = pd.DataFrame(rows).T
B2
''')

code(r'''
# B3. UNIT TRENDS within each era: Prais-Winsten with a pooled AR(1), t critical values; the distribution
# of trend / residual SD and the share significant; units lit in every year of the window (stated).
def pw_trends(var, a, z):
    X = np.log(wide(var).loc[:, a:z]); X = X[np.isfinite(X).all(axis=1)]
    t = np.arange(z - a + 1, dtype=float); T = len(t)
    Xc = np.c_[np.ones(T), t]
    res = X.values - (Xc @ np.linalg.lstsq(Xc, X.values.T, rcond=None)[0]).T
    rho = float(np.sum(res[:, 1:] * res[:, :-1]) / np.sum(res[:, :-1] ** 2))
    Xs = np.r_[[np.sqrt(1 - rho ** 2) * Xc[0]], Xc[1:] - rho * Xc[:-1]]
    out = []
    for g, y in X.iterrows():
        yy = y.values; ys = np.r_[np.sqrt(1 - rho ** 2) * yy[0], yy[1:] - rho * yy[:-1]]
        r = sm.OLS(ys, Xs).fit()
        out.append((g, r.params[1], r.bse[1], np.std(r.resid, ddof=2)))
    o = pd.DataFrame(out, columns=['geo_id', 'slope', 'se', 'sd']).set_index('geo_id')
    return o, rho, stats.t.ppf(0.975, T - 2)
rows = {}
for var in ['ntl_sum_area', 'ntl_pw_mean']:
    for a, z in [(1992, 2013), (2014, 2024)]:
        o, rho, crit = pw_trends(var, a, z)
        rows[(var, f'{a}-{z}')] = pd.Series({'units (lit every year)': len(o), 'pooled AR(1)': rho,
                                             'share |t| > crit': float((o.slope.abs() / o.se > crit).mean()),
                                             'share positive slope': float((o.slope > 0).mean()),
                                             'median trend / resid SD': float((o.slope / o.sd).median())})
B3 = pd.DataFrame(rows).T
B3
''')

# ------------------------------------------------------------------------------------------------
md('sAtlas')

code(r'''
# C1. THE SDSN ATLAS, INDICATOR BY INDICATOR (the VIIRS-like audit's amendment 5, applied as written,
# with amendment 1 item 6 of this audit): a slot's light averages only its reference years on ONE side of
# the switch — its DMSP years (<= 2013) if it has any, otherwise its VIIRS-derived years — within 1992-2024.
# Each change is labelled switch-crossing or within-era, and the summary is reported for each group.
META = at.drop_duplicates('indicator').set_index('indicator')[['title', 'kind', 'family', 'expected_sign', 'source']]
VAL = at.pivot_table(index='geo_id', columns=['indicator', 'atlas_year'], values='value').reindex(units.index)
PER = at.drop_duplicates(['indicator', 'atlas_year']).set_index(['indicator', 'atlas_year'])[['ref_start', 'ref_end']]
LIGHT_Y = {'lpw': LPW, 'lpc': LPC}
LPOP = {y: np.log(cbw[y].pop_census) for y in (2012, 2024)}
LAREA = np.log(units.area_ea_km2)

def years_for(a, b, shift2012=False):
    # The frozen rule (AUDIT §1.5 C): the reference years WITHIN 2012-2024, clamped as the VIIRS-like
    # audit did (2011 -> 2012, 2025 -> 2024); then amendment 1 item 6 keeps one side of the switch.
    a, b = min(max(a, 2012), 2024), max(min(b, 2024), 2012)
    ys = list(range(a, b + 1))
    dm = [y for y in ys if y < SWITCH]
    ys = dm if dm else [y for y in ys if y >= SWITCH]
    if shift2012 and ys == [2012]:
        ys = [2013]                                     # robustness: the next DMSP year
    return ys

def light(meas, a, b, shift2012=False):
    ys = years_for(a, b, shift2012)
    x = LIGHT_Y[meas][ys].mean(axis=1)
    return np.log(x.where(x > 0)), ys

def assoc(y, x, ctrl):
    d = pd.concat([y.rename('y'), x.rename('x')] + [c.rename(f'c{i}') for i, c in enumerate(ctrl)], axis=1)
    d = d.replace([np.inf, -np.inf], np.nan).dropna()
    C = sm.add_constant(d.iloc[:, 2:].values.astype(float))
    ry = d.y.values - C @ np.linalg.lstsq(C, d.y.values, rcond=None)[0]
    rx = d.x.values - C @ np.linalg.lstsq(C, d.x.values, rcond=None)[0]
    fit = sm.OLS(ry, sm.add_constant(rx)).fit(cov_type='cluster', cov_kwds={'groups': units.prov.reindex(d.index).values})
    return float(np.corrcoef(ry, rx)[0, 1]), float(fit.pvalues[1]), len(d), float(stats.spearmanr(d.y, d.x)[0])

def atlas_tests(shift2012=False):
    rows = []
    for ind in META.index:
        for meas in ('lpw', 'lpc'):
            ys_slot = {}
            for slot in (2012, 2024):
                a, b = PER.loc[(ind, slot)]
                lx, ys = light(meas, a, b, shift2012)
                ys_slot[slot] = ys
                r, pv, n, rho = assoc(VAL[(ind, slot)], lx, [LPOP[slot], LAREA])
                rows.append(dict(indicator=ind, measure=meas, comparison=str(slot), r=r, p=pv, n=n, rho=rho,
                                 light_years=f'{ys[0]}-{ys[-1]}'))
            (a0, b0), (a1, b1) = PER.loc[(ind, 2012)], PER.loc[(ind, 2024)]
            l0, y0 = light(meas, a0, b0, shift2012); l1, y1 = light(meas, a1, b1)
            crossing = (max(y0) < SWITCH) != (min(y1) < SWITCH)
            r, pv, n, rho = assoc(VAL[(ind, 2024)] - VAL[(ind, 2012)], l1 - l0, [VAL[(ind, 2012)], l0, LPOP[2012], LAREA])
            rows.append(dict(indicator=ind, measure=meas, comparison='change', r=r, p=pv, n=n, rho=rho,
                             light_years=f'{y0[0]}-{y0[-1]} -> {y1[0]}-{y1[-1]}',
                             change_kind='switch-crossing' if crossing else 'within-era'))
    t = pd.DataFrame(rows).join(META, on='indicator')
    ind_ = t.kind != 'composite'
    t.loc[ind_, 'p_holm'] = t[ind_].groupby(['comparison', 'measure']).p.transform(lambda s: multipletests(s.values, method='holm')[1])
    t.loc[~ind_, 'p_holm'] = t.loc[~ind_, 'p']
    t['agrees'] = np.sign(t.r) == t.expected_sign
    return t

ATL = atlas_tests()
def summarise(t, by=('comparison', 'measure')):
    g = t[(t.kind != 'composite') & (t.expected_sign != 0)]
    return g.groupby(list(by)).apply(lambda x: pd.Series({
        'signed indicators': len(x), 'expected sign (%)': 100 * x.agrees.mean(),
        'expected sign and Holm p < 0.05 (%)': 100 * (x.agrees & (x.p_holm < 0.05)).mean(),
        'median sign-aligned r': float((x.r * x.expected_sign).median())})).round(2)
ATL_SUM = summarise(ATL)
ATL_SUM_CHG = summarise(ATL[ATL.comparison == 'change'], by=('change_kind', 'measure'))
print('indicators:', META.kind.value_counts().to_dict(), '| signed (individual):',
      int(((META.kind != 'composite') & (META.expected_sign != 0)).sum()))
display(ATL_SUM); ATL_SUM_CHG
''')

code(r'''
# C2. THE HEADLINE INDICATORS, population-weighted mean: partial r (Holm p < 0.05 marked *), the raw
# Spearman rho of the levels, and the light years each slot used.
HEAD = ['index_sdg', 'sdg1_2_mpi', 'sdg1_4_nbi', 'sdg1_4_ssb', 'sdg7_1_cae', 'sdg7_1_cep', 'sdg1_4_eep', 'sdg4_6_alf',
        'sdg4_3_aem', 'sdg4_3_esm', 'sdg6_2_cas', 'sdg9_8_ci', 'sdg11_1_ava', 'sdg8_10_dsb']
def show(t, meas, inds):
    x = t[(t.measure == meas) & t.indicator.isin(inds)].copy()
    x['cell'] = x.r.map('{:+.2f}'.format) + np.where(x.p_holm < 0.05, '*', ' ')
    w = x.pivot(index='indicator', columns='comparison', values='cell')[['2012', '2024', 'change']]
    rho = x.pivot(index='indicator', columns='comparison', values='rho')[['2012', '2024']].round(2).add_prefix('rho ')
    out = META.loc[inds, ['title', 'expected_sign']].join(w).join(rho)
    ch = x[x.comparison == 'change'].set_index('indicator')
    out['n change'] = ch.n; out['change kind'] = ch.change_kind; out['light years'] = ch.light_years
    return out
show(ATL, 'lpw', HEAD)
''')

code(r'''
# C3. EVERY INDICATOR, both light measures: partial r, * = Holm p < 0.05 (the IDS: its own p).
full = show(ATL, 'lpw', list(META.index)).drop(columns=['rho 2012', 'rho 2024'])
lpc_ = show(ATL, 'lpc', list(META.index))[['2012', '2024', 'change']].add_prefix('per person ')
full = full.rename(columns={'2012': 'PW 2012', '2024': 'PW 2024', 'change': 'PW change'}).join(lpc_).join(META[['kind', 'family']])
pd.set_option('display.max_rows', 120)
full.sort_values(['kind', 'family'])
''')

code(r'''
# C4. SIGN-ALIGNED partial r of the PW mean, for the signed indicators, in 2012, 2024 and the change.
g = ATL[(ATL.measure == 'lpw') & (ATL.expected_sign != 0)].assign(sa=lambda t: t.r * t.expected_sign)
order = g[g.comparison == '2024'].sort_values('sa').indicator.tolist()
fig, ax = plt.subplots(figsize=(8, 0.26 * len(order) + 1))
for comp, mk, col in [('2012', 'o', '#4477aa'), ('2024', 's', '#228833'), ('change', 'D', '#cc6677')]:
    h = g[g.comparison == comp].set_index('indicator').loc[order]
    ax.scatter(h.sa, range(len(order)), marker=mk, edgecolors=col, s=22, label=comp, zorder=3,
               facecolors=[col if f else 'none' for f in (h.p_holm < 0.05)])
ax.axvline(0, color='k', lw=.6)
ax.set_yticks(range(len(order))); ax.set_yticklabels([META.title[i][:55] for i in order], fontsize=7)
ax.set_xlabel('sign-aligned partial correlation (filled: Holm p < 0.05)'); ax.legend(loc='lower right')
ax.set_title('The SDSN Atlas against the DMSP-like population-weighted mean: 2012, 2024 and the change')
fig.tight_layout(); plt.show()
''')

code(r'''
# C5. ROBUSTNESS: 2013 light (the next DMSP year) for the comparisons whose 2012 slot uses 2012 alone.
ATL13 = atlas_tests(shift2012=True)
m = ATL.merge(ATL13, on=['indicator', 'measure', 'comparison'], suffixes=('', '_13'))
print('median |r(2013 light) - r(2012 light)|, by comparison:',
      m.assign(d=(m.r_13 - m.r).abs()).groupby('comparison').d.median().round(3).to_dict())
summarise(ATL13)
''')

# ------------------------------------------------------------------------------------------------
md('sC')

code(r'''
# D1. THE LONG RUN: 1992 -> 2024 changes against the census changes (population, electricity). The
# window crosses the switch; the fixed sample is the units lit in both years.
c92, c24 = cbw[1992], cbw[2024]
d = pd.DataFrame({'dpop': np.log(c24.pop_census / c92.pop_census), 'delec': c24.elec_rate - c92.elec_rate,
                  'dlpc': np.log(LPC[2024] / LPC[1992]), 'dlpw': np.log(LPW[2024] / LPW[1992]),
                  'elec0': c92.elec_rate, 'lpc0': np.log(LPC[1992].where(lambda s: s > 0)),
                  'lpw0': np.log(LPW[1992].where(lambda s: s > 0)), 'lpop': np.log(c92.pop_census), 'larea': np.log(units.area_ea_km2)})
D1 = holm(pd.DataFrame([dict(benchmark=b, light=x, **partial_r(d, b, x, (['elec0'] if b == 'delec' else []) + [x0, 'lpop', 'larea']).to_dict())
                        for b in ['dpop', 'delec'] for x, x0 in [('dlpc', 'lpc0'), ('dlpw', 'lpw0')]]))
D1
''')

code(r'''
# D2. THE SWITCH (PT2) AND 2009-2010 (PT3): the pre-registered tests, read from tools/build_seam_tests_dmsplike.py.
pt2, pt3 = SEAM['PT2'], SEAM['PT3']
det = pt2['detection']
print('PT2 detection: median dln 2013->2014', round(det['median_change'], 3), 'PI', [round(det['median_pi']['lo'], 3), round(det['median_pi']['hi'], 3)],
      '| dim-bright gap', round(det['gap_dim_minus_bright'], 3), 'PI', [round(det['gap_pi']['lo'], 3), round(det['gap_pi']['hi'], 3)],
      '-> detected', det['detected'])
print('PT2 T1 (precondition):', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in pt2['T1'].items()})
# Reported, never deciding (added after the cold read; AUDIT §1.8): unit totals by tercile, a sensitivity that was
# NOT pre-registered, and the gate on the 186 units the rule's text defines (clarification c4).
print('PT2 median dln total light 2013->2014 by tercile (1 dimmest, 3 brightest):',
      {k: round(v, 3) for k, v in det['tercile_medians'].items()})
sv = det['sensitivity_gap_pi_without_widest_placebo']
print('PT2 sensitivity (not pre-registered): gap PI without the placebo pair', sv['dropped_pair'], '=',
      [round(sv['pi']['lo'], 3), round(sv['pi']['hi'], 3)])
rt = pt2['detection_rule_text_sample']
print('PT2 on the rule-text sample (D > 0 only):', rt['n_units'], 'units; median', round(rt['median_change'], 3),
      'PI', [round(rt['median_pi']['lo'], 3), round(rt['median_pi']['hi'], 3)], '| gap', round(rt['gap_dim_minus_bright'], 3),
      'PI', [round(rt['gap_pi']['lo'], 3), round(rt['gap_pi']['hi'], 3)], '-> detected', rt['detected'])
rows = {}
for k, v in pt2['candidates'].items():
    rows[k] = {'T2 elec diff': v['T2']['electricity']['diff'], 'T2 elec CI': v['T2']['electricity']['ci'],
               'T2 asset diff': v['T2']['assets']['diff'], 'T2 asset CI': v['T2']['assets']['ci'],
               'T3 shift': v['T3']['shift'], 'pass': v['pass']}
print('PT2 shipped:', pt2['shipped'])
if rows:
    display(pd.DataFrame(rows).T)
else:
    print('PT2 candidates: none tested (the detection gate did not fire; AUDIT §1.7 item 10)')
tc = pt3['top_coding_range']
print('PT3, reported separately (amendment 1 item 2):', tc['n_units'], 'units with a pixel >= 55 DN in 2007-2012 (probe);',
      'fixed-sample units', tc['max_ge_55']['n_fixed_sample'], 'vs', tc['max_lt_55']['n_fixed_sample'], 'others')
display(pd.DataFrame({(g, k): {'median': tc[g][k]['median'], 'median PI lo': tc[g][k]['median_pi']['lo'],
                               'median PI hi': tc[g][k]['median_pi']['hi'], 'group total': tc[g][k]['group_total'],
                               'total PI lo': tc[g][k]['group_total_pi']['lo'], 'total PI hi': tc[g][k]['group_total_pi']['hi']}
                     for g in ('max_ge_55', 'max_lt_55') for k in ('dip', 'step', 'spike')}).T.round(3))
pd.DataFrame({k: {'median': pt3[k]['median'], 'median PI': [round(pt3[k]['median_pi']['lo'], 3), round(pt3[k]['median_pi']['hi'], 3)],
                  'national': pt3[k]['national'], 'national PI': [round(pt3[k]['national_pi']['lo'], 3), round(pt3[k]['national_pi']['hi'], 3)],
                  'qualifies': pt3[k]['qualifies'], 'C attribution': pt3[k]['C'].get('attribution')} for k in ('dip', 'step', 'spike')}).T
''')

code(r'''
# D3. THE GAS-FIELD UNITS (the VIIRS-like audit's R1): their share of national light, and the national
# non-residential share.
nat = p.groupby('year').ntl_sum.sum()
D3 = pd.DataFrame({'gas units share of national light': p[p.geo_id.isin(gas_ids)].groupby('year').ntl_sum.sum() / nat,
                   'national non-residential share': (p.ntl_sum * p.nonres_share.fillna(0)).groupby(p.year).sum() / nat})
display(D3.loc[[1992, 1993, 1994, 2000, 2005, 2010, 2013, 2014, 2016, 2017, 2019, 2024]].round(4))
# PT5 is material, so national and department statistics are reported on BOTH totals: all light (ntl_sum)
# and residential light (ntl_sum x (1 - nonres_share); a unit-year without a share keeps all its light).
p['res'] = p.ntl_sum * (1 - p.nonres_share.fillna(0))
natT = p.groupby('year')[['ntl_sum', 'res']].sum()
print('national ln change, all light vs residential light:')
display(pd.DataFrame({f'{a}->{b}': np.log(natT.loc[b] / natT.loc[a]) for a, b in [(1992, 2013), (2014, 2024), (2013, 2014), (1992, 2024)]}).T.round(3))
shr = {tot: p.groupby(['year', 'dept'])[tot].sum() / p.groupby('year')[tot].sum() for tot in ('ntl_sum', 'res')}
print('department shares of national light (%), all vs residential, 1992 / 2013 / 2024:')
(100 * pd.DataFrame({f'{tot} {y}': shr[tot].xs(y, level='year') for y in (1992, 2013, 2024) for tot in ('ntl_sum', 'res')})).round(1)
''')

# ------------------------------------------------------------------------------------------------
md('sD')

code(r'''
# E1. PER PERSON AND POVERTY: light per census person against MPI, NBI and assets, net of urbanization
# and ln area, at the Atlas slots (light of 2012, a DMSP year, and of 2024).
# Amendment 1 item 4: VT-E adds the fixed sample (units lit in both 2012 and 2024) and the lit indicator
# (DN > 0; DN > 9) on all 343 units as its own Holm family, E1b. Neither ran in the first execution
# (deviation log, item 11).
FIX_E = units.index[(wide('ntl_sum').reindex(units.index)[[2012, 2024]] > 0).all(axis=1)]
rows, rows_lit = [], []
for slot in (2012, 2024):
    d = pd.DataFrame({'lpc': np.log(LPC[slot].where(lambda s: s > 0)), 'lit0': (wide('n_px_lit_w')[slot] > 0).astype(float),
                      'lit9': (wide('n_px_lit_t_w')[slot] > 0).astype(float),
                      'mpi': atw[('sdg1_2_mpi', slot)], 'nbi': atw[('sdg1_4_nbi', slot)], 'asset': ass[slot].asset_index,
                      'urban': ass[slot].urban_hh_share if slot == 2012 else
                      at[at.atlas_year == 2024].drop_duplicates('geo_id').set_index('geo_id').urbanization_2024 / 100,
                      'larea': np.log(units.area_ea_km2)})
    for b in ['mpi', 'nbi', 'asset']:
        rows.append(dict(year=slot, benchmark=b, sample='lit units', **partial_r(d, b, 'lpc', ['urban', 'larea']).to_dict()))
        rows.append(dict(year=slot, benchmark=b, sample='fixed: lit in 2012 and 2024',
                         **partial_r(d.reindex(FIX_E), b, 'lpc', ['urban', 'larea']).to_dict()))
        for thr, col in [('DN > 0', 'lit0'), ('DN > 9', 'lit9')]:
            rows_lit.append(dict(year=slot, benchmark=b, indicator=thr, share_lit=float(d[col].mean()),
                                 **partial_r(d, b, col, ['urban', 'larea']).to_dict()))
E1 = pd.concat([holm(g) for _, g in pd.DataFrame(rows).groupby('sample', sort=False)]).sort_index()
display(E1)
print('E1b, the lit indicator on all 343 units (its own Holm family)')
E1b = holm(pd.DataFrame(rows_lit))
E1b
''')

# ------------------------------------------------------------------------------------------------
md('sE')

code(r'''
# F1. THE STRICT LIT THRESHOLD (PT1): the switch change of national lit area at each candidate T, against
# its placebo prediction interval, read from tools/build_threshold_test_dmsplike.py.
F1 = pd.DataFrame({T: {'S_T': v['national']['S'], 'PI lo': v['national']['pi'][0], 'PI hi': v['national']['pi'][1],
                       'inside': v['national']['inside'], 'lit units chg': v['lit_units']['change'],
                       'lit units inside': v['lit_units']['inside'], 'depts evaluated': v['n_evaluated'],
                       'depts outside': v['n_dept_fail'], 'S 2016->17': v['national']['S_2016_17'], 'pass': v['pass']}
                   for T, v in THR['by_T'].items()}).T
print('chosen T =', THR['chosen_T'], '|', THR['how'])
F1
''')

code(r'''
# F2. NATIONAL LIT SHARE at DN > 0 and DN > 9, and the share of light above DN 63 (the top-coding
# correction), by year.
g = p.groupby('year')
F2 = pd.DataFrame({'lit share DN > 0': g.n_px_lit_w.sum() / g.n_px_valid_w.sum(),
                   'lit share DN > 9': g.n_px_lit_t_w.sum() / g.n_px_valid_w.sum(),
                   'share of light above DN 63': g.ntl_sum_gt63.sum() / g.ntl_sum.sum(),
                   'units with a pixel above 63': g.n_px_gt63.apply(lambda s: int((s > 0).sum()))})
F2.round(4)
''')

code(r'''
# F3. FIRES (PT4), NON-RESIDENTIAL LIGHT (PT5) AND THE 2016->2017 STEP (VT-F), read from
# tools/build_measurement_tests_dmsplike.py.
print('PT4 fires (an upper bound):', MEAS['PT4']['verdict'], '| max rank change', round(MEAS['PT4']['max_rank_change'], 4),
      '| trends moved > 1 SE', round(100 * MEAS['PT4']['share_trend_moved_gt_1se'], 1), '% | max dept shift',
      round(MEAS['PT4']['max_dept_share_shift_points'], 2), 'points')
fb = pd.Series(MEAS['PT4']['national_fire_share_by_year'])
print('PT4 national share of light in fire-touched pixels (the upper bound), 2014-2024: min', round(100 * fb.min(), 1),
      '% (' + fb.idxmin() + '), max', round(100 * fb.max(), 1), '% (' + fb.idxmax() + ')')
print('PT5 non-residential: material', MEAS['PT5']['material'], '| max national share', round(MEAS['PT5']['max_national_share'], 3),
      'in', MEAS['PT5']['year_of_max'], '| max dept shift', round(MEAS['PT5']['max_dept_share_shift_points'], 2), 'points')
pd.DataFrame({k: {'median dln 2016->17': v['median_dln_2016_2017'], 'PI lo': v['pi']['lo'], 'PI hi': v['pi']['hi'],
                  'outside': v['outside'], 'n': v['n']} for k, v in MEAS['VT_F'].items() if isinstance(v, dict)}).T
''')

# ------------------------------------------------------------------------------------------------
md('sF')

nb = nbf.v4.new_notebook()
nb['cells'] = cells
nb['metadata'] = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
                  'language_info': {'name': 'python'}}
nbf.write(nb, str(OUT))
print('wrote', OUT, 'with', len(cells), 'cells')
