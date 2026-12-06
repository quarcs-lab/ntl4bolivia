"""Check datasets/<id>/data/panel.dta against panel.csv and the dictionary, for the six datasets (a monthly one
also: ym = Stata's monthly date of year and month; its rows are keyed by geo_id and period).

    uv run python stata/check_panel_dta.py

For each dataset: the same unit-years; every column of panel.csv present with the same values (text
equal; numbers exactly equal, missing where the CSV is empty); mun_id = the INE code as a number;
variable labels, value labels and the dataset label as pipelines/docs/variables.yaml renders them; the
codebook PDF present. Prints one line per dataset and exits 1 on any failure.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'docs')]
from registry import ALL_DS  # noqa: E402
from variables import dta_entries, value_label  # noqa: E402

TEXT = ['geo_id', 'ine_mun_id', 'mun_name', 'dept']


def check(d):
    fails = []
    path = d.folder / 'data' / 'panel.dta'
    with pd.io.stata.StataReader(path) as r:
        T = r.read(convert_categoricals=False, convert_dates=False)
        vlab = r.variable_labels()
        vals = r.value_labels()
        dlab = r.data_label
        ver = r._format_version
    TEXT = ['geo_id', 'ine_mun_id', 'mun_name', 'dept'] + (['period'] if d.monthly else [])
    key = ['geo_id', 'period'] if d.monthly else ['geo_id', 'year']
    C = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={c: str for c in TEXT}, keep_default_na=False, na_values=[''])
    for c in TEXT:
        C[c] = C[c].fillna('')
    if ver != 118:
        fails.append(f'format {ver}, not 118')
    if list(T.columns) != ['mun_id'] + (['ym'] if d.monthly else []) + list(C.columns):
        fails.append('columns differ from panel.csv')
    M = C.merge(T, on=key, suffixes=('', '_dta'), how='outer', indicator=True)
    if (M._merge != 'both').any() or len(M) != len(C):
        fails.append('unit-years differ')
    for c in C.columns:
        if c in key:
            continue
        a, b = M[c], M[f'{c}_dta']
        if c in TEXT:
            ok = (a.astype(str) == b.astype(str)).all()
        else:
            a, b = a.to_numpy(float), b.to_numpy(float)
            ok = np.array_equal(np.isnan(a), np.isnan(b)) and np.array_equal(a[~np.isnan(a)], b[~np.isnan(b)])
        if not ok:
            fails.append(f'values of {c} differ')
    if not (M.mun_id.astype(np.int64) == M.ine_mun_id.astype(np.int64)).all():
        fails.append('mun_id is not the INE code')
    if d.monthly and not (M.ym.astype(np.int64) == (M.year.astype(np.int64) - 1960) * 12 + M.month.astype(np.int64) - 1).all():
        fails.append('ym is not ym(year, month)')
    for v in dta_entries(d):
        want = v['label']
        if vlab.get(v['name']) != want:
            fails.append(f'label of {v["name"]}')
        name, vl = value_label(v, d.series.key)
        if vl and vals.get(name) != vl:
            fails.append(f'value label {name}')
    if dlab != f'NTL4Bolivia {d.version}: {d.title}':
        fails.append('dataset label')
    if not (d.folder / 'data' / 'codebook.pdf').exists():
        fails.append('codebook.pdf missing')
    return fails


def main():
    bad = 0
    res = {}
    for d in ALL_DS.values():
        f = check(d)
        bad += bool(f)
        res[d.id] = {'ok': not f, 'failures': f}
        print(d.id, 'OK' if not f else f'FAIL: {f}', flush=True)
    out = HERE / 'results' / 'check_panel_dta.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({'results': res}, indent=1) + '\n')
    print('ALL OK' if not bad else f'{bad} dataset(s) failed')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
