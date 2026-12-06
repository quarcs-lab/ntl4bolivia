"""Provenance of the monthly rasters (2.1): are the Earth Engine copies the authors' files?

rasters/viirs-like-monthly/ is fetched from the Earth Engine collection viirs_like_monthly (rasters/fetch_rasters.py
--monthly). This compares a sample of months, pixel for pixel over Bolivia's box, with Cheng et al.'s own GeoTIFFs
on the HKU Data Hub (doi:10.25442/hku.31321315.v2, CC BY 4.0; one zip per year, members YYYY/SVDNB_npp[_simulated]_
YYYYMM.tif). Only the sampled members are read, by HTTP range requests (lib/httprange.py); zipfile checks each
member's CRC-32; the box is read after checking that the grids align exactly; nothing from HKU is kept.

The sample: both ends of the series, both sides of the seam (2011-12, 2012-01 ... 2012-06), both sides of the
January 2017 step, the 2020 lockdown, and two months drawn at random (seed SEED) from the rest. The six months the
legacy package already cropped from HKU (January-March 2011 and 2012; legacy/ntl-reharmonized-bolivia-adm3-viirs-like/
inputs/cheng_monthly) are compared from those files. Months already compared are kept unless --force.

Output: pipelines/originals/results/provenance_monthly.json

Usage:  uv run python originals/provenance_monthly.py [--force] [--tmp DIR]
"""
import argparse
import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent)]
from grid import GRIDS, REPO, monthly_cog  # noqa: E402
from httprange import HTTPRangeFile  # noqa: E402
from registry import MONTHS  # noqa: E402

DOI = '10.25442/hku.31321315.v2'
FILES = {  # figshare file ids of the yearly zips (api.figshare.com/v2/articles/31321315/versions/2)
    1992: 61878016, 2003: 61878022, 2011: 61858504, 2012: 61858477, 2016: 61858471, 2017: 61878010,
    2020: 61858387, 2024: 61878028, 1993: 61858483, 1994: 61858489, 1995: 61858465, 1996: 61858462,
    1997: 61858459, 1998: 61858492, 1999: 61858495, 2000: 61878001, 2001: 61858480, 2002: 61858468,
    2004: 61858243, 2005: 61858234, 2006: 61858228, 2007: 61858237, 2008: 61858240, 2009: 61858249,
    2010: 61858252, 2013: 61858501, 2014: 61858498, 2015: 61858486, 2018: 61878013, 2019: 61878019,
    2021: 61858444, 2022: 61858450, 2023: 61878031}
FIXED = ['1992-04', '2011-12', '2012-04', '2012-05', '2012-06', '2016-12', '2017-01', '2020-04', '2024-12']
SEED = 20261206
LEGACY = REPO / 'legacy' / 'ntl-reharmonized-bolivia-adm3-viirs-like' / 'inputs' / 'cheng_monthly'
LEGACY_MONTHS = ['2011-01', '2011-02', '2011-03', '2012-01', '2012-02', '2012-03']
OUT = HERE / 'results' / 'provenance_monthly.json'
G = GRIDS['viirs-like']


def sample():
    rest = [p for p in MONTHS if p not in FIXED + LEGACY_MONTHS]
    rnd = sorted(np.random.default_rng(SEED).choice(rest, 2, replace=False).tolist())
    return sorted(FIXED + rnd), rnd


def ours(period):
    with rasterio.open(monthly_cog(period)) as r:
        return r.read(1), r.transform


def compare(a, b):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    same = np.array_equal(a, b, equal_nan=True)
    d = ~((a == b) | (np.isnan(a) & np.isnan(b)))
    return {'identical': bool(same), 'pixels_differ': int(d.sum()), 'nan_ours': int(np.isnan(a).sum()),
            'nan_hku': int(np.isnan(b).sum()), 'max_abs_diff': float(np.nanmax(np.abs(a - b))) if d.any() else 0.0,
            'sum_ours': float(np.nansum(a, dtype=np.float64)), 'sum_hku': float(np.nansum(b, dtype=np.float64))}


def from_hku(period, tmp):
    y = int(period[:4])
    z = zipfile.ZipFile(HTTPRangeFile(f'https://ndownloader.figshare.com/files/{FILES[y]}'))
    tag = period.replace('-', '')
    info = next(i for i in z.infolist() if i.filename.endswith(f'_{tag}.tif'))
    part = tmp / Path(info.filename).name
    with z.open(info) as src, open(part, 'wb') as out:          # CRC-32 checked at the end of the stream
        shutil.copyfileobj(src, out, 8 << 20)
    T0 = G.box_transform
    with rasterio.open(part) as s:
        T = s.transform
        assert s.crs.to_epsg() == 4326 and abs(T.a - T0.a) < 1e-12 and abs(T.e - T0.e) < 1e-12, 'grid differs'
        col, row = (T0.c - T.c) / T.a, (T0.f - T.f) / T.e
        assert abs(col - round(col)) < 1e-6 and abs(row - round(row)) < 1e-6, f'grids not aligned: {col}, {row}'
        a = s.read(1, window=Window(int(round(col)), int(round(row)), G.width, G.height))
        meta = {'member': info.filename, 'crc32': f'{info.CRC:08x}', 'compress_size': info.compress_size,
                'file_size': info.file_size, 'dtype': s.dtypes[0], 'nodata': s.nodata, 'global_size': [s.width, s.height],
                'window': [int(round(col)), int(round(row)), G.width, G.height],
                'origin_offset_px': [col - round(col), row - round(row)]}
    h = hashlib.sha256(part.read_bytes()).hexdigest()
    part.unlink()
    return a, {**meta, 'member_sha256': h, 'zip': f'{y}.zip', 'figshare_file': FILES[y]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--tmp', type=Path)
    a = ap.parse_args()
    months, rnd = sample()
    res = json.loads(OUT.read_text()) if OUT.exists() and not a.force else {}
    res.update(source=DOI, seed=SEED, random_months=rnd, sample=months, legacy_months=LEGACY_MONTHS)
    by = res.setdefault('months', {})
    for p in LEGACY_MONTHS:
        b = rasterio.open(LEGACY / f"cheng_simulated_bolivia_{p.replace('-', '')}.tif").read(1)
        by[p] = {'from': 'legacy crop of the HKU file', **compare(ours(p)[0], b)}
        print(p, 'legacy', by[p]['identical'], flush=True)
    tmp = a.tmp or Path(tempfile.mkdtemp(prefix='hku_'))
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        for p in months:
            if p in by and not a.force:
                continue
            b, meta = from_hku(p, tmp)
            by[p] = {'from': 'HKU zip member', **meta, **compare(ours(p)[0], b)}
            print(p, 'HKU', by[p]['identical'], by[p]['pixels_differ'], flush=True)
            OUT.write_text(json.dumps(res, indent=1, sort_keys=True))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    res['all_identical'] = all(v['identical'] for v in by.values())
    res['n_months'] = len(by)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1, sort_keys=True))
    print('provenance: all identical' if res['all_identical'] else 'provenance: DIFFERENCES', len(by), 'months')


if __name__ == '__main__':
    main()
