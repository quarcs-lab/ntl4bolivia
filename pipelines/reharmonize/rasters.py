"""The reharmonized pixel rasters: datasets/<series>-reharmonized/rasters/<family>/<1.0 stem>_<year>.tif, float64
COGs, one per link family and year, on the source's own grid. The mean family's image is the source times the
unit's mean link (the area statistics of the panel are its zonal statistics); the PW family's, times the PW link
(the population statistics). The recipe is the one Earth Engine uses (ee/reharmonized_ee.py), with the same
doubles: the per-unit factors are read from the panel (link_ln_<family>, adj_2017_<family>) and painted on the
unit labels as Earth Engine counts membership (datasets/_shared/rasters/units_ee_<grid>.tif). Pixels outside
every unit are NaN (nodata).

    viirs-like   1992-2011  V_t x L_i;  2012-2016  V*_t = V_t, 0 below F;  2017-2024  max(V_t - c0, 0), 0 below F
    dmsp-like    1992-2013  D*_t x L_i (D*_2009 repaired);  2014-2016  X_t;  2017-2024  X_t x adj_i,t

The images are 1.0's, unchanged (NTL4Bolivia 1.0 published each family as a dataset): so are their file names
and tags (dataset = the 1.0 id, version = 1.0; rasters/README.md says so), and rewriting them gives the same
bytes. Check: every scaled statistic of the panel (the family's, but ntl_pc_census_rh, which is ntl_sum_rh over
the census population), recomputed by the zonal engine from the rasters, equals the panel's value (|raster - panel| <= 1e-9 x max(1, |panel|)). Writes results/rasters.json.

    uv run --project .. python rasters.py [--check-only]
"""
import json
import sys

import numpy as np
import pandas as pd
import rasterio

from common import load, record, src
from dmsp_like import repair

sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from registry import DS, SHARED  # noqa: E402

STEP = 2017
TOL = 1e-9
FAMILY = {'mean': ('plain mean', 'plain mean over land'), 'pw': ('population-weighted mean', 'population-weighted mean')}


def path(series, family, year):
    """The raster of one family and year (the 1.0 file name)."""
    return DS[f'{series}-reharmonized'].folder / 'rasters' / family / f"ntl4bolivia_{series.replace('-', '_')}_reharmonized_{family}_{year}.tif"


def tags(series, family, year):
    """1.0's tags, unchanged (the images are 1.0's)."""
    S = DS[f'{series}-reharmonized'].series
    return dict(dataset=f'{series}-reharmonized-{family}', version='1.0', year=str(year), unit=S.unit,
                meaning=f'{S.label}, reharmonized, {FAMILY[family][0]}: the pixel values whose unit {FAMILY[family][1]} '
                        f'is the panel value ntl_{family}_rh', outside='NaN: the pixel is in no unit')


def factors(P, family, year, gids):
    """The family's per-unit link (ln) and, for DMSP-like, its 2017 adjustment in `year`, in gids order."""
    py = P[P.year == year].set_index('geo_id').reindex(gids)
    adj = py[f'adj_2017_{family}'].to_numpy() if f'adj_2017_{family}' in py else None
    return py[f'link_ln_{family}'].to_numpy(), adj


def labels(key):
    with rasterio.open(SHARED / 'rasters' / f'units_ee_{key}.tif') as r:
        return r.read(1).astype(np.int64), r.profile


def image(series, year, link_ln, adj, lab, c0, F):
    """One family's image of a year: link_ln and adj (DMSP-like) per unit in units.csv order (= label - 1)."""
    paint = lambda v: np.concatenate([[np.nan], np.asarray(v, float)])[lab]
    x = src(series, year)
    if series == 'viirs-like':
        if year <= 2011:
            out = x * paint(np.exp(link_ln))
        else:
            if year >= STEP:
                x = np.where(x > 0, np.maximum(x - c0, 0), 0.0)
            out = np.where(x < F, 0.0, x)
    else:
        if year == 2009:
            x = repair(x, src(series, 2008), src(series, 2010))[0]
        if year <= 2013:
            out = x * paint(np.exp(link_ln))
        elif year >= STEP:
            out = x * paint(adj)
        else:
            out = x.astype(float)
    return np.where(lab > 0, out, np.nan)


def main():
    sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1] / 'lib'))
    from zonal import Zonal, source
    check_only = '--check-only' in sys.argv
    c0, F = load('viirs_like')['c0'], load('viirs_like')['floor']
    gids = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str}).geo_id.tolist()
    report = {}
    for d in (x for x in DS.values() if x.rh):
        s = d.series.key
        lab, prof = labels(d.series.grid)
        P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
        Z = Zonal(s)
        fam = {w: [d.col(st) for st in d.stats() if st.family == w and st.kind != 'size' and st.id != 'ntl_pc_census']
               for w in ('mean', 'pw')}                # ntl_pc_census_rh is ntl_sum_rh over the census population
        worst = {w: {c: 0.0 for c in cols} for w, cols in fam.items()}
        size = {'mean': 0, 'pw': 0}
        for y in range(1992, 2025):
            img = {}
            for w in ('mean', 'pw'):
                p = path(s, w, y)
                if not check_only:
                    a = image(s, y, *factors(P, w, y, gids), lab, c0, F)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    pr = dict(prof, driver='COG', dtype='float64', nodata=np.nan, compress='DEFLATE', predictor=3,
                              blocksize=512, overviews='NONE')
                    with rasterio.open(p, 'w', **pr) as dst:
                        dst.write(a, 1)
                        dst.update_tags(**tags(s, w, y))
                with rasterio.open(p) as r:
                    img[w] = r.read(1)
                size[w] += p.stat().st_size
            # the inequality statistics read the lit pixels from the source image, and the yearly people (2.2)
            u = Z.year(y, x_mean=img['mean'], x_pw=img['pw'], levels=('unit',), x_lit=source(s, y),
                       tv=True)['unit'].set_index('zone').reindex(gids)
            py = P[P.year == y].set_index('geo_id').reindex(gids)
            for w, cols in fam.items():
                for c in cols:
                    v, pv = u[c.removesuffix('_rh')].to_numpy(), py[c].to_numpy()
                    if (np.isnan(v) != np.isnan(pv)).any():
                        worst[w][c] = np.inf
                        continue
                    ok = np.isfinite(pv)
                    if ok.any():             # a statistic can be missing in every unit of a year (the _tv before 2015)
                        worst[w][c] = max(worst[w][c], float(np.max(np.abs(v[ok] - pv[ok]) / np.maximum(np.abs(pv[ok]), 1.0))))
        report[d.id] = {}
        for w in ('mean', 'pw'):
            m = max(worst[w].values())
            r = report[d.id][w] = dict(files=33, megabytes=round(size[w] / 1e6, 2), max_rel_diff_vs_panel=m,
                                       by_statistic=worst[w], equal=m <= TOL)
            print(d.id, w, {x: r[x] for x in ('megabytes', 'max_rel_diff_vs_panel', 'equal')}, flush=True)
    fams = [r for v in report.values() for r in v.values()]
    report['all_equal'] = all(r['equal'] for r in fams)
    report['total_megabytes'] = round(sum(r['megabytes'] for r in fams), 2)
    record('rasters', report)
    print('ALL EQUAL' if report['all_equal'] else 'NOT EQUAL', report['total_megabytes'], 'MB')
    if not report['all_equal']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
