"""A descriptive check of every statistic at the seam (not part of the frozen evaluation, which judges only the
plain mean and the PW mean: evaluation/CRITERIA.md, amendment 1).

For each series, kind and statistic of registry.SEAM_CHECK (the statistics of the 2.0-2.2 dashboard menu that scale
with light, fixed so that the check does not move with the menu; DECISIONS D26, D47): the median unit's log change across the seam
(VIIRS-like 2011 -> 2013, DMSP-like 2013 -> 2014), set against the same median over every ordinary window of the
same length inside one era (no partial year, not across January 2017), as criterion C1 does for the whole
sample: z = (seam - median of ordinary) / (1.4826 MAD of ordinary), and the seam's rank among all windows
(p = share of windows at least as far from the ordinary median, the seam included). z is missing where the
ordinary changes do not vary (MAD 0: integer DN maxima that never move in an ordinary year).
Output: pipelines/reharmonize/results/seam_stats.json

    uv run --project .. python seam_stats.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import record

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from registry import DS, SEAM_CHECK, SERIES, STATS  # noqa: E402

STEP = 2017


def windows(S, L):
    out = []
    for e0, e1 in (S.era1, S.era2):
        for t in range(e0, e1 - L + 1):
            if set(range(t, t + L + 1)) & set(S.partial_years) or t < STEP <= t + L:
                continue
            out.append((t, t + L))
    return out


def main():
    res = {}
    for s, S in SERIES.items():
        a, b = S.seam
        W = windows(S, b - a)
        res[s] = {'seam': [a, b], 'ordinary_windows': len(W), 'by_statistic': {}}
        for st in STATS.values():
            if st.id not in SEAM_CHECK or s not in st.series:
                continue
            row = {}
            for kind in ('original', 'reharmonized'):
                d = DS[f'{s}-{kind}']
                P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'year', d.col(st)])
                M = P.pivot(index='geo_id', columns='year', values=d.col(st))
                Lg = np.log(M.where(M > 0))
                med = lambda t0, t1: float(np.nanmedian(Lg[t1] - Lg[t0]))
                o = np.array([med(*w) for w in W])
                x = med(a, b)
                c = float(np.median(o))
                mad = 1.4826 * float(np.median(np.abs(o - c)))
                p = (int(np.sum(np.abs(o - c) >= abs(x - c))) + 1) / (len(o) + 1)
                row[kind] = {'seam_median_change': x, 'ordinary_median': c, 'ordinary_mad': mad,
                             'z': (x - c) / mad if mad > 0 else None, 'rank_p': p,
                             'family': st.family, 'evaluated': st.evaluated}
            res[s]['by_statistic'][st.id] = row
            print(s, f'{st.id:11s}', {k: (round(v['seam_median_change'], 3), None if v['z'] is None else round(v['z'], 1), round(v['rank_p'], 3))
                                      for k, v in row.items()}, flush=True)
    record('seam_stats', res)


if __name__ == '__main__':
    main()
