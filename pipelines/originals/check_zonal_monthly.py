"""The independent check of the zonal engine on the monthly dataset (2.1), every month: the checks of
originals/check_zonal.py on the monthly images.

  1. the engine's n_px, ntl_sum, ntl_mean and ntl_pw equal lib/aggregate.py bit for bit;
  2. every statistic of every unit, department and Bolivia equals lib/zonal_ref.py (counts and order statistics
     exactly; SD and CV within 1e-10 of max(SD, mean); everything else within 1e-12 relative). Bolivia's SD sums the
     squared deviations of about 5.2 million pixels one by one, as the engine always has; in a few months that
     rounding reaches 1.2e-10 (the 10th digit). For Bolivia the SD and CV are therefore held to 2e-10, and every
     month that exceeds 1e-10 is checked against the SD in exact arithmetic (math.fsum): the engine must be within
     2e-10 of it;
  3. each department's and Bolivia's plain mean and PW mean equal the n_px- and pop-weighted averages of the units'
     values within 1e-12;
  4. aggregates.csv and panel.csv hold the engine's values (as printed, 10 digits; within 1e-9) in every month;
  5. (2.2) the inequality statistics, every month, as check 4 of originals/check_zonal.py (lib/inequality_ref.py);
     the files hold the engine's values of the monthly core set as printed (6 digits; within 6e-6).
The engine's results are the ones assemble_monthly.py published (its cache, pipelines/work/monthly/zonal/). Each
month's result is kept in pipelines/work/monthly/check/ so a rerun resumes (--force starts again).
Output: pipelines/originals/results/check_zonal_monthly.json

Usage:  uv run python originals/check_zonal_monthly.py [--workers 4] [--months 2012-03,2012-04] [--force]
"""
import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent), str(HERE)]
from check_zonal import ORDER, TOL, TOL_SD, worst  # noqa: E402

TOL_SD_NATION = 2e-10
from registry import MDS, MONTHS  # noqa: E402

D = MDS['viirs-like-monthly-original']
BASE = D.series.stats_key
ZWORK = HERE.parent / 'work' / 'monthly' / 'zonal'     # the engine's results (assemble_monthly.py; local pickles)
CWORK = HERE.parent / 'work' / 'monthly' / 'check'


def exact_sd(series, year, x, engine_sd, mean):
    """Bolivia's land SD in exact arithmetic (math.fsum of the deviations about the exactly rounded mean)."""
    import math

    import zonal
    from members import pairs
    _, f = pairs(series)
    v = x.ravel()[f[zonal.land(series, year).ravel()[f]]].tolist()
    m = math.fsum(v) / len(v)
    sd = math.sqrt(math.fsum((a - m) ** 2 for a in v) / len(v))
    return {'exact_sd': sd, 'engine_rel_err': abs(engine_sd - sd) / max(sd, mean)}


def check_month(period):
    path = CWORK / f'{period}.json'
    if path.exists():
        return json.loads(path.read_text())
    import rasterio

    import aggregate
    import inequality_ref
    import zonal
    import zonal_ref
    from grid import monthly_cog
    y = int(period[:4])
    with rasterio.open(monthly_cog(period)) as r:
        x = r.read(1).astype(np.float64)
    res = pd.read_pickle(ZWORK / f'{period}.pkl')
    out = {'period': period, 'bit_exact_vs_aggregate': True, 'vs_ref': {}, 'inequality_vs_ref': {}, 'failures': []}
    U = res['unit']
    m, su, n = aggregate.Mean(BASE, y).of(x)
    pw = aggregate.PW(BASE).of(x)
    for name, a, b in (('ntl_mean', U.ntl_mean, m), ('ntl_sum', U.ntl_sum, su), ('n_px', U.n_px, n), ('ntl_pw', U.ntl_pw, pw)):
        if not np.array_equal(a.to_numpy(float), np.asarray(b, float), equal_nan=True):
            out['bit_exact_vs_aggregate'] = False
            out['failures'].append(f'{period} {name}: not bit-exact with aggregate.py')
    for lev in ('unit', 'dept', 'nation'):
        R = zonal_ref.ref(BASE, y, x, x, lev)
        E = res[lev]
        for c in R.columns[2:]:
            if c in ('ntl_sd', 'ntl_cv'):
                sc = np.maximum(R.ntl_sd, R.ntl_mean) if c == 'ntl_sd' else np.maximum(R.ntl_cv, 1.0)
                w, miss = worst(E[c], R[c], sc)
            else:
                w, miss = worst(E[c], R[c])
            exact = c.startswith('n_px') or c in ORDER
            out['vs_ref'][f'{lev}:{c}'] = w
            tol = (TOL_SD_NATION if lev == 'nation' else TOL_SD) if c in ('ntl_sd', 'ntl_cv') else TOL
            if miss or (exact and w > 0) or w > tol:
                out['failures'].append(f'{period} {lev} {c}: {w} (missing differs {miss})')
            if lev == 'nation' and c == 'ntl_sd' and w > TOL_SD:
                out['nation_sd_exact'] = e = exact_sd(BASE, y, x, float(E.ntl_sd.iloc[0]), float(E.ntl_mean.iloc[0]))
                if e['engine_rel_err'] > TOL_SD_NATION:
                    out['failures'].append(f'{period} nation ntl_sd: {e} against the exact SD')
    dept = zonal.zones()[0]['dept']
    for lev, z in (('dept', dept), ('nation', np.zeros(len(U), int))):
        n_, P_ = U.n_px.to_numpy(float), U.pop_wp_2024.to_numpy()
        mw = np.bincount(z, U.ntl_mean.to_numpy() * n_) / np.bincount(z, n_)
        pww = np.bincount(z, U.ntl_pw.to_numpy() * P_) / np.bincount(z, P_)
        for c, v in (('ntl_mean', mw), ('ntl_pw', pww)):
            w, _ = worst(res[lev][c], v)
            out['vs_ref'][f'aggregate {lev}:{c} vs weighted unit values'] = w
            if w > TOL:
                out['failures'].append(f'{period} aggregate {lev} {c}: {w}')
    lw, lb = inequality_ref.check(zonal.Zonal(BASE).inequality(), res, x, x, x, zonal.land(BASE, y))
    out['inequality_vs_ref'] = lw
    out['failures'] += [f'{period} {b}' for b in lb]
    path.write_text(json.dumps(out))
    return out


def check_files():
    """panel.csv and aggregates.csv hold the engine's values in every month (10 printed digits)."""
    P = pd.read_csv(D.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
    A = pd.read_csv(D.folder / 'data' / 'aggregates.csv', dtype={'zone': str})
    cols = ['n_px', 'ntl_mean', 'ntl_sum', 'ntl_pw', 'ntl_max', 'ntl_p99', 'ntl_sd', 'ntl_gini', 'ntl_pw_p90', 'pop_share_lit']
    eng = {lev: [] for lev in ('unit', 'dept', 'nation')}
    for p in MONTHS:
        for lev, df in pd.read_pickle(ZWORK / f'{p}.pkl').items():
            eng[lev].append(df)
    res = {}
    u = pd.concat(eng['unit']).sort_values(['zone', 'period']).reset_index(drop=True)
    P = P.sort_values(['geo_id', 'period']).reset_index(drop=True)
    assert (u.zone.to_numpy() == P.geo_id.to_numpy()).all() and (u.period.to_numpy() == P.period.to_numpy()).all()
    from inequality import decomp_cols
    new = [st.id for st in D.stats() if st.kind == 'inequality'] + ['ntl_cv']
    DECOMP_M = decomp_cols(st.id for st in D.stats())
    res['panel'] = max(worst(P[c], u[c])[0] for c in cols)
    res['panel_inequality_6_digits'] = max(worst(P[c], u[c])[0] for c in new)
    for lev in ('dept', 'nation'):
        e = pd.concat(eng[lev]).sort_values(['zone', 'period']).reset_index(drop=True)
        a = A[A.level == lev].sort_values(['zone', 'period']).reset_index(drop=True)
        assert (a.zone.to_numpy() == e.zone.to_numpy()).all() and (a.period.to_numpy() == e.period.to_numpy()).all()
        res[lev] = max(worst(a[c], e[c])[0] for c in cols)
        res[f'{lev}_inequality_6_digits'] = max(worst(a[c], e[c])[0] for c in new + DECOMP_M)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--months')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    months = a.months.split(',') if a.months else MONTHS
    CWORK.mkdir(parents=True, exist_ok=True)
    if a.force:
        for p in months:
            (CWORK / f'{p}.json').unlink(missing_ok=True)
    out = {'months': months, 'bit_exact_vs_aggregate': True, 'vs_ref': {}, 'failures': []}
    with Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap_unordered(check_month, months), 1):
            out['bit_exact_vs_aggregate'] &= r['bit_exact_vs_aggregate']
            for k, w in r['vs_ref'].items():
                out['vs_ref'][k] = max(out['vs_ref'].get(k, 0.0), w)
            out['failures'] += r['failures']
            if i % 12 == 0 or i == len(months):
                print(f'  checked {i}/{len(months)} months, {len(out["failures"])} failures', flush=True)
    out['failures'].sort()
    out['nation_sd_exact'] = {}
    out['inequality_vs_ref'] = {}
    for p in months:
        r = json.loads((CWORK / f'{p}.json').read_text())
        for k, w in r['inequality_vs_ref'].items():
            out['inequality_vs_ref'][k] = max(out['inequality_vs_ref'].get(k, 0.0), w)
        if 'nation_sd_exact' in r:
            out['nation_sd_exact'][p] = r['nation_sd_exact']
    if not a.months:
        out['files_vs_engine'] = f = check_files()
        for k, w in f.items():
            if w > (6e-6 if k.endswith('6_digits') else 1e-9):
                out['failures'].append(f'{k} file differs from the engine: {w}')
    out['all_pass'] = not out['failures']
    (HERE / 'results').mkdir(exist_ok=True)
    name = 'check_zonal_monthly.json' if not a.months else 'check_zonal_monthly_sample.json'
    (HERE / 'results' / name).write_text(json.dumps(out, indent=1))
    print('ALL PASS' if out['all_pass'] else 'FAILURES: ' + '; '.join(out['failures'][:10]))
    if not out['all_pass']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
