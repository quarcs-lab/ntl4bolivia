"""Builds, executes and exports datasets/<id>/notebooks/statistics.ipynb (and .html): every statistic of a
dataset at a glance, for the four datasets.

    cd pipelines && unset VIRTUAL_ENV
    uv run python notebooks/build_overview.py --dataset viirs-like-reharmonized
    uv run python notebooks/build_overview.py --all

The notebook describes the zonal statistics of the dataset (registry.STATS) other than the inequality statistics
(kind 'inequality', 2.2: their own notebook is inequality.ipynb, built by build_inequality.py): the catalogue and the menu
rule's evidence, zeros over time, how differently the statistics rank the units, Bolivia's value of each over
time (data/aggregates.csv), and each statistic at the seam (the descriptive check of
pipelines/reharmonize/seam_stats.py, whose numbers it must reproduce). Only the plain mean and the PW mean were
evaluated; their notebooks are validation_<statistic>.ipynb and anomalies_<statistic>.ipynb. The text is
rendered by overview_text.py from datasets/<id>/validation/notebook_summary.json ('overview').
"""
from nbbuild import Book, main
from overview_text import render

SETUP = r'''
# Setup. The notebook finds the repository from its own folder (datasets/<id>/notebooks/) and reads the dataset
# that folder names. Every number the text quotes is stored in S and written to
# ../validation/notebook_summary.json ('overview') by the last cell.
import json
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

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
from registry import DS, MENU_RULE, MENU_V20, STATS, YEARS

DATASET = HERE.parent.name
assert DATASET == '{{dataset}}'
pd.set_option('display.width', 200); pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', ns.fmt_float); pd.set_option('display.max_rows', 80)
plt.rcParams.update({'figure.dpi': 80, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10,
                     'axes.labelsize': 9, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8})

d = DS[DATASET]
s = d.series
P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
A = pd.read_csv(d.folder / 'data' / 'aggregates.csv', dtype={'zone': str})
STATLIST = [st for st in d.stats() if st.kind != 'inequality']     # the inequality statistics: inequality.ipynb
COL = {st.id: d.col(st) for st in STATLIST}
MENU = [st.id for st in STATLIST if st.menu]
# sections 3-5 compare the statistics of the 2.0-2.2 menu (registry.MENU_V20): the evidence of the curated menu (D47)
CORE = [st.id for st in STATLIST if st.id in MENU_V20]
S = {'dataset': DATASET, 'kind': d.kind, 'series': s.key, 'n_statistics': len(STATLIST), 'menu': MENU, 'core': CORE,
     'menu_inequality': [st.id for st in d.stats() if st.kind == 'inequality' and st.menu],
     'n_inequality': sum(st.kind == 'inequality' for st in d.stats()),
     'evaluated': [st.id for st in STATLIST if st.evaluated], 'seam': list(s.seam), 'era1': list(s.era1),
     'era2': list(s.era2), 'unit': s.unit, 'first_year': YEARS[0], 'last_year': YEARS[-1],
     'partial': list(s.partial_years), 'n_units': int(P.geo_id.nunique())}
print(f'{d.title} ({DATASET}): {len(STATLIST)} statistics, {len(MENU)} in the menu; panel {P.shape[0]} rows x {P.shape[1]} columns')
'''

CATALOGUE = r'''
# 1. The catalogue. For each statistic: its column, its family (area: the year's land pixels; people: all member
# pixels weighted by WorldPop 2024), kind and unit; whether the common evaluation judged it and whether the
# dashboard's menu offers it; in 2024 (the menu rule's year) the share of the units that share one value, the
# share at 0, the median and the 90th percentile over units; and the share of all unit-years that are missing.
Y = MENU_RULE['year']
y = P[P.year == Y]
rows = []
for st in STATLIST:
    c = COL[st.id]
    v = y[c]
    rows.append({'statistic': st.id, 'column': c, 'family': {'mean': 'area', 'pw': 'people'}[st.family],
                 'kind': st.kind, 'unit': st.unit, 'evaluated': st.evaluated, 'menu': st.menu,
                 'one value 2024': float(v.fillna(-np.inf).value_counts().iloc[0] / len(v)),
                 'zero 2024': float((v == 0).mean()), 'median 2024': float(v.median()),
                 'p90 2024': float(v.quantile(.9)), 'missing': float(P[c].isna().mean())})
CAT = pd.DataFrame(rows).set_index('statistic')
S['catalogue'] = CAT.reset_index().to_dict('records')
S['menu_rule'] = dict(MENU_RULE)
display(CAT)
'''

ZEROS = r'''
# 2. Zeros over time: the share of the units at 0 in each year, for every statistic of light (size statistics left
# out). A statistic at 0 in most units says nothing about most units.
Z = pd.DataFrame({st.id: P.groupby('year')[COL[st.id]].apply(lambda v: float((v == 0).mean()))
                  for st in STATLIST if st.kind != 'size'}).T
fig, ax = plt.subplots(figsize=(12, 0.26 * len(Z) + 1.4))
im = ax.imshow(Z.to_numpy(), aspect='auto', cmap='Blues', vmin=0, vmax=1)
ax.set_yticks(range(len(Z))); ax.set_yticklabels(Z.index, fontsize=7)
ax.set_xticks(range(0, len(YEARS), 4)); ax.set_xticklabels(YEARS[::4])
ax.axvline(YEARS.index(s.era2[0]) - 0.5, color='#d62728', lw=1)
fig.colorbar(im, ax=ax, label='share of units at 0', fraction=0.025)
ax.set_title(f'Share of units at 0, by statistic and year (red line: era 2 begins in {s.era2[0]})')
plt.show()
S['zeros'] = {k: {int(y0): float(v) for y0, v in r.items()} for k, r in Z.iterrows()}
'''

RANKS = r'''
# 3. How differently do the statistics rank the units? Spearman correlations over the units in 2024 among the
# statistics of the 2.0-2.2 menu (pairwise complete: a unit missing one of the two drops out of that pair). Close to 1: the two
# order the units alike; far from 1: they tell different stories about which units are bright.
R = y[[COL[k] for k in CORE]].rank().corr()
R.index = R.columns = CORE
fig, ax = plt.subplots(figsize=(0.5 * len(CORE) + 2.5, 0.5 * len(CORE) + 1.5))
im = ax.imshow(R.to_numpy(), cmap='RdBu_r', vmin=-1, vmax=1)
ax.set_xticks(range(len(CORE))); ax.set_xticklabels(CORE, rotation=90, fontsize=7)
ax.set_yticks(range(len(CORE))); ax.set_yticklabels(CORE, fontsize=7)
for i in range(len(CORE)):
    for j in range(len(CORE)):
        ax.text(j, i, f'{R.iloc[i, j]:.2f}', ha='center', va='center', fontsize=6,
                color='white' if abs(R.iloc[i, j]) > .6 else 'black')
fig.colorbar(im, ax=ax, fraction=0.04, label='Spearman rho, 2024')
ax.set_title('Rank agreement among the statistics of the 2.0-2.2 menu, 2024')
plt.show()
pairs = sorted(((a, b, float(R.loc[a, b])) for i, a in enumerate(CORE) for b in CORE[i + 1:]), key=lambda t: t[2])
S['spearman_2024'] = {a: {b: float(R.loc[a, b]) for b in CORE} for a in CORE}
S['spearman_lowest'] = pairs[:4]
S['spearman_highest'] = pairs[-4:][::-1]
'''

NATION = r'''
# 4. Bolivia over time: each of these statistics for the whole country (data/aggregates.csv, level 'nation': an exact
# zonal statistic over all the country's member pixels, not an average of units). Log axis for statistics of
# light, linear for shares and ratios; the shaded band is the seam.
N = A[A.level == 'nation'].set_index('year').reindex(YEARS)
show = [k for k in CORE if COL[k] in N]
nc = 4
nr = -(-len(show) // nc)
fig, axes = plt.subplots(nr, nc, figsize=(14, 2.2 * nr), sharex=True, squeeze=False)
for ax, sid in zip(axes.flat, show):
    v = N[COL[sid]]
    ax.axvspan(s.seam[0], s.seam[1], color='#d62728', alpha=.08, lw=0)
    ax.plot(YEARS, v, color='#1f4e79', lw=1.5)
    if STATS[sid].scale == 'log' and (v > 0).all():
        ax.set_yscale('log')
    ax.set_title(sid, fontsize=8)
    ax.grid(axis='y', color='#e5e5e5', lw=.5)
for ax in list(axes.flat)[len(show):]:
    ax.axis('off')
fig.suptitle(f'Bolivia, {d.title}: each statistic by year (shaded: the seam, {s.seam[0]}-{s.seam[1]})', fontsize=10)
fig.tight_layout()
plt.show()
S['nation'] = {sid: {str(y0): (None if pd.isna(N.loc[y0, COL[sid]]) else float(N.loc[y0, COL[sid]]))
                     for y0 in (YEARS[0], s.seam[0], s.seam[1], YEARS[-1])} for sid in show}
'''

SEAM = r'''
# 5. The seam, statistic by statistic: the median unit's log change across the seam, against the same median over
# every ordinary window of the same length inside one era (no partial year, not across January 2017):
# z = (seam - ordinary median) / (1.4826 MAD), and p = the seam's rank among all windows. This is what criterion
# C1 of the evaluation asks of the plain mean and the PW mean, applied descriptively to every statistic of
# light of the 2.0-2.2 menu (ntl_pc_census left out: its log change is ntl_sum's less census population growth). Units at 0 in either year drop
# out. In a reharmonized dataset the original's numbers stand beside, so the link's effect can be read off.
seam_ids = [k for k in CORE if STATS[k].kind != 'size' and k != 'ntl_pc_census']
T = {k: ns.seam_z(P, COL[k], s) for k in seam_ids}
SE = pd.DataFrame({k: {'seam change': v['seam_median_change'], 'ordinary median': v['ordinary_median'],
                       'z': v['z'], 'p': v['rank_p']} for k, v in T.items()}).T
if d.rh:
    PO = pd.read_csv(d.twin.folder / 'data' / 'panel.csv', dtype={'geo_id': str})
    TO = {k: ns.seam_z(PO, k, s) for k in seam_ids}
    SE['z, original'] = [TO[k]['z'] for k in seam_ids]
    S['seam_original'] = TO
# the same numbers as pipelines/reharmonize/seam_stats.py, for the statistics it covers
J = json.loads((REPO / 'pipelines' / 'reharmonize' / 'results' / 'seam_stats.json').read_text())['results'][s.key]['by_statistic']
same = []
for k in seam_ids:
    if k in J:
        ref = J[k][d.kind]
        same.append(all((ref[f] is None and T[k][f] is None) or abs(ref[f] - T[k][f]) <= 1e-12
                        for f in ('seam_median_change', 'ordinary_median', 'z', 'rank_p')))
print(f'the same as pipelines/reharmonize/results/seam_stats.json: {sum(same)} of {len(same)} statistics')
assert all(same), 'the seam numbers differ from seam_stats.json'
S['seam_check'] = {'windows': T[seam_ids[0]]['windows'], 'statistics': seam_ids, 'same_as_seam_stats': len(same)}
S['seam_z'] = T
fig, ax = plt.subplots(figsize=(7, 0.32 * len(SE) + 1.2))
yy = np.arange(len(SE))
ax.axvspan(-2, 2, color='#e5e5e5', lw=0)
ax.plot(SE.z, yy, 'o', color='#1f4e79', ms=6, label='this dataset')
if d.rh:
    ax.plot(SE['z, original'], yy, 'o', mfc='none', color='#7f7f7f', ms=6, label=f'{d.twin.id}')
    ax.legend(loc='lower right')
ax.set_yticks(yy); ax.set_yticklabels(SE.index, fontsize=8); ax.invert_yaxis()
ax.axvline(0, color='k', lw=.6)
ax.set_xlabel('z of the seam among ordinary windows (grey band: |z| < 2)')
ax.set_title(f'The seam ({s.seam[0]} to {s.seam[1]}), by statistic')
plt.show()
display(SE)
'''

SAVE = r'''
path = ns.save_summary(SimpleNamespace(d=d, id=DATASET, stat=None, M=None), 'overview', S)
print('wrote', ns.rel(path))
'''


def build(d, stat=None):
    b = Book()
    b.md('title')
    b.code(SETUP, dataset=d.id)
    b.md('catalogue')
    b.code(CATALOGUE)
    b.md('catalogue_after')
    b.md('zeros')
    b.code(ZEROS)
    b.md('zeros_after')
    b.md('ranks')
    b.code(RANKS)
    b.md('ranks_after')
    b.md('nation')
    b.code(NATION)
    b.md('nation_after')
    b.md('seam')
    b.code(SEAM)
    b.md('seam_after')
    b.md('summary')
    b.code(SAVE)
    return b


if __name__ == '__main__':
    main(build, render, 'overview', 'statistics', per_statistic=False)
