"""Municipal counts from an INE Bolivia REDATAM 7 census base (the '343 Municipios' re-tabulations).

Why this exists: the CRAN package redatamx 1.3.0 crashes (segfault / bad_array_new_length) on these
bases on macOS, so this script reads the three file types it needs directly, with numpy only:
  *.ptr  little-endian int32 cumulative child counts (entry k = first child record of parent k)
  LNG    little-endian int32 values, one per record
  PCK    bit-packed integers: little-endian 32-bit words, values read from the most significant bit
The layout was VERIFIED against the base's own record report (ReporteDescarga.xls): decoding the 2001
electricity variable V15 gives exactly the report's 312,749 not-applicable cases, and the person
pointer ends at the census total 8,274,325.

Usage: python redatam_counts.py <baser dir> <year> <out.csv>
The (file, bits, code) map for each year is in SPEC below; it was read from the base's .dicX.
"""
import sys
from pathlib import Path

import numpy as np

SPEC = {
    # munic redcoden (LNG), munic->dwelling ptr, dwelling->person ptr, electricity (PCK file, bits, yes, no, NA)
    # 2001 V15 "Usa energia electrica para alumbrar": 5 SI, 6 NO (4 = not applicable)
    2001: dict(red='cen2001_munic_redcoden.rbf', vptr='cen2001006.ptr', pptr='cen2001007.ptr',
               elec=('cen2001021.rbf', 3), cats={'hh_elec_yes': [5], 'hh_elec_no': [6]}),
    # 2012 P11 "De donde proviene la energia electrica": 1 public grid, 2 own generator, 3 solar panel,
    # 4 other, 5 none
    2012: dict(red='cen2012_munic_redcoden.rbf', vptr='cen2012005.ptr', pptr='cen2012006.ptr',
               elec=('cen2012019.rbf', 3), cats={'hh_grid': [1], 'hh_generator': [2], 'hh_solar': [3],
                                                 'hh_other': [4], 'hh_none': [5]}),
}


def unpack(fn, bits, n):
    raw = np.fromfile(fn, dtype='<u4')
    b = np.unpackbits(raw.view(np.uint8).reshape(-1, 4)[:, ::-1], axis=1, bitorder='big').reshape(-1)
    v = b[:n * bits].reshape(n, bits)
    return (v * (1 << np.arange(bits - 1, -1, -1))).sum(1)


def main(base, year, out):
    s = SPEC[year]
    base = Path(base)
    red = np.fromfile(base / s['red'], dtype='<i4')
    vptr = np.fromfile(base / s['vptr'], dtype='<i4')
    pptr = np.fromfile(base / s['pptr'], dtype='<i4')
    assert len(vptr) == len(red) + 1 and vptr[0] == 0 and pptr[0] == 0 and len(pptr) == vptr[-1] + 1
    n_dw = int(vptr[-1])
    elec = unpack(base / s['elec'][0], s['elec'][1], n_dw)
    mun_of_dw = np.repeat(np.arange(len(red)), np.diff(vptr))
    persons = np.add.reduceat(np.diff(pptr), vptr[:-1])          # persons per municipality
    cols = {c: np.bincount(mun_of_dw, weights=np.isin(elec, codes), minlength=len(red)).astype(int)
            for c, codes in s['cats'].items()}
    total = sum(cols.values())                                  # dwellings that answered the question
    rows = ['ine_mun_id,pop_total,' + ','.join(cols) + ',hh_total']
    for k in range(len(red)):
        rows.append(f'{int(red[k]):06d},{int(persons[k])},' + ','.join(str(v[k]) for v in cols.values())
                    + f',{total[k]}')
    Path(out).write_text('\n'.join(rows) + '\n')
    allc = [c for codes in s['cats'].values() for c in codes]
    u, c = np.unique(elec[~np.isin(elec, allc)], return_counts=True)
    print(f'{year}: {len(red)} units, persons {int(persons.sum()):,}, dwellings {n_dw:,}, '
          + ', '.join(f'{k} {v.sum():,}' for k, v in cols.items())
          + f'; codes outside the map: {dict(zip(u.tolist(), c.tolist()))}')


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
