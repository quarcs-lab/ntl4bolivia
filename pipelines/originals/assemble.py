"""Assemble the four original datasets from the Earth Engine reductions, and check them against the
local twin.

Reads datasets/_shared/ee_exports/<series>/<year>.json (ee/originals.py). Writes:
    datasets/_shared/units.csv                         the 343 units, their metadata and the common fifth
    datasets/_shared/<series>_auxiliaries.csv          series-wide auxiliaries (total light, lit land, ...)
    datasets/<series>-original-mean/data/panel.csv     the plain-mean dataset (core columns)
    datasets/<series>-original-pw/data/panel.csv       the population-weighted dataset (core columns)
    pipelines/originals/results/check_local.json       Earth Engine against the local twin, every value

The labels and definitions of every column are in pipelines/docs/variables.yaml. The anomaly flags are
not panel columns: the anomaly notebook writes them to datasets/<id>/validation/anomalies.csv.

Usage:  uv run python originals/assemble.py [--no-check]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from registry import DS, SERIES, SHARED, YEARS  # noqa: E402

CACHE = SHARED / 'ee_exports'
MASK_FLAG = 0.01          # flag_mask_change: |n_px(t) - n_px(t-1)| > 1 % of n_px(t-1) (confirm at checkpoint 1)
LEGACY_FULL = (HERE.parents[1] / 'legacy' / 'ntl-popweighted-bolivia-adm3-viirs-like' /
               'viirs-like-via-bolivia343-boundaries' / 'ntl_popw_bolivia343_annual_panel_full.csv')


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


def check_local(series, E):
    """Every Earth Engine value against the local twin (lib/aggregate.py): counts equal, values 1e-9."""
    from aggregate import PW, Mean, source
    from grid import GRIDS, REPO
    from units import units
    gids = list(units().geo_id)
    worst, bad = {}, []
    lit = SERIES[series].lit
    # the time-varying weight (ee/aux_rasters.py submit_pop + download) is an Earth Engine download kept in
    # work/, not shipped (about 90 MB); without it ntl_pw_tv is not checked locally, and the result says so
    tv = (REPO / 'pipelines' / 'work' / f'poptv_{GRIDS[series].key}.tif').exists()
    for y in YEARS:
        x = source(series, y)
        m = Mean(series, y)
        mean, s, n = m.of(x)
        loc = {'n_px': n, 'ntl_mean': mean, 'ntl_sum': s, 'n_px_all': Mean(series, y, mask=False).n}
        for k, thr in lit.items():
            hit = x > thr
            mk, sk, nk = m.of(x, where=hit)
            loc[f'n_px_{k}'], loc[f'ntl_sum_{k}'], loc[f'ntl_mean_{k}'] = nk, sk, mk
            loc[f'share_{k}'] = np.where(n > 0, nk / np.maximum(n, 1), np.nan)
        loc['ntl_pw'] = PW(series).of(x)
        if tv and 2015 <= y <= 2024:
            loc['ntl_pw_tv'] = PW(series, y).of(x)
        e = E[E.year == y].set_index('geo_id').reindex(gids)
        for k, v in loc.items():
            a = e[k].to_numpy(dtype=float)
            both = ~np.isnan(a) & ~np.isnan(v)
            if (np.isnan(a) != np.isnan(v)).any():
                bad.append((y, k, 'missingness differs', int((np.isnan(a) != np.isnan(v)).sum())))
            d = np.abs(a[both] - v[both]) / np.maximum(np.abs(v[both]), 1e-12)
            if k.startswith('n_px'):
                if (a[both] != v[both]).any():
                    bad.append((y, k, 'count differs', int((a[both] != v[both]).sum())))
            elif len(d) and d.max() > 1e-9:
                bad.append((y, k, 'rel diff', float(d.max())))
            worst[k] = max(worst.get(k, 0.0), float(d.max()) if len(d) else 0.0)
    res = {'max_rel_diff_by_variable': worst, 'failures': bad[:50], 'n_failures': len(bad)}
    if not tv:
        res['not_checked'] = ['ntl_pw_tv: needs pipelines/work/poptv_*.tif (ee/aux_rasters.py submit_pop, download)']
    return res


def era(series, y):
    s = SERIES[series]
    return 1 if y <= s.era1[1] else 2


def phase(series, y):
    return next(k for k, (a, b) in SERIES[series].phases.items() if a <= y <= b)


def main(check=True):
    U = units_table()
    E = {s: ee_long(s) for s in SERIES}
    # the common fifths: quintiles of the viirs-like-original-pw mean over 2009-2011 (levels; units at 0
    # tie and are ordered by geo_id)
    v = E['viirs-like']
    base = v[v.year.between(2009, 2011)].groupby('geo_id').ntl_pw.mean().reindex(U.geo_id)
    order = pd.DataFrame({'geo_id': U.geo_id, 'b': base.to_numpy()}).sort_values(['b', 'geo_id']).reset_index(drop=True)
    order['fifth'] = (np.arange(343) * 5 // 343) + 1
    U = U.merge(order[['geo_id', 'fifth']], on='geo_id')
    U.to_csv(SHARED / 'units.csv', index=False)

    pop = pd.read_csv(SHARED / 'bolivia343_population_annual_census.csv', dtype={'geo_id': str})[['geo_id', 'year', 'pop_census']]
    report = {}
    for s, S in SERIES.items():
        e = E[s].copy()
        e['era'] = [era(s, y) for y in e.year]
        e[S.phase_name] = [phase(s, y) for y in e.year]
        if S.partial_years:
            e['partial_year'] = e.year.isin(S.partial_years).astype(int)
        key = ['geo_id', 'year', 'era', S.phase_name] + (['partial_year'] if S.partial_years else [])
        # series-wide auxiliaries
        aux = e[key + ['ntl_sum'] + [c for c in e.columns if c.startswith(('n_px_l', 'n_px_g', 'ntl_sum_', 'ntl_mean_l',
                                                                           'ntl_mean_g', 'share_'))]].copy()
        aux = aux.merge(pop, on=['geo_id', 'year'], how='left')
        aux['ntl_pc_census'] = aux.ntl_sum / aux.pop_census
        nat = aux.groupby('year').apply(lambda d: d.ntl_sum.sum() / d.pop_census.sum(), include_groups=False)
        aux['flag_light_pc10'] = (aux.ntl_pc_census > 10 * aux.year.map(nat)).astype(int)
        aux.to_csv(SHARED / f'{s}_auxiliaries.csv', index=False, float_format='%.10g')
        # the two original datasets (core columns)
        e = e.sort_values(['geo_id', 'year'])
        # the land mask moved this unit's pixel count by more than MASK_FLAG (relative to the year before)
        prev = e.groupby('geo_id').n_px.shift()
        e['flag_mask_change'] = ((e.n_px - prev).abs() > MASK_FLAG * prev).astype(int)
        mean = e[key + ['ntl_mean', 'n_px', 'n_px_all', 'flag_mask_change']].copy()
        mean['ln_ntl_mean'] = np.log(mean.ntl_mean.where(mean.ntl_mean > 0))
        pw = e[key + ['ntl_pw', 'ntl_pw_tv', 'pop_wp_2024', 'n_px_all']].copy()
        pw['ln_ntl_pw'] = np.log(pw.ntl_pw.where(pw.ntl_pw > 0))
        for d, t in ((DS[f'{s}-original-mean'], mean), (DS[f'{s}-original-pw'], pw)):
            (d.folder / 'data').mkdir(parents=True, exist_ok=True)
            t.merge(U[['geo_id', 'ine_mun_id', 'mun_name', 'dept']], on='geo_id').to_csv(
                d.folder / 'data' / 'panel.csv', index=False, float_format='%.10g')
        if check:
            report[s] = check_local(s, E[s])
            print(s, 'local twin: failures', report[s]['n_failures'], 'max rel', max(report[s]['max_rel_diff_by_variable'].values()))
    if check:
        (HERE / 'results').mkdir(exist_ok=True)
        (HERE / 'results' / 'check_local.json').write_text(json.dumps(report, indent=1))
    print('fifth sizes', U.fifth.value_counts().sort_index().to_dict())


if __name__ == '__main__':
    main(check='--no-check' not in sys.argv)
