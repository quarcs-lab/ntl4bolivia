"""Shared paths, constants and helpers for the reharmonization pipeline (v1.1).

Every step script (s0_... to s6_...) and the exploration scripts import this module. It defines where the inputs are, the
fixed constants of the method, and small numerical tools: raster I/O, a Gaussian-mixture blur
done in the Fourier domain, isotonic regression (pool-adjacent-violators), the sparse zonal
operator, the population-weighted operator on WorldPop's 3" cells (v1.1), and a recorder that writes each step's results to outputs/validation/<step>.json
together with the versions and input checksums needed to reproduce it.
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
PANEL_DIR = REPO / 'ntl-popweighted-bolivia-adm3-viirs-like' / 'viirs-like-via-bolivia343-boundaries'
PANEL_CSV = PANEL_DIR / 'ntl_popw_bolivia343_annual_panel_full.csv'
BOUNDARIES = PANEL_DIR / 'ntl_popw_bolivia343_annual_boundaries.geojson'
CENSUS = PANEL_DIR / 'bolivia343_census_benchmarks.csv'
ASSETS = PANEL_DIR / 'bolivia343_census_assets.csv'
WORLDPOP = ROOT / 'inputs' / 'worldpop' / 'bol_pop_2024_CN_100m_R2025A_v1.tif'   # v1.1
CHENG_MONTHLY = ROOT / 'inputs' / 'cheng_monthly'                               # v1.1, check CM

WORK = ROOT / 'work'                                       # intermediate files (git-ignored)
OUT = ROOT / 'outputs'                                     # the published products
VAL = OUT / 'validation'                                   # one JSON per step
FIG = OUT / 'figures'

# --------------------------------------------------------------------------------------------
# Constants of the method (each is discussed in METHODS.md and DECISIONS.md)
# --------------------------------------------------------------------------------------------
YEARS = list(range(1992, 2025))
RECON = list(range(1992, 2012))         # era 1: Cheng et al.'s reconstruction from DMSP-OLS
VIIRS = list(range(2012, 2025))         # era 2: VIIRS
PARTIAL = {1992, 2012}                  # April-December means
STEP_YEAR = 2017                        # the January 2017 step inside the VIIRS era
SEED = 20261202                         # the same seed as the v3.0 audit's seam-bridge tests
FLOOR = 0.05                            # nW/cm2/sr: the reconstruction's floor and VIIRS's to 2016
LIT = 0.4                               # nW/cm2/sr: the panel's lit threshold (D29)
SUB = 5                                 # 15" pixel split into 5 x 5 cells of 3" (~93 m)


def viirs_path(year: int) -> Path:
    return RASTERS / 'viirs-like' / f'ntl_viirslike_bolivia_{year}.tif'


def dmsp_path(year: int) -> Path:
    return RASTERS / 'dmsp-like' / f'ntl_dmsplike_bolivia_{year}.tif'


# --------------------------------------------------------------------------------------------
# Raster I/O
# --------------------------------------------------------------------------------------------
def read(path: Path) -> np.ndarray:
    """Band 1 as float64."""
    with rasterio.open(path) as s:
        return s.read(1).astype('float64')


def profile(path: Path | None = None) -> dict:
    """The profile of the VIIRS-like 15" grid (or of `path`)."""
    with rasterio.open(path or viirs_path(2013)) as s:
        return s.profile.copy()


def dmsp_on_viirs_grid(year: int) -> np.ndarray:
    """The DMSP-like 30" image resampled to the VIIRS-like 15" grid.

    The 30" grid is offset by half a 15" pixel from the 15" grid, so the grids do not nest.
    Each 15" pixel takes the area-weighted mean of the 30" pixels it overlaps (GDAL 'average'
    resampling on a 2x finer target), which keeps the DN mean and adds no new detail.
    """
    dst_prof = profile()
    out = np.zeros((dst_prof['height'], dst_prof['width']), dtype='float64')
    with rasterio.open(dmsp_path(year)) as s:
        rasterio.warp.reproject(
            source=s.read(1).astype('float64'), destination=out,
            src_transform=s.transform, src_crs=s.crs,
            dst_transform=dst_prof['transform'], dst_crs=dst_prof['crs'],
            resampling=Resampling.average)
    return out


def write_cog(path: Path, arr: np.ndarray, tags: dict) -> None:
    """Write a float32 Cloud-Optimized GeoTIFF on the 15" grid (DEFLATE, 512-px tiles)."""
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
    out[out < 1e-9] = 0.0          # sets FFT round-off and the Gaussian tails below 1e-9 to 0 (METHODS §5.2: this threshold defines "D~ = 0")
    return out


# --------------------------------------------------------------------------------------------
# Isotonic regression (non-decreasing), pool-adjacent-violators on weighted points
# --------------------------------------------------------------------------------------------
def pav(y: np.ndarray, w: np.ndarray) -> np.ndarray:
    y = np.asarray(y, float); w = np.asarray(w, float)
    vals, wts, cnt = [], [], []
    for yi, wi in zip(y, w):
        vals.append(yi); wts.append(wi); cnt.append(1)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            v = (vals[-2] * wts[-2] + vals[-1] * wts[-1]) / (wts[-2] + wts[-1])
            ww = wts[-2] + wts[-1]; c = cnt[-2] + cnt[-1]
            vals[-2:] = [v]; wts[-2:] = [ww]; cnt[-2:] = [c]
    return np.repeat(vals, cnt)


# --------------------------------------------------------------------------------------------
# Zonal operator: unit x pixel coverage weights on the 3" sub-grid (built by s1_weights.py)
# --------------------------------------------------------------------------------------------
class Zonal:
    """Sparse weights f[i, p] = share of 15" pixel p's 3" cells whose centres fall in unit i."""

    def __init__(self, path: Path | None = None):
        z = np.load(path or WORK / 'zonal_weights_15s.npz', allow_pickle=False)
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
        z = np.load(path or WORK / 'pw_weights_15s.npz', allow_pickle=False)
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
    import pandas, geopandas, matplotlib  # noqa: F401  (versions only)
    meta = dict(step=step, written_utc=_dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
                python=platform.python_version(), numpy=np.__version__, pandas=pandas.__version__,
                rasterio=rasterio.__version__, geopandas=geopandas.__version__,
                inputs={str(Path(p).relative_to(REPO)): sha256(Path(p)) for p in inputs})
    VAL.mkdir(parents=True, exist_ok=True)
    path = VAL / f'{step}.json'
    path.write_text(json.dumps(strict(dict(meta=meta, results=results)), indent=1, allow_nan=False) + '\n')
    return path


def load(step: str) -> dict:
    return json.loads((VAL / f'{step}.json').read_text())['results']


def panel():
    """The published VIIRS-like panel (v3.1.1), IDs as text."""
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


def design(fifth: np.ndarray, dept: np.ndarray) -> tuple[np.ndarray, list[str]]:
    """Intercept + brightness-fifth dummies (Q2..Q5) + department dummies (all but the first)."""
    deps = sorted(set(dept))
    cols = [np.ones(len(fifth))] + [(fifth == q).astype(float) for q in (2, 3, 4, 5)] + \
           [(dept == d).astype(float) for d in deps[1:]]
    names = ['const'] + [f'Q{q}' for q in (2, 3, 4, 5)] + [f'dept:{d}' for d in deps[1:]]
    return np.stack(cols, axis=1), names


def fifths(pan_df, geo_ids) -> np.ndarray:
    """Brightness fifths 1..5 of the unit's 2011 ntl_pw_mean (published panel), ties by order."""
    import pandas as pd
    q = pan_df[pan_df.year == 2011].set_index('geo_id').ntl_pw_mean.reindex(geo_ids)
    return pd.qcut(q.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int).values
