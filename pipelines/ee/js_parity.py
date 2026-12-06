"""The JavaScript twin must give the same numbers as the Python pipeline.

Runs pipelines/ee/ntl_bolivia343.js under Node (node/parity.js) for the given years of both series and
compares every reduction, unit and property with the cached Python results (originals.py). The Earth
Engine access token is passed to Node in the environment only.
Output: ee/probes/results/js_parity.json

With --stats it compares the check of the statistics 2.0 adds (originals.py --stats, the cache in
ee_exports/<series>/stats/) instead; output ee/probes/results/js_parity_stats.json.

Usage:  uv run python ee/js_parity.py [--stats] [--series S] [years...]   (default: both series, every year 1992-2024)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import google.auth.transport.requests

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE)]
from auth import PROJECT, init  # noqa: E402
from grid import GRIDS, REPO  # noqa: E402

ee = init()
CACHE = REPO / 'datasets' / '_shared' / 'ee_exports'


CHUNK = 6
MONTHLY_SAMPLE = ['1992-04', '2000-09', '2011-12', '2012-03', '2012-04', '2014-01', '2016-12', '2017-01', '2020-04', '2024-12']


def token():
    c = ee.data.get_persistent_credentials()
    c.refresh(google.auth.transport.requests.Request())
    return c.token


def compare(py, js):
    worst, n, bad = 0.0, 0, []
    for k in py:
        if k not in ('unweighted', 'pw', 'pop', 'pw_tv', 'area', 'pw2', 'pop_lit'):
            continue
        for gid, props in py[k].items():
            jp = js[k].get(gid, {})
            for p, v in props.items():
                w = jp.get(p)
                n += 1
                if v is None or w is None:
                    if v != w:
                        bad.append((k, gid, p, v, w))
                    continue
                d = abs(v - w) / max(abs(v), 1e-300)
                worst = max(worst, d)
                if d > 1e-12:
                    bad.append((k, gid, p, v, w))
            if set(jp) != set(props):
                bad.append((k, gid, 'keys', sorted(set(props) ^ set(jp)), None))
    return n, worst, bad


def main():
    args = sys.argv[1:]
    stats = '--stats' in args
    if stats:
        args.remove('--stats')
    monthly = '--monthly' in args
    if monthly:
        args.remove('--monthly')
        return main_monthly(args, stats)
    only = None
    if '--series' in args:
        i = args.index('--series')
        only = args[i + 1]
        del args[i:i + 2]
    years = [int(y) for y in args] or list(range(1992, 2025))
    res_path = HERE / 'probes' / 'results' / ('js_parity_stats.json' if stats else 'js_parity.json')
    out = json.loads(res_path.read_text())['by_series_year'] if res_path.exists() else {}
    for series in GRIDS:
        if only and series != only:
            continue
        js = {}
        for i in range(0, len(years), CHUNK):        # chunks, each with a fresh one-hour token
            part = years[i:i + CHUNK]
            env = dict(os.environ, EE_TOKEN=token(), EE_PROJECT=PROJECT, **({'EE_STATS': '1'} if stats else {}))
            r = subprocess.run(['node', 'parity.js', series, *map(str, part)], cwd=HERE / 'node', env=env,
                               capture_output=True, text=True, check=True)
            js.update(json.loads(r.stdout))
            print(series, part[0], '-', part[-1], 'reduced by the JS twin', flush=True)
        for y in years:
            py = json.loads((CACHE / series / ('stats' if stats else '') / f'{y}.json').read_text())
            n, worst, bad = compare(py, js[str(y)])
            out[f'{series}:{y}'] = {'values': n, 'max_rel_diff': worst, 'mismatches': len(bad), 'first': bad[:5]}
            print(series, y, n, 'values; max rel diff', worst, '; mismatches', len(bad), flush=True)
    out = dict(sorted(out.items()))
    res = {'series_years_compared': len(out), 'all_equal': all(v['mismatches'] == 0 for v in out.values()),
           'by_series_year': out}
    res_path.write_text(json.dumps(res, indent=1))
    print('ALL EQUAL' if res['all_equal'] else 'MISMATCH')


def main_monthly(args, stats):
    periods = args or MONTHLY_SAMPLE
    name = 'js_parity_monthly_stats.json' if stats else 'js_parity_monthly.json'
    res_path = HERE / 'probes' / 'results' / name
    js = {}
    for i in range(0, len(periods), CHUNK):
        part = periods[i:i + CHUNK]
        env = dict(os.environ, EE_TOKEN=token(), EE_PROJECT=PROJECT, **({'EE_STATS': '1'} if stats else {}))
        r = subprocess.run(['node', 'parity.js', 'viirs-like', *part], cwd=HERE / 'node', env=env,
                           capture_output=True, text=True, check=True)
        js.update(json.loads(r.stdout))
        print('monthly', part[0], '-', part[-1], 'reduced by the JS twin', flush=True)
    out = {}
    for p in periods:
        py = json.loads((CACHE / 'viirs-like-monthly' / ('stats' if stats else '') / f'{p}.json').read_text())
        n, worst, bad = compare(py, js[p])
        out[p] = {'values': n, 'max_rel_diff': worst, 'mismatches': len(bad), 'first': bad[:5]}
        print('monthly', p, n, 'values; max rel diff', worst, '; mismatches', len(bad), flush=True)
    res = {'months_compared': len(out), 'all_equal': all(v['mismatches'] == 0 for v in out.values()), 'by_month': out}
    res_path.write_text(json.dumps(res, indent=1))
    print('ALL EQUAL' if res['all_equal'] else 'MISMATCH')


if __name__ == '__main__':
    main()
