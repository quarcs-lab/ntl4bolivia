"""PT2 (the 2013->2014 switch) and PT3 (2009-2010) of the DMSP-like panel: AUDIT.md §1.3-§1.4 as amended
by §1.7 (amendment 1), frozen in gee commit 87a6573 before this script ran.

Two clarifications, written down before the first run (AUDIT.md §1.8, deviation log):
  (c1) PT3: a statistic "qualifies" when EITHER of its two versions (the median over the fixed sample of
       units, or the ln of the national total) lies outside its prediction interval in the artifact's
       direction (dip09 below, step10 above, spike10 either side).
  (c2) F2's census test uses the same 98.3 % CI as PT2-T2 (the stricter reading of "the same test").
A third, written down after the first run and before any output of it was used (deviation log):
  (c3) "Units with any pixel >= 55 DN" (amendment 1 item 2, reported separately, never deciding) = units
       whose maximum DN is >= 55 in some year 2007-2012, the years the PT3 statistics use. No exported table
       holds that maximum, so it comes from the print-only probe tools/ee_probe_dmsplike_max55.js.
And a fourth, from the independent cold read (deviation log):
  (c4) The rule's text defines "bridgeable" by D alone; the code also requires the yardstick C > 0 in the four
       anchor years, because the bridge factor needs C's change. That drops one unit (Mapiri). The gate on the
       186 units the text defines is reported beside the decision, with the tercile medians behind the gap.

PT2, in order: the detection gate; T1 (a precondition); candidates BR3, BR2, BR1 tried in that order on
T2 (all bridgeable units; province-cluster paired bootstrap, 98.3 % CI above 0 for both benchmarks) and
T3 (pseudo-switch 2019->2020); the first that passes all ships as extra columns.
PT3: dip09 / step10 / spike10 against prediction intervals of placebo years, on this series alone; the
VIIRS-like reconstruction (yardstick C) only attributes ("specific to D" vs "shared"); F1 / F2 as amended.

Inputs (DMSP-like pipeline folder): the panel CSV, the census benchmarks and asset index, the yardsticks
inputs/yardsticks/viirs_like_v31_ntl.csv (C) and inputs/ee_diagnostics/diag_dmsplike_bolivia343_V_vnl.csv (V).
Outputs: <data>/bolivia343_dmsplike_seam_tests.json, and the extra-column CSVs of any candidate that passes.
Deterministic (seed 20261202, the VIIRS-like audit's halves).

Usage: python tools/build_seam_tests_dmsplike.py [data folder]
Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like audit tooling.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA = Path(sys.argv[1] if len(sys.argv) > 1 else 'dmsp-like-via-bolivia343-boundaries')
SEED, B_BOOT, CI_T2 = 20261202, 2000, 0.983
PLACEBO_PAIRS = [(2005, 2006), (2006, 2007), (2007, 2008), (2011, 2012), (2012, 2013),
                 (2014, 2015), (2015, 2016), (2017, 2018), (2018, 2019)]

pan = pd.read_csv(DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.csv', float_precision='round_trip',
                  dtype={'geo_id': str, 'ine_mun_id': str})
C = pd.read_csv('inputs/yardsticks/viirs_like_v31_ntl.csv', float_precision='round_trip', dtype={'geo_id': str})
V = pd.read_csv('inputs/ee_diagnostics/diag_dmsplike_bolivia343_V_vnl.csv', float_precision='round_trip',
                dtype={'geo_id': str})
cb = pd.read_csv(DATA / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str})
ab = pd.read_csv(DATA / 'bolivia343_census_assets.csv', dtype={'geo_id': str})

D = pan.pivot(index='geo_id', columns='year', values='Sum_NTL')               # this series, DN
PW = pan.pivot(index='geo_id', columns='year', values='PWMean_NTL')
Y = C.pivot(index='geo_id', columns='year', values='ntl_sum').reindex(D.index)  # yardstick C, nW
YV = V.pivot(index='geo_id', columns='year', values='v_avg_masked').reindex(D.index)
info = pan[pan.year == 2013].set_index('geo_id')[['dept', 'ine_mun_id', 'AreaEA_km2']]
info['prov'] = info.ine_mun_id.str[:4]
assert len(info) == 343 and len(D.columns) == 33

# Department-stratified random half (the VIIRS-like audit's procedure and seed: the same halves)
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


def pi(vals, level=0.95):
    v = np.asarray([x for x in vals if np.isfinite(x)], float)
    k = len(v)
    m, s = v.mean(), v.std(ddof=1)
    h = stats.t.ppf(0.5 + level / 2, k - 1) * s * math.sqrt(1 + 1 / k)
    return {'k': k, 'mean': m, 'sd': s, 'lo': m - h, 'hi': m + h}


def resid(v, X):
    Z = np.column_stack([np.ones(len(v)), X]) if X is not None and X.size else np.ones((len(v), 1))
    beta, *_ = np.linalg.lstsq(Z, v, rcond=None)
    return v - Z @ beta


def partial_r(y, x, X):
    ry, rx = resid(y, X), resid(x, X)
    return float(np.corrcoef(ry, rx)[0, 1])


def cluster_boot_diff(y, x_raw, x_new, X, groups, level, seed):
    """Province-cluster paired bootstrap of partial r(new) - partial r(raw): point, CI, draws used."""
    r = np.random.default_rng(seed)
    uniq = np.unique(groups)
    idx_by = {g: np.flatnonzero(groups == g) for g in uniq}
    diffs = []
    for _ in range(B_BOOT):
        pick = r.choice(uniq, size=len(uniq), replace=True)
        ii = np.concatenate([idx_by[g] for g in pick])
        try:
            diffs.append(partial_r(y[ii], x_new[ii], X[ii]) - partial_r(y[ii], x_raw[ii], X[ii]))
        except Exception:
            continue
    diffs = np.asarray([d for d in diffs if np.isfinite(d)])
    a = (1 - level) / 2
    return {'diff': partial_r(y, x_new, X) - partial_r(y, x_raw, X), 'r_raw': partial_r(y, x_raw, X),
            'r_new': partial_r(y, x_new, X), 'ci': [float(np.quantile(diffs, a)), float(np.quantile(diffs, 1 - a))],
            'draws': int(len(diffs))}


def ols(y, x):
    b, a = np.polyfit(x, y, 1)
    pred = a + b * x
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return a, b, float(r2)


report = {'rules': 'AUDIT.md §1.3-§1.4 as amended by §1.7, frozen in gee commit 87a6573',
          'clarifications': ['c1: a PT3 statistic qualifies when either version is outside its PI in the artifact direction',
                             'c2: F2 census test at the 98.3 % CI, as PT2-T2',
                             'c3: "units with any pixel >= 55 DN" (amendment 1 item 2) = max DN >= 55 in some year 2007-2012, from a print-only probe; reported only',
                             'c4: bridgeable also requires the yardstick C > 0 in the anchors (the factor needs its change); the gate on the D-only sample of the rule text is reported beside'],
          'seed': SEED, 'bootstrap_draws': B_BOOT}

# ===================================================================== PT2: the 2013 -> 2014 switch
lD, lY = lg(D), lg(Y)
pre, post = [2012, 2013], [2014, 2015]
bridge_ok = (D[pre + post] > 0).all(axis=1) & (Y[pre + post] > 0).all(axis=1)
br = bridge_ok[bridge_ok].index                     # D.index order (sorted geo_id)
pw13 = PW[2013]
pt2 = {'n_bridgeable': int(len(br)), 'n_units': 343}

# --- detection gate (item 10): median change and dim-bright tercile gap, against the placebo pairs
def pair_change(a, b, units):
    u = [i for i in units if D.at[i, a] > 0 and D.at[i, b] > 0]
    return (lD.loc[u, b] - lD.loc[u, a])

terc = pd.qcut(((lD.loc[br, 2012] + lD.loc[br, 2013]) / 2).rank(method='first'), 3, labels=[1, 2, 3]).astype(int)
def gap(chg):
    t = terc.reindex(chg.index)
    return float(chg[t == 1].median() - chg[t == 3].median())

sw = pair_change(2013, 2014, br)
pl_med = [float(pair_change(a, b, br).median()) for a, b in PLACEBO_PAIRS]
pl_gap = [gap(pair_change(a, b, br)) for a, b in PLACEBO_PAIRS]
det = {'median_change': float(sw.median()), 'median_pi': pi(pl_med), 'gap_dim_minus_bright': gap(sw),
       'gap_pi': pi(pl_gap), 'placebo_medians': pl_med, 'placebo_gaps': pl_gap}
det['median_outside'] = not (det['median_pi']['lo'] <= det['median_change'] <= det['median_pi']['hi'])
det['gap_outside'] = not (det['gap_pi']['lo'] <= det['gap_dim_minus_bright'] <= det['gap_pi']['hi'])
det['detected'] = bool(det['median_outside'] or det['gap_outside'])
# V, reported beside (secondary): the median 2013->2014 change of EOG's own masked annual
vv = lg(YV)
det['V_median_change_2013_2014'] = float((vv.loc[br, 2014] - vv.loc[br, 2013]).median())
det['C_median_change_2013_2014'] = float((lY.loc[br, 2014] - lY.loc[br, 2013]).median())
pt2['detection'] = det

# REPORTED, never deciding (added after the independent cold read; AUDIT §1.8, deviation log):
# (a) the tercile medians behind the gap: the national total is continuous, but unit totals are not;
# (b) a sensitivity, NOT pre-registered: the gap's interval without its widest placebo pair (2005->2006);
# (c) clarification c4: the rule's text defines "bridgeable" by D alone (D > 0 in all four anchor years), but the
#     bridge factor needs the yardstick's change too, so the code also requires C > 0. The gate on the units
#     the text defines is reported beside the decision.
t_sw = terc.reindex(sw.index)
det['tercile_medians'] = {int(k): float(sw[t_sw == k].median()) for k in (1, 2, 3)}
_w = int(np.argmax(np.abs(np.asarray(pl_gap) - np.mean(pl_gap))))
det['sensitivity_gap_pi_without_widest_placebo'] = {'dropped_pair': list(PLACEBO_PAIRS[_w]),
                                                    'pi': pi([g for i, g in enumerate(pl_gap) if i != _w])}
brD = (D[pre + post] > 0).all(axis=1)
brD = brD[brD].index
tD = pd.qcut(((lD.loc[brD, 2012] + lD.loc[brD, 2013]) / 2).rank(method='first'), 3, labels=[1, 2, 3]).astype(int)
def _gapD(chg):
    t = tD.reindex(chg.index)
    return float(chg[t == 1].median() - chg[t == 3].median())
swD = pair_change(2013, 2014, brD)
dD = {'n_units': int(len(brD)), 'dropped_by_the_yardstick_condition': sorted(set(brD) - set(br)),
      'median_change': float(swD.median()), 'median_pi': pi([float(pair_change(a, b, brD).median()) for a, b in PLACEBO_PAIRS]),
      'gap_dim_minus_bright': _gapD(swD), 'gap_pi': pi([_gapD(pair_change(a, b, brD)) for a, b in PLACEBO_PAIRS])}
dD['detected'] = bool(not (dD['median_pi']['lo'] <= dD['median_change'] <= dD['median_pi']['hi'])
                      or not (dD['gap_pi']['lo'] <= dD['gap_dim_minus_bright'] <= dD['gap_pi']['hi']))
pt2['detection_rule_text_sample'] = dD

sel = [i for i in br if info.at[i, 'half'] == 'select']
hold = [i for i in br if info.at[i, 'half'] == 'holdout']

# --- g and T1 (a precondition)
s13 = [i for i in info.index if info.at[i, 'half'] == 'select' and D.at[i, 2013] > 0 and Y.at[i, 2013] > 0]
a13, b13, r2_sel13 = ols(lD.loc[s13, 2013].values, lY.loc[s13, 2013].values)
h13 = [i for i in info.index if info.at[i, 'half'] == 'holdout' and D.at[i, 2013] > 0 and Y.at[i, 2013] > 0]
h12 = [i for i in info.index if info.at[i, 'half'] == 'holdout' and D.at[i, 2012] > 0 and Y.at[i, 2012] > 0]
def r2_slope(units, year):
    obs = lD.loc[units, year].values
    prd = a13 + b13 * lY.loc[units, year].values
    r2 = 1 - ((obs - prd) ** 2).sum() / ((obs - obs.mean()) ** 2).sum()
    slope = float(np.polyfit(prd, obs, 1)[0])
    return float(r2), slope
r2_h13, sl_h13 = r2_slope(h13, 2013)
r2_h12, sl_h12 = r2_slope(h12, 2012)
# g fitted only above the lowest ln Y at which every unit is lit (reported)
ys = Y[2013][Y[2013] > 0].sort_values()
dark = ys.index[D.loc[ys.index, 2013] <= 0]
ystar = float(ys[ys > ys[dark].max()].min()) if len(dark) else float(ys.min())
s13b = [i for i in s13 if Y.at[i, 2013] >= ystar]
_, b13_lit, _ = ols(lD.loc[s13b, 2013].values, lY.loc[s13b, 2013].values)
t1 = {'b': b13, 'a': a13, 'r2_selection_2013': r2_sel13, 'r2_holdout_2013': r2_h13, 'r2_holdout_2012': r2_h12,
      'slope_holdout_2012': sl_h12, 'n_sel': len(s13), 'n_hold_2012': len(h12),
      'b_above_full_lit_floor': b13_lit, 'y_full_lit_floor_nW': ystar, 'n_above_floor': len(s13b)}
t1['pass'] = bool(r2_h12 >= r2_h13 - 0.10 and 0.8 <= sl_h12 <= 1.2)
pt2['T1'] = t1

# --- candidate factors
dlnD = (lD.loc[br, post].mean(axis=1) - lD.loc[br, pre].mean(axis=1))
dlnY = (lY.loc[br, post].mean(axis=1) - lY.loc[br, pre].mean(axis=1))
lnf1 = b13 * dlnY - dlnD                                                     # BR1
q13 = pd.qcut(pw13.loc[br].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
qmed = lnf1.loc[sel].groupby(q13.loc[sel]).median()
lnf2 = q13.map(qmed)                                                         # BR2
# BR3: empirical Bayes toward brightness quintile x department means (selection half); noise (item 9)
def v_changes(frame, pairs, units):
    ch = pd.concat([frame.loc[units, b] - frame.loc[units, a] for a, b in pairs], axis=1)
    return ch.var(axis=1, ddof=1)
vD_dmsp = v_changes(lD, [(2003, 2004), (2004, 2005), (2005, 2006), (2006, 2007), (2007, 2008),
                         (2011, 2012), (2012, 2013)], br)
vD_viirs = v_changes(lD, [(2014, 2015), (2015, 2016), (2017, 2018), (2018, 2019)], br)
vY = v_changes(lY, [(2013, 2014), (2014, 2015), (2015, 2016), (2017, 2018), (2018, 2019)], br)
sig2 = 0.25 * vD_dmsp + 0.25 * vD_viirs + 0.5 * b13 ** 2 * vY
cell = q13.astype(str) + '|' + info.loc[br, 'dept']
sig2 = sig2.fillna(sig2.groupby(cell).transform('median')).fillna(sig2.median())
mu = lnf1.loc[sel].groupby(cell.loc[sel]).mean()
mu_q = lnf1.loc[sel].groupby(q13.loc[sel]).mean()
mu_u = cell.map(mu).fillna(q13.map(mu_q))
tau2 = max(float(lnf1.loc[sel].sub(mu_u.loc[sel]).var(ddof=1) - sig2.loc[sel].mean()), 0.0)
w = tau2 / (tau2 + sig2) if tau2 > 0 else sig2 * 0
lnf3 = w * lnf1 + (1 - w) * mu_u
se = {'BR1': np.sqrt(sig2), 'BR3': np.sqrt(1 / (1 / max(tau2, 1e-12) + 1 / sig2)) if tau2 > 0 else np.sqrt(sig2) * 0}
bse = {}
rr = np.random.default_rng(SEED + 1)
for q in range(1, 6):
    xs = lnf1.loc[[i for i in sel if q13.at[i] == q]].values
    bs = [np.median(rr.choice(xs, len(xs), replace=True)) for _ in range(500)]
    bse[q] = float(np.std(bs, ddof=1))
se['BR2'] = q13.map(bse)
pt2['factors'] = {'tau2': tau2, 'quintile_medians_BR2': {int(k): float(v) for k, v in qmed.items()},
                  'lnf_BR1_median': float(lnf1.median()), 'lnf_BR3_median': float(lnf3.median())}
CANDS = {'BR3': lnf3, 'BR2': lnf2, 'BR1': lnf1}

# --- T2: all bridgeable units, 2012-13 -> 2023-24, against census 2012 -> 2024
el = cb.pivot(index='geo_id', columns='census_year', values='elec_rate').reindex(D.index)
pc = cb.pivot(index='geo_id', columns='census_year', values='pop_census').reindex(D.index)
ai = ab.pivot(index='geo_id', columns='census_year', values='asset_index').reindex(D.index)
end_ok = [i for i in br if D.at[i, 2023] > 0 and D.at[i, 2024] > 0]
raw_chg = lD.loc[end_ok, [2023, 2024]].mean(axis=1) - lD.loc[end_ok, pre].mean(axis=1)
grp = info.loc[end_ok, 'prov'].values
lnpop = np.log(pc.loc[end_ok, 2012].values)
lnarea = np.log(info.loc[end_ok, 'AreaEA_km2'].values)
lnlight0 = lD.loc[end_ok, pre].mean(axis=1).values
def t2_for(lnf, units=end_ok, tag='all'):
    out = {}
    for k, (y0, y1) in {'electricity': (el[2012], el[2024]), 'assets': (ai[2012], ai[2024])}.items():
        y = (y1 - y0).loc[units].values
        X = np.column_stack([y0.loc[units].values, np.log(pc.loc[units, 2012].values),
                             np.log(info.loc[units, 'AreaEA_km2'].values)])
        xr = raw_chg.loc[units].values
        xn = xr + lnf.loc[units].values
        res = cluster_boot_diff(y, xr, xn, X, info.loc[units, 'prov'].values, CI_T2, SEED + 7)
        X2 = np.column_stack([X, lD.loc[units, pre].mean(axis=1).values])     # reported, not deciding
        res['diff_netting_initial_light'] = partial_r(y, xn, X2) - partial_r(y, xr, X2)
        out[k] = res
    out['pass'] = bool(all(out[k]['ci'][0] > 0 for k in ('electricity', 'assets')))
    out['n'] = len(units)
    return out

# --- T3: pseudo-switch 2019 -> 2020 (item 4)
def t3_for(name):
    u3 = [i for i in info.index if (D.loc[i, [2018, 2019, 2020, 2021]] > 0).all() and (Y.loc[i, [2018, 2019, 2020, 2021]] > 0).all()]
    m1819 = D.loc[u3, [2018, 2019]].mean(axis=1)
    q3 = pd.qcut(m1819.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    s3 = [i for i in u3 if info.at[i, 'half'] == 'select' and D.at[i, 2019] > 0 and Y.at[i, 2019] > 0]
    a19, b19, _ = ols(lD.loc[s3, 2019].values, lY.loc[s3, 2019].values)
    dD = lD.loc[u3, [2020, 2021]].mean(axis=1) - lD.loc[u3, [2018, 2019]].mean(axis=1)
    dY = lY.loc[u3, [2020, 2021]].mean(axis=1) - lY.loc[u3, [2018, 2019]].mean(axis=1)
    f1 = b19 * dY - dD
    sel3 = [i for i in u3 if info.at[i, 'half'] == 'select']
    if name == 'BR1':
        f = f1
    elif name == 'BR2':
        f = q3.map(f1.loc[sel3].groupby(q3.loc[sel3]).median())
    else:
        cell3 = q3.astype(str) + '|' + info.loc[u3, 'dept']
        s2 = sig2.reindex(u3).fillna(sig2.median())
        mu3 = cell3.map(f1.loc[sel3].groupby(cell3.loc[sel3]).mean()).fillna(q3.map(f1.loc[sel3].groupby(q3.loc[sel3]).mean()))
        t2_ = max(float(f1.loc[sel3].sub(mu3.loc[sel3]).var(ddof=1) - s2.loc[sel3].mean()), 0.0)
        ww = t2_ / (t2_ + s2) if t2_ > 0 else s2 * 0
        f = ww * f1 + (1 - ww) * mu3
    hold3 = [i for i in u3 if info.at[i, 'half'] == 'holdout']
    qh = q3.loc[hold3]
    nq1, nq4 = int((qh == 1).sum()), int((qh == 4).sum())
    if nq1 >= 15 and nq4 >= 15:
        lo_g, hi_g, how = (qh == 1), (qh == 4), 'quintiles Q1 vs Q4'
    else:
        t3q = pd.qcut(m1819.loc[hold3].rank(method='first'), 3, labels=[1, 2, 3]).astype(int)
        lo_g, hi_g, how = (t3q == 1), (t3q == 2), 'terciles bottom vs middle (fewer than 15 held-out units in Q1 or Q4)'
    raw = dD.loc[hold3]
    new = raw + f.loc[hold3]
    g_raw = float(raw[lo_g].median() - raw[hi_g].median())
    g_new = float(new[lo_g].median() - new[hi_g].median())
    return {'n_units': len(u3), 'n_holdout': len(hold3), 'groups': how, 'nq1_hold': nq1, 'nq4_hold': nq4,
            'b19': b19, 'gradient_raw': g_raw, 'gradient_bridged': g_new, 'shift': abs(g_new - g_raw),
            'pass': bool(abs(g_new - g_raw) < 0.10)}

pt2['candidates'] = {}
shipped = None
if det['detected'] and t1['pass']:
    for name in ['BR3', 'BR2', 'BR1']:
        rec = {'T2': t2_for(CANDS[name]), 'T2_holdout': t2_for(CANDS[name], [i for i in end_ok if info.at[i, 'half'] == 'holdout'], 'holdout'),
               'T3': t3_for(name)}
        rec['pass'] = bool(rec['T2']['pass'] and rec['T3']['pass'])
        pt2['candidates'][name] = rec
        if rec['pass']:
            shipped = name
            break
pt2['tested'] = bool(det['detected'] and t1['pass'])
pt2['shipped'] = shipped
if shipped:
    lnf = CANDS[shipped]
    rows = []
    for gid in D.index:
        ok = gid in lnf.index and np.isfinite(lnf.get(gid, np.nan))
        for yv in range(1992, 2025):
            raw = D.at[gid, yv]
            val = raw if yv <= 2013 else (raw * math.exp(lnf[gid]) if ok else np.nan)
            rows.append((gid, yv, val, math.exp(lnf[gid]) if ok else np.nan,
                         float(se[shipped].get(gid, np.nan)) if ok else np.nan, int(ok)))
    pd.DataFrame(rows, columns=['geo_id', 'year', 'ntl_sum_br', 'br_factor', 'br_factor_se_log', 'br_bridgeable']
                 ).to_csv(DATA / 'bolivia343_dmsplike_seam_bridge.csv', index=False, float_format='%.12g')
report['PT2'] = pt2

# ===================================================================== PT3: 2009 and 2010
fixed = [i for i in D.index if (D.loc[i, list(range(1992, 2014))] > 0).all()]
natD = np.log(D.sum(axis=0))
fixedC = [i for i in fixed if (Y.loc[i, list(range(1993, 2012))] > 0).all()]
natC = np.log(Y.sum(axis=0))

def stat(frame, units, nat, kind, y):
    if kind == 'dip':
        u = frame.loc[units, y] - 0.5 * (frame.loc[units, y - 2] + frame.loc[units, y - 1])
        n = nat[y] - 0.5 * (nat[y - 2] + nat[y - 1])
    elif kind == 'step':
        u = 0.5 * (frame.loc[units, y + 1] + frame.loc[units, y + 2]) - 0.5 * (frame.loc[units, y - 3] + frame.loc[units, y - 2])
        n = 0.5 * (nat[y + 1] + nat[y + 2]) - 0.5 * (nat[y - 3] + nat[y - 2])
    else:  # spike
        u = frame.loc[units, y] - 0.5 * (frame.loc[units, y + 1] + frame.loc[units, y + 2])
        n = nat[y] - 0.5 * (nat[y + 1] + nat[y + 2])
    return float(u.median()), float(n)

SPAN = {'dip': (-2, 0), 'step': (-3, 2), 'spike': (0, 2)}
TEST_YEAR = {'dip': 2009, 'step': 2010, 'spike': 2010}
def placebo_years(kind, lo, hi, avoid):
    a, b = SPAN[kind]
    return [y for y in range(1992, 2025) if y + a >= lo and y + b <= hi and not any(y + a <= z <= y + b for z in avoid)
            and y != TEST_YEAR[kind]]

pt3 = {'n_fixed_sample': len(fixed), 'n_fixed_sample_C': len(fixedC)}
for kind in ['dip', 'step', 'spike']:
    ty = TEST_YEAR[kind]
    yrs = placebo_years(kind, 1992, 2013, [2009, 2010])
    pm = [stat(lD, fixed, natD, kind, y) for y in yrs]
    tm, tn = stat(lD, fixed, natD, kind, ty)
    pim, pin = pi([p[0] for p in pm]), pi([p[1] for p in pm])
    if kind == 'dip':
        q_m, q_n = tm < pim['lo'], tn < pin['lo']
    elif kind == 'step':
        q_m, q_n = tm > pim['hi'], tn > pin['hi']
    else:
        q_m, q_n = not (pim['lo'] <= tm <= pim['hi']), not (pin['lo'] <= tn <= pin['hi'])
    rec = {'test_year': ty, 'placebo_years': yrs, 'median': tm, 'median_pi': pim, 'national': tn, 'national_pi': pin,
           'qualifies_median': bool(q_m), 'qualifies_national': bool(q_n), 'qualifies': bool(q_m or q_n)}
    # attribution with C (inside its own PI = "specific to D"); windows must end by 2011 and avoid 1992
    a, b = SPAN[kind]
    if ty + b <= 2011:
        yc = placebo_years(kind, 1993, 2011, [2009, 2010])
        pmc = [stat(lY, fixedC, natC, kind, y) for y in yc]
        cm, cn = stat(lY, fixedC, natC, kind, ty)
        pic_m, pic_n = pi([p[0] for p in pmc]), pi([p[1] for p in pmc])
        inside = (pic_m['lo'] <= cm <= pic_m['hi']) and (pic_n['lo'] <= cn <= pic_n['hi'])
        rec['C'] = {'placebo_years': yc, 'median': cm, 'median_pi': pic_m, 'national': cn, 'national_pi': pic_n,
                    'attribution': 'specific to D' if inside else 'shared with the common DMSP record'}
    else:
        rec['C'] = {'attribution': 'not evaluable (the yardstick window would cross its own 2011->2012 seam)'}
    pt3[kind] = rec

# Amendment 1 item 2, last bullet: units with any pixel >= 55 DN, the range the top-coding correction
# replaces, are REPORTED SEPARATELY; this never decides anything. The units come from the print-only probe
# tools/ee_probe_dmsplike_max55.js (clarification c3: "any pixel >= 55" = in some year 2007-2012, the years
# the three statistics use). Each group gets the same statistics against its own placebo intervals.
_mx = pd.read_csv(Path('inputs/ee_diagnostics/probe_dmsplike_bolivia343_max_2007_2012.csv'),
                  dtype={'geo_id': str}).set_index('geo_id').max_dn_2007_2012
assert set(_mx.index) == set(D.index), 'the probe must cover exactly the panel units'
_top = set(_mx.index[_mx >= 55])
pt3['top_coding_range'] = {'definition': 'max DN >= 55 in some year 2007-2012 (probe)', 'n_units': len(_top),
                           'units': sorted(_top)}
for grp, members in [('max_ge_55', _top), ('max_lt_55', set(D.index) - _top)]:
    fx = [i for i in fixed if i in members]
    natG = np.log(D.loc[sorted(members)].sum(axis=0))
    g = {'n_fixed_sample': len(fx)}
    for kind in ['dip', 'step', 'spike']:
        ty = TEST_YEAR[kind]
        yrs = placebo_years(kind, 1992, 2013, [2009, 2010])
        pm = [stat(lD, fx, natG, kind, y) for y in yrs]
        tm, tn = stat(lD, fx, natG, kind, ty)
        g[kind] = {'median': tm, 'median_pi': pi([p[0] for p in pm]), 'group_total': tn,
                   'group_total_pi': pi([p[1] for p in pm])}
    pt3['top_coding_range'][grp] = g

# F2 first (amendment item 3), then F1 on its output
def f2_test():
    yrs = placebo_years('step', 1992, 2013, [2009, 2010])
    q78 = pd.qcut(lD.loc[fixed, [2007, 2008]].mean(axis=1).rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    stp = 0.5 * (lD.loc[fixed, 2011] + lD.loc[fixed, 2012]) - 0.5 * (lD.loc[fixed, 2007] + lD.loc[fixed, 2008])
    plac = pd.concat([0.5 * (lD.loc[fixed, y + 1] + lD.loc[fixed, y + 2]) - 0.5 * (lD.loc[fixed, y - 3] + lD.loc[fixed, y - 2])
                      for y in yrs], axis=1)
    lnF = {q: float(stp[q78 == q].median() - plac[q78 == q].median(axis=0).median()) for q in range(1, 6)}
    adj = q78.map(lnF)
    # census test: 2000-01 mean -> 2011-12 mean against census 2001 -> 2012, all fixed-sample units
    u = fixed
    raw = lD.loc[u, [2011, 2012]].mean(axis=1) - lD.loc[u, [2000, 2001]].mean(axis=1)
    new = raw - adj.loc[u]          # 1992-2009 raised by lnF: the start anchor (2000-01) rises
    out = {'lnF_by_quintile': lnF}
    for k, (y0, y1) in {'electricity': (el[2001], el[2012]), 'assets': (ai[2001], ai[2012])}.items():
        X = np.column_stack([y0.loc[u].values, np.log(pc.loc[u, 2001].values), np.log(info.loc[u, 'AreaEA_km2'].values)])
        out[k] = cluster_boot_diff((y1 - y0).loc[u].values, raw.values, new.values, X, info.loc[u, 'prov'].values,
                                   CI_T2, SEED + 11)
    # pseudo-step at 2005: re-level 1992-2004 by the same procedure, gradient of the 2003-04 -> 2005-06 change
    q34 = pd.qcut(lD.loc[fixed, [2003, 2004]].mean(axis=1).rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    stp5 = 0.5 * (lD.loc[fixed, 2006] + lD.loc[fixed, 2007]) - 0.5 * (lD.loc[fixed, 2002] + lD.loc[fixed, 2003])
    yrs5 = [y for y in yrs if not (y - 3 <= 2005 <= y + 2)]
    plac5 = pd.concat([0.5 * (lD.loc[fixed, y + 1] + lD.loc[fixed, y + 2]) - 0.5 * (lD.loc[fixed, y - 3] + lD.loc[fixed, y - 2])
                       for y in yrs5], axis=1)
    lnF5 = {q: float(stp5[q34 == q].median() - plac5[q34 == q].median(axis=0).median()) for q in range(1, 6)}
    chg = lD.loc[fixed, [2005, 2006]].mean(axis=1) - lD.loc[fixed, [2003, 2004]].mean(axis=1)
    chg_new = chg - q34.map(lnF5)                       # 2003-04 re-levelled (both <= 2004)
    g_raw = float(chg[q34 == 1].median() - chg[q34 == 4].median())
    g_new = float(chg_new[q34 == 1].median() - chg_new[q34 == 4].median())
    out['pseudo_step_2005'] = {'gradient_raw': g_raw, 'gradient_new': g_new, 'shift': abs(g_new - g_raw),
                               'pass': bool(abs(g_new - g_raw) < 0.10)}
    out['pass'] = bool(out['electricity']['ci'][0] > 0 and out['assets']['ci'][0] > 0 and out['pseudo_step_2005']['pass'])
    return out, adj

def f1_test(frame, year):
    """F1: log-interpolate `year`; vs C mapped into DN (g fitted in 2008 on the selection half)."""
    s8 = [i for i in fixedC if info.at[i, 'half'] == 'select']
    a8, b8, _ = ols(frame.loc[s8, 2008].values, lY.loc[s8, 2008].values)
    hold = [i for i in fixedC if info.at[i, 'half'] == 'holdout']
    def red(y):
        obs = frame.loc[hold, [y - 1, y, y + 1]]
        ref = a8 + b8 * lY.loc[hold, [y - 1, y, y + 1]]
        ref.columns = obs.columns
        f1 = obs.copy(); f1[y] = 0.5 * (obs[y - 1] + obs[y + 1])
        e_raw = ((obs - ref) ** 2).mean(axis=1)
        e_new = ((f1 - ref) ** 2).mean(axis=1)
        return e_raw, e_new
    e_raw, e_new = red(year)
    groups = info.loc[hold, 'prov'].values
    r = np.random.default_rng(SEED + 13)
    uniq = np.unique(groups); idx = {g: np.flatnonzero(groups == g) for g in uniq}
    diffs = []
    for _ in range(B_BOOT):
        ii = np.concatenate([idx[g] for g in r.choice(uniq, len(uniq), replace=True)])
        diffs.append(math.sqrt(e_new.values[ii].mean()) - math.sqrt(e_raw.values[ii].mean()))
    point = math.sqrt(e_new.mean()) - math.sqrt(e_raw.mean())
    ci = [float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))]
    plac = {}
    for y in range(1994, 2008):
        er, en = red(y)
        plac[y] = math.sqrt(en.mean()) - math.sqrt(er.mean())
    biggest = min(plac.values())          # the largest REDUCTION is the most negative change
    return {'rmse_change': point, 'ci95': ci, 'placebo_changes': plac, 'largest_placebo_reduction': biggest,
            'pass': bool(ci[1] < 0 and point < biggest)}

pt3['F2'] = None; pt3['F1'] = None; pt3['shipped'] = []
cur = lD.copy()
if pt3['step']['qualifies']:
    f2, adj = f2_test()
    pt3['F2'] = f2
    if f2['pass']:
        pt3['shipped'].append('F2')
        for y in range(1992, 2010):
            cur.loc[adj.index, y] = cur.loc[adj.index, y] + adj
dip_like = [k for k in ('dip', 'spike') if pt3[k]['qualifies']]
for k in dip_like:
    yy = TEST_YEAR[k]
    if pt3[k]['C'].get('attribution') != 'specific to D':
        pt3.setdefault('F1_not_tested', []).append(f'{k}: anomaly not shown specific to D ({pt3[k]["C"]["attribution"]})')
        continue
    res = f1_test(cur, yy)
    pt3['F1' if k == 'dip' else 'F1_2010'] = res
    if res['pass']:
        pt3['shipped'].append('F1' if k == 'dip' else 'F1_2010')
report['PT3'] = pt3

out = DATA / 'bolivia343_dmsplike_seam_tests.json'
out.write_text(json.dumps(report, indent=1, default=lambda o: float(o) if isinstance(o, (np.floating,)) else int(o) if isinstance(o, np.integer) else str(o)) + '\n', encoding='utf-8')

print('PT2: bridgeable', pt2['n_bridgeable'], '| detection median', round(det['median_change'], 3),
      [round(det['median_pi']['lo'], 3), round(det['median_pi']['hi'], 3)], 'gap', round(det['gap_dim_minus_bright'], 3),
      [round(det['gap_pi']['lo'], 3), round(det['gap_pi']['hi'], 3)], '-> detected', det['detected'])
print('     T1: b', round(b13, 3), 'R2 hold 2013/2012', round(r2_h13, 3), round(r2_h12, 3), 'slope', round(sl_h12, 3), 'pass', t1['pass'])
for k, v in pt2['candidates'].items():
    print(f"     {k}: T2 elec diff {v['T2']['electricity']['diff']:.3f} CI {[round(x, 3) for x in v['T2']['electricity']['ci']]}, "
          f"assets {v['T2']['assets']['diff']:.3f} CI {[round(x, 3) for x in v['T2']['assets']['ci']]}; T3 shift {v['T3']['shift']:.3f} -> pass {v['pass']}")
print('     shipped:', shipped)
for kind in ['dip', 'step', 'spike']:
    r = pt3[kind]
    print(f"PT3 {kind}{r['test_year']}: median {r['median']:.3f} PI [{r['median_pi']['lo']:.3f},{r['median_pi']['hi']:.3f}]; "
          f"national {r['national']:.3f} PI [{r['national_pi']['lo']:.3f},{r['national_pi']['hi']:.3f}] -> qualifies {r['qualifies']}; C: {r['C'].get('attribution')}")
print('PT3 F2:', None if pt3['F2'] is None else {k: pt3['F2'][k] for k in ('pass',)}, '| shipped:', pt3['shipped'], '|', pt3.get('F1_not_tested'))
print('wrote', out)
