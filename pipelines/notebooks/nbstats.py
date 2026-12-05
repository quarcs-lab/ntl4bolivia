"""nbstats: the statistics of the validation and anomaly notebooks of the four NTL4Bolivia datasets: one
notebook of each kind per evaluated statistic (the plain mean `ntl_mean` and the PW mean `ntl_pw`).

Imported by the executed notebooks (datasets/<id>/notebooks/{validation,anomalies}.ipynb, which put
pipelines/ and pipelines/notebooks/ on sys.path) and by the builders (build_validation.py, build_anomaly.py
through nbbuild.py), which read the summary each notebook writes and fill the markdown with its numbers.

Ported from the legacy builders (legacy/ntl-popweighted-bolivia-adm3-{viirs,dmsp}-like/tools/
build_validation_notebook.py and build_anomaly_notebook.py): conley_se, ols, partial_r, holm, the
wild-cluster restricted bootstrap (Webb weights), Prais-Winsten unit trends with a pooled AR(1), Moran's I
and LISA, and the anomaly detectors (one-year spikes and dips against an era's robust noise scale,
piecewise-linear breaks with the legacy penalty 6 sigma^2 log T, spatial outliers, corroboration).

Changed after AUDIT_2026-12.md, Appendix A:
  F10  unit trends: beside the uncorrected Prais-Winsten test, a bias-corrected pooled AR(1) (indirect
       inference on the trend design, by simulation) and a fixed-b HAC test (Bartlett kernel, bandwidth T,
       critical value simulated for the design); trend / residual s.d. reported;
  F33  LISA: two-sided permutation p-values with a Benjamini-Hochberg FDR across the units; the folded
       one-sided p_sim of esda's default ('directed') and the count expected by chance are reported beside;
  F34  partial r: its 95 % interval comes from a bootstrap of r over INE provinces (the clusters);
  F59  sigma-convergence: slopes within an era only; the change across the seam is reported apart;
  F60  light per person is the series' total light / census population interpolated between censuses
       (`ntl_pc_census`), never WorldPop 2024;
  F61  growth tests control for the light measure's own initial level (and are also shown without it).
The breaks use an exact optimal-partitioning search under the legacy penalty instead of `ruptures` (PELT
returns the same optimum); `giddy`, `mapclassify` and `seaborn` are not used.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

SEED = 20261204
WEBB = np.array([-math.sqrt(1.5), -1.0, -math.sqrt(0.5), math.sqrt(0.5), 1.0, math.sqrt(1.5)])
STEP_YEAR = 2017                       # the January 2017 step of the VIIRS inputs (both series)
CENSUS_YEARS = (1992, 2001, 2012, 2024)
ASSET_YEARS = (2001, 2012, 2024)
ATLAS_SLOTS = (2012, 2024)


# ============================================================================================ locations
def repo_root(start=None) -> Path:
    """The repository: the first parent of `start` (default: the working directory) holding
    pipelines/registry.py. A notebook runs in datasets/<id>/notebooks/, three levels below it."""
    p = Path(start or Path.cwd()).resolve()
    for q in [p, *p.parents]:
        if (q / 'pipelines' / 'registry.py').exists():
            return q
    raise FileNotFoundError('pipelines/registry.py not found above ' + p.name)


def fmt_float(x) -> str:
    """Table display: three decimals, scientific notation for small p-values."""
    return f'{x:.2e}' if 0 < abs(x) < 1e-3 else f'{x:.3f}'


def rel(path) -> str:
    """A path relative to the repository (outputs never carry absolute paths)."""
    return Path(path).resolve().relative_to(repo_root(Path(path).resolve().parent)).as_posix()


# ============================================================================================ data
def load(dataset_id: str, statistic: str) -> SimpleNamespace:
    """Everything both notebooks read, aligned on the 343 units in geo_id order. `statistic`: an evaluated
    statistic (ntl_mean or ntl_pw); D.M is its column in the dataset's panel (ntl_mean_rh in a reharmonized one)."""
    import geopandas as gpd
    from registry import DS, REPO, SHARED, STATS, YEARS
    d = DS[dataset_id]
    st = STATS[statistic]
    assert st.evaluated, f'{statistic} is not an evaluated statistic'
    s = d.series
    P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    U = (pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str, 'prov_id': str})
         .set_index('geo_id').sort_index())
    assert len(P) == len(U) * len(YEARS) and not P.duplicated(['geo_id', 'year']).any()
    assert set(P.geo_id) == set(U.index)

    def wide(df, col):
        return df.pivot(index='geo_id', columns='year', values=col).reindex(U.index)[YEARS]

    # The auxiliary series of the anomaly notebook: columns of the series' ORIGINAL panel (in a reharmonized
    # dataset too: they keep the source's scale), with the census population.
    O = P if not d.rh else pd.read_csv(d.twin.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
    popc_long = pd.read_csv(SHARED / 'bolivia343_population_annual_census.csv', dtype={'geo_id': str})
    aux = O[['geo_id', 'year', 'ntl_sum', 'n_px_lit', 'ntl_sum_lit', 'ntl_mean_lit', 'share_lit', 'ntl_pc_census']].merge(
        popc_long[['geo_id', 'year', 'pop_census']], on=['geo_id', 'year'], how='left', validate='1:1')
    cbl = pd.read_csv(SHARED / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    abl = pd.read_csv(SHARED / 'bolivia343_census_assets.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    at = pd.read_csv(SHARED / 'bolivia343_sdsn_atlas_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str},
                     low_memory=False)
    ids = {y: at[(at.indicator == 'index_sdg') & (at.atlas_year == y)].set_index('geo_id').value.reindex(U.index)
           for y in ATLAS_SLOTS}
    ids_ref = {y: int(at[(at.indicator == 'index_sdg') & (at.atlas_year == y)].ref_year.iloc[0]) for y in ATLAS_SLOTS}
    gdf = gpd.read_file(REPO / 'pipelines' / 'inputs' / 'boundaries' / 'bolivia343.geojson', engine='pyogrio')
    gdf = gdf.set_index('geo_id').reindex(U.index)
    assert gdf.geometry.notna().all()
    D = SimpleNamespace(
        id=dataset_id, d=d, s=s, stat=statistic, family=st.family, M=d.col(st), years=list(YEARS), P=P, U=U,
        wide=wide, X=wide(P, d.col(st)),
        aux=aux, auxw=lambda col: wide(aux, col),
        cb={y: g.set_index('geo_id').reindex(U.index) for y, g in cbl.groupby('census_year')},
        ab={y: g.set_index('geo_id').reindex(U.index) for y, g in abl.groupby('census_year')},
        popc=wide(popc_long, 'pop_census'),
        ids=ids, ids_ref=ids_ref, gdp=pd.read_csv(SHARED / 'bolivia_dept_gdp_ine.csv'), gdf=gdf,
        prov=pd.factorize(U.prov_id)[0], area=U.area_geod_km2,
    )
    D.era1 = list(range(s.era1[0], s.era1[1] + 1))
    D.era2 = list(range(s.era2[0], s.era2[1] + 1))
    D.partial = tuple(s.partial_years)
    D.full1 = [y for y in D.era1 if y not in D.partial]          # full years of each era
    D.full2 = [y for y in D.era2 if y not in D.partial]
    D.lnX = np.log(D.X.where(D.X > 0))                            # pure log: a zero is missing
    return D


def light_year(D, cy: int) -> int:
    """The light year matched with a census (or Atlas) year: the year itself, or the next one when it is a
    partial (April-December) year of the series."""
    return cy + 1 if cy in D.partial else cy


def era_of(D, y: int) -> int:
    return 1 if y <= D.s.era1[1] else 2


def era_label(D, y: int) -> str:
    return f'era {era_of(D, y)}' + (', partial year' if y in D.partial else '')


def dept_weights(D) -> pd.DataFrame:
    """Weights that turn the unit values into a department value of the same statistic: land pixels (`n_px`,
    plain mean) or WorldPop 2024 population (`pop_wp_2024`, PW mean); both are columns of every panel."""
    return D.wide(D.P, 'n_px' if D.family == 'mean' else 'pop_wp_2024')


def seam_windows(s, L, step=STEP_YEAR):
    """The ordinary windows of length L of a series: inside one era, no partial year, not across January 2017
    (as pipelines/reharmonize/seam_stats.py and the evaluation's C1)."""
    out = []
    for e0, e1 in (s.era1, s.era2):
        for t in range(e0, e1 - L + 1):
            if set(range(t, t + L + 1)) & set(s.partial_years) or t < step <= t + L:
                continue
            out.append((t, t + L))
    return out


def seam_z(P, col, s):
    """The median unit's log change of `col` across the seam against the ordinary windows: the same numbers as
    pipelines/reharmonize/seam_stats.py (units at 0 in either year drop out)."""
    import warnings
    a, b = s.seam
    W = seam_windows(s, b - a)
    M = P.pivot(index='geo_id', columns='year', values=col)
    Lg = np.log(M.where(M > 0))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        med = lambda t0, t1: float(np.nanmedian(Lg[t1] - Lg[t0]))
        o = np.array([med(*w) for w in W])
        x = med(a, b)
    c = float(np.median(o))
    mad = 1.4826 * float(np.median(np.abs(o - c)))
    p = (int(np.sum(np.abs(o - c) >= abs(x - c))) + 1) / (len(o) + 1)
    return {'seam_median_change': x, 'ordinary_median': c, 'ordinary_mad': mad,
            'z': (x - c) / mad if mad > 0 else None, 'rank_p': p, 'windows': len(W)}


# ============================================================================================ space
def spatial(D, island_k=1):
    """Centroid distances (km, South America Albers equal-area) for Conley SEs, and queen contiguity with
    the one island (Coipasa) attached to its nearest neighbour, row-standardised."""
    import libpysal
    cen = D.gdf.to_crs('ESRI:102033').geometry.centroid
    XY = np.c_[cen.x.to_numpy(), cen.y.to_numpy()] / 1000.0
    D.DKM = np.sqrt(((XY[:, None, :] - XY[None, :, :]) ** 2).sum(-1))
    g = D.gdf.reset_index()
    Wq = libpysal.weights.Queen.from_dataframe(g, use_index=False, silence_warnings=True)
    D.islands = [D.U.index[i] for i in Wq.islands]
    if Wq.islands:
        knn = libpysal.weights.KNN.from_array(XY, k=island_k, silence_warnings=True)
        Wq = libpysal.weights.attach_islands(Wq, knn, silence_warnings=True)
    Wq.transform = 'r'
    D.W = Wq
    return D


def conley_se(X, e, Dsub, cut):
    """Conley (1999) spatial-HAC standard errors, Bartlett kernel in km between unit centroids."""
    K = np.clip(1 - Dsub / cut, 0, None)
    Xe = X * e[:, None]
    bread = np.linalg.inv(X.T @ X)
    return np.sqrt(np.diag(bread @ (Xe.T @ K @ Xe) @ bread))


def ols(df, y, xs, D):
    """OLS of y on xs (+ constant), across units. Province-clustered SE and p (the main inference),
    Conley SEs at 50/100/200 km as a check, R2, n and the Spearman correlation of y with xs[0]."""
    import statsmodels.api as sm
    from scipy import stats
    d = df[[y] + xs].replace([np.inf, -np.inf], np.nan).dropna()
    idx = D.U.index.get_indexer(d.index)
    X = sm.add_constant(d[xs].to_numpy(float), has_constant='add')
    Y = d[y].to_numpy(float)
    r = sm.OLS(Y, X).fit(cov_type='cluster', cov_kwds={'groups': D.prov[idx]})
    out = {'b': r.params[1], 'se_prov': r.bse[1], 'p_prov': r.pvalues[1], 'R2': r.rsquared, 'n': int(r.nobs)}
    Dsub = D.DKM[np.ix_(idx, idx)]
    for cut in (50, 100, 200):
        out[f'se_conley{cut}'] = conley_se(X, np.asarray(r.resid), Dsub, cut)[1]
    out['spearman'] = stats.spearmanr(d[xs[0]], d[y])[0]
    return pd.Series(out, dtype=object), pd.Series(np.asarray(r.resid), index=d.index)


def moran(values, D, permutations=999, seed=SEED):
    """Global Moran's I (row-standardised queen contiguity, 999 permutations) on the units with a value;
    units left without a neighbour by the subset are dropped. p_sim is esda's (one-sided, positive)."""
    import libpysal
    from esda.moran import Moran
    v = pd.Series(values).reindex(D.U.index).to_numpy(float)
    ok = np.isfinite(v)
    ids = [i for i in D.W.id_order if ok[i]]
    Ws = D.W
    if not ok.all():
        while True:
            Ws = libpysal.weights.w_subset(D.W, ids, silence_warnings=True)
            if not Ws.islands:
                break
            ids = [i for i in ids if i not in set(Ws.islands)]
    Ws.transform = 'r'
    np.random.seed(seed)               # esda's Moran permutes with NumPy's global generator
    m = Moran(v[ids], Ws, permutations=permutations)
    return {'I': float(m.I), 'p_sim': float(m.p_sim), 'n': len(ids)}


# ============================================================================================ correlations
def _resid(C, Y):
    return Y - C @ np.linalg.lstsq(C, Y, rcond=None)[0]


def partial_r(df, y, x, controls, D, B=1999, seed=SEED):
    """Partial Pearson correlation of y and x given the controls (each residualised on the controls and a
    constant), across units.
    - ci_lo, ci_hi: 95 % percentile interval from a bootstrap of r over INE provinces (B draws of the 113
      clusters with replacement; the residualisation is re-estimated in every draw). This is an interval for
      r itself, not for the slope of one standardised residual on the other (AUDIT 2026-12, F34).
    - p: from the regression of the standardised residual of y on that of x, with province-clustered
      standard errors (a test of no partial association).
    - partial_rank_r: the same correlation on ranks. n: units with every variable."""
    import statsmodels.api as sm
    d = df[[y, x] + controls].replace([np.inf, -np.inf], np.nan).dropna()
    n = len(d)
    C = np.c_[np.ones(n), d[controls].to_numpy(float)]
    Z = d[[y, x]].to_numpy(float)
    R = _resid(C, Z)
    r = float(np.corrcoef(R[:, 0], R[:, 1])[0, 1])
    g = D.prov[D.U.index.get_indexer(d.index)]
    zs = (R - R.mean(0)) / R.std(0)
    f = sm.OLS(zs[:, 0], sm.add_constant(zs[:, 1])).fit(cov_type='cluster', cov_kwds={'groups': g})
    # the province bootstrap of r, vectorised: each draw is a vector of cluster counts -> unit weights
    rng = np.random.default_rng(seed)
    ug, gi = np.unique(g, return_inverse=True)
    G = len(ug)
    draws = rng.integers(0, G, size=(B, G))
    cnt = np.zeros((B, G))
    np.add.at(cnt, (np.repeat(np.arange(B), G), draws.ravel()), 1.0)
    Wt = cnt[:, gi]                                                   # B x n
    CtWC = np.einsum('bi,ij,ik->bjk', Wt, C, C)
    CtWZ = np.einsum('bi,ij,il->bjl', Wt, C, Z)
    beta = np.linalg.pinv(CtWC) @ CtWZ                                # B x k x 2
    Rb = Z[None] - np.einsum('ij,bjl->bil', C, beta)                  # B x n x 2
    sxy = (Wt * Rb[..., 0] * Rb[..., 1]).sum(1)
    sxx = (Wt * Rb[..., 0] ** 2).sum(1)
    syy = (Wt * Rb[..., 1] ** 2).sum(1)
    rb = sxy / np.sqrt(sxx * syy)
    lo, hi = np.nanpercentile(rb, [2.5, 97.5])
    Rk = d.rank().to_numpy(float)
    Ck = np.c_[np.ones(n), Rk[:, 2:]]
    RR = _resid(Ck, Rk[:, :2])
    rr = float(np.corrcoef(RR[:, 0], RR[:, 1])[0, 1])
    return pd.Series({'partial_r': r, 'ci_lo': float(lo), 'ci_hi': float(hi), 'boot_se': float(np.nanstd(rb)),
                      'p': float(f.pvalues[1]), 'partial_rank_r': rr, 'n': n, 'clusters': int(G)}, dtype=object)


def holm(df, col='p', by=None, out='p_holm'):
    """Holm adjustment of `col`, within each group of `by` (or over the whole table)."""
    from statsmodels.stats.multitest import multipletests
    df = df.copy()
    if by is None:
        df[out] = multipletests(df[col].to_numpy(float), method='holm')[1]
    else:
        df[out] = df.groupby(by, sort=False)[col].transform(lambda s: multipletests(s.to_numpy(float), method='holm')[1])
    return df


def bh(p):
    """Benjamini-Hochberg adjusted p-values (q-values)."""
    from statsmodels.stats.multitest import multipletests
    p = np.asarray(p, float)
    return multipletests(p, method='fdr_bh')[1]


# ============================================================================================ departments
def wild_cluster(df, y, B=1999, seed=SEED):
    """Elasticity of y to ll (ln department light) with department and year fixed effects, CR1 standard
    errors clustered by department, and the wild-cluster RESTRICTED bootstrap-t (Webb six-point weights,
    B draws; ported unchanged from the legacy builders, which used 9,999 draws)."""
    import patsy
    from scipy import stats
    Xd = patsy.dmatrix('ll + C(dept_code) + C(year)', df, return_type='dataframe')
    X = np.asarray(Xd)
    Xr = np.asarray(patsy.dmatrix('C(dept_code) + C(year)', df, return_type='dataframe'))
    j = list(Xd.columns).index('ll')
    Y = df[y].to_numpy(float)
    n, k = X.shape
    cl = df.dept_code.to_numpy()
    ucl = np.unique(cl)
    G = len(ucl)
    Cm = (cl[None, :] == ucl[:, None]).astype(float)
    XtXi = np.linalg.inv(X.T @ X)
    w = X @ XtXi[j]
    cr1 = G / (G - 1) * (n - 1) / (n - k)

    def tstat(Ym):
        b = XtXi @ (X.T @ Ym)
        Uc = Cm @ (w[:, None] * (Ym - X @ b))
        se = np.sqrt(cr1 * (Uc ** 2).sum(0))
        return b[j] / se, b[j], se

    t0, b0, se0 = (v[0] for v in tstat(Y[:, None]))
    br = np.linalg.lstsq(Xr, Y, rcond=None)[0]
    fr, er = Xr @ br, Y - Xr @ br
    rng = np.random.default_rng(seed)
    V = rng.choice(WEBB, size=(B, G))[:, np.searchsorted(ucl, cl)].T
    tb = tstat(fr[:, None] + er[:, None] * V)[0]
    return pd.Series({'elasticity': b0, 'se_cr1': se0, 'p_t': 2 * stats.t.sf(abs(t0), G - 1),
                      'p_wild': float(np.mean(np.abs(tb) >= abs(t0))), 'clusters': G, 'n': n, 'draws': B}, dtype=object)


# ============================================================================================ unit trends
def trend_design(years, step_year=None):
    """Constant, centred year and, when the window contains it, a step from `step_year` on."""
    t = np.asarray(years, float)
    cols = [np.ones_like(t), t - t.mean()]
    if step_year is not None and min(years) < step_year <= max(years):
        cols.append((t >= step_year).astype(float))
    return np.column_stack(cols)


def _ols_resid(Y, X):
    return Y - (X @ np.linalg.lstsq(X, Y.T, rcond=None)[0]).T


def pooled_rho(E):
    """One AR(1) coefficient pooled over units, from detrended residuals (the legacy estimator)."""
    return float(np.sum(E[:, 1:] * E[:, :-1]) / np.sum(E[:, :-1] ** 2))


def rho_bias_map(X, grid=None, nsim=4000, seed=SEED):
    """E[pooled rho-hat] as a function of the true AR(1) rho, for series of this design (by simulation,
    common random numbers across rho, stationary start). The pooled estimator is biased towards zero
    when T is short; the map is inverted to correct it (indirect inference)."""
    grid = np.r_[np.round(np.arange(-0.5, 0.951, 0.05), 2), 0.97, 0.99] if grid is None else np.asarray(grid)
    T = X.shape[0]
    u = np.random.default_rng(seed).standard_normal((nsim, T))
    out = []
    for rho in grid:
        e = np.empty_like(u)
        e[:, 0] = u[:, 0] / math.sqrt(1 - rho ** 2)
        for t in range(1, T):
            e[:, t] = rho * e[:, t - 1] + u[:, t]
        out.append(pooled_rho(_ols_resid(e, X)))
    return grid, np.array(out)


def bias_corrected_rho(rho_hat, X, nsim=4000, seed=SEED):
    """The rho whose expected pooled estimate equals rho_hat (capped at the grid's ends, 0.99 at most).
    Also returns whether it was capped and the expected estimate at rho = 0, 0.5, 0.8 and 0.99."""
    grid, m = rho_bias_map(X, nsim=nsim, seed=seed)
    capped = bool(rho_hat > m.max())
    at = {str(r): float(np.interp(r, grid, m)) for r in (0.0, 0.5, 0.8, 0.99)}
    return float(np.interp(rho_hat, m, grid)), capped, at


def prais_winsten(Y, X, rho, j=1):
    """Prais-Winsten GLS of every row of Y (units x T) on X with a given AR(1) rho: slope j, its SE, t."""
    a = math.sqrt(1 - rho ** 2)
    Xs = np.vstack([a * X[:1], X[1:] - rho * X[:-1]])
    Ys = np.column_stack([a * Y[:, :1], Y[:, 1:] - rho * Y[:, :-1]])
    XtXi = np.linalg.inv(Xs.T @ Xs)
    Bh = Ys @ Xs @ XtXi
    E = Ys - Bh @ Xs.T
    s2 = (E ** 2).sum(1) / (X.shape[0] - X.shape[1])
    se = np.sqrt(s2 * XtXi[j, j])
    return Bh[:, j], se, Bh[:, j] / se


def fixedb_t(Y, X, j=1, b=1.0):
    """OLS slope j of every row of Y on X, with a Bartlett-kernel HAC standard error of bandwidth b*T
    (fixed-b; Kiefer and Vogelsang 2005)."""
    T = X.shape[0]
    a = (np.linalg.inv(X.T @ X) @ X.T)[j]                 # slope = a @ y
    E = _ols_resid(Y, X)
    lag = np.abs(np.subtract.outer(np.arange(T), np.arange(T)))
    K = np.clip(1 - lag / (b * T), 0, None)
    U = E * a
    var = np.einsum('nt,ts,ns->n', U, K, U)
    return (Y @ a) / np.sqrt(var)


def fixedb_crit(X, j=1, b=1.0, nsim=20000, seed=SEED, level=0.95):
    """The two-sided critical value of fixedb_t for this design, simulated under i.i.d. normal errors
    (the fixed-b limit is free of the error's serial correlation)."""
    E = np.random.default_rng(seed).standard_normal((nsim, X.shape[0]))
    return float(np.quantile(np.abs(fixedb_t(E, X, j, b)), level))


def unit_trends(D, years, step_year=None, nsim=4000, seed=SEED):
    """Unit trends of ln(measure) over `years`, on the units with light in every year (a zero has no log).
    Three tests of the slope at 5 %: Prais-Winsten with the pooled AR(1) as estimated (the legacy test);
    Prais-Winsten with the pooled AR(1) bias-corrected for short series; OLS with a fixed-b HAC SE."""
    from scipy import stats
    L = D.lnX[years]
    L = L[np.isfinite(L).all(axis=1)]
    Y = L.to_numpy(float)
    X = trend_design(years, step_year)
    T, k = X.shape
    E = _ols_resid(Y, X)
    rho_hat = pooled_rho(E)
    rho_bc, capped, at = bias_corrected_rho(rho_hat, X, nsim=nsim, seed=seed)
    slope_ols = Y @ (np.linalg.inv(X.T @ X) @ X.T)[1]
    sd = np.sqrt((E ** 2).sum(1) / (T - k))
    crit_t = stats.t.ppf(0.975, T - k)
    _, _, t_naive = prais_winsten(Y, X, rho_hat)
    _, _, t_bc = prais_winsten(Y, X, rho_bc)
    t_fb = fixedb_t(Y, X)
    crit_fb = fixedb_crit(X, seed=seed)
    per = pd.DataFrame({'slope': slope_ols, 'resid_sd': sd, 'trend_to_sd': slope_ols / sd,
                        't_pw_naive': t_naive, 't_pw_bc': t_bc, 't_fixedb': t_fb}, index=L.index)
    summ = {'window': f'{years[0]}-{years[-1]}', 'T': T, 'step_dummy': bool(k == 3), 'units': len(L),
            'rho_hat': rho_hat, 'rho_bc': rho_bc, 'rho_bc_capped': capped, 'expected_rho_hat_at': at,
            'share_positive': float((slope_ols > 0).mean()),
            'share_sig_pw_naive': float((np.abs(t_naive) > crit_t).mean()),
            'share_sig_pw_bc': float((np.abs(t_bc) > crit_t).mean()),
            'share_sig_fixedb': float((np.abs(t_fb) > crit_fb).mean()),
            'crit_t': float(crit_t), 'crit_fixedb': crit_fb,
            'median_trend_to_sd': float(np.median(slope_ols / sd)),
            'q25_trend_to_sd': float(np.quantile(slope_ols / sd, 0.25)),
            'q75_trend_to_sd': float(np.quantile(slope_ols / sd, 0.75)),
            'median_slope': float(np.median(slope_ols))}
    return summ, per


# ============================================================================================ windows
def ordinary_windows(D, L, era_years=None):
    """Windows t -> t + L inside one era, with no partial year in them and not crossing January 2017."""
    out = []
    for yrs in ([D.era1, D.era2] if era_years is None else [era_years]):
        for t in yrs:
            if t + L not in yrs:
                continue
            span = range(t, t + L + 1)
            if any(y in D.partial for y in span) or (t < STEP_YEAR <= t + L):
                continue
            out.append((t, t + L))
    return out


def change_by_fifth(D, a, b, fifth=None):
    """Median change of ln(measure) a -> b by fifth (units positive at both ends) and over all units."""
    fifth = D.U.fifth if fifth is None else fifth
    c = (D.lnX[b] - D.lnX[a]).dropna()
    g = c.groupby(fifth.reindex(c.index).map(lambda q: f'Q{int(q)}'))
    out = pd.DataFrame({'median': g.median(), 'n': g.size()}).reindex([f'Q{q}' for q in range(1, 6)])
    out['n'] = out.n.fillna(0).astype(int)
    out.loc['all'] = [c.median(), len(c)]
    out['n'] = out.n.astype(int)
    return out


# ============================================================================================ anomalies
def mad(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return 1.4826 * float(np.median(np.abs(v - np.median(v)))) if len(v) else float('nan')


def seg_fit(t, y):
    c, *_ = np.linalg.lstsq(np.column_stack([np.ones_like(t), t]), y, rcond=None)
    return c


def segment(y, t, pen, min_size=3):
    """Exact penalised segmentation of y on t into linear pieces of at least `min_size` points (optimal
    partitioning: minimise the sum of the pieces' residual sums of squares + pen per piece). The legacy
    notebooks ran `ruptures` PELT with model='linear', which searches for the same optimum. Returns the
    breakpoints as ruptures does: the start index of every piece after the first, then len(y)."""
    n = len(y)
    t = np.asarray(t, float) - np.mean(t)
    y = np.asarray(y, float)
    cs = lambda v: np.r_[0.0, np.cumsum(v)]
    S1, St, Stt, Sy, Sty, Syy = cs(np.ones(n)), cs(t), cs(t * t), cs(y), cs(t * y), cs(y * y)

    def cost(s, e):                                    # s: array of starts, e: end (exclusive)
        m = S1[e] - S1[s]
        st, stt, sy, sty, syy = St[e] - St[s], Stt[e] - Stt[s], Sy[e] - Sy[s], Sty[e] - Sty[s], Syy[e] - Syy[s]
        ctt = stt - st * st / m
        cty = sty - st * sy / m
        cyy = syy - sy * sy / m
        return np.clip(cyy - np.where(ctt > 0, cty * cty / np.where(ctt > 0, ctt, 1), 0), 0, None)

    F = np.full(n + 1, np.inf)
    F[0] = -pen
    last = np.zeros(n + 1, int)
    for e in range(min_size, n + 1):
        s = np.r_[0, np.arange(min_size, e - min_size + 1)]
        s = s[np.isfinite(F[s])]
        v = F[s] + cost(s, e) + pen
        i = int(np.argmin(v))
        F[e], last[e] = v[i], s[i]
    bks, e = [], n
    while e > 0:
        bks.append(e)
        e = last[e]
    return sorted(bks)


def lisa(values, D, permutations=9999, seed=SEED, alpha=0.05):
    """Local Moran (row-standardised queen contiguity). Returns, per unit: the quadrant (HH, LH, LL, HL),
    I_i, p_dir (esda's default 'directed' p_sim: the nearer tail of the permutation distribution, so a
    one-sided p folded onto the side the statistic falls on), p_two (two-sided permutation p), q (the
    Benjamini-Hochberg FDR of p_two over all units) and labels at alpha before and after the FDR."""
    from esda.moran import Moran_Local
    v = np.asarray(values, float)
    lm = Moran_Local(v, D.W, permutations=permutations, seed=seed, alternative='two-sided', keep_simulations=True)
    sim = np.asarray(lm.sim)
    if sim.shape[0] != len(v):
        sim = sim.T
    larger = (sim >= lm.Is[:, None]).sum(1)
    low = (permutations - larger) < larger
    larger[low] = permutations - larger[low]
    p_dir = (larger + 1.0) / (permutations + 1.0)
    quad = np.array([{1: 'HH', 2: 'LH', 3: 'LL', 4: 'HL'}[q] for q in lm.q], dtype=object)
    q = bh(lm.p_sim)
    out = pd.DataFrame({'quad': quad, 'Ii': lm.Is, 'p_dir': p_dir, 'p_two': lm.p_sim, 'q': q}, index=D.U.index)
    out['label_uncorrected'] = np.where(out.p_dir < alpha, out.quad, 'ns')
    out['label_fdr'] = np.where(out.q < alpha, out.quad, 'ns')
    return out


def lisa_chance(values, D, nshuffle=10, permutations=9999, seed=SEED, alpha=0.05):
    """HL + LH outliers that LISA reports when the values are shuffled across units (no spatial pattern):
    the count expected by chance, by rule (folded p_dir < alpha; two-sided p < alpha; FDR q < alpha)."""
    rng = np.random.default_rng(seed)
    rows = []
    for k in range(nshuffle):
        sh = rng.permutation(np.asarray(values, float))
        L = lisa(sh, D, permutations=permutations, seed=seed + k + 1, alpha=alpha)
        out = L.quad.isin(['HL', 'LH'])
        rows.append({'uncorrected': int((out & (L.p_dir < alpha)).sum()),
                     'two_sided': int((out & (L.p_two < alpha)).sum()),
                     'fdr': int((out & (L.q < alpha)).sum()),
                     'any_uncorrected': int((L.p_dir < alpha).sum())})
    return pd.DataFrame(rows)


# ============================================================================================ summary I/O
def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_, bool)):
        return bool(o)
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, pd.Series):
        return jsonable(o.to_dict())
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    return o


def save_summary(D, section: str, S: dict) -> Path:
    """datasets/<id>/validation/notebook_summary.json: {'dataset', 'title', 'statistics': {<statistic>:
    {'column', 'validation', 'anomalies'}}, 'overview'}; each notebook rewrites only its own part (section
    'overview' belongs to the dataset, the others to D.stat)."""
    from registry import EVALUATED
    path = D.d.folder / 'validation' / 'notebook_summary.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    cur = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    out = {'dataset': D.id, 'title': D.d.title, 'statistics': cur.get('statistics', {})}
    if section == 'overview':
        out['overview'] = jsonable(S)
    else:
        part = out['statistics'].setdefault(D.stat, {})
        part['column'] = D.M
        part[section] = jsonable(S)
        part = {k: part[k] for k in ('column', 'validation', 'anomalies') if k in part}
        out['statistics'][D.stat] = part
    out['statistics'] = {k: out['statistics'][k] for k in EVALUATED if k in out['statistics']}
    if section != 'overview' and 'overview' in cur:
        out['overview'] = cur['overview']
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=False) + '\n', encoding='utf-8')
    return path


def write_anomalies(D, anom: pd.DataFrame) -> Path:
    """datasets/<id>/validation/anomalies.csv: the flags of both evaluated statistics, `statistic` naming each
    row's; this notebook replaces only its own statistic's rows (kept in their order; the other's untouched)."""
    import io
    from registry import EVALUATED
    path = D.d.folder / 'validation' / 'anomalies.csv'
    new = pd.read_csv(io.StringIO(anom.to_csv(index=False, float_format='%.6g')), dtype=str, keep_default_na=False)
    old = pd.read_csv(path, dtype=str, keep_default_na=False) if path.exists() else new.iloc[:0]
    if list(old.columns) != list(new.columns):
        old = new.iloc[:0]
    out = pd.concat([old[old.statistic != D.stat], new], ignore_index=True)
    out = out.sort_values('statistic', key=lambda v: v.map(EVALUATED.index), kind='stable')
    out.to_csv(path, index=False)
    return path
