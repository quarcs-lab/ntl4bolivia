"""Satellite imagery frames for the Explorer's imagery layer and the timelapse.

Input: the GeoTIFFs exported by scripts/ee/export_mockup_imagery.js (one multi-band file per
series, bands y1993 ... y2024, raw values on the asset's native grid), dropped into
site/.imagery-work/. Earth Engine may split a large export into tiles
(name-0000000000-0000000000.tif ...): the tiles are merged here.

Output, per series, under site/public/imagery/{viirslike,dmsplike}/:
  {year}.webp      full resolution, EPSG:3857, RGBA, transparent outside Bolivia and below the floor
  {year}_lo.webp   1,024 px wide, for the timelapse preload
  manifest.json    years, corner coordinates for a MapLibre image source, stretch, legend ticks,
                   and the sha256 of each input file

Why EPSG:3857: MapLibre stretches an image source linearly in Web Mercator, so an EPSG:4326
image would sit ~12 km off in mid-frame. Values are coloured here, not in Earth Engine, so the
look can change without a new export. The stretch is fixed per series across all years and
never shared between the two series (their units differ: nW/cm²/sr vs DN).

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
from rasterio.merge import merge
from rasterio.warp import Resampling, calculate_default_transform, reproject, transform_bounds

SITE = Path(__file__).resolve().parents[1]
REPO = SITE.parent
BOUNDARIES = REPO / "ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_boundaries.geojson"

# floor -> transparent; log stretch floor..top; values above top clip to the brightest colour
SERIES = {
    "viirslike": {"pattern": "ntl4bolivia_viirslike_mockup", "years": [1993, 2001, 2011, 2013, 2024], "floor": 0.25, "top": 100.0, "units": "nW/cm²/sr",
                  "ticks": [0.25, 1, 5, 25, 100]},
    "dmsplike": {"pattern": "ntl4bolivia_dmsplike_mockup", "years": [1993, 2001, 2013, 2014, 2024], "floor": 1.0, "top": 300.0, "units": "DN",
                 "ticks": [1, 5, 20, 63, 300]},
}
# umber -> amber -> cream -> white: light on a night map
STOPS = [(0.00, (58, 30, 12)), (0.30, (150, 78, 18)), (0.60, (236, 160, 4)), (0.85, (250, 230, 170)), (1.00, (255, 255, 255))]
LO_WIDTH = 1024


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
    out[..., 3] = np.where(ok, np.clip(70 + 185 * np.minimum(t / 0.2, 1), 0, 255), 0).astype(np.uint8)
    return out


def nation_mask(shape, transform) -> np.ndarray:
    """True inside Bolivia (the union of the 343 units), on the EPSG:3857 output grid."""
    import geopandas as gpd

    g = gpd.read_file(BOUNDARIES)
    if len(g) != 343:
        fail(f"{BOUNDARIES.name}: {len(g)} units, expected 343")
    nation = g.to_crs(3857).union_all()
    return ~geometry_mask([nation], out_shape=shape, transform=transform, all_touched=True)


def process(key: str, cfg: dict, src_dir: Path, out_root: Path) -> None:
    tiles = sorted(src_dir.glob(f"{cfg['pattern']}*.tif"))
    if not tiles:
        print(f"imagery: {key}: no input matching {cfg['pattern']}*.tif in {src_dir}; skipped")
        return
    srcs = [rasterio.open(t) for t in tiles]
    names = srcs[0].descriptions
    if all(re.fullmatch(r"y\d{4}", n or "") for n in names):
        years = [int(n[1:]) for n in names]
    elif len(names) == len(cfg["years"]):
        # some GeoTIFF exports drop band names: fall back to the years the export script requests (same order)
        years = cfg["years"]
        print(f"imagery: {key}: no band names in {tiles[0].name}; using the export script's years {years}")
    else:
        fail(f"{tiles[0].name}: {len(names)} bands named {names}; expected y1993 ... or {len(cfg['years'])} bands")
    if len(srcs) > 1:
        data, src_transform = merge(srcs)
    else:
        data, src_transform = srcs[0].read(), srcs[0].transform
    src_crs, nodata = srcs[0].crs, srcs[0].nodata
    for s in srcs:
        s.close()
    data = data.astype(np.float64)
    if nodata is not None:
        data[data == nodata] = np.nan

    h, w = data.shape[1:]
    left, bottom = src_transform * (0, h)
    right, top_ = src_transform * (w, 0)
    dst_transform, dw, dh = calculate_default_transform(src_crs, "EPSG:3857", w, h, left, bottom, right, top_)
    inside = nation_mask((dh, dw), dst_transform)

    out = out_root / key
    out.mkdir(parents=True, exist_ok=True)
    sizes = {}
    for b, y in enumerate(years):
        dst = np.full((dh, dw), np.nan, dtype=np.float64)
        reproject(data[b], dst, src_transform=src_transform, src_crs=src_crs, dst_transform=dst_transform,
                  dst_crs="EPSG:3857", resampling=Resampling.nearest, src_nodata=np.nan, dst_nodata=np.nan)
        rgba = Image.fromarray(colour(dst, cfg["floor"], cfg["top"], inside), "RGBA")
        full = out / f"{y}.webp"
        rgba.save(full, "WEBP", quality=82, method=6)
        lo = out / f"{y}_lo.webp"
        lw_ = min(LO_WIDTH, dw)
        rgba.resize((lw_, round(dh * lw_ / dw)), Image.Resampling.LANCZOS).save(lo, "WEBP", quality=75, method=6)
        sizes[y] = (full.stat().st_size, lo.stat().st_size)
        lit = np.isfinite(dst) & inside & (dst >= cfg["floor"])
        print(f"imagery: {key} {y}: {dw}x{dh} px, {lit.mean() * 100:.1f}% of frame lit, "
              f"{sizes[y][0] / 1e3:.0f} KB / lo {sizes[y][1] / 1e3:.0f} KB")

    # corners for a MapLibre image source: top-left, top-right, bottom-right, bottom-left (lon, lat)
    w3857, s3857 = dst_transform * (0, dh)
    e3857, n3857 = dst_transform * (dw, 0)
    lw, ls, le, ln = transform_bounds("EPSG:3857", "EPSG:4326", w3857, s3857, e3857, n3857)
    manifest = {
        "series": key, "years": years, "width": dw, "height": dh, "crs": "EPSG:3857",
        "coordinates": [[lw, ln], [le, ln], [le, ls], [lw, ls]],
        "stretch": {"kind": "log", "floor": cfg["floor"], "top": cfg["top"], "units": cfg["units"],
                    "ticks": cfg["ticks"], "stops": [[s[0], "#%02x%02x%02x" % s[1]] for s in STOPS]},
        "files": {str(y): {"full": f"{y}.webp", "lo": f"{y}_lo.webp", "bytes": sizes[y][0], "bytes_lo": sizes[y][1]} for y in years},
        "inputs": {t.name: sha256(t) for t in tiles},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"imagery: {key}: manifest.json written ({len(years)} years)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--in", dest="src", type=Path, default=SITE / ".imagery-work")
    ap.add_argument("--out", type=Path, default=SITE / "public/imagery")
    a = ap.parse_args()
    if not a.src.is_dir():
        fail(f"{a.src} does not exist: put the Earth Engine GeoTIFFs there")
    for key, cfg in SERIES.items():
        process(key, cfg, a.src, a.out)


if __name__ == "__main__":
    main()
