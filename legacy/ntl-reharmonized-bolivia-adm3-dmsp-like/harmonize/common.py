"""Shared paths, constants and helpers of the reharmonized DMSP-like pipeline (v1.0).

Every step script (s0_... to s6_...) and the exploration scripts import this module. It defines
where the inputs are, the fixed constants of the method, and small numerical tools: raster I/O on
the DMSP-like 30" grid, VIIRS averaged onto that grid, the emulator's features, a Gaussian blur in the
Fourier domain, the sparse zonal and population-weighted operators, empirical-Bayes shrinkage, and a recorder that
writes each step's results to outputs/validation/<step>.json with the versions and input checksums
needed to reproduce it. It mirrors ../ntl-reharmonized-bolivia-adm3-viirs-like/harmonize/common.py.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import rasterio
import rasterio.warp
from rasterio.enums import Resampling

# --------------------------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]                 # this pipeline's folder
REPO = ROOT.parent                                         # the ntl4bolivia repository
RASTERS = REPO / 'rasters'                                 # the 66 source GeoTIFFs (inputs)
PANEL_DIR = REPO / 'ntl-popweighted-bolivia-adm3-dmsp-like' / 'dmsp-like-via-bolivia343-boundaries'
PANEL_CSV = PANEL_DIR / 'ntl_popw_bolivia343_dmsplike_annual_panel_full.csv'
BOUNDARIES = PANEL_DIR / 'ntl_popw_bolivia343_annual_boundaries.geojson'
CENSUS = PANEL_DIR / 'bolivia343_census_benchmarks.csv'
ASSETS = PANEL_DIR / 'bolivia343_census_assets.csv'
VIIRS_PANEL_CSV = (REPO / 'ntl-popweighted-bolivia-adm3-viirs-like' / 'viirs-like-via-bolivia343-boundaries'
                   / 'ntl_popw_bolivia343_annual_panel_full.csv')
C0_JSON = REPO / 'ntl-reharmonized-bolivia-adm3-viirs-like' / 'outputs' / 'validation' / 's2_step2017.json'  # c0
WORLDPOP = (REPO / 'ntl-reharmonized-bolivia-adm3-viirs-like' / 'inputs' / 'worldpop'
            / 'bol_pop_2024_CN_100m_R2025A_v1.tif')

WORK = ROOT / 'work'                                       # intermediate files (git-ignored)
OUT = ROOT / 'outputs'                                     # the published products
VAL = OUT / 'validation'                                   # one JSON per step
FIG = OUT / 'figures'

# --------------------------------------------------------------------------------------------
# Constants of the method (each is discussed in METHODS.md and DECISIONS.md)
# --------------------------------------------------------------------------------------------
YEARS = list(range(1992, 2025))
DMSP = list(range(1992, 2014))          # era 1: DMSP-OLS (Li et al. 2020, blooming and top-coding corrected)
DERIVED = list(range(2014, 2025))       # era 2: VIIRS mapped to DMSP-like DN by Chiovelli et al.'s model
STEP_YEAR = 2017                        # the January 2017 step of the VIIRS input (vnl_phase)
SEED = 20261202                         # the seed of the published audits
SUB = 10                                # 30" pixel split into 10 x 10 cells of 3" (WorldPop's grid)
C0 = 0.08524880930781359               # the January 2017 offset, nW (asserted against C0_JSON by step 3)


def dmsp_path(year: int) -> Path:
    return RASTERS / 'dmsp-like' / f'ntl_dmsplike_bolivia_{year}.tif'


def viirs_path(year: int) -> Path:
    return RASTERS / 'viirs-like' / f'ntl_viirslike_bolivia_{year}.tif'


# --------------------------------------------------------------------------------------------
# Raster I/O
# --------------------------------------------------------------------------------------------
def read(path: Path) -> np.ndarray:
    """Band 1 as float64."""
    with rasterio.open(path) as s:
        return s.read(1).astype('float64')


def profile(path: Path | None = None) -> dict:
    """The profile of the DMSP-like 30" grid (or of `path`)."""
    with rasterio.open(path or dmsp_path(2013)) as s:
        return s.profile.copy()


def on_dmsp_grid(path: Path, offset: float = 0.0) -> np.ndarray:
    """A 15" VIIRS image averaged onto the DMSP-like 30" grid.

    The 15" grid is offset by half a 15" pixel from the 30" grid, so each 30" pixel overlaps 3 x 3
    15" pixels partially; GDAL's 'average' resampling takes their area-weighted mean (radiance
    stays a mean, nW/cm2/sr), adding no detail. With `offset`, max(V - offset, 0) is taken on the
    positive 15" pixels first (the January 2017 offset transfer).
    """
    dst = profile()
    out = np.zeros((dst['height'], dst['width']), dtype='float64')
    with rasterio.open(path) as s:
        src = s.read(1).astype('float64')
        if offset:
            src = np.where(src > 0, np.maximum(src - offset, 0.0), 0.0)
        rasterio.warp.reproject(source=src, destination=out,
                                src_transform=s.transform, src_crs=s.crs,
                                dst_transform=dst['transform'], dst_crs=dst['crs'], resampling=Resampling.average)
    return out


def write_cog(path: Path, arr: np.ndarray, tags: dict) -> None:
    """Write a float32 Cloud-Optimized GeoTIFF on the 30" grid (DEFLATE, 512-px tiles)."""
    p = profile()
    p.update(driver='GTiff', dtype='float32', count=1, compress='deflate', predictor=3,
             tiled=True, blockxsize=512, blockysize=512, nodata=None, BIGTIFF='IF_SAFER')
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(path, 'w', **p) as d:
        d.write(arr.astype('float32'), 1)
        d.update_tags(**{k: str(v) for k, v in tags.items()})


# --------------------------------------------------------------------------------------------
# Blur: a normalised mixture of Gaussians, applied in the Fourier domain
# --------------------------------------------------------------------------------------------
def features(v: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """The emulator's 13 features per pixel inside `mask` (PREREGISTRATION step 3), from a VIIRS image
    on the 30" grid: V, ln(V+0.05), ln of Gaussian blurs (1, 2, 4, 8 px) + 0.05, ln of k x k maxima
    (3, 7, 15) + 0.05, and the share of V > 0.4 in k x k windows (7, 15)."""
    from scipy.ndimage import maximum_filter, uniform_filter
    f = [v, np.log(v + 0.05)]
    for s in (1, 2, 4, 8):
        f.append(np.log(blur(v, [s], [1.0]) + 0.05))
    for k in (3, 7, 15):
        f.append(np.log(maximum_filter(v, size=k) + 0.05))
    for k in (7, 15):
        f.append(uniform_filter((v > 0.4).astype(float), size=k))
    m = mask.ravel()
    return np.stack([a.ravel()[m] for a in f], axis=1)


def blur(a: np.ndarray, sigmas: list[float], weights: list[float]) -> np.ndarray:
    """Convolve `a` with sum_k weights[k] * Gaussian(sigmas[k]) (sigmas in pixels).

    The kernel integrates to sum(weights) (1 for a normalised kernel), so blurring moves light
    without creating or destroying it. Zero padding of 4 x the largest sigma avoids wrap-around.
    A sigma of 0 is the identity.
    """
    if all(s == 0 for s in sigmas):
        return a * float(sum(weights))
    pad = int(np.ceil(4 * max(sigmas))) + 1
    h, w = a.shape
    H, W = h + 2 * pad, w + 2 * pad
    A = np.fft.rfft2(np.pad(a, pad), s=(H, W))
    fy = np.fft.fftfreq(H)[:, None]
    fx = np.fft.rfftfreq(W)[None, :]
    f2 = fy ** 2 + fx ** 2
    T = sum(wk * np.exp(-2 * np.pi ** 2 * sk ** 2 * f2) for sk, wk in zip(sigmas, weights))
    out = np.fft.irfft2(A * T, s=(H, W))[pad:pad + h, pad:pad + w]
    out[out < 1e-9] = 0.0          # FFT round-off; a blur of non-negative light is non-negative
    return out


# --------------------------------------------------------------------------------------------
# Zonal operator: unit x pixel coverage weights on the 3" sub-grid (built by step 1)
# --------------------------------------------------------------------------------------------
class Zonal:
    """Sparse weights f[i, p] = share of 30" pixel p's 3" cells whose centres fall in unit i."""

    def __init__(self, path: Path | None = None):
        z = np.load(path or WORK / 'zonal_weights_30s.npz', allow_pickle=False)
        self.uid, self.pix, self.frac = z['uid'], z['pix'], z['frac'].astype('float64')
        self.geo_id = z['geo_id'].astype(str)
        self.n = len(self.geo_id)
        self.mask = np.zeros(int(z['npix']), bool); self.mask[self.pix] = True   # Bolivia

    def sum(self, a: np.ndarray) -> np.ndarray:
        """Coverage-weighted sum of `a` over each unit (order: self.geo_id)."""
        return np.bincount(self.uid, weights=self.frac * a.ravel()[self.pix], minlength=self.n)

    def count(self, cond: np.ndarray) -> np.ndarray:
        """Coverage-weighted count (pixel-equivalents) of pixels where `cond` is true."""
        return np.bincount(self.uid, weights=self.frac * cond.ravel()[self.pix], minlength=self.n)


# --------------------------------------------------------------------------------------------
# Population-weighted operator on WorldPop's 3" cells (built by step 1)
# --------------------------------------------------------------------------------------------
def build_pw(light_prof: dict, units, path: Path, strip: int = 1000) -> None:
    """Population weights: each populated WorldPop cell goes to the unit containing its centre and
    reads the light pixel containing its centre. Saves (unit, pixel) -> population, and each unit's
    population. Cells with no data or no population carry no weight."""
    from affine import Affine
    from rasterio.features import rasterize
    from rasterio.windows import Window
    Tl, Wl, Hl = light_prof['transform'], light_prof['width'], light_prof['height']
    n = len(units)
    keys, wts = [], []
    with rasterio.open(WORLDPOP) as s:
        Tw, W, H, nod = s.transform, s.width, s.height, s.nodata
        xc = Tw.c + (np.arange(W) + 0.5) * Tw.a
        col = np.floor((xc - Tl.c) / Tl.a).astype('int64')
        for r0 in range(0, H, strip):
            r1 = min(H, r0 + strip)
            pop = s.read(1, window=Window(0, r0, W, r1 - r0)).astype('float64')
            pop[(pop == nod) | ~np.isfinite(pop) | (pop < 0)] = 0.0
            lab = rasterize(((g, i + 1) for i, g in enumerate(units.geometry)), out_shape=(r1 - r0, W),
                            transform=Tw * Affine.translation(0, r0), fill=0, dtype='uint16', all_touched=False)
            yc = Tw.f + (np.arange(r0, r1) + 0.5) * Tw.e
            row = np.floor((yc - Tl.f) / Tl.e).astype('int64')
            m = (pop > 0) & (lab > 0)
            rr, cc = np.nonzero(m)
            lr, lc = row[rr], col[cc]
            if ((lr < 0) | (lr >= Hl) | (lc < 0) | (lc >= Wl)).any():
                raise ValueError('a populated cell falls outside the light grid')
            keys.append((lab[m].astype('int64') - 1) * (Hl * Wl) + lr * Wl + lc)
            wts.append(pop[m])
    k = np.concatenate(keys); w = np.concatenate(wts)
    uk, inv = np.unique(k, return_inverse=True)
    wsum = np.bincount(inv, weights=w)
    uid, pix = (uk // (Hl * Wl)).astype('int16'), (uk % (Hl * Wl)).astype('int32')
    np.savez_compressed(path, uid=uid, pix=pix, w=wsum, pop=np.bincount(uid, weights=wsum, minlength=n),
                        npix=np.int64(Hl * Wl), geo_id=units.geo_id.to_numpy().astype('U'))


class PW:
    """Population-weighted mean of a light image per unit: sum_q w_q x[p(q)] / sum_q w_q."""

    def __init__(self, path: Path | None = None):
        z = np.load(path or WORK / 'pw_weights_30s.npz', allow_pickle=False)
        self.uid, self.pix, self.w, self.pop = z['uid'], z['pix'], z['w'], z['pop']
        self.geo_id = z['geo_id'].astype(str)
        self.n = len(self.geo_id)

    def mean(self, a: np.ndarray) -> np.ndarray:
        x = np.maximum(a.ravel()[self.pix], 0)
        num = np.bincount(self.uid, weights=self.w * x, minlength=self.n)
        return np.divide(num, self.pop, out=np.full(self.n, np.nan), where=self.pop > 0)


# --------------------------------------------------------------------------------------------
# Records
# --------------------------------------------------------------------------------------------
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def strict(o):
    """JSON-safe: numpy scalars to Python, NaN to null."""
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


def record(step: str, results: dict, inputs: list[Path] = ()) -> Path:
    """Write outputs/validation/<step>.json: results plus provenance."""
    import pandas, geopandas, matplotlib, scipy, sklearn  # noqa: F401  (versions only)
    meta = dict(step=step, written_utc=_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                python=platform.python_version(), numpy=np.__version__, pandas=pandas.__version__,
                rasterio=rasterio.__version__, geopandas=geopandas.__version__, scipy=scipy.__version__,
                scikit_learn=sklearn.__version__,
                inputs={str(Path(p).relative_to(REPO)): sha256(Path(p)) for p in inputs})
    VAL.mkdir(parents=True, exist_ok=True)
    path = VAL / f'{step}.json'
    path.write_text(json.dumps(strict(dict(meta=meta, results=results)), indent=1, allow_nan=False) + '\n')
    return path


def load(step: str) -> dict:
    return json.loads((VAL / f'{step}.json').read_text())['results']


def panel():
    """The published DMSP-like panel (v1.0), IDs as text."""
    import pandas as pd
    return pd.read_csv(PANEL_CSV, float_precision='round_trip', dtype={'geo_id': str, 'ine_mun_id': str})


# --------------------------------------------------------------------------------------------
# Hierarchical (empirical-Bayes) shrinkage of per-unit link factors
# --------------------------------------------------------------------------------------------
def shrink(y: np.ndarray, s2: np.ndarray, X: np.ndarray, iters: int = 200) -> dict:
    """Normal-normal shrinkage of unit estimates y[i] (NaN = not identified) toward X[i] beta.

    Model: y[i] = X[i] beta + u[i] + e[i], u ~ N(0, tau2), e ~ N(0, s2[i]) with s2 known.
    beta by weighted least squares with weights 1 / (tau2 + s2); tau2 by the method of moments,
    mean(r^2 - s2) over identified units, floored at 1e-4; iterated to convergence.
    Posterior for identified units: mean w y + (1 - w) X beta, w = tau2 / (tau2 + s2),
    variance 1 / (1 / tau2 + 1 / s2). Units without y take the prior: mean X beta, variance
    tau2 + X Var(beta) X'.
    """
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


def pool(fifth: np.ndarray, has: np.ndarray, k: int = 10) -> dict:
    """Pooling rule (PREREGISTRATION, common definitions): a fifth with fewer than k units in `has`
    is pooled with the next brighter fifth, repeatedly. Returns {fifth: group}, where a group is
    named by its brightest member (Q1 with too few units -> group 2)."""
    groups, cur = {}, []
    for q in range(1, 6):
        cur.append(q)
        if int((has & np.isin(fifth, cur)).sum()) >= k or q == 5:
            for c in cur:
                groups[c] = q
            cur = []
    return groups


def design(group: np.ndarray, dept: np.ndarray) -> tuple[np.ndarray, list[str]]:
    """Intercept + dummies of the pooled fifth groups (all but the dimmest) + department dummies
    (all but the first)."""
    gs, deps = sorted(set(group)), sorted(set(dept))
    cols = [np.ones(len(group))] + [(group == g).astype(float) for g in gs[1:]] + \
           [(dept == d).astype(float) for d in deps[1:]]
    names = ['const'] + [f'G{g}' for g in gs[1:]] + [f'dept:{d}' for d in deps[1:]]
    return np.stack(cols, axis=1), names


def fifths(geo_ids) -> np.ndarray:
    """Brightness fifths 1..5: the VIIRS-like panel's 2011 ntl_pw_mean, ties by order.

    The same grouping as the reharmonized VIIRS-like product (and the VIIRS-like claims SEAM-02/04),
    so the two products are tested alike. It sees dim light, unlike DMSP (many units read 0), and
    it is measured two years before this series' 2013 -> 2014 switch.
    """
    import pandas as pd
    v = pd.read_csv(VIIRS_PANEL_CSV, usecols=['geo_id', 'year', 'ntl_pw_mean'], dtype={'geo_id': str})
    q = v[v.year == 2011].set_index('geo_id').ntl_pw_mean.reindex(geo_ids)
    return pd.qcut(q.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int).values
