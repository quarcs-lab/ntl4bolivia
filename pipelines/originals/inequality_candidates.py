"""Why some candidate inequality statistics are not in 2.2: each candidate's missing share and the share of units at
one value, by year, in both original series (the evidence behind DECISIONS D41 and INEQUALITY.md, the section on how they are checked).

A candidate is left out when it is near-constant (more than half of the units at one value) or undefined (missing)
in most units in every year looked at, or unstable by construction:
    area top-10 % share   the brightest tenth of a unit's land holds all its light in most units
    bottom-40 % share     the darkest 40 % (of land, of people) hold no light in most units, in every view
    Palma ratio           top 10 % / bottom 40 %: undefined where the bottom 40 % hold none
    light-per-person CV   dominated by pixels with a fraction of a person
    Williamson index      between settlements (the people-weighted CV of their light per person): dominated by
                          settlements with a fraction of a person
The statistics that are kept are reported the same way, for comparison.
Output: pipelines/originals/results/inequality_candidates.json
Usage:  uv run python originals/inequality_candidates.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
import inequality as E  # noqa: E402
import zonal  # noqa: E402
from grid import GRIDS  # noqa: E402

YEARS = {'viirs-like': (1992, 2011, 2013, 2024), 'dmsp-like': (1992, 2013, 2014, 2024)}
EXTRA = {'ntl': ('top10', 'bottom40', 'palma'), 'ntl_pw': ('bottom40', 'palma'), 'ntl_lpp': ('bottom40', 'palma', 'cv')}


def candidates(z, nz, w, k):
    """The candidate indices of one view, per unit (ties merged as in lib/inequality.py)."""
    gz, gk, gw = E._steps(z, k, w)
    start, end = np.searchsorted(gz, np.arange(nz), 'left'), np.searchsorted(gz, np.arange(nz), 'right')
    out = {c: np.full(nz, np.nan) for c in ('top10', 'bottom40', 'palma', 'cv')}
    for j in range(nz):
        W_, K_ = gw[start[j]:end[j]], gk[start[j]:end[j]]
        A_ = W_ * K_
        Wt, At = W_.sum(), A_.sum()
        if not (Wt > 0 and At > 0):
            continue
        cA, cW = np.cumsum(A_), np.cumsum(W_)
        top = 1 - E._lorenz_at(cW, cA, W_, A_, Wt, At, 0.9)
        b40 = E._lorenz_at(cW, cA, W_, A_, Wt, At, 0.4)
        mu = At / Wt
        out['top10'][j], out['bottom40'][j] = top, b40
        out['palma'][j] = top / b40 if b40 > 0 else np.nan
        out['cv'][j] = np.sqrt(np.sum(W_ * (K_ - mu) ** 2) / Wt) / mu
    return out


def williamson(I, x, land, nz):
    """The Williamson index between each unit's settlements (as lib/inequality.py's sett_pw_*): the people-weighted
    CV of the settlements' light per person."""
    zr, lit, pop = I.zone_raster('unit'), x > I.thr, I.pop2d
    out = np.full(nz, np.nan)
    for j, sl in enumerate(ndimage.find_objects(zr + 1, max_label=nz)):
        if sl is None:
            continue
        lab, n = ndimage.label(lit[sl] & land[sl] & (zr[sl] == j), structure=E.EIGHT)
        if n < 2:
            continue
        idx = np.arange(1, n + 1)
        s, pc = ndimage.sum_labels(x[sl], lab, idx), ndimage.sum_labels(pop[sl], lab, idx)
        hp = pc > 0
        if hp.sum() < 2 or s[hp].sum() <= 0:
            continue
        y, ybar = s[hp] / pc[hp], s[hp].sum() / pc[hp].sum()
        out[j] = np.sqrt(np.sum(pc[hp] / pc[hp].sum() * (y - ybar) ** 2)) / ybar
    return out


def describe(v):
    v = np.asarray(v, float)
    ok = v[~np.isnan(v)]
    one = float(np.unique(np.round(ok, 6), return_counts=True)[1].max() / len(v)) if len(ok) else 1.0
    return {'missing_share': float(np.isnan(v).mean()), 'one_value_share': one,
            'median': float(np.median(ok)) if len(ok) else None, 'max': float(ok.max()) if len(ok) else None}


def main():
    res = {}
    for s, years in YEARS.items():
        Z = zonal.Zonal(s)
        g = GRIDS[s]
        I = E.Inequality(Z, (g.height, g.width), zonal._pop(s))
        nz = len(Z.labels['unit'])
        zu = Z.zmap['unit'][Z.u]
        for y in years:
            x = zonal.source(s, y)
            land = zonal.land(s, y)
            keep = land.ravel()[Z.f]
            v, p = x.ravel()[Z.f], Z.p
            hp = p > 0
            kept = I.year(land, x, x, x, ('unit',))['unit']
            r = {c: describe(kept[c]) for c in E.COLUMNS}
            for view, (zz, w, k) in {'ntl': (zu[keep], np.ones(int(keep.sum())), v[keep]),
                                     'ntl_pw': (zu[hp], p[hp], v[hp]),
                                     'ntl_lpp': (zu[hp], p[hp], v[hp] / p[hp])}.items():
                c = candidates(zz, nz, w, k)
                r.update({f'{view}_{i} (left out)': describe(c[i]) for i in EXTRA[view]})
            r['sett_pw_williamson (left out)'] = describe(williamson(I, x, land, nz))
            res.setdefault(s, {})[str(y)] = r
            print(s, y, 'done', flush=True)
    out = HERE / 'results' / 'inequality_candidates.json'
    out.write_text(json.dumps({'rule': 'left out if near-constant (> half of the units at one value) or undefined in '
                                       'most units in every year looked at, or unstable by construction',
                               'by_series_year': res}, indent=1))
    print('wrote', out)


if __name__ == '__main__':
    main()
