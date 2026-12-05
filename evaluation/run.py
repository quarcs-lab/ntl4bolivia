"""The common evaluation (evaluation/CRITERIA.md, parameters in criteria.yaml, amendment 1 in amendments/).

Refuses to run unless the frozen files match criteria.lock (lock.py). The eight frozen labels of criteria.yaml
are, by amendment 1, the two linked statistics of the four 2.0 datasets: each reads its column of
datasets/<dataset>/data/panel.csv and, if reharmonized, its family's rows of validation/placebo_tasks.csv and
data/links.csv; the benchmarks come from datasets/_shared (units, census and atlas). The computation keeps the
frozen labels (they fix the order, Holm's families and the ties); the outputs name each one <dataset>/<statistic>.
Writes, byte-stable:
    evaluation/scorecard.csv, evaluation/scorecard.md, evaluation/RECOMMENDATION.md,
    evaluation/results/recommendation.json, evaluation/results/<dataset>/<statistic>.json
and then checks that, with the frozen labels put back, every output is the 1.0 evaluation's, byte for byte
(amendments/2026-12-05.v1.sha256).

    cd pipelines && uv run python ../evaluation/run.py
"""
import hashlib
import json
import re
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from scipy.stats import rankdata, spearmanr

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path[:0] = [str(REPO / 'pipelines'), str(REPO / 'pipelines' / 'reharmonize')]
sys.path.insert(0, str(HERE))
import lock  # noqa: E402
from registry import DS  # noqa: E402

SHARED = REPO / 'datasets' / '_shared'
OUT = HERE / 'results'
Z = 1.959963984540054


# ------------------------------------------------------------------------------------------ the labels
MAP = lock.relabel()           # frozen label -> {dataset, statistic, column, family, label}


def ds(i):
    """The 2.0 dataset of a frozen label."""
    return DS[MAP[i]['dataset']]


def family_rows(i, rel):
    """A reharmonized label's rows of one of its dataset's long files (1.0's file of its family)."""
    T = pd.read_csv(ds(i).folder / rel, dtype={'geo_id': str, 'family': str})
    return T[T.family == MAP[i]['family']].drop(columns='family').reset_index(drop=True)


_LABEL = re.compile(r'(?<![\w/-])(' + '|'.join(map(re.escape, MAP)) + r')(?![\w/-])')


def relabel(text, back=False):
    """Frozen labels -> <dataset>/<statistic> in a text (back=True: the reverse)."""
    if back:
        inv = {v['label']: k for k, v in MAP.items()}
        return re.compile(r'(?<![\w/-])(' + '|'.join(map(re.escape, inv)) + r')(?![\w/-])').sub(lambda m: inv[m.group(1)], text)
    return _LABEL.sub(lambda m: MAP[m.group(1)]['label'], text)


# ------------------------------------------------------------------------------------------ data
def load_inputs(C):
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'prov_id': str})
    gids = U.geo_id.tolist()
    panels = {}
    for i in C['datasets']:
        P = pd.read_csv(ds(i).folder / 'data' / 'panel.csv', dtype={'geo_id': str})
        M = P.pivot(index='geo_id', columns='year', values=MAP[i]['column']).reindex(gids)
        panels[i] = M
    cb = pd.read_csv(SHARED / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str})
    ca = pd.read_csv(SHARED / 'bolivia343_census_assets.csv', dtype={'geo_id': str})
    at = pd.read_csv(SHARED / 'bolivia343_sdsn_atlas_benchmarks.csv', dtype={'geo_id': str}, low_memory=False)
    at = at[at.indicator == 'index_sdg']
    B = {}
    for y in (1992, 2001, 2012, 2024):
        c = cb[cb.census_year == y].set_index('geo_id').reindex(gids)
        B[('elec_rate', y)] = c.elec_rate.to_numpy(float)
        B[('ln_pop_census', y)] = np.log(c.pop_census.to_numpy(float))
        B[('ln_pop_density', y)] = np.log(c.pop_census.to_numpy(float) / U.area_geod_km2.to_numpy(float))
    for y in (2001, 2012, 2024):
        B[('asset_index', y)] = ca[ca.census_year == y].set_index('geo_id').reindex(gids).asset_index.to_numpy(float)
    for y in (2012, 2024):
        B[('ids', y)] = at[at.ref_year == y].set_index('geo_id').reindex(gids).value.to_numpy(float)
    return U, gids, panels, B


def ln(M):
    return np.log(M.where(M > 0))


# ------------------------------------------------------------------------------------------ statistics
def partial_spearman(x, y, dept):
    """Spearman correlation within departments: ranks, demeaned by department, then Pearson.
    dept: integer codes 0..k-1."""
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 10:
        return np.nan
    rx, ry, g = rankdata(x[ok]), rankdata(y[ok]), dept[ok]
    n = np.bincount(g)
    nz = np.maximum(n, 1)
    rx = rx - (np.bincount(g, weights=rx) / nz)[g]
    ry = ry - (np.bincount(g, weights=ry) / nz)[g]
    den = np.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float((rx * ry).sum() / den) if den > 0 else np.nan


class Boot:
    """Province-cluster bootstrap: the same draws for every dataset (paired comparisons)."""

    def __init__(self, U, draws, seed):
        prov = U.prov_id.to_numpy()
        self.provs = np.unique(prov)
        idx = {p: np.flatnonzero(prov == p) for p in self.provs}
        rng = np.random.default_rng(seed)
        self.samples = []
        for _ in range(draws):
            pick = rng.choice(self.provs, size=len(self.provs), replace=True)
            self.samples.append(np.concatenate([idx[p] for p in pick]))

    def run(self, f):
        return np.array([f(s) for s in self.samples])


def ci(draws, level):
    a = (1 - level) / 2
    d = draws[np.isfinite(draws)]
    return [float(np.quantile(d, a)), float(np.quantile(d, 1 - a))] if len(d) else [None, None]


def holm(p):
    """Holm step-down adjusted p-values, in the input order."""
    p = np.asarray(p, float)
    o = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    run = 0.0
    for k, i in enumerate(o):
        run = max(run, min(1.0, (m - k) * p[i]))
        adj[i] = run
    return adj


def r10(x):
    """Round floats to 10 significant digits (byte-stable output)."""
    if isinstance(x, float):
        return float(f'{x:.10g}') if np.isfinite(x) else None
    if isinstance(x, dict):
        return {str(k): r10(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [r10(v) for v in x]
    if isinstance(x, (np.floating,)):
        return r10(float(x))
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


# ------------------------------------------------------------------------------------------ C1, C2
def windows(C, s, L):
    S = C['series'][s]
    out = []
    for e0, e1 in S['eras'].values():
        for t in range(e0, e1 - L + 1):
            yrs = set(range(t, t + L + 1))
            if yrs & set(S['partial_years']):
                continue
            if t < C['step_year'] <= t + L:
                continue
            out.append((t, t + L))
    return out


def fifth_medians(LN, Q, t0, t1):
    d = (LN[t1] - LN[t0]).to_numpy()
    return {q: float(np.nanmedian(d[(Q == q) & np.isfinite(d)])) if ((Q == q) & np.isfinite(d)).any() else np.nan
            for q in range(1, 6)}


def standardize(target, others):
    others = np.asarray(others, float)
    others = others[np.isfinite(others)]
    med = np.median(others)
    mad = 1.4826 * np.median(np.abs(others - med))
    zt = (target - med) / mad if mad > 0 else np.nan
    zo = (others - med) / mad if mad > 0 else np.full(len(others), np.nan)
    p = (np.sum(np.abs(zo) >= abs(zt)) + 1) / (len(zo) + 1) if np.isfinite(zt) else np.nan
    return float(zt), float(p)


def c1_c2(C, d, LN, Q):
    s = d.series.key
    a, b = C['series'][s]['seam']
    W = windows(C, s, b - a)
    med = {w: fifth_medians(LN, Q, *w) for w in W}
    seam = fifth_medians(LN, Q, a, b)
    g1, g5 = C['C1']['gradient']
    lvl = C['C1']['pass_level']
    out = dict(seam=[a, b], ordinary_windows=len(W), by_fifth={})
    passed = True
    for q in range(1, 6):
        z, p = standardize(seam[q], [med[w][q] for w in W])
        out['by_fifth'][q] = dict(seam_median_change=seam[q], z=z, rank_p=p, fails=bool(p <= lvl))
        passed &= not (p <= lvl)
    zg, pg = standardize(seam[g1] - seam[g5], [med[w][g1] - med[w][g5] for w in W])
    out['gradient'] = dict(z=zg, rank_p=pg, fails=bool(pg <= lvl))
    passed &= not (pg <= lvl)
    out['passes'] = bool(passed)
    # C2: each ordinary window in turn as a placebo seam with an injected graded shift
    prof = {int(k): v for k, v in C['C2']['profile'].items()}
    power = {}
    for delta in C['C2']['deltas']:
        flagged = 0
        for w0 in W:
            rest = [w for w in W if w != w0]
            inj = {q: med[w0][q] + delta * prof[q] for q in range(1, 6)}
            hit = any(standardize(inj[q], [med[w][q] for w in rest])[1] <= lvl for q in range(1, 6))
            hit |= standardize(inj[g1] - inj[g5], [med[w][g1] - med[w][g5] for w in rest])[1] <= lvl
            flagged += bool(hit)
        power[str(delta)] = flagged / len(W)
    c2 = dict(power=power, gate_delta=C['C2']['gate_delta'], gate_power=C['C2']['gate_power'],
              has_power=bool(power[str(C['C2']['gate_delta'])] >= C['C2']['gate_power']))
    return out, c2


# ------------------------------------------------------------------------------------------ C3, C4, C5
def rho_family(LN, B, pairs, dept, boot, level):
    """pairs: list of (label, x array, y array). Returns per pair rho + CI, the mean and its draws."""
    res, draws = {}, []
    for lab, x, y in pairs:
        r = partial_spearman(x, y, dept)
        dr = boot.run(lambda s: partial_spearman(x[s], y[s], dept[s]))
        res[lab] = dict(rho=r, ci=ci(dr, level), n=int((np.isfinite(x) & np.isfinite(y)).sum()))
        draws.append(dr)
    D = np.vstack(draws)
    mean_draws = np.nanmean(D, axis=0)
    mean = float(np.nanmean([v['rho'] for v in res.values()]))
    return dict(rho=res, mean_rho=mean, mean_ci=ci(mean_draws, level)), mean_draws


def change_pairs(LN, B, windows_, names):
    out = []
    for t0, t1 in windows_:
        x = (LN[t1] - LN[t0]).to_numpy()
        for n in names:
            if (n, t0) in B and (n, t1) in B:
                out.append((f'{n} {t0}-{t1}', x, B[(n, t1)] - B[(n, t0)]))
    return out


def level_pairs(LN, B, years, names):
    out = []
    for y in years:
        x = LN[y].to_numpy()
        for n in names:
            if (n, y) in B:
                out.append((f'{n} {y}', x, B[(n, y)]))
    return out


# ------------------------------------------------------------------------------------------ C8, C9, C10
def c8_c9(i, C):
    from link import error_scales
    T = family_rows(i, 'validation/placebo_tasks.csv')
    both = T.dropna(subset=['err', 'err_persistence'])
    c8 = dict(tasks=int(T.task.nunique()),
              median_abs_error=float(both.err.abs().median()),
              median_abs_error_persistence=float(both.err_persistence.abs().median()),
              by_fifth={int(q): dict(method=float(g.err.abs().median()), persistence=float(g.err_persistence.abs().median()),
                                     n=int(len(g))) for q, g in both.groupby('fifth')})
    c8['beats_persistence'] = bool(c8['median_abs_error'] < c8['median_abs_error_persistence'])
    E = T.dropna(subset=['err'])
    inside = []
    for t in sorted(E.task.unique()):
        tr, te = E[E.task != t], E[E.task == t]
        sc = error_scales(tr.err.to_numpy(), tr.fifth.to_numpy(), tr.task.to_numpy())
        half = np.array([Z * np.hypot(sc[q]['sd'], sc[q]['common_sd']) for q in te.fifth])
        inside.append(pd.DataFrame(dict(fifth=te.fifth.to_numpy(), task=t, inside=np.abs(te.err.to_numpy()) <= half)))
    I = pd.concat(inside)
    cov = {int(q): float(g.inside.mean()) for q, g in I.groupby('fifth')}
    c9 = dict(coverage_by_fifth=cov, n_by_fifth={int(q): int(len(g)) for q, g in I.groupby('fifth')},
              overall=float(I.inside.mean()), threshold=C['C9']['threshold'],
              meets_threshold=bool(min(cov.values()) >= C['C9']['threshold']))
    return c8, c9


def c10(i, d, LN, Q, C):
    K = family_rows(i, 'data/links.csv').set_index('geo_id').reindex(LN.index)
    a = C['C10']['anchor_year']
    n1, n2 = C['C10']['neighbours']
    if d.series.key == 'viirs-like':
        anchor_ = LN[a].to_numpy()
    else:
        anchor_ = K.a_derived.to_numpy()
    dev = anchor_ - (LN[n1].to_numpy() + LN[n2].to_numpy()) / 2
    link = K.ln_L.to_numpy()
    ident = K.identified.to_numpy() == 1
    by = {}
    for q in range(1, 6):
        m = ident & (Q == q) & np.isfinite(dev) & np.isfinite(link)
        by[q] = dict(rho=float(spearmanr(link[m], dev[m]).statistic) if m.sum() >= 10 else None, n=int(m.sum()))
    ns = [v['n'] for v in by.values() if v['rho'] is not None]
    rs = [v['rho'] for v in by.values() if v['rho'] is not None]
    return dict(by_fifth=by, pooled_within_fifth=float(np.average(rs, weights=ns)) if ns else None)


# ------------------------------------------------------------------------------------------ C6, C7
def c6(C, panels, gids):
    out = {}
    for kind in ('original', 'reharmonized'):
        for w in ('mean', 'pw'):
            a, b = ln(panels[f'dmsp-like-{kind}-{w}']), ln(panels[f'viirs-like-{kind}-{w}'])
            r = {}
            for t0, t1 in C['C6']['windows']:
                x, y = (a[t1] - a[t0]).to_numpy(), (b[t1] - b[t0]).to_numpy()
                ok = np.isfinite(x) & np.isfinite(y)
                r[f'{t0}-{t1}'] = dict(rho=float(spearmanr(x[ok], y[ok]).statistic), n=int(ok.sum()))
            mean = float(np.mean([v['rho'] for v in r.values()]))
            for s in ('dmsp-like', 'viirs-like'):
                out[f'{s}-{kind}-{w}'] = dict(by_window=r, mean_rho=mean)
    return out


def c7(C, d, M, Q):
    s = d.series.key
    out, tot = {}, []
    for e, (y0, y1) in C['series'][s]['eras'].items():
        sub = M[[y for y in M.columns if y0 <= y <= y1]]
        bad = ~(sub > 0)
        out[f'era{e}'] = {int(q): float(bad[Q == q].to_numpy().mean()) for q in range(1, 6)}
        tot.append(bad.to_numpy().ravel())
    allb = np.concatenate(tot)
    return dict(by_era_fifth=out, overall=float(allb.mean()))


# ------------------------------------------------------------------------------------------ decisions
def compare(ids, draws, level=0.05):
    """Pairwise differences of mean rho on the paired bootstrap draws; Holm across the pairs.
    Returns {(i, j): +1 if i better, -1 if j better, 0 tied}."""
    pairs = list(combinations(ids, 2))
    ps, signs = [], []
    for i, j in pairs:
        dlt = draws[i] - draws[j]
        dlt = dlt[np.isfinite(dlt)]
        p = 2 * min((dlt <= 0).mean(), (dlt >= 0).mean()) if len(dlt) else 1.0
        ps.append(min(p, 1.0))
        signs.append(np.sign(np.median(dlt)) if len(dlt) else 0)
    adj = holm(ps) if ps else []
    return {pr: (int(sg) if a < level else 0) for pr, a, sg in zip(pairs, adj, signs)}, dict(zip([f'{i} vs {j}' for i, j in pairs], adj))


def choose(ids, primary, draws, tie_vals, simpler_key):
    """The best on the primary (highest mean rho); those not worse than it are tied; tie-breakers in order
    (each applies only if every tied dataset has a value), then the simpler dataset."""
    if not ids:
        return None, dict(reason='no eligible dataset')
    cmp, padj = compare(ids, draws)
    top = max(ids, key=lambda i: primary[i])

    def rel(a, b):          # +1: a better, -1: b better, 0: tied (Holm-adjusted bootstrap test)
        return cmp[(a, b)] if (a, b) in cmp else -cmp[(b, a)]

    tied = [i for i in ids if i == top or rel(top, i) == 0]
    trail = [dict(step='primary', best=top, tied=tied)]
    for name, vals, better in tie_vals:
        if len(tied) == 1:
            break
        if any(vals.get(i) is None for i in tied):
            trail.append(dict(step=name, skipped='not every tied dataset has a value'))
            continue
        bestv = (max if better == 'high' else min)(vals[i] for i in tied)
        tied = [i for i in tied if vals[i] == bestv]
        trail.append(dict(step=name, kept=tied))
    if len(tied) > 1:
        tied = sorted(tied, key=simpler_key)[:1]
        trail.append(dict(step='simpler', kept=tied))
    return tied[0], dict(trail=trail, holm_adjusted_p=padj)


# ------------------------------------------------------------------------------------------ main
def main():
    lock.check()
    C = yaml.safe_load((HERE / 'criteria.yaml').read_text())
    U, gids, panels, B = load_inputs(C)
    Q = U.fifth.to_numpy()
    dept = pd.factorize(U.dept)[0]
    boot = Boot(U, C['bootstrap']['draws'], C['seed'])
    lvl = C['bootstrap']['level']
    R = {i: {} for i in C['datasets']}
    draws = {'C3': {}, 'C4': {}, 'C5': {}}
    for i in C['datasets']:
        d = ds(i)
        s = d.series.key
        LN = ln(panels[i])
        R[i]['C1'], R[i]['C2'] = c1_c2(C, d, LN, Q)
        R[i]['C3'], draws['C3'][i] = rho_family(LN, B, change_pairs(LN, B, C['C3']['windows'][s], C['C3']['benchmarks']), dept, boot, lvl)
        R[i]['C4'], draws['C4'][i] = rho_family(LN, B, change_pairs(LN, B, C['C4']['windows'][s], C['C4']['benchmarks']), dept, boot, lvl)
        R[i]['C5'], draws['C5'][i] = rho_family(LN, B, level_pairs(LN, B, C['C5']['years'], C['C5']['benchmarks']), dept, boot, lvl)
        R[i]['C7'] = c7(C, d, panels[i], Q)
        if d.kind == 'reharmonized':
            R[i]['C8'], R[i]['C9'] = c8_c9(i, C)
            R[i]['C10'] = c10(i, d, LN, Q, C)
        else:
            for k in ('C8', 'C9', 'C10'):
                R[i][k] = dict(na='reharmonized datasets only')
        print(MAP[i]['label'], 'C1 pass', R[i]['C1']['passes'], 'C2', R[i]['C2']['power'], 'C3', round(R[i]['C3']['mean_rho'], 3),
              'C4', round(R[i]['C4']['mean_rho'], 3), 'C5', round(R[i]['C5']['mean_rho'], 3), flush=True)
    for i, v in c6(C, panels, gids).items():
        R[i]['C6'] = v

    simpler = lambda i: (0 if ds(i).kind == 'original' else 1, C['datasets'].index(i))
    rec = {}
    for s in ('dmsp-like', 'viirs-like'):
        ids = [i for i in C['datasets'] if ds(i).series.key == s]
        c7v = {i: R[i]['C7']['overall'] for i in ids}
        rec[('L', s)] = choose(ids, {i: R[i]['C5']['mean_rho'] for i in ids}, draws['C5'], [('C7', c7v, 'low')], simpler)
        rec[('W', s)] = choose(ids, {i: R[i]['C4']['mean_rho'] for i in ids}, draws['C4'], [('C7', c7v, 'low')], simpler)
        gate = [i for i in ids if R[i]['C1']['passes'] and R[i]['C2']['has_power']]
        if gate:
            tb = [('C8', {i: (R[i]['C8'].get('beats_persistence') if 'na' not in R[i]['C8'] else None) for i in gate}, 'high'),
                  ('C9', {i: (R[i]['C9'].get('meets_threshold') if 'na' not in R[i]['C9'] else None) for i in gate}, 'high'),
                  ('C6', {i: R[i]['C6']['mean_rho'] for i in gate}, 'high')]
            rec[('S', s)] = choose(gate, {i: R[i]['C3']['mean_rho'] for i in gate}, draws['C3'], tb, simpler)
        else:
            why = {i: ', '.join(x for x, bad in (('fails C1', not R[i]['C1']['passes']),
                                                 ('C2 power below the gate', not R[i]['C2']['has_power'])) if bad) for i in ids}
            rec[('S', s)] = (None, dict(reason='no dataset passes the seam gate', failed=why))
    ids8 = C['datasets']
    rec[('L', 'overall')] = choose(ids8, {i: R[i]['C5']['mean_rho'] for i in ids8}, draws['C5'],
                                   [('C7', {i: R[i]['C7']['overall'] for i in ids8}, 'low')], simpler)
    write(C, R, rec)
    check_v1()


def results_path(i):
    return OUT / MAP[i]['dataset'] / f"{MAP[i]['statistic']}.json"


def write(C, R, rec):
    """Every output, with each frozen label written as <dataset>/<statistic> (amendment 1)."""
    for i, v in R.items():
        results_path(i).parent.mkdir(parents=True, exist_ok=True)
        results_path(i).write_text(relabel(json.dumps(r10(v), indent=1, sort_keys=True) + '\n'))
    recj = {f'{p}:{s}': dict(choice=c, detail=r10(det)) for (p, s), (c, det) in rec.items()}
    (OUT / 'recommendation.json').write_text(relabel(json.dumps(recj, indent=1, sort_keys=True) + '\n'))
    # scorecard: one row per dataset x criterion x statistic
    rows = []
    for i, v in R.items():
        rows += [(i, 'C1', 'passes', v['C1']['passes'])]
        rows += [(i, 'C1', f'z_fifth{q}', x['z']) for q, x in v['C1']['by_fifth'].items()]
        rows += [(i, 'C1', 'z_gradient', v['C1']['gradient']['z'])]
        rows += [(i, 'C2', f'power_delta{k}', x) for k, x in v['C2']['power'].items()]
        for c in ('C3', 'C4', 'C5'):
            rows += [(i, c, 'mean_rho', v[c]['mean_rho']), (i, c, 'mean_rho_lo', v[c]['mean_ci'][0]), (i, c, 'mean_rho_hi', v[c]['mean_ci'][1])]
            rows += [(i, c, f'rho {k}', x['rho']) for k, x in v[c]['rho'].items()]
        rows += [(i, 'C6', 'mean_rho', v['C6']['mean_rho'])]
        rows += [(i, 'C7', 'overall', v['C7']['overall'])]
        if 'na' not in v['C8']:
            rows += [(i, 'C8', 'median_abs_error', v['C8']['median_abs_error']), (i, 'C8', 'median_abs_error_persistence', v['C8']['median_abs_error_persistence']),
                     (i, 'C8', 'beats_persistence', v['C8']['beats_persistence'])]
            rows += [(i, 'C9', f'coverage_fifth{q}', x) for q, x in v['C9']['coverage_by_fifth'].items()]
            rows += [(i, 'C9', 'meets_threshold', v['C9']['meets_threshold'])]
            rows += [(i, 'C10', 'pooled_within_fifth_rho', v['C10']['pooled_within_fifth'])]
    S = pd.DataFrame(rows, columns=['dataset', 'criterion', 'statistic', 'value'])
    S['value'] = S.value.map(lambda x: x if isinstance(x, (bool, np.bool_)) else (f'{x:.6g}' if x is not None and np.isfinite(x) else ''))
    (HERE / 'scorecard.csv').write_text(relabel(S.to_csv(index=False)))
    # scorecard.md
    ids = C['datasets']
    def cell(i, c, k):
        v = S[(S.dataset == i) & (S.criterion == c) & (S.statistic == k)].value
        return str(v.iloc[0]) if len(v) else 'n/a'
    hdr = ['dataset', 'C1 seam passes', 'C2 power δ=0.5', 'C3 ρ (S)', 'C4 ρ (W)', 'C5 ρ (L)', 'C6 ρ', 'C7 zero/missing',
           'C8 beats persistence', 'C9 ≥ 0.90 all fifths', 'C10 ρ']
    lines = ['# Scorecard', '', f'Criteria: `evaluation/CRITERIA.md` (frozen {C["frozen"]}); every number: `evaluation/results/`.', '',
             '| ' + ' | '.join(hdr) + ' |', '|' + '---|' * len(hdr)]
    for i in ids:
        lines.append('| ' + ' | '.join([f'`{i}`', cell(i, 'C1', 'passes'), cell(i, 'C2', 'power_delta0.5'), cell(i, 'C3', 'mean_rho'),
                                        cell(i, 'C4', 'mean_rho'), cell(i, 'C5', 'mean_rho'), cell(i, 'C6', 'mean_rho'), cell(i, 'C7', 'overall'),
                                        cell(i, 'C8', 'beats_persistence'), cell(i, 'C9', 'meets_threshold'), cell(i, 'C10', 'pooled_within_fifth_rho')]) + ' |')
    (HERE / 'scorecard.md').write_text(relabel('\n'.join(lines) + '\n'))
    # RECOMMENDATION.md
    names = {'L': 'Levels (a cross-section in one year)', 'W': 'Growth within an era', 'S': 'Growth across the seam'}
    L_ = ['# Recommendation', '', 'Produced by `evaluation/run.py` from the decision rules frozen in `evaluation/CRITERIA.md` §4; '
          'the full trail of each decision is in `evaluation/results/recommendation.json`.', '']
    for p in ('L', 'W', 'S'):
        L_ += [f'## {names[p]}', '']
        for s in ('dmsp-like', 'viirs-like'):
            c, det = rec[(p, s)]
            if c is None:
                L_.append(f'- **{s}: none recommended** ({det["reason"]}: ' + '; '.join(f'`{i}` {w}' for i, w in det['failed'].items()) + ').')
            else:
                tr = det['trail']
                L_.append(f'- **{s}: `{c}`**, decided at step: ' + ' → '.join(t['step'] for t in tr) + '.')
        if p == 'L':
            c, det = rec[('L', 'overall')]
            L_.append(f'- **overall: `{c}`**, decided at step: ' + ' → '.join(t['step'] for t in det['trail']) + '.')
        else:
            L_.append('- overall: not compared (the windows of this criterion differ between the series).')
        L_.append('')
    (HERE / 'RECOMMENDATION.md').write_text(relabel('\n'.join(L_)))


def check_v1():
    """With the frozen labels put back, every output = the 1.0 evaluation's (amendment 1: no number changes)."""
    A = REPO / 'evaluation' / 'amendments' / '2026-12-05.v1.sha256'
    bad = []
    for line in A.read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        h, v1 = line.split()
        name = Path(v1).name
        i = name.removesuffix('.json')
        now = results_path(i) if i in MAP else REPO / v1
        if hashlib.sha256(relabel(now.read_text(), back=True).encode()).hexdigest() != h:
            bad.append(f'{now.relative_to(REPO)} (1.0: {v1})')
    if bad:
        sys.exit('the evaluation differs from 1.0 with the frozen labels put back: ' + '; '.join(bad))
    print('the evaluation = 1.0, byte for byte, with the frozen labels put back')


if __name__ == '__main__':
    main()
