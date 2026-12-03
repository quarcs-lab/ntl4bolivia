"""Satellite imagery frames for the Explorer's imagery layer and the timelapse.

Input: the analysis-ready rasters in rasters/ at the repository root (rasters/fetch_rasters.py),
one Cloud-Optimized GeoTIFF per series and year, cropped to Bolivia's box on the source's own grid,
values in the source's units. All years of a series must share one grid.

Output, per series, under site/public/imagery/{viirslike,dmsplike}/:
  {year}.webp      full resolution, EPSG:3857, RGBA, transparent outside Bolivia and below the floor
  {year}_lo.webp   ~960 px wide, for the timelapse: each pixel keeps the BRIGHTEST value of its block
                   (k x k, k = width // 960), so a single lit village survives the reduction
  manifest.json    years, corner coordinates for a MapLibre image source, stretch, legend ticks,
                   and the sha256 of each input file

Why EPSG:3857: MapLibre stretches an image source linearly in Web Mercator, so an EPSG:4326
image would sit ~12 km off in mid-frame. Values are coloured here, not in Earth Engine, so the
look can change without a new export. The stretch is fixed per series across all years and
never shared between the two series (their units differ: nW/cm²/sr vs DN).

The stretch is set from the pooled distribution of positive pixels inside Bolivia, 1992-2024: the
VIIRS-like floor 0.1 nW keeps three quarters of them (median 0.30, p99 43.6); the DMSP-like floor 1 DN
keeps all (median 2, p99 141). A brighter low end makes faint light read as dim orange.

Run:  cd site && uv run --project scripts scripts/imagery.py [--in DIR] [--out DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from rasterio.features import geometry_mask
from rasterio.warp import Resampling, calculate_default_transform, reproject, transform_bounds

SITE = Path(__file__).resolve().parents[1]
REPO = SITE.parent
BOUNDARIES = REPO / "ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_boundaries.geojson"

# floor -> transparent; log stretch floor..top; values above top clip to the brightest colour
SERIES = {
    "viirslike": {"dir": "viirs-like", "glob": "ntl_viirslike_bolivia_*.tif", "floor": 0.1, "top": 50.0,
                  "units": "nW/cm²/sr", "ticks": [0.1, 0.4, 2, 10, 50], "lit": 0.4},
    "dmsplike": {"dir": "dmsp-like", "glob": "ntl_dmsplike_bolivia_*.tif", "floor": 1.0, "top": 150.0,
                 "units": "DN", "ticks": [1, 5, 20, 63, 150], "lit": None},
}
# ember -> orange -> amber -> cream -> white: light on a night map, faint light still visible
STOPS = [(0.00, (125, 46, 12)), (0.22, (196, 82, 16)), (0.50, (243, 152, 28)), (0.78, (255, 222, 132)), (1.00, (255, 255, 245))]
LO_TARGET = 960


def fail(msg: str) -> None:
    sys.exit(f"imagery: FAIL {msg}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def colour(v: np.ndarray, floor: float, top: float, inside: np.ndarray) -> np.ndarray:
    """Raw values -> RGBA uint8. Fixed log stretch; alpha rises over the first fifth of the ramp."""
    out = np.zeros(v.shape + (4,), dtype=np.uint8)
    ok = inside & np.isfinite(v) & (v >= floor)
    t = np.zeros(v.shape, dtype=np.float64)
    t[ok] = np.clip(np.log(v[ok] / floor) / np.log(top / floor), 0, 1)
    xs = [s[0] for s in STOPS]
    for c in range(3):
        out[..., c] = np.where(ok, np.interp(t, xs, [s[1][c] for s in STOPS]), 0).astype(np.uint8)
    out[..., 3] = np.where(ok, np.clip(150 + 105 * np.minimum(t / 0.25, 1), 0, 255), 0).astype(np.uint8)
    return out


def block_max(v: np.ndarray, k: int) -> np.ndarray:
    """Each k x k block -> its largest value (NaN-aware; a block with no value stays NaN)."""
    if k <= 1:
        return v
    h, w = (v.shape[0] // k) * k, (v.shape[1] // k) * k
    b = v[:h, :w].reshape(h // k, k, w // k, k)
    with np.errstate(all="ignore"):
        allnan = np.isnan(b).all(axis=(1, 3))
        m = np.nanmax(np.where(np.isnan(b), -np.inf, b), axis=(1, 3))
    m[allnan] = np.nan
    return m


def nation_mask(shape, transform) -> np.ndarray:
    """True inside Bolivia (the union of the 343 units), on the EPSG:3857 output grid."""
    import geopandas as gpd

    g = gpd.read_file(BOUNDARIES)
    if len(g) != 343:
        fail(f"{BOUNDARIES.name}: {len(g)} units, expected 343")
    nation = g.to_crs(3857).union_all()
    return ~geometry_mask([nation], out_shape=shape, transform=transform, all_touched=True)


def process(key: str, cfg: dict, src_dir: Path, out_root: Path) -> None:
    files = sorted((src_dir / cfg["dir"]).glob(cfg["glob"]))
    if not files:
        print(f"imagery: {key}: no {cfg['glob']} in {src_dir / cfg['dir']}; skipped (run rasters/fetch_rasters.py)")
        return
    years = [int(re.search(r"(\d{4})\.tif$", f.name).group(1)) for f in files]
    with rasterio.open(files[0]) as s0:
        src_transform, src_crs, w, h = s0.transform, s0.crs, s0.width, s0.height

    left, bottom = src_transform * (0, h)
    right, top_ = src_transform * (w, 0)
    dst_transform, dw, dh = calculate_default_transform(src_crs, "EPSG:3857", w, h, left, bottom, right, top_)
    inside = nation_mask((dh, dw), dst_transform)
    k = max(1, dw // LO_TARGET)

    out = out_root / key
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.webp"):  # frames of years no longer in the input
        if int(old.stem.split("_")[0]) not in years:
            old.unlink()
    sizes = {}
    for f, y in zip(files, years):
        with rasterio.open(f) as src:
            if (src.transform, src.crs, src.width, src.height) != (src_transform, src_crs, w, h):
                fail(f"{f.name}: grid differs from {files[0].name}; all years must share one grid")
            raw = src.read(1).astype(np.float64)
            if src.nodata is not None:
                raw[raw == src.nodata] = np.nan
        dst = np.full((dh, dw), np.nan, dtype=np.float64)
        reproject(raw, dst, src_transform=src_transform, src_crs=src_crs, dst_transform=dst_transform,
                  dst_crs="EPSG:3857", resampling=Resampling.nearest, src_nodata=np.nan, dst_nodata=np.nan)
        dst[~inside] = np.nan
        full = out / f"{y}.webp"
        Image.fromarray(colour(dst, cfg["floor"], cfg["top"], inside), "RGBA").save(full, "WEBP", quality=82, method=6)
        lo_v = block_max(dst, k)
        lo = out / f"{y}_lo.webp"
        Image.fromarray(colour(lo_v, cfg["floor"], cfg["top"], ~np.isnan(lo_v)), "RGBA").save(lo, "WEBP", quality=80, method=6)
        sizes[y] = (full.stat().st_size, lo.stat().st_size)
        lit = np.isfinite(dst) & (dst >= cfg["floor"])
        print(f"imagery: {key} {y}: {dw}x{dh} px (lo {lo_v.shape[1]}x{lo_v.shape[0]}), "
              f"{lit.sum() / inside.sum() * 100:.2f}% of Bolivia drawn, {sizes[y][0] / 1e3:.0f} KB / lo {sizes[y][1] / 1e3:.0f} KB")

    # corners for a MapLibre image source: top-left, top-right, bottom-right, bottom-left (lon, lat)
    w3857, s3857 = dst_transform * (0, dh)
    e3857, n3857 = dst_transform * (dw, 0)
    lw, ls, le, ln = transform_bounds("EPSG:3857", "EPSG:4326", w3857, s3857, e3857, n3857)
    manifest = {
        "series": key, "years": years, "width": dw, "height": dh, "crs": "EPSG:3857",
        "coordinates": [[lw, ln], [le, ln], [le, ls], [lw, ls]],
        "stretch": {"kind": "log", "floor": cfg["floor"], "top": cfg["top"], "units": cfg["units"],
                    "ticks": cfg["ticks"], "lit": cfg["lit"], "stops": [[s[0], "#%02x%02x%02x" % s[1]] for s in STOPS]},
        "lo": {"pool": "max", "k": k},
        "files": {str(y): {"full": f"{y}.webp", "lo": f"{y}_lo.webp", "bytes": sizes[y][0], "bytes_lo": sizes[y][1]} for y in years},
        "inputs": {f"rasters/{cfg['dir']}/{f.name}": sha256(f) for f in files},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"imagery: {key}: manifest.json written ({len(years)} years)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--in", dest="src", type=Path, default=REPO / "rasters")
    ap.add_argument("--out", type=Path, default=SITE / "public/imagery")
    a = ap.parse_args()
    if not a.src.is_dir():
        fail(f"{a.src} does not exist: run rasters/fetch_rasters.py first")
    for key, cfg in SERIES.items():
        process(key, cfg, a.src, a.out)


if __name__ == "__main__":
    main()
