"""Independent re-implementation of the VIIRS-like emulator (METHODS 5.2), shared by a2/a5.

E0 persistence; E1 ratio R_b (D_t + k)/(D_b + k); E2 additive R_b + h(D_t) - h(D_b), floored at 0;
E3 = E1 where R_b > 0, else E2. D = DMSP-like image resampled to the 15" grid by area-weighted
averaging, optionally blurred by a normalised Gaussian (sigma in 15" pixels). h = isotonic regression
of R on D pooled over the training years: bin 0 is D = 0, then 100 quantile bins of D > 0 in the
last training year. Values below the floor (0.05) are set to 0.

blur='fft' convolves in the Fourier domain with zero padding and sets values < 1e-9 to 0 (the
reading of METHODS 5.2 that the package implements); blur='ndimage' truncates the kernel at 4 sigma
(a common alternative), used as a sensitivity; clip sets the FFT zero threshold (default 1e-9). repair2009=True replaces DMSP 2009 by the DMSP-like
package's repaired image (work/dmsp_2009_repaired.tif, its step 2).
"""
from __future__ import annotations

import itertools

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.warp import reproject
from scipy.ndimage import gaussian_filter
from sklearn.isotonic import IsotonicRegression

from lib import DL, RASTERS, VL

FLOOR = 0.05


def fft_blur(a, s, clip=1e-9):
    if s == 0:
        return a
    pad = int(np.ceil(4 * s)) + 1
    h, w = a.shape
    H, W = h + 2 * pad, w + 2 * pad
    F = np.fft.rfft2(np.pad(a, pad), s=(H, W))
    f2 = np.fft.fftfreq(H)[:, None] ** 2 + np.fft.rfftfreq(W)[None, :] ** 2
    out = np.fft.irfft2(F * np.exp(-2 * np.pi ** 2 * s ** 2 * f2), s=(H, W))[pad:pad + h, pad:pad + w]
    out[out < clip] = 0.0
    return out


class Emu:
    def __init__(self, repair2009=False, blur='fft', years_r=range(1993, 2012), years_d=range(1993, 2014), clip=1e-9):
        with rasterio.open(RASTERS / 'viirs-like' / 'ntl_viirslike_bolivia_2013.tif') as s:
            self.prof = s.profile
        z = np.load(VL / 'work' / 'zonal_weights_15s.npz')
        self.uid, self.pix, self.frac = z['uid'], z['pix'], z['frac'].astype(float)
        self.geo = z['geo_id'].astype(str)
        self.n = len(self.geo)
        self.M = np.zeros(int(z['npix']), bool); self.M[self.pix] = True
        self.repair2009, self.blur_kind, self.clip = repair2009, blur, clip
        self.R = {y: self._readv(y) for y in years_r}
        self.D0 = {y: self._readd(y) for y in years_d}
        self._bc = {}
        self.SR = {y: self.usum(self.R[y]) for y in self.R}

    def usum(self, a):
        return np.bincount(self.uid, weights=self.frac * a.ravel()[self.pix], minlength=self.n)

    def _readv(self, y):
        with rasterio.open(RASTERS / 'viirs-like' / f'ntl_viirslike_bolivia_{y}.tif') as s:
            return s.read(1).astype(float)

    def _readd(self, y):
        p = DL / 'work' / 'dmsp_2009_repaired.tif' if (self.repair2009 and y == 2009) else RASTERS / 'dmsp-like' / f'ntl_dmsplike_bolivia_{y}.tif'
        out = np.zeros((self.prof['height'], self.prof['width']))
        with rasterio.open(p) as s:
            reproject(s.read(1).astype(float), out, src_transform=s.transform, src_crs=s.crs,
                      dst_transform=self.prof['transform'], dst_crs=self.prof['crs'], resampling=Resampling.average)
        return out

    def D(self, y, s):
        if (y, s) not in self._bc:
            a = self.D0[y]
            if s == 0:
                self._bc[(y, s)] = a
            elif self.blur_kind == 'fft':
                self._bc[(y, s)] = fft_blur(a, s, self.clip)
            else:
                self._bc[(y, s)] = gaussian_filter(a, sigma=s, mode='constant', truncate=4.0)
        return self._bc[(y, s)]

    def fit_h(self, years, s):
        ref = self.D(years[-1], s).ravel()[self.M]
        edges = np.unique(np.quantile(ref[ref > 0], np.linspace(0, 1, 101)[1:-1]))
        nb = len(edges) + 2
        cw, cr, cd = np.zeros(nb), np.zeros(nb), np.zeros(nb)
        for y in years:
            d, r = self.D(y, s).ravel()[self.M], self.R[y].ravel()[self.M]
            b = np.where(d > 0, 1 + np.searchsorted(edges, d), 0)
            cw += np.bincount(b, minlength=nb); cr += np.bincount(b, r, minlength=nb); cd += np.bincount(b, d, minlength=nb)
        ok = cw > 0
        x, yv = cd[ok] / cw[ok], cr[ok] / cw[ok]
        yi = IsotonicRegression(increasing=True).fit(np.arange(ok.sum()), yv, sample_weight=cw[ok]).predict(np.arange(ok.sum()))
        return lambda d: np.interp(d, x, yi)

    def predict(self, kind, b, t, k=0, s=0, h=None):
        Rb = self.R[b]
        if kind == 'E0':
            out = Rb.copy()
        else:
            d0, d1 = self.D(b, s), self.D(t, s)
            e1 = Rb * (d1 + k) / (d0 + k) if kind in ('E1', 'E3') else None
            if kind == 'E1':
                out = e1
            else:
                e2 = np.maximum(Rb + h(d1) - h(d0), 0)
                out = e2 if kind == 'E2' else np.where(Rb > 0, e1, e2)
        return np.where(out < FLOOR, 0.0, out)

    def unit_err(self, pred, t):
        sp, st = self.usum(pred), self.SR[t]
        e = np.full(self.n, np.nan)
        ok = (sp > 0) & (st > 0)
        e[ok] = np.log(sp[ok]) - np.log(st[ok])
        return e, sp, st

    @staticmethod
    def grid():
        return [('E0', 0, 0)] + [(kind, k, s) for kind in ('E1', 'E3') for k, s in itertools.product((1, 3, 10), (0, 1, 2))] \
            + [('E2', 0, s) for s in (0, 1, 2)]
