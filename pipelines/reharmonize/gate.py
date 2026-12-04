"""The regression gate: the ported code, run with the legacy options (legacy aggregation operators,
legacy fifths, the untruncated blur, the published 2009 for the VIIRS-like emulator, one-year anchors,
the legacy shrinkage), must reproduce the legacy packages' links and the January 2017 offset.

Compared with legacy/ntl-reharmonized-bolivia-adm3-{viirs,dmsp}-like/outputs/validation/links.csv,
every column used by the products, unit by unit, within 1e-9 x max(1, |legacy value|) (the legacy
CSV keeps 10 significant digits). Output: results/gate.json; exit code 1 if anything differs.

Usage:  uv run python reharmonize/gate.py
"""
import json
import sys

import numpy as np
import pandas as pd

from common import (C0_LEGACY, LEG_DL, LEG_VL, Stat, design, legacy_fifths, pool, record, shrink_legacy)

TOL = 1e-9


def lerr(a, b):
    ok = (a > 0) & (b > 0)
    return np.where(ok, np.log(np.where(ok, a, 1)) - np.log(np.where(ok, b, 1)), np.nan)


def mad2(e):
    e = np.asarray(e, float)
    return float((1.4826 * np.median(np.abs(e - np.median(e)))) ** 2)


def compare(new: pd.DataFrame, leg: pd.DataFrame, cols: dict) -> dict:
    out = {}
    for c_new, c_leg in cols.items():
        a, b = new[c_new].to_numpy(float), leg[c_leg].reindex(new.index).to_numpy(float)
        same_nan = bool((np.isnan(a) == np.isnan(b)).all())
        ok = ~np.isnan(a) & ~np.isnan(b)
        # the legacy CSV keeps 10 significant digits ('%.10g'), so differences are scaled by max(1, |legacy|)
        d = np.abs(a[ok] - b[ok]) / np.maximum(np.abs(b[ok]), 1.0)
        out[c_new] = dict(max_diff=float(d.max()) if ok.any() else 0.0, missing_equal=same_nan,
                          passed=bool(same_nan and (not ok.any() or d.max() <= TOL)))
    return out


def viirs():
    from viirs_like import VIIRS_YEARS, Emulator, floor_F, offset_c0, vstar
    from common import src
    S, P = Stat('viirs-like', 'S_leg'), Stat('viirs-like', 'PW_leg')
    Q, dept = legacy_fifths(S.geo_id)
    V = {y: src('viirs-like', y) for y in VIIRS_YEARS}
    c0 = offset_c0(V, S.dom)['c0']
    F, _ = floor_F(V, c0, S.dom)
    leg2 = json.loads((LEG_VL / 'outputs' / 'validation' / 's2_step2017.json').read_text())['results']
    emu = Emulator(S.dom, truncate=None)
    h07 = emu.fit_h(list(range(1993, 2008)))
    pr09 = emu.predict(2007, 2009, h07)
    h11 = emu.fit_h(list(range(1993, 2012)))
    r13 = emu.predict(2011, 2013, h11).astype('float32').astype('float64')          # legacy read it from a float32 COG
    vs13 = vstar(V[2013], 2013, c0, F).astype('float32').astype('float64')
    cols = {}
    for k, op in (('', S), ('pw_', P)):
        e = lerr(op(pr09, 2009), op(emu.r(2009), 2009))
        sig = {q: mad2(e[(Q == q) & np.isfinite(e)]) for q in range(1, 6)}
        lnL = lerr(op(vs13, 2013), op(r13, 2013))
        s2 = np.array([sig[q] for q in Q])
        X, _ = design(Q, dept)
        sh = shrink_legacy(lnL, s2, X)
        cols.update({f'{k}ln_L_hat': lnL, f'{k}sigma2': s2, f'{k}ln_L': sh['post'], f'{k}sd': sh['sd'], f'{k}weight': sh['weight']})
    new = pd.DataFrame(cols, index=S.geo_id)
    leg = pd.read_csv(LEG_VL / 'outputs' / 'validation' / 'links.csv', dtype={'geo_id': str}).set_index('geo_id')
    cmp = compare(new, leg, {c: c for c in cols})
    return dict(c0=c0, c0_legacy=C0_LEGACY, c0_diff=abs(c0 - C0_LEGACY), F=F, F_legacy=leg2['common_floor'],
                links=cmp, passed=bool(abs(c0 - C0_LEGACY) <= 1e-12 and F == leg2['common_floor'] and all(v['passed'] for v in cmp.values())))


def dmsp():
    from dmsp_like import Emulator
    from common import src
    S, P = Stat('dmsp-like', 'S_leg'), Stat('dmsp-like', 'PW_leg')
    Q, dept = legacy_fifths(S.geo_id)
    emu = Emulator(S.dom, truncate=None)
    g15 = emu.fit(2015)
    p14 = emu.predict(g15, 2014)
    g14 = emu.fit(2014)
    h13 = emu.predict(g14, 2013)
    D = {y: src('dmsp-like', y) for y in range(1992, 2014)}
    centres = [t for t in range(1994, 2013) if t not in (2008, 2009, 2010)]
    cols = {}
    for k, op in (('S', S), ('PW', P)):
        e = lerr(op(p14, 2014), op(src('dmsp-like', 2014), 2014))
        has = np.isfinite(e)
        grp = pool(Q, has)
        emu_s2 = {}
        for gname in sorted(set(grp.values())):
            members = [q for q, gq in grp.items() if gq == gname]
            v = mad2(e[has & np.isin(Q, members)])
            for q in members:
                emu_s2[q] = v
        Xk = pd.DataFrame({y: op(D[y], y) for y in D}, index=S.geo_id)
        L = np.log(Xk.where(Xk > 0))
        E = pd.DataFrame({t: L[t] - (L[t - 1] + L[t + 1]) / 2 for t in centres}, index=S.geo_id)
        hasE = E.notna().any(axis=1).values
        gE = pool(Q, hasE)
        eps = {}
        for gname in sorted(set(gE.values())):
            members = [q for q, gq in gE.items() if gq == gname]
            v = E[np.isin(Q, members)].stack().dropna().values
            for q in members:
                eps[q] = mad2(v) / 1.5
        hat, dm = op(h13, 2013), op(D[2013], 2013)
        lnL = lerr(hat, dm)
        s2 = np.array([emu_s2[q] + eps[q] for q in Q])
        ok = np.isfinite(lnL)
        g = pool(Q, ok)
        Xd, _ = design(np.array([g[q] for q in Q]), dept)
        sh = shrink_legacy(lnL, s2, Xd)
        cols.update({f'{k}_ln_L_hat': lnL, f'{k}_sigma2': s2, f'{k}_ln_L': sh['post'], f'{k}_sd': sh['sd'], f'{k}_weight': sh['weight']})
    new = pd.DataFrame(cols, index=S.geo_id)
    leg = pd.read_csv(LEG_DL / 'outputs' / 'validation' / 'links.csv', dtype={'geo_id': str}).set_index('geo_id')
    cmp = compare(new, leg, {c: c for c in cols})
    return dict(links=cmp, passed=all(v['passed'] for v in cmp.values()))


def missing_inputs():
    """The legacy work arrays the gate needs (the legacy aggregation weights). git ignores legacy/*/work/, so a
    fresh clone lacks them: they are rebuilt by the legacy packages' own run_all.sh."""
    need = [leg / 'work' / f'{name}_{key}.npz' for leg, key in ((LEG_VL, '15s'), (LEG_DL, '30s'))
            for name in ('zonal_weights', 'pw_weights')]
    return [p for p in need if not p.exists()]


if __name__ == '__main__':
    if missing_inputs():
        print('gate: skipped: needs the legacy work arrays', ', '.join(p.name for p in missing_inputs()),
              '(legacy/<package>/run_all.sh rebuilds them); results/gate.json is kept as shipped')
        sys.exit(0)
    res = {'viirs-like': viirs()}
    print('viirs-like gate:', res['viirs-like']['passed'], 'c0', res['viirs-like']['c0'], 'F', res['viirs-like']['F'],
          {k: v['max_diff'] for k, v in res['viirs-like']['links'].items()}, flush=True)
    res['dmsp-like'] = dmsp()
    print('dmsp-like gate:', res['dmsp-like']['passed'], {k: v['max_diff'] for k, v in res['dmsp-like']['links'].items()})
    res['passed'] = res['viirs-like']['passed'] and res['dmsp-like']['passed']
    record('gate', res)
    print('GATE PASSED' if res['passed'] else 'GATE FAILED')
    sys.exit(0 if res['passed'] else 1)
