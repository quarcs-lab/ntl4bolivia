"""Upload the unit-label rasters to Earth Engine (through Cloud Storage) and open the project's
NTL4Bolivia assets to public reading.

The reharmonized datasets are built in Earth Engine from the source assets, constants and per-unit
tables (ee/reharmonized_ee.py). Painting a unit's link onto its pixels needs a raster that labels each
light pixel with its unit exactly as Earth Engine's reduceRegions counts it: datasets/_shared/rasters/
units_ee_{15s,30s}.tif (GDAL labels plus Earth Engine's exceptions; ee/membership.py write_ee_labels). Those two rasters
are the only uploads.

    uv run python ee/upload.py bucket     create gs://<project>-ntl4bolivia (once)
    uv run python ee/upload.py labels     upload units_ee_{15s,30s}.tif and ingest them as assets
    uv run python ee/upload.py status     ingestion tasks
    uv run python ee/upload.py public     every asset under .../ntl4bolivia readable by anyone
    uv run python ee/upload.py check      the ingested labels equal the local rasters, pixel for pixel

Credentials: Earth Engine's own (earthengine authenticate; they carry the Cloud Storage scope).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE)]
from auth import OUT_ROOT, PROJECT, init  # noqa: E402
from grid import GRIDS, REPO  # noqa: E402

ee = init()
BUCKET = f'{PROJECT}-ntl4bolivia'
SHARED = REPO / 'datasets' / '_shared' / 'rasters'
LABELS = f'{OUT_ROOT}/units'
TASKS = HERE / 'tasks_upload.json'


def storage_client():
    from google.cloud import storage
    return storage.Client(project=PROJECT, credentials=ee.data.get_persistent_credentials())


def bucket():
    c = storage_client()
    b = c.lookup_bucket(BUCKET)
    if b is None:
        b = c.create_bucket(BUCKET, location='US')
        b.iam_configuration.uniform_bucket_level_access_enabled = True
        b.patch()
    # with uniform access the legacy bucket roles carry no storage.objects.get: Earth Engine reads the
    # files with the caller's credentials, so the project's owners need object read
    pol = b.get_iam_policy(requested_policy_version=3)
    member = f'projectOwner:{PROJECT}'
    if not any(r['role'] == 'roles/storage.objectViewer' and member in r['members'] for r in pol.bindings):
        pol.bindings.append({'role': 'roles/storage.objectViewer', 'members': {member}})
        b.set_iam_policy(pol)
    print('bucket', b.name, b.location, 'object read for', member)


def labels():
    c = storage_client()
    b = c.bucket(BUCKET)
    try:
        ee.data.createAsset({'type': 'FOLDER'}, LABELS)
    except ee.EEException:
        pass
    ids = {}
    for g in GRIDS.values():
        name = f'units_ee_{g.key}.tif'
        b.blob(f'labels/{name}').upload_from_filename(str(SHARED / name))
        asset = f'{LABELS}/units_{g.key}'
        try:
            ee.data.deleteAsset(asset)
        except ee.EEException:
            pass
        req = {'name': asset,
               'tilesets': [{'sources': [{'uris': [f'gs://{BUCKET}/labels/{name}']}]}],
               'bands': [{'id': 'unit', 'pyramidingPolicy': 'MODE'}],
               'pyramidingPolicy': 'MODE',
               'properties': {'meaning': 'unit index 1..343 in geo_id order (0 = no unit), as Earth Engine counts '
                                         'pixel membership (GDAL centre labels + exceptions, ee/membership.py)'}}
        tid = ee.data.newTaskId()[0]
        ee.data.startIngestion(tid, req, allow_overwrite=True)
        ids[g.key] = tid
    TASKS.write_text(json.dumps(ids, indent=1))
    print(ids)


def status():
    """Ingestions are operations (getTaskStatus reports UNKNOWN for them): the latest one per asset."""
    seen = set()
    for o in ee.data.listOperations():
        m = o.get('metadata', {})
        if m.get('type') != 'INGEST_IMAGE' or LABELS not in m.get('description', ''):
            continue
        d = m['description']
        if d in seen:
            continue
        seen.add(d)
        print(m['state'], d, o.get('error', {}).get('message', ''))


def public():
    def walk(folder):
        for a in ee.data.listAssets({'parent': folder}).get('assets', []):
            yield a['id']
            if a['type'] == 'FOLDER':
                yield from walk(a['id'])
    n = 0
    for aid in [OUT_ROOT] + list(walk(OUT_ROOT)):
        ee.data.setAssetAcl(aid, json.dumps({'all_users_can_read': True}))
        n += 1
    print('public:', n, 'assets and folders')


def check():
    import numpy as np
    import rasterio
    sys.path.insert(0, str(HERE))
    from aux_rasters import fetch
    for series, g in GRIDS.items():
        e = fetch(f'{LABELS}/units_{g.key}', g, ['unit'], 'uint16')[0]
        with rasterio.open(SHARED / f'units_ee_{g.key}.tif') as r:
            loc = r.read(1)
        print(g.key, 'pixels differing:', int((e != loc).sum()), 'of', loc.size)


if __name__ == '__main__':
    {'bucket': bucket, 'labels': labels, 'status': status, 'public': public, 'check': check}[sys.argv[1]]()
