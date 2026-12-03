"""Satellite imagery frames for the Explorer's imagery layer and the timelapse.

Input: the analysis-ready rasters in rasters/ at the repository root (rasters/fetch_rasters.py),
one Cloud-Optimized GeoTIFF per series and year, cropped to Bolivia's box on the source's own grid,
values in the source's units. All years of a series must share one grid.

Output, per series, under site/public/imagery/{viirslike,dmsplike}/:
  {year}.webp      full resolution, EPSG:3857, RGBA, transparent outside Bolivia and below the floor
  {year}_lo.webp   at most ~960 px wide, for the timelapse: each pixel keeps the BRIGHTEST value of
                   its block (k x k, k = ceil(width / 960)), so a single lit village survives the
                   reduction, and the browser hardly shrinks the frame again (shrinking averages a lone
                   light with its dark neighbours and dims it)
  manifest.json    years, corner coordinates for a MapLibre image source, stretch, legend ticks,
                   and the sha256 of each input file

Why EPSG:3857: MapLibre stretches an image source linearly in Web Mercator, so an EPSG:4326
image would sit ~12 km off in mid-frame. Values are coloured here, not in Earth Engine, so the
look can change without a new export.

The stretch is a log scale set for each ERA of each series, to show as much light as possible:
  floor = the faintest light the era records, so every lit pixel is drawn;
  top   = about the era's 95th percentile of lit pixels inside Bolivia: the brightest 5 % are white.
Levels are comparable within an era only (the source changes at the seam), so each era gets its own
scale; the legends follow the year shown. Pooled lit pixels inside Bolivia:
  VIIRS-like 1992-2011 (reconstructed): min 0.05, median 0.13, p95 6.0 nW  -> 0.05..6
  VIIRS-like 2012-2024 (VIIRS):         min 0.05, median 0.55, p95 15.9 nW -> 0.05..16
  DMSP-like 1992-2013 (DMSP):           min 1, median 3, p95 49 DN          -> 1..50
  DMSP-like 2014-2024 (VIIRS-derived):  min 1, median 2, p95 51 DN          -> 1..50
The script recomputes these and fails if a floor would hide lit pixels or a top drifts more than 25 %
from the era's 95th percentile. The low end of the ramp is a bright, nearly opaque orange, so the
faintest light reads clearly on the dark map.

Run:  cd site && uv run --project scripts scripts/imagery.py [--in DIR] [--out DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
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

# Per era: below floor -> transparent; log stretch floor..top; values above top clip to white.
SERIES = {
    "viirslike": {"dir": "viirs-like", "glob": "ntl_viirslike_bolivia_*.tif", "units": "nW/cm²/sr", "lit": 0.4,
                  "eras": [{"from": 1992, "to": 2011, "floor": 0.05, "top": 6.0, "ticks": [0.05, 0.2, 0.4, 1, 6]},
                           {"from": 2012, "to": 2024, "floor": 0.05, "top": 16.0, "ticks": [0.05, 0.4, 2, 6, 16]}]},
    "dmsplike": {"dir": "dmsp-like", "glob": "ntl_dmsplike_bolivia_*.tif", "units": "DN", "lit": None,
                 "eras": [{"from": 1992, "to": 2013, "floor": 1.0, "top": 50.0, "ticks": [1, 3, 10, 50]},
                          {"from": 2014, "to": 2024, "floor": 1.0, "top": 50.0, "ticks": [1, 3, 10, 50]}]},
}
# orange -> amber -> cream -> white: light on a night map; the faintest light is already a clear orange
STOPS = [(0.00, (178, 66, 16)), (0.25, (228, 112, 24)), (0.50, (250, 168, 44)), (0.75, (255, 222, 138)), (1.00, (255, 255, 245))]
LO_TARGET = 960
TOP_TOLERANCE = 0.25  # a top may differ this much from the era's 95th percentile


def fail(msg: str) -> None:
    sys.exit(f"imagery: FAIL {msg}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def colour(v: np.ndarray, floor: float, top: float, inside: np.ndarray) -> np.ndarray:
    """Raw values -> RGBA uint8. Log stretch floor..top; nearly opaque from the floor up."""
    out = np.zeros(v.shape + (4,), dtype=np.uint8)
    ok = inside & np.isfinite(v) & (v >= floor)
    t = np.zeros(v.shape, dtype=np.float64)
    t[ok] = np.clip(np.log(v[ok] / floor) / np.log(top / floor), 0, 1)
    xs = [s[0] for s in STOPS]
    for c in range(3):
        out[..., c] = np.where(ok, np.interp(t, xs, [s[1][c] for s in STOPS]), 0).astype(np.uint8)
    out[..., 3] = np.where(ok, np.clip(225 + 30 * np.minimum(t / 0.25, 1), 0, 255), 0).astype(np.uint8)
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


def era_of(cfg: dict, year: int) -> dict:
    for e in cfg["eras"]:
        if e["from"] <= year <= e["to"]:
            return e
    fail(f"{year}: in no era of the stretch")


def check_stretch(key: str, cfg: dict, files: list[Path], years: list[int]) -> dict:
    """Pooled lit pixels inside Bolivia per era (native grid): floor <= faintest light, top ~ p95."""
    import geopandas as gpd
    from rasterio.features import rasterize

    nation = gpd.read_file(BOUNDARIES).union_all()
    with rasterio.open(files[0]) as s:
        inside = rasterize([nation], out_shape=(s.height, s.width), transform=s.transform, fill=0, dtype="uint8").astype(bool)
    stats = {}
    for e in cfg["eras"]:
        vals = []
        for f, y in zip(files, years):
            if e["from"] <= y <= e["to"]:
                with rasterio.open(f) as s:
                    x = s.read(1)[inside].astype(np.float64)
                vals.append(x[x > 0])
        v = np.concatenate(vals)
        p95 = float(np.percentile(v, 95))
        if e["floor"] > v.min():
            fail(f"{key} {e['from']}-{e['to']}: floor {e['floor']} hides lit pixels (faintest {v.min():.4g})")
        if abs(e["top"] / p95 - 1) > TOP_TOLERANCE:
            fail(f"{key} {e['from']}-{e['to']}: top {e['top']} is far from the 95th percentile {p95:.3g}")
        stats[(e["from"], e["to"])] = {"p95": round(p95, 3), "clipped_share": round(float((v > e["top"]).mean()), 4)}
        print(f"imagery: {key} {e['from']}-{e['to']}: lit pixels min {v.min():.3g}, median {np.median(v):.3g}, "
              f"p95 {p95:.3g}; stretch {e['floor']}..{e['top']}, {stats[(e['from'], e['to'])]['clipped_share']:.1%} white")
    return stats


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
    stats = check_stretch(key, cfg, files, years)
    inside = nation_mask((dh, dw), dst_transform)
    k = max(1, math.ceil(dw / LO_TARGET))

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
        e = era_of(cfg, y)
        full = out / f"{y}.webp"
        Image.fromarray(colour(dst, e["floor"], e["top"], inside), "RGBA").save(full, "WEBP", quality=82, method=6)
        lo_v = block_max(dst, k)
        lo = out / f"{y}_lo.webp"
        Image.fromarray(colour(lo_v, e["floor"], e["top"], ~np.isnan(lo_v)), "RGBA").save(lo, "WEBP", quality=80, method=6)
        sizes[y] = (full.stat().st_size, lo.stat().st_size)
        lit = np.isfinite(dst) & (dst >= e["floor"])
        print(f"imagery: {key} {y}: {dw}x{dh} px (lo {lo_v.shape[1]}x{lo_v.shape[0]}), "
              f"{lit.sum() / inside.sum() * 100:.2f}% of Bolivia drawn, {sizes[y][0] / 1e3:.0f} KB / lo {sizes[y][1] / 1e3:.0f} KB")

    # corners for a MapLibre image source: top-left, top-right, bottom-right, bottom-left (lon, lat)
    w3857, s3857 = dst_transform * (0, dh)
    e3857, n3857 = dst_transform * (dw, 0)
    lw, ls, le, ln = transform_bounds("EPSG:3857", "EPSG:4326", w3857, s3857, e3857, n3857)
    manifest = {
        "series": key, "years": years, "width": dw, "height": dh, "crs": "EPSG:3857",
        "coordinates": [[lw, ln], [le, ln], [le, ls], [lw, ls]],
        "stretch": {"kind": "log", "units": cfg["units"], "lit": cfg["lit"],
                    "stops": [[s[0], "#%02x%02x%02x" % s[1]] for s in STOPS],
                    "eras": [{**e, **stats[(e["from"], e["to"])]} for e in cfg["eras"]]},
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
