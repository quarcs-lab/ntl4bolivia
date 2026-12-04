"""Household assets and housing conditions per municipality from INE's 343-unit REDATAM bases (v3.0).

Reads the 2001 and 2012 "343 Municipios" census bases directly, as `redatam_counts.py` does (whose
verified bit unpacker this script imports), and writes one row per municipality with the number of
households and the number holding each item. The bit width and file of every variable are read from
the base's own `.dicX` dictionary, never typed in: `.wxp` sizes are NOT widths (measured, 2026-12-02).

Universes (the same as the electricity benchmark in `build_bolivia343_benchmarks.py`):
  2001: households = dwellings whose V15 (electricity) was answered (codes 5/6). The asset variables
        V201-V208 code 1 = has, 0 = not applicable OR does not have, so shares are computed INSIDE
        that universe, where 0 means "does not have".
  2012: households = dwellings whose P11 (electricity source) was answered (codes 1-5). Assets are
        1 = yes, 2 = no.

Usage: python redatam_households.py <baser dir> <year> <out.csv>
Author: Carlos Mendez (Nagoya University), 2026 — v3.0 audit tooling.
"""
import sys
from pathlib import Path

try:                                    # the .dicX is downloaded data: parse it defensively
    from defusedxml import ElementTree as ET
except ImportError:                     # stdlib fallback, guarded against DTD / entity declarations
    import xml.etree.ElementTree as ET

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from redatam_counts import unpack  # noqa: E402  (the verified bit unpacker)

BASES = {
    2001: dict(dic='cen2001_mun.dicX', red='cen2001_munic_redcoden.rbf', vptr='cen2001006.ptr',
               pptr='cen2001007.ptr', universe=('V15', [5, 6])),
    2012: dict(dic='cen2012_343.dicX', red='cen2012_munic_redcoden.rbf', vptr='cen2012005.ptr',
               pptr='cen2012006.ptr', universe=('P11', [1, 2, 3, 4, 5])),
}

# item -> (variable, codes counted as "has"), per census. Items missing from a census are simply absent.
ITEMS = {
    2001: {
        'radio': ('V201', [1]), 'tv': ('V202', [1]), 'bicycle': ('V203', [1]), 'motorcycle': ('V204', [1]),
        'vehicle': ('V205', [1]), 'fridge': ('V206', [1]), 'phone': ('V207', [1]),
        'floor_earth': ('V09', [1]), 'walls_brick': ('V06', [1]), 'roof_straw': ('V08', [4]),
        'water_network': ('V10', [1]), 'water_inside': ('V11', [6]),
        'toilet': ('V12', [1]), 'sewer': ('V14', [1]), 'sewer_septic': ('V14', [1, 2]),
        'cook_gas_elec': ('V16', [4, 5]), 'cook_wood_dung': ('V16', [1, 2]), 'kitchen': ('V17', [7]),
        'owned': ('V21', [1]), 'urban': ('TURUR', [1]), 'electricity': ('V15', [5]),
    },
    2012: {
        'radio': ('P17A', [1]), 'tv': ('P17B', [1]), 'computer': ('P17C', [1]), 'internet': ('P17D', [1]),
        'phone': ('P17E', [1]), 'vehicle': ('P18A', [1]), 'bicycle': ('P18B', [1]),
        'motorcycle': ('P18C', [1]),
        'floor_earth': ('P06', [1]), 'walls_brick': ('P03', [1]), 'roof_straw': ('P05', [4]),
        'water_network': ('P07', [1]), 'water_inside': ('P08', [1]),
        'toilet': ('P09', [1, 2]), 'sewer': ('P10', [1]), 'sewer_septic': ('P10', [1, 2]),
        'cook_gas_elec': ('P12', [1, 2, 3]), 'cook_wood_dung': ('P12', [5, 6]), 'kitchen': ('P13', [1]),
        'owned': ('P19', [1]), 'urban': ('URBRUR', [1]), 'electricity': ('P11', [1, 2, 3, 4]),
    },
}
# Crowding: persons per bedroom > 3 (UN-Habitat's overcrowding line); bedrooms 2001 V19, 2012 P15.
BEDROOMS = {2001: 'V19', 2012: 'P15'}


def dictionary(path):
    """{variable: (rbf file name, bits, notappl, missing)} for the dwelling entity."""
    txt = Path(path).read_bytes().decode('utf-8').split('?>', 1)[1]
    if '<!DOCTYPE' in txt or '<!ENTITY' in txt:
        raise ValueError(f'{path}: DTD or entity declarations are not expected in a REDATAM dictionary')
    root = ET.fromstring(txt)
    viv = [e for e in root.iter('entity') if e.findtext('name') == 'VIVIENDA'][0]
    sub = {id(v) for e in viv.iter('entity') if e is not viv for v in e.iter('variable')}
    out = {}
    for v in viv.iter('variable'):
        if id(v) in sub:
            continue
        assert v.findtext('varDicChoice/datasetType') == 'PCK', v.findtext('name')
        out[v.findtext('name')] = (v.findtext('filename').split('\\')[-1],
                                   int(v.findtext('varDicChoice/datasetSize')),
                                   int(v.findtext('notappl')), int(v.findtext('missing')))
    return out


def main(base, year, out):
    s = BASES[year]
    base = Path(base)
    dic = dictionary(base / s['dic'])
    red = np.fromfile(base / s['red'], dtype='<i4')
    vptr = np.fromfile(base / s['vptr'], dtype='<i4')
    pptr = np.fromfile(base / s['pptr'], dtype='<i4')
    assert len(vptr) == len(red) + 1 and vptr[0] == 0 and pptr[0] == 0 and len(pptr) == vptr[-1] + 1
    n_dw = int(vptr[-1])
    mun = np.repeat(np.arange(len(red)), np.diff(vptr))
    persons = np.diff(pptr)                                   # persons per dwelling record

    def var(name):
        f, bits, _, _ = dic[name]
        return unpack(base / f, bits, n_dw)

    uvar, ucodes = s['universe']
    hh = np.isin(var(uvar), ucodes)
    cols = {'hh_total': hh}
    for item, (name, codes) in ITEMS[year].items():
        cols[item] = hh & np.isin(var(name), codes)
    bed = var(BEDROOMS[year]).astype(float)
    bed_ok = hh & (bed >= 1) & (bed <= 8)                    # codes 1-8 (8 = eight or more)
    cols['crowding_known'] = bed_ok
    cols['overcrowded'] = bed_ok & (persons > 3 * np.where(bed_ok, bed, 1))
    cols['persons_hh'] = np.where(hh, persons, 0)
    rows = ['ine_mun_id,' + ','.join(cols)]
    agg = {c: np.bincount(mun, weights=v.astype(float), minlength=len(red)) for c, v in cols.items()}
    for k in range(len(red)):
        rows.append(f'{int(red[k]):06d},' + ','.join(str(int(round(agg[c][k]))) for c in cols))
    Path(out).write_text('\n'.join(rows) + '\n')
    tot = agg['hh_total'].sum()
    print(f'{year}: {len(red)} units, {n_dw:,} dwelling records, {int(tot):,} households; national shares: '
          + ', '.join(f'{c} {agg[c].sum() / tot:.3f}' for c in cols if c not in ('hh_total', 'persons_hh')))


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
