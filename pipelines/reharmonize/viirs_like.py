"""VIIRS-like (Cheng et al. 2026): the pixel corrections and the emulator, ported from the legacy
package (legacy/ntl-reharmonized-bolivia-adm3-viirs-like/harmonize/s2_step2017.py, s3_emulator.py).

offset_c0   the January 2017 additive offset on lit pixels (split-year trend fits, placebo-identified bins)
floor_F     the common floor of the VIIRS era after the offset
vstar       V* = V - c0 for t >= 2017 where V > 0 (floored at 0), then values < F set to 0
Emulator    E2: R^[p,tau] = max(R[p,b] + h(D~[p,tau]) - h(D~[p,b]), 0), h = isotonic E[R | D~] on 1993..b,
            D~ = DMSP-like on the 15" grid blurred by sigma = 1 px; predictions floored at 0.05 nW.
            `truncate` = None reproduces the legacy blur; 4.0 is audit R6's primary choice.
"""
from __future__ import annotations

import numpy as np

from common import blur, dmsp_on_viirs_grid, pav, src

FLOOR = 0.05
STEP_YEAR = 2017
VIIRS_YEARS = list(range(2012, 2025))
FULL = [y for y in VIIRS_YEARS if y != 2012]
EVEN = [y for y in FULL if y % 2 == 0]
ODD_PRE = [2013, 2015]
EDGES = [0.05, 0.1, 0.2, 0.4, 1, 2, 5, 10, 30, np.inf]
PLACEBO_TOL = 0.05
EMULATOR = dict(kind='E2', k=0, sigma_s=1)          # the legacy selection (s3_emulator.json), kept


def coefs(Y, years, breaks):
    t = np.array(years, float)
    X = np.stack([np.ones_like(t), t - t.mean()] + [(t >= b).astype(float) for b in breaks], axis=1)
    return (Y @ np.linalg.pinv(X).T)[:, 2:]


def _bins(c, Bv, sel):
    out, lo = [], 0.0
    for hi in EDGES:
        k = sel & (Bv < hi) & ((Bv >= lo) if lo > 0 else True)
        out.append(dict(lo=lo, hi=hi, n=int(k.sum()), c_median=float(np.median(c[k])) if k.any() else None))
        lo = hi
    return out


def offset_c0(V: dict, dom: np.ndarray, unit_of_pixel=None, dept_of_unit=None, seed=20261202) -> dict:
    """c0 from the pixels of `dom` (flat bool) that are positive in some VIIRS year (legacy step 2a).
    With unit_of_pixel / dept_of_unit, also the department-stratified cross-fit (a diagnostic)."""
    shape = V[2013].shape
    d = dom.reshape(shape) & np.any([V[y] > 0 for y in VIIRS_YEARS], axis=0)
    idx = np.flatnonzero(d)
    Y = np.stack([V[y].ravel()[idx] for y in FULL], axis=1)
    B = np.mean([V[y].ravel()[idx] for y in ODD_PRE], axis=0)
    c_even = coefs(Y[:, [FULL.index(y) for y in EVEN]], EVEN, [STEP_YEAR])[:, 0]
    cp = coefs(Y[:, 1:], FULL[1:], [2015, STEP_YEAR, 2020])
    allp = np.ones(idx.size, bool)
    tab = dict(split_year=_bins(c_even, B, allp), placebo_2015=_bins(cp[:, 0], Y[:, 0], allp),
               placebo_2017=_bins(cp[:, 1], Y[:, 0], allp), placebo_2020=_bins(cp[:, 2], Y[:, 0], allp))
    ident = [i for i in range(1, len(EDGES))
             if abs(tab['placebo_2015'][i]['c_median']) <= PLACEBO_TOL and abs(tab['placebo_2020'][i]['c_median']) <= PLACEBO_TOL]
    lo_id, hi_id = tab['split_year'][ident[0]]['lo'], tab['split_year'][ident[-1]]['hi']
    in_id = (B >= lo_id) & (B < hi_id)
    c0 = float(np.median(c_even[in_id]))
    out = dict(c0=c0, domain_pixels=int(idx.size), identification_bins=dict(index=ident, lo=lo_id, hi=hi_id, n_pixels=int(in_id.sum())),
               bins=tab)
    if unit_of_pixel is not None:
        u = unit_of_pixel[idx]
        rng = np.random.default_rng(seed)
        nunits = len(dept_of_unit)
        half = np.zeros(nunits, int)
        for dd in np.unique(dept_of_unit):
            ids = np.flatnonzero(dept_of_unit == dd); rng.shuffle(ids); half[ids[len(ids) // 2:]] = 1
        ph = np.where(u >= 0, half[np.maximum(u, 0)], -1)
        cross = {}
        for est, ho in ((0, 1), (1, 0)):
            ce = float(np.median(c_even[in_id & (ph == est)]))
            Yc = Y.copy(); post = np.array(FULL) >= STEP_YEAR
            Yc[:, post] = np.where(Y[:, post] > 0, np.maximum(Y[:, post] - ce, 0), 0)
            r = coefs(Yc[:, [FULL.index(y) for y in EVEN]], EVEN, [STEP_YEAR])[:, 0]
            cross[f'half{est}_to_half{ho}'] = dict(c0=ce, residual_median=float(np.median(r[in_id & (ph == ho)])))
        out['cross_fitted'] = cross
    return out


def floor_F(V: dict, c0: float, dom: np.ndarray) -> tuple[float, dict]:
    """The common floor: the smallest 0.01-nW value at or above every VIIRS year's 0.1 % quantile of
    positive V' over `dom` (legacy step 2b)."""
    floors = {}
    for y in VIIRS_YEARS:
        x = V[y]
        if y >= STEP_YEAR:
            x = np.where(x > 0, np.maximum(x - c0, 0), 0.0)
        pos = x[(x > 0) & dom.reshape(x.shape)]
        floors[y] = dict(min_positive=float(pos.min()), q001=float(np.quantile(pos, 0.001)))
    F = max(FLOOR, float(np.ceil(max(v['q001'] for v in floors.values()) * 100 - 1e-9) / 100))
    return F, floors


def vstar(x: np.ndarray, year: int, c0: float, F: float) -> np.ndarray:
    if year >= STEP_YEAR:
        x = np.where(x > 0, np.maximum(x - c0, 0), 0.0)
    return np.where(x < F, 0.0, x)


class Emulator:
    """E2 with sigma_s = 1 (legacy selection). Pixels of `mask` (flat bool) train h."""

    def __init__(self, mask: np.ndarray, truncate: float | None, s: int = 1, dmsp_override: dict | None = None,
                 source=None):
        self.M, self.trunc, self.s = mask, truncate, s
        self.R, self.D, self.Dt = {}, {}, {}
        self.override = dmsp_override or {}
        self.source = source            # year -> the reconstruction's image (2.1 monthly: the mean of its months)

    def r(self, y):
        if y not in self.R:
            self.R[y] = src('viirs-like', y) if self.source is None else self.source(y)
        return self.R[y]

    def dt(self, y):
        if y not in self.Dt:
            d = dmsp_on_viirs_grid(y, self.override.get(y))
            self.Dt[y] = blur(d, [self.s], [1.0], self.trunc) if self.s > 0 else d
        return self.Dt[y]

    def fit_h(self, years, nbins=100):
        ref = self.dt(years[-1]).ravel()[self.M]
        edges = np.unique(np.quantile(ref[ref > 0], np.linspace(0, 1, nbins + 1)[1:-1]))
        sw, sr, sd = np.zeros(len(edges) + 2), np.zeros(len(edges) + 2), np.zeros(len(edges) + 2)
        for y in years:
            d = self.dt(y).ravel()[self.M]; r = self.r(y).ravel()[self.M]
            b = np.where(d > 0, 1 + np.searchsorted(edges, d), 0)
            sw += np.bincount(b, minlength=sw.size); sr += np.bincount(b, weights=r, minlength=sw.size)
            sd += np.bincount(b, weights=d, minlength=sw.size)
        ok = sw > 0
        x = sd[ok] / sw[ok]; y_ = pav(sr[ok] / sw[ok], sw[ok])
        return lambda d: np.interp(d, x, y_)

    def predict(self, b, tau, h, base=None):
        Rb = self.r(b) if base is None else base
        out = np.maximum(Rb + h(self.dt(tau)) - h(self.dt(b)), 0)
        return np.where(out < FLOOR, 0.0, out)
