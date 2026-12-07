"""Auxiliary rasters on the two light grids, built in Earth Engine and exported as assets.

    pop2024_<grid>   WorldPop R2025A 2024 (BOL), people per light pixel: reduceResolution(sum) of the
                     100 m cells onto the light grid, each cell split by the share of its area in each
                     light pixel (cells straddle 15" edges). Missing population counts as 0.
    water_<grid>     permanent water by year, bands w1992..w2024 (1 = masked): a light pixel is water in
                     year t if at least WATER_SHARE of its JRC-observed area is permanent water (JRC
                     Yearly Water Classification, waterClass 3). A pixel that JRC did not observe at all
                     in year t keeps its class of the last observed year (chain started in 1984). 2022-2024
                     carry 2021, JRC's last year.
    waterobs_<grid>  diagnostics: the observed share of each light pixel by year (o1984..o2021).

Every export is pinned to the Bolivia box of the grid (crs + crsTransform + dimensions), so asset pixel
(r, c) is box pixel (r, c). Batch jobs (Export.image.toAsset) do the heavy resampling; `download()`
reads the finished assets with computePixels, and the local twin uses those bytes.

    saltcand_<grid>  probe P4: the share of each light pixel that each salt-flat candidate covers
                     (A = GLWD v2 class 32, B = a physical rule); see ee/probes/p4_salt.py.

Usage:  uv run python ee/aux_rasters.py submit | submit_salt | status | download | download_salt
"""
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
import rasterio

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE)]
from auth import JRC_YEARLY, OUT_ROOT, WORLDPOP, init  # noqa: E402
from grid import GRIDS, REPO  # noqa: E402

ee = init()
AUX = f'{OUT_ROOT}/aux'
SHARED = REPO / 'datasets' / '_shared' / 'rasters'
WATER_SHARE = 0.5
YEARS = list(range(1992, 2025))
JRC_YEARS = list(range(1984, 2022))


def ensure_folder(path):
    try:
        ee.data.getAsset(path)
    except ee.EEException:
        ee.data.createAsset({'type': 'FOLDER'}, path)


def grid_args(g):
    return dict(crs='EPSG:4326', crsTransform=g.box_ee_transform, dimensions=f'{g.width}x{g.height}')


def light_proj(g):
    return ee.Projection('EPSG:4326', g.box_ee_transform)


WP_SCALE = 0.00083333333      # WorldPop R2025A's own pixel width (degrees, as stored; probe P3)


def pop_image(g, year=2024):
    """People per light pixel. reduceResolution's weighted sum weights each input cell by the share of
    the OUTPUT pixel it covers (measured: the result is 1/25 of the people on the 15" grid). Multiplying
    by (light pixel / WorldPop cell)^2 turns that into the share of each INPUT cell inside the light
    pixel, i.e. the exact area split (matches lib/popgrid.py to 1e-10)."""
    wp = (ee.ImageCollection(WORLDPOP).filter(ee.Filter.eq('country', 'BOL'))
          .filter(ee.Filter.calendarRange(year, year, 'year')).first().select('population'))
    k = (g.a / WP_SCALE) ** 2
    return (wp.toDouble().unmask(0)
            .reduceResolution(reducer=ee.Reducer.sum(), maxPixels=4096)
            .reproject(light_proj(g)).multiply(k).rename('pop'))


def jrc(year):
    """waterClass of the year. JRC masks every cell that was never water in 1984-2021 (probe P5: about 92 %
    of Bolivia's pixels); such a cell was observed and is not water, so the mask becomes class 1. Class 0
    (no observation) stays 0."""
    return ee.ImageCollection(JRC_YEARLY).filter(ee.Filter.eq('year', year)).first().select('waterClass').unmask(1)


def water_images(g):
    """(water mask stack 1992-2024, observed-share stack 1984-2021), as Earth Engine images."""
    p = light_proj(g)
    prev = None
    masks, obs = {}, []
    for y in JRC_YEARS:
        wc = jrc(y)
        o = wc.gt(0).toDouble().reduceResolution(reducer=ee.Reducer.mean(), maxPixels=4096).reproject(p)
        w = wc.eq(3).toDouble().reduceResolution(reducer=ee.Reducer.mean(), maxPixels=4096).reproject(p)
        share = w.divide(o.max(1e-12))
        cur = share.gte(WATER_SHARE).toUint8()
        cur = cur.where(o.eq(0), prev if prev is not None else ee.Image.constant(0).toUint8())
        prev = cur
        masks[y] = cur
        obs.append(o.toFloat().rename(f'o{y}'))
    stack = ee.Image.cat([masks[min(y, 2021)].rename(f'w{y}') for y in YEARS]).toUint8()
    return stack, ee.Image.cat(obs)


def water_shares(g, years):
    """Stage 1 of the two-stage build (used on the 30" grid): for each year, the share of the light pixel
    that is permanent water (p<year>) and the share observed (o<year>), as doubles, with no link between
    years. Storing doubles keeps the stage-2 result identical to water_images()'s single expression."""
    p = light_proj(g)
    bands = []
    for y in years:
        wc = jrc(y)
        bands.append(wc.eq(3).toDouble().reduceResolution(reducer=ee.Reducer.mean(), maxPixels=4096).reproject(p).rename(f'p{y}'))
        bands.append(wc.gt(0).toDouble().reduceResolution(reducer=ee.Reducer.mean(), maxPixels=4096).reproject(p).rename(f'o{y}'))
    return ee.Image.cat(bands)


WATER_CHUNKS = [(1984, 1993), (1994, 2003), (2004, 2013), (2014, 2021)]


def water_from_shares(g):
    """Stage 2: the carry rule of water_images(), applied to the stage-1 assets."""
    src = {}
    for a, b in WATER_CHUNKS:
        img = ee.Image(f'{AUX}/watershare_{a}_{b}_{g.key}')
        for y in range(a, b + 1):
            src[y] = (img.select(f'p{y}'), img.select(f'o{y}'))
    prev, masks, obs = None, {}, []
    for y in JRC_YEARS:
        w, o = src[y]
        share = w.divide(o.max(1e-12))
        cur = share.gte(WATER_SHARE).toUint8()
        cur = cur.where(o.eq(0), prev if prev is not None else ee.Image.constant(0).toUint8())
        prev = cur
        masks[y] = cur
        obs.append(o.toFloat().rename(f'o{y}'))
    stack = ee.Image.cat([masks[min(y, 2021)].rename(f'w{y}') for y in YEARS]).toUint8()
    return stack, ee.Image.cat(obs)


def submit_water30_stage1():
    g = GRIDS['dmsp-like']
    ids = json.loads((HERE / 'tasks_aux.json').read_text())
    for k in ('water_30s', 'waterobs_30s'):
        if ee.data.getTaskStatus(ids[k])[0]['state'] in ('READY', 'RUNNING'):
            ee.data.cancelTask(ids[k])
    for a, b in WATER_CHUNKS:
        ids[f'watershare_{a}_{b}_30s'] = export(water_shares(g, range(a, b + 1)), f'watershare_{a}_{b}', g, 'mean')
    (HERE / 'tasks_aux.json').write_text(json.dumps(ids, indent=1))
    print(json.dumps(ids, indent=1))


def submit_water30_stage2():
    g = GRIDS['dmsp-like']
    ids = json.loads((HERE / 'tasks_aux.json').read_text())
    w, o = water_from_shares(g)
    ids['water_30s'] = export(w, 'water', g, 'mode')
    ids['waterobs_30s'] = export(o, 'waterobs', g, 'mean')
    (HERE / 'tasks_aux.json').write_text(json.dumps(ids, indent=1))
    print(json.dumps(ids, indent=1))


# Tile edge (output pixels) of the batch computation. A 30" tile reads 4x the 30 m JRC cells of a 15"
# tile, so its water export runs out of memory at Earth Engine's default 256; 128 equals the 15" load.
SHARD = {'15s': 256, '30s': 128}


def export(img, name, g, pyramiding):
    asset = f'{AUX}/{name}_{g.key}'
    try:
        ee.data.deleteAsset(asset)
    except ee.EEException:
        pass
    t = ee.batch.Export.image.toAsset(image=img, description=f'ntl4bolivia_{name}_{g.key}', assetId=asset,
                                      pyramidingPolicy={'.default': pyramiding}, maxPixels=1e10,
                                      shardSize=SHARD[g.key], **grid_args(g))
    t.start()
    return t.id


def submit():
    ensure_folder(OUT_ROOT)
    ensure_folder(AUX)
    ids = {}
    for g in GRIDS.values():
        ids[f'pop2024_{g.key}'] = export(pop_image(g), 'pop2024', g, 'mean')
        if g.key == '15s':                     # the 30" water is built in two stages (submit_water30_stage1/2)
            w, o = water_images(g)
            ids[f'water_{g.key}'] = export(w, 'water', g, 'mode')
            ids[f'waterobs_{g.key}'] = export(o, 'waterobs', g, 'mean')
    (HERE / 'tasks_aux.json').write_text(json.dumps(ids, indent=1))
    print(json.dumps(ids, indent=1))


def submit_salt():
    """Candidate A (GLWD v2 class 32) on both light grids: a cheap resampling of a 15" layer.
    Candidate B (the physical rule) is built once on MODIS's own 500 m grid (saltrule_500m), then its
    share is resampled onto the light grids (saltB_<grid>), so the daily MODIS median runs only once."""
    sys.path.insert(0, str(HERE / 'probes'))
    from p4_salt import rule_500m, share_A
    ids = json.loads((HERE / 'tasks_aux.json').read_text())
    for k in ('saltcand_15s', 'saltcand_30s'):
        if k in ids and ee.data.getTaskStatus(ids[k])[0]['state'] in ('READY', 'RUNNING'):
            ee.data.cancelTask(ids[k])
    for g in GRIDS.values():
        ids[f'saltA_{g.key}'] = export(share_A(light_proj(g)).toFloat().rename('A'), 'saltA', g, 'mean')
    rule, proj, region = rule_500m()
    asset = f'{AUX}/saltrule_500m'
    try:
        ee.data.deleteAsset(asset)
    except ee.EEException:
        pass
    t = ee.batch.Export.image.toAsset(image=rule, description='ntl4bolivia_saltrule_500m', assetId=asset,
                                      region=region, crs=proj['crs'], crsTransform=proj['transform'],
                                      pyramidingPolicy={'.default': 'mode'}, maxPixels=1e10)
    t.start()
    ids['saltrule_500m'] = t.id
    (HERE / 'tasks_aux.json').write_text(json.dumps(ids, indent=1))
    print(json.dumps(ids, indent=1))


def submit_saltB():
    """After saltrule_500m is COMPLETED: its share of each light pixel."""
    ids = json.loads((HERE / 'tasks_aux.json').read_text())
    for g in GRIDS.values():
        b = (ee.Image(f'{AUX}/saltrule_500m').unmask(0).toDouble()
             .reduceResolution(ee.Reducer.mean(), maxPixels=4096).reproject(light_proj(g)))
        ids[f'saltB_{g.key}'] = export(b.toFloat().rename('B'), 'saltB', g, 'mean')
    (HERE / 'tasks_aux.json').write_text(json.dumps(ids, indent=1))
    print(json.dumps(ids, indent=1))


def download_salt(chosen='B'):
    """The chosen salt-flat share (shipped, datasets/_shared/rasters/salt_<grid>.tif) and both candidates
    (pipelines/work/salt{A,B}_<grid>.tif, read by ee/probes/p4_salt.py)."""
    meaning = {'A': 'share of the light pixel that GLWD v2 classes as salt pan (class 32)',
               'B': 'share of the light pixel meeting the rule bright + barren + flat + above 3,500 m (MODIS, SRTM)'}
    for g in GRIDS.values():
        for k in ('A', 'B'):
            a = fetch(f'{AUX}/salt{k}_{g.key}', g, [k], 'float32')
            tags = {'meaning': meaning[k], 'earth_engine_asset': f'{AUX}/salt{k}_{g.key}'}
            write(REPO / 'pipelines' / 'work' / f'salt{k}_{g.key}.tif', a, g, 'float32', tags, [k])
            if k == chosen:
                write(SHARED / f'salt_{g.key}.tif', a, g, 'float32', tags, ['salt'])


def submit_pop():
    """Population per light pixel for each year 2015-2024 (2024 itself comes from submit())."""
    ids = json.loads((HERE / 'tasks_aux.json').read_text())
    for g in GRIDS.values():
        tv = ee.Image.cat([pop_image(g, y).rename(f'p{y}') for y in range(2015, 2025)])
        ids[f'poptv_{g.key}'] = export(tv, 'poptv', g, 'mean')
    (HERE / 'tasks_aux.json').write_text(json.dumps(ids, indent=1))
    print(json.dumps(ids, indent=1))


def submit_water(keys=('15s', '30s')):
    ids = json.loads((HERE / 'tasks_aux.json').read_text())
    for k in [f'{n}_{g}' for g in keys for n in ('water', 'waterobs')]:
        if ee.data.getTaskStatus(ids[k])[0]['state'] in ('READY', 'RUNNING'):
            ee.data.cancelTask(ids[k])
    for g in GRIDS.values():
        if g.key not in keys:
            continue
        w, o = water_images(g)
        ids[f'water_{g.key}'] = export(w, 'water', g, 'mode')
        ids[f'waterobs_{g.key}'] = export(o, 'waterobs', g, 'mean')
    (HERE / 'tasks_aux.json').write_text(json.dumps(ids, indent=1))
    print(json.dumps(ids, indent=1))


def status():
    ids = json.loads((HERE / 'tasks_aux.json').read_text())
    out = {k: ee.data.getTaskStatus(v)[0]['state'] for k, v in ids.items()}
    print(json.dumps(out, indent=1))
    return out


def fetch(asset, g, bands, dtype):
    """Read an asset on the box grid with computePixels, in row strips under the 48 MB request cap."""
    img = ee.Image(asset).select(bands)
    nb = len(bands)
    step = max(1, int(40e6 // (g.width * nb * 8)))      # Earth Engine may count a value as 8 bytes
    out = np.zeros((nb, g.height, g.width), dtype=dtype)
    t = g.box_transform
    for r0 in range(0, g.height, step):
        h = min(step, g.height - r0)
        req = {'expression': img, 'fileFormat': 'GEO_TIFF',
               'grid': {'dimensions': {'width': g.width, 'height': h},
                        'affineTransform': {'scaleX': t.a, 'shearX': 0, 'translateX': t.c,
                                            'shearY': 0, 'scaleY': t.e, 'translateY': t.f + r0 * t.e},
                        'crsCode': 'EPSG:4326'}}
        for attempt in range(5):
            try:
                raw = ee.data.computePixels(req)
                break
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(10 * (attempt + 1))
        with rasterio.open(io.BytesIO(raw)) as r:
            out[:, r0:r0 + h, :] = r.read().astype(dtype)
    return out


def write(path, arr, g, dtype, tags, band_names):
    prof = dict(driver='COG', width=g.width, height=g.height, count=arr.shape[0], dtype=dtype, crs='EPSG:4326',
                transform=g.box_transform, compress='DEFLATE', blocksize=512, overviews='NONE',
                predictor=3 if dtype.startswith('float') else 2)
    with rasterio.open(path, 'w', **prof) as dst:
        dst.write(arr.astype(dtype))
        dst.update_tags(**tags)
        for i, b in enumerate(band_names, 1):
            dst.set_band_description(i, b)


def download_pop_tv():
    """WorldPop R2025A of each year 2015-2023 on both grids, one file per year like pop2024 (2.2: the yearly-people
    inequality statistics; 2024 is pop2024_<grid>.tif, and the asset's 2024 band must equal it). From the asset of
    submit_pop(), or from its cached copy pipelines/work/poptv_<grid>.tif when present (fetched from the same asset)."""
    years = list(range(2015, 2025))
    for g in GRIDS.values():
        cache = REPO / 'pipelines' / 'work' / f'poptv_{g.key}.tif'
        if cache.exists():
            with rasterio.open(cache) as r:
                a = r.read().astype('float64')
        else:
            a = fetch(f'{AUX}/poptv_{g.key}', g, [f'p{y}' for y in years], 'float64')
        with rasterio.open(SHARED / f'pop2024_{g.key}.tif') as r:
            if not np.array_equal(a[-1], r.read(1)):
                raise SystemExit(f'poptv_{g.key}: the 2024 band differs from pop2024_{g.key}.tif')
        for k, y in enumerate(years[:-1]):
            write(SHARED / f'pop{y}_{g.key}.tif', a[k:k + 1], g, 'float64',
                  {'source': WORLDPOP + f' (BOL, {y})', 'meaning': 'people per light pixel (area-split sum)',
                   'earth_engine_asset': f'{AUX}/poptv_{g.key} (band p{y})'}, ['pop'])
        print(g.key, 'people', [round(float(a[k].sum())) for k in range(len(years))], flush=True)


def download():
    SHARED.mkdir(parents=True, exist_ok=True)
    for g in GRIDS.values():
        pop = fetch(f'{AUX}/pop2024_{g.key}', g, ['pop'], 'float64')
        write(SHARED / f'pop2024_{g.key}.tif', pop, g, 'float64',
              {'source': WORLDPOP + ' (BOL, 2024)', 'meaning': 'people per light pixel (area-split sum)',
               'earth_engine_asset': f'{AUX}/pop2024_{g.key}'}, ['pop'])
        wb = [f'w{y}' for y in YEARS]
        w = fetch(f'{AUX}/water_{g.key}', g, wb, 'uint8')
        write(SHARED / f'water_{g.key}.tif', w, g, 'uint8',
              {'source': JRC_YEARLY, 'meaning': f'1 = permanent water (share of observed area >= {WATER_SHARE}); '
               'unobserved years carry the last observed class; 2022-2024 carry 2021',
               'earth_engine_asset': f'{AUX}/water_{g.key}'}, wb)
        ob = [f'o{y}' for y in JRC_YEARS]
        o = fetch(f'{AUX}/waterobs_{g.key}', g, ob, 'float32')
        write(REPO / 'pipelines' / 'work' / f'waterobs_{g.key}.tif', o, g, 'float32',
              {'source': JRC_YEARLY, 'meaning': 'share of the light pixel observed by JRC in the year',
               'earth_engine_asset': f'{AUX}/waterobs_{g.key}'}, ob)
        print(g.key, 'pop total', pop.sum(), 'water px 2013', int(w[YEARS.index(2013)].sum()), flush=True)


if __name__ == '__main__':
    {'submit': submit, 'submit_salt': submit_salt, 'submit_saltB': submit_saltB, 'submit_pop': submit_pop, 'submit_water': submit_water, 'submit_water30': lambda: submit_water(('30s',)), 'submit_water30_stage1': submit_water30_stage1, 'submit_water30_stage2': submit_water30_stage2, 'status': status, 'download': download, 'download_pop_tv': download_pop_tv,
     'download_salt': download_salt}[sys.argv[1]]()
