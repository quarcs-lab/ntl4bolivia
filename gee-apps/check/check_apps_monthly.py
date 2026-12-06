"""The monthly apps compute the monthly datasets' statistics: a check against the panels.

Runs the Earth Engine part of the two published monthly apps (gee-apps/viirs-like-monthly-original.js and
gee-apps/viirs-like-monthly-reharmonized.js, written by build.mjs from ntl4bolivia_monthly_app.js) under Node
(check_monthly.js), over the polygons of the annual check's sample of units (cities, salt flats, the lake shore, a
border town, a large dim unit) instead of rings, for a sample of months on both sides of the seam (2012-03 |
2012-04) and of the January 2017 step, and compares the plain mean and the PW mean with the dataset's panel
(ntl_mean, ntl_pw; ntl_mean_rh, ntl_pw_rh). The reharmonized app builds its images on the fly from the constants
build.mjs wrote into it; those are checked too, against links.csv (every unit, in the order of the unit labels:
datasets/_shared/units.csv) and pipelines/reharmonize/results/viirs_like_monthly.json. It also computes the rings
around the apps' starting point (La Paz) for the months of one year, as a click does, and times them. The Earth
Engine access token goes to Node in the environment only.
Output: gee-apps/check/results_monthly.json

Usage (from the repository root):  unset VIRTUAL_ENV; uv run --project pipelines python gee-apps/check/check_apps_monthly.py
"""
import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import google.auth.transport.requests
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / 'pipelines' / 'ee'))
from auth import PROJECT, init  # noqa: E402

ee = init()
DATASETS = ['viirs-like-monthly-original', 'viirs-like-monthly-reharmonized']
UNITS = {
    'BO-04-17-04': 'Nuestra Señora de La Paz', 'BO-04-17-02': 'El Alto', 'BO-08-01-05': 'Santa Cruz de la Sierra',
    'BO-07-06-02': 'Tahua (salt flat)', 'BO-04-15-01': 'Copacabana (lake)', 'BO-04-14-05': 'Puerto Pérez (lake)',
    'BO-06-05-03': 'Cobija (border)', 'BO-04-02-02': 'San Buenaventura (large, dim)',
}
# The first month, era 1, both sides of the seam and of the January 2017 step, a mid-era-2 month, the last month.
MONTHS = ['1992-04', '2000-01', '2011-12', '2012-03', '2012-04', '2016-12', '2017-01', '2020-04', '2024-12']
START = (-68.15, -16.5)          # the apps' starting point, La Paz
RING_YEARS = [2024, 2012]        # the year the apps open on, and the seam's year (both eras in one chart)
TOL = 1e-9


def token():
    c = ee.data.get_persistent_credentials()
    c.refresh(google.auth.transport.requests.Request())
    return c.token


def run(dataset):
    env = dict(os.environ, EE_TOKEN=token(), EE_PROJECT=PROJECT)
    # Node's progress lines (stderr) pass through; its result is the JSON on stdout.
    r = subprocess.run(['node', str(HERE / 'check_monthly.js'), dataset, ','.join(UNITS), ','.join(MONTHS),
                        '--rings', f'{START[0]},{START[1]}', ','.join(map(str, RING_YEARS))],
                       env=env, stdout=subprocess.PIPE, text=True, timeout=3600)
    if r.returncode != 0:
        raise SystemExit(f'{dataset}: node failed (its messages are above)')
    return json.loads(r.stdout)


def compare(dataset, js):
    rh = dataset.endswith('reharmonized')
    cols = ('ntl_mean_rh', 'ntl_pw_rh') if rh else ('ntl_mean', 'ntl_pw')
    P = pd.read_csv(REPO / 'datasets' / dataset / 'data' / 'panel.csv', usecols=['geo_id', 'period', *cols],
                    dtype={'geo_id': str, 'period': str})
    P = P[P.geo_id.isin(UNITS) & P.period.isin(MONTHS)].set_index(['geo_id', 'period'])
    out = {}
    for stat, col in zip(('mean', 'pw'), cols):
        n, worst, bad = 0, 0.0, []
        for g, by_period in js['units'].items():
            for t in MONTHS:
                v = by_period[stat].get(t)
                p = P.loc[(g, t), col]
                n += 1
                if v is None or pd.isna(p):
                    if not (v is None and pd.isna(p)):
                        bad.append([g, t, v, None if pd.isna(p) else float(p)])
                    continue
                rel = abs(v - p) / max(abs(p), 1.0)
                worst = max(worst, rel)
                if rel > TOL:
                    bad.append([g, t, v, float(p)])
        out[col] = {'compared': n, 'max_rel_diff': worst, 'failures': bad[:20], 'n_failures': len(bad)}
    return out


def check_constants(dataset, k):
    """The reharmonized app's constants = the files: c0 and F, and every unit's two links in the label order."""
    if not dataset.endswith('reharmonized'):
        return {'expected': None, 'ok': k is None}
    r = json.loads((REPO / 'pipelines' / 'reharmonize' / 'results' / 'viirs_like_monthly.json').read_text())['results']
    order = pd.read_csv(REPO / 'datasets' / '_shared' / 'units.csv', dtype={'geo_id': str}).geo_id.tolist()
    want = {'mean': {}, 'pw': {}}             # float() of the file's text: the double JavaScript reads too
    with open(REPO / 'datasets' / dataset / 'data' / 'links.csv', newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            want[row['family']][row['geo_id']] = float(row['ln_L'])
    rows = k['links'] if k else []
    order_ok = [row[0] for row in rows] == order
    differ = [row[0] for row in rows if row[1] != want['mean'].get(row[0]) or row[2] != want['pw'].get(row[0])]
    ok = bool(k) and k['c0'] == r['c0'] and k['floor'] == r['floor'] and order_ok and not differ and len(rows) == 343
    return {'c0': k and k['c0'], 'floor': k and k['floor'], 'units': len(rows), 'order_is_units_csv': order_ok,
            'links_differing': differ[:20], 'ok': ok}


def main():
    results = {'tolerance': TOL, 'units': UNITS, 'months': MONTHS, 'ring_years': RING_YEARS, 'datasets': {}}
    ok = True
    for d in DATASETS:
        js = run(d)
        c = compare(d, js)
        k = check_constants(d, js['constants'])
        ok &= all(v['n_failures'] == 0 for v in c.values()) and k['ok']
        results['datasets'][d] = {'panel': c, 'constants': k, 'rings_at_start': js['rings'], 'timing_s': js['timing_s']}
        for col, v in c.items():
            print(f"{d:32s} {col:12s} {v['compared']:4d} unit-months  max rel diff {v['max_rel_diff']:.2e}  failures {v['n_failures']}", flush=True)
        if d.endswith('reharmonized'):
            print(f"{'':32s} constants = links.csv and viirs_like_monthly.json: {k['ok']}", flush=True)
        ts = js['timing_s']
        print(f"{'':32s} rings at La Paz, 12 months: "
              + ', '.join(f"{y} mean {ts[f'{y}_mean']:.1f} s, pw {ts[f'{y}_pw']:.1f} s" for y in RING_YEARS)
              + f"; map 2024-12 {ts['map_2024-12']:.1f} s, 2000-01 {ts['map_2000-01']:.1f} s", flush=True)
    (HERE / 'results_monthly.json').write_text(json.dumps(results, indent=1, ensure_ascii=False) + '\n')
    print('MONTHLY APPS = PANELS' if ok else 'MONTHLY APPS != PANELS')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
