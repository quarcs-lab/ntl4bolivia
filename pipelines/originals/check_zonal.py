"""The independent check of the zonal engine (lib/zonal.py) on the original datasets, every year:

  1. the engine's n_px, ntl_sum, ntl_mean and ntl_pw equal lib/aggregate.py (the 1.0 local twin) bit for bit;
  2. every statistic of every unit, department and Bolivia equals lib/zonal_ref.py, a separate zone-by-zone
     implementation: counts and order statistics (min, quantiles, max, weighted quantiles) exactly; the SD and
     CV within 1e-10 of max(SD, mean) (the engine sums pixel by pixel, as the 1.0 reducers do; numpy's std sums
     pairwise: over a million pixels the two differ by about 1e-11); everything else within 1e-12 relative;
  3. each department's and Bolivia's plain mean and PW mean equal the n_px- and pop-weighted averages of the
     units' values (unrounded) within 1e-12: the aggregates are zonal statistics of the same pixels;
  4. (2.2) every inequality statistic of every unit, department and Bolivia equals lib/inequality_ref.py, a separate
     implementation, within 1e-10 relative to max(|value|, 1); the Gini of every zone of at most 1,500 observations
     equals the mean absolute difference over all its pairs; the departments' and Bolivia's within/between parts
     equal those rebuilt from the reference's unit and zone values, and add up to the total within 1e-12; the
     yearly-people statistics (_tv, 2015-2024) are checked the same way with each year's WorldPop, and in 2024 each
     equals its fixed-weight statistic (pop_share_lit_tv within 1e-15, the rest exactly).
Output: pipelines/originals/results/check_zonal.json

Usage:  uv run python originals/check_zonal.py [--years 1992,2013,2024] [--workers 6]
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from registry import DS, SERIES, YEARS  # noqa: E402

TOL = 1e-12
TOL_SD = 1e-10
ORDER = {'ntl_min', 'ntl_p10', 'ntl_p25', 'ntl_p50', 'ntl_p75', 'ntl_p90', 'ntl_p99', 'ntl_max',
         'ntl_pw_p10', 'ntl_pw_p50', 'ntl_pw_p90'}       # order statistics: exact
_Z = {}


def worst(a, b, scale=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    miss = int((np.isnan(a) != np.isnan(b)).sum())
    ok = ~np.isnan(a) & ~np.isnan(b)
    diff = np.abs(a[ok] - b[ok])
    den = np.abs(b[ok]) if scale is None else np.asarray(scale, float)[ok]
    with np.errstate(invalid='ignore', divide='ignore'):
        r = np.where(diff == 0, 0.0, diff / np.maximum(den, 1e-300))
    return float(r.max()) if len(r) else 0.0, miss


def check_year(sy):
    """Checks 1-4 for one series and year: {'bit_exact_vs_aggregate', 'vs_ref', 'inequality_vs_ref', 'failures'}."""
    import aggregate
    import inequality_ref
    import zonal
    import zonal_ref
    s, y = sy
    if s not in _Z:
        _Z[s] = zonal.Zonal(s)
    Z = _Z[s]
    out = {'bit_exact_vs_aggregate': True, 'vs_ref': {}, 'inequality_vs_ref': {}, 'failures': []}
    x = zonal.source(s, y)
    r = Z.year(y, tv=True)
    U = r['unit']
    m, su, n = aggregate.Mean(s, y).of(x)
    pw = aggregate.PW(s).of(x)
    for name, a, b in (('ntl_mean', U.ntl_mean, m), ('ntl_sum', U.ntl_sum, su), ('n_px', U.n_px, n), ('ntl_pw', U.ntl_pw, pw)):
        if not np.array_equal(a.to_numpy(float), np.asarray(b, float), equal_nan=True):
            out['bit_exact_vs_aggregate'] = False
            out['failures'].append(f'{y} {name}: not bit-exact with aggregate.py')
    for lev in ('unit', 'dept', 'nation'):
        R = zonal_ref.ref(s, y, x, x, lev)
        E = r[lev]
        for c in R.columns[2:]:
            if c in ('ntl_sd', 'ntl_cv'):
                sc = np.maximum(R.ntl_sd, R.ntl_mean) if c == 'ntl_sd' else np.maximum(R.ntl_cv, 1.0)
                w, miss = worst(E[c], R[c], sc)
            else:
                w, miss = worst(E[c], R[c])
            exact = c.startswith('n_px') or c in ORDER
            out['vs_ref'][f'{lev}:{c}'] = w
            if miss or (exact and w > 0) or w > (TOL_SD if c in ('ntl_sd', 'ntl_cv') else TOL):
                out['failures'].append(f'{y} {lev} {c}: {w} (missing differs {miss})')
    dept = zonal.zones()[0]['dept']
    for lev, z in (('dept', dept), ('nation', np.zeros(len(U), int))):
        n_, P_ = U.n_px.to_numpy(float), U.pop_wp_2024.to_numpy()
        mw = np.bincount(z, U.ntl_mean.to_numpy() * n_) / np.bincount(z, n_)
        pww = np.bincount(z, U.ntl_pw.to_numpy() * P_) / np.bincount(z, P_)
        for c, v in (('ntl_mean', mw), ('ntl_pw', pww)):
            w, _ = worst(r[lev][c], v)
            k = f'aggregate {lev}:{c} vs weighted unit values'
            out['vs_ref'][k] = w
            if w > TOL:
                out['failures'].append(f'{y} {k}: {w}')
    ptv = zonal._pop_year(s, y) if 2015 <= y <= 2024 else None        # the yearly-people statistics
    lw, lb = inequality_ref.check(Z.inequality(), r, x, x, x, zonal.land(s, y), pop_tv=ptv, tv=True)
    out['inequality_vs_ref'] = lw
    out['failures'] += [f'{y} {b}' for b in lb]
    if y == 2024:                    # the yearly people of 2024 are pop2024: every _tv column equals its fixed one
        import inequality
        for lev in r:
            for c in inequality.TV_OF + ('pop_share_lit',):
                a, b = r[lev][c + '_tv'].to_numpy(float), r[lev][c].to_numpy(float)
                same = np.array_equal(a, b, equal_nan=True) if c != 'pop_share_lit' else \
                    np.array_equal(np.isnan(a), np.isnan(b)) and float(np.nanmax(np.abs(a - b), initial=0.0)) <= 1e-15
                if not same:
                    out['failures'].append(f'{y} {lev} {c}_tv: differs from {c} (the 2024 people are pop2024)')
    print(s, y, 'checked', len(out['failures']), 'failures', flush=True)
    return s, out


def check_files(s):
    """aggregates.csv holds the engine's department and Bolivia values (as printed, 10 digits)."""
    import zonal
    d = DS[f'{s}-original']
    A = pd.read_csv(d.folder / 'data' / 'aggregates.csv', dtype={'zone': str})
    r = zonal.Zonal(s).year(2024)
    res = {}
    for lev in ('dept', 'nation'):
        a = A[(A.level == lev) & (A.year == 2024)].set_index('zone').loc[r[lev].zone]
        res[lev] = max(worst(a[c], r[lev][c])[0] for c in ('ntl_mean', 'ntl_pw', 'ntl_max', 'ntl_p99', 'ntl_gini', 'pop_share_lit',
                                                          'ntl_pw_gini', 'ntl_lpp_theil', 'ntl_nldi', 'moran_i',
                                                          'ntl_pw_theil_within', 'ntl_lpp_mld_lit_between'))
    return res


def main():
    years = YEARS
    if '--years' in sys.argv:
        years = [int(v) for v in sys.argv[sys.argv.index('--years') + 1].split(',')]
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 4
    out = {s: {'bit_exact_vs_aggregate': True, 'vs_ref': {}, 'inequality_vs_ref': {}, 'failures': []} for s in SERIES}
    jobs = [(s, y) for s in SERIES for y in years]
    with Pool(workers) as pool:
        for s, r in pool.imap(check_year, jobs):          # in order: the failures list in year order
            o = out[s]
            o['bit_exact_vs_aggregate'] &= r['bit_exact_vs_aggregate']
            for part in ('vs_ref', 'inequality_vs_ref'):
                for k, w in r[part].items():
                    o[part][k] = max(o[part].get(k, 0.0), w)
            o['failures'] += r['failures']
    for s in SERIES:
        out[s]['aggregates_csv_vs_engine_2024'] = f = check_files(s)
        for lev, w in f.items():
            if w > 1e-9:
                out[s]['failures'].append(f'aggregates.csv {lev} differs from the engine: {w}')
    out['years'] = years
    out['all_pass'] = all(not out[s]['failures'] for s in SERIES)
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'check_zonal.json').write_text(json.dumps(out, indent=1))
    print('ALL PASS' if out['all_pass'] else 'FAILURES: ' + '; '.join(f for s in SERIES for f in out[s]['failures'][:10]))
    if not out['all_pass']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
