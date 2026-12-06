"""The monthly VIIRS-like dataset's reharmonization (2.1): the images run_viirs.py --monthly fits on and the monthly
images the products are made of. The owner's choice (2026-12-06, checkpoint 2 of 2.1): the annual VIIRS-like
machinery, unchanged, re-fitted on each year's mean of the monthly images.

    yearly(y)        the mean of year y's monthly images: 1992 has 9 (April-December); 2012 is the mean of its nine
                     VIIRS months (April-December), the VIIRS side's 2012; the reconstruction's 2012 (January-March)
                     enters no fit. Cached as float64 COGs in work/reharmonize/monthly/means/ (local)
    c0               the January 2017 offset, estimated on the yearly means (viirs_like.offset_c0, unchanged)
    F                the common floor, on the monthly images: the smallest 0.01-nW value at or above every VIIRS
                     month's 0.1 % quantile of positive V' (V' = V, less c0 on positive pixels from 2017-01)
    vstar(x, t)      a VIIRS month's V*: less c0 on its positive pixels from 2017-01, then 0 below F
    vstar_yearly(y)  the mean of year y's monthly V* (the VIIRS side of the link: m(V*_2013) and the year noise)
    image(t, ...)    one month's image of a link family: a reconstructed month (to 2012-03) times the unit's link;
                     a VIIRS month, V*. NaN outside every unit (the recipe of rasters.image, by month)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from common import WORK, read, write_cog

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'lib'), str(Path(__file__).resolve().parents[1])]
from grid import monthly_cog  # noqa: E402
from registry import MONTHS, MSERIES  # noqa: E402

S = MSERIES['viirs-like-monthly']
SEAM = S.seam[1]                     # '2012-04': the first VIIRS month
STEP = '2017-01'
MEANS = WORK / 'monthly' / 'means'
VIIRS_MONTHS = [p for p in MONTHS if p >= SEAM]


def months_of(year, side=None):
    """Year's periods; side 'viirs' or 'recon' keeps one era's months (2012 has both)."""
    ps = [p for p in MONTHS if p.startswith(f'{year}-')]
    if side == 'viirs':
        ps = [p for p in ps if p >= SEAM]
    elif side == 'recon':
        ps = [p for p in ps if p < SEAM]
    return ps


def month(period) -> np.ndarray:
    return read(monthly_cog(period))


def _cached(name, make, tags):
    path = MEANS / f'{name}.tif'
    if path.exists():
        return read(path)
    a = make()
    write_cog(path, a, 'viirs-like', tags, dtype='float64')
    return read(path)


def yearly(year) -> np.ndarray:
    """The mean of the year's monthly images (2012: its VIIRS months)."""
    ps = months_of(year, 'viirs' if year == 2012 else None)
    return _cached(f'mean_{year}', lambda: np.mean([month(p) for p in ps], axis=0),
                   dict(meaning=f'mean of the monthly VIIRS-like images {ps[0]}..{ps[-1]}', months=len(ps)))


def vstar(x, period, c0, F) -> np.ndarray:
    if period >= STEP:
        x = np.where(x > 0, np.maximum(x - c0, 0), 0.0)
    return np.where(x < F, 0.0, x)


def floor_F(c0, dom) -> tuple[float, dict]:
    """viirs_like.floor_F on every VIIRS month (FLOOR = 0.05 nW as its lower bound)."""
    from viirs_like import FLOOR
    floors = {}
    for p in VIIRS_MONTHS:
        x = month(p)
        if p >= STEP:
            x = np.where(x > 0, np.maximum(x - c0, 0), 0.0)
        pos = x[(x > 0) & dom.reshape(x.shape)]
        floors[p] = dict(min_positive=float(pos.min()), q001=float(np.quantile(pos, 0.001)))
    F = max(FLOOR, float(np.ceil(max(v['q001'] for v in floors.values()) * 100 - 1e-9) / 100))
    return F, floors


def vstar_yearly(year, c0, F) -> np.ndarray:
    """The mean of the year's monthly V* (2012: April-December). Not cached: c0 and F are this run's."""
    ps = months_of(year, 'viirs')
    return np.mean([vstar(month(p), p, c0, F) for p in ps], axis=0)


def image(period, link_ln, lab, c0, F) -> np.ndarray:
    """One month's image of a link family: link_ln per unit in units.csv order (= label - 1)."""
    x = month(period)
    if period < SEAM:
        paint = np.concatenate([[np.nan], np.exp(np.asarray(link_ln, float))])[lab]
        out = x * paint
    else:
        out = vstar(x, period, c0, F)
    return np.where(lab > 0, out, np.nan)
