"""The reharmonized images in Earth Engine: built from the source assets, two constants and per-unit
factors painted on the unit labels; no product raster is uploaded. Each reharmonized dataset has two images
per year, one per link family (the mean link and the PW link); NTL4Bolivia 1.0 published each family as a
dataset, and the public collections keep those names (ntl4bolivia/rh/<series>-reharmonized-<family>).

    viirs-like-reharmonized-{mean,pw}                       (15", the VIIRS-like source V_t)
      1992-2011   V_t x L_i                                   L_i = exp(link_ln_<family>)
      2012-2016   V*_t = V_t, then 0 below F
      2017-2024   V*_t = max(V_t - c0, 0) where V_t > 0, then 0 below F
    dmsp-like-reharmonized-{mean,pw}                        (30", the DMSP-like source D_t / X_t)
      1992-2013   D*_t x L_i                                  D*_2009 = max(D, sqrt(D_2008 D_2010)) where
                                                              D >= 45 and max(D_2008, D_2010) >= 55
      2014-2016   X_t
      2017-2024   X_t x adj_i,t                               adj_2017_<family>

L_i and adj_i,t are painted with remap on the ingested labels (ntl4bolivia/units/units_<grid>: each
light pixel labelled with the unit Earth Engine counts it in; outside every unit the image is masked).
Reduced with the originals' reducers (ee/originals.py): the plain mean over the year's land, or the PW
mean with WorldPop 2024. Every value must equal the local panel's headline of the family (ntl_mean_rh,
ntl_pw_rh in datasets/<series>-reharmonized/data/panel.csv): |EE - local| <= 1e-9 x max(1, |local|).

    uv run python ee/reharmonized_ee.py check [--datasets family id,...] [--years 1992-2024] [--force]
    uv run python ee/reharmonized_ee.py export      the images as public ImageCollections
                                                    ntl4bolivia/rh/<dataset id>, one image per year
    uv run python ee/reharmonized_ee.py status
    uv run python ee/reharmonized_ee.py check-assets   the exported assets reduce to the panel too
    uv run python ee/reharmonized_ee.py compare-cogs   the assets lie on the COGs' grids (all); pixels equal, margin masked (sample years)
    uv run python ee/reharmonized_ee.py acl            every asset is readable by all Earth Engine users
    uv run python ee/reharmonized_ee.py check-monthly [--force]
        2.1: the reharmonized MONTHLY images (viirs-like-monthly-reharmonized-{mean,pw}), built the same way from
        the monthly asset with run_viirs.py --monthly's c0 and F (reharmonize/monthly_rh.image), on a sample of
        months (MONTHLY_SAMPLE: both sides of the seam and of the January 2017 step); no asset is exported (the
        GEE app builds them on the fly). Cached in pipelines/work/ee_rh_monthly/ (local).

Results: datasets/_shared/ee_exports/<family id>/<year>.json, ee/probes/results/ee_rh_check.json
"""
import json
import sys
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE.parent), str(HERE.parent / 'reharmonize'), str(HERE)]
from auth import OUT_ROOT, init  # noqa: E402

ee = init()
from grid import GRIDS  # noqa: E402
from originals import AUX, CACHE, PW_REDUCER, UNW_REDUCER, land, light, reduce  # noqa: E402
from rasters import path as cog_path  # noqa: E402
from registry import DS  # noqa: E402


@dataclass(frozen=True)
class Family:
    """One link family of a reharmonized dataset: `id` names its Earth Engine collection and cache (the 1.0
    dataset that published it); its factors and headline are the family's columns of the dataset's panel."""
    d: object
    weight: str                     # 'mean' or 'pw'
    version = '1.0'                 # the images are 1.0's

    @property
    def id(self):
        return f'{self.d.series.key}-reharmonized-{self.weight}'

    @property
    def series(self):
        return self.d.series

    @property
    def folder(self):
        return self.d.folder

    @property
    def measure(self):
        return f'ntl_{self.weight}_rh'


RH = [Family(d, w) for d in DS.values() if d.rh for w in ('mean', 'pw')]
LABELS = f'{OUT_ROOT}/units'
ASSETS = f'{OUT_ROOT}/rh'
TOL = 1e-9
RESULT = HERE / 'probes' / 'results' / 'ee_rh_check.json'
TASKS = HERE / 'tasks_rh.json'
LO, TOP = 45, 55                       # reharmonize/dmsp_like.py
STEP = 2017


def constants():
    r = json.loads((HERE.parent / 'reharmonize' / 'results' / 'viirs_like.json').read_text())['results']
    return r['c0'], r['floor']


def panel(d):
    P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
    units = pd.read_csv(HERE.parent.parent / 'datasets' / '_shared' / 'units.csv', dtype={'geo_id': str})
    return P, units.geo_id.tolist()


def paint(d, values_by_geo, gids):
    """A double image holding each unit's value on its labelled pixels (masked elsewhere). The values are
    kept in double through an array image: remap's output type is not guaranteed to be double."""
    g = GRIDS[d.series.key]
    lab = ee.Image(f'{LABELS}/units_{g.key}').select('unit')
    arr = ee.Image(ee.Array([float(values_by_geo[x]) for x in gids]))
    return arr.arrayGet(lab.subtract(1).max(0)).toDouble().updateMask(lab.gt(0))


def image(d, year, P, gids):
    """The reharmonized image of dataset d in `year` (band 'ntl', double)."""
    c0, F = constants()
    py = P[P.year == year].set_index('geo_id')
    if d.series.key == 'viirs-like':
        x = light('viirs-like', year)
        if year <= 2011:
            return x.multiply(paint(d, np.exp(py[f'link_ln_{d.weight}']), gids)).rename('ntl')
        if year >= STEP:
            x = x.subtract(c0).max(0).where(x.lte(0), 0)
        g = GRIDS[d.series.key]
        lab = ee.Image(f'{LABELS}/units_{g.key}').select('unit')
        return x.where(x.lt(F), 0).updateMask(lab.gt(0)).rename('ntl')
    x = light('dmsp-like', year)
    if year == 2009:
        d8, d10 = light('dmsp-like', 2008), light('dmsp-like', 2010)
        x = x.where(x.gte(LO).And(d8.max(d10).gte(TOP)), x.max(d8.multiply(d10).sqrt()))
    if year <= 2013:
        return x.multiply(paint(d, np.exp(py[f'link_ln_{d.weight}']), gids)).rename('ntl')
    return x.multiply(paint(d, py[f'adj_2017_{d.weight}'], gids)).rename('ntl')


def reduce_rh(d, img):
    g = GRIDS[d.series.key]
    if d.weight == 'mean':          # two bands, so the reducer's outputs carry the band prefix (ntl_mean)
        return reduce(ee.Image.cat([ee.Image.constant(1).toDouble().rename('all'), img.rename('ntl')]), UNW_REDUCER,
                      d.series.key), 'ntl_mean'
    pop = ee.Image(f'{AUX}/pop2024_{g.key}').select('pop')
    return reduce(ee.Image.cat([img.rename('ntl'), pop.rename('w')]), PW_REDUCER, d.series.key), 'mean'


def one(d, year, P, gids, force=False, src='image'):
    path = CACHE / d.id / (f'{year}.json' if src == 'image' else f'{year}_asset.json')
    if path.exists() and not force:
        return json.loads(path.read_text())
    if src == 'image':
        img = image(d, year, P, gids)
    else:
        img = ee.ImageCollection(f'{ASSETS}/{d.id}').filter(ee.Filter.eq('year', year)).first().select('ntl')
    if d.weight == 'mean':
        img = img.updateMask(land(d.series.key, year))
    res, key = reduce_rh(d, img)
    out = {'dataset': d.id, 'year': year, 'source': src,
           'values': {gid: (res[gid].get(key) if gid in res else None) for gid in gids}}
    if d.weight == 'mean':
        out['n_px'] = {gid: res[gid].get('ntl_count') for gid in gids if gid in res}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=0, sort_keys=True))
    return out


def compare(d, out, P):
    py = P[P.year == out['year']].set_index('geo_id')[d.measure]
    e = pd.Series(out['values'], dtype=float).reindex(py.index)
    both = e.notna() & py.notna()
    diff = (e[both] - py[both]).abs() / np.maximum(py[both].abs(), 1.0)
    return dict(n=int(both.sum()), ee_only=int((e.notna() & py.isna()).sum()), local_only=int((e.isna() & py.notna()).sum()),
                max_rel=float(diff.max()) if len(diff) else 0.0)


def check(src='image'):
    args = sys.argv[2:]
    ids = next((a.split('=', 1)[1] if '=' in a else args[i + 1] for i, a in enumerate(args) if a.startswith('--datasets')), None)
    yrs = next((a.split('=', 1)[1] if '=' in a else args[i + 1] for i, a in enumerate(args) if a.startswith('--years')), None)
    force = '--force' in args
    sel = [d for d in RH if ids is None or d.id in ids.split(',')]
    y0, y1 = (map(int, yrs.split('-')) if yrs else (1992, 2024))
    years = list(range(y0, y1 + 1))
    data = {d.id: panel(d) for d in sel}
    rows = {}
    with ThreadPoolExecutor(6) as ex:
        futs = {ex.submit(one, d, y, *data[d.id], force, src): (d, y) for d in sel for y in years}
        for f in as_completed(futs):
            d, y = futs[f]
            rows[(d.id, y)] = compare(d, f.result(), data[d.id][0])
    rep = json.loads(RESULT.read_text()) if RESULT.exists() else {}
    key = 'images' if src == 'image' else 'assets'
    rep.setdefault(key, {})
    for (i, y), r in sorted(rows.items()):
        rep[key].setdefault(i, {})[str(y)] = r
    ok = all(r['max_rel'] <= TOL and r['ee_only'] == 0 and r['local_only'] == 0 for v in rep[key].values() for r in v.values())
    rep[f'{key}_all_equal'] = ok
    rep['tolerance'] = TOL
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(rep, indent=1, sort_keys=True))
    worst = max(rows.items(), key=lambda kv: kv[1]['max_rel'])
    print(key, 'checked', len(rows), 'dataset-years; worst', worst[0], worst[1], '; ALL EQUAL' if ok else '; NOT EQUAL')
    return ok


def export():
    try:
        ee.data.createAsset({'type': 'FOLDER'}, ASSETS)
    except ee.EEException:
        pass
    tasks = json.loads(TASKS.read_text()) if TASKS.exists() else {}
    for d in RH:
        coll = f'{ASSETS}/{d.id}'
        try:
            ee.data.createAsset({'type': 'IMAGE_COLLECTION'}, coll)
        except ee.EEException:
            pass
        P, gids = panel(d)
        g = GRIDS[d.series.key]
        for y in range(1992, 2025):
            name = f'{coll}/{d.id.replace("-", "_")}_{y}'
            if name in tasks:
                continue
            img = image(d, y, P, gids).set({'year': y, 'dataset': d.id, 'version': d.version})
            t = ee.batch.Export.image.toAsset(image=img, description=f'rh_{d.id}_{y}'[:100], assetId=name,
                                              crs='EPSG:4326', crsTransform=g.ee_transform,
                                              region=region(g), maxPixels=1e10, pyramidingPolicy={'ntl': 'mean'},
                                              shardSize={'15s': 256, '30s': 128}[g.key])
            t.start()
            tasks[name] = t.id
            TASKS.write_text(json.dumps(tasks, indent=1))
    print('submitted', len(tasks))


def region(g):
    t = g.box_transform
    x0, y0 = t.c, t.f
    x1, y1 = x0 + t.a * g.width, y0 + t.e * g.height
    return ee.Geometry.Rectangle([x0, y1, x1, y0], 'EPSG:4326', False)


def status():
    from collections import Counter
    tasks = json.loads(TASKS.read_text())
    st = {t['id']: t for t in ee.data.getTaskList() if t['id'] in set(tasks.values())}
    c = Counter(st.get(v, {}).get('state', 'UNKNOWN') for v in tasks.values())
    print(dict(c))
    for k, v in tasks.items():
        s = st.get(v, {})
        if s.get('state') == 'FAILED':
            print(k, s.get('error_message'))


SAMPLE = (1992, 2009, 2011, 2013, 2014, 2017, 2024)


def compare_cogs():
    """Each exported asset lies on its COG's pixel grid and covers it (all 132): the same CRS, scale and
    double type, the origin a whole number of pixels away. The export passes a rectangle `region`, which
    Earth Engine snaps outward, so an asset can carry an edge row or column beyond the COG. For the SAMPLE
    years the pixels are read on the asset's own grid: inside the COG equal doubles where the COG has a
    value and masked where it is NaN; in the margin masked."""
    import rasterio
    from types import SimpleNamespace
    from affine import Affine
    from aux_rasters import fetch
    rep = json.loads(RESULT.read_text()) if RESULT.exists() else {}
    out, ok = {}, True
    for d in RH:
        rows = {}
        for y in range(1992, 2025):
            aid = f'{ASSETS}/{d.id}/{d.id.replace("-", "_")}_{y}'
            band = ee.data.getAsset(aid)['bands'][0]
            t, dim = band['grid']['affineTransform'], band['grid']['dimensions']
            cog = cog_path(d.series.key, d.weight, y)
            with rasterio.open(cog) as r:
                T, W, H, crs = r.transform, r.width, r.height, r.crs.to_string()
                arr = r.read(1) if y in SAMPLE else None
            dx, dy = (T.c - t['translateX']) / T.a, (T.f - t['translateY']) / T.e   # COG origin in asset pixels
            c0, r0 = round(dx), round(dy)
            on_grid = (band['grid']['crsCode'] == crs and band['dataType'].get('precision') == 'DOUBLE'
                       and abs(t['scaleX'] - T.a) < 1e-12 and abs(t['scaleY'] - T.e) < 1e-12
                       and abs(dx - c0) < 1e-6 and abs(dy - r0) < 1e-6)
            covers = on_grid and c0 >= 0 and r0 >= 0 and c0 + W <= dim['width'] and r0 + H <= dim['height']
            row = dict(on_grid=bool(on_grid), covers=bool(covers),
                       margin=dict(left=c0, top=r0, right=dim['width'] - W - c0, bottom=dim['height'] - H - r0))
            if arr is not None and covers:
                g = SimpleNamespace(box_transform=Affine(t['scaleX'], 0, t['translateX'], 0, t['scaleY'], t['translateY']),
                                    width=dim['width'], height=dim['height'])
                e = fetch(ee.Image(aid).select('ntl').unmask(-1), g, ['ntl'], 'float64')[0]
                inner = e[r0:r0 + H, c0:c0 + W]
                fin = np.isfinite(arr)
                edge = np.ones(e.shape, bool); edge[r0:r0 + H, c0:c0 + W] = False
                row['pixels_differing'] = int((inner[fin] != arr[fin]).sum())
                row['nan_not_masked'] = int((inner[~fin] != -1).sum())
                row['margin_not_masked'] = int((e[edge] != -1).sum())
            rows[str(y)] = row
            ok &= row['covers'] and all(row.get(k, 0) == 0 for k in ('pixels_differing', 'nan_not_masked', 'margin_not_masked'))
        out[d.id] = rows
        print(d.id, 'on the COG grid and covering it', all(r['covers'] for r in rows.values()),
              'margins', sorted({tuple(r['margin'].values()) for r in rows.values()}),
              'pixel checks', {y: (r['pixels_differing'], r['nan_not_masked'], r['margin_not_masked'])
                               for y, r in rows.items() if 'pixels_differing' in r}, flush=True)
    rep['assets_vs_cogs'] = out
    rep['assets_vs_cogs_all_equal'] = bool(ok)
    RESULT.write_text(json.dumps(rep, indent=1, sort_keys=True))
    print('ASSETS = COGS' if ok else 'ASSETS != COGS')
    return ok


def acl():
    """The project folder, ntl4bolivia/rh and its four collections readable by all Earth Engine users (the
    public assets). The images inherit their collection's permissions: Earth Engine keeps no ACL on an
    image inside a collection (getIamPolicy refuses it), so each collection must also hold its 33 images."""
    n, bad = 0, []
    for aid in [OUT_ROOT, ASSETS] + [f'{ASSETS}/{d.id}' for d in RH]:
        n += 1
        if not ee.data.getAssetAcl(aid).get('all_users_can_read'):
            bad.append(aid)
    sizes = {d.id: len(ee.data.listAssets({'parent': f'{ASSETS}/{d.id}'}).get('assets', [])) for d in RH}
    short = {k: v for k, v in sizes.items() if v != 33}
    print('folders and collections checked', n, 'not public', len(bad), bad[:3], '| images per collection', sizes)
    return not bad and not short


MONTHLY_SAMPLE = ['1992-04', '2000-09', '2011-12', '2012-03', '2012-04', '2014-01', '2016-12', '2017-01', '2020-04', '2024-12']
MCACHE = HERE.parent / 'work' / 'ee_rh_monthly'          # local (work/ is not committed)


def check_monthly():
    """The monthly reharmonized images in Earth Engine = the monthly panel's headlines, on MONTHLY_SAMPLE."""
    from registry import MDS
    d = MDS['viirs-like-monthly-reharmonized']
    r = json.loads((HERE.parent / 'reharmonize' / 'results' / 'viirs_like_monthly.json').read_text())['results']
    c0, F = r['c0'], r['floor']
    P, gids = panel(d)
    g = GRIDS[d.series.stats_key]
    lab = ee.Image(f'{LABELS}/units_{g.key}').select('unit')
    force = '--force' in sys.argv

    def one_m(w, t):
        path = MCACHE / f'{d.series.key}-reharmonized-{w}' / f'{t}.json'
        if path.exists() and not force:
            return json.loads(path.read_text())
        y, m = int(t[:4]), int(t[5:])
        pt = P[P.period == t].set_index('geo_id')
        x = light('viirs-like', y, m)
        if t < d.series.era2[0]:
            arr = ee.Image(ee.Array([float(v) for v in np.exp(pt[f'link_ln_{w}']).reindex(gids)]))
            img = x.multiply(arr.arrayGet(lab.subtract(1).max(0)).toDouble().updateMask(lab.gt(0)))
        else:
            if t >= '2017-01':
                x = x.subtract(c0).max(0).where(x.lte(0), 0)
            img = x.where(x.lt(F), 0).updateMask(lab.gt(0))
        img = img.rename('ntl')
        if w == 'mean':
            img = img.updateMask(land('viirs-like', y))
            res = reduce(ee.Image.cat([ee.Image.constant(1).toDouble().rename('all'), img]), UNW_REDUCER, 'viirs-like')
            key = 'ntl_mean'
        else:
            pop = ee.Image(f'{AUX}/pop2024_{g.key}').select('pop')
            res = reduce(ee.Image.cat([img, pop.rename('w')]), PW_REDUCER, 'viirs-like')
            key = 'mean'
        out = {'dataset': d.id, 'family': w, 'period': t, 'values': {x_: (res[x_].get(key) if x_ in res else None) for x_ in gids}}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(out, indent=0, sort_keys=True))
        return out

    rows = {}
    with ThreadPoolExecutor(6) as ex:
        futs = {ex.submit(one_m, w, t): (w, t) for w in ('mean', 'pw') for t in MONTHLY_SAMPLE}
        for f in as_completed(futs):
            w, t = futs[f]
            o = f.result()
            loc = P[P.period == t].set_index('geo_id')[f'ntl_{w}_rh']
            e = pd.Series(o['values'], dtype=float).reindex(loc.index)
            both = e.notna() & loc.notna()
            diff = (e[both] - loc[both]).abs() / np.maximum(loc[both].abs(), 1.0)
            rows[(w, t)] = dict(n=int(both.sum()), ee_only=int((e.notna() & loc.isna()).sum()),
                                local_only=int((e.isna() & loc.notna()).sum()), max_rel=float(diff.max()) if len(diff) else 0.0)
    rep = json.loads(RESULT.read_text()) if RESULT.exists() else {}
    rep['monthly_images'] = {f'{d.series.key}-reharmonized-{w}': {t: rows[(w, t)] for t in MONTHLY_SAMPLE} for w in ('mean', 'pw')}
    ok = all(r['max_rel'] <= TOL and r['ee_only'] == 0 and r['local_only'] == 0 for r in rows.values())
    rep['monthly_images_all_equal'] = ok
    RESULT.write_text(json.dumps(rep, indent=1, sort_keys=True))
    worst = max(rows.items(), key=lambda kv: kv[1]['max_rel'])
    print('monthly: checked', len(rows), 'family-months; worst', worst[0], worst[1], '; ALL EQUAL' if ok else '; NOT EQUAL')
    return ok


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'check-monthly':
        sys.exit(0 if check_monthly() else 1)
    if cmd == 'check':
        sys.exit(0 if check('image') else 1)
    if cmd == 'check-assets':
        sys.exit(0 if check('asset') else 1)
    if cmd == 'compare-cogs':
        sys.exit(0 if compare_cogs() else 1)
    if cmd == 'acl':
        sys.exit(0 if acl() else 1)
    {'export': export, 'status': status}[cmd]()
