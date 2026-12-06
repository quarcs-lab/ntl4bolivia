# /// script
# requires-python = ">=3.10"
# dependencies = ["earthengine-api>=1.0", "rasterio>=1.3", "numpy>=1.26"]
# ///
"""Fetch the night-light rasters of Bolivia from Earth Engine: the annual images, 1992-2024, of both series,
and (--monthly) the monthly VIIRS-like images, April 1992 - December 2024.

Reads the two annual image collections the panels are built from, cropped to the bounding box of
Bolivia's 343 units, on each asset's OWN grid (its CRS and affine transform; never a metre scale,
which would resample onto a different lattice: pipeline README §2.4). Pixels come back through
ee.data.computePixels: no export task is queued and nothing is written to Google Drive.

Output, in this folder (committed; the website publishes them under /data/{series}/rasters/):
  viirs-like/ntl_viirslike_bolivia_{year}.tif   float32, radiance in nW/cm2/sr, exactly the asset's values
  dmsp-like/ntl_dmsplike_bolivia_{year}.tif     uint16, digital numbers (DN), exactly the asset's values
  SHA256SUMS, fetch_log.json                    checksums; the image asset behind every file
Each file is a Cloud-Optimized GeoTIFF (deflate, 512 px tiles, no overviews: at ~3,000 px a side they
would nearly double the size), EPSG:4326, one band named
y{year}. Neither collection has a masked pixel inside the box in any year (checked here on every run),
so every pixel is an observation and the files carry no nodata value.

--monthly (2.1): the monthly VIIRS-like collection (projects/ee-carlosmendez777/assets/viirs_like_monthly; one
image per month, properties year and month) on the same grid and box as the annual VIIRS-like:
  viirs-like-monthly/ntl_viirslike_monthly_bolivia_{YYYY-MM}.tif   float32, radiance, band m{YYYY}_{MM}
  viirs-like-monthly/SHA256SUMS, viirs-like-monthly/fetch_log.json
Their own folder and YYYY-MM names keep them apart from the annual files (rasters/SHA256SUMS lists the annual
files only). Every month's window must equal the annual one (pipelines/lib/grid.py VIIRS15).

Needs an Earth Engine login on this machine (earthengine authenticate) with read access to the
assets of projects/ee-carlosmendez777. Existing files are kept unless --force: rerun after a failure.

Run:  uv run rasters/fetch_rasters.py [--series viirs-like] [--years 2013 2024] [--force]
      uv run rasters/fetch_rasters.py --monthly [--years 2012 2013] [--force]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import ee
import numpy as np
import rasterio
import rasterio.shutil
from rasterio.io import MemoryFile

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BOUNDARIES = REPO / "datasets/_shared/boundaries/bolivia343.geojson"
BOX_15S = {"width": 2927, "height": 3178, "translateX": -180.00208333335 + 26485 * 0.0041666667,
           "translateY": 75.00208333335 - 20321 * 0.0041666667}       # pipelines/lib/grid.py VIIRS15
PROJECT = "ee-carlosmendez777"
YEARS = list(range(1992, 2025))
SERIES = {
    "viirs-like": {
        "asset": f"projects/{PROJECT}/assets/viirs_like_annual", "file": "ntl_viirslike_bolivia_{year}.tif",
        "dtype": "float32", "encode": lambda img: img.toFloat(), "units": "nW/cm2/sr (radiance)",
        "source": "Cheng et al. (2026), ESSD 18, 3449-3479, doi:10.5194/essd-18-3449-2026; data doi:10.25442/hku.31321315.v2 (CC BY 4.0), annual composites",
        "lit": "the panel counts a pixel as lit above 0.4 nW/cm2/sr"},
    "dmsp-like": {
        "asset": f"projects/{PROJECT}/assets/dmsp_like_econ", "file": "ntl_dmsplike_bolivia_{year}.tif",
        "dtype": "uint16", "encode": lambda img: img.toUint16(), "units": "DN (digital number, DMSP scale; above 63 modelled)",
        "source": "Chiovelli, Michalopoulos, Papaioannou and Regan (2026), The Economic Journal, doi:10.1093/ej/ueaf134; data doi:10.5281/zenodo.20558766 (CC BY 4.0), bloomtopcode_fix",
        "lit": "the panel counts a pixel as lit above DN 0 (strict: above DN 9)"},
}
MONTHLY = {
    "asset": f"projects/{PROJECT}/assets/viirs_like_monthly", "file": "ntl_viirslike_monthly_bolivia_{period}.tif",
    "dtype": "float32", "encode": lambda img: img.toFloat(), "units": "nW/cm2/sr (radiance)",
    "source": "Cheng et al. (2026), ESSD 18, 3449-3479, doi:10.5194/essd-18-3449-2026; data doi:10.25442/hku.31321315.v2 (CC BY 4.0), monthly images",
    "lit": "the panel counts a pixel as lit above 0.4 nW/cm2/sr"}
MKEY = "viirs-like-monthly"


def fail(msg: str) -> None:
    sys.exit(f"fetch_rasters: FAIL {msg}")


def bolivia_bounds() -> tuple[float, float, float, float]:
    """West, south, east, north of the 343 units, from the pipeline's own boundary file."""
    xs, ys = [], []

    def walk(c):
        if isinstance(c[0], (int, float)):
            xs.append(c[0]); ys.append(c[1])
        else:
            for x in c:
                walk(x)
    feats = json.loads(BOUNDARIES.read_text())["features"]
    if len(feats) != 343:
        fail(f"{BOUNDARIES.name}: {len(feats)} units, expected 343")
    for f in feats:
        walk(f["geometry"]["coordinates"])
    return min(xs), min(ys), max(xs), max(ys)


def native_window(proj: dict, box) -> dict:
    """The asset's own lattice, cut to the box: whole native pixels, extended outwards, no resampling."""
    if proj["crs"] != "EPSG:4326":
        fail(f"expected an EPSG:4326 asset grid, got {proj['crs']}")
    W, S, E, N = box
    sx, _, tx, _, sy, ty = proj["transform"]
    c0, c1 = math.floor((W - tx) / sx), math.ceil((E - tx) / sx)
    r0, r1 = math.floor((N - ty) / sy), math.ceil((S - ty) / sy)
    return {"dimensions": {"width": c1 - c0, "height": r1 - r0},
            "affineTransform": {"scaleX": sx, "shearX": 0, "translateX": tx + c0 * sx,
                                "shearY": 0, "scaleY": sy, "translateY": ty + r0 * sy},
            "crsCode": "EPSG:4326"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def fetch_one(key: str, cfg: dict, year, image_id: str, grid: dict) -> dict:
    """One image; `year` is a year (annual) or a period 'YYYY-MM' (monthly)."""
    monthly = isinstance(year, str)
    dst = HERE / key / (cfg["file"].format(period=year) if monthly else cfg["file"].format(year=year))
    img = cfg["encode"](ee.Image(image_id).select("b1"))
    for attempt in range(4):
        try:
            raw = ee.data.computePixels({"expression": img, "fileFormat": "GEO_TIFF", "grid": grid})
            break
        except Exception as e:  # transient quota or network errors: back off and retry
            if attempt == 3:
                raise
            time.sleep(5 * 2 ** attempt)
            print(f"  {key} {year}: retry {attempt + 1} after {type(e).__name__}: {str(e)[:120]}")
    with MemoryFile(raw) as mem, mem.open() as src:
        a = grid["affineTransform"]
        want = (a["scaleX"], 0, a["translateX"], 0, a["scaleY"], a["translateY"])
        got = tuple(src.transform)[:6]
        if src.crs.to_epsg() != 4326 or any(abs(g - w) > 1e-9 for g, w in zip(got, want)):
            fail(f"{key} {year}: Earth Engine returned grid {src.crs} {got}, asked for {want}")
        if (src.width, src.height) != (grid["dimensions"]["width"], grid["dimensions"]["height"]):
            fail(f"{key} {year}: size {src.width}x{src.height}, asked for {grid['dimensions']}")
        band = src.read(1)
        profile = src.profile
    if str(band.dtype) != cfg["dtype"]:
        fail(f"{key} {year}: dtype {band.dtype}, expected {cfg['dtype']}")
    if not np.isfinite(band).all() or band.min() < 0:
        fail(f"{key} {year}: non-finite or negative values")
    profile.update(driver="GTiff", count=1, nodata=None, compress=None, tiled=False)
    profile.pop("blockxsize", None); profile.pop("blockysize", None)
    with MemoryFile() as tmp:
        with tmp.open(**profile) as w:
            w.write(band, 1)
            w.set_band_description(1, f"m{year.replace('-', '_')}" if monthly else f"y{year}")
            extra = {"period": year, "month": year[5:]} if monthly else {}
            w.update_tags(series=key, year=str(year)[:4], **extra, units=cfg["units"], source=cfg["source"],
                          earth_engine_image=image_id, lit=cfg["lit"],
                          note="Cropped to the bounding box of Bolivia's 343 units on the source's own grid; values unchanged.",
                          project="NTL4Bolivia, https://quarcs-lab.github.io/ntl4bolivia/ (CC BY 4.0; cite the source above)")
        with tmp.open() as r:
            part = dst.with_name(dst.stem + ".part.tif")
            rasterio.shutil.copy(r, part, driver="COG", COMPRESS="DEFLATE", PREDICTOR="YES", LEVEL="9",
                                 BLOCKSIZE="512", OVERVIEWS="NONE")
    part.replace(dst)
    lit_at = 0 if key == "dmsp-like" else 0.4
    return {"period" if monthly else "year": year, "file": f"{key}/{dst.name}", "earth_engine_image": image_id, "sha256": sha256(dst),
            "bytes": dst.stat().st_size, "max": float(band.max()),
            "pct_box_lit": round(float((band > lit_at).mean() * 100), 3)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--series", nargs="*", default=list(SERIES), choices=list(SERIES))
    ap.add_argument("--years", nargs="*", type=int, default=YEARS)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--force", action="store_true", help="fetch again even if the file exists")
    ap.add_argument("--monthly", action="store_true", help="the monthly VIIRS-like images (2.1)")
    a = ap.parse_args()
    box = bolivia_bounds()
    print("Bolivia's 343 units span W {:.4f} S {:.4f} E {:.4f} N {:.4f}".format(*box))
    ee.Initialize(project=PROJECT)
    if a.monthly:
        return main_monthly(a, box)
    log_path = HERE / "fetch_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {}
    region = ee.Geometry.Rectangle(list(box), None, False)
    for key in a.series:
        cfg = SERIES[key]
        (HERE / key).mkdir(exist_ok=True)
        col = ee.ImageCollection(cfg["asset"]).select("b1")
        proj = col.first().projection()
        grid = native_window(proj.getInfo(), box)
        d = grid["dimensions"]
        print(f"{key}: native grid {grid['affineTransform']['scaleX']:.10f} deg, window {d['width']} x {d['height']} px")
        # exactly one composite per year, and no masked pixel inside the box (else 0 would be a guess)
        index = col.aggregate_array("system:index").getInfo()
        starts = col.aggregate_array("system:time_start").getInfo()
        masked = col.map(lambda i: ee.Feature(None, i.mask().Not().reduceRegion(
            ee.Reducer.sum(), region, crs=proj, maxPixels=1e10))).aggregate_array("b1").getInfo()
        if any(m > 0 for m in masked):
            fail(f"{key}: masked pixels inside the box ({sum(masked)}): decide how to write them first")
        by_year: dict[int, list[str]] = {}
        for i, t in zip(index, starts):
            by_year.setdefault(time.gmtime(t / 1000).tm_year, []).append(f"{cfg['asset']}/{i}")
        todo = []
        for y in a.years:
            ids = by_year.get(y, [])
            if len(ids) != 1:
                fail(f"{key} {y}: {len(ids)} composites in the year, expected exactly 1")
            if not a.force and (HERE / key / cfg["file"].format(year=y)).exists() and str(y) in log.get(key, {}):
                continue
            todo.append((y, ids[0]))
        print(f"{key}: {len(todo)} of {len(a.years)} years to fetch")
        entries = log.setdefault(key, {})
        with ThreadPoolExecutor(max_workers=a.workers) as pool:
            futs = {pool.submit(fetch_one, key, cfg, y, i, grid): y for y, i in todo}
            for f in as_completed(futs):
                r = f.result()
                entries[str(r["year"])] = r
                print(f"  {key} {r['year']}: {r['bytes'] / 1e6:.2f} MB, max {r['max']:g}, {r['pct_box_lit']:.2f}% of the box lit")
                log_path.write_text(json.dumps(log, indent=1, sort_keys=True) + "\n")
    tifs = sorted(p for k in SERIES for p in (HERE / k).glob("*.tif") if not p.name.endswith(".part.tif"))
    (HERE / "SHA256SUMS").write_text("".join(f"{sha256(p)}  {p.relative_to(HERE)}\n" for p in tifs))
    print(f"fetch_rasters: {len(tifs)} files, SHA256SUMS written")


def main_monthly(a, box) -> None:
    cfg, key = MONTHLY, MKEY
    folder = HERE / key
    folder.mkdir(exist_ok=True)
    col = ee.ImageCollection(cfg["asset"]).select("b1")
    proj = col.first().projection()
    grid = native_window(proj.getInfo(), box)
    d, t = grid["dimensions"], grid["affineTransform"]
    if (d["width"], d["height"]) != (BOX_15S["width"], BOX_15S["height"]) or \
            abs(t["translateX"] - BOX_15S["translateX"]) > 1e-9 or abs(t["translateY"] - BOX_15S["translateY"]) > 1e-9:
        fail(f"{key}: window {d} {t} is not the annual VIIRS-like box {BOX_15S}")
    print(f"{key}: native grid {t['scaleX']:.10f} deg, window {d['width']} x {d['height']} px (= the annual box)")
    info = col.reduceColumns(ee.Reducer.toList(4), ["system:index", "year", "month", "system:time_start"]).getInfo()["list"]
    by_period: dict[str, list[str]] = {}
    for idx, y, m, ts in info:
        g = time.gmtime(ts / 1000)
        if (g.tm_year, g.tm_mon) != (int(y), int(m)):
            fail(f"{key} {idx}: properties {y}-{m} disagree with system:time_start {g.tm_year}-{g.tm_mon}")
        recon = "simulated" in idx
        if recon != ((int(y), int(m)) <= (2012, 3)):
            fail(f"{key} {idx}: a {'reconstructed' if recon else 'VIIRS'} image outside its era")
        by_period.setdefault(f"{int(y)}-{int(m):02d}", []).append(f"{cfg['asset']}/{idx}")
    periods = [f"{y}-{m:02d}" for y in YEARS for m in range(1, 13) if (y, m) >= (1992, 4)]
    if sorted(by_period) != periods or any(len(v) != 1 for v in by_period.values()):
        fail(f"{key}: expected exactly one image for each of the {len(periods)} months April 1992 - December 2024")
    want = [p for p in periods if int(p[:4]) in a.years]
    region = ee.Geometry.Rectangle(list(box), None, False)
    log_path = folder / "fetch_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else {}
    todo = [p for p in want if a.force or not (folder / cfg["file"].format(period=p)).exists() or p not in log]
    # no masked pixel inside the box (else 0 would be a guess), checked a year at a time
    for y in sorted({int(p[:4]) for p in todo}):
        sub = col.filter(ee.Filter.eq("year", y))
        masked = sub.map(lambda i: ee.Feature(None, i.mask().Not().reduceRegion(
            ee.Reducer.sum(), region, crs=proj, maxPixels=1e10))).aggregate_array("b1").getInfo()
        if any(m > 0 for m in masked):
            fail(f"{key} {y}: masked pixels inside the box ({masked}): decide how to write them first")
    print(f"{key}: {len(todo)} of {len(want)} months to fetch")
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        futs = {pool.submit(fetch_one, key, cfg, p, by_period[p][0], grid): p for p in todo}
        for f in as_completed(futs):
            r = f.result()
            log[r["period"]] = r
            print(f"  {key} {r['period']}: {r['bytes'] / 1e6:.2f} MB, max {r['max']:g}, {r['pct_box_lit']:.2f}% of the box lit")
            log_path.write_text(json.dumps(log, indent=1, sort_keys=True) + "\n")
    tifs = sorted(p for p in folder.glob("*.tif") if not p.name.endswith(".part.tif"))
    (folder / "SHA256SUMS").write_text("".join(f"{sha256(p)}  {p.name}\n" for p in tifs))
    print(f"fetch_rasters --monthly: {len(tifs)} files, {key}/SHA256SUMS written")


if __name__ == "__main__":
    main()
