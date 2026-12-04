"""Shared loaders for the 2026-12 audit checks (AUDIT_2026-12.md).

Every check reads a repository tree given by the environment variable AUDIT_ROOT (default: the
repository this folder sits in). Point it at a frozen copy to audit a given commit:

    AUDIT_ROOT=/path/to/copy uv run python a1_intervals.py

Nothing here imports the packages' own `harmonize/` code: the checks are re-implementations from the
method text, so that agreement is evidence and not a tautology. Results are written as JSON to
`results/` next to this file (or AUDIT_OUT).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('AUDIT_ROOT', HERE.parents[1])).resolve()
OUT = Path(os.environ.get('AUDIT_OUT', HERE / 'results')).resolve()
OUT.mkdir(parents=True, exist_ok=True)

# The audited packages sat at the repository root until NTL4Bolivia 2.0 moved them, unchanged, to legacy/.
PKG = ROOT / 'legacy' if (ROOT / 'legacy' / 'ntl-reharmonized-bolivia-adm3-viirs-like').is_dir() else ROOT
VL = PKG / 'ntl-reharmonized-bolivia-adm3-viirs-like'       # reharmonized VIIRS-like
DL = PKG / 'ntl-reharmonized-bolivia-adm3-dmsp-like'        # reharmonized DMSP-like
OVL = PKG / 'ntl-popweighted-bolivia-adm3-viirs-like' / 'viirs-like-via-bolivia343-boundaries'
ODL = PKG / 'ntl-popweighted-bolivia-adm3-dmsp-like' / 'dmsp-like-via-bolivia343-boundaries'
RASTERS = ROOT / 'rasters'
SEED = 20261202


def val(pkg: Path, step: str) -> dict:
    """results block of a step's validation JSON."""
    return json.loads((pkg / 'outputs' / 'validation' / f'{step}.json').read_text())['results']


def links(pkg: Path) -> pd.DataFrame:
    return pd.read_csv(pkg / 'outputs' / 'validation' / 'links.csv', dtype={'geo_id': str})


def rh_panel(pkg: Path) -> pd.DataFrame:
    name = 'ntl_reharmonized_bolivia343_panel.csv' if pkg == VL else 'ntl_reharmonized_dmsplike_bolivia343_panel.csv'
    return pd.read_csv(pkg / 'outputs' / 'panel' / name, dtype={'geo_id': str, 'ine_mun_id': str})


def work(pkg: Path, name: str, **kw) -> pd.DataFrame:
    return pd.read_csv(pkg / 'work' / name, dtype={'geo_id': str}, **kw)


def orig_panel(which: str) -> pd.DataFrame:
    d = OVL if which == 'viirs' else ODL
    f = 'ntl_popw_bolivia343_annual_panel_full.csv' if which == 'viirs' else 'ntl_popw_bolivia343_dmsplike_annual_panel_full.csv'
    return pd.read_csv(d / f, dtype={'geo_id': str, 'ine_mun_id': str}, low_memory=False)


def fifths_2011() -> pd.Series:
    """Brightness fifths as PREREGISTRATION defines them, re-derived: quintiles of the published
    VIIRS-like 2011 ntl_pw_mean, ties broken by order of geo_id."""
    p = orig_panel('viirs')
    s = p[p.year == 2011].set_index('geo_id').ntl_pw_mean.sort_index()
    r = s.rank(method='first')
    return pd.qcut(r, 5, labels=[1, 2, 3, 4, 5]).astype(int).rename('fifth')


def robust_var(e) -> float:
    e = np.asarray(e, float)
    e = e[np.isfinite(e)]
    return float((1.4826 * np.median(np.abs(e - np.median(e)))) ** 2)


def save(name: str, obj) -> Path:
    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return None if not np.isfinite(o) else float(o)
        if isinstance(o, np.ndarray):
            return [conv(x) for x in o.tolist()]
        if isinstance(o, dict):
            return {str(k): conv(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [conv(x) for x in o]
        if isinstance(o, float) and not np.isfinite(o):
            return None
        return o
    p = OUT / f'{name}.json'
    p.write_text(json.dumps(conv(obj), indent=1))
    return p
