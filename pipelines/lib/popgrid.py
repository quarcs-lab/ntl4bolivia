"""People per light pixel, computed locally and exactly: each WorldPop 2024 cell (3", 100 m) is split
among the light pixels it overlaps in proportion to the overlapping area (in degrees; both grids are
axis-aligned on EPSG:4326, so the share factorises into an x share times a y share).

This is an independent check of Earth Engine's reduceResolution(sum) (pipelines/ee/aux_rasters.py),
whose exported bytes are what both engines use."""
import numpy as np
import rasterio
from scipy import sparse

from grid import GRIDS, PIPE

WP = PIPE / 'inputs' / 'worldpop' / 'bol_pop_2024_CN_100m_R2025A_v1.tif'


def overlap(src0, src_step, n_src, dst0, dst_step, n_dst):
    """Sparse (n_dst x n_src) matrix: share of each source interval inside each destination interval.
    Steps may be negative (rows run south)."""
    s_lo = src0 + src_step * np.arange(n_src)
    s_hi = s_lo + src_step
    lo_s, hi_s = np.minimum(s_lo, s_hi), np.maximum(s_lo, s_hi)
    d_lo = dst0 + dst_step * np.arange(n_dst)
    d_hi = d_lo + dst_step
    lo_d, hi_d = np.minimum(d_lo, d_hi), np.maximum(d_lo, d_hi)
    rows, cols, vals = [], [], []
    order = np.argsort(lo_d)
    lo_ds, hi_ds = lo_d[order], hi_d[order]
    for k in range(n_src):
        a = np.searchsorted(hi_ds, lo_s[k], side='right')
        b = np.searchsorted(lo_ds, hi_s[k], side='left')
        for j in range(a, b):
            ov = min(hi_s[k], hi_ds[j]) - max(lo_s[k], lo_ds[j])
            if ov > 0:
                rows.append(order[j]); cols.append(k); vals.append(ov / abs(src_step))
    return sparse.csr_matrix((vals, (rows, cols)), shape=(n_dst, n_src))


def pop_on_grid(series):
    g = GRIDS[series]
    with rasterio.open(WP) as r:
        P = r.read(1, masked=True).filled(0).astype(np.float64)
        t = r.transform
    bt = g.box_transform
    Ax = overlap(t.c, t.a, P.shape[1], bt.c, bt.a, g.width)
    Ay = overlap(t.f, t.e, P.shape[0], bt.f, bt.e, g.height)
    return np.asarray((Ax @ np.asarray(Ay @ P).T).T)
