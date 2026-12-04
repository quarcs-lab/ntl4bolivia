"""Claims register of the Bolivia 343 night-light panel: recomputes every quantitative statement made
in the documentation from the SHIPPED DATA FILES ALONE, and compares it with the documented value.

    python verify_bolivia343_claims.py [--data DIR] [--markdown CLAIMS.md] [--v1 V1_PANEL_CSV]

--data      the folder holding the data files. Default: viirs-like-via-bolivia343-boundaries/ next to
            this script (build pipeline), else ../data/ (data package, where this script sits in code/).
--markdown  also write the register as a Markdown table (the shipped CLAIMS.md is this output).
--v1        the version-1.0 Earth Engine panel CSV, for the v1 -> v2 regression claims (the v1.0 anomaly
            table is looked for beside it as bolivia343_anomalies_v1.0.csv). Default: the package's
            archive/v1.0/; in the gee repository, the two files are read from git (commit 8650ebd).
            Without them those claims are RECORDED, not failed.
--v21       the folder holding the version-2.1 files (<name>_v2.1.<ext>), for the claims that describe
            version 2.x: the v2.0 audit (AUDIT §1-§5) and what the v3.0 audit examined (AUDIT §6).
            Default: the package's archive/v2.1/; in the gee repository, read from git (commit 009576e).
The Earth Engine diagnostic tables of the v3.0 audit are read from inputs/ee_diagnostics/ next to this
script (the build pipeline and the package's code/ alike).

Every claim has an id (C01 ...), the documents that state it, the statement, the documented value as
printed there, the value recomputed here, and a verdict:
  PASS      the recomputed value rounds to the documented one (the tolerance is the documented
            rounding: half a unit of the last printed digit, unless stated);
  FAIL      it does not: the documentation or the data is wrong, and must be fixed before release;
  RECORDED  the number comes from an Earth Engine probe or an external source and cannot be
            recomputed from the files; the register names where it was measured.
The script exits 1 if any claim FAILs. It was written as an INDEPENDENT re-derivation: the
computations follow the documented definitions, not the notebooks' code, except where a definition
is only given by the notebook (named in the claim).

Requires: Python 3.10+, numpy, pandas, scipy, statsmodels; geopandas + pyogrio for the three
geometry claims (skipped, not failed, without them).
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
ap.add_argument('--data')
ap.add_argument('--markdown')
ap.add_argument('--v1')
ap.add_argument('--v21')
args = ap.parse_args()
if args.data:
    DATA = Path(args.data)
elif (HERE / 'viirs-like-via-bolivia343-boundaries').is_dir():
    DATA = HERE / 'viirs-like-via-bolivia343-boundaries'
else:
    DATA = HERE.parent / 'data'
V1 = Path(args.v1) if args.v1 else HERE.parent / 'archive' / 'v1.0' / 'ntl_popw_bolivia343_annual_panel_v1.0.csv'
if not V1.exists() and not args.v1:
    # In the gee repository the v1.0 files are in git history (the commit that shipped version 1.0).
    import subprocess
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix='bolivia343_v1_'))
    # OLD folder name on purpose: the commit predates the v3.1.1 rename.
    src = 'exports/ntl-popweighted-bolivia-adm3/viirs-like-via-bolivia343-boundaries/'
    try:
        for name, out in [('ntl_popw_bolivia343_annual_panel.csv', 'ntl_popw_bolivia343_annual_panel_v1.0.csv'),
                          ('bolivia343_anomalies.csv', 'bolivia343_anomalies_v1.0.csv')]:
            blob = subprocess.run(['git', '-C', str(HERE), 'show', f'8650ebd:{src}{name}'], capture_output=True, check=True).stdout
            (tmp / out).write_bytes(blob)
        V1 = tmp / 'ntl_popw_bolivia343_annual_panel_v1.0.csv'
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

V21_NAMES = ['ntl_popw_bolivia343_annual_panel.csv', 'pop_bolivia343_wpr2025a_2015_2024.csv',
             'ntl_popw_bolivia343_annual_panel_full.csv', 'bolivia343_anomalies.csv']
V21 = Path(args.v21) if args.v21 else HERE.parent / 'archive' / 'v2.1'
_v21 = lambda folder, name: folder / f"{name.rsplit('.', 1)[0]}_v2.1.{name.rsplit('.', 1)[1]}"
if not all(_v21(V21, n).exists() for n in V21_NAMES) and not args.v21:
    import subprocess
    import tempfile
    tmp21 = Path(tempfile.mkdtemp(prefix='bolivia343_v21_'))
    # OLD folder name on purpose: the commit predates the v3.1.1 rename.
    src = 'exports/ntl-popweighted-bolivia-adm3/viirs-like-via-bolivia343-boundaries/'
    try:
        for name in V21_NAMES:
            blob = subprocess.run(['git', '-C', str(HERE), 'show', f'009576e:{src}{name}'], capture_output=True, check=True).stdout
            _v21(tmp21, name).write_bytes(blob)
        V21 = tmp21
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
HAVE21 = all(_v21(V21, n).exists() for n in V21_NAMES)
DIAG = HERE / 'inputs' / 'ee_diagnostics'
HAVEDIAG = DIAG.is_dir()

RT = dict(float_precision='round_trip')
p = pd.read_csv(DATA / 'ntl_popw_bolivia343_annual_panel_full.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
ee = pd.read_csv(DATA / 'ntl_popw_bolivia343_annual_panel.csv', dtype={'geo_id': str, 'ine_mun_id': str, 'date': str}, **RT)
cb = pd.read_csv(DATA / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
pca = pd.read_csv(DATA / 'bolivia343_population_annual_census.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
pws = pd.read_csv(DATA / 'pop_bolivia343_wpr2025a_2015_2024.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
gdp = pd.read_csv(DATA / 'bolivia_dept_gdp_ine.csv', **RT)
an = pd.read_csv(DATA / 'bolivia343_anomalies.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
# The version-2.1 files: what the v2.0 audit (AUDIT §1-§5) and the v3.0 audit (AUDIT §6) examined.
_ids21 = {'geo_id': str, 'ine_mun_id': str}
p21 = pd.read_csv(_v21(V21, 'ntl_popw_bolivia343_annual_panel_full.csv'), dtype=_ids21, **RT) if HAVE21 else None
ee21 = pd.read_csv(_v21(V21, 'ntl_popw_bolivia343_annual_panel.csv'), dtype={**_ids21, 'date': str}, **RT) if HAVE21 else None
pws21 = pd.read_csv(_v21(V21, 'pop_bolivia343_wpr2025a_2015_2024.csv'), dtype=_ids21, **RT) if HAVE21 else None
an21 = pd.read_csv(_v21(V21, 'bolivia343_anomalies.csv'), dtype=_ids21, **RT) if HAVE21 else None

REG = []


def _fmt(v):
    if isinstance(v, (tuple, list)):
        return ' / '.join(_fmt(x) for x in v)
    if isinstance(v, (bool, np.bool_)):
        return str(bool(v))
    if isinstance(v, (int, np.integer)):
        return f'{int(v):,}'
    if isinstance(v, (float, np.floating)):
        if v == 0:
            return '0'
        a = abs(v)
        if a >= 1000:
            return f'{v:,.2f}'
        if a >= 1e-3:
            return f'{v:.4g}' if a < 1 else f'{v:.5g}'
        return f'{v:.3e}'
    return str(v)


def claim(cid, docs, statement, documented, computed, decimals=None, tol=None, note=''):
    """documented / computed: a number or a tuple of numbers, compared element by element.
    decimals: the documented rounding (PASS if |c - d| <= 0.5 * 10**-decimals), or a tuple of them,
    one per element. tol: an absolute
    tolerance instead. Neither: exact equality (integers, booleans)."""
    d = documented if isinstance(documented, tuple) else (documented,)
    c = computed if isinstance(computed, tuple) else (computed,)
    assert len(d) == len(c), cid
    ok = True
    decs = decimals if isinstance(decimals, tuple) else (decimals,) * len(d)
    for dv, cv, dec in zip(d, c, decs):
        if cv is None or (isinstance(cv, float) and math.isnan(cv)):
            ok = False
        elif tol is not None:
            ok &= abs(cv - dv) <= tol
        elif dec is not None:
            ok &= abs(cv - dv) <= 0.5 * 10 ** -dec + 1e-12
        else:
            ok &= bool(cv == dv)
    REG.append(dict(id=cid, docs=docs, statement=statement, documented=_fmt(documented),
                    computed=_fmt(computed), verdict='PASS' if ok else 'FAIL', note=note))


def record(cid, docs, statement, value, source):
    REG.append(dict(id=cid, docs=docs, statement=statement, documented=value, computed='—',
                    verdict='RECORDED', note=source))


def fit(df, y, x):
    """OLS of y on x with HC1 standard errors: slope, R2, Spearman rho, n (as in METHODS section 5)."""
    d = df[[y, x]].replace([np.inf, -np.inf], np.nan).dropna()
    r = smf.ols(f'{y} ~ {x}', d).fit(cov_type='HC1')
    return dict(slope=r.params[x], se=r.bse[x], R2=r.rsquared, n=int(r.nobs), rho=stats.spearmanr(d[x], d[y])[0])


def wide(col, frame=p):
    return frame.pivot(index='geo_id', columns='year', values=col)


Y = {y: p[p.year == y].set_index('geo_id') for y in (1992, 2001, 2011, 2012, 2013, 2015, 2024)}
CEN = [1992, 2001, 2012, 2024]

# =================================================================================================
# A. Structure and completeness
# =================================================================================================
claim('STR-01', 'DATA_GUIDE §1; METHODS §1', 'Rows, units, years; strongly balanced',
      (11319, 343, 33, True),
      (len(p), p.geo_id.nunique(), p.year.nunique(), bool(p.groupby('geo_id').year.nunique().eq(33).all()
                                                          and not p.duplicated(['geo_id', 'year']).any())))
claim('STR-02', 'DATA_GUIDE §3; METHODS §4', 'Variables in the panel (.dta and its CSV twin); columns of the EE panel CSV',
      (60, 22), (p.shape[1], ee.shape[1]))
claim('STR-03', 'DATA_GUIDE §1, §7', 'Unit types: municipalities, indigenous autonomies, TIOCs',
      (335, 5, 3), tuple(int(Y[2024].unit_type_code.eq(k).sum()) for k in (1, 2, 3)))
dc = Y[2024].dept.value_counts()
claim('STR-04', 'DATA_GUIDE §12', 'Units by department: La Paz, Santa Cruz, Cochabamba, Potosí, Oruro, Chuquisaca, Beni, Pando, Tarija',
      (87, 56, 48, 42, 35, 29, 20, 15, 11),
      tuple(int(dc.get(k, 0)) for k in ['La Paz', 'Santa Cruz', 'Cochabamba', 'Potosí', 'Oruro', 'Chuquisaca', 'Beni', 'Pando', 'Tarija']))
claim('STR-15', 'METHODS §1; DATA_GUIDE §1, §7; .dta note unit_type_code', 'unit_type (typed from labels in the names, Uru Chipaya corrected from INE’s list in v3.0): municipality, indigenous_autonomy, tioc',
      (335, 5, 3), tuple(int((Y[2024].unit_type == k).sum()) for k in ('municipality', 'indigenous_autonomy', 'tioc')))
ee_num = ['Sum_NTL', 'PWMean_NTL', 'N_Lit', 'N_Valid', 'PWObsShare', 'Population', 'Area_km2', 'AreaEA_km2', 'SumArea_NTL', 'N_LitW', 'N_ValidW']
claim('STR-05', 'DATA_GUIDE §7; METHODS §3.3',
      'Blank ntl_mean_lit = unit-years with n_px_lit = 0; blanks anywhere else in the EE columns; unobserved unit-years (n_px_valid = 0)',
      (2394, 2394, 0, 0),
      (int(p.ntl_mean_lit.isna().sum()), int((p.n_px_lit == 0).sum()), int(ee[ee_num].isna().sum().sum()), int((p.n_px_valid == 0).sum())))
claim('STR-06', 'DATA_GUIDE §7 (lnp_*)', 'Pure logs missing: lnp_ntl_sum (x = 0), lnp_ntl_pw_mean (x = 0)',
      (388, 696), (int(p.lnp_ntl_sum.isna().sum()), int(p.lnp_ntl_pw_mean.isna().sum())))
claim('STR-07', 'DATA_GUIDE §9.7; METHODS §7.5', 'Lit unit-years with less than one pixel-equivalent of lit land inside the unit (0 < n_px_lit_w < 1)',
      156, int(((p.n_px_lit_w > 0) & (p.n_px_lit_w < 1)).sum()))
ov = (p.n_px_valid / p.n_px_valid_w - 1) * 100
claim('STR-08', 'DATA_GUIDE §7', 'Minimum n_px_valid (Tito Yupanqui); n_px_valid above n_px_valid_w: min %, max %, median %',
      (89, 0.5, 44, 4.6), (int(p.n_px_valid.min()), ov.min(), ov.max(), ov.median()), tol=0.5,
      note='tolerance 0.5 percentage points (min and max are printed as 0.5 and 44)')
claim('STR-09', 'DATA_GUIDE §9.7; EXERCISES E4', 'The unit with the fewest observed pixels is Tito Yupanqui, 12.9 km²',
      ('Tito Yupanqui', 12.9),
      (Y[2024].loc[Y[2024].n_px_valid.idxmin(), 'mun_name'], round(Y[2024].loc[Y[2024].n_px_valid.idxmin(), 'area_ea_km2'], 1)))
const = p.groupby('geo_id')[['n_px_valid', 'pop_2024', 'area_ea_km2', 'area_geod_km2']].nunique().max()
claim('STR-10', 'AUDIT §2', 'n_px_valid, pop_2024 and both areas are constant within each unit (max distinct values per unit)',
      (1, 1, 1, 1), tuple(int(v) for v in const))
claim('STR-11', 'AUDIT §2', 'pw_obs_share equals 1 (max |pw_obs_share − 1| below 6e-16)', True, bool((p.pw_obs_share - 1).abs().max() < 6e-16))
claim('STR-16', 'DATA_GUIDE §7; METHODS §3.3', 'v3.0: ntl_mean_lit = ntl_sum_lit / n_px_lit_w (max relative difference below 1e-12), above 0.4 nW wherever defined', (True, True),
      (bool(((p.ntl_mean_lit - p.ntl_sum_lit / p.n_px_lit_w).abs() / p.ntl_mean_lit).max() < 1e-12), bool((p.ntl_mean_lit.dropna() > 0.4).all())))
claim('STR-13', 'DATA_GUIDE §8', 'Era coding: era 1 = 1992–2011, era 2 = 2012–2024; partial_year = 1992 and 2012 only', True,
      bool((p.era == np.where(p.year <= 2011, 1, 2)).all() and set(p.loc[p.partial_year == 1, 'year']) == {1992, 2012}
           and set(p.loc[p.viirs_partial_yr == 1, 'year']) == {2012}))

vd_path = DATA / 'ntl_popw_bolivia343_annual_panel_variables.csv'
if vd_path.exists():
    vd = pd.read_csv(vd_path)
    claim('STR-14', 'DATA_GUIDE §3; REPLICATION §4', 'The variable dictionary lists every panel variable, in the panel order, each with a label', (60, True, True),
          (len(vd), list(vd.variable) == list(p.columns), bool(vd.label.notna().all())))
else:
    record('STR-14', 'DATA_GUIDE §3', 'The variable dictionary lists every panel variable', '60', f'not checked: {vd_path.name} not found')

# =================================================================================================
# B. Population
# =================================================================================================
claim('POP-01', 'DATA_GUIDE §7; METHODS §3.2', 'National total of the fixed weight pop_2024 (native grid)', 12326588.92,
      Y[2024].pop_2024.sum(), decimals=2)
claim('POP-02', 'METHODS §2.4; inputs/ine/README', 'Census national totals 1992, 2001, 2012, 2024',
      (6420792, 8274325, 10059856, 11365333), tuple(int(round(cb[cb.census_year == y].pop_census.sum())) for y in CEN))
pcn = pca.groupby('year').pop_census.sum()
claim('POP-03', 'DATA_GUIDE §7 (pop_census)', 'Census-based population at 1 July, national, millions: 1992, 2001, 2012, 2024',
      (6.43, 8.23, 9.99, 11.40), tuple(pcn[y] / 1e6 for y in CEN), decimals=2)
claim('POP-04', 'DATA_GUIDE §6.3; METHODS §3.4', 'pop_census_method = 2 (extrapolated) in 2024 only; the panel carries the census file unchanged',
      (True, True), (set(p.loc[p.pop_census_method == 2, 'year']) == {2024},
                     bool(np.allclose(p.set_index(['geo_id', 'year']).pop_census.sort_index(),
                                      pca.set_index(['geo_id', 'year']).pop_census.sort_index(), rtol=1e-15, atol=0))))
el = cb.groupby('census_year')[['hh_elec', 'hh_total']].sum() if {'hh_elec', 'hh_total'} <= set(cb.columns) else None
if el is not None:
    claim('POP-05', 'METHODS §2.4', 'National household electricity access, %: 1992, 2001, 2012, 2024',
          (55.5, 64.4, 82.3, 89.5), tuple(100 * el.loc[y, 'hh_elec'] / el.loc[y, 'hh_total'] for y in CEN), decimals=1)
else:
    elr = cb.assign(w=cb.elec_rate * cb.households).groupby('census_year')
    claim('POP-05', 'METHODS §2.4', 'National household electricity access, %: 1992, 2001, 2012, 2024',
          (55.5, 64.4, 82.3, 89.5), tuple(100 * elr.w.sum()[y] / elr.households.sum()[y] for y in CEN), decimals=1)

c24 = cb[cb.census_year == 2024].set_index('geo_id')
w24 = Y[2024]
# v3.0: pop_2024 and pop_wp are summed on WorldPop's native grid (they equal v2.1's native column,
# pop_wp_native, to 3e-16), so the unit-level comparisons with the census read pop_2024 directly.
r_nat = w24.pop_2024 / c24.pop_census
claim('POP-06', 'METHODS §5.5; DATA_GUIDE §5.2, §9.4; QUALITY L05', 'WorldPop 2024 (pop_2024, native grid) above the 2024 census, national, %',
      8.5, 100 * (w24.pop_2024.sum() / c24.pop_census.sum() - 1), decimals=1)
claim('POP-07', 'METHODS §5.5; DATA_GUIDE §9.4; QUALITY §1; AUDIT §5.1 (V3)', 'Unit ratio WorldPop 2024 / census 2024: 5th percentile, median, 95th percentile',
      (0.52, 0.98, 1.89), (r_nat.quantile(.05), r_nat.median(), r_nat.quantile(.95)), decimals=2)
dep = pd.DataFrame({'wp': w24.pop_2024, 'cen': c24.pop_census, 'dept': w24.dept}).groupby('dept').sum()
dpct = 100 * (dep.wp / dep.cen - 1)
claim('POP-08', 'METHODS §5.5; DATA_GUIDE §9.4; QUALITY §1; AUDIT §5.1 (V3)', 'Department totals, WorldPop 2024 vs census 2024, %: Pando, Oruro, Beni, Potosí',
      (-46, -31, 25, 48), tuple(dpct[k] for k in ['Pando', 'Oruro', 'Beni', 'Potosí']), decimals=0)
dmed = pd.concat([r_nat.rename('r'), w24.dept], axis=1).groupby('dept').r.median()
claim('POP-15', 'AUDIT §5.1 (V4)', 'Median unit ratio (WorldPop / census 2024) by department: Pando, Oruro, Potosí, Beni',
      (0.55, 0.63, 1.58, 1.65), tuple(dmed[k] for k in ['Pando', 'Oruro', 'Potosí', 'Beni']), decimals=2)
city = {n: r_nat[w24.index[w24.mun_name == n]].iloc[0] for n in ['Potosí', 'El Alto', 'Trinidad', 'Cobija', 'Riberalta', 'Oruro']}
pc = wide('pop_census')
PWN = wide('pop_wp')
g = pd.DataFrame({'dwp': np.log(PWN[2024] / PWN[2015]), 'dcen': np.log(pc[2024] / pc[2015])})
claim('POP-09', 'METHODS §5.5; DATA_GUIDE §9.4', 'Correlation across units of WorldPop and census-based Δln population, 2015→2024',
      0.18, g.corr().iloc[0, 1], decimals=2)
s24 = pws[pws.year == 2024].set_index('geo_id')
rel = (s24.Population / w24.pop_2024 - 1).abs().max()
claim('POP-19', 'METHODS §3.2', 'WorldPop 2024 outside the 343 polygons (on lakes, salt flats or beyond the boundary file): raster total 12,328,820 [EE-06] minus the native sum over the units (people)',
      2231, 12328820 - s24.Population.sum(), tol=1)
claim('POP-10', 'METHODS §3.4', 'WorldPop series 2024 equals pop_2024 (max relative difference 0)', True, bool(rel == 0))
import datetime as _dt
_cd = {1992: _dt.date(1992, 6, 3), 2001: _dt.date(2001, 9, 5), 2012: _dt.date(2012, 11, 21), 2024: _dt.date(2024, 3, 23)}
_P = cb.pivot(index='geo_id', columns='census_year', values='pop_census')
_mx = 0.0
for _y in range(1992, 2025):
    _t = _dt.date(_y, 7, 1)
    _k = 0 if _t < _cd[2001] else (1 if _t < _cd[2012] else 2)     # 2012-2024 segment also extrapolates past 23 March 2024
    _c0, _c1 = CEN[_k], CEN[_k + 1]
    _w = (_t - _cd[_c0]).days / (_cd[_c1] - _cd[_c0]).days
    _v = _P[_c0] * (_P[_c1] / _P[_c0]) ** _w
    _got = pca[pca.year == _y].set_index('geo_id').pop_census
    _mx = max(_mx, float(((_v - _got) / _got).abs().max()))
claim('POP-20', 'METHODS §3.4; DATA_GUIDE §6.3', 'pop_census = geometric interpolation between census dates, time counted in days, at 1 July; extrapolated past 23 March 2024 (max relative difference below 1e-6)',
      True, _mx < 1e-6, note=f'max relative difference {_mx:.1e} (the file stores 4 decimals)')
claim('POP-11', 'DATA_GUIDE §12', 'Per unit, 1 July 2024 (panel pop_census, extrapolated): median, min, max',
      (12451, 886, 1615234), (w24.pop_census.median(), w24.pop_census.min(), w24.pop_census.max()), tol=0.5)
claim('POP-12', 'DATA_GUIDE §12', 'Per unit, 2024: pop_2024 (WorldPop) median, min, max',
      (11937, 406, 2120730), (w24.pop_2024.median(), w24.pop_2024.min(), w24.pop_2024.max()), tol=0.5)
claim('POP-13', 'DATA_GUIDE §12', 'Per unit: area_ea_km2 median, min, max',
      (1083, 12.9, 70954), (w24.area_ea_km2.median(), w24.area_ea_km2.min(), w24.area_ea_km2.max()), tol=0.5)
ar = 100 * (w24.area_geod_km2 / w24.area_ea_km2 - 1)
claim('POP-14', 'DATA_GUIDE §7 (area_geod_km2)', 'Earth Engine geodesic area above the equal-area area, %: min, max',
      (0.25, 0.41), (ar.min(), ar.max()), decimals=2)

# =================================================================================================
# C. Credibility of levels (METHODS 5.1)
# =================================================================================================
lv = {}
for y in CEN:
    d = cb[cb.census_year == y][['geo_id', 'pop_census']].rename(columns={'pop_census': 'pop_cen'}).merge(p[p.year == y], on='geo_id')
    lv[y] = fit(d.assign(lpop=np.log(d.pop_cen)), 'lnp_ntl_sum', 'lpop')
claim('LEV-01', 'METHODS §5.1; QUALITY §1, L02', 'R² of ln ntl_sum on ln census population, same year: 1992, 2001, 2012, 2024',
      (0.32, 0.47, 0.58, 0.73), tuple(lv[y]['R2'] for y in CEN), decimals=2)
claim('LEV-02', 'METHODS §5.1', 'Spearman ρ of total light and census population: 1992, 2001, 2012, 2024',
      (0.55, 0.64, 0.71, 0.79), tuple(lv[y]['rho'] for y in CEN), decimals=2)
sl = [lv[y]['slope'] for y in CEN]
claim('LEV-03', 'METHODS §5.1', 'Cross-sectional elasticity of total light to census population: smallest and largest of the four census years',
      (1.1, 1.4), (min(sl), max(sl)), decimals=1)
d13 = cb[cb.census_year == 2012][['geo_id', 'pop_census']].rename(columns={'pop_census': 'pop_cen'}).merge(p[p.year == 2013], on='geo_id')
r13 = fit(d13.assign(lpop=np.log(d13.pop_cen)), 'lnp_ntl_sum', 'lpop')['R2']
claim('LEV-04', 'METHODS §5.8; QUALITY §1', 'Summary range "R² 0.60–0.73 against population" for 2012–2024 levels: census 2012 vs light 2013 (the first full VIIRS year), and 2024',
      (0.60, 0.73), (r13, lv[2024]['R2']), decimals=2,
      note='validation notebook A1 row "census 2012 / light 2013"; with light 2012 (a partial year) R² is C28’s 0.59')
le = {}
for y in CEN:
    d = cb[cb.census_year == y][['geo_id', 'elec_rate']].merge(p[p.year == y], on='geo_id')
    le[(y, 'pw')] = fit(d, 'elec_rate', 'lnp_ntl_pw_mean')
    le[(y, 'lit')] = fit(d, 'elec_rate', 'lnp_lit_share')
claim('LEV-05', 'METHODS §5.1; QUALITY §1', 'Spearman ρ, household electricity access vs ln ntl_pw_mean: 1992, 2001, 2012, 2024',
      (0.68, 0.77, 0.67, 0.61), tuple(le[(y, 'pw')]['rho'] for y in CEN), decimals=2)
r2s = [le[(y, 'pw')]['R2'] for y in CEN]
claim('LEV-06', 'METHODS §5.1', 'R² of electricity access on ln ntl_pw_mean: lowest and highest census year', (0.36, 0.48), (min(r2s), max(r2s)), decimals=2)
rl = [le[(y, 'lit')]['rho'] for y in CEN]
claim('LEV-07', 'METHODS §5.1', 'Spearman ρ of electricity access vs ln lit_share (lit above 0.4 nW): lowest and highest census year', (0.41, 0.69), (min(rl), max(rl)), decimals=2)

dl = (p.groupby(['dept_code', 'year'])[['ntl_sum', 'ntl_sum_area']].sum().reset_index().merge(gdp, on=['dept_code', 'year']))
dl = dl.assign(lgdp=np.log(dl.gdp_mp), lne=np.log(dl.gdp_nonextractive_bp), lsuma=np.log(dl.ntl_sum_area))
cy = pd.Series({yy: np.corrcoef(q.lgdp, q.lsuma)[0, 1] for yy, q in dl.groupby('year')})
claim('LEV-08', 'METHODS §5.1; README §13.2 (v2.0 record)', 'Cross-department correlation of ln GDP and ln light (area-weighted), every year 1992–2024: min, max',
      (0.95, 0.99), (cy.min(), cy.max()), decimals=2)
claim('LEV-10', 'README §13.2 (v2.0 record: "r ≈ 0.97")', 'Mean of the yearly correlations: 1992–2011, 2013–2024, all years',
      (0.972, 0.970, 0.97), (cy[cy.index <= 2011].mean(), cy[cy.index >= 2013].mean(), cy.mean()), decimals=(3, 3, 2))

# =================================================================================================
# D. Credibility of growth (METHODS 5.2)
# =================================================================================================
mx_r2, mx_rho, allf = 0, 0, []
for a, b in [(1992, 2001), (2001, 2011), (1992, 2011), (2012, 2024), (2013, 2024), (2001, 2024)]:
    for meas in ['lnp_ntl_sum', 'lnp_ntl_pw_mean']:
        w = wide(meas)
        f = fit(pd.DataFrame({'dl': w[b] - w[a], 'dp': np.log(pc[b] / pc[a])}), 'dl', 'dp')
        allf.append(f)
        if (a, b) != (2001, 2024):
            mx_r2, mx_rho = max(mx_r2, f['R2']), max(mx_rho, abs(f['rho']))
claim('GRO-01', 'METHODS §5.2; QUALITY §1', 'Light growth vs census population growth, within-era windows (1992→2001, 2001→2011, 1992→2011, 2012→2024, 2013→2024; ntl_sum and ntl_pw_mean): largest R², largest |ρ|',
      (0.03, 0.10), (mx_r2, mx_rho), tol=0.005, note='documented as upper bounds: R² ≤ 0.03, |ρ| ≤ 0.10')
REG[-1]['verdict'] = 'PASS' if (mx_r2 <= 0.035 and mx_rho <= 0.105) else 'FAIL'
E = cb.pivot(index='geo_id', columns='census_year', values='elec_rate')
ch = {}
for a, b in [(1992, 2001), (2012, 2024), (2001, 2012)]:
    for meas in ['lnp_ntl_pw_mean', 'lnp_lit_share']:
        w = wide(meas)
        ch[(a, meas)] = fit(pd.DataFrame({'dl': w[b] - w[a], 'de': E[b] - E[a]}), 'de', 'dl')['rho']
claim('GRO-02', 'METHODS §5.2', 'Spearman ρ of changes in electricity access and in light: 2012→2024 (ntl_pw_mean, lit_share), 1992→2001 (same)',
      (0.28, 0.41, 0.16, 0.25), (ch[(2012, 'lnp_ntl_pw_mean')], ch[(2012, 'lnp_lit_share')], ch[(1992, 'lnp_ntl_pw_mean')], ch[(1992, 'lnp_lit_share')]), decimals=2)




def fe_elast(df, y):
    r = smf.ols(f'{y} ~ lsuma + C(dept_code) + C(year)', df).fit(cov_type='cluster', cov_kwds={'groups': df.dept_code})
    return r.params['lsuma'], r.bse['lsuma']


e1, s1 = fe_elast(dl[dl.year.between(1992, 2011)], 'lgdp')
e2, s2 = fe_elast(dl[dl.year.between(2013, 2024)], 'lgdp')
n1, ns1 = fe_elast(dl[dl.year.between(1992, 2011)], 'lne')
n2, ns2 = fe_elast(dl[dl.year.between(2013, 2024)], 'lne')
e3, s3 = fe_elast(dl[dl.year.between(2012, 2024)], 'lgdp')
n3, ns3 = fe_elast(dl[dl.year.between(2012, 2024)], 'lne')
claim('GRO-03', 'README §13.2 (v2.0 record)', 'Elasticity of department GDP to light, department and year FE, SE clustered by department: 1992–2011 (SE), 2013–2024 (SE)',
      (0.26, 0.12, 0.33, 0.26), (e1, s1, e2, s2), decimals=2)
Wd = dl.pivot(index='dept', columns='year', values=['lgdp', 'lsuma'])
ld = {(a, b): np.corrcoef(Wd['lgdp'][b] - Wd['lgdp'][a], Wd['lsuma'][b] - Wd['lsuma'][a])[0, 1] for a, b in [(1992, 2011), (2013, 2024), (2012, 2024)]}
claim('GRO-05', 'METHODS §5.2; QUALITY §1, L16; README §13.2 (v2.0 record)', 'Correlation of long differences across departments: 1992→2011; VIIRS era 2013→2024 and 2012→2024 (min, max)',
      (0.26, 0.41, 0.48), (ld[(1992, 2011)], min(ld[(2013, 2024)], ld[(2012, 2024)]), max(ld[(2013, 2024)], ld[(2012, 2024)])), decimals=2,
      note='v2.0 documents printed 0.27 for 1992→2011 (0.2645, rounded twice); corrected in 2.1')
t = dl[dl.dept == 'Tarija'].set_index('year')
claim('GRO-06', 'METHODS §5.2', "Tarija: GDP fell and light rose between 2013 and 2024", (True, True),
      (bool(t.gdp_mp[2024] < t.gdp_mp[2013]), bool(t.ntl_sum_area[2024] > t.ntl_sum_area[2013])))


def trend_stats(meas, a, b):
    yrs = list(range(a, b + 1))
    w = wide(meas)[yrs].dropna()
    tt = np.array(yrs, float) - np.mean(yrs)
    out = {}
    for geo, y in w.iterrows():
        bh = np.polyfit(tt, y.values, 1)
        res = y.values - np.polyval(bh, tt)
        s = res.std(ddof=2)
        with np.errstate(divide='ignore', invalid='ignore'):     # a perfectly linear series has s = 0
            out[geo] = (bh[0], s, bh[0] / (s / np.sqrt((tt ** 2).sum())))
    return pd.DataFrame(out, index=['trend', 'sd', 't']).T


size = p[p.year.between(2013, 2024)].groupby('geo_id').n_px_lit_w.mean()
q5 = pd.qcut(size, 5, labels=False)
nz = {}
for a, b in [(2013, 2024), (1992, 2011)]:
    ts = trend_stats('lnp_ntl_sum', a, b).join(q5.rename('q'))
    nz[(a, 'Q1')] = ts[ts.q == 0].sd.median()
    nz[(a, 'Q5')] = ts[ts.q == 4].sd.median()
    nz[(a, 't')] = (ts.t.abs() > 2).mean()
nfull = {(a, b): int(wide('lnp_ntl_sum').loc[:, a:b].notna().all(axis=1).sum()) for a, b in [(2013, 2024), (1992, 2011)]}
nq1 = {(a, b): int((wide('lnp_ntl_sum').loc[:, a:b].notna().all(axis=1) & (q5 == 0)).sum()) for a, b in [(2013, 2024), (1992, 2011)]}
claim('GRO-17', 'METHODS §5.2; DATA_GUIDE §9.5; QUALITY §1', 'The trend statistics use the units lit in every year of the window: 2013–2024, 1992–2011; of them in the smallest fifth (of 69): 2013–2024, 1992–2011',
      (328, 307, 56, 40), (nfull[(2013, 2024)], nfull[(1992, 2011)], nq1[(2013, 2024)], nq1[(1992, 2011)]),
      note='the excluded units are the darkest, so the smallest fifth’s residual SDs are lower bounds')
claim('GRO-07', 'METHODS §5.2; DATA_GUIDE §9.5; QUALITY §1, L02', 'Residual SD of ln ntl_sum around a linear trend, median by lit-area quintile (2013–2024 mean lit area), units lit in every year: 2013–2024 smallest fifth, largest fifth; 1992–2011 smallest, largest',
      (0.27, 0.10, 0.41, 0.26), (nz[(2013, 'Q1')], nz[(2013, 'Q5')], nz[(1992, 'Q1')], nz[(1992, 'Q5')]), decimals=2)
ts13 = trend_stats('lnp_ntl_sum', 2013, 2024).join(q5.rename('q'))
pw9211 = trend_stats('lnp_ntl_pw_mean', 1992, 2011).join(q5.rename('q')).groupby('q').sd.median()
shares = tuple((trend_stats(m, 2013, 2024).t.abs() > 2).mean() * 100 for m in ['lnp_ntl_pw_mean', 'lnp_lit_share', 'lnp_ntl_mean_lit'])
claim('GRO-08', 'AUDIT §5.2 (IR1); README §13.2 (v2.0 record)', 'Share of units with a significant (|t| > 2) 2013–2024 trend in ln ntl_sum, %: of the 328 units lit every year; of all 343',
      (94, 90), (100 * nz[(2013, 't')], 100 * nz[(2013, 't')] * nfull[(2013, 2024)] / 343), decimals=0)
claim('GRO-09', 'METHODS §5.2; DATA_GUIDE §9.5; QUALITY §1; README §13.2 (v2.0 record)', 'Smallest 11-year log change distinguishable from noise (2·√2·SD): smallest fifth, largest fifth',
      (0.8, 0.3), (2 * math.sqrt(2) * nz[(2013, 'Q1')], 2 * math.sqrt(2) * nz[(2013, 'Q5')]), decimals=1)

# =================================================================================================
# E. The seam and the logs (METHODS 5.3, 5.4)
# =================================================================================================
nt = p.groupby('year')[['ntl_sum', 'ntl_sum_lit', 'n_px_lit_w', 'n_px_valid_w']].sum()
nt_ = nt
pwn = p.assign(w=p.ntl_pw_mean * p.pop_2024).groupby('year').w.sum() / p.groupby('year').pop_2024.sum()
dln = lambda s: math.log(s[2012] / s[2011])
claim('SEAM-01', 'METHODS §5.3; DATA_GUIDE §9.1; QUALITY §2.5; anomaly notebook §1', 'National Δln 2011→2012 (lit = above 0.4 nW): lit share, mean lit radiance, total light, population-weighted mean',
      (-0.140, 0.226, 0.052, 0.237),
      (dln(nt.n_px_lit_w / nt.n_px_valid_w), dln(nt.ntl_sum_lit / nt.n_px_lit_w), dln(nt.ntl_sum), dln(pwn)), decimals=3,
      note='national = sums over units; mean lit radiance = Σ ntl_sum_lit / Σ n_px_lit_w; lit share = Σ n_px_lit_w / Σ n_px_valid_w')
qq = pd.qcut(Y[2011].ntl_pw_mean.rank(method='first'), 5, labels=False)
seam, typ = {}, {}
for meas in ['lnp_ntl_sum', 'lnp_ntl_pc_census', 'lnp_ntl_pw_mean', 'lnp_lit_share', 'lnp_ntl_mean_lit']:
    w = wide(meas)
    s = (w[2012] - w[2011]).groupby(qq).median()
    ty = pd.concat([w[y] - w[y - 1] for y in list(range(1993, 2012)) + list(range(2014, 2025))], axis=1).median(axis=1).groupby(qq).median()
    seam[meas], typ[meas] = s, ty
claim('SEAM-02', 'METHODS §5.3; DATA_GUIDE §9.1', 'Median Δln 2011→2012 by quintile of 2011 ntl_pw_mean, dimmest and 4th fifth: ntl_sum; ntl_pc_census; ntl_pw_mean',
      (1.16, -0.27, 1.15, -0.28, 5.36, 0.25),
      (seam['lnp_ntl_sum'][0], seam['lnp_ntl_sum'][3], seam['lnp_ntl_pc_census'][0], seam['lnp_ntl_pc_census'][3],
       seam['lnp_ntl_pw_mean'][0], seam['lnp_ntl_pw_mean'][3]), decimals=2)
SEAMDOC = {'lnp_ntl_sum': (1.16, 0.29, -0.18, -0.27, -0.11), 'lnp_ntl_pc_census': (1.15, 0.29, -0.22, -0.28, -0.13),
           'lnp_ntl_pw_mean': (5.36, 1.56, 0.62, 0.25, 0.23), 'lnp_lit_share': (0.97, 0.19, -0.27, -0.49, -0.17),
           'lnp_ntl_mean_lit': (-0.06, 0.46, 0.33, 0.27, 0.16)}
for k, (meas, doc) in enumerate(SEAMDOC.items()):
    claim(f'SEAM-{4 + k:02d}', 'DATA_GUIDE §9.1', f'Median Δln 2011→2012 by quintile of 2011 ntl_pw_mean, Q1 (dimmest) to Q5: {meas[4:]}',
          doc, tuple(seam[meas][i] for i in range(5)), decimals=2)
claim('SEAM-09', 'DATA_GUIDE §9.1', 'Typical-year median Δln, range over the quintiles: lit_share; ntl_mean_lit', (0.05, 0.13, -0.01, 0.01),
      (typ['lnp_lit_share'].min(), typ['lnp_lit_share'].max(), typ['lnp_ntl_mean_lit'].min(), typ['lnp_ntl_mean_lit'].max()), decimals=2)
# SEAM-10 (v3.0 cold read, CR6): how many units stand behind the quintile medians, and the ε-log version
_dq = lambda m: wide(m)[2012] - wide(m)[2011]
_nq = {m: _dq(m).notna().groupby(qq).sum() for m in ['lnp_ntl_sum', 'lnp_ntl_pw_mean', 'lnp_lit_share', 'lnp_ntl_mean_lit']}
_nq['lnp_ntl_pc_census'] = _dq('lnp_ntl_pc_census').notna().groupby(qq).sum()
_nall = pd.DataFrame(_nq)
claim('SEAM-10', 'METHODS §5.3; DATA_GUIDE §9.1; README §11; anomaly notebook §1', 'Units behind the quintile medians, pure logs — Q1: ntl_sum (= ntl_pc_census), ntl_pw_mean, lit_share (= ntl_mean_lit); Q2: ntl_sum, ntl_pw_mean, lit_share; Q3 min, max over the five measures; Q4 min, max; Q5 min, max. Dimmest fifth on ln(x + ε) (ln_ntl_pw_mean): units, median Δ',
      (48, 36, 6, 66, 65, 44, 66, 67, 68, 68, 69, 69, 69, 0.94),
      (int(_nq['lnp_ntl_sum'][0]), int(_nq['lnp_ntl_pw_mean'][0]), int(_nq['lnp_lit_share'][0]), int(_nq['lnp_ntl_sum'][1]), int(_nq['lnp_ntl_pw_mean'][1]),
       int(_nq['lnp_lit_share'][1]), int(_nall.loc[2].min()), int(_nall.loc[2].max()), int(_nall.loc[3].min()), int(_nall.loc[3].max()), int(_nall.loc[4].min()), int(_nall.loc[4].max()),
       int(_dq('ln_ntl_pw_mean').notna().groupby(qq).sum()[0]), float(_dq('ln_ntl_pw_mean').groupby(qq).median()[0])),
      note='Q1 ntl_pc_census = ' + str(int(_nq['lnp_ntl_pc_census'][0])) + ', ntl_mean_lit = ' + str(int(_nq['lnp_ntl_mean_lit'][0])),
      decimals=(None,) * 13 + (2,))
claim('SEAM-03', 'METHODS §5.3; DATA_GUIDE §9.1', 'Typical-year median Δln (within-era years), range over the quintiles: ntl_sum; ntl_pc_census; ntl_pw_mean',
      (0.05, 0.08, 0.03, 0.07, 0.04, 0.05),
      (typ['lnp_ntl_sum'].min(), typ['lnp_ntl_sum'].max(), typ['lnp_ntl_pc_census'].min(), typ['lnp_ntl_pc_census'].max(),
       typ['lnp_ntl_pw_mean'].min(), typ['lnp_ntl_pw_mean'].max()), decimals=2)

EPS = {}
for v, src in [('ntl_pw_mean', 'PWMean_NTL'), ('ntl_pc', None), ('ntl_mean_lit', None), ('lit_share', None)]:
    EPS[v] = 0.1 * p.loc[p[v] > 0, v].median()
claim('LOG-01', 'DATA_GUIDE §7', 'ε = 0.1 × median positive value: ntl_pw_mean, ntl_pc, ntl_mean_lit, lit_share',
      (0.0505, 0.00055, 0.119, 0.00077), (EPS['ntl_pw_mean'], EPS['ntl_pc'], EPS['ntl_mean_lit'], EPS['lit_share']), decimals=(4, 5, 3, 5))
ok_ln = all(np.allclose(p['ln_' + v], np.log(p[v] + EPS[v]), equal_nan=True, rtol=0, atol=1e-12) for v in EPS)
claim('LOG-02', 'DATA_GUIDE §7', 'ln_* = ln(x + ε) with these ε, and lnp_* = ln(x) (max abs difference ≤ 1e-12)', True,
      bool(ok_ln and all(np.allclose(p['lnp_' + v], np.log(p[v].where(p[v] > 0)), equal_nan=True, rtol=0, atol=1e-12)
                         for v in ['ntl_sum', 'ntl_pw_mean', 'ntl_pc', 'ntl_pc_census', 'ntl_pc_wp', 'ntl_mean_lit', 'lit_share'])))
pw = wide('ntl_pw_mean')
below = (pw.loc[:, 1992:2011] < EPS['ntl_pw_mean']).stack().mean()
claim('LOG-03', 'METHODS §5.4; DATA_GUIDE §9.6; AUDIT A2', 'Share of 1992–2011 unit-years with ntl_pw_mean below ε, %', 40, 100 * below, decimals=0)


def beta(x0, x1, T, eps=None):
    if eps is None:
        ok = (x0 > 0) & (x1 > 0)
        l0, l1 = np.log(x0[ok]), np.log(x1[ok])
    else:
        l0, l1 = np.log(x0 + eps), np.log(x1 + eps)
    gg = (l1 - l0) / T
    return np.polyfit(l0, gg, 1)[0], gg.median()


com = (pw[1993] > 0) & (pw[2011] > 0)
be, ge = beta(pw[1993][com], pw[2011][com], 18, EPS['ntl_pw_mean'])
bp, gp = beta(pw[1993][com], pw[2011][com], 18)
claim('LOG-04', 'METHODS §5.4; DATA_GUIDE §9.6; QUALITY L11; .dta note ln_ntl_pw_mean', 'ntl_pw_mean, 1993→2011 (full years), the units positive in both years: units; median growth per year, ln(x+ε) and pure log; β-convergence slope, ln(x+ε) and pure log',
      (301, 0.038, 0.060, 0.001, -0.013), (int(com.sum()), ge, gp, be, bp), decimals=(None, 3, 3, 3, 3),
      note='β = OLS slope of annualised endpoint growth on the initial log level; the same units on both scales')
be9, ge9 = beta(pw[1992], pw[2011], 19, EPS['ntl_pw_mean'])
bp9, gp9 = beta(pw[1992], pw[2011], 19)
claim('LOG-06', 'anomaly notebook §5 (robustness table)', 'ntl_pw_mean 1992→2011 as the anomaly notebook computes it (ε scale on all 343 units, pure logs on the units positive at both ends): median growth ε, pure; β ε, pure',
      (0.044, 0.076, 0.007, -0.016), (ge9, gp9, be9, bp9), decimals=3, note='its v2.1 values are LOG-05')

# =================================================================================================
# F. Measurement details (pixel area, v1 bias)
# =================================================================================================
A_WGS, F_WGS = 6378137.0, 1 / 298.257223563
E2 = F_WGS * (2 - F_WGS)


def pixel(lat):
    """North-south and east-west size (m) of a 15-arc-second cell on the WGS84 ellipsoid."""
    ph, d = math.radians(lat), math.radians(15 / 3600)
    w = 1 - E2 * math.sin(ph) ** 2
    return A_WGS * (1 - E2) / w ** 1.5 * d, A_WGS / math.sqrt(w) * math.cos(ph) * d


LAT_N, LAT_S = -9.6696, -22.9066          # the boundary file's northern and southern extremes (GEO-04)
(nsN, ewN), (nsS, ewS) = pixel(LAT_N), pixel(LAT_S)
claim('MEAS-01', 'METHODS §2.1; DATA_GUIDE §1, §7', 'A 15″ pixel in Bolivia: north–south size (m, north and south); east–west size (m, north and south); area (km², north and south)',
      (461, 461, 457, 427, 0.211, 0.197), (nsN, nsS, ewN, ewS, nsN * ewN / 1e6, nsS * ewS / 1e6), decimals=(0, 0, 0, 0, 3, 3),
      note='WGS84 ellipsoid at 9.67° S and 22.91° S; v2.0 documents said "about 464 m × 445 m" and 0.198–0.211 km²')
pa = p[p.ntl_sum > 0].assign(a=lambda d: d.ntl_sum_area / d.ntl_sum).groupby('geo_id').a.median()
claim('MEAS-07', 'METHODS §3.3; DATA_GUIDE §9.8; QUALITY §2.6, L10; .dta note ntl_sum_area; AUDIT A6', 'Median area of a unit’s lit pixels (ntl_sum_area / ntl_sum), km²: smallest and largest unit; ratio − 1, %',
      (0.1975, 0.2105, 6.6), (pa.min(), pa.max(), 100 * (pa.max() / pa.min() - 1)), decimals=(4, 4, 1))
claim('MEAS-02', 'DATA_GUIDE §9.8', 'Spearman rank correlation of ntl_sum and ntl_sum_area, 2024', 0.99994,
      stats.spearmanr(Y[2024].ntl_sum, Y[2024].ntl_sum_area)[0], decimals=5)
claim('MEAS-06', 'DATA_GUIDE §12 (lit_share means)', 'Mean lit share (lit = above 0.4 nW) over unit-years: 1992–2011, 2012–2024, 2013–2024', (0.031, 0.069, 0.072),
      (p[p.era == 1].lit_share.mean(), p[p.era == 2].lit_share.mean(), p[p.year >= 2013].lit_share.mean()), decimals=3,
      note='v2.1 values: MEAS-06h')

# =================================================================================================
# G. Anomaly flags (DATA_GUIDE 10)
# =================================================================================================
short = set(an.loc[(an.era != 'reconstructed') & (an.context_tag == 'candidate') & (an.corroboration >= 3), 'geo_id'])
claim('ANOM-01', 'DATA_GUIDE §3, §10; METHODS §3.6; QUALITY L19; anomaly notebook §9, §10', 'Tagged anomaly flags (rows of bolivia343_anomalies.csv); shortlisted units (anom_shortlist)',
      (4075, 35, 35), (len(an), len(short), int(Y[2024].anom_shortlist.sum())))
claim('ANOM-02', 'DATA_GUIDE §10', 'Unit-years carrying a flag; carrying a candidate', (2052, 561),
      (int((p.anom_n > 0).sum()), int((p.anom_n_cand > 0).sum())))
sh = Y[2024][Y[2024].anom_shortlist == 1]
claim('ANOM-03', 'DATA_GUIDE §10; anomaly notebook §9', 'Shortlisted units in La Paz, the most of any department; then Beni and Oruro', (8, True, 6, 6),
      (int((sh.dept == 'La Paz').sum()), bool(sh.dept.value_counts().idxmax() == 'La Paz'), int((sh.dept == 'Beni').sum()), int((sh.dept == 'Oruro').sum())))
lead = ['Mapiri', 'Reyes', 'Caracollo', 'San Pedro de Quemes', 'Bolpebra', 'Sabaya']
names = set(sh.mun_name)
claim('ANOM-04', 'DATA_GUIDE §10; anomaly notebook §9', 'The six named leaders are on the shortlist', True,
      all(any(n == x or x.startswith(n) for x in names) for n in lead), note='names matched by prefix (official names can be longer)')
rev12 = an[(an.year == 2012) & an.anomaly_type.isin(['spike', 'dip'])]
claim('ANOM-05', 'DATA_GUIDE §9.2; .dta note viirs_partial_yr; anomaly notebook §1, §6', '2012 one-year reversals (spikes and dips, unit × measure)', 129, int(len(rev12[['geo_id', 'measure']].drop_duplicates())))

# =================================================================================================
# H. Summary statistics (DATA_GUIDE 12)
# =================================================================================================
SUMM = [('ntl_pw_mean', (1.43, 0.15, 3.98, 0.97, 83.4), 2), ('ntl_sum', (459, 30, 1037, 108, 67145), 0),
        ('ntl_sum_area', (93.5, 6.2, 211, 22, 13680), None), ('ntl_mean_lit', (1.87, 1.19, 2.03, 1.19, 41.8), 2),
        ('lit_share', (0.031, 0.0013, 0.069, 0.010, 1), 3), ('ntl_pc_census', (0.0134, 0.0038, 0.0190, 0.0112, 1.72), 4)]
for i, (v, doc, dec) in enumerate(SUMM):
    a, b = p[p.era == 1][v], p[p.era == 2][v]
    comp = (a.mean(), a.median(), b.mean(), b.median(), p[v].max())
    # each element is compared at the precision it is printed with in DATA_GUIDE §12
    okv = []
    for dv, cv in zip(doc, comp):
        s = f'{dv}'
        dd = len(s.split('.')[1]) if '.' in s else 0
        if dv >= 1000:                              # printed with a thousands separator and 3-4 significant digits
            okv.append(abs(cv - dv) / dv < 0.005)
        else:
            okv.append(abs(cv - dv) <= 0.5 * 10 ** -dd + 1e-12)
    claim(f'SUM-{i + 1:02d}', 'DATA_GUIDE §12', f'{v}: mean and median 1992–2011, mean and median 2012–2024, maximum', doc, comp, tol=float('inf'),
          note='each element at its printed precision (values ≥ 1,000: within 0.5 %)')
    REG[-1]['verdict'] = 'PASS' if all(okv) else 'FAIL'

# =================================================================================================
# I. Regression gate v1.0 -> v2.0 (needs the archived v1.0 panel)
# =================================================================================================
if V1.exists():
    v1 = pd.read_csv(V1, dtype={'geo_id': str, 'ine_mun_id': str, 'date': str}, **RT).set_index(['geo_id', 'year']).sort_index()
    v2 = ee21.set_index(['geo_id', 'year']).sort_index()                # v2.0 = v2.1 data (2.1 changed documents only)
    same_txt = all((v1[c] == v2[c]).all() for c in ['ine_mun_id', 'name', 'name_ascii', 'dept', 'unit_type', 'date'])
    num = ['Sum_NTL', 'PWMean_NTL', 'N_Lit', 'N_Valid', 'PWObsShare', 'Population', 'Area_km2', 'AreaEA_km2']
    mrel = max((((v1[c] - v2[c]).abs()) / v1[c].abs().replace(0, 1)).max() for c in num)
    bit = all((v1[c] == v2[c]).all() for c in ['N_Lit', 'N_Valid', 'Population', 'Area_km2', 'AreaEA_km2'])
    claim('REG-01', 'CHANGELOG 2.0; AUDIT §2; METHODS §6', 'v2.0 EE panel vs v1.0: same 11,319 keys and 16 non-Mean columns (8 text, 8 numeric); max relative difference below 7e-16; counts, population and areas bit-identical',
          (True, True, True, True), (bool(v1.index.equals(v2.index)), bool(same_txt), bool(mrel < 7e-16), bool(bit)),
          note=f'max relative difference measured: {mrel:.1e}')
    m1 = (v1.Mean_NTL - v1.Sum_NTL / v1.N_Lit).abs() / v1.Mean_NTL
    claim('REG-02', 'AUDIT §2', 'v1.0 Mean_NTL = Sum_NTL / N_Lit (max relative difference below 1e-12)', True, bool(m1.max() < 1e-12))
else:
    record('REG-01', 'CHANGELOG 2.0; AUDIT §2; METHODS §6', 'v2.0 EE panel vs v1.0: every unchanged column reproduces v1.0 to 7e-16',
           'below 7e-16', f'not recomputed: the v1.0 panel was not found at {V1}')
    record('REG-02', 'AUDIT §2', 'v1.0 Mean_NTL = Sum_NTL / N_Lit', 'to 1e-12', f'not recomputed: the v1.0 panel was not found at {V1}')

# =================================================================================================
# J. Geometry (needs geopandas)
# =================================================================================================
try:
    import geopandas as gpd
    gdf = gpd.read_file(DATA / 'ntl_popw_bolivia343_annual_boundaries.geojson', engine='pyogrio')
    lat = gdf.set_index('geo_id').geometry.representative_point().y
    claim('GEO-01', 'DATA_GUIDE §9.8; AUDIT A6', 'Correlation of lit-pixel area with the latitude of the unit', 0.99,
          pd.concat([lat.rename('lat'), pa.rename('pa')], axis=1).corr().iloc[0, 1], decimals=2)
    gg = gdf.set_index('geo_id')
    nm = gg.groupby('name').agg(n=('dept', 'size'), nd=('dept', 'nunique'))
    claim('GEO-02', 'DATA_GUIDE §5.3', 'Names shared by more than one unit; units carrying them; all in different departments; San Pedro’s count',
          (8, 17, True, 3), (int((nm.n > 1).sum()), int(nm.loc[nm.n > 1, 'n'].sum()), bool((nm.n == nm.nd).all()), int(nm.loc['San Pedro', 'n'])),
          note='v2.0 DATA_GUIDE said "nine repeat across departments"; corrected in 2.1')
    claim('GEO-03', 'AUDIT P3', 'Σ of the units’ Earth Engine geodesic areas vs the union area measured by probe P3 (1,072,370 km²); Σ of the equal-area areas',
          (1072370, 1068783), (Y[2024].area_geod_km2.sum(), Y[2024].area_ea_km2.sum()), tol=2, note='tolerance 2 km²')
    lo, hi = pa.idxmin(), pa.idxmax()
    claim('GEO-05', 'AUDIT §5.1 (V11)', 'Units with the smallest and largest lit pixels (ntl_sum_area / ntl_sum): the smallest lies south of the largest; their names',
          (True, 'Bermejo', 'Ingavi'), (bool(lat[lo] < lat[hi]), gg.loc[lo, 'name'], gg.loc[hi, 'name']),
          note='v2.0 validation narrative had the northern and southern areas swapped; corrected in 2.1')
    # PART-01 (v3.0 cold read, CR5): do the units' coverage weights double count shared borders? Each unit's
    # coverage-weighted pixel count times the ellipsoidal area of a 15" cell at its latitude, against its own
    # equal-area area. Overlap would push small, long-bordered units above 1.
    _pxa = lat.map(lambda la: pixel(la)[0] * pixel(la)[1] / 1e6)
    _y24 = Y[2024]
    _ratio = _y24.n_px_valid_w * _pxa.reindex(_y24.index) / _y24.area_ea_km2
    claim('PART-01', 'METHODS §6; QUALITY L08; DATA_GUIDE §9.7; AUDIT §6.7 (CR5)', 'Coverage-weighted pixel count × cell area / equal-area area: all 343 units together; smallest and largest unit; Σ of the units’ coverage-weighted counts (pixel-equivalents)',
          (1.0000, 0.9985, 1.0007, 5222012),
          (float((_y24.n_px_valid_w * _pxa.reindex(_y24.index)).sum() / _y24.area_ea_km2.sum()), float(_ratio.min()), float(_ratio.max()), float(_y24.n_px_valid_w.sum())),
          decimals=(4, 4, 4, 0))
    b = gdf.total_bounds
    claim('GEO-04', 'METHODS §2.1', 'Latitude extent of the 343 units, degrees south: north edge, south edge', (9.7, 22.9), (-b[3], -b[1]), decimals=1)
except ImportError:
    record('GEO-01', 'DATA_GUIDE §9.8', 'Correlation of lit-pixel area with latitude', '0.99', 'skipped: geopandas not installed')
    record('GEO-02', 'DATA_GUIDE §5.3', 'Names repeated across departments', '9', 'skipped: geopandas not installed')
    record('GEO-03', 'AUDIT P3', 'Sum of equal-area land areas', '1,072,370 km²', 'skipped: geopandas not installed')
    record('GEO-04', 'METHODS §2.1', 'Latitude extent of the 343 units', '9.7 / 22.9 °S', 'skipped: geopandas not installed')
    record('GEO-05', 'AUDIT §5.1 (V11)', 'Units with the smallest and largest lit pixels', 'Bermejo / Ingavi', 'skipped: geopandas not installed')
    record('PART-01', 'METHODS §6; QUALITY L08', 'Coverage-weighted counts against equal-area areas', '1.0000; 0.9985–1.0007', 'skipped: geopandas not installed')

# =================================================================================================
# L. More anomaly counts (anomaly notebook narrative, DATA_GUIDE 9.2) and the courseware's worked rows
# =================================================================================================
claim('ANOM-06', 'anomaly notebook §6, §7, §1', 'One-year reversals (spikes + dips, rows); spatial flags (rows) and the units carrying them; 2012 lit-share dips',
      (674, 227, 97, 17),
      (int(an.anomaly_type.isin(['spike', 'dip']).sum()), int(an.anomaly_type.str.contains('LISA|out of line').sum()),
       int(an.loc[an.anomaly_type.str.contains('LISA|out of line'), 'geo_id'].nunique()),
       int(((an.year == 2012) & (an.measure == 'LitShare') & (an.anomaly_type == 'dip')).sum())))
row = lambda n, y: p[(p.mun_name == n) & (p.year == y)].iloc[0]
sc, lp, ea_ = row('Santa Cruz de la Sierra', 2013), row('Nuestra Señora de La Paz', 2013), row('El Alto', 2013)
claim('COURSE-01', 'README §5.1; EXERCISES E2', 'Santa Cruz de la Sierra 2013 (v3.0): SumLit_NTL, N_LitW, N_Lit, Mean_NTL, SumLit_NTL / N_Lit, N_ValidW, Sum_NTL, PWMean_NTL, Population',
      (45992.51, 3004.74, 3124, 15.307, 14.722, 6380.14, 46064.90, 30.547, 2120730.4),
      (sc.ntl_sum_lit, sc.n_px_lit_w, int(sc.n_px_lit), sc.ntl_mean_lit, sc.ntl_sum_lit / sc.n_px_lit, sc.n_px_valid_w, sc.ntl_sum, sc.ntl_pw_mean, sc.pop_2024),
      decimals=(2, 2, None, 3, 3, 2, 2, 3, 1))
claim('COURSE-02', 'README §2.6 (TRY IT #10); EXERCISES E9; script TRY IT #10', 'Counting every observed pixel as lit (TRY IT #10; derived: Mean_NTL becomes ntl_sum / n_px_valid_w): La Paz 2013 before, after; Santa Cruz 2013 before, after',
      (15.70, 1.97, 15.31, 7.22), (lp.ntl_mean_lit, lp.ntl_sum / lp.n_px_valid_w, sc.ntl_mean_lit, sc.ntl_sum / sc.n_px_valid_w), decimals=2,
      note='also measured live in the Code Editor, 2026-12-02 (README §2.6)')
claim('COURSE-03', 'EXERCISES E8', 'PWMean_NTL / Mean_NTL, 2013: La Paz, Santa Cruz de la Sierra, El Alto; La Paz under the unconstrained weight (21.141 / Mean_NTL)',
      (2.71, 2.00, 1.65, 1.35),
      (lp.ntl_pw_mean / lp.ntl_mean_lit, sc.ntl_pw_mean / sc.ntl_mean_lit, ea_.ntl_pw_mean / ea_.ntl_mean_lit, 21.141 / lp.ntl_mean_lit), decimals=2,
      note='21.141 is a live TRY IT measurement (EXERCISES E5, v3.0)')
_b24 = p[(p.year == 2024) & p.ntl_mean_lit.isna()].set_index('mun_name')
_nl0 = (p.n_px_lit == 0) & (p.ntl_sum > 0)
claim('COURSE-04', 'README §5.5; EXERCISES E9', '2024: units with a blank Mean_NTL, all observed and dark (ntl_sum = 0, ntl_pw_mean = 0, pw_obs_share = 1); their pop_2024: Puerto Siles, Ingavi, Santos Mercado, TIOC Multiétnico; Puerto Siles n_px_valid. Unit-years lit only below 0.4 nW (n_px_lit = 0, ntl_sum > 0), and before 2012',
      (4, True, 2070, 1257, 1431, 3775, 10382, 2006, 1969),
      (len(_b24), bool((_b24.ntl_sum == 0).all() and (_b24.ntl_pw_mean == 0).all() and (_b24.pw_obs_share == 1).all()),
       _b24.loc['Puerto Siles', 'pop_2024'], _b24.loc['Ingavi', 'pop_2024'], _b24.loc['Santos Mercado', 'pop_2024'],
       _b24.loc[[n for n in _b24.index if n.startswith('TIOC-Territorio Indígena Multiétnico')][0], 'pop_2024'],
       int(_b24.loc['Puerto Siles', 'n_px_valid']), int(_nl0.sum()), int((_nl0 & (p.year <= 2011)).sum())), tol=0.5)

V1A = V1.with_name('bolivia343_anomalies_v1.0.csv')
if V1A.exists():
    a1 = pd.read_csv(V1A, dtype={'geo_id': str, 'ine_mun_id': str})
    s1 = a1.loc[(a1.era != 'reconstructed') & (a1.context_tag == 'candidate') & (a1.corroboration >= 3)]
    nm1 = dict(zip(a1.geo_id, a1.name))
    s21_ = set(an21.loc[(an21.era != 'reconstructed') & (an21.context_tag == 'candidate') & (an21.corroboration >= 3), 'geo_id'])
    nm2 = dict(zip(p21.geo_id, p21.mun_name))
    left = sorted(nm1[g] for g in set(s1.geo_id) - s21_)
    joined = sorted(nm2[g] for g in s21_ - set(s1.geo_id))
    sc1 = a1[a1.anomaly_type.str.contains('→')].assign(kind=lambda d: d.anomaly_type.str.replace(r'\s*\d{4}→\d{4}', '', regex=True))
    gk = sc1.groupby(['geo_id', 'measure', 'year', 'kind']).anomaly_type.nunique()
    claim('REG-04', 'AUDIT A4; CHANGELOG 2.0', 'v1.0 spatial-change flags: distinct flags (window removed from the type); those found in both VIIRS windows, which v1.0 counted twice',
          (130, 69), (len(gk), int((gk > 1).sum())))
    claim('REG-03', 'CHANGELOG 2.0', 'v1.0 anomaly table: flags, shortlist; units leaving and joining the shortlist in v2.0',
          (4338, 101, 'Calamarca, Quirusillas, Teoponte, Villa Abecia', 'Humanata, Yotala'),
          (len(a1), s1.geo_id.nunique(), ', '.join(left), ', '.join(joined)))
else:
    record('REG-03', 'CHANGELOG 2.0', 'v1.0 anomaly table: 4,338 flags, shortlist 101; four units leave and two join in v2.0', 'as stated',
           f'not recomputed: the v1.0 anomaly table was not found at {V1A}')

# =================================================================================================
# H. The v2.x audit record (AUDIT §1–§5; CHANGELOG 1.0–2.1). Its numbers describe the version-2.1 files, so
#    they are recomputed on those (--v21, or git 009576e). These claims carry the suffix h.
# =================================================================================================
if HAVE21:
    Y21 = {y: p21[p21.year == y].set_index('geo_id') for y in (1992, 2011, 2024)}
    w21 = lambda c: p21.pivot(index='geo_id', columns='year', values=c)
    claim('STR-05h', 'AUDIT §2', '(v2.1) Blank ntl_mean_lit = unit-years with n_px_lit = 0; blanks anywhere else in the EE columns; unobserved unit-years',
          (389, 389, 0, 0), (int(p21.ntl_mean_lit.isna().sum()), int((p21.n_px_lit == 0).sum()),
                             int(ee21[[c for c in ee_num if c in ee21.columns]].isna().sum().sum()), int((p21.n_px_valid == 0).sum())))
    claim('STR-12', 'AUDIT §2; CHANGELOG 2.0', '(v2.1) ntl_mean_lit = ntl_sum / n_px_lit_w (max relative difference below 1e-12); v3.0 redefines it (STR-16)', True,
          bool(((p21.ntl_mean_lit - p21.ntl_sum / p21.n_px_lit_w).abs() / p21.ntl_mean_lit).max() < 1e-12))
    claim('STR-15h', 'AUDIT §5.2 (IR4)', '(v2.1) unit_type typed from labels in the names: municipality, indigenous_autonomy, tioc',
          (336, 4, 3), tuple(int((Y21[2024].unit_type == k).sum()) for k in ('municipality', 'indigenous_autonomy', 'tioc')))
    claim('POP-01h', 'AUDIT §2', '(v2.1) National total of the fixed weight pop_2024, on the light grid', 12318542.30, Y21[2024].pop_2024.sum(), decimals=2)
    s24h = pws21[pws21.year == 2024]
    claim('POP-19h', 'AUDIT §2; AUDIT §5.2 (IR5)', '(v2.1) People outside the 343 polygons (raster total 12,328,820 minus the native sum); lost between the native sum and the light-grid sum',
          (2231, 8047), (12328820 - s24h.PopNative.sum(), s24h.PopNative.sum() - s24h.Population.sum()), tol=1)
    q21 = pd.qcut(Y21[2011].ntl_pw_mean.rank(method='first'), 5, labels=False)
    _w = w21('lnp_ntl_sum')
    _s = (_w[2012] - _w[2011]).groupby(q21).median()
    _t = pd.concat([_w[y] - _w[y - 1] for y in list(range(1993, 2012)) + list(range(2014, 2025))], axis=1).median(axis=1).groupby(q21).median()
    claim('SEAM-02h', 'AUDIT §2 (A1)', '(v2.1) Median Δln ntl_sum 2011→2012, dimmest and 4th fifth by 2011 ntl_pw_mean; typical within-era year, range over the fifths',
          (1.17, -0.27, 0.05, 0.08), (_s[0], _s[3], _t.min(), _t.max()), decimals=2)
    _wl = w21('lnp_lit_share')
    claim('SEAM-07h', 'AUDIT §5.1 (V5)', '(v2.1) Median Δln lit_share 2011→2012, 4th fifth by 2011 ntl_pw_mean', -0.7648,
          (_wl[2012] - _wl[2011]).groupby(q21).median()[3], decimals=4)
    _d = cb[cb.census_year == 1992][['geo_id', 'elec_rate']].merge(p21[p21.year == 1992], on='geo_id')
    claim('LEV-05h', 'AUDIT §5.1 (V1)', '(v2.1) Spearman ρ of household electricity access and ln ntl_pw_mean, 1992', 0.6749,
          fit(_d, 'elec_rate', 'lnp_ntl_pw_mean')['rho'], decimals=4)
    _size = p21[p21.year.between(2013, 2024)].groupby('geo_id').n_px_lit_w.mean()
    _q5 = pd.qcut(_size, 5, labels=False)
    _ok = {k: _w.loc[:, k[0]:k[1]].notna().all(axis=1) for k in [(2013, 2024), (1992, 2011)]}
    claim('GRO-17h', 'AUDIT §5.2 (IR1)', '(v2.1) Units lit in every year of 2013–2024 and 1992–2011; of them in the smallest fifth by lit area',
          (328, 307, 54, 42), (int(_ok[(2013, 2024)].sum()), int(_ok[(1992, 2011)].sum()),
                               int((_ok[(2013, 2024)] & (_q5 == 0)).sum()), int((_ok[(1992, 2011)] & (_q5 == 0)).sum())))
    _E21 = {v: 0.1 * p21.loc[p21[v] > 0, v].median() for v in ['ntl_pw_mean', 'ntl_pc', 'ntl_mean_lit', 'lit_share']}
    claim('LOG-01h', 'CHANGELOG 2.0', '(v2.1) ε = 0.1 × median positive value: ntl_pw_mean, ntl_pc, ntl_mean_lit, lit_share',
          (0.0502, 0.00055, 0.0420, 0.00238), tuple(_E21[v] for v in ['ntl_pw_mean', 'ntl_pc', 'ntl_mean_lit', 'lit_share']), decimals=(4, 5, 4, 5))
    _pw = w21('ntl_pw_mean')
    _com = (_pw[1993] > 0) & (_pw[2011] > 0)
    _be, _ge = beta(_pw[1993][_com], _pw[2011][_com], 18, _E21['ntl_pw_mean'])
    _bp, _gp = beta(_pw[1993][_com], _pw[2011][_com], 18)
    claim('LOG-04h', 'AUDIT §5.2 (IR6)', '(v2.1) ntl_pw_mean 1993→2011, units positive in both years: units; median growth ε, pure; β ε, pure',
          (303, 0.039, 0.061, 0.001, -0.013), (int(_com.sum()), _ge, _gp, _be, _bp), decimals=(None, 3, 3, 3, 3))
    _be9, _ge9 = beta(_pw[1992], _pw[2011], 19, _E21['ntl_pw_mean'])
    _bp9, _gp9 = beta(_pw[1992], _pw[2011], 19)
    claim('LOG-05', 'AUDIT §2 (A2); CHANGELOG 2.0', '(v2.1) The v2.0 design (1992→2011, ε scale on all 343 units, pure logs on the units positive at both ends): median growth ε, pure; β ε, pure',
          (0.045, 0.077, 0.007, -0.013), (_ge9, _gp9, _be9, _bp9), decimals=3,
          note='superseded by LOG-04 (1993→2011, the same units on both scales); the anomaly notebook’s v3.0 robustness table is LOG-06')
    _lit = p21[p21.n_px_lit > 0]
    _ratio = _lit.n_px_lit_w / _lit.n_px_lit
    claim('MEAS-03', 'AUDIT §2 (A3); CHANGELOG 2.0; METHODS §3.3', '(v2.1) v1.0 Mean_NTL (ntl_sum / n_px_lit) below the v2.0 one: median shortfall %, share of lit unit-years more than 20 % low (%)',
          (4, 6), (100 * (1 - _ratio.median()), 100 * (_ratio < 0.8).mean()), decimals=0)
    claim('MEAS-04', 'AUDIT §2 (A3)', '(v2.1) Largest v2/v1 ratio of Mean_NTL ("up to ×255 in sliver cases")', 255, (1 / _ratio).max(), tol=1,
          note='tolerance 1 (printed as an integer)')
    _ls1 = p21.n_px_lit / p21.n_px_valid
    _lsc = 100 * (p21.lit_share / _ls1 - 1)[_ls1 > 0]
    claim('MEAS-05', 'CHANGELOG 2.0', '(v2.1) lit_share v2.0 vs v1.0 (n_px_lit / n_px_valid), lit unit-years, %: median, 5th, 95th percentile',
          (0.4, -17, 6), (_lsc.median(), _lsc.quantile(.05), _lsc.quantile(.95)), tol=0.5, note='tolerance 0.5 percentage points')
    claim('MEAS-06h', 'AUDIT §2 (A12); AUDIT §5.1 (V6)', '(v2.1) Mean lit share over unit-years: 1992–2011, 2012–2024, 2013–2024', (0.081, 0.096, 0.098),
          (p21[p21.era == 1].lit_share.mean(), p21[p21.era == 2].lit_share.mean(), p21[p21.year >= 2013].lit_share.mean()), decimals=3)
    _s21 = set(an21.loc[(an21.era != 'reconstructed') & (an21.context_tag == 'candidate') & (an21.corroboration >= 3), 'geo_id'])
    claim('ANOM-01h', 'CHANGELOG 2.0, 2.1', '(v2.1) Tagged anomaly flags; shortlisted units (from the table; anom_shortlist)', (4296, 99, 99),
          (len(an21), len(_s21), int(Y21[2024].anom_shortlist.sum())))
    _r12 = an21[(an21.year == 2012) & an21.anomaly_type.isin(['spike', 'dip'])]
    claim('ANOM-05h', 'AUDIT §5.2 (IR3)', '(v2.1) 2012 one-year reversals (unit × measure); of them LitShare dips', (182, 89),
          (int(len(_r12[['geo_id', 'measure']].drop_duplicates())), int(((_r12.measure == 'LitShare') & (_r12.anomaly_type == 'dip')).sum())))
    # README §13.2, the v2.0 record (its numbers describe the v2.1 files)
    _lv, _rho = {}, []
    for _y in CEN:
        _d = cb[cb.census_year == _y][['geo_id', 'pop_census']].rename(columns={'pop_census': 'pop_cen'}).merge(p21[p21.year == _y], on='geo_id')
        _lv[_y] = fit(_d.assign(lpop=np.log(_d.pop_cen)), 'lnp_ntl_sum', 'lpop')['R2']
        _d = cb[cb.census_year == _y][['geo_id', 'elec_rate']].merge(p21[p21.year == _y], on='geo_id')
        _rho.append(fit(_d, 'elec_rate', 'lnp_ntl_pw_mean')['rho'])
    claim('LEV-01h', 'README §13.2 (v2.0 record)', '(v2.1) R² of ln ntl_sum on ln census population: 1992, 2001, 2012, 2024', (0.32, 0.47, 0.59, 0.73),
          tuple(_lv[_y] for _y in CEN), decimals=2)
    claim('LEV-11h', 'README §13.2 (v2.0 record)', '(v2.1) Spearman ρ of electricity access and ln ntl_pw_mean, range over the four census years', (0.62, 0.77),
          (min(_rho), max(_rho)), decimals=2)
    _pc21 = pca.pivot(index='geo_id', columns='year', values='pop_census')
    _mx = 0.0
    for _a, _b in [(1992, 2001), (2001, 2011), (1992, 2011), (2012, 2024), (2013, 2024)]:
        for _m in ['lnp_ntl_sum', 'lnp_ntl_pw_mean']:
            _ww = w21(_m)
            _mx = max(_mx, fit(pd.DataFrame({'dl': _ww[_b] - _ww[_a], 'dp': np.log(_pc21[_b] / _pc21[_a])}), 'dl', 'dp')['R2'])
    claim('GRO-01h', 'README §13.2 (v2.0 record)', '(v2.1) Light growth vs census population growth, within-era windows: largest R² ("R² ≤ 0.04")', 0.04, _mx, tol=0.005)
    REG[-1]['verdict'] = 'PASS' if _mx <= 0.045 else 'FAIL'
    _E21 = cb.pivot(index='geo_id', columns='census_year', values='elec_rate')
    _ch = [fit(pd.DataFrame({'dl': w21(_m)[2024] - w21(_m)[2012], 'de': _E21[2024] - _E21[2012]}), 'de', 'dl')['rho'] for _m in ['lnp_ntl_pw_mean', 'lnp_lit_share']]
    claim('GRO-02h', 'README §13.2 (v2.0 record: "ρ ≈ 0.3")', '(v2.1) Spearman ρ of 2012→2024 changes in electricity access and in ln ntl_pw_mean, ln lit_share', (0.28, 0.33), tuple(_ch), decimals=2)
    _yrs = list(range(2013, 2025)); _tt = np.array(_yrs, float) - np.mean(_yrs)
    _X = _w[_yrs].dropna()
    _sd = pd.Series({_g: (_v.values - np.polyval(np.polyfit(_tt, _v.values, 1), _tt)).std(ddof=2) for _g, _v in _X.iterrows()})
    _sdq = pd.concat([_sd.rename('sd'), _q5.rename('q')], axis=1).dropna().groupby('q').sd.median()
    claim('GRO-07h', 'README §13.2 (v2.0 record)', '(v2.1) Residual SD of ln ntl_sum around the 2013–2024 trend, median: largest and smallest fifth by lit area', (0.10, 0.28),
          (_sdq[4], _sdq[0]), decimals=2)
    claim('POP-06h', 'README §13.2 (v2.0 record); AUDIT §2 (A8)', '(v2.1) WorldPop 2024 (light-grid weight) above the 2024 census, national, %', 8.4,
          100 * (Y21[2024].pop_2024.sum() / cb[cb.census_year == 2024].pop_census.sum() - 1), decimals=1)
else:
    record('H-00', 'AUDIT §1–§5; CHANGELOG 1.0–2.1', 'The v2.x audit record', '—', 'skipped: the version-2.1 files were not found (--v21, or git 009576e)')

# =================================================================================================
# K. Earth Engine probe record and external figures (not recomputable from the files)
# =================================================================================================
RECORDED = [
    ('EE-01', 'AUDIT P1', 'viirs_like_annual: 33 images 1992–2024, band b1 float32, one 15″ grid, native scale 463.83 m, time_start 1 January', 'as stated', 'EE probe P1 (tools/audit_probes/probes_bolivia343.js)'),
    ('EE-02', 'METHODS §2.1; AUDIT P2, A13', '2012 annual vs mean of monthly: mean |pixel difference| 0.0004 (Apr–Dec) vs 0.0042 (Jan–Dec)', '0.0004 / 0.0042', 'EE probe P2'),
    ('EE-03', 'METHODS §7.2; DATA_GUIDE §9.2; AUDIT P2', 'April–December mean above the full-year mean: 2011, 2013, 2020', '+5.1 % / +6.0 % / +1.1 %', 'EE probe P2'),
    ('EE-04', 'METHODS §2.1; AUDIT P2b', '1992: the monthly asset holds 9 months (April–December)', '9 months', 'EE probe P2b (probes2_bolivia343.js)'),
    ('EE-05', 'METHODS §6; DATA_GUIDE §9.7; AUDIT P3, A9', 'Σ over units vs one reduction over their union: light 1995, 2012, 2024; constant image', '+0.37 / +0.48 / +0.55 / +0.29 %', 'EE probes P3, P3b'),
    ('EE-06', 'METHODS §3.2; AUDIT P4', 'WorldPop 2024 BOL raster total (native)', '12,328,820', 'EE probe P4'),
    ('EE-07', 'AUDIT P4, A7', 'Light-grid vs native population, 40 smallest units: median, mean |Δ|, range', '−0.2 % / 1.45 % / −7.8 to +14.4 %', 'EE probe P4 (all-unit figures are POP-10)'),
    ('EE-08', 'METHODS §7.6; DATA_GUIDE §9.9; AUDIT P5, A14', 'Pixels in (0.05, 0.1] nW: 2013; 2018 and 2024', '4,912; 0 and 0', 'EE probe P5'),
    ('EE-09', 'AUDIT P5c', 'Monthly minimum positive radiance in every probed month', '0.05', 'EE probe P5c'),
    ('EE-10', 'AUDIT P6, A3', 'Colcapirhua 2024: coverage-weighted vs whole pixels', '142.96 vs 174', 'EE probe P6 (probes3_bolivia343.js)'),
    ('EE-11', 'METHODS §3.1; README §6.3', 'A 500 m metre scale instead of the pinned grid moves small units’ population', '+1 % to +19 %', 'EE TRY IT run, 2026-12-01 (README §6.3)'),
    ('EE-12', 'DATA_GUIDE §9.3; README §5.6', 'Unconstrained WorldPop weight changes big-city ntl_pw_mean', '−23 % to −64 %', 'EE TRY IT #3, re-measured on v3.0, 2026-12-02 (the v2.x run of 2026-12-01 gave the same range)'),
    ('EE-13', 'METHODS §2.1; DATA_GUIDE §5.1', 'Source-paper validation: pixel R² 0.65 (RMSE 14.27), city R² 0.96; 2012 annual R² 0.72 / 0.98; city R² vs radiance-calibrated DMSP 0.94–0.96', 'as stated', 'Cheng et al. (2026), docs/cheng2026_mvnl_essd.md'),
    ('EE-14', 'DATA_GUIDE §1; inputs/boundaries/QA_REPORT.md', 'INE\'s own classification of the 343 units: 335 municipios and 8 TIOCs (one autonomy is typed municipality in the boundary file, STR-15)', '335 / 8', 'INE 2024 list as read in the boundary QA (code/inputs/boundaries/QA_REPORT.md); INE\'s code list itself carries no type'),
    ('EE-15', 'DATA_GUIDE §11', 'Stata contiguity matrix: 1 island (Coipasa), 5.5 neighbours on average', '1 / 5.5', 'Stata 19 spmatrix, 2026-12-02'),
    ('EE-16', 'METHODS §2.4; inputs/ine/README', '35 units carry updated official names; 7 codes renumbered', '35 / 7', 'build_bolivia343_benchmarks.py name matching'),
    ('EE-18', 'AUDIT §6.4 (P11); script preset dmsp_like_econ', 'dmsp_like_econ: 34 images 1992–2025, band b1 int32, EPSG:4326 at 30″, native 927.66 m', 'as stated', 'EE probe P11 (tools/audit_probes/probes4_bolivia343.js), 2026-12-02'),
    ('EE-19', 'AUDIT §6.2.1 (amendment 1), §6.4 (P12a)', 'The 93 m sub-grid cuts the neighbour overlap of a La Paz cluster', 'about 80 %', 'EE probe P12a (probes4_bolivia343.js), 2026-12-02'),
    ('EE-17', 'AUDIT §2', 'REDATAM decoding: not-applicable count 312,749; person pointer ends at 8,274,325; 327 of 339 units reproduce INE’s online 2001 table', 'as stated', 'tools/redatam_counts.py on the INE RAR bases (inputs/ine/README)'),
]
for r in RECORDED:
    record(*r)

# =================================================================================================
# O. The v3.0 audit (AUDIT §6): findings R1-R6 and decisions PR1-PR9, recomputed from what the audit
#    examined: the version-2.1 files (--v21) and the Earth Engine diagnostic tables (inputs/ee_diagnostics/)
# =================================================================================================
if HAVE21 and HAVEDIAG:
    import glob as _glob
    import json as _json
    from statsmodels.stats.multitest import multipletests
    _ids = {'geo_id': str, 'ine_mun_id': str}
    ab = pd.read_csv(DATA / 'bolivia343_census_assets.csv', dtype=_ids, **RT)
    dgf = lambda n: pd.read_csv(DIAG / f'diag_v3_bolivia343_{n}.csv', dtype=_ids, **RT)
    d1, d2, d3, d6, d8 = dgf('D1_annual'), dgf('D2_monthly'), dgf('D3_fire'), dgf('D6_dmsplike'), dgf('D8_nonresidential')
    gaia = dgf('D6_gaia')
    d4 = pd.concat([pd.read_csv(f, dtype=_ids, **RT) for f in sorted(_glob.glob(str(DIAG / 'diag_v3_bolivia343_D4_pwnative_*.csv')))])
    W21 = lambda col, fr=p21: fr.pivot(index='geo_id', columns='year', values=col)
    u21 = p21[p21.year == 2024].set_index('geo_id')
    nm21 = u21.mun_name.to_dict()
    S21 = W21('ntl_sum')

    def _trend_ar1(y):
        """OLS slope and its SE inflated by the residual AR(1) factor sqrt((1+r)/(1-r)), r clipped to [0, 0.9]
        (the screening SE of the audit's materiality rules, AUDIT §6.5)."""
        tt = np.arange(len(y)); X = np.c_[np.ones_like(tt), tt]; b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b
        r1 = np.corrcoef(e[:-1], e[1:])[0, 1] if np.std(e) > 0 else 0; r1 = max(min(r1, .9), 0)
        return b[1], np.sqrt((e @ e / (len(y) - 2)) / ((tt - tt.mean()) ** 2).sum()) * np.sqrt((1 + r1) / (1 - r1))

    # ---- R1: four hydrocarbon-field units carry the reconstructed era's national light
    GAS = {('Yapacaní', 'Santa Cruz'), ('Entre Ríos', 'Cochabamba'), ('Colpa Bélgica', 'Santa Cruz'), ('Buena Vista', 'Santa Cruz')}
    gas = [g for g, r in u21.iterrows() if (r.mun_name, r.dept) in GAS]
    sh = S21.loc[gas].sum() / S21.sum()
    nog = S21.drop(gas).sum()
    pc24 = cb[cb.census_year == 2024].set_index('geo_id').pop_census
    D21 = W21('dl_sum', d6)
    dsh = (D21.loc[gas].sum() / D21.sum()).loc[1992:2000]
    claim('A6-01', 'AUDIT §6.3 (R1); QUALITY L13', 'v2.1: Yapacaní, Entre Ríos (Cochabamba), Colpa Bélgica, Buena Vista — share of national ntl_sum 1992, 1993, 1994 (%); national Δln 1992→1993 with and without them; their 2024 census population share (%); their share of the DMSP-like reference D, 1992–2000, min and max (%)',
          (25.9, 41.0, 44.1, 0.396, 0.167, 1.08, 0.30, 0.72),
          (100 * sh[1992], 100 * sh[1993], 100 * sh[1994], np.log(S21.sum()[1993] / S21.sum()[1992]), np.log(nog[1993] / nog[1992]),
           100 * pc24.loc[gas].sum() / pc24.sum(), 100 * dsh.min(), 100 * dsh.max()), decimals=(1, 1, 1, 3, 3, 2, 2, 2))

    # ---- R2: the January 2017 step, dimmest fifth by the 2013-2016 mean of ntl_mean_lit (pure logs, units positive both years)
    q17 = pd.qcut(W21('ntl_mean_lit').loc[:, 2013:2016].mean(axis=1), 5, labels=False)
    def _step(X, y):
        L = np.log(X.where(X > 0)); return (L[y] - L[y - 1])[q17 == 0].median()
    _oth = [2014, 2015, 2016, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
    ML21 = W21('ntl_mean_lit')
    mT = W21('s_all', d1) - W21('s_le6', d1); nT = W21('n_all', d1) - W21('n_le6', d1)
    claim('A6-02', 'AUDIT §6.3 (R2); QUALITY L25', 'Median Δln 2016→2017 in the dimmest fifth (v2.1): ntl_mean_lit, and its typical year (median of the other VIIRS years 2014–2024); ntl_sum, and its typical year; EOG annual average_masked, median_masked (D3); the mean and the total of light above 0.4 nW (D1)',
          (0.498, 0.004, 0.589, 0.081, 0.767, 0.771, -0.038, 0.712),
          (_step(ML21, 2017), float(np.median([_step(ML21, y) for y in _oth])), _step(S21, 2017), float(np.median([_step(S21, y) for y in _oth])),
           _step(W21('vnl_avg_masked', d3), 2017), _step(W21('vnl_med_masked', d3), 2017), _step(mT / nT.where(nT > 0), 2017), _step(mT, 2017)), decimals=3)

    # ---- R3: 1992 is low
    L21 = np.log(S21.where(S21 > 0))
    d9293 = L21[1993] - L21[1992]
    claim('A6-03', 'AUDIT §6.3 (R3); QUALITY L03', 'v2.1 ntl_sum: median unit Δln 1992→1993; share of units rising (%); typical reconstructed year (median over 1994–2011 of the yearly median Δln)',
          (0.206, 70, 0.038), (d9293.median(), 100 * (d9293 > 0).mean(), float(np.median([(L21[y] - L21[y - 1]).median() for y in range(1994, 2012)]))), decimals=(3, 0, 3))

    # ---- R5: unit trends 2013-2024 (iid SEs), v2.1
    Y13 = np.log(S21.loc[:, 2013:2024].where(lambda x: x > 0))
    ok13 = Y13.notna().all(axis=1)
    tt = np.arange(12); sig = posi = 0
    for g in Y13.index[ok13]:
        yv = Y13.loc[g].values; bb = np.polyfit(tt, yv, 1); ee_ = yv - np.polyval(bb, tt)
        se = np.sqrt(ee_ @ ee_ / 10 / ((tt - tt.mean()) ** 2).sum()); sig += abs(bb[0] / se) > 2; posi += bb[0] > 0
    gid = {v: k for k, v in nm21.items()}
    lpz, scr = ML21.loc[gid['Nuestra Señora de La Paz']], ML21.loc[gid['Sucre']]
    claim('A6-04', 'AUDIT §6.3 (R5); QUALITY L26', 'v2.1 2013–2024 trends of ln ntl_sum, units lit every year: units; share with |t| > 2 under iid SEs (%); share positive (%); ntl_mean_lit 2013 → 2024: La Paz, Sucre',
          (328, 93.6, 96.6, 12.73, 13.21, 6.64, 5.23), (int(ok13.sum()), 100 * sig / ok13.sum(), 100 * posi / ok13.sum(), lpz[2013], lpz[2024], scr[2013], scr[2024]),
          decimals=(None, 1, 1, 2, 2, 2, 2))

    # ---- R6, PR3, PR4: the weights (D4)
    d4 = d4.assign(pw24n=d4.pw24 / d4.w24, pw20n=d4.pw20 / d4.w20, pw15n=d4.pw15 / d4.w15, pwghs=d4.pwghs / d4.wghs,
                   pwtv=np.where(d4.year >= 2015, d4.pwtv / d4.wtv, np.nan), pwl=d4.pwlight24 / d4.wlight24)
    z13, z24 = d4[d4.year == 2013], d4[d4.year == 2024]
    claim('A6-05', 'AUDIT §6.3 (R6); QUALITY L06', 'Fixed-weight ntl_pw_mean on native grids, GHS-POP 2020 vs WorldPop R2025A 2024: median ln(GHS / WorldPop), 2013 and 2024; Spearman ρ across units, 2013 and 2024',
          (0.336, 0.338, 0.989, 0.984),
          (np.nanmedian(np.log(z13.pwghs / z13.pw24n)), np.nanmedian(np.log(z24.pwghs / z24.pw24n)),
           stats.spearmanr(z13.pw24n, z13.pwghs, nan_policy='omit').correlation, stats.spearmanr(z24.pw24n, z24.pwghs, nan_policy='omit').correlation), decimals=3)
    rnl = (d4.pw24n / d4.pwl - 1).replace([np.inf, -np.inf], np.nan)
    claim('A6-06', 'AUDIT §6.5 (PR3)', 'ntl_pw_mean, native 93 m grid vs light grid (2024 weight, all unit-years), change (%): 1st, 5th, 50th, 95th, 99th percentile; units moved by more than 5 % in some year',
          (-62.7, -11.6, -0.05, 7.3, 37.2, 183), tuple(100 * rnl.quantile([.01, .05, .5, .95, .99]).values) + (int(d4.loc[rnl.abs() > 0.05, 'geo_id'].nunique()),),
          decimals=(1, 1, 2, 1, 1, None))
    V13 = d4[d4.year >= 2013]
    def _moved(alt):
        A = V13.pivot(index='geo_id', columns='year', values='pw24n'); B = V13.pivot(index='geo_id', columns='year', values=alt)
        okk = (A > 0).all(axis=1) & (B > 0).all(axis=1); mv, dd = 0, []
        for g in A.index[okk]:
            b0, se0 = _trend_ar1(np.log(A.loc[g].values)); b1, _ = _trend_ar1(np.log(B.loc[g].values)); mv += abs(b1 - b0) > se0; dd.append(abs(b1 - b0) / se0)
        return int(mv), int(okk.sum()), float(np.median(dd))
    m20, m15 = _moved('pw20n'), _moved('pw15n')
    tv = d4[(d4.year >= 2015) & (d4.year <= 2023)]                   # 2024 is equal by construction
    claim('A6-07', 'AUDIT §6.5 (PR4); QUALITY L04; DECISIONS D35', '2013–2024 trends of ln ntl_pw_mean under a fixed 2020 / 2015 weight instead of 2024: units moved by more than one SE (of 328); median |Δ trend| / SE; time-varying vs fixed weight 2015–2023 (2024 is equal by construction), change (%): 5th, 50th, 95th percentile',
          (0, 0, 328, 0.006, 0.010, -3.1, -0.48, 0.29),
          (m20[0], m15[0], m20[1], m20[2], m15[2]) + tuple(100 * (tv.pwtv / tv.pw24n - 1).quantile([.05, .5, .95]).values), decimals=(None, None, None, 3, 3, 1, 2, 2))

    # ---- PR1: the lit threshold (D1) and the Holm test of light below it
    TH = [0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1.0]
    dep1 = d1.assign(dept=d1.ine_mun_id.str[:2]).groupby(['dept', 'year'])[[f'n_le{k}' for k in range(10)] + ['n_all']].sum()
    cum1 = dep1[[f'n_le{k}' for k in range(10)]].div(dep1.n_all, axis=0); cum1.columns = TH
    p1b = cum1.apply(lambda rr: next((th for th in TH if rr[th] >= 0.01), np.inf), axis=1).unstack('dept').loc[2012:2024]
    nat1 = d1.groupby('year')[['s_le6', 's_all', 'n_le6', 'n_all']].sum()
    claim('A6-08', 'AUDIT §6.5 (PR1); DECISIONS D29; QUALITY L12', 'Lit threshold: largest department-year 1st-percentile bin of positive light, VIIRS years (nW); first year it is reached; national share of light at or below 0.4 nW, 2016 and 2024 (%); of lit pixel-equivalents, 2016 and 2024 (%)',
          (0.4, 2022, 2.79, 1.99, 50.8, 17.7),
          (float(p1b.max().max()), int(p1b.max(axis=1).ge(0.4).idxmax()), 100 * nat1.s_le6[2016] / nat1.s_all[2016], 100 * nat1.s_le6[2024] / nat1.s_all[2024],
           100 * nat1.n_le6[2016] / nat1.n_all[2016], 100 * nat1.n_le6[2024] / nat1.n_all[2024]), decimals=(1, None, 2, 2, 1, 1))
    x1 = d1.assign(above=d1.s_all - d1.s_le6, below=d1.s_le6, prov=d1.ine_mun_id.str[:4])
    hr = []
    for cy, ly, era in [(1992, 1993, 'rec'), (2001, 2001, 'rec'), (2012, 2013, 'viirs'), (2024, 2024, 'viirs')]:
        m = x1[x1.year == ly][['ine_mun_id', 'above', 'below', 'prov']].merge(cb[cb.census_year == cy][['ine_mun_id', 'elec_rate', 'pop_census']], on='ine_mun_id')
        if cy != 1992:
            m = m.merge(ab[ab.census_year == cy][['ine_mun_id', 'asset_index']], on='ine_mun_id', how='left')
        m = m.assign(la=np.log1p(m.above), lb=np.log1p(m.below), lpop=np.log(m.pop_census))
        for yv in ['elec_rate', 'lpop'] + (['asset_index'] if cy != 1992 else []):
            f = smf.ols(f'{yv} ~ la + lb', m).fit(cov_type='cluster', cov_kwds={'groups': m.prov})
            hr.append(dict(cy=cy, era=era, y=yv, p=f.pvalues['lb']))
    hr = pd.DataFrame(hr)
    for e, g in hr.groupby('era'):
        hr.loc[g.index, 'ph'] = multipletests(g.p, method='holm')[1]
    ph = lambda e, yv, c: hr.loc[(hr.era == e) & (hr.y == yv) & (hr.cy == c), 'ph'].iloc[0]
    claim('A6-09', 'AUDIT §6.5 (PR1); DECISIONS D30', 'Light below 0.4 nW, given light above it (province-clustered OLS, Holm within era): Holm p for ln census population 1992 and 2001 (reconstruction); electricity 2012 census (light 2013); electricity 2024, asset index 2012 and 2024 all below 0.001 (VIIRS)',
          (0.046, 0.046, 0.029, True), (ph('rec', 'lpop', 1992), ph('rec', 'lpop', 2001), ph('viirs', 'elec_rate', 2012),
                                        bool(max(ph('viirs', 'elec_rate', 2024), ph('viirs', 'asset_index', 2012), ph('viirs', 'asset_index', 2024)) < 0.001)),
          decimals=(3, 3, 3, None))

    # ---- P2c and B0 (D2)
    dn = d2.merge(d1[['geo_id', 'year', 's_all', 's_le6']], on=['geo_id', 'year'])
    nt2 = dn.groupby('year')[['s_all', 's_mmeannz', 'zero_persist', 'n_persist']].sum()
    zp = nt2.zero_persist / nt2.n_persist
    claim('A6-10', 'AUDIT §6.4 (P2c)', 'Zero months: national mean over non-zero months / annual total, 2013–2024, max; zero months per persistently lit pixel and year: 2013–2016 min, max; 2017–2023 min, max; 2024',
          (1.004, 0.96, 1.12, 0.08, 0.15, 0.36), ((nt2.s_mmeannz / nt2.s_all).loc[2013:2024].max(), zp.loc[2013:2016].min(), zp.loc[2013:2016].max(),
                                                  zp.loc[2017:2023].min(), zp.loc[2017:2023].max(), zp[2024]), decimals=(3, 2, 2, 2, 2, 2))
    q11 = pd.qcut(p21[p21.year == 2011].set_index('geo_id').ntl_pw_mean.rank(method='first'), 5, labels=[1, 2, 3, 4, 5])
    def _ser(a, b):
        return dn.assign(v=np.where(dn.year <= 2011, dn[a], dn[b])).pivot(index='geo_id', columns='year', values='v')
    def _grad(X):
        Lx = np.log(X.where(X > 0)); seam = (Lx[2013] - Lx[2011]).groupby(q11).median()
        typ = pd.concat([Lx[y] - Lx[y - 1] for y in list(range(1994, 2012)) + list(range(2014, 2025))], axis=1).median(axis=1).groupby(q11).median()
        gg = seam - 2 * typ; return gg.loc[1] - gg.loc[4]
    claim('A6-11', 'AUDIT §6.5 (B0)', 'Seam gradient of total light (2011→2013 Δln minus twice the typical change, dimmest minus 4th fifth of 2011 ntl_pw_mean): annual composites; B0a (VIIRS years as the median of months); B0b (median of months in both eras); light above 0.4 nW in both eras',
          (1.50, 1.47, 1.28, 0.69), (_grad(_ser('s_all', 's_all')), _grad(_ser('s_all', 's_mmed')), _grad(_ser('s_mmed', 's_mmed')),
                                     _grad(_ser('s_all', 's_all') - dn.pivot(index='geo_id', columns='year', values='s_le6'))), decimals=2)

    # ---- PR2: fire (D3)
    f3 = d3.merge(d1[['geo_id', 'year', 's_all']], on=['geo_id', 'year'])
    f3['fx'] = f3.s_excess / f3.s_all.where(f3.s_all > 0)
    natf = f3.groupby('year').s_excess.sum() / f3.groupby('year').s_all.sum()
    w3 = f3[f3.year >= 2013].pivot(index='geo_id', columns='year', values='s_all'); wm3 = f3[f3.year >= 2013].pivot(index='geo_id', columns='year', values='s_m3')
    ok3 = (w3 > 0).all(axis=1) & (wm3 > 0).all(axis=1)
    mv3 = sum(abs(_trend_ar1(np.log(wm3.loc[g].values))[0] - _trend_ar1(np.log(w3.loc[g].values))[0]) > _trend_ar1(np.log(w3.loc[g].values))[1] for g in w3.index[ok3])
    f3['dept'] = f3.ine_mun_id.str[:2]
    shr = f3.groupby(['year', 'dept']).s_all.sum() / f3.groupby('year').s_all.sum(); shm = f3.groupby(['year', 'dept']).s_m3.sum() / f3.groupby('year').s_m3.sum()
    imx = f3.fx.idxmax()
    claim('A6-12', 'AUDIT §6.5 (PR2); DECISIONS D31; QUALITY L13', 'Night-fire excess (M3, D3), 2012–2024: national share of light, min and max (%); unit-years above 10 %; largest unit-year share (%); smallest yearly Spearman ρ, raw vs corrected; 2013–2024 trends moved by more than one SE (of 328); largest change of a department share (points)',
          (0.15, 0.67, 49, 91.7, 0.996, 1, 328, 0.38),
          (100 * natf.min(), 100 * natf.max(), int((f3.fx > 0.10).sum()), 100 * f3.fx.max(),
           min(stats.spearmanr(f3[f3.year == y].s_all, f3[f3.year == y].s_m3).correlation for y in range(2012, 2025)), int(mv3), int(ok3.sum()),
           100 * (shm - shr).abs().max()), decimals=(2, 2, None, 1, 3, None, None, 2),
          note=f'largest: {nm21[f3.loc[imx, "geo_id"]]} {int(f3.loc[imx, "year"])}')
    vv = f3[f3.year >= 2013].groupby('year')[['vnl_avg', 'vnl_avg_masked', 's_all']].sum()
    claim('A6-13', 'AUDIT §6.4 (D3)', 'EOG VNL annual vs the panel\'s annual total, national: "average" / panel, 2017–2024 min, max; "average_masked" / panel, 2013–2024 min, max',
          (2.76, 5.03, 1.01, 1.07), ((vv.vnl_avg / vv.s_all).loc[2017:].min(), (vv.vnl_avg / vv.s_all).loc[2017:].max(),
                                     (vv.vnl_avg_masked / vv.s_all).min(), (vv.vnl_avg_masked / vv.s_all).max()), decimals=2)

    # ---- PR7: the reconstruction against the DMSP-like reference D (D6) and GAIA
    rows7 = []
    for cy, ly in [(1992, 1993), (2001, 2001)]:
        c = cb[cb.census_year == cy].set_index('geo_id')
        mm = pd.DataFrame({'pop': np.log(c.pop_census), 'elec': c.elec_rate, 'cheng': np.log1p(S21[ly]), 'dmsp': np.log1p(D21[ly])})
        rows7 += [stats.spearmanr(mm['pop'], mm.cheng).correlation, stats.spearmanr(mm['pop'], mm.dmsp).correlation,
                  stats.spearmanr(mm.elec, mm.cheng).correlation, stats.spearmanr(mm.elec, mm.dmsp).correlation,
                  smf.ols('elec ~ cheng + dmsp', mm).fit(cov_type='HC1').pvalues.cheng]
    claim('A6-14', 'AUDIT §6.5 (PR7); QUALITY L02', 'Census 1992 (light 1993) and 2001: Spearman ρ of ln population with the reconstruction, with D; of electricity access with the reconstruction, with D; p of the reconstruction given D for electricity (HC1)',
          (0.599, 0.508, 0.599, 0.678, 0.76, 0.677, 0.635, 0.645, 0.694, 0.063), tuple(rows7), decimals=(3, 3, 3, 3, 2, 3, 3, 3, 3, 3))
    _imp = lambda h, y: sum(v for k, v in (_json.loads(h) if isinstance(h, str) and h.strip() else {}).items() if int(k) >= 2019 - y)
    g6 = gaia.set_index('geo_id')
    lc = pd.DataFrame({'dc': np.log(S21[2011] / S21[1993]), 'dd': np.log(D21[2011] / D21[1993]),
                       'dg': np.log(g6.gaia_hist.apply(lambda h: _imp(h, 2011)) / g6.gaia_hist.apply(lambda h: _imp(h, 1993)))}).replace([np.inf, -np.inf], np.nan).dropna()
    f2_ = smf.ols('dc ~ dd + dg', lc).fit(cov_type='HC1')
    claim('A6-15', 'AUDIT §6.5 (PR7)', 'Reconstruction Δln 1993→2011 on D\'s Δln, then also on GAIA impervious Δln: units; R² without, with GAIA; p of GAIA (HC1)',
          (105, 0.245, 0.250, 0.53), (len(lc), smf.ols('dc ~ dd', lc).fit().rsquared, f2_.rsquared, f2_.pvalues.dg), decimals=(None, 3, 3, 2))

    # ---- PR9: non-residential light (D8)
    n8 = d8.groupby('year')[['s_all', 's_nores_ghs', 's_nores_wp24']].sum()
    shg = n8.s_nores_ghs / n8.s_all
    d8x = d8.assign(dept=d8.ine_mun_id.str[:2], s_res=d8.s_all - d8.s_nores_ghs)
    dep8 = d8x.groupby(['year', 'dept'])[['s_all', 's_res']].sum(); sh8 = dep8.div(dep8.groupby('year').sum(), level='year')
    dsh8 = sh8.s_res - sh8.s_all
    wmx = dsh8.abs().idxmax()
    claim('A6-16', 'AUDIT §6.5 (PR9); DECISIONS D39; QUALITY L13; inputs: nonres_share', 'Light on pixels with no GHS-POP residents, national share (%): max and its year, 2012, 2024; years above 10 %; under the WorldPop 2024 weight instead, 2024 (%); largest move of a department share (points), its year, department; years with a move above 1 point',
          (37.8, 1994, 7.0, 14.3, 25, 8.4, 6.0, 1993, 'Santa Cruz', 29),
          (100 * shg.max(), int(shg.idxmax()), 100 * shg[2012], 100 * shg[2024], int((shg > 0.10).sum()), 100 * (n8.s_nores_wp24 / n8.s_all)[2024],
           100 * abs(dsh8[wmx]), int(wmx[0]), {'07': 'Santa Cruz'}.get(wmx[1], wmx[1]), int((dsh8.abs().groupby('year').max() > 0.01).sum())),
          decimals=(1, None, 1, 1, None, 1, 1, None, None, None))
    # ---- PR5 on the delivered panel: 2024 Sum_NTL on the 93 m sub-grid (v3.0) vs the light grid (v2.1)
    if 'SumLit_NTL' in ee.columns:
        s30 = ee[ee.year == 2024].set_index('geo_id').Sum_NTL
        s21b = ee21[ee21.year == 2024].set_index('geo_id').Sum_NTL
        r5 = (s30 / s21b.where(s21b > 0) - 1).dropna()
        nm5 = ee[ee.year == 2024].set_index('geo_id').name
        claim('A6-17', 'AUDIT §6.4 (P12b), §6.5 (PR5), §6.6; DECISIONS D36', 'PR5 on the delivered panel, 2024 Sum_NTL, 93 m sub-grid (v3.0) vs light grid (v2.1): units lit in 2024; of them, units moved by more than 1 %; largest fall, largest rise (%); national total (%)',
              (339, 56, -9.4, 5.0, 0.00), (len(r5), int((r5.abs() > 0.01).sum()), 100 * r5.min(), 100 * r5.max(), 100 * (s30.sum() / s21b.sum() - 1)),
              decimals=(None, None, 1, 1, 2), note=f'largest fall {nm5[r5.idxmin()]}, largest rise {nm5[r5.idxmax()]}')
    # ---- the v2.1 -> v3.0 regression gate (AUDIT §6.6; CHANGELOG 3.0)
    if 'SumLit_NTL' in ee.columns:
        a21 = ee21.set_index(['geo_id', 'year']).sort_index(); a30 = ee.set_index(['geo_id', 'year']).sort_index()
        same_txt = all((a21[c].fillna('') == a30[c].fillna('')).all() for c in ['ine_mun_id', 'name', 'name_ascii', 'dept', 'date'])
        same_num = all(((a21[c] == a30[c]) | (a21[c].isna() & a30[c].isna())).all() for c in ['N_Valid', 'Area_km2', 'AreaEA_km2'])
        pwo = float((a21.PWObsShare - a30.PWObsShare).abs().max())
        claim('CHG-01', 'AUDIT §6.6; CHANGELOG 3.0; METHODS §6; QUALITY §2.3; DATA_GUIDE §6.1', 'Same 11,319 keys; identity columns identical to v2.1; N_Valid and both areas bit-identical; PWObsShare within 4.4e-16 (its last binary digit); unit_type changed only for 040903',
              (True, True, True, True, '040903'), (bool(a21.index.equals(a30.index)), bool(same_txt), bool(same_num), bool(pwo <= 4.5e-16),
                                             ', '.join(sorted(set(a30.loc[a21.unit_type != a30.unit_type, 'ine_mun_id'])))))
        def _rq(c):
            x, y = a21[c], a30[c]; ok = x.notna() & y.notna() & (x != 0)
            r = y[ok] / x[ok] - 1
            return 100 * r.quantile(.01), 100 * r.quantile(.99), int(((x > 0) & (y == 0)).sum()), int(((x == 0) & (y > 0)).sum())
        q_s, q_pw, q_pop = _rq('Sum_NTL'), _rq('PWMean_NTL'), _rq('Population')
        claim('CHG-02', 'AUDIT §6.6; CHANGELOG 3.0', 'Sum_NTL v3.0 vs v2.1, unit-years: change at the 1st and 99th percentile (%); positive → zero; zero → positive',
              (-5.3, 9.3, 1, 2), q_s, decimals=(1, 1, None, None))
        claim('CHG-03', 'AUDIT §6.6; CHANGELOG 3.0', 'PWMean_NTL v3.0 vs v2.1: change at the 1st and 99th percentile (%); unit-years positive in v2.1 and zero in v3.0',
              (-62.7, 37.2, 43), q_pw[:3], decimals=(1, 1, None))
        claim('CHG-04', 'AUDIT §6.6; CHANGELOG 3.0', 'Population v3.0 vs v2.1: unit change at the 1st and 99th percentile (%); national total v2.1, v3.0',
              (-2.0, 5.4, 12318542.30, 12326588.92),
              (q_pop[0], q_pop[1], a21.xs(2024, level='year').Population.sum(), a30.xs(2024, level='year').Population.sum()), decimals=(1, 1, 2, 2))
        litw = a21.N_Lit > 0
        claim('CHG-05', 'AUDIT §6.6; CHANGELOG 3.0', 'The lit threshold: blank Mean_NTL v2.1, v3.0; unit-years lit at > 0 but not above 0.4 nW; median change of Mean_NTL where both exist (%)',
              (389, 2394, 2005, 140.9),
              (int(a21.Mean_NTL.isna().sum()), int(a30.Mean_NTL.isna().sum()), int((litw & (a30.N_Lit == 0)).sum()),
               100 * float((a30.Mean_NTL / a21.Mean_NTL - 1).median())), decimals=(None, None, None, 1))
        ex = a30.N_LitW - a30.N_Lit
        sl = a30[(a30.N_Lit == 0) & (a30.N_LitW > 0)]
        claim('CHG-06', 'AUDIT §6.6; DATA_GUIDE §7', 'Sub-grid edge cases: unit-years with N_LitW above N_Lit, and the largest excess; unit-years with N_Lit = 0 but a lit sliver on the sub-grid (its N_LitW)',
              (22, 0.080, 1, 0.0055), (int((ex > 0).sum()), float(ex.max()), len(sl), float(sl.N_LitW.max()) if len(sl) else float('nan')),
              decimals=(None, 3, None, 4), note='the sliver: ' + ', '.join(f'{n} {y}' for (g, y), n in sl['name'].items()))
        _rv = 100 * (a30.N_ValidW / a21.N_ValidW - 1)
        claim('CHG-08', 'AUDIT §6.6', 'N_ValidW v3.0 vs v2.1, %: smallest and largest change', (-0.03, 0.14), (_rv.min(), _rv.max()), decimals=2)
        claim('CHG-07', 'AUDIT §6.6; CHANGELOG 3.0', 'Unit-years with ntl_sum = 0, v2.1 and v3.0',
              (389, 388), (int((a21.Sum_NTL == 0).sum()), int((a30.Sum_NTL == 0).sum())))
    # ---- the diagnostics sit on the panel's own chain (AUDIT §6.4)
    k1 = d1.merge(p21[['geo_id', 'year', 'ntl_sum', 'n_px_lit_w', 'ntl_pw_mean']], on=['geo_id', 'year'])
    k4 = d4.merge(p21[['geo_id', 'year', 'ntl_pw_mean']], on=['geo_id', 'year'])
    claim('A6-18', 'AUDIT §6.4', 'Regression checks: D1 total vs v2.1 ntl_sum (max relative difference below 1e-15); D1 lit pixel-equivalents vs v2.1 n_px_lit_w (max difference below 1e-11); D4 light-grid chain vs v2.1 ntl_pw_mean (below 1e-13)',
          (True, True, True), (bool(((k1.s_all - k1.ntl_sum).abs() / k1.ntl_sum.where(k1.ntl_sum > 0)).max() < 1e-15),
                               bool((k1.n_all - k1.n_px_lit_w).abs().max() < 1e-11), bool((k4.pwl - k4.ntl_pw_mean).abs().max() < 1e-13)))
else:
    record('A6-00', 'AUDIT §6', 'The v3.0 audit claims (A6-01 to A6-18)', 'not recomputed',
           f'needs the v2.1 files ({V21}) and the diagnostic tables ({DIAG})')

# =================================================================================================
# Q. The seam-bridge tests (AUDIT §6.5, PR6; DECISIONS D37), from the shipped test report
# =================================================================================================
_bj = DATA / 'bolivia343_seam_bridge_tests.json'
if _bj.exists():
    bt = json.loads(_bj.read_text())
    cd_ = bt['candidates']
    claim('BRG-01', 'AUDIT §6.5 (PR6); DECISIONS D37; METHODS §3.6', 'Seam bridge: candidates passing all three tests (of BR1, BR2, BR3); bridgeable units (D > 0 at both anchors); selection and held-out halves',
          (0, 197, 169, 174), (sum(bool(v['passed']) for v in cd_.values()), bt['bridgeable_units'], bt['halves']['select'], bt['halves']['holdout']),
          note='BRG-01 to BRG-05 read the test report; they are reproduced, not just transcribed, because the clean-room rebuild (REPLICATION R2) re-runs tools/build_seam_bridge.py and compares the report byte for byte')
    t1 = bt['T1']
    claim('BRG-02', 'AUDIT §6.5 (PR6); METHODS §3.6', 'T1, the mapping fitted on the selection half in 2013: R², units; on the held-out half in 2012: R², slope of observed on predicted; passed',
          (0.787, 105, 0.791, 0.94, True), (t1['r2_2013_select'], t1['n_2013'], t1['r2_2012_holdout'], t1['slope_2012_holdout'], bool(t1['passed'])),
          decimals=(3, None, 3, 2, None))
    ci = tuple(x for k in ['BR1', 'BR2', 'BR3'] for b in ['d_elec', 'd_asset'] for x in cd_[k]['T2'][b]['diff_ci'])
    claim('BRG-03', 'AUDIT §6.5 (PR6); METHODS §3.6', 'T2, paired-bootstrap 95 % CI of the gain in partial r (bridged − raw), electricity then assets: BR1, BR2, BR3; every candidate fails',
          (-0.18, 0.14, -0.16, 0.12, -0.03, 0.04, -0.0002, 0.067, -0.09, 0.14, -0.14, 0.09, False),
          ci + (any(cd_[k]['T2']['passed'] for k in cd_),), decimals=(2, 2, 2, 2, 2, 2, 4, 3, 2, 2, 2, 2, None))
    claim('BRG-04', 'AUDIT §6.5 (PR6); METHODS §3.6', 'T3, the placebo at 2002: shift of the dimmest-to-fourth-quintile gradient for BR1 and BR3 (bar 0.10); BR2 not computable',
          (0.096, 0.096, True), (cd_['BR1']['T3']['shift'], cd_['BR3']['T3']['shift'], cd_['BR2']['T3']['shift'] is None), decimals=(3, 3, None))
    claim('BRG-05', 'AUDIT §6.5 (PR6); QUALITY L01; METHODS §3.6', 'No bridge reaches the dimmest fifth of units by 2011 brightness: bridgeable units in that quintile for BR1, BR2, BR3',
          (0, 0, 0), tuple(cd_[k]['units_by_q11']['1'] for k in ['BR1', 'BR2', 'BR3']))

# =================================================================================================
# V. The validation notebook's narrative (v3.0): every number in it, recomputed with this script's own
#    code from the data files and the Earth Engine diagnostics (the notebook's code is not reused)
# =================================================================================================
_abp, _atp = DATA / 'bolivia343_census_assets.csv', DATA / 'bolivia343_sdsn_atlas_benchmarks.csv'
SEED_V = 20261202                                                   # the validation notebook's seed
if _abp.exists() and _atp.exists() and HAVEDIAG:
    import glob as _glob
    abv = pd.read_csv(_abp, dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
    atv = pd.read_csv(_atp, dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
    U = p.drop_duplicates('geo_id').set_index('geo_id').sort_index()
    PROV = U.ine_mun_id.str[:4]                                     # INE province = the first four digits
    LAREA = np.log(U.area_ea_km2)
    Wd = lambda c: p.pivot(index='geo_id', columns='year', values=c).reindex(U.index)
    CB = {y: cb[cb.census_year == y].set_index('geo_id').reindex(U.index) for y in CEN}
    AB = {y: abv[abv.census_year == y].set_index('geo_id').reindex(U.index) for y in (2001, 2012, 2024)}
    ATW = atv.pivot_table(index='geo_id', columns=['indicator', 'atlas_year'], values='value').reindex(U.index)
    LSA, PWM, SUM = Wd('ntl_sum_area'), Wd('ntl_pw_mean'), Wd('ntl_sum')
    POPC = Wd('pop_census')
    pos = lambda s: s.where(s > 0)

    def ols_cl(y, x):
        d = pd.concat([y.rename('y'), x.rename('x')], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
        r = smf.ols('y ~ x', d).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(PROV.reindex(d.index))[0]})
        return dict(b=r.params['x'], se=r.bse['x'], p=r.pvalues['x'], R2=r.rsquared, n=int(r.nobs),
                    rho=stats.spearmanr(d.x, d.y)[0], d=d, e=r.resid.values)

    def pcorr(df, y, x, ctrl):
        d = df[[y, x] + ctrl].replace([np.inf, -np.inf], np.nan).dropna()
        rhs = ' + '.join(ctrl)
        ry, rx = smf.ols(f'{y} ~ {rhs}', d).fit().resid, smf.ols(f'{x} ~ {rhs}', d).fit().resid
        r, n = float(np.corrcoef(ry, rx)[0, 1]), len(d)
        # Inference (v3.0 cold read, CR2): the slope of the standardised residuals, which equals r, with
        # province-clustered standard errors (normal approximation); p and the 95 % CI come from it.
        z = pd.DataFrame({'zy': (ry - ry.mean()) / ry.std(ddof=0), 'zx': (rx - rx.mean()) / rx.std(ddof=0)})
        f = smf.ols('zy ~ zx', z).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(PROV.reindex(d.index))[0]})
        lo, hi = f.conf_int().loc['zx']
        return dict(r=r, lo=max(float(lo), -1.0), hi=min(float(hi), 1.0), p=float(f.pvalues['zx']), n=n)

    def holm_adj(ps):
        ps = np.asarray(ps, float); m = len(ps); adj = np.empty(m); run = 0.0
        for i, j in enumerate(np.argsort(ps, kind='stable')):
            run = max(run, min(1.0, (m - i) * ps[j])); adj[j] = run
        return adj

    # ---- A1: levels against census population (province-clustered SEs)
    A1 = {k: ols_cl(np.log(pos(LSA[ly])), np.log(CB[cy].pop_census))
          for k, (cy, ly) in enumerate([(1992, 1993), (1992, 1992), (2001, 2001), (2012, 2013), (2012, 2012), (2024, 2024)])}
    claim('VAL-01', 'validation §A (A1)', 'ln ntl_sum_area on ln census population: elasticity, province-clustered SE, R², Spearman, units — census/light 1992/1993, 1992/1992, 2001/2001, 2012/2013, 2012/2012, 2024/2024',
          (1.17, 0.10, 0.36, 0.56, 328, 1.10, 0.12, 0.32, 0.55, 324, 1.39, 0.07, 0.47, 0.64, 326,
           1.38, 0.06, 0.60, 0.72, 329, 1.44, 0.08, 0.58, 0.71, 328, 1.23, 0.04, 0.73, 0.79, 339),
          tuple(v for k in range(6) for v in (A1[k]['b'], A1[k]['se'], A1[k]['R2'], A1[k]['rho'], A1[k]['n'])),
          decimals=(2, 2, 2, 2, None) * 6)
    try:
        import geopandas as gpd
        _g = gpd.read_file(DATA / 'ntl_popw_bolivia343_annual_boundaries.geojson', engine='pyogrio').set_index('geo_id').reindex(U.index)
        _c = _g.to_crs('ESRI:102033').geometry.centroid
        _xy = np.c_[_c.x.values, _c.y.values] / 1000.0
        DK = np.sqrt(((_xy[:, None, :] - _xy[None, :, :]) ** 2).sum(-1))
        rat = []
        for k in range(6):
            d, e = A1[k]['d'], A1[k]['e']
            ix = U.index.get_indexer(d.index)
            X = np.c_[np.ones(len(d)), d.x.values]; bread = np.linalg.inv(X.T @ X); Xe = X * e[:, None]
            for cut in (50, 100, 200):
                K = np.clip(1 - DK[np.ix_(ix, ix)] / cut, 0, None)
                rat.append(math.sqrt((bread @ (Xe.T @ K @ Xe) @ bread)[1, 1]) / A1[k]['se'])
        claim('VAL-02', 'validation §A (A1)', 'Conley SEs (Bartlett, 50/100/200 km, ESRI:102033 centroids) over the province-clustered SE, the six A1 regressions: min, max',
              (0.89, 1.25), (min(rat), max(rat)), decimals=2)
        try:
            import libpysal
            Wq = libpysal.weights.Queen.from_dataframe(_g.reset_index(), use_index=False)
            NB = {i: set(Wq.neighbors[i]) for i in range(len(U))}
            mi, mp = [], []
            for k in (0, 2, 3, 5):                                  # census/light 1992/1993, 2001, 2012/2013, 2024
                ix = list(U.index.get_indexer(A1[k]['d'].index)); pos_ = {u: j for j, u in enumerate(ix)}
                M = np.zeros((len(ix), len(ix)))
                for u in ix:
                    for v in NB[u]:
                        if v in pos_:
                            M[pos_[u], pos_[v]] = 1.0
                rs = M.sum(1); M = M / np.where(rs > 0, rs, 1)[:, None]
                zz = A1[k]['e'] - A1[k]['e'].mean()
                I0 = len(zz) / M.sum() * (zz @ M @ zz) / (zz @ zz)
                rng_ = np.random.default_rng(SEED_V)
                Ip = np.array([(lambda q: len(q) / M.sum() * (q @ M @ q) / (q @ q))(rng_.permutation(zz)) for _ in range(999)])
                mi.append(I0); mp.append((1 + (Ip >= I0).sum()) / 1000)
            claim('VAL-03', 'validation §A (A1, A4)', "Moran's I of the A1 residuals (queen contiguity, row-standardised; 1993, 2001, 2013, 2024): min, max; largest permutation p (999 permutations)",
                  (0.26, 0.45, 0.001), (min(mi), max(mi), max(mp)), decimals=(2, 2, 3),
                  note="this script's own permutation draws; the notebook uses esda's")
        except ImportError:
            record('VAL-03', 'validation §A (A4)', "Moran's I of the A1 residuals: 0.26–0.45, p 0.001", '0.26 / 0.45 / 0.001', 'skipped: libpysal not installed')
    except ImportError:
        record('VAL-02', 'validation §A (A1)', 'Conley SE / province SE: 0.89–1.25', '0.89 / 1.25', 'skipped: geopandas not installed')

    # ---- A2: development net of size (partial correlations; Holm over the 34 tests of the table)
    tA2 = []
    for cy, ly in [(2001, 2001), (2012, 2013), (2024, 2024)]:
        base = pd.DataFrame({'lpop': np.log(CB[cy].pop_census), 'larea': LAREA, 'lpc': np.log(LSA[ly] / CB[cy].pop_census),
                             'lpw': np.log(pos(PWM[ly])), 'elec': CB[cy].elec_rate, 'asset': AB[cy].asset_index,
                             'asset_ne': AB[cy].asset_index_noelec})
        tA2 += [(b, cy, x, pcorr(base, b, x, ['lpop', 'larea'])) for b in ['elec', 'asset', 'asset_ne'] for x in ['lpc', 'lpw']]
    for slot, ly in [(2012, 2013), (2024, 2024)]:
        base = pd.DataFrame({'lpop': np.log(CB[slot].pop_census), 'larea': LAREA, 'lpc': np.log(LSA[ly] / CB[slot].pop_census),
                             'lpw': np.log(pos(PWM[ly]))})
        for ind in ['sdg1_2_mpi', 'sdg1_4_nbi', 'sdg4_6_alf', 'sdg9_8_drb']:
            base[ind] = ATW[(ind, slot)]
            tA2 += [(ind, slot, x, pcorr(base, ind, x, ['lpop', 'larea'])) for x in ['lpc', 'lpw']]
    hA2 = holm_adj([t[3]['p'] for t in tA2])
    rr = lambda b: (min(t[3]['r'] for t in tA2 if t[0] == b), max(t[3]['r'] for t in tA2 if t[0] == b))
    core = [i for i, t in enumerate(tA2) if t[0] != 'sdg9_8_drb']
    drb = {(t[1], t[2]): (t[3]['r'], hA2[i]) for i, t in enumerate(tA2) if t[0] == 'sdg9_8_drb'}
    claim('VAL-04', 'validation §A (A2)', 'Partial r net of ln population and ln area, range over 2001/2012/2024 and both measures: electricity, assets, assets without TV, MPI, NBI, literacy; tests other than base stations, all with a province-clustered Holm p < 0.001, and the largest of those p',
          (0.46, 0.62, 0.56, 0.70, 0.55, 0.70, -0.53, -0.50, -0.69, -0.55, 0.31, 0.41, 30, True, 0.0003),
          rr('elec') + rr('asset') + rr('asset_ne') + rr('sdg1_2_mpi') + rr('sdg1_4_nbi') + rr('sdg4_6_alf')
          + (len(core), bool(max(hA2[i] for i in core) < 1e-3), float(max(hA2[i] for i in core))), decimals=(2,) * 12 + (None, None, 4))
    claim('VAL-05', 'validation §A (A2)', 'Mobile base stations: partial r 2012 (light per person, weighted mean); 2024 light per person and its Holm p; 2024 weighted mean and its Holm p',
          (0.31, 0.27, 0.15, 0.018, 0.03, 0.63),
          (drb[(2012, 'lpc')][0], drb[(2012, 'lpw')][0], drb[(2024, 'lpc')][0], drb[(2024, 'lpc')][1], drb[(2024, 'lpw')][0], drb[(2024, 'lpw')][1]),
          decimals=(2, 2, 2, 3, 2, 2))

    # ---- A3: residential electricity metering (kWh per person, the meters' years 2016 and 2024)
    kwh = ATW['sdg7_1_cep']
    A3 = {}
    for slot, ly in [(2012, 2016), (2024, 2024)]:
        lk = np.log(pos(kwh[slot]))
        A3[(ly, 'pc')] = ols_cl(lk, np.log(LSA[ly] / POPC[ly]))
        A3[(ly, 'pw')] = ols_cl(lk, np.log(pos(PWM[ly])))
    dk = np.log(kwh[2024] / kwh[2012])
    A3[('d', 'pc')] = ols_cl(dk, np.log((LSA[2024] / POPC[2024]) / (LSA[2016] / POPC[2016])))
    A3[('d', 'pw')] = ols_cl(dk, np.log(PWM[2024] / PWM[2016]))
    claim('VAL-06', 'validation §A (A3)', 'ln kWh per person on ln light per person and on ln ntl_pw_mean: elasticity, SE, R², Spearman in 2016 and 2024; for the 2016→2024 change: elasticity, SE, p, R²',
          (0.51, 0.06, 0.26, 0.62, 0.42, 0.04, 0.32, 0.67, 0.59, 0.10, 0.15, 0.42, 0.41, 0.05, 0.21, 0.50,
           0.15, 0.10, 0.12, 0.01, 0.20, 0.12, 0.09, 0.02),
          tuple(v for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')] for v in (A3[k]['b'], A3[k]['se'], A3[k]['R2'], A3[k]['rho']))
          + tuple(v for k in [('d', 'pc'), ('d', 'pw')] for v in (A3[k]['b'], A3[k]['se'], A3[k]['p'], A3[k]['R2'])), decimals=2)

    # ---- B1: VIIRS-era growth 2013->2024 against benchmark changes 2012->2024 (Holm over the 10 tests)
    G = pd.DataFrame({'dlpc': np.log((LSA[2024] / CB[2024].pop_census) / (LSA[2013] / POPC[2013])), 'dlpw': np.log(PWM[2024] / PWM[2013]),
                      'delec': CB[2024].elec_rate - CB[2012].elec_rate, 'elec0': CB[2012].elec_rate,
                      'dasset': AB[2024].asset_index - AB[2012].asset_index, 'asset0': AB[2012].asset_index,
                      'dmpi': ATW[('sdg1_2_mpi', 2024)] - ATW[('sdg1_2_mpi', 2012)], 'mpi0': ATW[('sdg1_2_mpi', 2012)],
                      'dnbi': ATW[('sdg1_4_nbi', 2024)] - ATW[('sdg1_4_nbi', 2012)], 'nbi0': ATW[('sdg1_4_nbi', 2012)],
                      'dlpop': np.log(CB[2024].pop_census / CB[2012].pop_census), 'lpc0': np.log(LSA[2013] / POPC[2013]),
                      'lpop': np.log(CB[2012].pop_census), 'larea': LAREA})
    tB1 = [(b, x, pcorr(G, b, x, list(dict.fromkeys(c for c in [b0, 'lpc0', 'lpop', 'larea'] if c != b))))
           for b, b0 in [('delec', 'elec0'), ('dasset', 'asset0'), ('dmpi', 'mpi0'), ('dnbi', 'nbi0'), ('dlpop', 'lpop')]
           for x in ['dlpc', 'dlpw']]
    hB1 = dict(zip([(b, x) for b, x, _ in tB1], holm_adj([t[2]['p'] for t in tB1])))
    B1 = {(b, x): s for b, x, s in tB1}
    rci = lambda k: (B1[k]['r'], B1[k]['lo'], B1[k]['hi'], hB1[k])
    claim('VAL-07', 'validation §B (B1)', 'Partial r [95 % CI], Holm p of the 2013→2024 light change (light per person; weighted mean) with the 2012→2024 change in assets, NBI, electricity access; MPI r and Holm p; Δ ln population r and Holm p (and the weighted mean CI); units',
          (0.21, 0.11, 0.31, 0.0006, 0.22, 0.01, 0.43, 0.22, -0.19, -0.31, -0.08, 0.009, -0.18, -0.38, 0.01, 0.32,
           0.10, -0.04, 0.23, 0.46, 0.14, -0.01, 0.30, 0.32, -0.05, 0.86, -0.04, 0.86, -0.18, 0.11, 0.21, 0.07, 0.35, 0.03, 329),
          rci(('dasset', 'dlpc')) + rci(('dasset', 'dlpw')) + rci(('dnbi', 'dlpc')) + rci(('dnbi', 'dlpw'))
          + rci(('delec', 'dlpc')) + rci(('delec', 'dlpw'))
          + (B1[('dmpi', 'dlpc')]['r'], hB1[('dmpi', 'dlpc')], B1[('dmpi', 'dlpw')]['r'], hB1[('dmpi', 'dlpw')],
             B1[('dlpop', 'dlpc')]['r'], hB1[('dlpop', 'dlpc')]) + rci(('dlpop', 'dlpw')) + (B1[('dasset', 'dlpc')]['n'],),
          decimals=(2, 2, 2, 4, 2, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, None))

    # ---- B1b (v3.0 cold read, CR4; not pre-registered): the same tests on fitted 2013-2024 trends with a
    #      dummy for 2017-2024, times 11; units with light in every year
    def _trend(wide_, a, b):
        X = np.log(wide_.loc[:, a:b].where(wide_.loc[:, a:b] > 0))
        X = X[np.isfinite(X).all(axis=1)]
        t = np.arange(a, b + 1, dtype=float)
        D = np.c_[np.ones(len(t)), t - t.mean(), (t >= 2017).astype(float)]
        return pd.Series(np.linalg.lstsq(D, X.values.T, rcond=None)[0][1] * (b - a), index=X.index)
    GT = G.assign(dlpc=_trend(LSA / POPC, 2013, 2024), dlpw=_trend(PWM, 2013, 2024))
    tB1b = [(b, x, pcorr(GT, b, x, list(dict.fromkeys(c for c in [b0, 'lpc0', 'lpop', 'larea'] if c != b))))
            for b, b0 in [('delec', 'elec0'), ('dasset', 'asset0'), ('dmpi', 'mpi0'), ('dnbi', 'nbi0'), ('dlpop', 'lpop')]
            for x in ['dlpc', 'dlpw']]
    hB1b = dict(zip([(b, x) for b, x, _ in tB1b], holm_adj([t[2]['p'] for t in tB1b])))
    B1b = {(b, x): s_ for b, x, s_ in tB1b}
    claim('VAL-28', 'validation §B (B1b); METHODS §5.2; QUALITY §1', 'Fitted 2013–2024 trends with a 2017 step dummy: PW mean with Δ assets, partial r [95 % CI] and Holm p; light per person with Δ assets, r and Holm p; PW mean with Δ NBI, r and Holm p; tests with Holm p < 0.05; largest |r|; units',
          (0.21, 0.08, 0.34, 0.016, 0.13, 0.36, -0.17, 0.07, 1, 0.21, 328),
          (B1b[('dasset', 'dlpw')]['r'], B1b[('dasset', 'dlpw')]['lo'], B1b[('dasset', 'dlpw')]['hi'], hB1b[('dasset', 'dlpw')],
           B1b[('dasset', 'dlpc')]['r'], hB1b[('dasset', 'dlpc')], B1b[('dnbi', 'dlpw')]['r'], hB1b[('dnbi', 'dlpw')],
           int(sum(v < 0.05 for v in hB1b.values())), max(abs(s_['r']) for s_ in B1b.values()), B1b[('dasset', 'dlpw')]['n']),
          decimals=(2, 2, 2, 3, 2, 2, 2, 2, None, 2, None))

    # ---- B2: department GDP, wild-cluster restricted bootstrap (Webb weights; the draws of the notebook's
    #      seed and order, so that the p-values are reproducible to the last digit)
    GASN = {'Yapacaní', 'Colpa Bélgica', 'Buena Vista'}
    GAS = set(U.index[U.mun_name.isin(GASN)]) | set(U.index[(U.mun_name == 'Entre Ríos') & (U.dept == 'Cochabamba')])
    WEBB_ = np.array([-math.sqrt(1.5), -1.0, -math.sqrt(0.5), math.sqrt(0.5), 1.0, math.sqrt(1.5)])

    def wild(df, y, B=9999):
        df = df.sort_values(['dept_code', 'year'])
        Xr = np.c_[np.ones(len(df)), pd.get_dummies(df.dept_code, drop_first=True).values.astype(float),
                   pd.get_dummies(df.year, drop_first=True).values.astype(float)]
        X = np.c_[Xr, np.log(df.L.values)]; j = X.shape[1] - 1
        Y = df[y].values.astype(float); n, k = X.shape
        cl = df.dept_code.values; ucl = np.unique(cl); Gc = len(ucl)
        Cm = (cl[None, :] == ucl[:, None]).astype(float)
        XtXi = np.linalg.inv(X.T @ X); w = X @ XtXi[j]; f = Gc / (Gc - 1) * (n - 1) / (n - k)

        def tst(Ym):
            bb = XtXi @ (X.T @ Ym); Uc = Cm @ (w[:, None] * (Ym - X @ bb)); se = np.sqrt(f * (Uc ** 2).sum(0))
            return bb[j] / se, bb[j], se
        t0, b0, s0 = (v[0] for v in tst(Y[:, None]))
        br = np.linalg.lstsq(Xr, Y, rcond=None)[0]; fr, er = Xr @ br, Y - Xr @ br
        rg = np.random.default_rng(SEED_V)
        V = np.vstack([rg.choice(WEBB_, Gc) for _ in range(B)])[:, np.searchsorted(ucl, cl)].T
        return b0, s0, 2 * stats.t.sf(abs(t0), Gc - 1), float(np.mean(np.abs(tst(fr[:, None] + er[:, None] * V)[0]) >= abs(t0)))
    WB = {}
    for lab, drop in [('all', set()), ('nogas', GAS)]:
        Ld = p[~p.geo_id.isin(drop)].groupby(['dept_code', 'year']).ntl_sum_area.sum().rename('L').reset_index()
        dg = gdp.merge(Ld, on=['dept_code', 'year']).assign(ly=lambda t: np.log(t.gdp_mp), lne=lambda t: np.log(t.gdp_nonextractive_bp))
        for a, z in [(1993, 2011), (2013, 2024)]:
            for yv in ['ly', 'lne']:
                WB[(lab, a, yv)] = wild(dg[dg.year.between(a, z)], yv)
    pick = lambda k: (WB[k][0], WB[k][1], WB[k][3])
    claim('VAL-08', 'validation §B (B2)', 'Department GDP on department light, FE: elasticity, CR1 SE (9 clusters), wild-bootstrap p — GDP and non-extractive GDP, 1993–2011 and 2013–2024; without the four gas-field units, GDP 1993–2011: elasticity, SE, t(8) p, wild p; gas-field units found',
          (0.28, 0.15, 0.12, 0.10, 0.08, 0.51, 0.33, 0.26, 0.49, 0.16, 0.11, 0.44, 0.36, 0.16, 0.048, 0.074, 4),
          pick(('all', 1993, 'ly')) + pick(('all', 1993, 'lne')) + pick(('all', 2013, 'ly')) + pick(('all', 2013, 'lne'))
          + WB[('nogas', 1993, 'ly')] + (len(GAS),), decimals=(2,) * 12 + (2, 2, 3, 3, None))

    # ---- B3: Prais-Winsten unit trends 2013-2024, pooled AR(1), t(10) critical values
    def pw_trends(var, a=2013, z=2024):
        X = np.log(Wd(var).loc[:, a:z]); X = X[np.isfinite(X).all(axis=1)].values
        T = z - a + 1; Xc = np.c_[np.ones(T), np.arange(T, dtype=float)]
        R = X - (Xc @ np.linalg.lstsq(Xc, X.T, rcond=None)[0]).T
        rho = float((R[:, 1:] * R[:, :-1]).sum() / (R[:, :-1] ** 2).sum()); c = math.sqrt(1 - rho * rho)
        Xs = np.r_[[c * Xc[0]], Xc[1:] - rho * Xc[:-1]]; Ys = np.c_[c * X[:, :1], X[:, 1:] - rho * X[:, :-1]]
        bb = np.linalg.lstsq(Xs, Ys.T, rcond=None)[0]; s2 = ((Ys - (Xs @ bb).T) ** 2).sum(1) / (T - 2)
        se = np.sqrt(s2 * np.linalg.inv(Xs.T @ Xs)[1, 1]); crit = stats.t.ppf(0.975, T - 2)
        return (len(X), rho, float((np.abs(bb[1]) / se > crit).mean()), float((bb[1] > 0).mean()), float(np.median(bb[1] / np.sqrt(s2))))
    claim('VAL-09', 'validation §B (B3); METHODS §5.2', 'Prais–Winsten trends 2013–2024 (pooled AR(1), t(10)): units lit every year, AR(1), share significant, share positive, median trend / residual SD — ntl_sum_area; ntl_pw_mean',
          (328, 0.38, 0.89, 0.97, 0.65, 328, 0.36, 0.70, 0.91, 0.33), pw_trends('ntl_sum_area') + pw_trends('ntl_pw_mean'),
          decimals=(None, 2, 2, 2, 2, None, 2, 2, 2, 2))

    # ---- B4: the January 2017 step in the dimmest fifth (by 2013-16 mean lit radiance)
    d3 = pd.read_csv(DIAG / 'diag_v3_bolivia343_D3_fire.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
    q0 = pd.qcut(Wd('ntl_mean_lit').loc[:, 2013:2016].mean(axis=1).rank(method='first'), 5, labels=False) == 0

    def step(X):
        Lg = np.log(pos(X)); return {y: float((Lg[y] - Lg[y - 1])[q0].median()) for y in range(2014, 2025)}
    sp, se3 = step(SUM), step(d3.pivot(index='geo_id', columns='year', values='vnl_avg_masked').reindex(U.index))
    oth = [v for y, v in sp.items() if y != 2017]
    claim('VAL-10', 'validation §B (B4); QUALITY L25', 'Median Δln ntl_sum of the dimmest fifth (by 2013–16 mean lit radiance): into 2017; other years 2014–2024 min, max; EOG average_masked into 2017',
          (0.57, -0.11, 0.25, 0.70), (sp[2017], min(oth), max(oth), se3[2017]), decimals=2)

    # ---- C1, C2: the reconstruction against dmsp_like_econ (D6)
    d6 = pd.read_csv(DIAG / 'diag_v3_bolivia343_D6_dmsplike.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
    Dw = d6.pivot(index='geo_id', columns='year', values='dl_sum').reindex(U.index)
    sr = lambda a, b: stats.spearmanr(a, b)[0]
    dark = {ly: ~(Dw[ly] > 0) for ly in (1993, 2001)}
    claim('VAL-11', 'validation §D (D1)', 'Spearman, reconstruction vs D: population 1993/2001 (both series); electricity 1993/2001 (both); assets 2001 (both); D dark in 1993, 2001 (units); in them, reconstruction vs population 1993/2001, electricity 1993/2001, assets 2001',
          (0.60, 0.68, 0.51, 0.63, 0.60, 0.65, 0.68, 0.69, 0.74, 0.75, 213, 181, 0.43, 0.38, 0.17, 0.12, 0.24),
          (sr(CB[1992].pop_census, SUM[1993]), sr(CB[2001].pop_census, SUM[2001]), sr(CB[1992].pop_census, Dw[1993]), sr(CB[2001].pop_census, Dw[2001]),
           sr(CB[1992].elec_rate, SUM[1993]), sr(CB[2001].elec_rate, SUM[2001]), sr(CB[1992].elec_rate, Dw[1993]), sr(CB[2001].elec_rate, Dw[2001]),
           sr(AB[2001].asset_index, SUM[2001]), sr(AB[2001].asset_index, Dw[2001]), int(dark[1993].sum()), int(dark[2001].sum()),
           sr(CB[1992].pop_census[dark[1993]], SUM[1993][dark[1993]]), sr(CB[2001].pop_census[dark[2001]], SUM[2001][dark[2001]]),
           sr(CB[1992].elec_rate[dark[1993]], SUM[1993][dark[1993]]), sr(CB[2001].elec_rate[dark[2001]], SUM[2001][dark[2001]]),
           sr(AB[2001].asset_index[dark[2001]], SUM[2001][dark[2001]])),
          decimals=(2,) * 10 + (None, None) + (2,) * 5)
    c92, c01 = CB[1992], CB[2001]
    dC = pd.DataFrame({'dpop': np.log(c01.pop_census / c92.pop_census), 'delec': c01.elec_rate - c92.elec_rate,
                       'dl': np.log(SUM[2001] / SUM[1993]), 'dd': np.log(Dw[2001] / Dw[1993]),
                       'elec0': c92.elec_rate, 'lpop': np.log(c92.pop_census), 'larea': LAREA})
    C2 = {(b, x): pcorr(dC, b, x, ['elec0', 'lpop', 'larea'] if b == 'delec' else ['lpop', 'larea']) for b in ['dpop', 'delec'] for x in ['dl', 'dd']}
    claim('VAL-12', 'validation §D (D2)', 'Partial r [95 % CI] of the 1993→2001 light change with the 1992→2001 census change: Δ ln population (reconstruction, units; D, units); Δ electricity (reconstruction, p; D, p)',
          (-0.04, -0.13, 0.06, 322, 0.06, -0.11, 0.22, 123, 0.11, -0.05, 0.26, 0.18, -0.13, -0.39, 0.13, 0.33),
          tuple(C2[('dpop', 'dl')][k] for k in ('r', 'lo', 'hi', 'n')) + tuple(C2[('dpop', 'dd')][k] for k in ('r', 'lo', 'hi', 'n'))
          + tuple(C2[('delec', 'dl')][k] for k in ('r', 'lo', 'hi', 'p')) + tuple(C2[('delec', 'dd')][k] for k in ('r', 'lo', 'hi', 'p')),
          decimals=(2, 2, 2, None, 2, 2, 2, None, 2, 2, 2, 2, 2, 2, 2, 2))

    # ---- C4: the gas-field units and non-residential light
    natL = p.groupby('year').ntl_sum.sum()
    gsh = p[p.geo_id.isin(GAS)].groupby('year').ntl_sum.sum() / natL
    natX = p[~p.geo_id.isin(GAS)].groupby('year').ntl_sum.sum()
    nrs = (p.ntl_sum * p.nonres_share).groupby(p.year).sum() / natL
    claim('VAL-13', 'validation §D (D4)', 'Gas-field units’ share of national light 1992, 1993, 1994; below 9 % in every year from 2003; Δln national light into 1993, with and without them; national non-residential share, min and max 1992–94, 2012, 2024',
          (0.26, 0.41, 0.44, True, 0.40, 0.17, 0.32, 0.38, 0.07, 0.14),
          (gsh[1992], gsh[1993], gsh[1994], bool(gsh.loc[2003:].max() < 0.09), math.log(natL[1993] / natL[1992]), math.log(natX[1993] / natX[1992]),
           nrs.loc[1992:1994].min(), nrs.loc[1992:1994].max(), nrs[2012], nrs[2024]), decimals=(2, 2, 2, None, 2, 2, 2, 2, 2, 2))

    # ---- D1: light per census person against poverty and assets, net of urbanization (Holm over 6)
    tD1 = []
    for slot, ly in [(2012, 2013), (2024, 2024)]:
        urb = AB[2012].urban_hh_share if slot == 2012 else \
            atv[atv.atlas_year == 2024].drop_duplicates('geo_id').set_index('geo_id').urbanization_2024.reindex(U.index) / 100
        d = pd.DataFrame({'lpc': np.log(LSA[ly] / CB[slot].pop_census), 'mpi': ATW[('sdg1_2_mpi', slot)],
                          'nbi': ATW[('sdg1_4_nbi', slot)], 'asset': AB[slot].asset_index, 'urban': urb, 'larea': LAREA})
        tD1 += [pcorr(d, b, 'lpc', ['urban', 'larea']) for b in ['mpi', 'nbi', 'asset']]
    claim('VAL-14', 'validation §E (E1)', 'Partial r of ln light per census person net of urbanization and ln area: MPI, NBI, assets in 2012 (light 2013) and 2024; all with a province-clustered Holm p < 1e-6',
          (-0.41, -0.41, 0.44, -0.41, -0.49, 0.51, True), tuple(t['r'] for t in tD1) + (bool(holm_adj([t['p'] for t in tD1]).max() < 1e-6),),
          decimals=(2,) * 6 + (None,))

    # ---- D2: WorldPop against GHS-POP weights (D4)
    d4 = pd.concat([pd.read_csv(f, dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
                    for f in sorted(_glob.glob(str(DIAG / 'diag_v3_bolivia343_D4_pwnative_*.csv')))])
    d4 = d4.assign(a=d4.pw24 / d4.w24, g=d4.pwghs / d4.wghs)
    D2r = {y: (stats.spearmanr(d4[d4.year == y].a, d4[d4.year == y].g, nan_policy='omit')[0],
               math.exp(np.nanmedian(np.log(d4[d4.year == y].g / d4[d4.year == y].a)))) for y in (2001, 2013, 2024)}
    claim('VAL-15', 'validation §E (E2)', 'Weighted means under WorldPop 2024 and GHS-POP (native grids, D4): Spearman 2001, 2013, 2024; median ratio GHS / WorldPop 2001, 2013, 2024',
          (0.99, 0.99, 0.98, 1.28, 1.40, 1.40), tuple(D2r[y][0] for y in (2001, 2013, 2024)) + tuple(D2r[y][1] for y in (2001, 2013, 2024)), decimals=2)

    # ---- E1: lit pixel-equivalents at or below 0.1 and 0.4 nW (D1); E2: night-fire excess (D3)
    d1 = pd.read_csv(DIAG / 'diag_v3_bolivia343_D1_annual.csv', dtype={'geo_id': str, 'ine_mun_id': str}, **RT)
    n1 = d1.groupby('year')[['n_le1', 'n_le6', 'n_all']].sum()
    s01, s04 = 100 * n1.n_le1 / n1.n_all, 100 * n1.n_le6 / n1.n_all
    E = lambda s, a, z: (s.loc[a:z].min(), s.loc[a:z].max())
    claim('VAL-16', 'validation §F (F1)', 'Share of lit pixel-equivalents at or below 0.1 nW, %: 1992–2011 min, max; 2012–2016 min, max; 2017–2024 max. At or below 0.4 nW: the same three ranges (min, max each); 2024',
          (36, 47, 1.6, 12, 0.02, 69, 78, 51, 54, 18, 40, 18),
          E(s01, 1992, 2011) + E(s01, 2012, 2016) + (s01.loc[2017:].max(),) + E(s04, 1992, 2011) + E(s04, 2012, 2016) + E(s04, 2017, 2024) + (s04[2024],),
          decimals=(0, 0, 1, 0, 2, 0, 0, 0, 0, 0, 0, 0))
    # The fire excess and its denominator both on the light grid (D1's s_all), as fire_excess_share (CR11)
    d3a = d3.merge(d1[['geo_id', 'year', 's_all']], on=['geo_id', 'year']).merge(p[['geo_id', 'year', 'mun_name', 'dept']], on=['geo_id', 'year'])
    d3a['ntl_sum'] = d3a.s_all
    nf = 100 * d3a.groupby('year').s_excess.sum() / d3a.groupby('year').ntl_sum.sum()
    d3a['sh'] = d3a.s_excess / d3a.ntl_sum.where(d3a.ntl_sum > 0)
    top = d3a.sort_values('sh', ascending=False)
    lag = d3a[d3a.mun_name == 'Lagunillas'].sort_values('sh', ascending=False).iloc[0]
    er = d3a[(d3a.mun_name == 'Entre Ríos') & (d3a.dept == 'Tarija')].sort_values('sh', ascending=False).iloc[0]
    claim('VAL-17', 'validation §F (F2)', 'National night-fire excess, % of light 2012–2024: min, max; largest unit-year share (its unit starts with "Huacaya", its year); Lagunillas largest (share, year); Entre Ríos, Tarija, largest (share, year)',
          (0.15, 0.67, 0.92, True, 2019, 0.51, 2016, 0.46, 2019),
          (nf.min(), nf.max(), top.sh.iloc[0], top.mun_name.iloc[0].startswith('Huacaya'), int(top.year.iloc[0]), lag.sh, int(lag.year), er.sh, int(er.year)),
          decimals=(2, 2, 2, None, None, 2, None, 2, None))

    # ---- F: the summary table's ranges
    viirs_a2 = [t[3]['r'] for t in tA2 if t[0] in ('elec', 'asset') and t[1] in (2012, 2024)]
    pov = [t[3]['r'] for t in tA2 if t[0] in ('sdg1_2_mpi', 'sdg1_4_nbi')]
    claim('VAL-18', 'validation §G', 'Summary ranges: R² 2013, 2024; VIIRS-era partial r with electricity and assets (min, max) and with MPI/NBI (min, max); kWh Spearman (min, max); bootstrap p, all units (min, max); D1 poverty r (min, max), assets r (min, max); reconstructed-era R² (min, max)',
          (0.60, 0.73, 0.46, 0.70, -0.69, -0.50, 0.42, 0.67, 0.12, 0.51, -0.49, -0.41, 0.44, 0.51, 0.32, 0.47),
          (A1[3]['R2'], A1[5]['R2'], min(viirs_a2), max(viirs_a2), min(pov), max(pov),
           min(A3[k]['rho'] for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')]), max(A3[k]['rho'] for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')]),
           min(WB[k][3] for k in WB if k[0] == 'all'), max(WB[k][3] for k in WB if k[0] == 'all'),
           min(t['r'] for t in tD1[:2] + tD1[3:5]), max(t['r'] for t in tD1[:2] + tD1[3:5]), min(tD1[2]['r'], tD1[5]['r']), max(tD1[2]['r'], tD1[5]['r']),
           min(A1[k]['R2'] for k in (0, 1, 2)), max(A1[k]['R2'] for k in (0, 1, 2))), decimals=2)

    # ---- C: the SDSN Atlas, indicator by indicator, in 2012, 2024 and the change (AUDIT §6.2, amendment 5)
    AM = atv.drop_duplicates('indicator').set_index('indicator')
    AV = atv.pivot_table(index='geo_id', columns=['indicator', 'atlas_year'], values='value').reindex(U.index)
    AP = atv.drop_duplicates(['indicator', 'atlas_year']).set_index(['indicator', 'atlas_year'])
    LY = {'lpw': PWM, 'lpc': LSA / POPC}

    def _alight(m, a, b, s13=False):
        a, b = min(max(int(a), 2012), 2024), max(min(int(b), 2024), 2012)
        if s13 and a == b == 2012:
            a = b = 2013
        x = LY[m].loc[:, a:b].mean(axis=1)
        return np.log(x.where(x > 0))

    def _aassoc(y, x, ctrl):
        d = pd.concat([y.rename('y'), x.rename('x')] + [c.rename(f'c{i}') for i, c in enumerate(ctrl)], axis=1)
        d = d.replace([np.inf, -np.inf], np.nan).dropna()
        Z = np.c_[np.ones(len(d)), d.iloc[:, 2:].values.astype(float)]
        ry = d.y.values - Z @ np.linalg.lstsq(Z, d.y.values, rcond=None)[0]
        rx = d.x.values - Z @ np.linalg.lstsq(Z, d.x.values, rcond=None)[0]
        f = smf.ols('a ~ b', pd.DataFrame({'a': ry, 'b': rx})).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(PROV.reindex(d.index))[0]})
        return float(np.corrcoef(ry, rx)[0, 1]), float(f.pvalues['b']), len(d), float(stats.spearmanr(d.y, d.x)[0])

    def _atlas(s13=False):
        rows = []
        lpop = {y: np.log(CB[y].pop_census) for y in (2012, 2024)}
        for ind in AM.index:
            for m in ('lpw', 'lpc'):
                for slot in (2012, 2024):
                    r_ = _aassoc(AV[(ind, slot)], _alight(m, AP.loc[(ind, slot), 'ref_start'], AP.loc[(ind, slot), 'ref_end'], s13), [lpop[slot], LAREA])
                    rows.append((ind, m, str(slot)) + r_)
                l0 = _alight(m, AP.loc[(ind, 2012), 'ref_start'], AP.loc[(ind, 2012), 'ref_end'], s13)
                l1 = _alight(m, AP.loc[(ind, 2024), 'ref_start'], AP.loc[(ind, 2024), 'ref_end'])
                r_ = _aassoc(AV[(ind, 2024)] - AV[(ind, 2012)], l1 - l0, [AV[(ind, 2012)], l0, lpop[2012], LAREA])
                rows.append((ind, m, 'change') + r_)
        t = pd.DataFrame(rows, columns=['ind', 'm', 'comp', 'r', 'p', 'n', 'rho']).join(AM[['kind', 'expected_sign']], on='ind')
        t['ph'] = t.p
        for (c_, m_), g_ in t[t.kind != 'composite'].groupby(['comp', 'm']):
            t.loc[g_.index, 'ph'] = holm_adj(g_.p.values)
        t['ok'] = np.sign(t.r) == t.expected_sign
        return t
    TA, TA13 = _atlas(), _atlas(True)
    SG = TA[(TA.kind != 'composite') & (TA.expected_sign != 0)]
    _cnt = lambda t, c, m, f: int(f(t[(t.comp == c) & (t.m == m)]).sum())
    _med = lambda t, c, m: float((t[(t.comp == c) & (t.m == m)].r * t[(t.comp == c) & (t.m == m)].expected_sign).median())
    CM = [(c, m) for c in ('2012', '2024', 'change') for m in ('lpw', 'lpc')]
    claim('VAL-19', 'validation §C; AUDIT §6.2 (amendment 5); inputs/sdsn_atlas/README.md; DATA_GUIDE §5.4', 'Atlas indicators tested: census, administrative, composite (the IDS); individual indicators with an expected sign; rows of the Atlas benchmark file; values missing in it',
          (38, 29, 1, 38, 46648, 346), (int((AM.kind == 'census').sum()), int((AM.kind == 'administrative').sum()), int((AM.kind == 'composite').sum()),
                                        int(((AM.kind != 'composite') & (AM.expected_sign != 0)).sum()), len(atv), int(atv.value.isna().sum())))
    claim('VAL-20', 'validation §C (C1, G); METHODS §5.6; QUALITY §1', 'Atlas, 38 signed indicators, PW mean then light per person, for 2012, 2024 and the change: expected sign (count); expected sign and Holm p < 0.05 (count); median sign-aligned partial r; significant with the wrong sign: levels, change (PW mean)',
          (37, 37, 35, 34, 27, 34, 27, 30, 29, 30, 4, 5, 0.38, 0.34, 0.39, 0.33, 0.10, 0.11, 0, 1),
          tuple(_cnt(SG, c, m, lambda x: x.ok) for c, m in CM) + tuple(_cnt(SG, c, m, lambda x: x.ok & (x.ph < 0.05)) for c, m in CM)
          + tuple(_med(SG, c, m) for c, m in CM)
          + (int((~SG.ok & (SG.ph < 0.05) & (SG.comp != 'change')).sum()), _cnt(SG, 'change', 'lpw', lambda x: ~x.ok & (x.ph < 0.05))),
          decimals=(None,) * 12 + (2,) * 6 + (None, None))
    _k = lambda kind, c: SG[(SG.kind == kind) & (SG.m == 'lpw') & (SG.comp == c)]
    claim('VAL-21', 'validation §C (C1)', 'Atlas, PW mean: census indicators (of 24) with the expected sign and Holm p < 0.05 in 2012, 2024, and their median sign-aligned r; the same for the 14 administrative ones',
          (24, 20, 21, 0.43, 0.48, 14, 7, 8, 0.21, 0.25),
          (len(_k('census', '2012')), int((_k('census', '2012').ok & (_k('census', '2012').ph < 0.05)).sum()), int((_k('census', '2024').ok & (_k('census', '2024').ph < 0.05)).sum()),
           float((_k('census', '2012').r * _k('census', '2012').expected_sign).median()), float((_k('census', '2024').r * _k('census', '2024').expected_sign).median()),
           len(_k('administrative', '2012')), int((_k('administrative', '2012').ok & (_k('administrative', '2012').ph < 0.05)).sum()),
           int((_k('administrative', '2024').ok & (_k('administrative', '2024').ph < 0.05)).sum()),
           float((_k('administrative', '2012').r * _k('administrative', '2012').expected_sign).median()),
           float((_k('administrative', '2024').r * _k('administrative', '2024').expected_sign).median())),
          decimals=(None, None, None, 2, 2, None, None, None, 2, 2))
    HEADV = ['index_sdg', 'sdg1_2_mpi', 'sdg1_4_nbi', 'sdg1_4_ssb', 'sdg7_1_cae', 'sdg7_1_cep', 'sdg1_4_eep', 'sdg4_6_alf', 'sdg4_3_aem',
             'sdg4_3_esm', 'sdg9_8_ci', 'sdg11_1_ava', 'sdg8_10_dsb']
    _hv = TA[(TA.m == 'lpw')].set_index(['ind', 'comp'])
    claim('VAL-22', 'validation §C (C2)', 'Atlas headline table, PW mean, partial r in 2012, 2024 and the change: IDS, MPI, NBI, basic services, electricity coverage, kWh, energy poverty, literacy, years of education (women), higher education (women), internet, adequate housing, financial access points',
          (0.53, 0.49, 0.08, -0.54, -0.50, 0.01, -0.61, -0.69, -0.25, 0.32, 0.38, 0.19, 0.52, 0.50, 0.17, 0.48, 0.27, 0.07, -0.54, -0.47, -0.16,
           0.37, 0.41, -0.09, 0.53, 0.56, -0.10, 0.55, 0.64, 0.18, 0.44, 0.62, 0.32, 0.53, 0.57, 0.20, 0.37, 0.39, 0.06),
          tuple(_hv.loc[(i, c), 'r'] for i in HEADV for c in ('2012', '2024', 'change')), decimals=2)
    _star = {(i, c) for i in HEADV for c in ('2012', '2024', 'change') if _hv.loc[(i, c), 'ph'] < 0.05}
    _doc_star = {(i, c) for i in HEADV for c in ('2012', '2024')} - {('sdg6_2_cas', '2012')} | {('sdg9_8_ci', 'change')}
    claim('VAL-23', 'validation §C (C2)', 'Atlas headline table: the starred cells (Holm p < 0.05; the IDS its own p) are every level of the 13 indicators and the change in internet access, nothing else',
          True, _star == _doc_star, note='starred: ' + ', '.join(f'{i} {c}' for i, c in sorted(_star - {(i, c) for i in HEADV for c in ('2012', '2024')})))
    _ids = TA[TA.ind == 'index_sdg'].set_index(['m', 'comp'])
    claim('VAL-24', 'validation §C (C2)', 'IDS: Spearman ρ with the PW mean, 2012 and 2024; its change with the PW mean (partial r, p) and with light per person (partial r, p)',
          (0.65, 0.56, 0.08, 0.12, 0.16, 0.0003),
          (_ids.loc[('lpw', '2012'), 'rho'], _ids.loc[('lpw', '2024'), 'rho'], _ids.loc[('lpw', 'change'), 'r'], _ids.loc[('lpw', 'change'), 'p'],
           _ids.loc[('lpc', 'change'), 'r'], _ids.loc[('lpc', 'change'), 'p']), decimals=(2, 2, 2, 2, 2, 4))
    _sc = TA[(TA.kind != 'composite') & (TA.comp == 'change') & (TA.ph < 0.05)].set_index(['ind', 'm']).r
    claim('VAL-25', 'validation §C (C2); METHODS §5.6', 'Atlas changes with Holm p < 0.05: PW mean — internet, solid-waste collection, own revenue, spending on waste, civil registry; light per person — adequate housing, unsatisfied basic needs, basic services, internet, waste collection (partial r each); nothing else',
          (0.32, 0.31, 0.20, 0.20, -0.25, 0.29, -0.26, 0.16, 0.27, 0.25, 10),
          (_sc[('sdg9_8_ci', 'lpw')], _sc[('sdg11_6_srr', 'lpw')], _sc[('sdg17_1_iil', 'lpw')], _sc[('sdg11_6_ipr', 'lpw')], _sc[('sdg16_9_nic', 'lpw')],
           _sc[('sdg11_1_ava', 'lpc')], _sc[('sdg1_4_nbi', 'lpc')], _sc[('sdg1_4_ssb', 'lpc')], _sc[('sdg9_8_ci', 'lpc')], _sc[('sdg11_6_srr', 'lpc')], len(_sc)),
          decimals=(2,) * 10 + (None,))
    _uw = TA[(TA.m == 'lpw') & TA.comp.isin(['2012', '2024'])].set_index(['ind', 'comp'])
    _lab = [_uw.loc[(i, c), 'r'] for i in ('sdg8_5_tgh', 'sdg8_5_tgm') for c in ('2012', '2024')]
    claim('VAL-26', 'validation §C (C2)', 'Unsigned Atlas indicators, PW mean levels: labour-force participation of men and women (min, max of the four r); young men outside work and school, 2012 and 2024 (both Holm p < 0.05); tourism employment, 2012 and 2024',
          (-0.61, -0.37, 0.44, 0.31, True, 0.36, 0.59),
          (min(_lab), max(_lab), _uw.loc[('sdg8_6_eth', '2012'), 'r'], _uw.loc[('sdg8_6_eth', '2024'), 'r'],
           bool((_uw.loc[('sdg8_6_eth', '2012'), 'ph'] < 0.05) and (_uw.loc[('sdg8_6_eth', '2024'), 'ph'] < 0.05)),
           _uw.loc[('sdg8_9_pot', '2012'), 'r'], _uw.loc[('sdg8_9_pot', '2024'), 'r']), decimals=(2, 2, 2, 2, None, 2, 2))
    _mm = TA.merge(TA13, on=['ind', 'm', 'comp'], suffixes=('', '_13'))
    SG13 = TA13[(TA13.kind != 'composite') & (TA13.expected_sign != 0)]
    claim('VAL-27', 'validation §C (C5)', 'Atlas robustness, 2013 light for the 2012 references: median |Δr|, 2012 levels and change; light per person, change: expected sign and significant counts; every other count of VAL-20 unchanged',
          (0.008, 0.009, 33, 4, True),
          (float((_mm[_mm.comp == '2012'].r_13 - _mm[_mm.comp == '2012'].r).abs().median()), float((_mm[_mm.comp == 'change'].r_13 - _mm[_mm.comp == 'change'].r).abs().median()),
           _cnt(SG13, 'change', 'lpc', lambda x: x.ok), _cnt(SG13, 'change', 'lpc', lambda x: x.ok & (x.ph < 0.05)),
           all(_cnt(SG13, c, m, lambda x: x.ok) == _cnt(SG, c, m, lambda x: x.ok) and _cnt(SG13, c, m, lambda x: x.ok & (x.ph < 0.05)) == _cnt(SG, c, m, lambda x: x.ok & (x.ph < 0.05))
               for c, m in CM if (c, m) != ('change', 'lpc'))), decimals=(3, 3, None, None, None))
    # C6 (v3.0 cold read, CR4; not pre-registered): the change on fitted 2012-2024 trends with a 2017 dummy
    _tr = {m: _trend(LY[m], 2012, 2024) for m in ('lpw', 'lpc')}
    _rows = []
    for ind in AM.index:
        for m in ('lpw', 'lpc'):
            l0 = _alight(m, AP.loc[(ind, 2012), 'ref_start'], AP.loc[(ind, 2012), 'ref_end'])
            _rows.append((ind, m) + _aassoc(AV[(ind, 2024)] - AV[(ind, 2012)], _tr[m].reindex(U.index), [AV[(ind, 2012)], l0, np.log(CB[2012].pop_census), LAREA]))
    TT = pd.DataFrame(_rows, columns=['ind', 'm', 'r', 'p', 'n', 'rho']).join(AM[['kind', 'expected_sign']], on='ind')
    TT = TT[TT.kind != 'composite'].copy()
    TT['ph'] = TT.groupby('m').p.transform(lambda v: holm_adj(v.values))
    TS = TT[TT.expected_sign != 0]
    claim('VAL-29', 'validation §C (C6); METHODS §5.6', 'Atlas changes on fitted 2012–2024 trends with a 2017 dummy, 38 signed indicators, PW mean then light per person: expected sign; expected sign and Holm p < 0.05; median sign-aligned partial r',
          (30, 34, 4, 1, 0.09, 0.07),
          tuple(int((np.sign(TS[TS.m == m].r) == TS[TS.m == m].expected_sign).sum()) for m in ('lpw', 'lpc'))
          + tuple(int(((np.sign(TS[TS.m == m].r) == TS[TS.m == m].expected_sign) & (TS[TS.m == m].ph < 0.05)).sum()) for m in ('lpw', 'lpc'))
          + tuple(float((TS[TS.m == m].r * TS[TS.m == m].expected_sign).median()) for m in ('lpw', 'lpc')),
          decimals=(None, None, None, None, 2, 2))
else:
    record('VAL-00', 'validation', 'The validation narrative', '—', 'skipped: the asset or Atlas benchmark table, or the EE diagnostics, not found')

# ---- v3.0 statements outside the validation notebook (METHODS §5.5 and §7, QUALITY, DATA_GUIDE §7 and §9)
_tv = p[p.year.between(2015, 2023)]
_r = (100 * (_tv.ntl_pw_mean_tv / _tv.ntl_pw_mean - 1)).replace([np.inf, -np.inf], np.nan).dropna()
claim('POP-22', 'METHODS §5.5; DATA_GUIDE §9.3; QUALITY L04', 'ntl_pw_mean_tv vs ntl_pw_mean, unit-years 2015–2023 (2024 is equal by construction), %: 5th percentile, median, 95th percentile',
      (-3.1, -0.5, 0.3), (_r.quantile(.05), _r.median(), _r.quantile(.95)), decimals=1)
_Wv = lambda c: p.pivot(index='geo_id', columns='year', values=c)
_q17 = pd.qcut(_Wv('ntl_mean_lit').loc[:, 2013:2016].mean(axis=1).rank(method='first'), 5, labels=False) == 0


def _step17(c):
    L = np.log(_Wv(c).where(_Wv(c) > 0))
    d = {y: float((L[y] - L[y - 1])[_q17].median()) for y in range(2014, 2025)}
    return d[2017], float(np.median([v for y, v in d.items() if y != 2017]))


claim('STEP-01', 'QUALITY L25; DATA_GUIDE §9.9; .dta note viirs_phase', 'Dimmest fifth by 2013–16 lit mean, median Δln into 2017, and in a typical VIIRS year (median of the other years 2014–2024): ntl_sum; ntl_mean_lit',
      (0.57, 0.09, -0.01, 0.01), _step17('ntl_sum') + _step17('ntl_mean_lit'), decimals=2)
_Ls = np.log(_Wv('ntl_sum').where(_Wv('ntl_sum') > 0))
claim('STEP-02', 'DATA_GUIDE §9.2; QUALITY L03; .dta note partial_year', 'Median unit Δln ntl_sum into 1993; in a typical reconstructed year (median of the yearly medians, 1994–2011)',
      (0.210, 0.037), (float((_Ls[1993] - _Ls[1992]).median()), float(np.median([(_Ls[y] - _Ls[y - 1]).median() for y in range(1994, 2012)]))), decimals=3)
_q5 = pd.qcut(_Wv('ntl_mean_lit').loc[:, 2013:2016].mean(axis=1).rank(method='first'), 5, labels=False)


def _all17(c, frame=p):
    d = np.log(frame.pivot(index='geo_id', columns='year', values=c).where(lambda w: w > 0)).diff(axis=1)
    return float(d[2017].median()), float(np.median([d[y].median() for y in range(2014, 2025) if y != 2017]))


def _q17med(c):
    m = np.log(_Wv(c).where(_Wv(c) > 0)).diff(axis=1)[2017].groupby(_q5).median()
    return float(m[0]), float(m[4])


_nat = p.groupby('year')[['n_px_lit_w', 'n_px_valid_w', 'ntl_sum_lit']].sum()
_nls, _nlm = _nat.n_px_lit_w / _nat.n_px_valid_w, _nat.ntl_sum_lit / _nat.n_px_lit_w
claim('STEP-03', 'QUALITY L25; DATA_GUIDE §9.9; validation §B (B4), §F (F1); .dta notes lit_share, ntl_mean_lit, viirs_phase', 'Into 2017: national lit share and national lit mean radiance (relative change); median unit Δln lit_share, and in a typical VIIRS year; the same for ntl_mean_lit; dimmest and brightest fifth (by 2013–16 lit mean), median Δln lit_share; the same for ntl_mean_lit',
      (0.41, -0.25, 0.47, 0.07, -0.18, 0.01, 0.74, 0.35, -0.01, -0.25),
      (_nls[2017] / _nls[2016] - 1, _nlm[2017] / _nlm[2016] - 1) + _all17('lit_share') + _all17('ntl_mean_lit') + _q17med('lit_share') + _q17med('ntl_mean_lit'),
      decimals=2)
if HAVE21:
    claim('STEP-04h', 'QUALITY L25; CHANGELOG 3.0', 'v2.1 (lit = radiance > 0): median unit Δln lit_share into 2017, and in a typical VIIRS year',
          (0.04, 0.05), _all17('lit_share', p21), decimals=2)
else:
    record('STEP-04h', 'QUALITY L25', 'v2.1 lit_share step into 2017', '0.04 vs 0.05', 'skipped: the v2.1 files were not found')
_cv = lambda n, y, v: float(p[(p.mun_name == n) & (p.year == y)][v].iloc[0])
claim('CITY-01', 'QUALITY L26', 'ntl_mean_lit 2013, 2016, 2017 and 2024: La Paz, Sucre; the total light of both rises over 2013→2024; lit_share 2013 and 2024: La Paz, Sucre',
      (15.70, 17.29, 14.85, 13.95, 8.85, 9.64, 7.39, 5.58, True, 0.125, 0.173, 0.089, 0.298),
      tuple(_cv(n, y, 'ntl_mean_lit') for n in ['Nuestra Señora de La Paz', 'Sucre'] for y in (2013, 2016, 2017, 2024))
      + (all(_cv(n, 2024, 'ntl_sum') > _cv(n, 2013, 'ntl_sum') for n in ['Nuestra Señora de La Paz', 'Sucre']),)
      + tuple(_cv(n, y, 'lit_share') for n in ['Nuestra Señora de La Paz', 'Sucre'] for y in (2013, 2024)),
      decimals=(2,) * 8 + (None,) + (3,) * 4)
_natL = p.groupby('year').ntl_sum.sum()
_nrs = (p.ntl_sum * p.nonres_share).groupby(p.year).sum() / _natL
claim('DIAG-01', 'DATA_GUIDE §7, §9.10; METHODS §7; .dta notes', 'Unit-years with ntl_sum > 0 but no light on the light grid (nonres_share and ntl_sum_res blank); flag_light_pc10 unit-years and units; month_rse missing; national non-residential share 1992–2024, min and max',
      (2, 52, 10, 6943, 0.07, 0.38),
      (int((p.nonres_share.isna() & (p.ntl_sum > 0)).sum()), int(p.flag_light_pc10.sum()), int(p.loc[p.flag_light_pc10 == 1, 'geo_id'].nunique()),
       int(p.month_rse.isna().sum()), _nrs.min(), _nrs.max()), decimals=(None, None, None, None, 2, 2))
if HAVEDIAG:   # unit-years whose twelve reconstructed months are one repeated non-zero value (gap-filled copies)
    _d5 = pd.read_csv(DIAG / 'diag_v3_bolivia343_D5_unitmonth.csv', dtype={'geo_id': str}, usecols=['geo_id', 'ym', 's_m'], **RT)
    _d5 = _d5[_d5.ym.str[:4].astype(int) < 2012]
    _g5 = _d5.groupby(['geo_id', _d5.ym.str[:4]]).s_m
    _ident12 = int(((_g5.nunique() == 1) & (_g5.size() == 12) & (_g5.max() > 0)).sum())
else:
    _ident12 = None
_v = p[p.year >= 2012]
claim('DIAG-03', 'QUALITY §2.1; DATA_GUIDE §7', 'Blanks of the light diagnostics: nonres_share (all years); fire_excess_share and month_rse in the VIIRS years; the last two blank in the same unit-years',
      (389, 83, 83, True),
      (int(p.nonres_share.isna().sum()), int(_v.fire_excess_share.isna().sum()), int(_v.month_rse.isna().sum()),
       bool((_v.fire_excess_share.isna() == _v.month_rse.isna()).all())))
claim('DIAG-02', 'DATA_GUIDE §7 (month_rse)', 'month_rse: blank in every reconstructed year; VIIRS-era unit-years carrying it; their median; unit-years with twelve identical reconstructed months (why it is blank before 2012)',
      (True, 4376, 0.053, 90),
      (bool(p[p.year < 2012].month_rse.isna().all()), int(p.month_rse.notna().sum()), float(p.month_rse.median()), _ident12),
      decimals=(None, None, 3, None))


# =================================================================================================
# P. Provenance of the Earth Engine deliverables (REPLICATION §6)
# =================================================================================================
import hashlib as _hashlib


def js_code_sha(text):
    """SHA-256 of a JavaScript file's CODE: /* */ blocks and // line comments removed, trailing spaces and
    blank lines dropped. Comment-only edits (courseware records) leave it unchanged; any code edit changes it."""
    t = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    lines = [ln.split('//', 1)[0].rstrip() for ln in t.splitlines()]
    return _hashlib.sha256('\n'.join(ln for ln in lines if ln.strip()).encode('utf-8')).hexdigest()


_js = HERE / 'ntl-popweighted-bolivia-adm3-viirs-like.js'
if _js.exists():
    claim('EE-21', 'REPLICATION §6; AUDIT §6.4', 'The shipped Earth Engine script has the same CODE (comments stripped) as the script that exported the v3.0 files on 2026-12-02 (file SHA-256 adad9432…): code SHA-256',
          'c8af09f33d0f720e8b5c6cecbcb78d0ee6c23edf7be30175c4af48a8e0554125', js_code_sha(_js.read_text(encoding='utf-8')))
else:
    record('EE-21', 'REPLICATION §6', 'Code SHA-256 of the exporting script', 'c8af09f3…', f'not recomputed: {_js} not found')

# =================================================================================================
# N. The Stata notes (via the variable dictionary) state the recomputed values
# =================================================================================================
if vd_path.exists():
    nt = dict(zip(vd.variable, vd.notes.fillna('')))
    _sl = math.exp(dln(nt_.n_px_lit_w / nt_.n_px_valid_w)) - 1          # national lit share, 2011 -> 2012
    _ml = math.exp(dln(nt_.ntl_sum_lit / nt_.n_px_lit_w))                   # national mean lit radiance
    _ts = math.exp(dln(nt_.ntl_sum)) - 1
    _s17 = _step17('ntl_sum')
    _r3 = float((_Ls[1993] - _Ls[1992]).median())
    _r3t = float(np.median([(_Ls[y] - _Ls[y - 1]).median() for y in range(1994, 2012)]))
    need = {
        'mun_name': ['Eight names are shared by 17 units'],
        'unit_type_code': ['335 municipalities, 5 indigenous autonomies', '3 TIOCs', 'eight TIOC-type units', 'Uru Chipaya (040903)'],
        'era': [f'lit share {100 * _sl:.1f}%', f'mean lit radiance x{_ml:.2f}', f'total light +{100 * _ts:.1f}%',
                f'a median {seam["lnp_ntl_sum"][0]:.2f} log points', f'falls {abs(seam["lnp_ntl_sum"][3]):.2f}',
                f'{seam["lnp_ntl_pc_census"][0]:.2f} and {abs(seam["lnp_ntl_pc_census"][3]):.2f}'],
        'viirs_partial_yr': [f'{len(rev12[["geo_id", "measure"]].drop_duplicates())} unit-measures',
                             f'{int(((an.year == 2012) & (an.measure == "LitShare") & (an.anomaly_type == "dip")).sum())} of them lit-share dips'],
        'partial_year': [f'rises {_r3:.3f} log points into 1993', f'against {_r3t:.3f}'],
        'viirs_phase': [f'a median {_s17[0]:.2f} log points into 2017', f'against {_s17[1]:.2f}'],
        'ln_ntl_pw_mean': [f'{int(com.sum())} units', f'{ge:.3f}/yr', f'{gp:.3f}/yr', f'{be:+.3f}/yr', f'{bp:.3f}/yr', f'{round(100 * below)}% of 1992-2011'],
        'pop_2024': [f'{Y[2024].pop_2024.sum():,.2f}', f'{100 * (w24.pop_2024.sum() / c24.pop_census.sum() - 1):.1f}% above'],
        'n_px_valid': [f'Minimum {int(p.n_px_valid.min())}', f'{ov.min():.1f}-{ov.max():.1f}%', f'median {ov.median():.1f}%'],
        'ntl_mean_lit': [f'in {int(p.ntl_mean_lit.isna().sum()):,} unit-years', f'In {int(((p.n_px_lit_w > 0) & (p.n_px_lit_w < 1)).sum())} unit-years'],
        'ntl_sum_area': [f'{100 * (pa.max() / pa.min() - 1):.1f}% larger'],
        'ntl_sum': [f'Equal to 0 in {int((p.ntl_sum == 0).sum())} unit-years'],
        'lnp_ntl_sum': [f'missing in the {int(p.lnp_ntl_sum.isna().sum())} dark unit-years'],
        'lit_share': [f'Falls {abs(100 * _sl):.1f}% nationally into 2012'],
        'flag_light_pc10': [f'{int(p.flag_light_pc10.sum())} unit-years in {int(p.loc[p.flag_light_pc10 == 1, "geo_id"].nunique())} units'],
        'nonres_share': [f'{100 * _nrs[1994]:.1f}% at its 1994 peak', f'{100 * _nrs[2012]:.1f}% in 2012', f'{100 * _nrs[2024]:.1f}% in 2024'],
        'ntl_sum_res': [f'missing in the {int((p.nonres_share.isna() & (p.ntl_sum > 0)).sum())} unit-years'],
    }
    miss = [f'{v}: "{t}"' for v, ts in need.items() for t in ts if t not in nt.get(v, '')]
    claim('DOC-02', '.dta notes (ntl_popw_bolivia343_annual_panel_variables.csv)', 'The numeric Stata notes (17 variables: mun_name, unit_type_code, era, viirs_partial_yr, partial_year, viirs_phase, ln_ntl_pw_mean, pop_2024, n_px_valid, ntl_mean_lit, ntl_sum_area, ntl_sum, lnp_ntl_sum, lit_share, flag_light_pc10, nonres_share, ntl_sum_res) state the values recomputed above',
          True, not miss, note=('missing: ' + '; '.join(miss)) if miss else f'{sum(map(len, need.values()))} statements found')

# =================================================================================================
# M. The documents state the register's current counts (guards against a stale "N PASS" anywhere)
# =================================================================================================
import re
_np = sum(r['verdict'] == 'PASS' for r in REG) + 1          # + this claim, which must itself pass
_nf = sum(r['verdict'] == 'FAIL' for r in REG)
_nr = sum(r['verdict'] == 'RECORDED' for r in REG)
_docs = sorted({*DATA.glob('*.md'), *DATA.parent.glob('*.md'), *(DATA.parent / 'docs').glob('*.md')} - {DATA / 'CLAIMS.md', DATA.parent / 'CLAIMS.md'})
_stale = []
_nt = len(REG) + 1                                            # + this claim
def _current_part(f):
    """The part of a document that describes the CURRENT register. Older CHANGELOG entries and the AUDIT
    sections of earlier releases record the counts of their own day, which stay true as history."""
    t = f.read_text(encoding='utf-8')
    if f.name == 'CHANGELOG.md':
        heads = [m.start() for m in re.finditer(r'^## ', t, flags=re.M)]
        return t[:heads[1]] if len(heads) > 1 else t
    if f.name == 'AUDIT.md':
        m = re.search(r'^## 6\. ', t, flags=re.M)
        return t[m.start():] if m else ''
    return t


for f in _docs:
    # v3.0 (finding R7): the TOTAL that may follow ("... RECORDED** of 117") is checked too.
    for m in re.finditer(r'(\d+) PASS, (\d+) FAIL, (\d+) RECORDED(?:\*\*)?(?:[ ,]*(?:of|out of) (\d+))?', _current_part(f)):
        if tuple(map(int, m.groups()[:3])) != (_np, _nf, _nr) or (m.group(4) and int(m.group(4)) != _nt):
            _stale.append(f'{f.name}: {m.group(0)}')
claim('DOC-01', 'every document', 'Each statement of the register\'s counts ("N PASS, M FAIL, K RECORDED", and "of N" where given) in the documentation matches this run (CHANGELOG: its latest entry; AUDIT: §6)',
      True, not _stale, note=('stale: ' + '; '.join(_stale)) if _stale else f'{len(_docs)} documents scanned')

# =================================================================================================
# Report
# =================================================================================================
reg = pd.DataFrame(REG)
n_pass, n_fail, n_rec = (reg.verdict == 'PASS').sum(), (reg.verdict == 'FAIL').sum(), (reg.verdict == 'RECORDED').sum()
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 70); pd.set_option('display.max_rows', 200)
print(f'data folder: {DATA}')
print(reg[['id', 'verdict', 'documented', 'computed', 'statement']].to_string(index=False))
print(f'\nCLAIMS: {n_pass} PASS, {n_fail} FAIL, {n_rec} RECORDED (not recomputable from the files) of {len(reg)}')
if n_fail:
    print('FAILED:', ', '.join(reg.loc[reg.verdict == 'FAIL', 'id']))

if args.markdown:
    def esc(s):
        return str(s).replace('|', '\\|')
    lines = [
        '# Claims register: every number in the documentation, recomputed',
        '',
        '*Generated by `verify_bolivia343_claims.py`; do not edit by hand. Regenerate it after any change to',
        'the data or to a number in the documentation:*',
        '- *build pipeline:* `python verify_bolivia343_claims.py --markdown viirs-like-via-bolivia343-boundaries/CLAIMS.md`',
        '- *data package:* `python code/verify_bolivia343_claims.py --markdown CLAIMS.md`',
        '',
        '**Scope.** Every number stated in `METHODS.md`, `DATA_GUIDE.md`, `QUALITY.md`, `AUDIT.md`,',
        '`CHANGELOG.md`, the validation notebook\'s narrative, the pipeline README §13 and the numeric Stata notes',
        '(DOC-02), plus the headline counts of the anomaly notebook and the worked rows of the courseware',
        '(README §5.1, EXERCISES E2/E8/E9). **Not covered:**',
        'the rest of the anomaly notebook\'s narrative (checked against its own printed outputs when it was',
        'written, 2026-12-02); the live Earth Engine measurements recorded in the pipeline README §2.6/§7',
        '(TRY IT runs); `PRIMER.md`. A new number in a covered document needs a new claim here.',
        '',
        f'**Result: {n_pass} PASS, {n_fail} FAIL, {n_rec} RECORDED, of {len(reg)} claims.**',
        '',
        '- **PASS:** recomputed from the shipped data files, and it rounds to the documented value.',
        '- **FAIL:** it does not; the documentation or the data must be corrected.',
        '- **RECORDED:** measured in Earth Engine or taken from an external source, so it cannot be',
        '  recomputed from the files; the last column says where it was measured.',
        '',
        '"documented" is the value as printed in the documents; "recomputed" is this script\'s value.',
        'Tolerances are the documented rounding unless the note says otherwise.',
        '',
        '| id | verdict | statement | documented | recomputed | stated in | note / source |',
        '|---|---|---|---|---|---|---|',
    ]
    for r in REG:
        lines.append('| ' + ' | '.join(esc(r[k]) for k in ['id', 'verdict', 'statement', 'documented', 'computed', 'docs', 'note']) + ' |')
    Path(args.markdown).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('wrote', args.markdown)

sys.exit(1 if n_fail else 0)
