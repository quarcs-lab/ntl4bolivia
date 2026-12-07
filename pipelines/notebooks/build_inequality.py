"""Builds, executes and exports datasets/<id>/notebooks/inequality.ipynb (and .html), for the six datasets (2.2):
the inequality statistics of the dataset (INEQUALITY.md) at a glance: the catalogue, the electrification margin,
the median unit over time, Bolivia's Theil T within and between units, and (reharmonized) where the statistics equal
the original dataset's.

    cd pipelines && unset VIRTUAL_ENV
    uv run python notebooks/build_inequality.py --all
    uv run python notebooks/build_inequality.py --dataset viirs-like-monthly-original

The text is rendered by inequality_text.py from datasets/<id>/validation/inequality_summary.json (this notebook's
own file: notebook_summary.json belongs to the other notebooks); no number is typed by hand. Colours: within units
blue #257de0, between units orange #f47230 (site/DESIGN.md §6).
"""
import argparse
import json
import time

import nbformat as nbf

from inequality_text import render
from nbbuild import REPO, Book, assert_clean, execute, export_html, fill
from registry import ALL_DS

SETUP = r'''
# Setup. The notebook finds the repository from its own folder (datasets/<id>/notebooks/) and reads the dataset
# that folder names. Every number the text quotes is stored in S and written to ../validation/inequality_summary.json
# by the last cell.
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings('ignore')
HERE = Path.cwd()
REPO = HERE.parents[2]
assert HERE.name == 'notebooks' and (REPO / 'pipelines' / 'registry.py').exists(), 'run from datasets/<id>/notebooks/'
sys.path[:0] = [str(REPO / 'pipelines'), str(REPO / 'pipelines' / 'notebooks')]

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display
import nbstats as ns
from registry import ALL_DS, STATS

DATASET = HERE.parent.name
assert DATASET == '{{dataset}}'
pd.set_option('display.width', 200); pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', ns.fmt_float); pd.set_option('display.max_rows', 80)
plt.rcParams.update({'figure.dpi': 80, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10,
                     'axes.labelsize': 9, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8})
BLUE, ORANGE, GREY = '#257de0', '#f47230', '#7f7f7f'

d = ALL_DS[DATASET]
s = d.series
T = 'period' if d.monthly else 'year'
R = '_rh' if d.rh else ''
P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
A = pd.read_csv(d.folder / 'data' / 'aggregates.csv', dtype={'zone': str})
O = P if not d.rh else pd.read_csv(d.twin.folder / 'data' / 'panel.csv', dtype={'geo_id': str})   # pop_share_lit
IQ = [st for st in d.stats() if st.shape]
COL = {st.id: d.col(st) for st in IQ}
TIMES = sorted(P[T].unique())
LAST = TIMES[-1]
T4 = ['1992-12', '2011-12', '2013-12', '2024-12'] if d.monthly else [1993 if 1992 in s.partial_years else 1992, s.era1[1], s.era2[0] + (1 if s.era2[0] in s.partial_years else 0), 2024]
S = {'dataset': DATASET, 'kind': d.kind, 'monthly': d.monthly, 'n_statistics': len(IQ), 'last': LAST, 't4': T4,
     'seam': list(s.seam), 'statistics': [st.id for st in IQ]}
print(f'{d.title} ({DATASET}): {len(IQ)} inequality statistics; panel {P.shape[0]} rows')
'''

CATALOGUE = r'''
# 1. The catalogue. For each statistic: its view, the share of unit-periods missing, the share of units at one value
# in the last period, the median over units in four periods, and its rank correlation (Spearman) across units with the
# share of people in lit pixels (pop_share_lit; of the original dataset in a reharmonized one) in the last period.
VIEW = {'ntl': 'area', 'ntl_pw': 'people', 'ntl_lpp': 'light per person', 'nldi': 'people against light',
        'spatial': 'spatial', 'lpp': 'light per person', 'settle': 'between settlements'}
y = P[P[T] == LAST].set_index('geo_id')
lit = O[O[T] == LAST].set_index('geo_id').pop_share_lit.reindex(y.index)
rows = []
for st in IQ:
    c = COL[st.id]
    r = {'statistic': st.id, 'column': c, 'view': VIEW[st.view], 'missing': float(P[c].isna().mean()),
         'one value, last': float(y[c].fillna(-np.inf).value_counts().iloc[0] / len(y))}
    for t in T4:
        r[f'median {t}'] = float(P.loc[P[T] == t, c].median())
    ok = y[c].notna() & lit.notna()
    r['rho with pop_share_lit'] = float(y.loc[ok, c].rank().corr(lit[ok].rank()))
    rows.append(r)
CAT = pd.DataFrame(rows).set_index('statistic')
S['catalogue'] = CAT.reset_index().to_dict('records')
display(CAT)
'''

ELECTRIFICATION = r'''
# 2. The electrification margin, in the last period: the Gini of light among people against the share of people in
# lit pixels, over all residents (left) and over the lit only (right). One dot per unit.
pairs = [('ntl_pw_gini', 'all residents'), ('ntl_pw_gini_lit', 'the lit residents only')]
fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharex=True)
for ax, (k, lab) in zip(axes, pairs):
    v = y[COL[k]]
    ax.scatter(lit, v, s=10, color=BLUE, alpha=.6, lw=0)
    ax.set_xlabel('share of people in lit pixels (pop_share_lit)')
    ax.set_ylabel(COL[k])
    ax.set_title(f'{COL[k]}: {lab}, {LAST} (rho {CAT.loc[k, "rho with pop_share_lit"]:+.2f})')
    ax.grid(color='#e5e5e5', lw=.5)
fig.tight_layout()
plt.show()
S['rho'] = {k: float(CAT.loc[k, 'rho with pop_share_lit']) for k in CAT.index}
'''

OVERTIME = r'''
# 3. The median unit over time, with the band between the 25th and 75th percentiles over units, for the people and
# light-per-person Gini and the NLDI. The shaded band is the seam: values on its two sides come from different sensors.
show = [k for k in ('ntl_pw_gini', 'ntl_pw_gini_lit', 'ntl_lpp_gini', 'ntl_nldi') if k in COL]
x = pd.to_datetime(TIMES) if d.monthly else TIMES
fig, axes = plt.subplots(1, len(show), figsize=(3.4 * len(show), 2.8), sharey=True, squeeze=False)
med = {}
for ax, k in zip(axes.flat, show):
    g = P.groupby(T)[COL[k]]
    q = g.quantile([.25, .5, .75]).unstack().reindex(TIMES)
    lo, hi = (pd.to_datetime(s.seam[0]), pd.to_datetime(s.seam[1])) if d.monthly else s.seam
    ax.axvspan(lo, hi, color='#d62728', alpha=.08, lw=0)
    ax.fill_between(x, q[.25], q[.75], color=BLUE, alpha=.18, lw=0)
    ax.plot(x, q[.5], color=BLUE, lw=1.4)
    ax.set_title(COL[k], fontsize=9)
    ax.grid(axis='y', color='#e5e5e5', lw=.5)
    med[k] = {str(t): float(q.loc[t, .5]) for t in T4}
axes.flat[0].set_ylabel('median unit (band: 25th-75th percentile)')
fig.tight_layout()
plt.show()
S['median'] = med
'''

DECOMP = r'''
# 4. Bolivia's Theil T of each view, split into the part within units and the part between them (aggregates.csv,
# level 'nation'); the two parts add up to the total in every period.
N = A[A.level == 'nation'].set_index(T).reindex(TIMES)
views = [('ntl', 'land light'), ('ntl_pw', 'light among people'), ('ntl_lpp', 'light per person')]
fig, axes = plt.subplots(1, 3, figsize=(12, 3), squeeze=False)
dec, worst = {}, 0.0
for ax, (v, lab) in zip(axes.flat, views):
    wi, bt, tot = N[f'{v}_theil_within{R}'], N[f'{v}_theil_between{R}'], N[f'{v}_theil{R}']
    worst = max(worst, float((wi + bt - tot).abs().max()))
    ax.stackplot(x, wi, bt, colors=[BLUE, ORANGE], alpha=.85, labels=['within units', 'between units'], lw=0)
    ax.set_title(f'Theil T of {lab}, Bolivia', fontsize=9)
    ax.grid(axis='y', color='#e5e5e5', lw=.5)
    dec[v] = {str(t): {'within': float(wi[t]), 'between': float(bt[t]), 'total': float(tot[t])} for t in T4}
axes.flat[0].legend(loc='upper right')
fig.tight_layout()
plt.show()
print(f'within + between - total: at most {worst:.1e} (the files are rounded)')
S['decomposition'] = dec
S['decomposition_worst_sum'] = worst
D = A[(A.level == 'dept') & (A[T] == LAST)].set_index('name')
tab = pd.DataFrame({f'{v} total': D[f'{v}_theil{R}'] for v, _ in views} |
                   {f'{v} within share': D[f'{v}_theil_within{R}'] / D[f'{v}_theil{R}'] for v, _ in views})
display(tab.sort_values('ntl_pw total', ascending=False))
S['departments_last'] = tab.reset_index().to_dict('records')
'''

IDENTITY = r'''
# 5. Where this reharmonized dataset equals the original: in each period, the largest difference over units and
# inequality statistics between this dataset and the original (relative to max(|value|, 1)). Every index ignores scale,
# so it is 0 up to the files' rounding wherever each unit's image is the source times one factor.
PO = pd.read_csv(d.twin.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
m = P[['geo_id', T]].merge(PO, on=['geo_id', T], how='left')
diff = {}
for st in IQ:
    a, b = P[COL[st.id]].to_numpy(float), m[st.id].to_numpy(float)
    both = ~np.isnan(a) & ~np.isnan(b)
    e = np.zeros(len(a))
    e[both] = np.abs(a[both] - b[both]) / np.maximum(np.abs(b[both]), 1.0)
    e[np.isnan(a) != np.isnan(b)] = np.inf
    diff[st.id] = pd.Series(e).groupby(P[T].to_numpy()).max()
Dm = pd.DataFrame(diff)
per = Dm.max(axis=1)
same = [t for t in TIMES if per[t] <= (1e-5 if d.monthly else 1e-9)]
fig, ax = plt.subplots(figsize=(10, 2.6))
ax.semilogy(x, per.clip(lower=1e-17).reindex(TIMES), 'o', ms=3, color=BLUE)
ax.set_title('largest difference from the original dataset, over units and statistics')
ax.grid(color='#e5e5e5', lw=.5)
plt.show()
S['identity'] = {'equal_periods': [str(t) for t in same], 'n_equal': len(same), 'n_periods': len(TIMES),
                 'first_differs': str(next((t for t in TIMES if t not in same), None))}
print(f'equal to the original in {len(same)} of {len(TIMES)} periods')
'''

SAVE = r'''
path = d.folder / 'validation' / 'inequality_summary.json'
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(ns.jsonable(S), indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print('wrote', ns.rel(path))
'''


def build(d):
    b = Book()
    b.md('title')
    b.code(SETUP, dataset=d.id)
    b.md('catalogue')
    b.code(CATALOGUE)
    b.md('catalogue_after')
    b.md('electrification')
    b.code(ELECTRIFICATION)
    b.md('electrification_after')
    b.md('overtime')
    b.code(OVERTIME)
    b.md('overtime_after')
    b.md('decomposition')
    b.code(DECOMP)
    b.md('decomposition_after')
    if d.rh:
        b.md('identity')
        b.code(IDENTITY)
        b.md('identity_after')
    b.md('summary')
    b.code(SAVE)
    return b


def main():
    ap = argparse.ArgumentParser(description='Build, execute and export the inequality notebook of each dataset.')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--dataset', choices=sorted(ALL_DS))
    g.add_argument('--all', action='store_true')
    a = ap.parse_args()
    for i in (sorted(ALL_DS, key=lambda k: ALL_DS[k].order) if a.all else [a.dataset]):
        d = ALL_DS[i]
        out = d.folder / 'notebooks'
        out.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        nb = build(d).notebook()
        execute(nb, out)
        t1 = time.time()
        J = json.loads((d.folder / 'validation' / 'inequality_summary.json').read_text(encoding='utf-8'))
        fill(nb, render(d, J))
        ipynb, html = out / 'inequality.ipynb', out / 'inequality.html'
        nbf.write(nb, str(ipynb))
        export_html(nb, html)
        assert_clean(ipynb, html, d.folder / 'validation' / 'inequality_summary.json')
        print(f'{i}: inequality.ipynb executed in {t1 - t0:.0f} s; text and HTML in {time.time() - t1:.0f} s '
              f'-> {ipynb.relative_to(REPO)}', flush=True)


if __name__ == '__main__':
    main()
