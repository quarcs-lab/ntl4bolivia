"""The monthly dataset's seam check (evaluation/CRITERIA.md, amendment 2; parameters in amendments/*-monthly.yaml).

M1 (seam continuity by fifth, on blocks of 12 same-calendar-month changes), M2 (its power, and its false-alarm rate
at delta 0), M3 (the one-month jump March -> April 2012, seasonally adjusted by era), M4 (the January 2017 step,
descriptive), and the decision rule: whether viirs-like-monthly-reharmonized is
built. The z scores and rank p are C1's (run.py `standardize`). Refuses to run unless the amendment is frozen and
matches criteria.lock (lock.py).

Writes, byte-stable:
    evaluation/results/monthly/<dataset>/<statistic>.json     every number
    evaluation/results/monthly/decision.json                  the decision rule's inputs and verdict
    evaluation/MONTHLY.md                                     the report

--placebo YYYY-MM tests the machinery at a placebo seam (that month -> the next, inside one era; its block is left
out of the reference): it reads the draft or frozen parameters, writes nothing, and is not the seam check.

    cd pipelines && uv run python ../evaluation/monthly.py [--placebo 2005-03]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(REPO / 'pipelines'), str(HERE)]
import lock  # noqa: E402
from registry import ALL_DS, MONTHS  # noqa: E402
from run import r10, standardize  # noqa: E402

OUT = HERE / 'results' / 'monthly'


def params(placebo=False):
    frozen = sorted((HERE / 'amendments').glob('*-monthly.yaml'))
    if frozen:
        return yaml.safe_load(frozen[-1].read_text()), frozen[-1]
    if not placebo:
        raise SystemExit('amendment 2 is not frozen (no amendments/<date>-monthly.yaml): only --placebo can run')
    return yaml.safe_load((HERE / 'amendments' / 'monthly.draft.yaml').read_text()), None


def shift(p, k):
    """The period k months after p ('YYYY-MM')."""
    y, m = divmod(int(p[:4]) * 12 + int(p[5:]) - 1 + k, 12)
    return f'{y}-{m + 1:02d}'


def era(C, p):
    for e, (a, b) in C['eras'].items():
        if a <= p <= b:
            return int(e)
    return None


def crosses(a, b, cut):
    """Whether the change a -> b crosses the cut (c0, c1): a <= c0 and c1 <= b."""
    return a <= cut[0] and cut[1] <= b


def window_ok(C, t):
    """An ordinary window: both months in one era, not crossing the step."""
    u = shift(t, C['window_months'])
    return u in MONTHS and era(C, t) is not None and era(C, t) == era(C, u) and not crosses(t, u, C['step'])


def load(d, stat, C):
    P = pd.read_csv(ALL_DS[d].folder / 'data' / 'panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'period', stat])
    W = P.pivot(index='geo_id', columns='period', values=stat).sort_index()[MONTHS]
    U = pd.read_csv(REPO / C['fifths']['file'], dtype={'geo_id': str}).set_index('geo_id').loc[W.index]
    return np.log(W.where(W > 0)), U[C['fifths']['column']].to_numpy()


def fifth_medians(LN, Q, a, b):
    d = (LN[b] - LN[a]).to_numpy()
    return np.array([np.nanmedian(d[(Q == q) & np.isfinite(d)]) if ((Q == q) & np.isfinite(d)).any() else np.nan
                     for q in range(1, 6)])


def test(target, refs, g, lvl):
    """C1's test of a 5-vector (fifths) against reference 5-vectors: by fifth and the gradient."""
    by = {}
    for q in range(5):
        z, p = standardize(target[q], [r[q] for r in refs])
        by[q + 1] = dict(value=float(target[q]), z=z, rank_p=p, fails=bool(p <= lvl))
    g1, g5 = g[0] - 1, g[1] - 1
    zg, pg = standardize(target[g1] - target[g5], [r[g1] - r[g5] for r in refs])
    grad = dict(value=float(target[g1] - target[g5]), z=zg, rank_p=pg, fails=bool(pg <= lvl))
    return dict(by_fifth=by, gradient=grad, passes=bool(not any(v['fails'] for v in by.values()) and not grad['fails']))


def flagged(target, refs, g, lvl):
    return not test(target, refs, g, lvl)['passes']


def power(refs, prof, deltas, g, lvl):
    """C2's injection: each reference in turn as a placebo with delta x profile added, the others as reference."""
    out = {}
    for delta in deltas:
        hits = sum(flagged(r + delta * prof, refs[:i] + refs[i + 1:], g, lvl) for i, r in enumerate(refs))
        out[str(delta)] = hits / len(refs)
    return out


def blocks(C, cut):
    """The ordinary blocks (12 consecutive ordinary windows), and the block of the 12 windows crossing `cut`."""
    k = C['block_windows']
    ok = [t for t in MONTHS if window_ok(C, t)]
    okset = set(ok)
    ordinary = [[shift(t, i) for i in range(k)] for t in ok if all(shift(t, i) in okset for i in range(k))]
    first = shift(cut[1], -C['window_months'])                # the first window ending at the cut's second month
    seam = [shift(first, i) for i in range(k)]
    return ordinary, seam


def block_stat(med, blk):
    return np.mean([med[t] for t in blk], axis=0)


def adjusted(LN, C):
    """Each unit's log series minus its era's calendar-month profile: for era e and calendar month c, the mean over
    the era's years of ln m in month c, centred on the era's mean of those 12 means (a unit-era's missing months are
    left out of its means)."""
    A = LN.copy()
    cal = np.array([int(p[5:]) for p in LN.columns])
    eras = np.array([era(C, p) for p in LN.columns])
    for e in sorted(set(eras)):
        sel = eras == e
        prof = np.stack([np.nanmean(LN.to_numpy()[:, sel & (cal == c)], axis=1) for c in range(1, 13)], axis=1)
        with np.errstate(invalid='ignore'):
            prof = prof - np.nanmean(prof, axis=1, keepdims=True)
        for c in range(1, 13):
            cols = sel & (cal == c)
            A.loc[:, cols] = LN.loc[:, cols].to_numpy() - prof[:, [c - 1]]
    return A


def one_month(C, cut):
    """Every one-month change t -> t + 1 inside one era that does not cross the step, other than `cut`."""
    return [(a, shift(a, 1)) for a in MONTHS if shift(a, 1) in MONTHS and (a, shift(a, 1)) != tuple(cut)
            and era(C, a) == era(C, shift(a, 1)) and not crosses(a, shift(a, 1), C['step'])]


def one(d, stat, C, seam_cut, placebo=False):
    LN, Q = load(d, stat, C)
    lvl1, g = C['M1']['pass_level'], C['M1']['gradient']
    prof = np.array([C['M2']['profile'][q] for q in range(1, 6)], float)
    wm = C['window_months']
    med = {t: fifth_medians(LN, Q, t, shift(t, wm)) for t in MONTHS if shift(t, wm) in MONTHS}
    ordinary, seam_blk = blocks(C, seam_cut)
    if placebo:
        ordinary = [b for b in ordinary if b != seam_blk]
    refs = [block_stat(med, b) for b in ordinary]
    res = {'dataset': d, 'statistic': stat, 'seam': list(seam_cut), 'placebo': placebo,
           'windows_ordinary': sum(window_ok(C, t) for t in MONTHS), 'blocks_ordinary': len(ordinary),
           'seam_block': [seam_blk[0], seam_blk[-1]]}
    res['M1'] = test(block_stat(med, seam_blk), refs, g, lvl1)
    pw = power(refs, prof, [0.0] + C['M2']['deltas'], g, lvl1)
    res['M2'] = dict(power={k: v for k, v in pw.items() if k != '0.0'}, false_alarm=pw['0.0'], gate_delta=C['M2']['gate_delta'],
                     gate_power=C['M2']['gate_power'], has_power=bool(pw[str(C['M2']['gate_delta'])] >= C['M2']['gate_power']))
    SA = adjusted(LN, C)
    pairs = one_month(C, seam_cut)
    if placebo:
        pairs = [w for w in pairs if w != tuple(seam_cut)]
    mref = [fifth_medians(SA, Q, a, b) for a, b in pairs]
    p3 = power(mref, prof, [0.0] + C['M3']['deltas'], C['M3']['gradient'], C['M3']['pass_level'])
    res['M3'] = dict(changes_ordinary=len(pairs), **test(fifth_medians(SA, Q, *seam_cut), mref, C['M3']['gradient'], C['M3']['pass_level']),
                     power={k: v for k, v in p3.items() if k != '0.0'}, false_alarm=p3['0.0'],
                     has_power=bool(p3[str(C['M2']['gate_delta'])] >= C['M2']['gate_power']))
    if not placebo:
        step = tuple(C['step'])
        _, step_blk = blocks(C, step)
        spairs = [w for w in one_month(C, step) if w != step]
        res['M4'] = dict(block=test(block_stat(med, step_blk), refs, g, lvl1), step_block=[step_blk[0], step_blk[-1]],
                         one_month=dict(changes_ordinary=len(spairs),
                                        **test(fifth_medians(SA, Q, *step), [fifth_medians(SA, Q, a, b) for a, b in spairs], g, lvl1)))
    res['seam_check_passes'] = bool(res['M1']['passes'] and res['M2']['has_power'] and res['M3']['passes'])
    return res


def report(R, dec, C, path):
    L = ['# The monthly dataset\'s seam check (amendment 2)', '',
         f'Frozen parameters: `evaluation/amendments/{path.name}`. Rule (owner, {C["decision"]["owner"]}): '
         f'`{C["decision"]["build"]}` is built unless, for both statistics, M1 passes, M2\'s power at '
         f'δ = {C["M2"]["gate_delta"]} is at least {C["M2"]["gate_power"]}, and M3 passes.', '',
         f'**Verdict: {"reharmonize" if dec["reharmonize"] else "no reharmonization"}.** {dec["why"]}', '']
    for r in R:
        L += [f'## `{r["dataset"]}/{r["statistic"]}`', '',
              f'Seam {r["seam"][0]} → {r["seam"][1]}; {r["blocks_ordinary"]} ordinary blocks; M3 against '
              f'{r["M3"]["changes_ordinary"]} seasonally adjusted one-month changes.', '',
              '| | Q1 | Q2 | Q3 | Q4 | Q5 | Q1 − Q5 | passes |', '|---|---|---|---|---|---|---|---|']
        for k, lab in (('M1', 'M1 seam block, z (rank p)'), ('M3', 'M3 March → April 2012, adjusted, z (rank p)')):
            t = r[k]
            cells = [f'{t["by_fifth"][q]["z"]:.2f} ({t["by_fifth"][q]["rank_p"]:.3f})' for q in range(1, 6)]
            L.append(f'| {lab} | ' + ' | '.join(cells) + f' | {t["gradient"]["z"]:.2f} ({t["gradient"]["rank_p"]:.3f}) | '
                     + ('yes' if t['passes'] else 'no') + ' |')
        for k, lab in (('block', 'M4 step block (descriptive)'), ('one_month', 'M4 Dec 2016 → Jan 2017, adjusted (descriptive)')):
            t = r['M4'][k]
            cells = [f'{t["by_fifth"][q]["z"]:.2f} ({t["by_fifth"][q]["rank_p"]:.3f})' for q in range(1, 6)]
            L.append(f'| {lab} | ' + ' | '.join(cells) + f' | {t["gradient"]["z"]:.2f} ({t["gradient"]["rank_p"]:.3f}) | '
                     + ('yes' if t['passes'] else 'no') + ' |')
        p2, p3 = r['M2']['power'], r['M3']['power']
        L += ['', f'M2 power (δ = 0.25 / 0.5 / 1.0): {p2["0.25"]:.2f} / {p2["0.5"]:.2f} / {p2["1.0"]:.2f}'
              f' ({"enough" if r["M2"]["has_power"] else "not enough"}); false alarms at δ = 0: {r["M2"]["false_alarm"]:.2f}. '
              f'M3 power (reported): {p3["0.25"]:.2f} / {p3["0.5"]:.2f} / {p3["1.0"]:.2f}; false alarms: {r["M3"]["false_alarm"]:.2f}.', '']
    L += ['The monthly datasets are not evaluated by C3–C10 (their benchmarks are annual) and receive no '
          'recommendation for levels, growth within an era or growth across the seam.', '']
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--placebo', help='a placebo seam month YYYY-MM (the change to the next month)')
    a = ap.parse_args()
    C, path = params(placebo=bool(a.placebo))
    if a.placebo:
        cut = (a.placebo, shift(a.placebo, 1))
        for d in C['datasets']:
            for s in C['statistics']:
                r = one(d, s, C, cut, placebo=True)
                rd = lambda d: {k: round(v, 2) for k, v in d.items()}
                print(s, 'placebo', cut, 'M1 passes', r['M1']['passes'], {q: round(v['z'], 2) for q, v in r['M1']['by_fifth'].items()},
                      'grad', round(r['M1']['gradient']['z'], 2), '| M2', rd(r['M2']['power']), 'false alarm', round(r['M2']['false_alarm'], 3),
                      '| M3 passes', r['M3']['passes'], {q: round(v['z'], 2) for q, v in r['M3']['by_fifth'].items()},
                      '| M3 power', rd(r['M3']['power']), 'false alarm', round(r['M3']['false_alarm'], 3), '| refs', r['M3']['changes_ordinary'])
        return
    lock.check()
    if lock.digest(path.relative_to(REPO).as_posix()) not in {h for h, _, _ in lock.entries()}:
        raise SystemExit(f'{path.name} is not in criteria.lock')
    R = []
    for d in C['datasets']:
        for s in C['statistics']:
            r = one(d, s, C, tuple(C['seam']))
            (OUT / d).mkdir(parents=True, exist_ok=True)
            (OUT / d / f'{s}.json').write_text(json.dumps(r10(r), indent=1, sort_keys=True) + '\n')
            R.append(r)
    miss = [f'{r["dataset"]}/{r["statistic"]}: ' + ', '.join(k for k, ok in (('M1', r['M1']['passes']), ('M2 power', r['M2']['has_power']),
                                                                              ('M3', r['M3']['passes'])) if not ok)
            for r in R if not r['seam_check_passes']]
    dec = {'rule': C['decision'], 'reharmonize': bool(miss), 'missed': miss,
           'why': ('Missed: ' + '; '.join(miss) + '.') if miss else 'Both statistics pass M1 and M3 with M2 power at the gate.'}
    (OUT / 'decision.json').write_text(json.dumps(r10(dec), indent=1, sort_keys=True, default=str) + '\n')
    (HERE / 'MONTHLY.md').write_text(report(R, dec, C, path))
    print('reharmonize' if dec['reharmonize'] else 'no reharmonization', dec['why'])


if __name__ == '__main__':
    main()
