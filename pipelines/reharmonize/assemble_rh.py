"""The reharmonized datasets: datasets/<series>-reharmonized/, one per series, from its two link families.

run_viirs.py and run_dmsp.py write each family's core files to work/reharmonize/products/<series>/<family>/
(NTL4Bolivia 1.0 published each as a dataset, <series>-reharmonized-<family>). This script merges the two and
adds every statistic that scales with light, computed by the zonal engine (lib/zonal.py) on the family's pixel
image (rasters.image: the doubles of the published rasters and of Earth Engine):

    area statistics (ntl_mean, ntl_sum, ntl_min ... ntl_max, ntl_pc_census, ntl_sd)    the mean-link image
    population statistics (ntl_pw, ntl_pw_p10, _p50, _p90, ntl_pw_sd)                    the PW-link image
    sizes (n_px, n_px_all, pop_wp_2024)                                                   the original dataset's

Each link was fitted (and evaluated) on its family's headline: the plain mean or the PW mean. The two headline
columns, their intervals, source-scale columns, flags and links keep run_*'s values (1.0's text). Statistics
that do not scale with light (counts, shares of lit land or people, CV, Gini) are not carried: a link rescales
light; it cannot change which pixels are lit.

Outputs (datasets/<series>-reharmonized/): data/panel.csv (unit-years), data/aggregates.csv (the departments
and Bolivia: zonal statistics of their own pixels on the same images), data/links.csv and
validation/placebo_tasks.csv (1.0's two files of each family, stacked, with a first column `family`), and
pipelines/reharmonize/results/assemble_rh.json.

Gates (any failure stops the script):
  1. membership: the unit labels the images are painted on (units_ee) are the engine's pairs;
  2. the engine's ntl_mean and ntl_pw on the images = run_*'s ntl_mean_rh and ntl_pw_rh within 1e-12;
  3. where an image is the source times a per-unit factor (era 1 of both series, but DMSP-like 2009, repaired;
     DMSP-like 2014-2024, times adj_2017), every scaled statistic = the original's times the factor: order
     statistics exactly, the SD within 1e-10 of max(SD, mean), the rest within 1e-12;
  4. each department's and Bolivia's ntl_mean and ntl_pw = the n_px- and pop-weighted unit values within 1e-10
     (an image's pixels, source x factor, fill the double's 53 bits, so a sum over a million of them rounds at
     each step and two summation orders differ by about 1e-12; the originals' float32 values sum exactly).

    uv run --project .. python assemble_rh.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import load, product_dir, record
from rasters import image, labels

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from registry import DS, SERIES, SHARED, STATS, YEARS  # noqa: E402
from inequality import decomp_cols  # noqa: E402

TOL, TOL_SD, TOL_AGG = 1e-12, 1e-10, 1e-10
TOL_SHAPE = 1e-10      # a statistic that ignores scale (2.2), against the original's, relative to max(|value|, 1)
ORDER = {'ntl_min', 'ntl_p10', 'ntl_p25', 'ntl_p50', 'ntl_p75', 'ntl_p90', 'ntl_p99', 'ntl_max',
         'ntl_pw_p10', 'ntl_pw_p50', 'ntl_pw_p90'}
FAMILY_COLS = ('flag_rh_dark', 'link_ln', 'link_sd', 'link_common_sd', 'link_weight', 'link_identified')
IDS = ['ine_mun_id', 'mun_name', 'dept', 'fifth']


def rel(a, b, scale=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if (np.isnan(a) != np.isnan(b)).any():
        return np.inf
    ok = ~np.isnan(b)
    d = np.abs(a[ok] - b[ok])
    den = np.abs(b[ok]) if scale is None else np.asarray(scale, float)[ok]
    r = np.where(d == 0, 0.0, d / np.maximum(den, 1e-300))
    return float(r.max()) if len(r) else 0.0


def stack(series, rel_path):
    """1.0's file of each family, stacked as text, with `family` first (no number is reprinted)."""
    head, rows = None, []
    for w in ('mean', 'pw'):
        lines = (product_dir(series, w) / rel_path).read_text(encoding='utf-8').splitlines()
        assert head in (None, lines[0]), f'{rel_path}: the families have different columns'
        head = lines[0]
        rows += [f'{w},{x}' for x in lines[1:]]
    return '\n'.join(['family,' + head] + rows) + '\n'


def scaled(d, family, engine=False):
    """The family's scaled statistics, by the engine's names (the panel adds _rh); engine=True: those the engine
    computes (ntl_pc_census is ntl_sum over the census population)."""
    return [st.id for st in d.stats() if st.family == family and st.kind != 'size' and not (engine and st.id == 'ntl_pc_census')]


def main():
    from members import pairs
    from zonal import Zonal, source
    c0, F = load('viirs_like')['c0'], load('viirs_like')['floor']
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    gids = U.geo_id.tolist()
    pop = pd.read_csv(SHARED / 'bolivia343_population_annual_census.csv', dtype={'geo_id': str})[['geo_id', 'year', 'pop_census']]
    report = {}
    for s, S in SERIES.items():
        d, o = DS[f'{s}-reharmonized'], DS[f'{s}-original']
        rep = {'run_vs_engine': {}, 'identity': {}, 'aggregates_vs_weighted_units': {}, 'failures': []}
        key = ['geo_id', 'year', 'era', S.phase_name] + (['partial_year'] if S.partial_years else [])
        sc = '_rs' if s == 'viirs-like' else '_ds'

        # 1. membership: the images' labels = the engine's pairs
        lab, _ = labels(S.grid)
        u_, f_ = pairs(s)
        assert (lab > 0).sum() == len(f_) and (lab.ravel()[f_] - 1 == u_).all(), f'{s}: units_ee is not the membership'

        # the families (1.0's files), one row per unit-year in the same order
        fam = {w: pd.read_csv(product_dir(s, w) / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
               for w in ('mean', 'pw')}
        for c in key + IDS:
            assert fam['mean'][c].equals(fam['pw'][c]), f'{s}: the families differ in {c}'
        P = fam['mean'][key + IDS].copy()
        for w, f in fam.items():
            M = f'ntl_{w}_rh'
            for c in (M, f'{M}_lo', f'{M}_hi', M + sc, f'ln_{M}'):
                P[c] = f[c]
            for c in FAMILY_COLS + (('adj_2017',) if s == 'dmsp-like' else ()):
                P[f'{c}_{w}'] = f[c]
        orig = pd.read_csv(o.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
        assert orig.geo_id.equals(P.geo_id) and orig.year.equals(P.year)
        for c in ('n_px', 'n_px_all', 'pop_wp_2024'):
            P[c] = orig[c]
        Oagg = pd.read_csv(o.folder / 'data' / 'aggregates.csv', dtype={'zone': str})

        # the statistics of the two images, every year; and the original's, for the identity
        Z = Zonal(s)
        unit, agg = [], {'dept': [], 'nation': []}
        ident = {c: 0.0 for c in scaled(d, 'mean', True) + scaled(d, 'pw', True)}
        for y in YEARS:
            py = P[P.year == y].set_index('geo_id').reindex(gids)
            fac = {}
            img = {}
            for w in ('mean', 'pw'):
                ln = py[f'link_ln_{w}'].to_numpy()
                adj = py[f'adj_2017_{w}'].to_numpy() if s == 'dmsp-like' else None
                img[w] = image(s, y, ln, adj, lab, c0, F)
                if y <= S.era1[1]:
                    fac[w] = None if (s == 'dmsp-like' and y == 2009) else np.exp(ln)
                else:
                    fac[w] = adj if s == 'dmsp-like' else None
            r = Z.year(y, x_mean=img['mean'], x_pw=img['pw'], x_lit=source(s, y), tv=True)
            assert r['unit'].zone.tolist() == gids
            ru = r['unit'].set_index('zone')
            unit.append(ru.reset_index().rename(columns={'zone': 'geo_id'}))
            for lev in agg:
                agg[lev].append(r[lev])
            # 2. the headlines
            for w in ('mean', 'pw'):
                k = f'ntl_{w}'
                rep['run_vs_engine'][k] = max(rep['run_vs_engine'].get(k, 0.0), rel(ru[k], py[f'{k}_rh']))
            # 3. the identity with the original
            if fac['mean'] is not None or fac['pw'] is not None:
                ro = Z.year(y, levels=('unit',), tv=True)['unit'].set_index('zone')
                for w in ('mean', 'pw'):
                    if fac[w] is None:
                        continue
                    for c in scaled(d, w, True):
                        if STATS[c].shape:       # ignores scale: unchanged where the image is the source times a factor
                            ident[c] = max(ident[c], rel(ru[c], ro[c].to_numpy(), np.maximum(np.abs(ro[c].to_numpy()), 1.0)))
                            continue
                        want = ro[c].to_numpy() * fac[w]
                        if c in ORDER:
                            got = ru[c].to_numpy()
                            e = 0.0 if np.array_equal(got, want, equal_nan=True) else np.inf
                        elif c == 'ntl_sd':
                            e = rel(ru[c], want, np.maximum(np.abs(want), ro.ntl_mean.to_numpy() * fac[w]))
                        elif c == 'ntl_pw_sd':
                            e = rel(ru[c], want, np.maximum(np.abs(want), ro.ntl_pw.to_numpy() * fac[w]))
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
            print(s, y, flush=True)
        rep['identity'] = ident
        tol = lambda c: 0.0 if c in ORDER else (TOL_SD if c in ('ntl_sd', 'ntl_pw_sd') else (TOL_SHAPE if STATS[c].shape else TOL))
        rep['failures'] += [f'run_* {k} vs the engine: {v}' for k, v in rep['run_vs_engine'].items() if v > TOL]
        rep['failures'] += [f'identity {c}: {v}' for c, v in ident.items() if v > tol(c)]
        rep['failures'] += [f'aggregate {k}: {v}' for k, v in rep['aggregates_vs_weighted_units'].items() if v > TOL_AGG]
        report[s] = rep
        if rep['failures']:
            raise SystemExit(f'{s}: ' + '; '.join(rep['failures']))

        # the panel
        E = pd.concat(unit, ignore_index=True).sort_values(['geo_id', 'year']).reset_index(drop=True)
        assert (E.geo_id.to_numpy() == P.geo_id.to_numpy()).all() and (E.year.to_numpy() == P.year.to_numpy()).all()
        for c in scaled(d, 'mean', True) + scaled(d, 'pw', True):
            if c not in ('ntl_mean', 'ntl_pw'):          # the headlines keep run_*'s values
                P[d.col(c)] = E[c].to_numpy()
        pc = P[['geo_id', 'year']].merge(pop, on=['geo_id', 'year'], how='left').pop_census.to_numpy()
        P[d.col('ntl_pc_census')] = E.ntl_sum.to_numpy() / pc
        stats = ['n_px', 'n_px_all', 'pop_wp_2024'] + [d.col(st) for st in d.stats() if st.kind != 'size']
        extra = [f'ntl_{w}_rh{x}' for w in ('mean', 'pw') for x in ('_lo', '_hi', sc)]
        flags = [f'flag_rh_dark_{w}' for w in ('mean', 'pw')] + [f'ln_ntl_{w}_rh' for w in ('mean', 'pw')]
        links = [f'{c}_{w}' for w in ('mean', 'pw') for c in FAMILY_COLS[1:] + (('adj_2017',) if s == 'dmsp-like' else ())]
        P = P[key + stats + extra + flags + links + IDS]
        assert not np.isinf(P.select_dtypes('number').to_numpy(float)).any(), f'{s}: an infinite value'
        (d.folder / 'data').mkdir(parents=True, exist_ok=True)
        (d.folder / 'validation').mkdir(parents=True, exist_ok=True)
        P.to_csv(d.folder / 'data' / 'panel.csv', index=False, float_format='%.15g')

        # the departments and Bolivia
        cp = pop.merge(U[['geo_id', 'dept_code']], on='geo_id')
        out = []
        for lev in ('dept', 'nation'):
            a = pd.concat(agg[lev], ignore_index=True)
            g = cp.groupby(['dept_code', 'year'] if lev == 'dept' else ['year']).pop_census.sum().reset_index()
            if lev == 'dept':
                g['zone'] = g.dept_code.astype(str)
                a = a.merge(g[['zone', 'year', 'pop_census']], on=['zone', 'year'], how='left')
            else:
                a = a.merge(g, on='year', how='left')
            a['ntl_pc_census'] = a.ntl_sum / a.pop_census
            a.insert(0, 'level', lev)
            out.append(a)
        A = pd.concat(out, ignore_index=True)
        O = Oagg.set_index(['level', 'zone', 'year'])
        base = O.loc[list(zip(A.level, A.zone, A.year))].reset_index()
        parts = decomp_cols(st.id for st in d.stats())          # the within/between parts (2.2)
        A = A.rename(columns={c: d.col(c) for c in scaled(d, 'mean') + scaled(d, 'pw')} | {c: c + '_rh' for c in parts})
        cols = ['level', 'zone', 'name', 'year', 'era', S.phase_name] + (['partial_year'] if S.partial_years else [])
        for c in cols[2:] + ['n_px', 'n_px_all', 'pop_wp_2024']:
            if c != 'year':
                A[c] = base[c].to_numpy()
        A = A[cols + stats + [c + '_rh' for c in parts]]
        assert not np.isinf(A.select_dtypes('number').to_numpy(float)).any()
        A.to_csv(d.folder / 'data' / 'aggregates.csv', index=False, float_format='%.15g')

        # the links and the placebo tasks, long by family
        (d.folder / 'data' / 'links.csv').write_text(stack(s, 'data/links.csv'), encoding='utf-8')
        (d.folder / 'validation' / 'placebo_tasks.csv').write_text(stack(s, 'validation/placebo_tasks.csv'), encoding='utf-8')
        rep['panel'], rep['aggregates'] = list(P.shape), list(A.shape)
        print(s, 'panel', P.shape, 'aggregates', A.shape, '| run_* = engine', {k: f'{v:.1e}' for k, v in rep['run_vs_engine'].items()},
              '| identity worst', f'{max(ident.values()):.1e}', flush=True)
    record('assemble_rh', report)


if __name__ == '__main__':
    main()
