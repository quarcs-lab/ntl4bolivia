"""Seam-bridge candidates and their pre-registered tests (AUDIT.md §6.2, PR6, amendments 1 and 3). v3.0.

The 2011→2012 seam joins a DMSP-based reconstruction (1992–2011) to VIIRS (2012–2024). This script
tries to bridge total light (ntl_sum) across it with Chiovelli et al.'s (2026) harmonized DMSP series D
(`dmsp_like_econ`, DMSP-based through 2013), and decides by the bars fixed BEFORE it ran:
  T1  out-of-sample mapping: g (ln VIIRS on ln D across units, fitted in 2013) must predict 2012
  T2  on held-out units, cross-seam changes 2001→2013 must correlate better with census changes
      (electricity access, asset index) than the raw series, by a paired-bootstrap CI above 0
  T3  placebo: the same procedure at a pseudo-seam (2002) inside the reconstruction moves the
      dimmest-to-fourth-quintile gradient of the 2001→2003 change by less than 0.10
Candidates: BR1 unit factor; BR2 factor per 2011 brightness quintile; BR3 BR1 shrunk toward
brightness x department means (empirical Bayes). A candidate ships only if it passes all three.

Inputs (pipeline folder): the panel CSV twin (run on v2.1 when the rule was applied; re-run on the shipped
v3.0 twin for the shipped report), the D6 diagnostic, the census benchmarks and asset index.
Outputs: <out>/bolivia343_seam_bridge_tests.json, and <out>/bolivia343_seam_bridge.csv if a
candidate passes. Deterministic (seed 20261202).

Usage: python tools/build_seam_bridge.py [data folder] [out folder]
Author: Carlos Mendez (Nagoya University), 2026 — v3.0 audit tooling.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(sys.argv[1] if len(sys.argv) > 1 else 'viirs-like-via-bolivia343-boundaries')
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else DATA)
DIAG = Path('inputs/ee_diagnostics/diag_v3_bolivia343_D6_dmsplike.csv')
SEED, B_BOOT = 20261202, 2000
PRE, POST = (2010, 2011), 2013          # anchors (amendment 3)
PPRE, PPOST = (2000, 2001), 2003        # placebo anchors

pan = pd.read_csv(DATA / 'ntl_popw_bolivia343_annual_panel_full.csv', float_precision='round_trip',
                  dtype={'geo_id': str, 'ine_mun_id': str})
D6 = pd.read_csv(DIAG, float_precision='round_trip', dtype={'geo_id': str, 'ine_mun_id': str})
cb = pd.read_csv(DATA / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str, 'ine_mun_id': str})
ab = pd.read_csv(DATA / 'bolivia343_census_assets.csv', dtype={'geo_id': str, 'ine_mun_id': str})

S = pan.pivot(index='geo_id', columns='year', values='ntl_sum')           # Cheng total light
D = D6.pivot(index='geo_id', columns='year', values='dl_sum').reindex(S.index)
info = pan[pan.year == 2011].set_index('geo_id')[['dept', 'ntl_pw_mean', 'area_ea_km2']]
info['q11'] = pd.qcut(info.ntl_pw_mean.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
info['q01'] = pd.qcut(pan[pan.year == 2001].set_index('geo_id').ntl_pw_mean.rank(method='first'), 5,
                      labels=[1, 2, 3, 4, 5]).astype(int)

# Department-stratified random half: selection vs held-out (amendment 3)
rng = np.random.default_rng(SEED)
half = {}
for dept, g in info.groupby('dept'):
    ids = np.array(sorted(g.index))
    rng.shuffle(ids)
    k = len(ids) // 2
    half.update({i: 'select' for i in ids[:k]}); half.update({i: 'holdout' for i in ids[k:]})
info['half'] = pd.Series(half)


def lg(x):
    return np.log(x.where(x > 0))


lS, lD = lg(S), lg(D)
rec_pre = lg(S[list(PRE)].mean(axis=1))
d_pre = lg(D[list(PRE)].mean(axis=1))
bridgeable = rec_pre.notna() & lS[POST].notna() & d_pre.notna() & lD[POST].notna()
sel = info.half.eq('select')


def fit_g(year, mask):
    ok = mask & lS[year].notna() & lD[year].notna()
    X = np.c_[np.ones(ok.sum()), lD.loc[ok, year]]
    coef = np.linalg.lstsq(X, lS.loc[ok, year], rcond=None)[0]
    pred = X @ coef
    r2 = 1 - ((lS.loc[ok, year] - pred) ** 2).sum() / ((lS.loc[ok, year] - lS.loc[ok, year].mean()) ** 2).sum()
    return coef, float(r2), int(ok.sum())


# ---- T1: out-of-sample mapping ---------------------------------------------------------------
(a13, b13), r2_13, n13 = fit_g(POST, sel)
ho = info.half.eq('holdout') & lS[2012].notna() & lD[2012].notna()
pred12 = a13 + b13 * lD.loc[ho, 2012]
obs12 = lS.loc[ho, 2012]
r2_12 = float(1 - ((obs12 - pred12) ** 2).sum() / ((obs12 - obs12.mean()) ** 2).sum())
slope12 = float(np.polyfit(pred12, obs12, 1)[0])
T1 = dict(g_2013=[float(a13), float(b13)], r2_2013_select=r2_13, n_2013=n13, r2_2012_holdout=r2_12,
          slope_2012_holdout=slope12, n_2012=int(ho.sum()),
          passed=bool(r2_12 >= r2_13 - 0.10 and 0.8 <= slope12 <= 1.2))

# ---- candidate factors (ln k): the reconstruction shifted so its cross-seam change = b * Δln D
theta = (lS[POST] - rec_pre) - b13 * (lD[POST] - d_pre)          # BR1, defined where bridgeable
theta = theta.where(bridgeable)
br2 = theta[sel].groupby(info.q11[sel]).median()                  # BR2, from the selection half
theta2 = info.q11.map(br2)


def noise_var(i):
    dr = lS.loc[i, 2003:2011].diff().dropna(); dv = lS.loc[i, 2014:2024].diff().dropna()
    dd = lD.loc[i, 2003:2013].diff().dropna()
    v = lambda s: float(np.var(s, ddof=1)) if len(s) > 2 else np.nan
    return v(dr) / 4 + v(dv) / 2 + b13 ** 2 * 0.75 * v(dd)


sig2 = pd.Series({i: noise_var(i) for i in theta.index[theta.notna()]})
cell = info.q11.astype(str) + '|' + info.dept
mu_cell = theta[sel].groupby(cell[sel]).mean()
mu_q = theta[sel].groupby(info.q11[sel]).mean()
mu = cell.map(mu_cell).fillna(info.q11.map(mu_q))
tau2 = max(float(np.nanvar((theta - mu)[sel & theta.notna()], ddof=1) - np.nanmean(sig2[sel[sig2.index]])), 0.01)
w = tau2 / (tau2 + sig2.reindex(theta.index))
theta3 = (mu + w * (theta - mu)).where(theta.notna())
se3 = np.sqrt(1 / (1 / tau2 + 1 / sig2.reindex(theta.index))).where(theta.notna())

# ---- T2: benchmarks on held-out units ------------------------------------------------------------
c01 = cb[cb.census_year == 2001].set_index('geo_id'); c12 = cb[cb.census_year == 2012].set_index('geo_id')
a01 = ab[ab.census_year == 2001].set_index('geo_id'); a12 = ab[ab.census_year == 2012].set_index('geo_id')
Z = pd.DataFrame({'d_elec': c12.elec_rate - c01.elec_rate, 'd_asset': a12.asset_index - a01.asset_index,
                  'elec01': c01.elec_rate, 'l01': lS[2001], 'lpop': np.log(c12.pop_census),
                  'larea': np.log(info.area_ea_km2)})


def partial_r(y, x, C):
    Cm = np.c_[np.ones(len(C)), C]
    ry = y - Cm @ np.linalg.lstsq(Cm, y, rcond=None)[0]
    rx = x - Cm @ np.linalg.lstsq(Cm, x, rcond=None)[0]
    return float(np.corrcoef(ry, rx)[0, 1])


def t2(thet):
    raw = lS[POST] - lS[2001]
    brg = raw - thet
    m = info.half.eq('holdout') & thet.notna() & raw.notna() & Z.notna().all(axis=1)
    out = {'n': int(m.sum())}
    idx = np.flatnonzero(m.values)
    ok_all = True
    for b in ('d_elec', 'd_asset'):
        C = Z.loc[m, ['elec01', 'l01', 'lpop', 'larea']].values
        y = Z.loc[m, b].values; xr = raw[m].values; xb = brg[m].values
        pr, pb = partial_r(y, xr, C), partial_r(y, xb, C)
        r = np.random.default_rng(SEED)
        diffs = []
        for _ in range(B_BOOT):
            k = r.integers(0, len(y), len(y))
            diffs.append(partial_r(y[k], xb[k], C[k]) - partial_r(y[k], xr[k], C[k]))
        lo, hi = np.percentile(diffs, [2.5, 97.5])
        out[b] = dict(partial_r_raw=pr, partial_r_bridged=pb, diff_ci=[float(lo), float(hi)])
        ok_all &= lo > 0
    out['passed'] = bool(ok_all)
    return out


# ---- T3: placebo at a pseudo-seam inside the reconstruction -------------------------------------------
(ap, bp), _, _ = fit_g(PPOST, sel)
rp = lg(S[list(PPRE)].mean(axis=1)); dp = lg(D[list(PPRE)].mean(axis=1))
thp = ((lS[PPOST] - rp) - bp * (lD[PPOST] - dp)).where(rp.notna() & lS[PPOST].notna() & dp.notna() & lD[PPOST].notna())


def gradient(change, q):
    g = change.groupby(q).median()
    return float(g.loc[1] - g.loc[4]) if (1 in g.index and 4 in g.index) else float('nan')


def t3(kind):
    raw = lS[PPOST] - lS[2001]
    if kind == 'BR2':
        th = info.q01.map(thp[sel].groupby(info.q01[sel]).median())
    else:
        th = thp
    m = info.half.eq('holdout') & th.notna() & raw.notna()
    g0 = gradient(raw[m], info.q01[m]); g1 = gradient((raw - th)[m], info.q01[m])
    return dict(gradient_raw=g0, gradient_placebo=g1, shift=abs(g1 - g0), passed=bool(abs(g1 - g0) < 0.10))


# Seam signature for information (not a test): the Q1-Q4 gradient of the 2011→2013 change
def seam_gradient(thet):
    ch = (lS[POST] - lS[2011]) - (0 if thet is None else thet.reindex(lS.index))   # bridged = raw - ln k
    m = ch.notna() & info.half.eq('holdout')
    return gradient(ch[m], info.q11[m])


report = dict(seed=SEED, anchors=dict(pre=PRE, post=POST), bridgeable_units=int(bridgeable.sum()),
              halves={k: int(v) for k, v in info.half.value_counts().items()}, T1=T1,
              tau2=tau2, seam_gradient_raw=seam_gradient(None), candidates={})
for name, th in (('BR1', theta), ('BR2', theta2), ('BR3', theta3)):
    res = dict(T1=T1['passed'], T2=t2(th), T3=t3(name),
               seam_gradient_bridged=seam_gradient(th), n_units=int(th.notna().sum()),
               units_by_q11=th.notna().groupby(info.q11).sum().astype(int).to_dict())
    res['passed'] = bool(res['T1'] and res['T2']['passed'] and res['T3']['passed'])
    report['candidates'][name] = res
winners = [k for k, v in report['candidates'].items() if v['passed']]
report['decision'] = (f'ship {winners[0]}' if winners else
                      'no candidate passes all three tests: document, ship no bridge (owner rule)')
OUT.mkdir(parents=True, exist_ok=True)


def _strict(o):
    """Strict JSON: an undefined statistic (NaN) is written as null, never as the non-standard NaN token."""
    if isinstance(o, dict):
        return {k: _strict(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_strict(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return None if np.isnan(o) else float(o)
    if isinstance(o, (np.integer, np.bool_)):
        return o.item()
    return o


(OUT / 'bolivia343_seam_bridge_tests.json').write_text(json.dumps(_strict(report), indent=2, allow_nan=False) + '\n')
if winners:
    th = {'BR1': theta, 'BR2': theta2, 'BR3': theta3}[winners[0]]
    se = se3 if winners[0] == 'BR3' else pd.Series(np.nan, index=th.index)
    rows = []
    for t in range(1992, 2012):
        rows.append(pd.DataFrame({'geo_id': S.index, 'year': t, 'ln_factor': th.values, 'ln_factor_se': se.values,
                                  'ntl_sum_bridged': (S[t] * np.exp(th)).values}))
    pd.concat(rows).to_csv(OUT / 'bolivia343_seam_bridge.csv', index=False, float_format='%.10g')
print(json.dumps({'T1': T1, 'decision': report['decision'],
                  'per_candidate': {k: dict(T2=v['T2']['passed'], T3=v['T3']['passed'],
                                            seam_grad=round(v['seam_gradient_bridged'], 3))
                                    for k, v in report['candidates'].items()},
                  'seam_gradient_raw': round(report['seam_gradient_raw'], 3)}, indent=1, default=float))
