"""PT1, the strict lit threshold of the DMSP-like panel (AUDIT.md §1.2, as amended in §1.7 item 5).

The rule, frozen before this script ran (gee commit 87a6573):
  - candidates T in {1, ..., 10}; lit area A_T = coverage-weighted pixel-equivalents with DN > T
    (diagnostic H: the count at each DN value 1..10 and above 10, per unit-year, on the light grid);
  - S_T = ln A_T(2014) - ln A_T(2013), the switch from DMSP to model-converted VIIRS;
  - placebo changes over the pairs 2005->06, 2006->07, 2007->08, 2011->12, 2012->13 (DMSP) and
    2014->15, 2015->16, 2017->18, 2018->19 (VIIRS-derived): k = 9;
  - PI = the 95 % prediction interval of a new value from the k placebos, m +/- t(0.975, k-1) s sqrt(1+1/k);
  - T passes if S_T lies inside its PI nationally AND in all but two of the evaluated departments, with
    at least six evaluated (a department is evaluated at T only if A_T >= 50 pixel-equivalents in every
    year used), AND the change in the number of units with A_T > 0 lies inside its own PI;
  - the smallest passing T is chosen; if none passes, the T with the smallest
    |S_T - mean placebo| / SD placebo nationally, documented as not resolving the switch;
  - reported, not deciding: S_0 (DN > 0) and S_T(2016 -> 17).

Inputs: inputs/ee_diagnostics/diag_dmsplike_bolivia343_H_hist.csv and the boundary GeoJSON (departments).
Output: dmsp-like-via-bolivia343-boundaries/bolivia343_dmsplike_threshold_test.json
Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like audit tooling.
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA = Path('dmsp-like-via-bolivia343-boundaries')
H = pd.read_csv('inputs/ee_diagnostics/diag_dmsplike_bolivia343_H_hist.csv', dtype={'geo_id': str},
                float_precision='round_trip')
geo = json.loads((DATA / 'ntl_popw_bolivia343_annual_boundaries.geojson').read_text(encoding='utf-8'))
dept = {f['properties']['geo_id']: f['properties']['dept'] for f in geo['features']}
assert len(dept) == 343 and H.geo_id.isin(dept).all()
H['dept'] = H.geo_id.map(dept)

PLACEBOS = [(2005, 2006), (2006, 2007), (2007, 2008), (2011, 2012), (2012, 2013),
            (2014, 2015), (2015, 2016), (2017, 2018), (2018, 2019)]
SWITCH = (2013, 2014)
STEP17 = (2016, 2017)
YEARS_USED = sorted({y for p in PLACEBOS + [SWITCH] for y in p})
MIN_PX, MIN_DEPTS, MAX_FAIL = 50.0, 6, 2
HCOLS = [f'h{d:02d}' for d in range(1, 11)] + ['h11p']


def area_above(df, T):
    """A_T per row: pixel-equivalents with DN > T (T = 0 -> every positive pixel)."""
    return df[HCOLS[T:]].sum(axis=1)


def pi(vals):
    v = np.asarray(vals, float)
    k = len(v)
    m, s = v.mean(), v.std(ddof=1)
    half = stats.t.ppf(0.975, k - 1) * s * math.sqrt(1 + 1 / k)
    return m, s, m - half, m + half


def change(series, pair):
    a, b = series.get(pair[0], 0.0), series.get(pair[1], 0.0)
    return math.log(b / a) if a > 0 and b > 0 else float('nan')


def evaluate(T):
    A = H.assign(A=area_above(H, T))
    out = {'T': T}
    # national
    nat = A.groupby('year').A.sum()
    plac = [change(nat, p) for p in PLACEBOS]
    m, s, lo, hi = pi(plac)
    S = change(nat, SWITCH)
    out['national'] = {'S': S, 'placebos': plac, 'mean': m, 'sd': s, 'pi': [lo, hi], 'inside': bool(lo <= S <= hi),
                       'z': (S - m) / s, 'S_2016_17': change(nat, STEP17)}
    # units with A_T > 0
    n_lit = A.assign(on=A.A > 0).groupby('year').on.sum().astype(float)
    dn = [n_lit[b] - n_lit[a] for a, b in PLACEBOS]
    m2, s2, lo2, hi2 = pi(dn)
    D = n_lit[SWITCH[1]] - n_lit[SWITCH[0]]
    out['lit_units'] = {'change': D, 'placebos': dn, 'pi': [lo2, hi2], 'inside': bool(lo2 <= D <= hi2),
                        'n_2013': n_lit[2013], 'n_2014': n_lit[2014]}
    # departments
    deps = {}
    for dname, g in A.groupby('dept'):
        ser = g.groupby('year').A.sum()
        evaluated = bool(all(ser.get(y, 0.0) >= MIN_PX for y in YEARS_USED))
        rec = {'evaluated': evaluated, 'min_A_years_used': float(min(ser.get(y, 0.0) for y in YEARS_USED))}
        if evaluated:
            pl = [change(ser, p) for p in PLACEBOS]
            mm, ss, l3, h3 = pi(pl)
            Sd = change(ser, SWITCH)
            rec.update({'S': Sd, 'pi': [l3, h3], 'inside': bool(l3 <= Sd <= h3)})
        deps[dname] = rec
    ev = [d for d in deps.values() if d['evaluated']]
    fails = sum(1 for d in ev if not d['inside'])
    out['departments'] = deps
    out['n_evaluated'], out['n_dept_fail'] = len(ev), fails
    out['pass'] = bool(out['national']['inside'] and len(ev) >= MIN_DEPTS and fails <= MAX_FAIL
                       and out['lit_units']['inside'])
    return out


res = {T: evaluate(T) for T in range(0, 11)}       # T = 0 is reported, not a candidate
cands = [T for T in range(1, 11) if res[T]['pass']]
if cands:
    chosen, how = min(cands), 'smallest passing candidate'
else:
    chosen = min(range(1, 11), key=lambda T: abs(res[T]['national']['z']))
    how = 'FALLBACK: no candidate passed; smallest |z| nationally (does not resolve the switch)'

report = {
    'rule': 'AUDIT.md §1.2 PT1 as amended by §1.7 item 5 (frozen in gee commit 87a6573)',
    'placebos': PLACEBOS, 'switch': SWITCH, 'min_px_per_dept_year': MIN_PX,
    'chosen_T': chosen, 'how': how, 'passing_candidates': cands,
    'S_0_national': res[0]['national']['S'],
    'by_T': {str(T): res[T] for T in res},
}
out = DATA / 'bolivia343_dmsplike_threshold_test.json'
out.write_text(json.dumps(report, indent=1, default=float) + '\n', encoding='utf-8')

print(f"{'T':>2} {'S_T':>7} {'PI':>17} {'in':>3} {'lit-units chg [PI]':>26} {'dep ev/fail':>11} {'S_16-17':>8}  pass")
for T in range(0, 11):
    r = res[T]; n = r['national']; u = r['lit_units']
    print(f"{T:>2} {n['S']:7.3f} [{n['pi'][0]:6.3f},{n['pi'][1]:6.3f}] {'Y' if n['inside'] else 'n':>3} "
          f"{u['change']:6.0f} [{u['pi'][0]:6.1f},{u['pi'][1]:6.1f}] {'Y' if u['inside'] else 'n':>2} "
          f"{r['n_evaluated']:>4}/{r['n_dept_fail']:<4} {n['S_2016_17']:8.3f}  {'PASS' if r['pass'] else '-'}")
print('chosen T =', chosen, '(' + how + ')')
print('wrote', out)
