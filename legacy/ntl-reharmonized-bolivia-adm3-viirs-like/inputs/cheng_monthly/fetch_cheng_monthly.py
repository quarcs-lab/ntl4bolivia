"""Fetch Cheng et al.'s monthly reconstructions of January-March 2011 and January-March 2012 and
crop them to the VIIRS-like Bolivia window (PREREGISTRATION Amendment 3, check CM).

Source: Cheng et al. (2026), HKU Data Hub, doi:10.25442/hku.31321315.v2, CC BY 4.0.
  2011.zip (figshare file 61858504): 2011/SVDNB_npp_simulated_201101..03.tif
  2012.zip (figshare file 61858477): 2012/SVDNB_npp_simulated_201201..03.tif
The zips are 3.2 and 2.1 GB; only the six members (about 1.6 GB compressed) are read, by HTTP
range requests. Each member is streamed to a temporary file (zipfile checks its CRC-32), the
Bolivia window is read on the VIIRS-like 15" grid after checking that the grids align exactly,
written as a float32 GeoTIFF here, and the temporary file is deleted.

Usage (from this folder):  uv run --project ../.. python -I fetch_cheng_monthly.py [TMPDIR]
Writes: cheng_simulated_bolivia_YYYYMM.tif (6), fetch_log.json, SHA256SUMS.
"""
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
sys.path.insert(0, str(HERE))
from httprange import HTTPRangeFile  # noqa: E402

REF = HERE.parents[2] / 'rasters' / 'viirs-like' / 'ntl_viirslike_bolivia_2011.tif'
ZIPS = {61858504: ('2011.zip', ['201101', '201102', '201103']),
        61858477: ('2012.zip', ['201201', '201202', '201203'])}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


tmp = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='cheng_'))
tmp.mkdir(parents=True, exist_ok=True)
with rasterio.open(REF) as r:
    ref_T, ref_W, ref_H, ref_crs = r.transform, r.width, r.height, r.crs
log = []
for fid, (zname, months) in ZIPS.items():
    z = zipfile.ZipFile(HTTPRangeFile(f'https://ndownloader.figshare.com/files/{fid}'))
    for ym in months:
        info = next(i for i in z.infolist() if i.filename.endswith(f'SVDNB_npp_simulated_{ym}.tif'))
        part = tmp / Path(info.filename).name
        with z.open(info) as src, open(part, 'wb') as out:          # CRC-32 checked at end of stream
            shutil.copyfileobj(src, out, 8 << 20)
        with rasterio.open(part) as s:
            T = s.transform
            assert s.crs == ref_crs and abs(T.a - ref_T.a) < 1e-12 and abs(T.e - ref_T.e) < 1e-12, 'grid differs'
            col, row = (ref_T.c - T.c) / T.a, (ref_T.f - T.f) / T.e
            assert abs(col - round(col)) < 1e-3 and abs(row - round(row)) < 1e-3, f'grids not aligned: {col}, {row}'
            win = Window(int(round(col)), int(round(row)), ref_W, ref_H)
            a = s.read(1, window=win).astype('float32')
            nodata, dtype, glob = s.nodata, s.dtypes[0], (s.width, s.height)
        dst = HERE / f'cheng_simulated_bolivia_{ym}.tif'
        prof = dict(driver='GTiff', width=ref_W, height=ref_H, count=1, dtype='float32', crs=ref_crs, transform=ref_T,
                    compress='deflate', predictor=3, tiled=True, blockxsize=512, blockysize=512, nodata=nodata)
        with rasterio.open(dst, 'w', **prof) as d:
            d.write(a, 1)
            d.update_tags(source='Cheng et al. (2026), doi:10.25442/hku.31321315.v2, CC BY 4.0',
                          zip=zname, figshare_file=str(fid), member=info.filename, member_crc32=f'{info.CRC:08x}',
                          window=f'col {win.col_off}, row {win.row_off}, {ref_W} x {ref_H}', units='nW/cm2/sr')
        part.unlink()
        fin = a[np.isfinite(a)]
        log.append(dict(month=ym, zip=zname, figshare_file=fid, member=info.filename, compress_size=info.compress_size,
                        file_size=info.file_size, crc32=f'{info.CRC:08x}', global_size=glob, source_dtype=dtype,
                        source_nodata=nodata, window=[win.col_off, win.row_off, ref_W, ref_H],
                        crop_min=float(fin.min()), crop_max=float(fin.max()), crop_mean=float(fin.mean()), crop_sha256=sha256(dst)))
        print(ym, 'cropped', dst.name, log[-1]['crop_sha256'][:12], flush=True)
shutil.rmtree(tmp, ignore_errors=True)
(HERE / 'fetch_log.json').write_text(json.dumps(log, indent=1) + '\n')
(HERE / 'SHA256SUMS').write_text(''.join(f"{v['crop_sha256']}  cheng_simulated_bolivia_{v['month']}.tif\n" for v in log))
print('done')
