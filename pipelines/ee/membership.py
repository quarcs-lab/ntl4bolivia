"""Earth Engine's pixel membership of the 343 units, on both light grids.

The panels are reduced in Earth Engine with reduceRegions over the boundary asset, where a pixel
belongs to a unit if its centre falls inside it (unweighted reducers). Earth Engine rasterizes the
polygons with a sub-metre tolerance, so a few pixels whose centres lie within about half a metre of
an edge are assigned differently than by an exact point-in-polygon test (probe P1). To make the
local twin identical by construction, membership is defined as:

    the exact pixel-centre label raster (GDAL, all_touched=False), datasets/_shared/rasters/units_<grid>.tif
    + the exceptions where Earth Engine's own pixel set differs, datasets/_shared/membership/ee_exceptions_<grid>.csv

The exceptions are read from Earth Engine itself (reduceRegion with toList) for every unit whose
fingerprint differs. A pixel can be in two units or in none under Earth Engine's rule; the table
keeps that as Earth Engine has it. Output also: membership/summary.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'lib'), str(HERE), str(HERE / 'probes')]
from grid import GRIDS, REPO  # noqa: E402
from p1_membership import ee_fp, ee_pixels, local_fp  # noqa: E402
from units import labels, units  # noqa: E402

SHARED = REPO / 'datasets' / '_shared'


def write_labels(series):
    g = GRIDS[series]
    lab = labels(series).astype('uint16')
    path = SHARED / 'rasters' / f'units_{g.key}.tif'
    prof = dict(driver='COG', width=g.width, height=g.height, count=1, dtype='uint16', crs='EPSG:4326',
                transform=g.box_transform, compress='DEFLATE', blocksize=512, overviews='NONE')
    with rasterio.open(path, 'w', **prof) as dst:
        dst.write(lab, 1)
        dst.update_tags(1, meaning='unit index 1..343 in geo_id order (datasets/_shared/units.csv); 0 = outside',
                        rule='pixel centre inside the polygon (GDAL rasterize, all_touched=False)')
    return lab


def write_ee_labels(series):
    """units_ee_<grid>.tif: each light pixel labelled with the unit Earth Engine counts it in (the GDAL
    labels with the exceptions applied). No pixel is in two units (summary.json), so one label each.
    Uploaded to Earth Engine to paint per-unit values (ee/upload.py)."""
    from members import pairs
    g = GRIDS[series]
    u, f = pairs(series)
    assert len(np.unique(f)) == len(f), 'a pixel in two units'
    lab = np.zeros(g.width * g.height, 'uint16'); lab[f] = u + 1
    lab = lab.reshape(g.height, g.width)
    path = SHARED / 'rasters' / f'units_ee_{g.key}.tif'
    prof = dict(driver='COG', width=g.width, height=g.height, count=1, dtype='uint16', crs='EPSG:4326',
                transform=g.box_transform, compress='DEFLATE', blocksize=512, overviews='NONE')
    with rasterio.open(path, 'w', **prof) as dst:
        dst.write(lab, 1)
        dst.update_tags(1, meaning='unit index 1..343 in geo_id order (datasets/_shared/units.csv); 0 = outside',
                        rule="Earth Engine's membership: pixel centre inside (GDAL) plus ee_exceptions_<grid>.csv")
    return lab


def main():
    U = units()
    summary = {}
    for series, g in GRIDS.items():
        lab = write_labels(series)
        L, E = local_fp(series), ee_fp(series, False)
        bad = np.where(np.abs(E - L).max(axis=1) > 0)[0]
        rows = []
        for i in bad:
            gid = U.geo_id[i]
            S_ee = ee_pixels(series, gid)
            rr, cc = np.where(lab == i + 1)
            S_lo = set(zip(rr.tolist(), cc.tolist()))
            rows += [(gid, int(r), int(c), 1) for r, c in sorted(S_ee - S_lo)]
            rows += [(gid, int(r), int(c), -1) for r, c in sorted(S_lo - S_ee)]
            print(series, gid, len(S_ee - S_lo), 'added,', len(S_lo - S_ee), 'dropped', flush=True)
        X = pd.DataFrame(rows, columns=['geo_id', 'row', 'col', 'change'])
        X.to_csv(SHARED / 'membership' / f'ee_exceptions_{g.key}.csv', index=False)
        # check: labels + exceptions reproduce Earth Engine's fingerprints exactly
        from members import fingerprint
        F = fingerprint(series)
        assert np.array_equal(F, E), 'exceptions do not reproduce Earth Engine'
        from members import pairs
        _, f = pairs(series)
        times = np.bincount(f, minlength=lab.size)
        exact_in = (lab > 0).ravel()
        summary[g.key] = {'units_differing': int(len(bad)), 'pixels_added': int((X.change == 1).sum()),
                          'pixels_dropped': int((X.change == -1).sum()), 'pixels_total_ee': int(E[:, 0].sum()),
                          'pixels_total_exact': int(L[:, 0].sum()),
                          # pixels Earth Engine counts in two units, and pixels inside Bolivia it counts in none
                          'pixels_in_two_units_ee': int((times >= 2).sum()),
                          'pixels_in_no_unit_ee': int((exact_in & (times == 0)).sum()),
                          'pixels_moved_to_another_unit': int(len(set(map(tuple, X[X.change == 1][['row', 'col']].to_numpy()))
                                                                  & set(map(tuple, X[X.change == -1][['row', 'col']].to_numpy())))),
                          'fingerprints_reproduced': True}
    (SHARED / 'membership' / 'summary.json').write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
