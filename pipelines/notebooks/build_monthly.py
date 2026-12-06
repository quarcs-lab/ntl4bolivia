"""Builds, executes and exports datasets/<monthly id>/notebooks/monthly.ipynb (and .html), for the two monthly
datasets (2.1): Bolivia month by month, the seasons of each era, the flags by calendar month, the 12-month change by
fifth around the seam (the frozen check's own functions, evaluation/monthly.py, whose numbers it must reproduce:
pipelines/reharmonize/results/seam_stats_monthly.json) and the months against the annual dataset.

    cd pipelines && unset VIRTUAL_ENV
    uv run python notebooks/build_monthly.py --all
    uv run python notebooks/build_monthly.py --dataset viirs-like-monthly-original

The text is rendered by monthly_text.py from datasets/<id>/validation/notebook_summary.json ('monthly'); no number
is typed by hand. Colours: the two eras (and the two flags) blue #257de0 and orange #f47230, the five fifths a blue
ramp #84b9f3 ... #0a2f61, both passing the dataviz validator on a white surface (site/DESIGN.md §6).
"""
import argparse
import time

import nbformat as nbf

from monthly_text import render
from nbbuild import REPO, Book, assert_clean, execute, export_html, fill, summary
from registry import MDS

SETUP = r'''
# Setup. The notebook finds the repository from its own folder (datasets/<id>/notebooks/) and reads the dataset
# that folder names. Every number the text quotes is stored in S and written to
# ../validation/notebook_summary.json ('monthly') by the last cell.
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings('ignore')
HERE = Path.cwd()
REPO = HERE.parents[2]
assert HERE.name == 'notebooks' and (REPO / 'pipelines' / 'registry.py').exists(), 'run from datasets/<id>/notebooks/'
sys.path[:0] = [str(REPO / 'pipelines'), str(REPO / 'pipelines' / 'notebooks'), str(REPO / 'evaluation')]

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from IPython.display import display
import nbstats as ns
from registry import DS, MDS

DATASET = HERE.parent.name
assert DATASET == '{{dataset}}'
pd.set_option('display.width', 200); pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', ns.fmt_float); pd.set_option('display.max_rows', 80)
plt.rcParams.update({'figure.dpi': 80, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10,
                     'axes.labelsize': 9, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8})
ERA_C = {1: '#257de0', 2: '#f47230'}                          # validated pair (dataviz), with legends and labels
FIFTH_C = ['#84b9f3', '#519ced', '#2370cd', '#0f4a96', '#0a2f61']   # validated ordinal ramp, fifth 1 (darkest units) to 5
GRID = '#e5e5e5'

d = MDS[DATASET]
s = d.series
annual = DS[f'{s.stats_key}-{d.kind}']
HEADS = {'ntl_mean': d.col('ntl_mean'), 'ntl_pw': d.col('ntl_pw')}
NAME = {'ntl_mean': 'the plain mean', 'ntl_pw': 'the PW mean'}
P = pd.read_csv(d.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
A = pd.read_csv(d.folder / 'data' / 'aggregates.csv', dtype={'zone': str})
N = A[A.level == 'nation'].set_index('period')
PERIODS = list(N.index)
x = pd.to_datetime(pd.Series(PERIODS) + '-15')
S = {'dataset': DATASET, 'kind': d.kind, 'annual': annual.id, 'twin': d.twin.id, 'heads': HEADS,
     'months': len(PERIODS), 'first': PERIODS[0], 'last': PERIODS[-1], 'seam': list(s.seam),
     'rows': int(len(P)), 'units': int(P.geo_id.nunique())}
print(f'{d.title} ({DATASET}): {len(P)} unit-months, {len(PERIODS)} months {PERIODS[0]} to {PERIODS[-1]}')
'''

NATION = r'''
# 1. Bolivia, month by month: the national plain mean and PW mean (data/aggregates.csv, level 'nation': exact zonal
# statistics over all the country's member pixels), with the mean of the last 12 months. Log axis. The light band is
# era 1 (reconstructed months); the solid rule is the seam, the dotted rule January 2017.
fig, axes = plt.subplots(1, 2, figsize=(14, 3.4))
S['nation'] = {}
for ax, (k, c) in zip(axes, HEADS.items()):
    v = N[c].to_numpy()
    m12 = pd.Series(v).rolling(12).mean().to_numpy()
    ax.axvspan(x.iloc[0], pd.Timestamp('2012-04-01'), color='#efefef', lw=0)
    ax.axvline(pd.Timestamp('2012-04-01'), color='#555555', lw=1)
    ax.axvline(pd.Timestamp('2017-01-01'), color='#555555', lw=1, ls=':')
    ax.plot(x, v, color='#84b9f3', lw=1, label='month')
    ax.plot(x, m12, color='#0f4a96', lw=2, label='mean of the last 12 months')
    ax.set_yscale('log'); ax.grid(axis='y', color=GRID, lw=.5)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda y, _: f'{y:g}'))
    ax.yaxis.set_minor_formatter(mticker.FuncFormatter(lambda y, _: f'{y:g}' if f'{y:.0e}'[0] in '246' else ''))
    ax.set_title(f'Bolivia: {NAME[k]} ({c}), {s.unit}, log scale'); ax.legend(loc='upper left', frameon=False)
    i13, i24 = PERIODS.index('2013-12'), PERIODS.index('2024-12')
    S['nation'][k] = {'first': float(v[0]), 'last': float(v[-1]), 'mean12_2013': float(m12[i13]),
                      'mean12_2024': float(m12[i24]), 'growth_2013_2024': float(np.log(m12[i24] / m12[i13]))}
fig.tight_layout(); plt.show()
display(pd.DataFrame(S['nation']).T)
'''

SEASON = r'''
# 2. The seasons. For each era's full years (era 1: 1993-2011; era 2: 2013-2024), Bolivia's value of each calendar
# month averaged over the years, over the mean of the 12 averages (1 = an average month). The same numbers as the
# documents' season:e:c facts.
FULL = {1: (1993, 2011), 2: (2013, 2024)}
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
yr = np.array([int(p[:4]) for p in PERIODS]); cm = np.array([int(p[5:]) for p in PERIODS])
S['season'] = {}
fig, axes = plt.subplots(1, 2, figsize=(14, 3.2), sharey=True)
for ax, (k, c) in zip(axes, HEADS.items()):
    v = N[c].to_numpy()
    S['season'][k] = {}
    for e, (lo, hi) in FULL.items():
        sel = (yr >= lo) & (yr <= hi)
        avg = np.array([v[sel & (cm == m)].mean() for m in range(1, 13)])
        prof = avg / avg.mean()
        S['season'][k][e] = prof.tolist()
        ax.plot(range(1, 13), prof, color=ERA_C[e], lw=2, marker='o', ms=4,
                label=f'era {e} ({lo}-{hi}, {"reconstructed" if e == 1 else "VIIRS"})')
        ax.annotate(f'era {e}', (12, prof[-1]), xytext=(6, 0), textcoords='offset points', va='center', fontsize=8)
    ax.axhline(1, color='#999999', lw=.6)
    ax.set_xticks(range(1, 13)); ax.set_xticklabels(MON)
    ax.set_title(f'Seasons: {NAME[k]} ({c}), Bolivia, over the average month'); ax.legend(frameon=False, loc='upper left')
    ax.grid(axis='y', color=GRID, lw=.5)
fig.tight_layout(); plt.show()
display(pd.DataFrame({f'{k}, era {e}': S['season'][k][e] for k in HEADS for e in (1, 2)}, index=MON).T)
'''

FLAGS = r'''
# 3. Clouds and fires by calendar month. Left: unit-months with flag_obs_gap = 1 (more than 10 % of the unit's usual
# light without a cloud-free VIIRS observation; from April 2012) and flag_fire = 1 (more than 10 % of the month's
# light in pixels with a MODIS active fire; from November 2000). Right: Bolivia's share of usual light unobserved and
# of light in fire pixels, averaged over the VIIRS era's full years (2013-2024).
cnt = P.groupby('month')[['flag_obs_gap', 'flag_fire', 'flag_repeat_months']].sum()
e2 = N[N.year.between(2013, 2024)].groupby('month')[['obs_none_light_share', 'fire_light_share']].mean()
fig, axes = plt.subplots(1, 2, figsize=(14, 3.2))
w = .4
for i, (f, lab) in enumerate((('flag_obs_gap', 'flag_obs_gap (clouds)'), ('flag_fire', 'flag_fire (fires)'))):
    axes[0].bar(np.arange(1, 13) + (i - .5) * w, cnt[f], width=w - .04, color=ERA_C[i + 1], label=lab)
    axes[1].plot(range(1, 13), 100 * e2[['obs_none_light_share', 'fire_light_share'][i]], color=ERA_C[i + 1], lw=2,
                 marker='o', ms=4, label=['light unobserved', 'light in fire pixels'][i])
for ax in axes:
    ax.set_xticks(range(1, 13)); ax.set_xticklabels(MON); ax.legend(frameon=False); ax.grid(axis='y', color=GRID, lw=.5)
axes[0].set_title('Unit-months flagged, by calendar month'); axes[1].set_title('Bolivia, share of light (%), 2013-2024')
fig.tight_layout(); plt.show()
S['flags'] = {f: {'total': int(cnt[f].sum()), 'by_month': cnt[f].astype(int).tolist()} for f in cnt}
S['flags_units'] = {f: int(P.loc[P[f] == 1, 'geo_id'].nunique()) for f in cnt}
S['nation_shares_era2'] = {c: e2[c].tolist() for c in e2}
display(cnt.T)
'''

SEAM = r'''
# 4. The seam. For each 12-month window (the same calendar month at both ends), the median change of the log over
# the units of each fifth of brightness; a block is 12 consecutive windows, and its statistic the mean of their
# medians. The frozen check (evaluation amendment 2, M1) compares the block of the 12 windows that straddle the seam
# (the dot) with every block of ordinary windows. The chart shows every block, at the end month of its middle window;
# the shaded spans are the blocks that cross the seam or January 2017. The functions are evaluation/monthly.py's, and
# the excess (seam block less the median of the ordinary blocks) must equal
# pipelines/reharmonize/results/seam_stats_monthly.json.
import monthly as EV
C, _ = EV.params()
J = json.loads((REPO / 'pipelines' / 'reharmonize' / 'results' / 'seam_stats_monthly.json').read_text())['results']
S['seam_excess'] = {}
fig, axes = plt.subplots(1, 2, figsize=(14, 3.8))
for ax, (k, c) in zip(axes, HEADS.items()):
    LN, Q = EV.load(DATASET, c, C)
    wm = C['window_months']
    med = {t: EV.fifth_medians(LN, Q, t, EV.shift(t, wm)) for t in EV.MONTHS if EV.shift(t, wm) in EV.MONTHS}
    ordinary, blk = EV.blocks(C, tuple(C['seam']))
    ex = EV.block_stat(med, blk) - np.median([EV.block_stat(med, b) for b in ordinary], axis=0)
    ref = J['runs'][f'{DATASET}:{c}']['sizes']['excess']['seam']
    assert np.allclose(ex, [ref[str(q)] for q in range(1, 6)], rtol=0, atol=1e-12), 'the notebook and seam_stats_monthly.json disagree'
    S['seam_excess'][k] = ex.tolist()
    starts = sorted(med)
    B = [[EV.shift(t, i) for i in range(C['block_windows'])] for t in starts]
    B = [b for b in B if all(t in med for t in b)]
    xb = pd.to_datetime(pd.Series([EV.shift(b[len(b) // 2], wm) for b in B]) + '-15')
    M = np.array([EV.block_stat(med, b) for b in B])
    xs = pd.Timestamp(EV.shift(blk[len(blk) // 2], wm) + '-15')
    sb = EV.block_stat(med, blk)
    for cut in (tuple(C['seam']), tuple(C['step'])):
        cross = [x0 for x0, b in zip(xb, B) if any(EV.crosses(t, EV.shift(t, wm), cut) for t in b)]
        ax.axvspan(min(cross), max(cross), color='#efefef', lw=0)
    for q in range(5):
        ax.plot(xb, M[:, q], color=FIFTH_C[q], lw=1.6, label=f'fifth {q + 1}')
        ax.plot([xs], [sb[q]], 'o', color=FIFTH_C[q], ms=8, mec='white', mew=2)
    ax.axhline(0, color='#999999', lw=.6); ax.grid(axis='y', color=GRID, lw=.5)
    ax.set_title(f'{NAME[k]} ({c}): 12-month change of ln, by fifth (block of 12 windows)')
    ax.legend(frameon=False, ncol=5, loc='upper center', bbox_to_anchor=(.5, -.1))
fig.tight_layout(); plt.show()
S['seam_annual'] = {k: [J['annual_2011_2013'][f'{annual.id}:{annual.col(k)}'][str(q)] for q in range(1, 6)] for k in HEADS}
display(pd.DataFrame({**{f'{k}, this dataset': S['seam_excess'][k] for k in HEADS},
                      **{f'{k}, {annual.id} (2011 to 2013)': S['seam_annual'][k] for k in HEADS}},
                     index=[f'fifth {q}' for q in range(1, 6)]).T)
'''

ANNUAL = r'''
# 5. The months and the year. For each unit and full year, the mean of its 12 months over the annual dataset's value
# (units above 0 in the annual dataset); the median and the 10th and 90th percentiles over units, by year.
Pa = pd.read_csv(annual.folder / 'data' / 'panel.csv', dtype={'geo_id': str}, usecols=['geo_id', 'year', *HEADS.values()])
mm = P.groupby(['geo_id', 'year'])[list(HEADS.values())].mean().reset_index()
T = Pa.merge(mm, on=['geo_id', 'year'], suffixes=('', '_months'))
T = T[T.year.between(1993, 2024)]
S['months_vs_annual'] = {}
fig, axes = plt.subplots(1, 2, figsize=(14, 3.2), sharey=True)
for ax, (k, c) in zip(axes, HEADS.items()):
    r = (T[f'{c}_months'] / T[c].where(T[c] > 0))
    g = r.groupby(T.year).quantile([.1, .5, .9]).unstack()
    ax.fill_between(g.index, g[.1], g[.9], color='#84b9f3', alpha=.5, lw=0, label='10th-90th percentile of units')
    ax.plot(g.index, g[.5], color='#0f4a96', lw=2, label='median unit')
    ax.axhline(1, color='#999999', lw=.6); ax.axvline(2012, color='#555555', lw=1)
    ax.set_title(f'{NAME[k]}: mean of the months over the annual value ({annual.id})'); ax.legend(frameon=False)
    ax.grid(axis='y', color=GRID, lw=.5)
    S['months_vs_annual'][k] = {'era1_median': float(r[T.year <= 2011].median()), 'era2_median': float(r[T.year >= 2013].median()),
                                'y2012_median': float(r[T.year == 2012].median())}
fig.tight_layout(); plt.show()
display(pd.DataFrame(S['months_vs_annual']).T)
'''

SAVE = r'''
path = d.folder / 'validation' / 'notebook_summary.json'
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps({'dataset': DATASET, 'title': d.title, 'monthly': ns.jsonable(S)}, indent=1, ensure_ascii=False) + '\n',
                encoding='utf-8')
print('wrote', ns.rel(path))
'''


def build(d):
    b = Book()
    b.md('title')
    b.code(SETUP, dataset=d.id)
    for key, src in (('nation', NATION), ('season', SEASON), ('flags', FLAGS), ('seam', SEAM), ('annual', ANNUAL)):
        b.md(key)
        b.code(src)
        b.md(f'{key}_after')
    b.md('summary')
    b.code(SAVE)
    return b


def main():
    ap = argparse.ArgumentParser(description='Build, execute and export the monthly notebook of each monthly dataset.')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--dataset', choices=sorted(MDS))
    g.add_argument('--all', action='store_true')
    a = ap.parse_args()
    for i in (sorted(MDS, key=lambda k: MDS[k].order) if a.all else [a.dataset]):
        d = MDS[i]
        out = d.folder / 'notebooks'
        out.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        nb = build(d).notebook()
        execute(nb, out)
        t1 = time.time()
        fill(nb, render(d, summary(d)))
        ipynb, html = out / 'monthly.ipynb', out / 'monthly.html'
        nbf.write(nb, str(ipynb))
        export_html(nb, html)
        assert_clean(ipynb, html, d.folder / 'validation' / 'notebook_summary.json')
        print(f'{i}: monthly.ipynb executed in {t1 - t0:.0f} s; text and HTML in {time.time() - t1:.0f} s '
              f'-> {ipynb.relative_to(REPO)}', flush=True)


if __name__ == '__main__':
    main()
