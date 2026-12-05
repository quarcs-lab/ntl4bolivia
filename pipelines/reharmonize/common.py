"""Shared tools of the reharmonization (NTL4Bolivia 2.0), ported from the legacy packages'
harmonize/common.py (legacy/ntl-reharmonized-bolivia-adm3-{viirs,dmsp}-like/harmonize/common.py).

Ported unchanged: the Fourier blur, isotonic regression (pool-adjacent-violators), the legacy
empirical-Bayes shrinkage, the pooling rule and the design matrices, the emulator's features, and the
two resamplings between the 15" and 30" grids. New: the blur truncated at 4 sigma (audit R6), the
statistic operators of the eight datasets (`Stat`), and the result recorder.

`Stat(series, kind)` gives one number per unit for a light image of a given year:
    'mean'    the plain mean over the unit's land that year (lib/aggregate.Mean): the mean datasets
    'pw'      the population-weighted mean, WorldPop 2024 per light pixel (lib/aggregate.PW)
    'S_leg'   legacy total light (3" coverage weights; legacy work/zonal_weights_*.npz)  - the gate only
    'PW_leg'  legacy PW mean (WorldPop 3" cells; legacy work/pw_weights_*.npz)           - the gate only
"""
from __future__ import annotations

import datetime as _dt
import json
import platform
import sys
from pathlib import Path

import numpy as np
import rasterio
import rasterio.warp
from rasterio.enums import Resampling

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path[:0] = [str(PIPE / 'lib'), str(PIPE)]
from grid import GRIDS, REPO, source_cog  # noqa: E402
from registry import SHARED  # noqa: E402

RESULTS = HERE / 'results'
WORK = PIPE / 'work' / 'reharmonize'


def product_dir(series, family):
    """Where run_viirs.py / run_dmsp.py write one link family's core files (data/panel.csv, data/links.csv,
    validation/placebo_tasks.csv): the same files 1.0 published as datasets/<series>-reharmonized-<family>/,
    which assemble_rh.py merges into the dataset datasets/<series>-reharmonized/."""
    return WORK / 'products' / series / family
LEGACY = REPO / 'legacy'
LEG_VL = LEGACY / 'ntl-reharmonized-bolivia-adm3-viirs-like'
LEG_DL = LEGACY / 'ntl-reharmonized-bolivia-adm3-dmsp-like'
SEED = 20261202
C0_LEGACY = 0.08524880930781359


# ------------------------------------------------------------------------------------------ raster I/O
def read(path) -> np.ndarray:
    with rasterio.open(path) as s:
        return s.read(1).astype('float64')


def src(series, year) -> np.ndarray:
    return read(source_cog(series, year))


def profile(series):
    with rasterio.open(source_cog(series, 2013)) as s:
        return s.profile.copy()


def dmsp_on_viirs_grid(year, path=None) -> np.ndarray:
    """DMSP-like 30" resampled to the 15" grid by area-weighted averaging (legacy, unchanged)."""
    dst = profile('viirs-like')
    out = np.zeros((dst['height'], dst['width']), dtype='float64')
    with rasterio.open(path or source_cog('dmsp-like', year)) as s:
        rasterio.warp.reproject(source=s.read(1).astype('float64'), destination=out, src_transform=s.transform,
                                src_crs=s.crs, dst_transform=dst['transform'], dst_crs=dst['crs'],
                                resampling=Resampling.average)
    return out


def on_dmsp_grid(year, offset=0.0) -> np.ndarray:
    """A VIIRS-like 15" image averaged onto the 30" grid; with `offset`, max(V - offset, 0) on the
    positive 15" pixels first (legacy, unchanged)."""
    dst = profile('dmsp-like')
    out = np.zeros((dst['height'], dst['width']), dtype='float64')
    with rasterio.open(source_cog('viirs-like', year)) as s:
        a = s.read(1).astype('float64')
        if offset:
            a = np.where(a > 0, np.maximum(a - offset, 0.0), 0.0)
        rasterio.warp.reproject(source=a, destination=out, src_transform=s.transform, src_crs=s.crs,
                                dst_transform=dst['transform'], dst_crs=dst['crs'], resampling=Resampling.average)
    return out


def write_cog(path: Path, arr: np.ndarray, series: str, tags: dict, dtype='float32') -> None:
    p = profile(series)
    p.update(driver='GTiff', dtype=dtype, count=1, compress='deflate', predictor=3 if dtype.startswith('float') else 2,
             tiled=True, blockxsize=512, blockysize=512, nodata=None, BIGTIFF='IF_SAFER')
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, 'w', **p) as d:
        d.write(arr.astype(dtype), 1)
        d.update_tags(**{k: str(v) for k, v in tags.items()})


# ------------------------------------------------------------------------------------------ blur
def blur(a: np.ndarray, sigmas, weights, truncate: float | None = None) -> np.ndarray:
    """Convolve `a` with sum_k weights[k] * Gaussian(sigmas[k]) (pixels).

    truncate=None: the legacy Fourier blur, untruncated, with values below 1e-9 set to 0 (so the
    Gaussian tails count as light wherever they exceed 1e-9: audit F20).
    truncate=4.0: the kernel is cut at 4 sigma (audit R6, the primary choice of 2.0): a pixel is lit
    only within 4 sigma of light; only round-off below 1e-12 is set to 0.
    truncate='fft:1e-3': the Fourier blur with values below 1e-3 set to 0 (R6's sensitivity).
    """
    if all(s == 0 for s in sigmas):
        return a * float(sum(weights))
    if truncate is None or isinstance(truncate, str):
        zero = 1e-9 if truncate is None else float(truncate.split(':')[1])
        pad = int(np.ceil(4 * max(sigmas))) + 1
        h, w = a.shape
        H, W = h + 2 * pad, w + 2 * pad
        A = np.fft.rfft2(np.pad(a, pad), s=(H, W))
        fy = np.fft.fftfreq(H)[:, None]
        fx = np.fft.rfftfreq(W)[None, :]
        f2 = fy ** 2 + fx ** 2
        T = sum(wk * np.exp(-2 * np.pi ** 2 * sk ** 2 * f2) for sk, wk in zip(sigmas, weights))
        out = np.fft.irfft2(A * T, s=(H, W))[pad:pad + h, pad:pad + w]
        out[out < zero] = 0.0
        return out
    from scipy.ndimage import gaussian_filter
    out = sum(wk * gaussian_filter(a, sk, truncate=truncate, mode='constant', cval=0.0) for sk, wk in zip(sigmas, weights))
    out[np.abs(out) < 1e-12] = 0.0
    return out


# ------------------------------------------------------------------------------------------ isotonic regression
def pav(y, w) -> np.ndarray:
    y = np.asarray(y, float); w = np.asarray(w, float)
    vals, wts, cnt = [], [], []
    for yi, wi in zip(y, w):
        vals.append(yi); wts.append(wi); cnt.append(1)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v = (vals[-2] * wts[-2] + vals[-1] * wts[-1]) / (wts[-2] + wts[-1])
            ww = wts[-2] + wts[-1]; c = cnt[-2] + cnt[-1]
            vals[-2:] = [v]; wts[-2:] = [ww]; cnt[-2:] = [c]
    return np.repeat(vals, cnt)


# ------------------------------------------------------------------------------------------ DMSP-like emulator features
def features(v: np.ndarray, mask: np.ndarray, truncate: float | None = None) -> np.ndarray:
    """The 13 neighbourhood features of the DMSP-like emulator (legacy PREREGISTRATION step 3)."""
    from scipy.ndimage import maximum_filter, uniform_filter
    f = [v, np.log(v + 0.05)]
    for s in (1, 2, 4, 8):
        f.append(np.log(blur(v, [s], [1.0], truncate) + 0.05))
    for k in (3, 7, 15):
        f.append(np.log(maximum_filter(v, size=k) + 0.05))
    for k in (7, 15):
        f.append(uniform_filter((v > 0.4).astype(float), size=k))
    m = mask.ravel()
    return np.stack([a.ravel()[m] for a in f], axis=1)


# ------------------------------------------------------------------------------------------ unit statistics
class Stat:
    """One statistic per unit (in units.csv order, sorted by geo_id) of a light image in `year`."""

    def __init__(self, series, kind):
        self.series, self.kind = series, kind
        if kind in ('mean', 'pw'):
            from aggregate import PW
            from units import units
            self.geo_id = units().geo_id.to_numpy().astype(str)
            self._pw = PW(series) if kind == 'pw' else None
            self._mean = {}
        else:
            leg = LEG_VL if series == 'viirs-like' else LEG_DL
            key = GRIDS[series].key
            name = 'zonal_weights' if kind == 'S_leg' else 'pw_weights'
            z = np.load(leg / 'work' / f'{name}_{key}.npz', allow_pickle=False)
            self.geo_id = z['geo_id'].astype(str)
            self.uid, self.pix = z['uid'], z['pix']
            self.w = z['frac'].astype('float64') if kind == 'S_leg' else z['w']
            self.pop = z['pop'] if kind == 'PW_leg' else None
            self.dom = np.zeros(int(z['npix']), bool); self.dom[z['pix']] = True
        self.n = len(self.geo_id)

    def mean_op(self, year):
        from aggregate import Mean
        if year not in self._mean:
            self._mean[year] = Mean(self.series, year)
        return self._mean[year]

    def __call__(self, img: np.ndarray, year: int) -> np.ndarray:
        if self.kind == 'mean':
            return self.mean_op(year).of(img)[0]
        if self.kind == 'pw':
            return self._pw.of(img)
        if self.kind == 'S_leg':
            return np.bincount(self.uid, weights=self.w * img.ravel()[self.pix], minlength=self.n)
        x = np.maximum(img.ravel()[self.pix], 0)
        num = np.bincount(self.uid, weights=self.w * x, minlength=self.n)
        return np.divide(num, self.pop, out=np.full(self.n, np.nan), where=self.pop > 0)

    def total(self, img, year):
        """The unit's statistic times its pixel count (light x pixels): the scale of R3's identification bar."""
        if self.kind == 'mean':
            m, s, n = self.mean_op(year).of(img)
            return s
        if self.kind == 'pw':
            if not hasattr(self, '_nall'):
                from aggregate import Mean
                self._nall = Mean(self.series, 2013, mask=False).n      # all member pixels (no mask): any year
            return self._pw.of(img) * self._nall
        return self(img, year)


def members_domain(series) -> np.ndarray:
    """Pixels whose centre is in some unit (Earth Engine's membership), flat boolean."""
    from members import pairs
    g = GRIDS[series]
    d = np.zeros(g.width * g.height, bool)
    d[pairs(series)[1]] = True
    return d


# ------------------------------------------------------------------------------------------ legacy shrinkage
def shrink_legacy(y, s2, X, iters=200) -> dict:
    """The legacy normal-normal shrinkage (one tau2, method of moments), unchanged."""
    has = np.isfinite(y)
    Xh, yh, sh = X[has], y[has], s2[has]
    tau2 = max(float(np.var(yh) - np.mean(sh)), 1e-4)
    for _ in range(iters):
        w = 1 / (tau2 + sh)
        XtW = Xh.T * w
        beta = np.linalg.solve(XtW @ Xh, XtW @ yh)
        r = yh - Xh @ beta
        new = max(float(np.mean(r ** 2 - sh)), 1e-4)
        if abs(new - tau2) < 1e-10:
            tau2 = new
            break
        tau2 = new
    w = 1 / (tau2 + sh)
    Vb = np.linalg.inv((Xh.T * w) @ Xh)
    prior = X @ beta
    post, var = prior.copy(), tau2 + np.einsum('ij,jk,ik->i', X, Vb, X)
    wt = tau2 / (tau2 + s2[has])
    post[has] = wt * y[has] + (1 - wt) * prior[has]
    var[has] = 1 / (1 / tau2 + 1 / s2[has])
    return dict(post=post, sd=np.sqrt(var), prior=prior, beta=beta, beta_se=np.sqrt(np.diag(Vb)), tau2=tau2,
                weight=np.where(has, tau2 / (tau2 + s2), 0.0), identified=has)


def pool(fifth, has, k=10) -> dict:
    """A fifth with fewer than k units in `has` is pooled with the next brighter fifth (legacy rule)."""
    groups, cur = {}, []
    for q in range(1, 6):
        cur.append(q)
        if int((has & np.isin(fifth, cur)).sum()) >= k or q == 5:
            for c in cur:
                groups[c] = q
            cur = []
    return groups


def design(group, dept):
    """Intercept + dummies of the groups (all but the first) + departments (all but the first)."""
    gs, deps = sorted(set(group)), sorted(set(dept))
    cols = [np.ones(len(group))] + [(group == g).astype(float) for g in gs[1:]] + \
           [(dept == d).astype(float) for d in deps[1:]]
    names = ['const'] + [f'G{g}' for g in gs[1:]] + [f'dept:{d}' for d in deps[1:]]
    return np.stack(cols, axis=1), names


def legacy_fifths(geo_ids):
    """The legacy fifths: quintiles of the VIIRS-like v3.1.1 panel's 2011 ntl_pw_mean, ties by order."""
    import pandas as pd
    p = (REPO / 'legacy' / 'ntl-popweighted-bolivia-adm3-viirs-like' / 'viirs-like-via-bolivia343-boundaries' /
         'ntl_popw_bolivia343_annual_panel_full.csv')
    v = pd.read_csv(p, usecols=['geo_id', 'year', 'ntl_pw_mean', 'dept'], dtype={'geo_id': str})
    q = v[v.year == 2011].set_index('geo_id').ntl_pw_mean.reindex(geo_ids)
    dept = v[v.year == 2011].set_index('geo_id').dept.reindex(geo_ids).to_numpy()
    return pd.qcut(q.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int).values, dept


def fifths(geo_ids):
    """The common fifths of 2.0 (datasets/_shared/units.csv) and departments, in `geo_ids` order."""
    import pandas as pd
    u = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str}).set_index('geo_id').reindex(geo_ids)
    return u.fifth.to_numpy().astype(int), u.dept.to_numpy()


# ------------------------------------------------------------------------------------------ records
def strict(o):
    if isinstance(o, dict):
        return {str(k): strict(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [strict(v) for v in o]
    if isinstance(o, (np.integer, np.bool_)):
        return o.item()
    if isinstance(o, (float, np.floating)):
        return None if not np.isfinite(o) else float(o)
    if isinstance(o, np.ndarray):
        return strict(o.tolist())
    return o


def record(name: str, results: dict) -> Path:
    """pipelines/reharmonize/results/<name>.json: results (compared by the replication kit) and meta."""
    import pandas, scipy, sklearn
    meta = dict(step=name, written_utc=_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                python=platform.python_version(), numpy=np.__version__, pandas=pandas.__version__,
                scipy=scipy.__version__, scikit_learn=sklearn.__version__, rasterio=rasterio.__version__)
    RESULTS.mkdir(parents=True, exist_ok=True)
    p = RESULTS / f'{name}.json'
    p.write_text(json.dumps(strict(dict(meta=meta, results=results)), indent=1, allow_nan=False) + '\n')
    return p


def load(name: str) -> dict:
    return json.loads((RESULTS / f'{name}.json').read_text())['results']
