"""Builds exports/ntl-popweighted-bolivia-adm3-viirs-like/bolivia343_validation.ipynb (dataset v3.0).

How credible are the LEVELS and the GROWTH RATES of the Bolivia 343 night-light panel, for the four
uses a paper puts it to: cross-sectional levels, VIIRS-era growth, long-run (1992-2024) dynamics, and
per-person / poverty measures? Every test below was PRE-REGISTERED in AUDIT.md §6.2 (with its
amendments) before it ran; the notebook executes them and reports every statistic with its sample, its
standard error and a confidence interval.

Benchmarks (all independent of the satellite data): INE census population, household electricity and
household assets (asset index, 2001/2012/2024); SDSN Bolivia's Atlas ODS 2026 (every indicator that
measures the municipality); INE department GDP. Inference: standard errors and the p-values of every
partial correlation clustered by PROVINCE (113 clusters), with Conley spatial-HAC SEs (50/100/200 km)
and Moran's I of the residuals as checks; the 9-department GDP regressions use a wild-cluster restricted bootstrap (Webb
weights); unit trends use Prais-Winsten with a pooled AR(1); Holm adjustments within each family.

Code cells live here; the markdown narrative is read from a JSON file written by
validation_notebook_narrative.py AFTER an execution. Run from exports/ntl-popweighted-bolivia-adm3-viirs-like/:
    ~/miniforge3/bin/python tools/validation_notebook_narrative.py /tmp/vnarr.json
    ~/miniforge3/bin/python tools/build_validation_notebook.py bolivia343_validation.ipynb /tmp/vnarr.json
    ~/miniforge3/bin/jupyter nbconvert --to notebook --execute --inplace bolivia343_validation.ipynb
    ~/miniforge3/bin/jupyter nbconvert --to html bolivia343_validation.ipynb
Author: Carlos Mendez (Nagoya University), 2026.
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


md('title', '# Bolivia 343 — how credible are the levels and the growth rates? (v3.0)')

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
DATA = Path('viirs-like-via-bolivia343-boundaries')
DIAG = Path('inputs/ee_diagnostics')
p   = pd.read_csv(DATA / 'ntl_popw_bolivia343_annual_panel_full.csv', dtype={'geo_id': str, 'ine_mun_id': str},
                  float_precision='round_trip')
cb  = pd.read_csv(DATA / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str})
ab  = pd.read_csv(DATA / 'bolivia343_census_assets.csv', dtype={'geo_id': str, 'ine_mun_id': str})
at  = pd.read_csv(DATA / 'bolivia343_sdsn_atlas_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str})
gdp = pd.read_csv(DATA / 'bolivia_dept_gdp_ine.csv')
gdf = gpd.read_file(DATA / 'ntl_popw_bolivia343_annual_boundaries.geojson', engine='pyogrio').sort_values('geo_id')
bridge = json.loads((DATA / 'bolivia343_seam_bridge_tests.json').read_text())
assert len(p) == 343 * 33 and p.geo_id.nunique() == 343
assert len(cb) == 343 * 4 and len(ab) == 343 * 3 and len(gdp) == 9 * 37
units = p.drop_duplicates('geo_id').set_index('geo_id')[['ine_mun_id', 'mun_name', 'dept', 'dept_code', 'area_ea_km2']]
units['prov'] = units.ine_mun_id.str[:4]                     # INE province: the main cluster (113)
cen = gdf.set_index('geo_id').to_crs('ESRI:102033').geometry.centroid
XY = np.c_[cen.x.reindex(units.index), cen.y.reindex(units.index)] / 1000.0      # km, equal-area
D_KM = np.sqrt(((XY[:, None, :] - XY[None, :, :]) ** 2).sum(-1))
W = libpysal.weights.Queen.from_dataframe(gdf.set_index('geo_id').loc[units.index].reset_index(), use_index=False)
if W.islands:                                                 # Coipasa: attach its nearest neighbour
    knn = libpysal.weights.KNN.from_array(XY, k=1)
    W = libpysal.weights.w_union(W, knn)
W.transform = 'r'
print('panel', p.shape, '| provinces', units.prov.nunique(), '| islands in contiguity', W.islands)


def conley_se(X, e, cut):
    """Conley (1999) spatial-HAC standard errors, Bartlett kernel in km on unit centroids."""
    K = np.clip(1 - D_SUB / cut, 0, None)
    Xe = X * e[:, None]
    meat = Xe.T @ K @ Xe
    bread = np.linalg.inv(X.T @ X)
    return np.sqrt(np.diag(bread @ meat @ bread))


def ols(df, y, xs, label=None):
    """OLS of y on xs (+constant). Province-clustered SE (main) and Conley SE at 50/100/200 km."""
    global D_SUB
    d = df[[y] + xs].replace([np.inf, -np.inf], np.nan).dropna()
    idx = units.index.get_indexer(d.index)
    D_SUB = D_KM[np.ix_(idx, idx)]
    X = sm.add_constant(d[xs].values.astype(float)); Y = d[y].values.astype(float)
    r = sm.OLS(Y, X).fit(cov_type='cluster', cov_kwds={'groups': units.prov.values[idx]})
    e = r.resid
    out = {'b': r.params[1], 'se_prov': r.bse[1], 'p_prov': r.pvalues[1], 'R2': r.rsquared, 'n': int(r.nobs)}
    for cut in (50, 100, 200):
        out[f'se_conley{cut}'] = conley_se(X, e, cut)[1]
    out['rho_spearman'] = stats.spearmanr(d[xs[0]], d[y])[0]
    return pd.Series(out, name=label)


def moran_of(series):
    s = series.reindex(units.index)
    ok = s.notna().values
    Ws = libpysal.weights.w_subset(W, [i for i, k in enumerate(ok) if k]) if not ok.all() else W
    Ws.transform = 'r'
    np.random.seed(SEED)                   # esda 2.7 permutes with NumPy's global generator (no seed argument)
    m = Moran(s.values[ok], Ws, permutations=999)
    return pd.Series({'moran_I': m.I, 'p_sim': m.p_sim, 'n': int(ok.sum())})


def partial_r(df, y, x, controls):
    """Partial Pearson correlation of y and x given controls, and its rank twin. Inference is PROVINCE-
    CLUSTERED (AUDIT PR8): the standardised residual of y is regressed on the standardised residual of x,
    whose slope is the partial r, with standard errors clustered on INE's provinces; p and the 95 % CI come
    from that regression (normal approximation). v3.0 cold read, CR2: until then p and the CI were iid."""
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
''')

# ------------------------------------------------------------------------------------------------
md('sA')

code(r'''
# A1. LEVELS vs census population. Light years: 1993 for the 1992 census (1992 is an anomalously low,
# April-December year — AUDIT R3), 2013 for 2012 (2012 is April-December); the census years themselves
# as a sensitivity.
cbw = {y: cb[cb.census_year == y].set_index('geo_id') for y in (1992, 2001, 2012, 2024)}
rows = {}
for cy, ly in [(1992, 1993), (1992, 1992), (2001, 2001), (2012, 2013), (2012, 2012), (2024, 2024)]:
    d = pd.DataFrame({'lpop': np.log(cbw[cy].pop_census), 'lsum': np.log(wide('ntl_sum_area')[ly].where(lambda s: s > 0))})
    rows[f'census {cy} / light {ly}'] = ols(d, 'lsum', ['lpop'])
levels_pop = pd.DataFrame(rows).T
levels_pop
''')

code(r'''
# A2. DEVELOPMENT NET OF SIZE (pre-registered family A2, Holm-adjusted). Partial correlations of
# light per person (census) and of the population-weighted mean with each benchmark, controlling for
# ln population and ln area. Rank versions beside them.
ass = {y: ab[ab.census_year == y].set_index('geo_id') for y in (2001, 2012, 2024)}
atw = at.pivot_table(index='geo_id', columns=['indicator', 'atlas_year'], values='value')
REFY = at.drop_duplicates(['indicator', 'atlas_year']).set_index(['indicator', 'atlas_year']).ref_year
rows = []
def light_at(var, y):
    return wide(var)[y]
tests = []
for cy, ly in [(2001, 2001), (2012, 2013), (2024, 2024)]:
    base = pd.DataFrame({'lpop': np.log(cbw[cy].pop_census), 'larea': np.log(units.area_ea_km2),
                         'lpc': np.log(light_at('ntl_sum_area', ly) / cbw[cy].pop_census),
                         'lpw': np.log(light_at('ntl_pw_mean', ly).where(lambda s: s > 0)),
                         'elec': cbw[cy].elec_rate, 'asset': ass[cy].asset_index,
                         'asset_ne': ass[cy].asset_index_noelec})
    for b in ['elec', 'asset', 'asset_ne']:
        for x in ['lpc', 'lpw']:
            tests.append((f'{cy}', b, x, partial_r(base, b, x, ['lpop', 'larea'])))
for slot in (2012, 2024):
    ly = {2012: 2013, 2024: 2024}[slot]
    base = pd.DataFrame({'lpop': np.log(cbw[slot].pop_census), 'larea': np.log(units.area_ea_km2),
                         'lpc': np.log(light_at('ntl_sum_area', ly) / cbw[slot].pop_census),
                         'lpw': np.log(light_at('ntl_pw_mean', ly).where(lambda s: s > 0))})
    for ind in ['sdg1_2_mpi', 'sdg1_4_nbi', 'sdg4_6_alf', 'sdg9_8_drb']:
        base[ind] = atw[(ind, slot)]
        for x in ['lpc', 'lpw']:
            tests.append((f'Atlas {slot} (ref {REFY[(ind, slot)]})', ind, x, partial_r(base, ind, x, ['lpop', 'larea'])))
A2 = pd.DataFrame([dict(year=a, benchmark=b, light=x, **s.to_dict()) for a, b, x, s in tests])
A2 = holm(A2)
A2
''')

code(r'''
# A3. RESIDENTIAL ELECTRICITY METERING (Ministry of Hydrocarbons and Energy, via the Atlas): kWh per
# person against light per person, 2016 and 2024 (the meters' own years), levels and the 2016->2024 change.
kwh = atw['sdg7_1_cep']
rows = {}
for slot, ly in [(2012, 2016), (2024, 2024)]:
    pc = cb.set_index(['geo_id', 'census_year']).pop_census
    popy = p[p.year == ly].set_index('geo_id').pop_census
    d = pd.DataFrame({'lkwh': np.log(kwh[slot].where(kwh[slot] > 0)),
                      'lpc': np.log(light_at('ntl_sum_area', ly) / popy),
                      'lpw': np.log(light_at('ntl_pw_mean', ly).where(lambda s: s > 0))})
    rows[f'kWh/person {ly} on ln light per person {ly}'] = ols(d, 'lkwh', ['lpc'])
    rows[f'kWh/person {ly} on ln PW mean {ly}'] = ols(d, 'lkwh', ['lpw'])
dk = pd.DataFrame({'dkwh': np.log(kwh[2024] / kwh[2012]),
                   'dpc': np.log((light_at('ntl_sum_area', 2024) / p[p.year == 2024].set_index('geo_id').pop_census) /
                                 (light_at('ntl_sum_area', 2016) / p[p.year == 2016].set_index('geo_id').pop_census)),
                   'dpw': np.log(light_at('ntl_pw_mean', 2024) / light_at('ntl_pw_mean', 2016))})
rows['change 2016->2024: dln kWh/person on dln light per person'] = ols(dk, 'dkwh', ['dpc'])
rows['change 2016->2024: dln kWh/person on dln PW mean'] = ols(dk, 'dkwh', ['dpw'])
A3 = pd.DataFrame(rows).T
A3
''')

code(r'''
# A4. Spatial dependence of the A1 residuals (Moran's I, queen contiguity, 999 permutations).
rows = {}
for cy, ly in [(1992, 1993), (2001, 2001), (2012, 2013), (2024, 2024)]:
    d = pd.DataFrame({'lpop': np.log(cbw[cy].pop_census), 'lsum': np.log(wide('ntl_sum_area')[ly].where(lambda s: s > 0))}).dropna()
    res = smf.ols('lsum ~ lpop', d).fit().resid
    rows[f'census {cy} / light {ly}'] = moran_of(res)
A4 = pd.DataFrame(rows).T
A4
''')

# ------------------------------------------------------------------------------------------------
md('sB')

code(r'''
# B1. VIIRS-ERA GROWTH against the census and Atlas changes (pre-registered family B1, Holm).
# Light change 2013->2024 (2012 is a partial year); controls: the benchmark's initial level, ln light
# per person 2013, ln population and ln area.
pc12, pc24 = cbw[2012].pop_census, cbw[2024].pop_census
L = lambda v, y: wide(v)[y]
G = pd.DataFrame({
    'dlpc': np.log((L('ntl_sum_area', 2024) / pc24) / (L('ntl_sum_area', 2013) / p[p.year == 2013].set_index('geo_id').pop_census)),
    'dlpw': np.log(L('ntl_pw_mean', 2024) / L('ntl_pw_mean', 2013)),
    'delec': cbw[2024].elec_rate - cbw[2012].elec_rate, 'elec0': cbw[2012].elec_rate,
    'dasset': ass[2024].asset_index - ass[2012].asset_index, 'asset0': ass[2012].asset_index,
    'dmpi': atw[('sdg1_2_mpi', 2024)] - atw[('sdg1_2_mpi', 2012)], 'mpi0': atw[('sdg1_2_mpi', 2012)],
    'dnbi': atw[('sdg1_4_nbi', 2024)] - atw[('sdg1_4_nbi', 2012)], 'nbi0': atw[('sdg1_4_nbi', 2012)],
    'dlpop': np.log(pc24 / pc12), 'lpc0': np.log(L('ntl_sum_area', 2013) / p[p.year == 2013].set_index('geo_id').pop_census),
    'lpop': np.log(pc12), 'larea': np.log(units.area_ea_km2)})
tests = []
for b, b0 in [('delec', 'elec0'), ('dasset', 'asset0'), ('dmpi', 'mpi0'), ('dnbi', 'nbi0'), ('dlpop', 'lpop')]:
    for x in ['dlpc', 'dlpw']:
        ctrl = [c for c in [b0, 'lpc0', 'lpop', 'larea'] if c != b]
        tests.append((b, x, partial_r(G, b, x, list(dict.fromkeys(ctrl)))))
B1 = holm(pd.DataFrame([dict(benchmark=b, light=x, **s.to_dict()) for b, x, s in tests]))
B1
''')

code(r'''
# B1b. THE SAME TEST ON FITTED TRENDS (v3.0 cold read, CR4; not pre-registered): the light change is the
# OLS trend of ln light over 2013-2024 with a dummy for 2017-2024 (the January 2017 input step), times 11,
# instead of the 2024-minus-2013 difference. The sample is the units with light in every year.
def fitted_change(var_wide, a=2013, b=2024):
    X = np.log(var_wide.loc[:, a:b].where(var_wide.loc[:, a:b] > 0))
    X = X[np.isfinite(X).all(axis=1)]
    t = np.arange(a, b + 1, dtype=float); D = np.c_[np.ones(len(t)), t - t.mean(), (t >= 2017).astype(float)]
    beta = np.linalg.lstsq(D, X.values.T, rcond=None)[0]
    return pd.Series(beta[1] * (b - a), index=X.index)
GT = G.assign(dlpc=fitted_change(wide('ntl_sum_area') / wide('pop_census')), dlpw=fitted_change(wide('ntl_pw_mean')))
tests = []
for b, b0 in [('delec', 'elec0'), ('dasset', 'asset0'), ('dmpi', 'mpi0'), ('dnbi', 'nbi0'), ('dlpop', 'lpop')]:
    for x in ['dlpc', 'dlpw']:
        ctrl = [c for c in [b0, 'lpc0', 'lpop', 'larea'] if c != b]
        tests.append((b, x, partial_r(GT, b, x, list(dict.fromkeys(ctrl)))))
B1b = holm(pd.DataFrame([dict(benchmark=b, light=x, **s.to_dict()) for b, x, s in tests]))
B1b
''')

code(r'''
# B2. DEPARTMENT GDP (9 departments): within-era FE elasticity of GDP to department light (sum of
# ntl_sum_area), with the wild-cluster restricted bootstrap (Webb weights, 9,999 draws) — CR1 with 9
# clusters over-rejects. Also without the four gas-field units' light (AUDIT R1).
GAS = ['Yapacaní', 'Colpa Bélgica', 'Buena Vista']
gas_ids = set(units.index[units.mun_name.isin(GAS)]) | set(units.index[(units.mun_name == 'Entre Ríos') & (units.dept == 'Cochabamba')])
WEBB = np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)])
import patsy
def wcr(df, y, B=9999):
    """Wild-cluster RESTRICTED bootstrap-t (Webb six-point weights) for the light elasticity in a
    department and year fixed-effects regression, CR1 standard errors clustered by department. Matrix
    form of the statsmodels loop: it reproduces that loop's t-statistics to 1e-10 (verified 2026-12-02)."""
    Xd = patsy.dmatrix('ll + C(dept_code) + C(year)', df, return_type='dataframe')
    X, Xr = np.asarray(Xd), np.asarray(patsy.dmatrix('C(dept_code) + C(year)', df, return_type='dataframe'))
    j = list(Xd.columns).index('ll')                           # patsy puts the numeric term LAST
    Y = df[y].values.astype(float); n, k = X.shape
    cl = df.dept_code.values; ucl = np.unique(cl); G = len(ucl)
    C = (cl[None, :] == ucl[:, None]).astype(float)           # G x n cluster indicator
    XtXi = np.linalg.inv(X.T @ X); w = X @ XtXi[j]
    cr1 = G / (G - 1) * (n - 1) / (n - k)                      # statsmodels' CR1 small-sample factor
    def tstat(Ym):
        b = XtXi @ (X.T @ Ym); U = C @ (w[:, None] * (Ym - X @ b))
        return b[j] / np.sqrt(cr1 * (U ** 2).sum(0)), b[j], np.sqrt(cr1 * (U ** 2).sum(0))
    t0, b0, se0 = (v[0] for v in tstat(Y[:, None]))
    br = np.linalg.lstsq(Xr, Y, rcond=None)[0]; fr, er = Xr @ br, Y - Xr @ br   # the null imposed
    rng = np.random.default_rng(SEED)
    V = np.vstack([rng.choice(WEBB, G) for _ in range(B)])[:, np.searchsorted(ucl, cl)].T
    tb = tstat(fr[:, None] + er[:, None] * V)[0]
    return pd.Series({'elasticity': b0, 'se_cr1': se0, 'p_t8': 2 * stats.t.sf(abs(t0), G - 1),
                      'p_wild': float(np.mean(np.abs(tb) >= abs(t0))), 'clusters': G, 'n': n, 'draws': B})
rows = {}
for lab, drop in [('all units', set()), ('without the gas-field units', gas_ids)]:
    Ld = p[~p.geo_id.isin(drop)].groupby(['dept_code', 'year']).ntl_sum_area.sum().rename('L').reset_index()
    dg = gdp.merge(Ld, on=['dept_code', 'year']).assign(ly=lambda t: np.log(t.gdp_mp), lne=lambda t: np.log(t.gdp_nonextractive_bp),
                                                       ll=lambda t: np.log(t.L))
    for a, z in [(1993, 2011), (2013, 2024)]:
        s = dg[dg.year.between(a, z)]
        rows[(lab, f'{a}-{z}', 'GDP')] = wcr(s, 'ly')
        rows[(lab, f'{a}-{z}', 'non-extractive GDP')] = wcr(s, 'lne')
B2 = pd.DataFrame(rows).T
B2
''')

code(r'''
# B3. UNIT TRENDS 2013-2024: Prais-Winsten with a pooled AR(1) coefficient (estimated from the OLS
# residuals of all units), t(10) critical values. Reported as the distribution of trend / residual SD
# and the share significant; the sample is the units lit in every year (stated).
def pw_trends(var, a, z):
    X = np.log(wide(var).loc[:, a:z]); X = X[np.isfinite(X).all(axis=1)]
    t = np.arange(z - a + 1, dtype=float); T = len(t)
    Xc = np.c_[np.ones(T), t]
    res = X.values - (Xc @ np.linalg.lstsq(Xc, X.values.T, rcond=None)[0]).T
    rho = float(np.sum(res[:, 1:] * res[:, :-1]) / np.sum(res[:, :-1] ** 2))
    out = []
    for g, y in X.iterrows():
        yy = y.values; ys = np.r_[np.sqrt(1 - rho ** 2) * yy[0], yy[1:] - rho * yy[:-1]]
        Xs = np.r_[[np.sqrt(1 - rho ** 2) * Xc[0]], Xc[1:] - rho * Xc[:-1]]
        r = sm.OLS(ys, Xs).fit()
        out.append((g, r.params[1], r.bse[1], np.std(r.resid, ddof=2)))
    o = pd.DataFrame(out, columns=['geo_id', 'slope', 'se', 'sd']).set_index('geo_id')
    crit = stats.t.ppf(0.975, T - 2)
    return o, rho, crit
rows = {}
for var in ['ntl_sum_area', 'ntl_pw_mean']:
    o, rho, crit = pw_trends(var, 2013, 2024)
    rows[var] = pd.Series({'units (lit every year)': len(o), 'pooled AR(1)': rho,
                           'share |t| > t(10) crit': float((o.slope.abs() / o.se > crit).mean()),
                           'share positive slope': float((o.slope > 0).mean()),
                           'median trend / resid SD': float((o.slope / o.sd).median())})
B3 = pd.DataFrame(rows).T
B3
''')

code(r'''
# B4. THE JANUARY 2017 STEP: median dln of the dimmest fifth of units (by 2013-16 mean lit radiance),
# by year, for total light in this panel and in EOG's own fire-masked annual composite (diagnostic D3).
d3 = pd.read_csv(DIAG / 'diag_v3_bolivia343_D3_fire.csv', dtype={'geo_id': str}, float_precision='round_trip')
q = pd.qcut(wide('ntl_mean_lit').loc[:, 2013:2016].mean(axis=1).rank(method='first'), 5, labels=False)
rows = {}
for lab, X in [('this panel, ntl_sum', wide('ntl_sum')),
               ('EOG annual VNL, average_masked', d3.pivot(index='geo_id', columns='year', values='vnl_avg_masked').reindex(units.index))]:
    Lg = np.log(X.where(X > 0))
    rows[lab] = {y: float((Lg[y] - Lg[y - 1])[q == 0].median()) for y in range(2014, 2025)}
B4 = pd.DataFrame(rows).T
B4
''')

# ------------------------------------------------------------------------------------------------
md('sAtlas')

code(r'''
# C1. THE SDSN ATLAS, INDICATOR BY INDICATOR (AUDIT §6.2, amendment 5), in 2012, in 2024 and in the
# change. Every Atlas indicator that measures the municipality itself (38 census, 29 administrative) and
# the composite IDS. Light is averaged over each indicator's own reference years, within 2012-2024.
# Levels: Spearman rho, and the partial correlation net of ln census population and ln area. Change:
# the partial correlation of the indicator's change with the change in ln light, net of the indicator's
# initial level, the light measure's initial level, ln census population (2012) and ln area. p from a
# province-clustered regression of the residuals; Holm within each comparison x light measure, over the
# 67 indicators (the IDS is reported beside them).
META = at.drop_duplicates('indicator').set_index('indicator')[['title', 'kind', 'family', 'expected_sign', 'source']]
VAL = at.pivot_table(index='geo_id', columns=['indicator', 'atlas_year'], values='value').reindex(units.index)
PER = at.drop_duplicates(['indicator', 'atlas_year']).set_index(['indicator', 'atlas_year'])[['ref_start', 'ref_end']]
LIGHT_Y = {'lpw': wide('ntl_pw_mean'), 'lpc': wide('ntl_sum_area') / wide('pop_census')}
LPOP = {y: np.log(cbw[y].pop_census) for y in (2012, 2024)}
LAREA = np.log(units.area_ea_km2)

def light(meas, a, b, shift2012=False):
    a, b = min(max(a, 2012), 2024), max(min(b, 2024), 2012)   # VIIRS years only: 2011 dropped, 2025 -> 2024
    if shift2012 and a == b == 2012:
        a = b = 2013                                    # robustness: a full VIIRS year for the 2012 census
    x = LIGHT_Y[meas].loc[:, a:b].mean(axis=1)
    return np.log(x.where(x > 0))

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
            for slot in (2012, 2024):
                a, b = PER.loc[(ind, slot)]
                r, pv, n, rho = assoc(VAL[(ind, slot)], light(meas, a, b, shift2012), [LPOP[slot], LAREA])
                rows.append(dict(indicator=ind, measure=meas, comparison=str(slot), r=r, p=pv, n=n, rho=rho))
            (a0, b0), (a1, b1) = PER.loc[(ind, 2012)], PER.loc[(ind, 2024)]
            l0, l1 = light(meas, a0, b0, shift2012), light(meas, a1, b1)
            r, pv, n, rho = assoc(VAL[(ind, 2024)] - VAL[(ind, 2012)], l1 - l0, [VAL[(ind, 2012)], l0, LPOP[2012], LAREA])
            rows.append(dict(indicator=ind, measure=meas, comparison='change', r=r, p=pv, n=n, rho=rho))
    t = pd.DataFrame(rows).join(META, on='indicator')
    ind_ = t.kind != 'composite'
    t.loc[ind_, 'p_holm'] = t[ind_].groupby(['comparison', 'measure']).p.transform(lambda s: multipletests(s.values, method='holm')[1])
    t.loc[~ind_, 'p_holm'] = t.loc[~ind_, 'p']
    t['agrees'] = np.sign(t.r) == t.expected_sign
    return t

ATL = atlas_tests()
def summarise(t):
    g = t[(t.kind != 'composite') & (t.expected_sign != 0)]
    return g.groupby(['comparison', 'measure']).apply(lambda x: pd.Series({
        'signed indicators': len(x), 'expected sign (%)': 100 * x.agrees.mean(),
        'expected sign and Holm p < 0.05 (%)': 100 * (x.agrees & (x.p_holm < 0.05)).mean(),
        'median sign-aligned r': float((x.r * x.expected_sign).median())})).round(2)
ATL_SUM = summarise(ATL)
print('indicators:', META.kind.value_counts().to_dict(), '| signed (individual):', int(((META.kind != 'composite') & (META.expected_sign != 0)).sum()))
ATL_SUM
''')

code(r'''
# C2. THE HEADLINE INDICATORS, population-weighted mean: partial r (Holm p < 0.05 marked *), and the
# raw Spearman rho of the levels.
HEAD = ['index_sdg', 'sdg1_2_mpi', 'sdg1_4_nbi', 'sdg1_4_ssb', 'sdg7_1_cae', 'sdg7_1_cep', 'sdg1_4_eep', 'sdg4_6_alf',
        'sdg4_3_aem', 'sdg4_3_esm', 'sdg6_2_cas', 'sdg9_8_ci', 'sdg11_1_ava', 'sdg8_10_dsb']
def show(t, meas, inds):
    x = t[(t.measure == meas) & t.indicator.isin(inds)].copy()
    x['cell'] = x.r.map('{:+.2f}'.format) + np.where(x.p_holm < 0.05, '*', ' ')
    w = x.pivot(index='indicator', columns='comparison', values='cell')[['2012', '2024', 'change']]
    rho = x.pivot(index='indicator', columns='comparison', values='rho')[['2012', '2024']].round(2).add_prefix('rho ')
    out = META.loc[inds, ['title', 'expected_sign']].join(w).join(rho)
    out['n change'] = x[x.comparison == 'change'].set_index('indicator').n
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
# C4. SIGN-ALIGNED partial r (r x expected sign; > 0 means the expected direction) of the population-
# weighted mean, for the signed indicators, in 2012, in 2024 and in the change.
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
ax.set_title('The SDSN Atlas against the population-weighted mean: 2012, 2024 and the change')
fig.tight_layout(); plt.show()
''')

code(r'''
# C5. ROBUSTNESS: 2013 light for the comparisons whose reference year is 2012 (2012 averages April-December).
ATL13 = atlas_tests(shift2012=True)
m = ATL.merge(ATL13, on=['indicator', 'measure', 'comparison'], suffixes=('', '_13'))
print('median |r(2013 light) - r(2012 light)|, by comparison:',
      m.assign(d=(m.r_13 - m.r).abs()).groupby('comparison').d.median().round(3).to_dict())
summarise(ATL13)
''')

code(r'''
# C6. THE CHANGE ON FITTED TRENDS (v3.0 cold read, CR4; not pre-registered): the light change is the trend
# of ln light over 2012-2024 with a dummy for 2017-2024, times 12, for every indicator; the units with
# light in every year. Controls as in C1 (the light measure's initial level is its 2012 value).
TRD = {meas: fitted_change(LIGHT_Y[meas], 2012, 2024) for meas in ('lpw', 'lpc')}
rows = []
for ind in META.index:
    for meas in ('lpw', 'lpc'):
        l0 = light(meas, *PER.loc[(ind, 2012)])
        r, pv, n, rho = assoc(VAL[(ind, 2024)] - VAL[(ind, 2012)], TRD[meas], [VAL[(ind, 2012)], l0, LPOP[2012], LAREA])
        rows.append(dict(indicator=ind, measure=meas, comparison='change (trend)', r=r, p=pv, n=n, rho=rho))
ATLT = pd.DataFrame(rows).join(META, on='indicator')
ind_ = ATLT.kind != 'composite'
ATLT.loc[ind_, 'p_holm'] = ATLT[ind_].groupby('measure').p.transform(lambda s: multipletests(s.values, method='holm')[1])
ATLT.loc[~ind_, 'p_holm'] = ATLT.loc[~ind_, 'p']
ATLT['agrees'] = np.sign(ATLT.r) == ATLT.expected_sign
summarise(ATLT)
''')

# ------------------------------------------------------------------------------------------------
md('sC')

code(r'''
# D1. THE RECONSTRUCTED ERA against Chiovelli et al.'s (2026) harmonized DMSP series (D) — PR7: levels in 1993 and
# 2001 against census population, electricity (and assets in 2001), stratified by whether D sees light.
d6 = pd.read_csv(DIAG / 'diag_v3_bolivia343_D6_dmsplike.csv', dtype={'geo_id': str}, float_precision='round_trip')
Dw = d6.pivot(index='geo_id', columns='year', values='dl_sum').reindex(units.index)
rows = {}
for cy, ly in [(1992, 1993), (2001, 2001)]:
    d = pd.DataFrame({'pop': np.log(cbw[cy].pop_census), 'elec': cbw[cy].elec_rate,
                      'cheng': np.log1p(wide('ntl_sum')[ly]), 'dmsp': np.log1p(Dw[ly]), 'det': Dw[ly] > 0})
    if cy == 2001: d['asset'] = ass[2001].asset_index
    for b in [c for c in ['pop', 'elec', 'asset'] if c in d]:
        for lab, m in [('all', slice(None)), ('DMSP detects', d.det), ('DMSP sees nothing', ~d.det)]:
            dd = d[m] if not isinstance(m, slice) else d
            rows[(f'census {cy} / light {ly}', b, lab)] = pd.Series({
                'rho_reconstruction': stats.spearmanr(dd[b], dd.cheng)[0],
                'rho_dmsp': stats.spearmanr(dd[b], dd.dmsp)[0] if dd.dmsp.std() > 0 else np.nan, 'n': len(dd)})
D1 = pd.DataFrame(rows).T
D1
''')

code(r'''
# D2. Changes 1993 -> 2001 against census changes 1992 -> 2001 (1993 replaces the anomalous 1992).
c92, c01 = cbw[1992], cbw[2001]
d = pd.DataFrame({'dpop': np.log(c01.pop_census / c92.pop_census), 'delec': c01.elec_rate - c92.elec_rate,
                  'dl': np.log(wide('ntl_sum')[2001] / wide('ntl_sum')[1993]), 'dd': np.log(Dw[2001] / Dw[1993]),
                  'elec0': c92.elec_rate, 'lpop': np.log(c92.pop_census), 'larea': np.log(units.area_ea_km2)})
D2 = pd.DataFrame({f'{b} ~ {x}': partial_r(d, b, x, ['elec0', 'lpop', 'larea'] if b == 'delec' else ['lpop', 'larea'])
                   for b in ['dpop', 'delec'] for x in ['dl', 'dd']}).T
D2
''')

code(r'''
# D3. THE SEAM BRIDGE (PR6): the pre-registered tests, read from tools/build_seam_bridge.py's report.
print('T1 out-of-sample mapping:', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in bridge['T1'].items()})
rows = {}
for k, v in bridge['candidates'].items():
    rows[k] = {'units': v['n_units'], 'T1': v['T1'], 'T2 elec diff CI': v['T2']['d_elec']['diff_ci'],
               'T2 asset diff CI': v['T2']['d_asset']['diff_ci'], 'T2': v['T2']['passed'],
               'T3 shift': v['T3']['shift'], 'T3': v['T3']['passed'], 'all three': v['passed']}
print('decision:', bridge['decision'])
D3 = pd.DataFrame(rows).T
D3
''')

code(r'''
# D4. THE GAS-FIELD UNITS (AUDIT R1): their share of national light, and of non-residential light.
gas_share = p[p.geo_id.isin(gas_ids)].groupby('year').ntl_sum.sum() / p.groupby('year').ntl_sum.sum()
nat = p.groupby('year').ntl_sum.sum(); nat_x = p[~p.geo_id.isin(gas_ids)].groupby('year').ntl_sum.sum()
D4 = pd.DataFrame({'gas units share of national light': gas_share,
                   'dln national light': np.log(nat).diff(), 'dln without gas units': np.log(nat_x).diff()})
if 'nonres_share' in p:
    D4['national non-residential share'] = (p.ntl_sum * p.nonres_share).groupby(p.year).sum() / nat
D4.loc[1992:2003].round(3)
''')

# ------------------------------------------------------------------------------------------------
md('sD')

code(r'''
# E1. PER PERSON AND POVERTY: light per person on census population against poverty and assets, in
# levels (2012/2013 and 2024) and in changes, controlling for urbanization where known.
rows = []
for slot, ly in [(2012, 2013), (2024, 2024)]:
    d = pd.DataFrame({'lpc': np.log(light_at('ntl_sum_area', ly) / cbw[slot].pop_census),
                      'mpi': atw[('sdg1_2_mpi', slot)], 'nbi': atw[('sdg1_4_nbi', slot)],
                      'asset': ass[slot].asset_index, 'urban': ass[slot].urban_hh_share if slot == 2012 else
                      at[at.atlas_year == 2024].drop_duplicates('geo_id').set_index('geo_id').urbanization_2024 / 100,
                      'larea': np.log(units.area_ea_km2)})
    for b in ['mpi', 'nbi', 'asset']:
        rows.append(dict(year=slot, benchmark=b, **partial_r(d, b, 'lpc', ['urban', 'larea']).to_dict()))
E1 = holm(pd.DataFrame(rows))
E1
''')

code(r'''
# E2. THE WEIGHT: WorldPop R2025A (uses a night-light covariate) against GHS-POP 2020 (does not),
# fixed-weight population-weighted means on the native grids (diagnostic D4).
import glob
d4 = pd.concat([pd.read_csv(f, dtype={'geo_id': str}, float_precision='round_trip') for f in sorted(glob.glob(str(DIAG / 'diag_v3_bolivia343_D4_pwnative_*.csv')))])
d4 = d4.assign(pw_wp=d4.pw24 / d4.w24, pw_ghs=d4.pwghs / d4.wghs)
rows = {}
for y in (2001, 2013, 2024):
    s = d4[d4.year == y]
    rows[y] = pd.Series({'spearman WP vs GHS': stats.spearmanr(s.pw_wp, s.pw_ghs, nan_policy='omit')[0],
                         'median ln(GHS / WP)': float(np.nanmedian(np.log(s.pw_ghs / s.pw_wp))),
                         'p05 ln(GHS / WP)': float(np.nanpercentile(np.log(s.pw_ghs / s.pw_wp), 5)),
                         'p95 ln(GHS / WP)': float(np.nanpercentile(np.log(s.pw_ghs / s.pw_wp), 95))})
E2 = pd.DataFrame(rows).T
E2
''')

# ------------------------------------------------------------------------------------------------
md('sE')

code(r'''
# F1. THE LIT THRESHOLD: national share of lit pixel-equivalents at or below each candidate T, by year
# (diagnostic D1). The floor rises in steps; T = 0.4 nW is the pre-registered choice (AUDIT §6.5).
d1 = pd.read_csv(DIAG / 'diag_v3_bolivia343_D1_annual.csv', dtype={'geo_id': str}, float_precision='round_trip')
TH = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0]
nat1 = d1.groupby('year')[[f'n_le{k}' for k in range(10)] + ['n_all']].sum()
F1 = (nat1[[f'n_le{k}' for k in range(10)]].div(nat1.n_all, axis=0) * 100).set_axis(TH, axis=1)
F1.loc[[1995, 2005, 2011, 2012, 2013, 2016, 2017, 2018, 2020, 2022, 2024]].round(2)
''')

code(r'''
# F2. Fires and flares (diagnostic D3): night-fire excess as a share of national light, and the units
# where it is largest (they are gas fields).
# Both shares divide by the unit's total light on the LIGHT grid (diagnostic D1, s_all), as the shipped
# fire_excess_share does: the fire excess itself is measured there (v3.0 cold read, CR11).
d3a = d3.merge(d1[['geo_id', 'year', 's_all']], on=['geo_id', 'year']).merge(p[['geo_id', 'year', 'mun_name', 'dept', 'fire_excess_share']], on=['geo_id', 'year'])
F2n = d3a.groupby('year').s_excess.sum() / d3a.groupby('year').s_all.sum() * 100
print('national fire excess share by year (%):', F2n.round(2).to_dict())
F2 = d3a.nlargest(10, 'fire_excess_share')[['mun_name', 'dept', 'year', 's_all', 'fire_excess_share']]
F2
''')

# ------------------------------------------------------------------------------------------------
md('sF')

nb = nbf.v4.new_notebook()
nb['cells'] = cells
nb['metadata'] = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'},
                  'language_info': {'name': 'python'}}
nbf.write(nb, str(OUT))
print('wrote', OUT, 'with', len(cells), 'cells')
