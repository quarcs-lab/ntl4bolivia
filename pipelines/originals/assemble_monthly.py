"""Assemble the monthly original dataset (2.1): every zonal statistic of the VIIRS-like catalogue (registry.STATS)
for the 343 units, the 9 departments and Bolivia, every month April 1992 - December 2024, and check them.

The monthly images (rasters/viirs-like-monthly/, fetched from Earth Engine's viirs_like_monthly; their provenance:
originals/provenance_monthly.py) are on the annual VIIRS-like grid, so every mask, label, weight and threshold is
the annual dataset's: land = not permanent water OF THE MONTH'S YEAR and not salt flat; the PW statistics weight
each pixel by its WorldPop 2024 people; lit = above 0.4 nW/cm2/sr.

Sources:
    every statistic comes from the local engine (lib/zonal.py, the annual datasets' engine), month by month;
    Earth Engine's reductions of the same months (datasets/_shared/ee_exports/viirs-like-monthly/, ee/originals.py
    --monthly) check it: counts exactly, the means, sums and shares within 1e-12, the min, max, SD, PW SD and
    people in lit pixels (--stats) within 1e-9. ntl_pw_tv (2015-2024) is Earth Engine's only, as in the annual
    dataset
    the quality flags from outside sources are Earth Engine's (ee/flags_monthly.py): no cloud-free VIIRS
    observation (April 2012 onwards) and active fires (November 2000 onwards), as shares, and as 0/1 flags when
    more than FLAG_AT of the light is concerned (flag_obs_gap, flag_fire); flag_repeat_months is computed here;
    flag_viirs_2012 marks the first VIIRS months, April-December 2012 (registry.VIIRS_2012), which sit low
    the departments' and Bolivia's values are the zonal statistics of their own pixels; their flags are the units'
    sums (pixel counts and light), so they weigh each unit as its pixels and light do

Writes:
    datasets/viirs-like-monthly-original/data/panel.csv        one row per unit and month (343 x 393)
    datasets/viirs-like-monthly-original/data/aggregates.csv   one row per department (and Bolivia) and month
    pipelines/originals/results/check_ee_monthly.json          the local engine against Earth Engine, every value
    pipelines/originals/results/stats_menu_monthly.json        the menu rule (registry.MENU_RULE) on the 2024 months
The engine's monthly results are cached in pipelines/work/monthly/zonal/ (not committed; --force recomputes).

Usage:  uv run python originals/assemble_monthly.py [--workers 4] [--force]
"""
import argparse
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from registry import FROM_EE, MDS, MENU_DESIGN, MENU_RULE, MONTHS, SHARED, STATS, VIIRS_2012, era_of, phase_of  # noqa: E402

D = MDS['viirs-like-monthly-original']
S = D.series
BASE = S.stats_key                       # 'viirs-like': grid, masks, thresholds
CACHE = SHARED / 'ee_exports' / S.key
WORK = HERE.parent / 'work' / 'monthly' / 'zonal'    # pickles this script writes and reads, locally only
MASK_FLAG = 0.01                         # flag_mask_change: |n_px(t) - n_px(t-1)| > 1 % of n_px(t-1), t-1 = last month
FLAGS = ['obs_none_share', 'obs_none_light_share', 'fire_share', 'fire_light_share']
FLAG_AT = 0.10                           # flag_obs_gap / flag_fire: more than 10 % of the light unobserved / in fire pixels
KEY = ['geo_id', 'year', 'month', 'period', 'era', S.phase_name]
TOL, TOL_STATS = 1e-12, 1e-9
_Z = None
from inequality import decomp_cols, six_digits  # noqa: E402
NEW22 = [st.id for st in D.stats() if st.kind == 'inequality']      # written to 6 significant digits (D39)


def _zonal(period):
    """The engine's statistics of one month, at the three levels (cached)."""
    global _Z
    path = WORK / f'{period}.pkl'
    if path.exists():
        return period, 'cached'
    import rasterio
    import zonal
    from grid import monthly_cog
    if _Z is None:
        _Z = zonal.Zonal(BASE)
    with rasterio.open(monthly_cog(period)) as r:
        x = r.read(1).astype(np.float64)        # the values Earth Engine reduces (toDouble())
    res = _Z.year(int(period[:4]), x_mean=x)
    for df in res.values():
        df.insert(2, 'period', period)
    tmp = path.with_suffix('.part')
    pd.to_pickle(res, tmp)
    tmp.replace(path)
    return period, 'done'


def zonal_all(workers, force=False):
    WORK.mkdir(parents=True, exist_ok=True)
    if force:
        for p in WORK.glob('*.pkl'):
            p.unlink()
    todo = [p for p in MONTHS if not (WORK / f'{p}.pkl').exists()]
    if todo:
        print(f'engine: {len(todo)} of {len(MONTHS)} months to compute', flush=True)
        with Pool(workers) as pool:
            for i, (p, st) in enumerate(pool.imap_unordered(_zonal, todo), 1):
                if i % 24 == 0 or i == len(todo):
                    print(f'  engine {i}/{len(todo)} ({p})', flush=True)
    out = {lev: [] for lev in ('unit', 'dept', 'nation')}
    for p in MONTHS:
        for lev, df in pd.read_pickle(WORK / f'{p}.pkl').items():
            out[lev].append(df)
    return {lev: pd.concat(v, ignore_index=True) for lev, v in out.items()}


def ee_long():
    rows = []
    for p in MONTHS:
        d = json.loads((CACHE / f'{p}.json').read_text())
        assert d['period'] == p and d['source_image'].endswith(p.replace('-', '')), (p, d['source_image'])
        for gid, u in d['unweighted'].items():
            r = {'geo_id': gid, 'period': p, 'n_px_all': u['all_count'], 'n_px': u['ntl_count'],
                 'ntl_mean': u.get('ntl_mean'), 'ntl_sum': u.get('ntl_sum')}
            for k in S.lit:
                r[f'n_px_{k}'] = u.get(f'{k}_sum')
                r[f'ntl_sum_{k}'] = u.get(f'x{k}_sum')
                r[f'ntl_mean_{k}'] = u.get(f'x{k}_mean')
                r[f'share_{k}'] = u.get(f'{k}_mean')
            r['ntl_pw'] = d['pw'][gid].get('mean')
            r['pop_wp_2024'] = d['pop'][gid].get('sum')
            r['ntl_pw_tv'] = d['pw_tv'][gid].get('mean') if 'pw_tv' in d else np.nan
            rows.append(r)
    return pd.DataFrame(rows).sort_values(['geo_id', 'period']).reset_index(drop=True)


def ee_stats_long():
    rows = []
    for p in MONTHS:
        d = json.loads((CACHE / 'stats' / f'{p}.json').read_text())
        base = json.loads((CACHE / f'{p}.json').read_text())['pw']
        for gid, a in d['area'].items():
            m1, m2 = base[gid].get('mean'), d['pw2'][gid].get('mean')
            rows.append({'geo_id': gid, 'period': p, 'ntl_min': a.get('min'), 'ntl_max': a.get('max'), 'ntl_sd': a.get('stdDev'),
                         'ntl_pw_sd': None if m1 is None or m2 is None else float(np.sqrt(max(m2 - m1 * m1, 0.0))),
                         'pop_lit': d['pop_lit'][gid].get('sum') or 0.0})
    return pd.DataFrame(rows).sort_values(['geo_id', 'period']).reset_index(drop=True)


def flags_long():
    """The outside-source flags per unit and month (ee/flags_monthly.py), with the sums their aggregates need."""
    rows = []
    for p in MONTHS:
        d = json.loads((CACHE / 'flags' / f'{p}.json').read_text())
        assert d['period'] == p
        for gid, u in d['units'].items():
            # before FIRMS and EOG (1992-04 ... 2000-10) the image has one band, and Earth Engine then names the
            # reducer's outputs without the band's prefix (sum, not x_sum)
            r = {'geo_id': gid, 'period': p, 'x_sum_flags': u.get('x_sum', u.get('sum'))}
            if 'cf0_count' in u:
                r.update(cf0_sum=u['cf0_sum'], cf0_count=u['cf0_count'], ann_sum=u['ann_sum'], anncf0_sum=u['anncf0_sum'])
            if 'fire_count' in u:
                r.update(fire_sum=u['fire_sum'], fire_count=u['fire_count'], xfire_sum=u['xfire_sum'])
            rows.append(r)
    F = pd.DataFrame(rows).sort_values(['geo_id', 'period']).reset_index(drop=True)
    return F


def shares(t):
    """The four flags from the sums (units, or the sums of a zone's units)."""
    with np.errstate(invalid='ignore', divide='ignore'):
        return pd.DataFrame({
            'obs_none_share': t.cf0_sum / t.cf0_count.where(t.cf0_count > 0),
            'obs_none_light_share': t.anncf0_sum / t.ann_sum.where(t.ann_sum > 0),
            'fire_share': t.fire_sum / t.fire_count.where(t.fire_count > 0),
            'fire_light_share': t.xfire_sum / t.x_sum_flags.where(t.x_sum_flags > 0)}, index=t.index)


def compare(a, b, scale=None, exact=False):
    a, b = np.asarray(a, float), np.asarray(b, float)
    miss = int((np.isnan(a) != np.isnan(b)).sum())
    ok = ~np.isnan(a) & ~np.isnan(b)
    if exact:
        return {'differ': int((a[ok] != b[ok]).sum()), 'missing_differs': miss}
    den = np.abs(b[ok]) if scale is None else np.asarray(scale, float)[ok]
    with np.errstate(invalid='ignore', divide='ignore'):
        d = np.where(np.abs(a[ok] - b[ok]) == 0, 0.0, np.abs(a[ok] - b[ok]) / np.maximum(den, 1e-300))
    return {'max_rel': float(d.max()) if len(d) else 0.0, 'missing_differs': miss}


def repeat_months(p):
    """flag_repeat_months: 1 for a month of the reconstructed era whose image of the unit repeats another month of
    the same year (ntl_sum and ntl_pw equal bit for bit) while it has some light. Such months come out of the
    reconstruction identical, mostly in near-dark units: their month-to-month change is not observed."""
    dup = p.duplicated(['geo_id', 'year', 'era', 'ntl_sum', 'ntl_pw'], keep=False)
    return (p.era.eq(1) & dup & p.ntl_sum.gt(0)).astype(int).to_numpy()


def menu_evidence(panel):
    """The frozen menu rule on the monthly dataset: a statistic is near-constant if, pooled over the 343 units and
    the 12 months of MENU_RULE['year'], half or more of the values are one value."""
    y, cap = MENU_RULE['year'], MENU_RULE['max_share_one_value']
    ev = {}
    for st in D.stats():
        if st.kind == 'size' or st.years[1] < y:
            continue
        v = panel.loc[panel.year == y, st.id]
        share = float(v.fillna(-np.inf).value_counts().iloc[0] / len(v))
        ev[st.id] = {'max_share_one_value': share, 'passes': share < cap, 'menu_annual': st.menu,
                     'menu': share < cap and (st.menu or st.id not in MENU_DESIGN) and st.menu,
                     'left_out_by_design': MENU_DESIGN.get(st.id)}
    differs = [k for k, v in ev.items() if v['passes'] != v['menu_annual'] and not v['left_out_by_design']]
    return {'rule': {**MENU_RULE, 'pooled': 'the 343 units x the 12 months of the year'}, 'by_statistic': ev,
            'menu': [k for k, v in ev.items() if v['menu']], 'differs_from_annual': differs}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--force', action='store_true', help='recompute the engine for every month')
    a = ap.parse_args()
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    Z = zonal_all(a.workers, a.force)
    cols = [st.id for st in D.stats()]

    u = Z['unit'].rename(columns={'zone': 'geo_id'}).sort_values(['geo_id', 'period']).reset_index(drop=True)
    e = ee_long()
    assert (u.geo_id.to_numpy() == e.geo_id.to_numpy()).all() and (u.period.to_numpy() == e.period.to_numpy()).all()
    rep = {'months': len(MONTHS), 'engine_vs_ee': {}, 'engine_vs_ee_stats': {}}
    v1 = [c for c in e.columns if c not in ('geo_id', 'period', 'ntl_pw_tv')]
    assert set(v1) | {'ntl_pw_tv'} == {c for c in FROM_EE if BASE in STATS[c].series}
    for c in v1:
        rep['engine_vs_ee'][c] = compare(u[c], e[c], exact=c.startswith('n_px'))
    X = ee_stats_long()
    assert (X.geo_id.to_numpy() == u.geo_id.to_numpy()).all() and (X.period.to_numpy() == u.period.to_numpy()).all()
    rep['engine_vs_ee_stats'] = {
        'ntl_min': compare(u.ntl_min, X.ntl_min), 'ntl_max': compare(u.ntl_max, X.ntl_max),
        'ntl_sd': compare(u.ntl_sd, X.ntl_sd, scale=np.maximum(u.ntl_sd, u.ntl_mean)),
        'ntl_pw_sd': compare(u.ntl_pw_sd, X.ntl_pw_sd, scale=np.maximum(u.ntl_pw_sd, u.ntl_pw)),
        'pop_lit': compare(u.pop_lit, X.pop_lit, scale=np.maximum(np.abs(X.pop_lit), 1.0))}
    F = flags_long()
    assert (F.geo_id.to_numpy() == u.geo_id.to_numpy()).all() and (F.period.to_numpy() == u.period.to_numpy()).all()
    rep['flags_light_vs_engine'] = compare(F.x_sum_flags, u.ntl_sum)
    obs = F.cf0_count.notna()
    rep['flags_pixels_vs_engine'] = compare(F.cf0_count[obs], u.n_px[obs], exact=True)
    fails = [f'{c}: {r}' for c, r in rep['engine_vs_ee'].items()
             if r['missing_differs'] or r.get('differ', 0) or r.get('max_rel', 0) > TOL]
    fails += [f'stats {c}: {r}' for c, r in rep['engine_vs_ee_stats'].items() if r['missing_differs'] or r['max_rel'] > TOL_STATS]
    fails += [f'flags {k}: {rep[k]}' for k in ('flags_light_vs_engine', 'flags_pixels_vs_engine')
              if rep[k]['missing_differs'] or rep[k].get('differ', 0) or rep[k].get('max_rel', 0) > TOL]
    rep['failures'], rep['n_failures'] = fails, len(fails)
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'check_ee_monthly.json').write_text(json.dumps(rep, indent=1))
    print('engine = Earth Engine (every month):', 'yes' if not fails else fails, flush=True)
    if fails:
        raise SystemExit(f'the local engine and Earth Engine disagree: {fails}')

    # the panel
    pop = pd.read_csv(SHARED / 'bolivia343_population_annual_census.csv', dtype={'geo_id': str})[['geo_id', 'year', 'pop_census']]
    p = u.copy()
    p['month'] = p.period.str[5:].astype(int)
    p['ntl_pw_tv'] = e.ntl_pw_tv.to_numpy()
    p = p.merge(pop, on=['geo_id', 'year'], how='left')
    p['ntl_pc_census'] = p.ntl_sum / p.pop_census
    nat = p.groupby('period').apply(lambda t: t.ntl_sum.sum() / t.pop_census.sum(), include_groups=False)
    p['flag_light_pc10'] = (p.ntl_pc_census > 10 * p.period.map(nat)).astype(int)
    prev = p.groupby('geo_id').n_px.shift()
    p['flag_mask_change'] = ((p.n_px - prev).abs() > MASK_FLAG * prev).astype(int)
    p['era'] = [era_of(S, t) for t in p.period]
    p[S.phase_name] = [phase_of(S, t) for t in p.period]
    p['flag_repeat_months'] = repeat_months(p)
    p[FLAGS] = shares(F).to_numpy()
    p['flag_obs_gap'] = (p.obs_none_light_share > FLAG_AT).astype(int)
    p['flag_fire'] = (p.fire_light_share > FLAG_AT).astype(int)
    p['flag_viirs_2012'] = p.period.between(*VIIRS_2012).astype(int)
    p['ln_ntl_mean'] = np.log(p.ntl_mean.where(p.ntl_mean > 0))
    p['ln_ntl_pw'] = np.log(p.ntl_pw.where(p.ntl_pw > 0))
    tail = ['flag_mask_change', 'flag_light_pc10', 'flag_repeat_months', 'flag_obs_gap', 'flag_fire', 'flag_viirs_2012'] + FLAGS + ['ln_ntl_mean', 'ln_ntl_pw']
    out = p[KEY + cols + tail].merge(U[['geo_id', 'ine_mun_id', 'mun_name', 'dept']], on='geo_id')
    assert len(out) == 343 * len(MONTHS) and not out.duplicated(['geo_id', 'period']).any()
    assert not np.isinf(out.select_dtypes('number').to_numpy(float)).any(), 'an infinite value in the panel'
    (D.folder / 'data').mkdir(parents=True, exist_ok=True)
    six_digits(out, NEW22).to_csv(D.folder / 'data' / 'panel.csv', index=False, float_format='%.10g')

    # the departments and Bolivia: zonal statistics of their own pixels; flags from the units' sums
    aggs = []
    cpop = p.merge(U[['geo_id', 'dept_code']], on='geo_id')
    Fd = F.merge(U[['geo_id', 'dept_code']], on='geo_id')
    sums = ['cf0_sum', 'cf0_count', 'ann_sum', 'anncf0_sum', 'fire_sum', 'fire_count', 'xfire_sum', 'x_sum_flags']
    for lev in ('dept', 'nation'):
        A = Z[lev].copy()
        A.insert(0, 'level', lev)
        by = ['dept_code', 'period'] if lev == 'dept' else ['period']
        g = cpop.groupby(by).pop_census.sum().reset_index()
        f = Fd.groupby(by)[sums].sum(min_count=1).reset_index()
        f = pd.concat([f, shares(f)], axis=1)
        if lev == 'dept':
            for t in (g, f):
                t['zone'] = t.dept_code.astype(str)
            A = A.merge(g[['zone', 'period', 'pop_census']], on=['zone', 'period'], how='left')
            A = A.merge(f[['zone', 'period'] + FLAGS], on=['zone', 'period'], how='left')
        else:
            A = A.merge(g, on='period', how='left').merge(f[['period'] + FLAGS], on='period', how='left')
        A['ntl_pc_census'] = A.ntl_sum / A.pop_census
        aggs.append(A)
    A = pd.concat(aggs, ignore_index=True)
    names = {**dict(zip(U.dept_code.astype(str), U.dept)), 'BO': 'Bolivia'}
    A.insert(2, 'name', A.zone.map(names))
    A['month'] = A.period.str[5:].astype(int)
    A['era'] = [era_of(S, t) for t in A.period]
    A[S.phase_name] = [phase_of(S, t) for t in A.period]
    A['ntl_pw_tv'] = np.nan          # Earth Engine reduced the units only
    A = A[['level', 'zone', 'name'] + KEY[1:] + cols + FLAGS + decomp_cols(cols)]
    assert len(A) == 10 * len(MONTHS)
    assert not np.isinf(A.select_dtypes('number').to_numpy(float)).any()
    six_digits(A, NEW22 + decomp_cols(cols)).to_csv(D.folder / 'data' / 'aggregates.csv', index=False, float_format='%.10g')
    print('panel', out.shape, 'aggregates', A.shape)

    menu = menu_evidence(out)
    (HERE / 'results' / 'stats_menu_monthly.json').write_text(json.dumps(menu, indent=1))
    print('monthly menu:', menu['menu'], 'differs from annual:', menu['differs_from_annual'])


if __name__ == '__main__':
    main()
