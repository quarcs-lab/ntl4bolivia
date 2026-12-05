"""What the statistics of the original datasets look like: the evidence the documents quote.

For each series and statistic, in 2001, 2013 and 2024: the distribution over the 343 units (quantiles), the
share of units at 0 and missing; the Spearman rank correlations among the menu statistics in 2024; and the
values of three reference units (Santa Cruz de la Sierra, El Alto, and a dark unit) in 2024.
Output: pipelines/originals/results/stats_summary.json

Usage:  uv run python originals/summarize_stats.py [--print]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
from registry import DS, SERIES, STATS  # noqa: E402

YEARS = (2001, 2013, 2024)
REF = {'070101': 'Santa Cruz de la Sierra', '020105': 'El Alto'}


def r6(v):
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else float(f'{v:.6g}')


def main():
    out = {}
    for s in SERIES:
        d = DS[f'{s}-original']
        P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
        cols = [st.id for st in d.stats()]
        dist = {}
        for c in cols:
            dist[c] = {}
            for y in YEARS:
                v = P.loc[P.year == y, c]
                if v.isna().all():
                    continue
                q = v.quantile([0, .1, .5, .9, 1]).tolist()
                dist[c][y] = {'min': r6(q[0]), 'p10': r6(q[1]), 'median': r6(q[2]), 'p90': r6(q[3]), 'max': r6(q[4]),
                              'share_zero': r6((v == 0).mean()), 'share_missing': r6(v.isna().mean())}
        menu = [c for c in cols if STATS[c].menu]
        y = P[P.year == 2024]
        rho = y[menu].rank().corr()
        dark = y.sort_values(['ntl_mean', 'geo_id']).iloc[0]
        refs = {**REF, dark.ine_mun_id: f'{dark.mun_name} (the darkest in 2024)'}
        sanity = {name: {c: r6(y.loc[y.ine_mun_id == i, c].iloc[0]) for c in cols} for i, name in refs.items()}
        out[s] = {'distribution': dist, 'spearman_2024': {a: {b: r6(rho.loc[a, b]) for b in menu} for a in menu},
                  'reference_units_2024': sanity}
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'stats_summary.json').write_text(json.dumps(out, indent=1, ensure_ascii=False))
    if '--print' in sys.argv:
        for s, o in out.items():
            print(f'\n=== {s}: distribution over the 343 units, 2024 (and share at 0 / missing in 2001 | 2024)')
            for c, by in o['distribution'].items():
                b = by.get(2024)
                if not b:
                    continue
                z01 = by.get(2001, {})
                print(f"{c:15s} p10 {b['p10']!s:>11} med {b['median']!s:>11} p90 {b['p90']!s:>11} max {b['max']!s:>11}   "
                      f"zero {z01.get('share_zero', '-')!s:>6}|{b['share_zero']!s:<6} miss {z01.get('share_missing', '-')!s:>6}|{b['share_missing']}")
            print('\nreference units, 2024:')
            for n, v in o['reference_units_2024'].items():
                print(' ', n, {k: v[k] for k in ('ntl_mean', 'ntl_max', 'ntl_sd', 'ntl_gini', 'share_lit', 'ntl_pw', 'ntl_pw_p90', 'pop_share_lit')})
            m = o['spearman_2024']
            print('\nSpearman 2024 (menu statistics):')
            ks = list(m)
            print(' ' * 15 + ''.join(f'{k[:7]:>8}' for k in ks))
            for a in ks:
                print(f'{a:15s}' + ''.join(f'{m[a][b]:8.2f}' for b in ks))


if __name__ == '__main__':
    main()
