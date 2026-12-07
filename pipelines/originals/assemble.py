"""Assemble the two original datasets: every zonal statistic of the catalogue (registry.STATS) for the 343
units, the 9 departments and Bolivia, and check them.

Sources:
    the columns 1.0 published (n_px, n_px_all, ntl_mean, ntl_sum, the lit statistics, ntl_pw, pop_wp_2024,
    ntl_pw_tv) keep their 1.0 values, Earth Engine's reductions (datasets/_shared/ee_exports/<series>/<year>.json,
    ee/originals.py); the local engine must equal them (counts exactly, values within 1e-12)
    every other statistic comes from the local engine (lib/zonal.py); Earth Engine checks those it computes
    exactly (ee_exports/<series>/stats/<year>.json, ee/originals.py --stats: min, max, SD, PW SD, people in
    lit pixels; within 1e-9). ntl_pw_tv is Earth Engine's only (its yearly population rasters are not shipped)
    the departments' and Bolivia's values are the zonal statistics of their own pixels (aggregates.csv)

Writes:
    datasets/<series>-original/data/panel.csv        one row per unit and year
    datasets/<series>-original/data/aggregates.csv   one row per department (and Bolivia) and year
    pipelines/originals/results/check_ee.json        the local engine against Earth Engine, every value
    pipelines/originals/results/stats_menu.json      the evidence of the menu rule (registry.MENU_RULE)
and checks datasets/_shared/units.csv (the 343 units and the common fifths, frozen since 1.0): the fifths
are recomputed from ntl_pw and must equal the file.

The labels and definitions of every column are in pipelines/docs/variables.yaml. The independent check of the
engine (lib/zonal_ref.py, every unit, department and year) is originals/check_zonal.py.

Usage:  uv run python originals/assemble.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from registry import DS, FROM_EE, MENU_DESIGN, MENU_RULE, SERIES, SHARED, STATS, YEARS  # noqa: E402

CACHE = SHARED / 'ee_exports'
MASK_FLAG = 0.01          # flag_mask_change: |n_px(t) - n_px(t-1)| > 1 % of n_px(t-1)
LEGACY_FULL = (HERE.parents[1] / 'legacy' / 'ntl-popweighted-bolivia-adm3-viirs-like' /
               'viirs-like-via-bolivia343-boundaries' / 'ntl_popw_bolivia343_annual_panel_full.csv')
V1_COLS = ('n_px', 'n_px_all', 'ntl_mean', 'ntl_sum', 'ntl_pw', 'pop_wp_2024')    # + the lit statistics, ntl_pw_tv


def units_table():
    """Unit metadata, as verified in the legacy VIIRS-like panel v3.1.1 (names, INE codes, unit types;
    Uru Chipaya retyped from INE's list), sorted by geo_id."""
    L = pd.read_csv(LEGACY_FULL, dtype={'geo_id': str, 'ine_mun_id': str})
    L = L[L.year == 2024]
    cols = ['geo_id', 'ine_mun_id', 'mun_name', 'mun_name_ascii', 'dept', 'dept_code', 'unit_type', 'unit_type_code',
            'area_geod_km2']
    U = L[cols].sort_values('geo_id').reset_index(drop=True)
    assert len(U) == 343 and U.geo_id.is_unique
    U['prov_id'] = U.geo_id.str[:8]
    return U


def ee_long(series):
    rows = []
    for y in YEARS:
        d = json.loads((CACHE / series / f'{y}.json').read_text())
        for gid, p in d['unweighted'].items():
            r = {'geo_id': gid, 'year': y, 'n_px_all': p['all_count'], 'n_px': p['ntl_count'],
                 'ntl_mean': p.get('ntl_mean'), 'ntl_sum': p.get('ntl_sum')}
            for k in SERIES[series].lit:
                r[f'n_px_{k}'] = p.get(f'{k}_sum')
                r[f'ntl_sum_{k}'] = p.get(f'x{k}_sum')
                r[f'ntl_mean_{k}'] = p.get(f'x{k}_mean')
                r[f'share_{k}'] = p.get(f'{k}_mean')
            r['ntl_pw'] = d['pw'][gid].get('mean')
            r['pop_wp_2024'] = d['pop'][gid].get('sum')
            if 'pw_tv' in d:
                r['ntl_pw_tv'] = d['pw_tv'][gid].get('mean')
            rows.append(r)
    return pd.DataFrame(rows).sort_values(['geo_id', 'year']).reset_index(drop=True)


def ee_stats_long(series):
    """Earth Engine's check of the 2.0 statistics (ee/originals.py --stats), with the PW SD from the moments."""
    rows = []
    for y in YEARS:
        p = CACHE / series / 'stats' / f'{y}.json'
        if not p.exists():
            raise SystemExit(f'{p} is missing: run `uv run python ee/originals.py --stats` (needs Earth Engine)')
        d = json.loads(p.read_text())
        base = json.loads((CACHE / series / f'{y}.json').read_text())['pw']
        for gid, a in d['area'].items():
            m1, m2 = base[gid].get('mean'), d['pw2'][gid].get('mean')
            rows.append({'geo_id': gid, 'year': y, 'ntl_min': a.get('min'), 'ntl_max': a.get('max'), 'ntl_sd': a.get('stdDev'),
                         'ntl_pw_sd': None if m1 is None or m2 is None else float(np.sqrt(max(m2 - m1 * m1, 0.0))),
                         'pop_lit': d['pop_lit'][gid].get('sum') or 0.0})
    return pd.DataFrame(rows).sort_values(['geo_id', 'year']).reset_index(drop=True)


def era(series, y):
    return 1 if y <= SERIES[series].era1[1] else 2


def phase(series, y):
    return next(k for k, (a, b) in SERIES[series].phases.items() if a <= y <= b)


def compare(a, b, scale=None, exact=False):
    """Largest difference of two aligned columns (relative to |b|, or to `scale`), and whether their missing
    values agree."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    miss = int((np.isnan(a) != np.isnan(b)).sum())
    ok = ~np.isnan(a) & ~np.isnan(b)
    if exact:
        return {'differ': int((a[ok] != b[ok]).sum()), 'missing_differs': miss}
    den = np.abs(b[ok]) if scale is None else np.asarray(scale, float)[ok]
    with np.errstate(invalid='ignore', divide='ignore'):
        d = np.where(np.abs(a[ok] - b[ok]) == 0, 0.0, np.abs(a[ok] - b[ok]) / np.maximum(den, 1e-300))
    return {'max_rel': float(d.max()) if len(d) else 0.0, 'missing_differs': miss}


from inequality import decomp_cols  # noqa: E402


def zonal_all(series):
    from zonal import Zonal
    Z = Zonal(series)
    out = {lev: [] for lev in ('unit', 'dept', 'nation')}
    for y in YEARS:
        for lev, df in Z.year(y, tv=True).items():
            out[lev].append(df)
    return {lev: pd.concat(v, ignore_index=True) for lev, v in out.items()}


def menu_evidence(panels):
    """The share of units sharing one value in MENU_RULE['year'], per statistic and series, against the menu."""
    y, cap = MENU_RULE['year'], MENU_RULE['max_share_one_value']
    ev, bad = {}, []
    for st in STATS.values():
        if st.kind == 'size' or st.years[1] < y:
            continue
        shares = {}
        for s in st.series:
            v = panels[s].loc[panels[s].year == y, st.id]
            shares[s] = float(v.fillna(-np.inf).value_counts().iloc[0] / len(v))
        passes = all(x < cap for x in shares.values())
        ev[st.id] = {'max_share_one_value': shares, 'passes': passes, 'menu': st.menu,
                     'left_out_by_design': MENU_DESIGN.get(st.id)}
        if st.menu and not passes:
            bad.append(f'{st.id}: in the menu but near-constant {shares}')
        if not st.menu and passes and st.id not in MENU_DESIGN:
            bad.append(f'{st.id}: passes the menu rule but is not in the menu {shares}')
    return {'rule': MENU_RULE, 'by_statistic': ev, 'disagreements': bad}


def main():
    U = units_table()
    E = {s: ee_long(s) for s in SERIES}
    # the common fifths: quintiles of the PW mean of VIIRS-like over 2009-2011 (units at 0 tie and are ordered by
    # geo_id); frozen since 1.0, so recomputed and compared, never rewritten
    v = E['viirs-like']
    base = v[v.year.between(2009, 2011)].groupby('geo_id').ntl_pw.mean().reindex(U.geo_id)
    order = pd.DataFrame({'geo_id': U.geo_id, 'b': base.to_numpy()}).sort_values(['b', 'geo_id']).reset_index(drop=True)
    order['fifth'] = (np.arange(343) * 5 // 343) + 1
    U = U.merge(order[['geo_id', 'fifth']], on='geo_id')
    path = SHARED / 'units.csv'
    if path.exists():
        if path.read_text() != U.to_csv(index=False):
            raise SystemExit('datasets/_shared/units.csv differs from its recomputation: the fifths are frozen since 1.0')
    else:
        U.to_csv(path, index=False)

    pop = pd.read_csv(SHARED / 'bolivia343_population_annual_census.csv', dtype={'geo_id': str})[['geo_id', 'year', 'pop_census']]
    report, panels = {}, {}
    for s, S in SERIES.items():
        d = DS[f'{s}-original']
        cols = [st.id for st in d.stats()]
        Z = zonal_all(s)
        e = E[s]
        u = Z['unit'].rename(columns={'zone': 'geo_id'}).sort_values(['geo_id', 'year']).reset_index(drop=True)
        assert (u.geo_id.to_numpy() == e.geo_id.to_numpy()).all() and (u.year.to_numpy() == e.year.to_numpy()).all()
        # the engine against Earth Engine: the 1.0 reductions, then the 2.0 statistics' check
        rep = {'engine_vs_ee_v1': {}, 'engine_vs_ee_stats': {}}
        v1 = [c for c in e.columns if c not in ('geo_id', 'year', 'ntl_pw_tv')]
        assert set(v1) | {'ntl_pw_tv'} == {c for c in FROM_EE if s in STATS[c].series}, 'registry.FROM_EE is not the cache'
        for c in v1:
            exact = c.startswith('n_px')
            rep['engine_vs_ee_v1'][c] = compare(u[c], e[c], exact=exact)
        X = ee_stats_long(s)
        assert (X.geo_id.to_numpy() == u.geo_id.to_numpy()).all()
        rep['engine_vs_ee_stats'] = {
            'ntl_min': compare(u.ntl_min, X.ntl_min), 'ntl_max': compare(u.ntl_max, X.ntl_max),
            'ntl_sd': compare(u.ntl_sd, X.ntl_sd, scale=np.maximum(u.ntl_sd, u.ntl_mean)),
            'ntl_pw_sd': compare(u.ntl_pw_sd, X.ntl_pw_sd, scale=np.maximum(u.ntl_pw_sd, u.ntl_pw)),
            'pop_lit': compare(u.pop_lit, X.pop_lit, scale=np.maximum(np.abs(X.pop_lit), 1.0))}
        fails = [f'v1 {c}: {r}' for c, r in rep['engine_vs_ee_v1'].items()
                 if r['missing_differs'] or r.get('differ', 0) or r.get('max_rel', 0) > 1e-12]
        fails += [f'stats {c}: {r}' for c, r in rep['engine_vs_ee_stats'].items() if r['missing_differs'] or r['max_rel'] > 1e-9]
        rep['failures'] = fails
        rep['n_failures'] = len(fails)
        report[s] = rep
        print(s, 'engine = Earth Engine:', 'yes' if not fails else fails)
        if fails:
            raise SystemExit(f'{s}: the local engine and Earth Engine disagree: {fails}')

        # the panel: 1.0 columns from Earth Engine, every other statistic from the engine
        p = u.copy()
        for c in v1 + (['ntl_pw_tv'] if 'ntl_pw_tv' in e else []):
            p[c] = e[c].to_numpy()
        p = p.merge(pop, on=['geo_id', 'year'], how='left')
        p['ntl_pc_census'] = p.ntl_sum / p.pop_census
        nat = p.groupby('year').apply(lambda t: t.ntl_sum.sum() / t.pop_census.sum(), include_groups=False)
        p['flag_light_pc10'] = (p.ntl_pc_census > 10 * p.year.map(nat)).astype(int)
        prev = p.groupby('geo_id').n_px.shift()
        p['flag_mask_change'] = ((p.n_px - prev).abs() > MASK_FLAG * prev).astype(int)
        p['era'] = [era(s, y) for y in p.year]
        p[S.phase_name] = [phase(s, y) for y in p.year]
        key = ['geo_id', 'year', 'era', S.phase_name]
        if S.partial_years:
            p['partial_year'] = p.year.isin(S.partial_years).astype(int)
            key.append('partial_year')
        p['ln_ntl_mean'] = np.log(p.ntl_mean.where(p.ntl_mean > 0))
        p['ln_ntl_pw'] = np.log(p.ntl_pw.where(p.ntl_pw > 0))
        out = p[key + cols + ['flag_mask_change', 'flag_light_pc10', 'ln_ntl_mean', 'ln_ntl_pw']].merge(
            U[['geo_id', 'ine_mun_id', 'mun_name', 'dept']], on='geo_id')
        num = out.select_dtypes('number')
        assert not np.isinf(num.to_numpy(float)).any(), f'{s}: an infinite value in the panel'
        (d.folder / 'data').mkdir(parents=True, exist_ok=True)
        out.to_csv(d.folder / 'data' / 'panel.csv', index=False, float_format='%.10g')
        panels[s] = out

        # the departments and Bolivia: zonal statistics of their own pixels
        aggs = []
        cpop = p.merge(U[['geo_id', 'dept_code']], on='geo_id')
        for lev in ('dept', 'nation'):
            a = Z[lev].copy()
            a.insert(0, 'level', lev)
            g = cpop.groupby(['dept_code', 'year'] if lev == 'dept' else ['year']).pop_census.sum().reset_index()
            if lev == 'dept':
                g['zone'] = g.dept_code.astype(str)
                a = a.merge(g[['zone', 'year', 'pop_census']], on=['zone', 'year'], how='left')
            else:
                a = a.merge(g, on='year', how='left')
            a['ntl_pc_census'] = a.ntl_sum / a.pop_census
            aggs.append(a)
        A = pd.concat(aggs, ignore_index=True)
        names = {**dict(zip(U.dept_code.astype(str), U.dept)), 'BO': 'Bolivia'}
        A.insert(2, 'name', A.zone.map(names))
        A['era'] = [era(s, y) for y in A.year]
        A[S.phase_name] = [phase(s, y) for y in A.year]
        if S.partial_years:
            A['partial_year'] = A.year.isin(S.partial_years).astype(int)
        A['ntl_pw_tv'] = np.nan          # Earth Engine reduced the units only
        A = A[['level', 'zone', 'name'] + key[1:] + cols + decomp_cols(cols)]
        assert not np.isinf(A.select_dtypes('number').to_numpy(float)).any()
        A.to_csv(d.folder / 'data' / 'aggregates.csv', index=False, float_format='%.10g')
        print(s, 'panel', out.shape, 'aggregates', A.shape)

    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'check_ee.json').write_text(json.dumps(report, indent=1))
    menu = menu_evidence(panels)
    (HERE / 'results' / 'stats_menu.json').write_text(json.dumps(menu, indent=1))
    if menu['disagreements']:
        raise SystemExit('the menu rule disagrees with registry.STATS: ' + '; '.join(menu['disagreements']))
    print('fifth sizes', U.fifth.value_counts().sort_index().to_dict())


if __name__ == '__main__':
    main()
