"""The reharmonized monthly dataset (2.1): datasets/viirs-like-monthly-reharmonized/, from the two link families
run_viirs.py --monthly writes (work/reharmonize/products/viirs-like-monthly/{mean,pw}/). The recipe of
assemble_rh.py, by month:
    area statistics (ntl_mean, ntl_sum, ntl_min ... ntl_max, ntl_pc_census, ntl_sd)    the mean-link image
    population statistics (ntl_pw, ntl_pw_p10, _p50, _p90, ntl_pw_sd)                    the PW-link image
    sizes (n_px, n_px_all, pop_wp_2024)                                                   the original's
A family's image of a month is monthly_rh.image: a reconstructed month (to 2012-03) times the unit's link, a
VIIRS month its V* (less c0 on positive pixels from 2017-01, 0 below F). The headline columns, their intervals,
the source-scale columns, the dark flags and the links keep run_viirs.py's values. The source's own flags of the
month (observation gaps, fires, repeated months, the low first VIIRS months of 2012, and the shares) are carried
from the original monthly panel:
they describe the month's input, which a link does not change.

Gates (any failure stops the script), as assemble_rh.py:
  1. membership: the unit labels the images are painted on (units_ee) are the engine's pairs;
  2. the engine's ntl_mean and ntl_pw on the images = run_viirs.py's ntl_mean_rh and ntl_pw_rh within 1e-12;
  3. in a reconstructed month every scaled statistic = the original monthly dataset's times exp(link): order
     statistics exactly, the SD within 1e-10 of max(SD, mean), the rest within 1e-12;
  4. each department's and Bolivia's ntl_mean and ntl_pw = the n_px- and pop-weighted unit values within 1e-10.
Descriptive (in the report): the mean of each year's months against the annual reharmonized dataset, unit by unit;
and the monthly links (ln L) against the annual dataset's, unit by unit and family.

Outputs (datasets/viirs-like-monthly-reharmonized/): data/panel.csv, data/aggregates.csv, data/links.csv,
validation/placebo_tasks.csv, and pipelines/reharmonize/results/assemble_rh_monthly.json. The engine's results of
each month are kept in pipelines/work/monthly/rh/ (local pickles, written and read only by this script) so a rerun
resumes; --force starts again.
    uv run --project .. python assemble_rh_monthly.py [--workers 4] [--force]
"""
import argparse
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

import monthly_rh
from assemble_rh import FAMILY_COLS, IDS, ORDER, TOL, TOL_AGG, TOL_SD, TOL_SHAPE, rel, scaled
from common import PIPE, load, product_dir, record
from rasters import labels

sys.path[:0] = [str(PIPE / 'lib'), str(PIPE)]
from registry import DS, MDS, MONTHS, SHARED, STATS  # noqa: E402
from inequality import decomp_cols, six_digits  # noqa: E402

D = MDS['viirs-like-monthly-reharmonized']
O = MDS['viirs-like-monthly-original']
S = D.series
BASE = S.stats_key
NEW22 = [D.col(st) for st in D.stats() if st.shape]      # new in this dataset in 2.2: written to 6 significant digits (D39)
KEY = ['geo_id', 'year', 'month', 'period', 'era', S.phase_name]
SOURCE_FLAGS = ['flag_repeat_months', 'flag_obs_gap', 'flag_fire', 'flag_viirs_2012', 'obs_none_share', 'obs_none_light_share',
                'fire_share', 'fire_light_share']
# local caches only (pickles this pipeline writes in work/, never downloaded or committed)
ZORIG = PIPE / 'work' / 'monthly' / 'zonal'      # the original monthly dataset's engine results (assemble_monthly.py)
RWORK = PIPE / 'work' / 'monthly' / 'rh'
FAM = ('mean', 'pw')
_G = {}


def _init(c0, F, lnk):
    from zonal import Zonal
    _G.update(Z=Zonal(BASE), lab=labels(S.grid)[0], c0=c0, F=F, lnk=lnk)


def _month(t):
    """The engine's statistics of one month's two images, at the three levels (cached)."""
    path = RWORK / f'{t}.pkl'
    if path.exists():
        return t
    img = {w: monthly_rh.image(t, _G['lnk'][w], _G['lab'], _G['c0'], _G['F']) for w in FAM}
    x = monthly_rh.month(t)                       # the source month: which pixels are lit (D31)
    r = _G['Z'].year(int(t[:4]), x_mean=img['mean'], x_pw=img['pw'], x_lit=x)
    tmp = path.with_suffix('.part')
    pd.to_pickle(r, tmp)
    tmp.replace(path)
    return t


def main():
    from members import pairs
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    res = load('viirs_like_monthly')
    c0, F = res['c0'], res['floor']
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    gids = U.geo_id.tolist()
    pop = pd.read_csv(SHARED / 'bolivia343_population_annual_census.csv', dtype={'geo_id': str})[['geo_id', 'year', 'pop_census']]
    rep = {'c0': c0, 'floor': F, 'run_vs_engine': {}, 'identity': {}, 'aggregates_vs_weighted_units': {}, 'failures': []}
    # 1. membership
    lab, _ = labels(S.grid)
    u_, f_ = pairs(BASE)
    assert (lab > 0).sum() == len(f_) and (lab.ravel()[f_] - 1 == u_).all(), 'units_ee is not the membership'
    # the families, one row per unit-month in the same order
    fam = {w: pd.read_csv(product_dir(S.key, w) / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str}) for w in FAM}
    for c in KEY + IDS:
        assert fam['mean'][c].equals(fam['pw'][c]), f'the families differ in {c}'
    P = fam['mean'][KEY + IDS].copy()
    for w, f in fam.items():
        M = f'ntl_{w}_rh'
        for c in (M, f'{M}_lo', f'{M}_hi', M + '_rs', f'ln_{M}'):
            P[c] = f[c]
        for c in FAMILY_COLS:
            P[f'{c}_{w}'] = f[c]
    orig = pd.read_csv(O.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
    assert orig.geo_id.equals(P.geo_id) and orig.period.equals(P.period)
    for c in ['n_px', 'n_px_all', 'pop_wp_2024'] + SOURCE_FLAGS:
        P[c] = orig[c]
    # the link of each unit and family: one for every month
    lnk = {}
    for w in FAM:
        L = P.pivot(index='geo_id', columns='period', values=f'link_ln_{w}').reindex(gids)
        assert (L.nunique(axis=1, dropna=False) == 1).all(), f'{w}: a unit has more than one link'
        lnk[w] = L.iloc[:, 0].to_numpy()
    # the engine on every month's two images
    RWORK.mkdir(parents=True, exist_ok=True)
    if a.force:
        for p in RWORK.glob('*.pkl'):
            p.unlink()
    todo = [t for t in MONTHS if not (RWORK / f'{t}.pkl').exists()]
    if todo:
        print(f'engine: {len(todo)} of {len(MONTHS)} months to compute', flush=True)
        with Pool(a.workers, initializer=_init, initargs=(c0, F, lnk)) as pool:
            for i, _ in enumerate(pool.imap_unordered(_month, todo), 1):
                if i % 24 == 0 or i == len(todo):
                    print(f'  {i}/{len(todo)}', flush=True)
    Z = None
    unit, agg = [], {'dept': [], 'nation': []}
    ident = {c: 0.0 for c in scaled(D, 'mean', True) + scaled(D, 'pw', True)}
    for t in MONTHS:
        r = pd.read_pickle(RWORK / f'{t}.pkl')
        if Z is None:
            from zonal import Zonal
            Z = Zonal(BASE)
        assert r['unit'].zone.tolist() == gids
        ru = r['unit'].set_index('zone')
        pt = P[P.period == t].set_index('geo_id').reindex(gids)
        u = ru.reset_index().rename(columns={'zone': 'geo_id'})
        u.insert(2, 'period', t)
        unit.append(u)
        for lev in agg:
            g = r[lev].copy()
            g.insert(2, 'period', t)
            agg[lev].append(g)
        # 2. the headlines
        for w in FAM:
            k = f'ntl_{w}'
            rep['run_vs_engine'][k] = max(rep['run_vs_engine'].get(k, 0.0), rel(ru[k], pt[f'{k}_rh']))
        # 3. the identity with the original, in the reconstructed months
        if t < monthly_rh.SEAM:
            ro = pd.read_pickle(ZORIG / f'{t}.pkl')['unit'].set_index('zone').reindex(gids)
            for w in FAM:
                fac = np.exp(lnk[w])
                for c in scaled(D, w, True):
                    if STATS[c].shape:           # ignores scale: unchanged where the image is the source times a factor
                        ident[c] = max(ident[c], rel(ru[c], ro[c].to_numpy(), np.maximum(np.abs(ro[c].to_numpy()), 1.0)))
                        continue
                    want = ro[c].to_numpy() * fac
                    if c in ORDER:
                        e = 0.0 if np.array_equal(ru[c].to_numpy(), want, equal_nan=True) else np.inf
                    elif c == 'ntl_sd':
                        e = rel(ru[c], want, np.maximum(np.abs(want), ro.ntl_mean.to_numpy() * fac))
                    elif c == 'ntl_pw_sd':
                        e = rel(ru[c], want, np.maximum(np.abs(want), ro.ntl_pw.to_numpy() * fac))
                    else:
                        e = rel(ru[c], want)
                    ident[c] = max(ident[c], e)
        # 4. the aggregates against the weighted unit values
        for lev in agg:
            z = Z.zmap[lev]
            for k, wcol in (('ntl_mean', 'n_px'), ('ntl_pw', 'pop_wp_2024')):
                wt = ru[wcol].to_numpy(float)
                v = np.bincount(z, ru[k].to_numpy() * wt) / np.bincount(z, wt)
                kk = f'{lev}:{k}'
                rep['aggregates_vs_weighted_units'][kk] = max(rep['aggregates_vs_weighted_units'].get(kk, 0.0), rel(r[lev][k], v))
    rep['identity'] = ident
    tol = lambda c: 0.0 if c in ORDER else (TOL_SD if c in ('ntl_sd', 'ntl_pw_sd') else (TOL_SHAPE if STATS[c].shape else TOL))
    rep['failures'] += [f'run_viirs {k} vs the engine: {v}' for k, v in rep['run_vs_engine'].items() if v > TOL]
    rep['failures'] += [f'identity {c}: {v}' for c, v in ident.items() if v > tol(c)]
    rep['failures'] += [f'aggregate {k}: {v}' for k, v in rep['aggregates_vs_weighted_units'].items() if v > TOL_AGG]
    if rep['failures']:
        record('assemble_rh_monthly', rep)
        raise SystemExit('; '.join(rep['failures']))
    # the panel
    E = pd.concat(unit, ignore_index=True).sort_values(['geo_id', 'period']).reset_index(drop=True)
    assert (E.geo_id.to_numpy() == P.geo_id.to_numpy()).all() and (E.period.to_numpy() == P.period.to_numpy()).all()
    for c in scaled(D, 'mean', True) + scaled(D, 'pw', True):
        if c not in ('ntl_mean', 'ntl_pw'):
            P[D.col(c)] = E[c].to_numpy()
    pc = P[['geo_id', 'year']].merge(pop, on=['geo_id', 'year'], how='left').pop_census.to_numpy()
    P[D.col('ntl_pc_census')] = E.ntl_sum.to_numpy() / pc
    stats = ['n_px', 'n_px_all', 'pop_wp_2024'] + [D.col(st) for st in D.stats() if st.kind != 'size']
    extra = [f'ntl_{w}_rh{x}' for w in FAM for x in ('_lo', '_hi', '_rs')]
    flags = [f'flag_rh_dark_{w}' for w in FAM] + SOURCE_FLAGS + [f'ln_ntl_{w}_rh' for w in FAM]
    links = [f'{c}_{w}' for w in FAM for c in FAMILY_COLS[1:]]
    P = P[KEY + stats + extra + flags + links + IDS]
    assert not np.isinf(P.select_dtypes('number').to_numpy(float)).any(), 'an infinite value'
    (D.folder / 'data').mkdir(parents=True, exist_ok=True)
    (D.folder / 'validation').mkdir(parents=True, exist_ok=True)
    six_digits(P, NEW22).to_csv(D.folder / 'data' / 'panel.csv', index=False, float_format='%.15g')
    # the departments and Bolivia
    Oagg = pd.read_csv(O.folder / 'data' / 'aggregates.csv', dtype={'zone': str})
    cp = pop.merge(U[['geo_id', 'dept_code']], on='geo_id')
    out = []
    for lev in ('dept', 'nation'):
        A_ = pd.concat(agg[lev], ignore_index=True)
        A_['year'] = A_.period.str[:4].astype(int)
        g = cp.groupby(['dept_code', 'year'] if lev == 'dept' else ['year']).pop_census.sum().reset_index()
        if lev == 'dept':
            g['zone'] = g.dept_code.astype(str)
            A_ = A_.merge(g[['zone', 'year', 'pop_census']], on=['zone', 'year'], how='left')
        else:
            A_ = A_.merge(g, on='year', how='left')
        A_['ntl_pc_census'] = A_.ntl_sum / A_.pop_census
        A_.insert(0, 'level', lev)
        out.append(A_)
    A = pd.concat(out, ignore_index=True)
    base = Oagg.set_index(['level', 'zone', 'period']).loc[list(zip(A.level, A.zone, A.period))].reset_index()
    parts = decomp_cols(st.id for st in D.stats())              # the within/between parts (2.2)
    A = A.rename(columns={c: D.col(c) for c in scaled(D, 'mean') + scaled(D, 'pw')} | {c: c + '_rh' for c in parts})
    cols = ['level', 'zone', 'name', 'year', 'month', 'period', 'era', S.phase_name]
    for c in ('name', 'month', 'era', S.phase_name, 'n_px', 'n_px_all', 'pop_wp_2024', 'obs_none_share',
              'obs_none_light_share', 'fire_share', 'fire_light_share'):
        A[c] = base[c].to_numpy()
    A = A[cols + stats + ['obs_none_share', 'obs_none_light_share', 'fire_share', 'fire_light_share'] + [c + '_rh' for c in parts]]
    assert not np.isinf(A.select_dtypes('number').to_numpy(float)).any()
    six_digits(A, NEW22 + [c + '_rh' for c in parts]).to_csv(
        D.folder / 'data' / 'aggregates.csv', index=False, float_format='%.15g')
    # the links and the placebo tasks, long by family (the files of each family, stacked as text)
    for rel_path in ('data/links.csv', 'validation/placebo_tasks.csv'):
        head, rows = None, []
        for w in FAM:
            lines = (product_dir(S.key, w) / rel_path).read_text(encoding='utf-8').splitlines()
            assert head in (None, lines[0])
            head = lines[0]
            rows += [f'{w},{x}' for x in lines[1:]]
        (D.folder / rel_path).write_text('\n'.join(['family,' + head] + rows) + '\n', encoding='utf-8')
    # descriptive: the mean of each year's months against the annual reharmonized dataset
    An = pd.read_csv(DS['viirs-like-reharmonized'].folder / 'data' / 'panel.csv', dtype={'geo_id': str},
                     usecols=['geo_id', 'year', 'ntl_mean_rh', 'ntl_pw_rh'])
    mm = P.groupby(['geo_id', 'year'])[['ntl_mean_rh', 'ntl_pw_rh']].mean().reset_index()
    t = An.merge(mm, on=['geo_id', 'year'], suffixes=('', '_months'))
    cmp = {}
    for lab_, sel in (('1993-2011', t.year.between(1993, 2011)), ('2013-2024', t.year >= 2013)):
        s = t[sel]
        cmp[lab_] = {}
        for c in ('ntl_mean_rh', 'ntl_pw_rh'):
            with np.errstate(invalid='ignore', divide='ignore'):
                r_ = s[f'{c}_months'] / s[c].where(s[c] > 0)
            cmp[lab_][c] = dict(median_ratio=float(r_.median()), p10=float(r_.quantile(.1)), p90=float(r_.quantile(.9)),
                                within_5pc=float((r_ - 1).abs().le(.05).mean()))
    rep['months_vs_annual_rh'] = cmp
    # descriptive: the monthly links against the annual reharmonized dataset's, unit by unit and family
    La = pd.read_csv(DS['viirs-like-reharmonized'].folder / 'data' / 'links.csv', dtype={'geo_id': str})
    Lm = pd.read_csv(D.folder / 'data' / 'links.csv', dtype={'geo_id': str})
    lk = {}
    for w in FAM:
        j = Lm[Lm.family == w].merge(La[La.family == w], on='geo_id', suffixes=('', '_annual'))
        both = j[(j.identified == 1) & (j.identified_annual == 1)]
        dd = j.ln_L - j.ln_L_annual
        lk[w] = dict(units=len(j), corr=float(np.corrcoef(j.ln_L, j.ln_L_annual)[0, 1]),
                     corr_both_identified=float(np.corrcoef(both.ln_L, both.ln_L_annual)[0, 1]),
                     both_identified=len(both), median_difference=float(dd.median()),
                     median_difference_by_fifth={int(q): float(dd[j.fifth == q].median()) for q in range(1, 6)})
    rep['links_vs_annual'] = lk
    rep['panel'], rep['aggregates'] = list(P.shape), list(A.shape)
    record('assemble_rh_monthly', rep)
    print('panel', P.shape, 'aggregates', A.shape, '| run = engine', {k: f'{v:.1e}' for k, v in rep['run_vs_engine'].items()},
          '| identity worst', f'{max(ident.values()):.1e}', '| aggregates', {k: f'{v:.1e}' for k, v in rep['aggregates_vs_weighted_units'].items()})
    print('months vs annual RH', {k: {c: round(v['median_ratio'], 4) for c, v in d.items()} for k, d in cmp.items()})
    print('links vs annual', {w: {k: round(v, 3) for k, v in x.items() if isinstance(v, float)} for w, x in lk.items()})


if __name__ == '__main__':
    main()
