"""Compares a regenerated file with the shipped one, for tools/replicate_downstream.sh.

    python tools/compare_outputs.py SHIPPED REGENERATED

Prints one line and exits 0 when the files are byte-identical, or when they are tables whose cells
agree: text cells exactly, numeric cells to 1e-12 relative (the round-trip precision of a CSV double).
Exits 1 otherwise, naming the worst columns. A .dta is compared as a table; any other non-CSV file is
compared by bytes only.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REL_TOL = 1e-12


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    p = Path(p)
    if p.suffix == '.dta':
        return pd.read_stata(p, convert_dates=False, convert_categoricals=False)
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def main(a, b):
    name = Path(a).name
    if sha(a) == sha(b):
        print(f'IDENTICAL (bytes)       {name}')
        return 0
    if Path(a).suffix not in ('.csv', '.dta'):
        print(f'DIFFERENT (bytes)       {name}  (not a table; compare by eye)')
        return 1
    x, y = read(a), read(b)
    if list(x.columns) != list(y.columns) or len(x) != len(y):
        print(f'DIFFERENT (shape)       {name}: {x.shape} vs {y.shape}; '
              f'columns only in one: {sorted(set(x.columns) ^ set(y.columns))}')
        return 1
    worst = []
    for c in x.columns:
        xs, ys = x[c], y[c]
        if (xs.astype(str) == ys.astype(str)).all():
            continue
        xn, yn = pd.to_numeric(xs.replace('', np.nan), errors='coerce'), pd.to_numeric(ys.replace('', np.nan), errors='coerce')
        if xn.isna().equals(yn.isna()) and xn.notna().any() and (xn.isna() == xs.replace('', np.nan).isna()).all():
            rel = ((xn - yn).abs() / np.maximum(xn.abs(), yn.abs()).replace(0, 1)).max()
            if rel <= REL_TOL:
                continue
            worst.append((c, f'max rel diff {rel:.2e}'))
        else:
            n = int((xs.astype(str) != ys.astype(str)).sum())
            worst.append((c, f'{n} text cells differ'))
    if not worst:
        print(f'EQUAL (values, ≤{REL_TOL:g}) {name}  (bytes differ: formatting or row order)')
        return 0
    print(f'DIFFERENT (values)      {name}: ' + '; '.join(f'{c}: {w}' for c, w in worst[:8]))
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
