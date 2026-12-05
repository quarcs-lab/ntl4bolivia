"""The apps compute the dataset's statistics: a check against the panels.

Runs the Earth Engine part of gee-apps/ntl4bolivia_app.js under Node (check.js) for each of the four
datasets, over the polygons of a sample of units (cities, salt flats, the lake shore, a border town, a
large dim unit) instead of rings, every year 1992-2024, and compares the plain mean and the PW mean with
the dataset's panel (ntl_mean, ntl_pw; ntl_mean_rh, ntl_pw_rh). It also computes the rings around the
app's starting point (La Paz) and times them. The Earth Engine access token goes to Node in the
environment only.
Output: gee-apps/check/results.json

Usage (from the repository root):  unset VIRTUAL_ENV; uv run --project pipelines python gee-apps/check/check_apps.py
"""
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
DATASETS = ['viirs-like-original', 'viirs-like-reharmonized', 'dmsp-like-original', 'dmsp-like-reharmonized']
UNITS = {
    'BO-04-17-04': 'Nuestra Señora de La Paz', 'BO-04-17-02': 'El Alto', 'BO-08-01-05': 'Santa Cruz de la Sierra',
    'BO-07-06-02': 'Tahua (salt flat)', 'BO-04-15-01': 'Copacabana (lake)', 'BO-04-14-05': 'Puerto Pérez (lake)',
    'BO-06-05-03': 'Cobija (border)', 'BO-04-02-02': 'San Buenaventura (large, dim)',
}
# Units up to about 3,000 km2: a 33-year series over the largest polygons (Uyuni, Ixiamas) runs for minutes,
# while the apps only ever reduce rings of at most 314 km2.
START = (-68.15, -16.5)          # the apps' starting point, La Paz
TOL = 1e-9


def token():
    c = ee.data.get_persistent_credentials()
    c.refresh(google.auth.transport.requests.Request())
    return c.token


def run(dataset):
    env = dict(os.environ, EE_TOKEN=token(), EE_PROJECT=PROJECT)
    # Node's progress lines (stderr) pass through; its result is the JSON on stdout.
    r = subprocess.run(['node', str(HERE / 'check.js'), dataset, ','.join(UNITS), '--rings', f'{START[0]},{START[1]}'],
                       env=env, stdout=subprocess.PIPE, text=True, timeout=3600)
    if r.returncode != 0:
        raise SystemExit(f'{dataset}: node failed (its messages are above)')
    return json.loads(r.stdout)


def compare(dataset, js):
    rh = dataset.endswith('reharmonized')
    P = pd.read_csv(REPO / 'datasets' / dataset / 'data' / 'panel.csv', dtype={'geo_id': str})
    P = P[P.geo_id.isin(UNITS)].set_index(['geo_id', 'year'])
    out = {}
    for stat, col in (('mean', 'ntl_mean_rh' if rh else 'ntl_mean'), ('pw', 'ntl_pw_rh' if rh else 'ntl_pw')):
        n, worst, bad = 0, 0.0, []
        for g, by_year in js['units'].items():
            for y, v in by_year[stat].items():
                p = P.loc[(g, int(y)), col]
                n += 1
                if v is None or pd.isna(p):
                    if not (v is None and pd.isna(p)):
                        bad.append([g, int(y), v, None if pd.isna(p) else float(p)])
                    continue
                rel = abs(v - p) / max(abs(p), 1.0)
                worst = max(worst, rel)
                if rel > TOL:
                    bad.append([g, int(y), v, float(p)])
        out[col] = {'compared': n, 'max_rel_diff': worst, 'failures': bad[:20], 'n_failures': len(bad)}
    return out


def main():
    results = {'tolerance': TOL, 'units': UNITS, 'datasets': {}}
    ok = True
    for d in DATASETS:
        js = run(d)
        c = compare(d, js)
        ok &= all(v['n_failures'] == 0 for v in c.values())
        results['datasets'][d] = {'panel': c, 'rings_at_start': js['rings'], 'timing_s': js['timing_s']}
        for col, v in c.items():
            print(f"{d:26s} {col:12s} {v['compared']:4d} unit-years  max rel diff {v['max_rel_diff']:.2e}  failures {v['n_failures']}", flush=True)
        print(f"{'':26s} rings at La Paz: mean {js['timing_s']['mean']:.1f} s, pw {js['timing_s']['pw']:.1f} s, map {js['timing_s']['map_max']:.1f} s", flush=True)
    (HERE / 'results.json').write_text(json.dumps(results, indent=1, ensure_ascii=False) + '\n')
    print('APPS = PANELS' if ok else 'APPS != PANELS')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
