"""A descriptive check of the reharmonized monthly dataset at the seam and the January 2017 step (2.1; not part
of the frozen evaluation, whose amendment 2 judges only the original monthly dataset and decided that it be
reharmonized: evaluation/MONTHLY.md).

The frozen amendment's tests (evaluation/monthly.py: M1 the seam block, M2 its power, M3 the seasonally adjusted
March -> April 2012, M4 the January 2017 step), with its frozen parameters, run unchanged on both monthly
datasets' headline statistics: the original's ntl_mean and ntl_pw (the evaluation's numbers, again) and the
reharmonized dataset's ntl_mean_rh and ntl_pw_rh. With each run, in log points (the tests' z-scores are against a
very tight reference, so the sizes say more):
  excess        by fifth, the seam block's (M1) and the step block's (M4) 12-month log change less the median of the
                ordinary blocks
  excess_12m    the same with the log of 12-month means instead of the mean of monthly logs (the yearly level the
                link was fitted on): the 12 months from 2012-04 against the 12 before, against every such pair of
                consecutive 12-month spans inside one era that does not cross January 2017
  viirs_2012    the first VIIRS months: the mean, over the 12-month windows starting 2012-04 ... 2012-12, of each
                window's 12-month log change less the median of every ordinary window of the VIIRS era (flag_viirs_2012)
and the annual datasets' seam (evaluation C1's comparison, 2011 -> 2013 against the ordinary two-year changes), in
the same units: annual_2011_2013. Output: pipelines/reharmonize/results/seam_stats_monthly.json

    uv run --project .. python seam_stats_monthly.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import PIPE, record

sys.path[:0] = [str(PIPE.parent / 'evaluation'), str(PIPE)]
import monthly as EV  # noqa: E402  (evaluation/monthly.py)
from registry import ALL_DS  # noqa: E402

Q_ = None

RUNS = (('viirs-like-monthly-original', 'ntl_mean'), ('viirs-like-monthly-original', 'ntl_pw'),
        ('viirs-like-monthly-reharmonized', 'ntl_mean_rh'), ('viirs-like-monthly-reharmonized', 'ntl_pw_rh'))


def fifths(D):
    return np.array([np.nanmedian(D[Q_ == q]) for q in range(1, 6)])


def sizes(d, s, C):
    """The log-point sizes of the seam, the 2017 step and the first VIIRS months (see the docstring)."""
    global Q_
    LN, Q_ = EV.load(d, s, C)
    wm = C['window_months']
    med = {t: EV.fifth_medians(LN, Q_, t, EV.shift(t, wm)) for t in EV.MONTHS if EV.shift(t, wm) in EV.MONTHS}
    out = {'excess': {}}
    for lab, cut in (('seam', tuple(C['seam'])), ('step', tuple(C['step']))):
        ordinary, blk = EV.blocks(C, cut)
        refs = np.array([EV.block_stat(med, b) for b in ordinary])
        out['excess'][lab] = dict(zip(range(1, 6), (EV.block_stat(med, blk) - np.median(refs, 0)).tolist()))
    # 12-month means
    P = pd.read_csv(ALL_DS[d].folder / 'data' / 'panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'period', s])
    W = P.pivot(index='geo_id', columns='period', values=s).reindex(LN.index)
    cols, X = list(W.columns), W.to_numpy()
    cs = np.concatenate([np.zeros((X.shape[0], 1)), np.nancumsum(X, axis=1)], axis=1)
    ix = {p: i for i, p in enumerate(cols)}

    def lmean(a):
        m = (cs[:, ix[a] + 12] - cs[:, ix[a]]) / 12
        return np.log(np.where(m > 0, m, np.nan))

    def fm(a):
        return fifths(lmean(EV.shift(a, 12)) - lmean(a))

    def spans_ok(a):
        e = EV.shift(a, 23)
        return e in ix and EV.era(C, a) is not None and EV.era(C, a) == EV.era(C, e) and not EV.crosses(a, e, C['step'])
    refs = np.array([fm(a) for a in cols if spans_ok(a)])
    out['excess_12m'] = {'seam': dict(zip(range(1, 6), (fm(EV.shift(C['seam'][1], -12)) - np.median(refs, 0)).tolist())),
                         'spans_ordinary': len(refs)}
    # the first VIIRS months
    starts = [t for t in EV.MONTHS if t >= C['eras'][2][0] and EV.window_ok(C, t)]
    M = np.array([med[t] for t in starts])
    early = [i for i, t in enumerate(starts) if t <= '2012-12']
    out['viirs_2012'] = dict(zip(range(1, 6), (M[early] - np.median(M, 0)).mean(0).tolist()))
    out['viirs_2012_windows'] = [len(early), len(starts)]
    return out


def annual():
    """The annual datasets' seam in log points: 2011 -> 2013 less the median of the ordinary two-year changes (C1's)."""
    U = pd.read_csv(PIPE.parent / 'datasets' / '_shared' / 'units.csv', dtype={'geo_id': str}).set_index('geo_id')
    W2 = [(t, t + 2) for e0, e1 in ((1992, 2011), (2012, 2024)) for t in range(e0, e1 - 1)
          if not ({t, t + 1, t + 2} & {1992, 2012}) and not (t < 2017 <= t + 2)]
    out = {}
    for d, s in (('viirs-like-original', 'ntl_mean'), ('viirs-like-original', 'ntl_pw'),
                 ('viirs-like-reharmonized', 'ntl_mean_rh'), ('viirs-like-reharmonized', 'ntl_pw_rh')):
        P = pd.read_csv(ALL_DS[d].folder / 'data' / 'panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'year', s])
        W = P.pivot(index='geo_id', columns='year', values=s)
        L = np.log(W.where(W > 0))
        Q = U.fifth.reindex(L.index).to_numpy()
        f = lambda a, b: np.array([np.nanmedian((L[b] - L[a]).to_numpy()[Q == q]) for q in range(1, 6)])
        R = np.array([f(*w) for w in W2])
        out[f'{d}:{s}'] = dict(zip(range(1, 6), (f(2011, 2013) - np.median(R, 0)).tolist()))
    return out


def main():
    C, path = EV.params()
    res = {'parameters': path.relative_to(PIPE.parent).as_posix(), 'runs': {}, 'annual_2011_2013': annual()}
    for d, s in RUNS:
        r = EV.one(d, s, C, tuple(C['seam']))
        r['sizes'] = sizes(d, s, C)
        res['runs'][f'{d}:{s}'] = r
        z = lambda t: {q: round(v['z'], 2) for q, v in t['by_fifth'].items()} | {'Q1-Q5': round(t['gradient']['z'], 2)}
        print(f'{d}/{s}', '| M1', r['M1']['passes'], z(r['M1']), '| M3', r['M3']['passes'], z(r['M3']),
              '| M4 block', z(r['M4']['block']), '| M4 month', z(r['M4']['one_month']), flush=True)
        rd = lambda x: [round(v, 3) for v in x.values()]
        print('    excess seam', rd(r['sizes']['excess']['seam']), '| 12-month means', rd({k: v for k, v in r['sizes']['excess_12m']['seam'].items()}),
              '| step', rd(r['sizes']['excess']['step']), '| first VIIRS months', rd(r['sizes']['viirs_2012']), flush=True)
    record('seam_stats_monthly', res)


if __name__ == '__main__':
    main()
