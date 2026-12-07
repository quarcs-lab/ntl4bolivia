"""Exact zonal statistics of a light image: the engine of every statistic in the four datasets.

For each zone (the 343 units, the 9 departments, Bolivia) and one image of one year:

  area statistics (family 'mean'), over the zone's LAND pixels of the year (not permanent water of the
  year, not salt flat), each member pixel once, a dark pixel as 0:
      n_px, ntl_sum, ntl_mean           count, sum, sum / count
      ntl_sd                            population SD (divide by n), two-pass about the mean
      ntl_min ... ntl_max               quantiles by the inverted CDF (type 1): x_(k), k = ceil(q n / 100),
                                        computed in integers; q = 0 is the minimum, q = 100 the maximum
      ntl_cv                            ntl_sd / ntl_mean (missing when the mean is 0)
      ntl_gini                          sum_i (2i - n - 1) x_(i) / (n sum x) over the sorted pixels, zeros
                                        included (missing when the zone has no light)
      n_px_<k>, ntl_sum_<k>,            the pixels above each lit threshold of the series (strictly greater),
      ntl_mean_<k>, share_<k>           their light, its mean (missing if none), their share of the land
  population statistics (family 'pw'), over ALL the zone's member pixels (water and salt hold no people),
  each weighted by its WorldPop 2024 people p:
      pop_wp_2024, n_px_all             sum of p, member pixels
      ntl_pw                            sum(p x) / sum(p)
      ntl_pw_sd                         sqrt(sum p (x - ntl_pw)^2 / sum p)
      ntl_pw_p<q>                       the lower weighted quantile: the smallest x whose cumulative people,
                                        over the pixels ordered by (value, flat index), reach (q/100) of all
      pop_lit, pop_share_lit            the people in pixels above the series' 'lit' threshold, their share

  inequality statistics (2.2): lib/inequality.py, on the same members and zones (area view and spatial
  structure from x_mean, people and light-per-person views and the NLDI from x_pw; 'lit' from x_lit, the source
  image); at department and Bolivia level also the within/between parts of the Theil T and the MLD of the lit.

Sums run in the order of lib/members.py::pairs() (by unit, then pixel), exactly as lib/aggregate.py, so
n_px, ntl_sum, ntl_mean and ntl_pw equal aggregate.Mean / aggregate.PW bit for bit. Images are read one
year at a time (no cache of every band). The independent check of every order statistic, the SD and the
Gini is lib/zonal_ref.py.
"""
from functools import lru_cache

import numpy as np
import pandas as pd
import rasterio

from grid import GRIDS, REPO, source_cog
from members import pairs

SHARED = REPO / 'datasets' / '_shared'
TV_YEARS = (2015, 2024)     # the yearly-people statistics (lib/inequality.py TV_YEARS)
SALT_SHARE = 0.5
AREA_Q = (0, 10, 25, 50, 75, 90, 99, 100)
PW_Q = (10, 50, 90)
QNAME = {0: 'ntl_min', 100: 'ntl_max'}
LEVELS = ('unit', 'dept', 'nation')


def _read(path, band=1):
    with rasterio.open(path) as r:
        return r.read(band)


def source(series, year):
    """The source image of a year, float64 (the values Earth Engine reduces: toDouble())."""
    return _read(source_cog(series, year)).astype(np.float64)


def land(series, year):
    g = GRIDS[series]
    water = _read(SHARED / 'rasters' / f'water_{g.key}.tif', year - 1991).astype(bool)
    return ~water & ~_salt(series)


@lru_cache(maxsize=2)
def _salt(series):
    return _read(SHARED / 'rasters' / f'salt_{GRIDS[series].key}.tif') >= SALT_SHARE


@lru_cache(maxsize=2)
def _pop(series):
    return _read(SHARED / 'rasters' / f'pop2024_{GRIDS[series].key}.tif').astype(np.float64)


@lru_cache(maxsize=4)
def _pop_year(series, year):
    """WorldPop of one year 2015-2024 on the series' grid (2.2: the yearly-people inequality statistics)."""
    if year == 2024:
        return _pop(series)
    return _read(SHARED / 'rasters' / f'pop{year}_{GRIDS[series].key}.tif').astype(np.float64)   # ee/aux_rasters.py


@lru_cache(maxsize=1)
def zones():
    """The zone of each unit at each level: unit index, department index (departments in the order of the
    units' keys, so that zones are contiguous in pairs() order) and 0 for Bolivia; and their labels."""
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    sdsn = U.geo_id.str[3:5].astype(int).to_numpy()
    order = sorted(set(sdsn))
    dept = np.array([order.index(v) for v in sdsn])
    assert (np.diff(dept) >= 0).all(), 'units.csv must be sorted by geo_id'
    D = U.drop_duplicates('dept').assign(z=lambda t: t.geo_id.str[3:5].astype(int).map(order.index)).sort_values('z')
    labels = {
        'unit': pd.DataFrame({'zone': U.geo_id, 'name': U.mun_name, 'dept': U.dept}),
        'dept': pd.DataFrame({'zone': D.dept_code.astype(str).to_numpy(), 'name': D.dept.to_numpy(), 'dept': D.dept.to_numpy()}),
        'nation': pd.DataFrame({'zone': ['BO'], 'name': ['Bolivia'], 'dept': ['']}),
    }
    return {'unit': np.arange(len(U)), 'dept': dept, 'nation': np.zeros(len(U), int)}, labels


def _area(z, nz, v, lit):
    """Area statistics of the values v (land member pixels, in pairs() order) by zone z (non-decreasing)."""
    out = {}
    n = np.bincount(z, minlength=nz)
    s = np.bincount(z, weights=v, minlength=nz)
    with np.errstate(invalid='ignore', divide='ignore'):
        mean = np.where(n > 0, s / n, np.nan)
        d = v - mean[z]
        sd = np.sqrt(np.bincount(z, weights=d * d, minlength=nz) / n)
        out.update(n_px=n, ntl_sum=s, ntl_mean=mean, ntl_sd=np.where(n > 0, sd, np.nan),
                   ntl_cv=np.where(mean > 0, sd / mean, np.nan))
    o = np.lexsort((v, z))
    vs = v[o]
    start = np.searchsorted(z, np.arange(nz), 'left')
    has = n > 0
    for q in AREA_Q:
        k = np.maximum((q * n + 99) // 100, 1)          # ceil(q n / 100), at least the first pixel
        idx = np.where(has, start + k - 1, 0)
        out[QNAME.get(q, f'ntl_p{q}')] = np.where(has, vs[idx], np.nan)
    i = np.arange(len(vs)) - start[z] + 1              # rank within the zone (z is sorted, so z[o] == z)
    g = np.bincount(z, weights=(2 * i - n[z] - 1) * vs, minlength=nz)
    with np.errstate(invalid='ignore', divide='ignore'):
        out['ntl_gini'] = np.where(s > 0, g / (n * s), np.nan)
    for k, thr in lit.items():
        hit = v > thr
        nk = np.bincount(z[hit], minlength=nz)
        sk = np.bincount(z[hit], weights=v[hit], minlength=nz)
        with np.errstate(invalid='ignore', divide='ignore'):
            out[f'n_px_{k}'], out[f'ntl_sum_{k}'] = nk, sk
            out[f'ntl_mean_{k}'] = np.where(nk > 0, sk / np.maximum(nk, 1), np.nan)
            out[f'share_{k}'] = np.where(n > 0, nk / np.maximum(n, 1), np.nan)
    return out


def _people(z, nz, v, p, f, thr):
    """Population statistics of the values v over all member pixels, weights p, flat indices f."""
    out = {}
    P = np.bincount(z, weights=p, minlength=nz)
    S = np.bincount(z, weights=p * v, minlength=nz)
    with np.errstate(invalid='ignore', divide='ignore'):
        pw = np.where(P > 0, S / P, np.nan)
        d = v - pw[z]
        out.update(pop_wp_2024=P, n_px_all=np.bincount(z, minlength=nz), ntl_pw=pw,
                   ntl_pw_sd=np.where(P > 0, np.sqrt(np.bincount(z, weights=p * d * d, minlength=nz) / P), np.nan))
        lit = np.bincount(z, weights=p * (v > thr), minlength=nz)
        out['pop_lit'] = lit
        out['pop_share_lit'] = np.where(P > 0, lit / P, np.nan)
    o = np.lexsort((f, v, z))
    vs, ps = v[o], p[o]
    start = np.searchsorted(z, np.arange(nz), 'left')
    end = np.searchsorted(z, np.arange(nz), 'right')
    for q in PW_Q:
        out[f'ntl_pw_p{q}'] = np.full(nz, np.nan)
    for j in range(nz):
        a, b = start[j], end[j]
        if b <= a:
            continue
        cw = np.cumsum(ps[a:b])
        tot = cw[-1]
        if not tot > 0:
            continue
        for q in PW_Q:
            out[f'ntl_pw_p{q}'][j] = vs[a + np.searchsorted(cw, tot * q / 100, 'left')]
    return out


class Zonal:
    """The statistics of one series' images, per zone level. Area statistics come from `x_mean`, population
    statistics from `x_pw` (the same image for an original dataset; the two link images for a reharmonized
    one)."""

    def __init__(self, series):
        self.series = series
        self.u, self.f = pairs(series)
        self.p = _pop(series).ravel()[self.f]
        from registry import SERIES
        self.lit = dict(SERIES[series].lit)
        self.zmap, self.labels = zones()

    def year(self, year, x_mean=None, x_pw=None, levels=LEVELS, x_lit=None, inequality=True, tv=False):
        """`x_lit`: the image that says which pixels are lit for the inequality statistics (the source image; it
        defaults to x_mean, which is the source in an original dataset: a reharmonized caller passes it). `tv`: also
        the yearly-people statistics (annual datasets; computed in 2015-2024, missing in other years)."""
        x_mean = source(self.series, year) if x_mean is None else x_mean
        x_pw = x_mean if x_pw is None else x_pw
        x_lit = x_mean if x_lit is None else x_lit
        land2d = land(self.series, year)
        keep = land2d.ravel()[self.f]
        va = x_mean.ravel()[self.f[keep]]
        vw = x_pw.ravel()[self.f]
        ptv = _pop_year(self.series, year) if tv and TV_YEARS[0] <= year <= TV_YEARS[1] else None
        ineq = self.inequality().year(land2d, x_mean, x_pw, x_lit, levels, tv=tv, pop_tv=ptv) if inequality else {}
        res = {}
        for lev in levels:
            zu = self.zmap[lev][self.u]
            nz = len(self.labels[lev])
            st = _area(zu[keep], nz, va, self.lit)
            st.update(_people(zu, nz, vw, self.p, self.f, self.lit['lit']))
            st.update(ineq.get(lev, {}))
            df = self.labels[lev][['zone']].copy()
            df.insert(1, 'year', year)
            res[lev] = pd.concat([df, pd.DataFrame(st, index=df.index)], axis=1)   # one block, not column by column
        return res

    def inequality(self):
        """The inequality engine on these members and zones (built once)."""
        if getattr(self, '_ineq', None) is None:
            from inequality import Inequality
            g = GRIDS[self.series]
            self._ineq = Inequality(self, (g.height, g.width), _pop(self.series))
        return self._ineq
