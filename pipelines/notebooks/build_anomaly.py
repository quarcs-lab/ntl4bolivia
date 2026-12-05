"""Builds, executes and exports datasets/<id>/notebooks/anomalies_<statistic>.ipynb (and .html) for the four
datasets and their two evaluated statistics (ntl_mean, ntl_pw), and writes their rows of
datasets/<id>/validation/anomalies.csv.

    cd pipelines && unset VIRTUAL_ENV
    uv run python notebooks/build_anomaly.py --dataset viirs-like-original --statistic ntl_pw
    uv run python notebooks/build_anomaly.py --all

The notebook describes the space-time behaviour of the dataset's own measure: the year-on-year changes
(the seam, the January 2017 step), maps, spatial dependence (Moran's I, LISA with an FDR), dispersion and
rank stability within each era, and three detectors: one-year spikes and dips, breaks (level shifts and
trend changes) and spatial outliers. Each flag of the own measure is set beside three auxiliaries of the
same series (light per census person, mean light of lit pixels, lit share): the number of series that
flag the same unit within a year is its corroboration.

Ported from legacy/ntl-popweighted-bolivia-adm3-{viirs,dmsp}-like/tools/build_anomaly_notebook.py and
anomaly_notebook_narrative.py, with the legacy thresholds; what changed is listed in nbstats.py. The text is
rendered by anomaly_text.py from the numbers the notebook writes to
datasets/<id>/validation/notebook_summary.json ('statistics' / <statistic> / 'anomalies').
"""
from anomaly_text import render
from nbbuild import Book, main

SETUP = r'''
# Setup. The notebook finds the repository from its own folder (datasets/<id>/notebooks/) and reads the
# dataset that folder names. The detectors are in pipelines/notebooks/nbstats.py and below. Every number
# the text quotes is stored in S and written to ../validation/notebook_summary.json by the last cell.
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
import matplotlib as mpl
import matplotlib.pyplot as plt
from scipy import stats
from IPython.display import display
import libpysal
import nbstats as ns

DATASET = HERE.parent.name
assert DATASET == '{{dataset}}'
STATISTIC = '{{statistic}}'
pd.set_option('display.width', 200); pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', ns.fmt_float); pd.set_option('display.max_rows', 80)
plt.rcParams.update({'figure.dpi': 80, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10,
                     'axes.labelsize': 9, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8})

D = ns.load(DATASET, STATISTIC)
ns.spatial(D)
M, s, U = D.M, D.s, D.U
YEARS = D.years
E1_END, E2_START = s.era1[1], s.era2[0]
F1, F2 = D.full1, D.full2                  # each era's full years (a partial year left out)
# Context years: a flag in them is first suspected of being the event, not something in the unit.
SEAM_YEARS = {E1_END, E2_START, E2_START + 1}                       # the last era-1 year, the first two era-2 years
STEP_YEARS = {ns.STEP_YEAR - 1, ns.STEP_YEAR, ns.STEP_YEAR + 1}      # around the January 2017 step of the VIIRS inputs
SENSOR_2009_YEARS = set(range(2008, 2012)) if s.key == 'dmsp-like' else set()   # around 2009-2010 (see the text)
# The legacy detectors' thresholds, unchanged.
Z_SPIKE, Z_SPATIAL = 5.0, 3.5          # robust-z thresholds: one-year reversals; out of line with neighbours
MIN_EFFECT = np.log(1.25)              # no move smaller than 25 % is reported
SLOPE_MIN = 0.08                       # ... nor a trend change smaller than 8 % a year
BREAK_PEN, MIN_SEG = 6.0, 3            # penalty 6 sigma^2 log T for each extra piece; pieces of >= 3 years
LOW_SIGNAL_NLIT = 25                   # median lit land pixels over the window below this: 'low-signal'
ALPHA, LISA_PERM, CHANCE_SHUFFLES = 0.05, 9999, 10
WINDOWS = {f'{YEARS[0]}-{YEARS[-1]}': YEARS, f'{F1[0]}-{F1[-1]}': F1, f'{F2[0]}-{F2[-1]}': F2}
WFULL, WE1, WE2 = list(WINDOWS)
S = {'params': {'seed': ns.SEED, 'z_spike': Z_SPIKE, 'z_spatial': Z_SPATIAL, 'min_effect_pct': 25,
                'slope_min': SLOPE_MIN, 'break_pen': BREAK_PEN, 'min_seg': MIN_SEG, 'low_signal_nlit': LOW_SIGNAL_NLIT,
                'alpha': ALPHA, 'lisa_permutations': LISA_PERM, 'chance_shuffles': CHANCE_SHUFFLES,
                'moran_permutations': 999, 'windows': list(WINDOWS), 'seam_years': sorted(SEAM_YEARS),
                'step_years': sorted(STEP_YEARS), 'sensor_2009_years': sorted(SENSOR_2009_YEARS),
                'partial': list(D.partial), 'era1': list(s.era1), 'era2': list(s.era2), 'seam': list(s.seam),
                'era_names': list(s.era_names), 'full1': [F1[0], F1[-1]], 'full2': [F2[0], F2[-1]],
                'first_year': YEARS[0], 'last_year': YEARS[-1], 'n_units': len(U), 'unit': s.unit,
                'source': s.source, 'label': s.label, 'kind': D.d.kind, 'weight': D.family}}
print(f'{D.d.title} ({DATASET}): statistic {STATISTIC}, column `{M}`, in {s.unit}')
print('windows:', ', '.join(WINDOWS), '| seam years', sorted(SEAM_YEARS), '| step years', sorted(STEP_YEARS),
      '| sensor-2009 years', sorted(SENSOR_2009_YEARS) or 'none')
'''

SERIES = r'''
# The four series: the notebook's statistic and three auxiliaries of the same light series (columns of the
# series' original panel, datasets/<series>-original/data/panel.csv). Light per person divides the series' total light by the
# CENSUS population interpolated between the censuses (pop_census), never by WorldPop 2024.
AUX = ['ntl_pc_census', 'ntl_mean_lit', 'share_lit']
SERIES = {M: "the notebook's statistic", 'ntl_pc_census': 'total light per person (census population)',
          'ntl_mean_lit': 'mean light of lit land pixels', 'share_lit': 'share of land pixels that are lit'}
wide = {M: D.X, **{c: D.auxw(c) for c in AUX}}
nlit = D.auxw('n_px_lit')
pc_check = (D.auxw('ntl_sum') / D.auxw('pop_census') / wide['ntl_pc_census'] - 1).abs()
checks = {
    f'panel: {len(U)} units x {len(YEARS)} years, one row each': len(D.P) == len(U) * len(YEARS),
    f'{M}: no missing value and never negative': bool(D.X.notna().all().all() and (D.X >= 0).all().all()),
    'auxiliaries: one row per unit-year': len(D.aux) == len(U) * len(YEARS) and not D.aux.duplicated(['geo_id', 'year']).any(),
    'ntl_mean_lit is missing exactly where no land pixel is lit': bool(wide['ntl_mean_lit'].isna().eq(nlit.eq(0)).all().all()),
    'share_lit lies in [0, 1]': bool(((wide['share_lit'] >= 0) & (wide['share_lit'] <= 1)).all().all()),
    'ntl_pc_census = ntl_sum / pop_census': bool(pc_check.fillna(0).max().max() < 1e-6),
    'pop_census = the census population interpolated between censuses': bool(np.allclose(D.auxw('pop_census'), D.popc, rtol=1e-9)),
    'boundaries: the same units, a geometry each': bool(D.gdf.index.equals(U.index) and D.gdf.geometry.notna().all()),
}
for k, v in checks.items():
    print(('PASS  ' if v else 'FAIL  ') + k)
assert all(checks.values()), 'a check failed: stop and inspect'

# One transform for all four, so that "a 25 % move" means the same thing everywhere: y = log(x + eps), eps = one
# tenth of the series' median positive value. Far above eps this is a plain log; near zero it keeps a dark
# unit's move from 0 to a trace of light finite.
EPS = {m: 0.1 * float(np.nanmedian(w.to_numpy()[w.to_numpy() > 0])) for m, w in wide.items()}
lw = {m: np.log(w + EPS[m]) for m, w in wide.items()}                     # ntl_mean_lit keeps its blanks here
lwf = {m: v.fillna(np.log(EPS[m])) for m, v in lw.items()}                # ... and reads log(eps) where a map needs a value
DARK = {M: D.X.eq(0), 'ntl_pc_census': D.auxw('ntl_sum').eq(0), 'ntl_mean_lit': nlit.eq(0), 'share_lit': nlit.eq(0)}
e1, e2 = [y for y in YEARS if ns.era_of(D, y) == 1], [y for y in YEARS if ns.era_of(D, y) == 2]
tab = pd.DataFrame({m: {'eps': EPS[m],
                        'zero or blank, era 1': float((DARK[m][e1] | wide[m][e1].isna()).to_numpy().mean()),
                        'zero or blank, era 2': float((DARK[m][e2] | wide[m][e2].isna()).to_numpy().mean()),
                        'below eps, era 1': float((wide[m][e1] < EPS[m]).to_numpy().mean()),
                        'below eps, era 2': float((wide[m][e2] < EPS[m]).to_numpy().mean())} for m in SERIES}).T
tab.index.name = 'series'
display(tab)

# How independent is a corroboration? The correlation, over unit-years within an era, of the one-year change of
# the own measure with that of each auxiliary.
dl = {m: lw[m].diff(axis=1) for m in SERIES}
within = [y for y in YEARS[1:] if ns.era_of(D, y) == ns.era_of(D, y - 1)]
dcorr = {m: float(pd.concat([dl[M][within].stack(), dl[m][within].stack()], axis=1).dropna().corr().iloc[0, 1]) for m in AUX}
print("correlation of one-year changes with the own measure's, within an era:", {k: round(v, 2) for k, v in dcorr.items()})
S['series'] = {'eps': EPS, 'table': {m: tab.loc[m].to_dict() for m in SERIES}, 'dcorr': dcorr,
               'aux_source_scale': D.d.kind == 'reharmonized'}
'''

TRANS = r'''
# The median change INTO each year of log(x + eps), over the units above zero in both years (where most units are
# dark, a median over all units would be a dark unit's 0 -> 0), and its robust z among all the year-on-year
# transitions (median and MAD over the transitions). Coloured: the seam (red), January 2017 (orange) and, for the
# DMSP-like series, 2009 and 2010 (purple).
def transitions(m):
    x = wide[m]
    both = (x > 0) & (x.shift(1, axis=1) > 0)
    d = lw[m].diff(axis=1).where(both).iloc[:, 1:]
    med = d.median()
    den = 1.4826 * (med - med.median()).abs().median()
    z = (med - med.median()) / den if den > 1e-6 else med * np.nan
    return pd.DataFrame({'median unit change': med, 'units': both.sum().iloc[1:].astype(int), 'robust z': z,
                         'rank of |change|': med.abs().rank(ascending=False, method='min').astype(int)})

trans = {m: transitions(m) for m in SERIES}
SEAM_TR = [y for y in YEARS if s.seam[0] < y <= s.seam[1]]
KEY = sorted(set(SEAM_TR) | {ns.STEP_YEAR} | ({2009, 2010} if SENSOR_2009_YEARS else set()))
col = lambda y: '#d62728' if y in SEAM_TR else '#ff7f0e' if y == ns.STEP_YEAR else '#7b3294' if y in (2009, 2010) and SENSOR_2009_YEARS else '#9a9a9a'
fig, axes = plt.subplots(1, 4, figsize=(16, 3.2), sharex=True)
for ax, m in zip(axes, SERIES):
    t = trans[m]['median unit change']
    ax.bar(t.index, t.values, color=[col(y) for y in t.index])
    ax.axhline(0, color='k', lw=.6)
    ax.set_title(f'{m}: median change into the year (lit units)', fontsize=9)
fig.tight_layout(); plt.show()
display(pd.concat({m: trans[m].loc[KEY] for m in SERIES}, axis=1))
top = trans[M].reindex(trans[M]['median unit change'].abs().sort_values(ascending=False).index).head(3)
S['transitions'] = {'n': len(YEARS) - 1, 'key_years': KEY, 'seam_years': SEAM_TR,
                    'rows': {m: {int(y): trans[m].loc[y].to_dict() for y in KEY} for m in SERIES},
                    'top_own': [{'year': int(y), **r.to_dict()} for y, r in top.iterrows()]}
'''

MAPS = r'''
# Maps of the own measure, log(x + eps) on one colour scale (2nd to 99th percentile), and its change within each
# era and across the seam. The boundaries are simplified for drawing only.
gplot = D.gdf[['geometry']].copy()
gplot['geometry'] = gplot.geometry.simplify(0.004)
MAP_YEARS = sorted({F1[0], 2001, E1_END, F2[0], ns.STEP_YEAR, YEARS[-1]})
vals = lwf[M][MAP_YEARS]
vmin, vmax = np.nanpercentile(vals.to_numpy(), [2, 99])
fig, axes = plt.subplots(2, 3, figsize=(12, 8.4))
for ax, y in zip(axes.flat, MAP_YEARS):
    gplot.assign(v=vals[y].to_numpy()).plot(column='v', ax=ax, cmap='magma', vmin=vmin, vmax=vmax, linewidth=0)
    ax.set_title(f'{y} ({ns.era_label(D, y)})'); ax.set_axis_off()
fig.colorbar(mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(vmin, vmax), cmap='magma'), ax=axes, fraction=.02,
             pad=.01, label=f'log({M} + eps)')
plt.show()

CHANGES = {f'within era 1, {F1[0]}→{F1[-1]}': (F1[0], F1[-1]), f'within era 2, {F2[0]}→{F2[-1]}': (F2[0], F2[-1]),
           f'across the seam, {s.seam[0]}→{s.seam[1]}': tuple(s.seam)}
fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
for ax, (lab, (a, b)) in zip(axes, CHANGES.items()):
    g = lwf[M][b] - lwf[M][a]
    lim = float(np.nanpercentile(np.abs(g), 97))
    gplot.assign(v=g.to_numpy()).plot(column='v', ax=ax, cmap='RdBu_r', vmin=-lim, vmax=lim, linewidth=0, legend=True,
                                      legend_kwds={'shrink': .6})
    ax.set_title(f'change in log({M} + eps), {lab}', fontsize=9); ax.set_axis_off()
plt.show()
S['maps'] = {'years': MAP_YEARS}
'''

MORAN = r'''
# Global Moran's I of log(x + eps) in every year, the four series (row-standardised queen contiguity, the island
# attached to its nearest neighbour; 999 permutations; p_sim one-sided, positive dependence).
moran = {m: pd.DataFrame({y: ns.moran(lwf[m][y], D, permutations=999, seed=ns.SEED + y) for y in YEARS}).T
         for m in SERIES}

def shade(ax):
    ax.axvspan(YEARS[0] - .5, E1_END + .5, color='0.93', zorder=0)
    for y in D.partial:
        ax.axvspan(y - .5, y + .5, color='#fde0dd', zorder=0)

fig, ax = plt.subplots(figsize=(12, 3.4)); shade(ax)
for m in SERIES:
    ax.plot(YEARS, moran[m].I, '-o', ms=3, label=m)
ax.set_title("Global Moran's I by year (grey: era 1; pink: a partial year)"); ax.legend(); plt.show()
display(pd.DataFrame({m: moran[m].I for m in SERIES}).loc[MAP_YEARS])
S['moran'] = {m: {'I_min': float(moran[m].I.min()), 'I_max': float(moran[m].I.max()), 'p_max': float(moran[m].p_sim.max()),
                  'year_min': int(moran[m].I.idxmin()), 'year_max': int(moran[m].I.idxmax()),
                  'I_first': float(moran[m].I.loc[F1[0]]), 'I_last': float(moran[m].I.iloc[-1])} for m in SERIES}
'''

LISA = r'''
# Local Moran (LISA) of the own measure: its last-year level and its change within each era. For each unit, esda
# gives a permutation p (9,999 conditional permutations). Three rules, side by side:
#   folded: esda's default p_sim, the nearer tail of the permutation distribution (a one-sided test folded onto
#           the side the statistic falls on, so at 0.05 it rejects about as often as a two-sided test at 0.10),
#           one test per unit and no correction for the 343 tests: the rule of the earlier notebooks;
#   two-sided: the permutation p of a two-sided test, uncorrected;
#   FDR: two-sided p with a Benjamini-Hochberg false-discovery rate of 5 % across the units.
# 'by chance' repeats each rule on the same values shuffled across the map (no spatial pattern left):
# mean [max] over 10 shuffles. Only the FDR outliers (HL, LH) enter anomalies.csv.
LISA_VARS = {f'level {YEARS[-1]}': (lwf[M][YEARS[-1]], str(YEARS[-1]), YEARS[-1], WE2),
             f'change {F1[0]}→{F1[-1]}': (lwf[M][F1[-1]] - lwf[M][F1[0]], WE1, F1[-1], WE1),
             f'change {F2[0]}→{F2[-1]}': (lwf[M][F2[-1]] - lwf[M][F2[0]], WE2, F2[-1], WE2)}
lisa_own, rows = {}, []
for k, (v, win, y, lowwin) in LISA_VARS.items():
    L = ns.lisa(v.to_numpy(), D, permutations=LISA_PERM, seed=ns.SEED)
    C = ns.lisa_chance(v.to_numpy(), D, nshuffle=CHANCE_SHUFFLES, permutations=LISA_PERM, seed=ns.SEED)
    lisa_own[k] = L
    out, clu = L.quad.isin(['HL', 'LH']), L.quad.isin(['HH', 'LL'])
    rows.append({'variable': k,
                 'HH+LL folded': int((clu & (L.p_dir < ALPHA)).sum()), 'HL+LH folded': int((out & (L.p_dir < ALPHA)).sum()),
                 'chance HL+LH folded': float(C.uncorrected.mean()), 'chance HL+LH folded max': int(C.uncorrected.max()),
                 'HL+LH two-sided': int((out & (L.p_two < ALPHA)).sum()), 'chance HL+LH two-sided': float(C.two_sided.mean()),
                 'HH+LL FDR': int((clu & (L.q < ALPHA)).sum()), 'HL+LH FDR': int((out & (L.q < ALPHA)).sum()),
                 'chance HL+LH FDR': float(C.fdr.mean()), 'chance HL+LH FDR max': int(C.fdr.max()),
                 'any folded': int((L.p_dir < ALPHA).sum()), 'chance any folded': float(C.any_uncorrected.mean())})
lisa_tab = pd.DataFrame(rows).set_index('variable')
display(lisa_tab.T)

COLORS = {'HH': '#d7191c', 'LL': '#2c7bb6', 'LH': '#abd9e9', 'HL': '#fdae61', 'ns': '#ececec'}
show = [f'level {YEARS[-1]}', f'change {F2[0]}→{F2[-1]}']
fig, axes = plt.subplots(2, 2, figsize=(10.5, 9.5))
for i, k in enumerate(show):
    for j, (lab, c) in enumerate([('folded p < 0.05, uncorrected', 'label_uncorrected'), ('FDR q < 0.05', 'label_fdr')]):
        gplot.plot(color=[COLORS[x] for x in lisa_own[k][c]], ax=axes[i, j], linewidth=0)
        axes[i, j].set_title(f'LISA, {k}: {lab}', fontsize=9); axes[i, j].set_axis_off()
fig.legend(handles=[mpl.patches.Patch(color=v, label=k) for k, v in COLORS.items()], loc='lower center', ncol=5)
plt.show()
S['lisa'] = {'rows': {k: r.to_dict() for k, r in lisa_tab.iterrows()}}
'''

CONV = r'''
# Dispersion and rank stability, within each era. The cross-unit s.d. of the log measure in every year, in
# log(x + eps) and in pure logs (units above zero). Its trend is fitted inside one era at a time (full years);
# the change over the whole panel is split into the change within era 1, the change AT THE SEAM and the change
# within era 2, so a fall in dispersion made by the seam is not read as convergence.
sig = pd.DataFrame({m: lw[m].std() for m in SERIES})
sig_pure = pd.DataFrame({m: np.log(wide[m].where(wide[m] > 0)).std() for m in SERIES})
slope = lambda x, yrs: float(np.polyfit(yrs, x.loc[yrs].to_numpy(), 1)[0])
a1, b2 = F1[0], F2[-1]
rows = []
for m in SERIES:
    for lab, x in [('log(x + eps)', sig[m]), ('pure log', sig_pure[m])]:
        rows.append({'series': m, 'transform': lab, 'slope /yr, era 1': slope(x, F1), 'slope /yr, era 2': slope(x, F2),
                     f'{a1}': x[a1], f'change within era 1 ({a1}→{s.seam[0]})': x[s.seam[0]] - x[a1],
                     f'change at the seam ({s.seam[0]}→{s.seam[1]})': x[s.seam[1]] - x[s.seam[0]],
                     f'change within era 2 ({s.seam[1]}→{b2})': x[b2] - x[s.seam[1]], f'{b2}': x[b2]})
sd_tab = pd.DataFrame(rows).set_index(['series', 'transform'])
fig, axes = plt.subplots(1, 2, figsize=(14, 3.4))
for ax, (lab, x) in zip(axes, [('log(x + eps)', sig), ('pure log, units above zero', sig_pure)]):
    shade(ax)
    for m in SERIES:
        ax.plot(YEARS, x[m], '-o', ms=3, label=m)
    ax.set_title(f'cross-unit s.d. of the log, {lab}'); ax.legend(fontsize=7)
fig.tight_layout(); plt.show()
display(sd_tab)

# beta-convergence within each era: the slope of the yearly growth on the initial log level, in log(x + eps) (every
# unit) and in pure logs (units above zero at both ends). A negative slope: lower units grew faster. Mean
# reversion of measurement noise also makes it negative, so it is a description, not evidence of catching up.
def beta(m, a, b, pure):
    x0, x1 = wide[m][a], wide[m][b]
    ok = ((x0 > 0) & (x1 > 0)) if pure else (x0.notna() & x1.notna())
    l0, l1 = (np.log(x0[ok]), np.log(x1[ok])) if pure else (np.log(x0[ok] + EPS[m]), np.log(x1[ok] + EPS[m]))
    g = (l1 - l0) / (b - a)
    return float(np.polyfit(l0, g, 1)[0]), float(g.median()), int(ok.sum())

brows = []
for m in SERIES:
    for (a, b) in [(F1[0], F1[-1]), (F2[0], F2[-1])]:
        be, ge, ne = beta(m, a, b, False)
        bp, gp, npu = beta(m, a, b, True)
        brows.append({'series': m, 'window': f'{a}-{b}', 'beta, log(x + eps)': be, 'beta, pure log': bp,
                      'median growth /yr, log(x + eps)': ge, 'median growth /yr, pure log': gp, 'units, pure log': npu})
beta_tab = pd.DataFrame(brows).set_index(['series', 'window'])
display(beta_tab)

# Rank stability: Kendall's tau between consecutive years, between each era's ends and across the seam.
tau = lambda m, a, b: float(stats.kendalltau(wide[m][a], wide[m][b], nan_policy='omit')[0])
taus = pd.DataFrame({m: {y: tau(m, y - 1, y) for y in YEARS[1:]} for m in SERIES})
inside = [y for y in YEARS[1:] if ns.era_of(D, y) == ns.era_of(D, y - 1) and not {y, y - 1} & set(D.partial)]
tau_tab = pd.DataFrame({m: {f'era 1 ends ({F1[0]}, {F1[-1]})': tau(m, F1[0], F1[-1]),
                            f'era 2 ends ({F2[0]}, {F2[-1]})': tau(m, F2[0], F2[-1]),
                            f'across the seam ({s.seam[0]}, {s.seam[1]})': tau(m, *s.seam),
                            'lowest consecutive, inside an era': float(taus.loc[inside, m].min()),
                            'its year': int(taus.loc[inside, m].idxmin()),
                            'median consecutive, inside an era': float(taus.loc[inside, m].median())} for m in SERIES}).T
display(tau_tab.astype(object).assign(**{'its year': tau_tab['its year'].astype(int)}))
S['conv'] = {'sd': [{'series': i[0], 'transform': i[1], **{k: float(v) for k, v in r.items()}} for i, r in sd_tab.iterrows()],
             'beta': [{'series': i[0], 'window': i[1], **r.to_dict()} for i, r in beta_tab.iterrows()],
             'tau': {m: tau_tab.loc[m].to_dict() for m in SERIES}}
'''

TAGS = r'''
# Context tags. A flag is a 'candidate' only when none applies; the tags say why else it might appear:
#   seam (the last era-1 year and the first two era-2 years), partial-year, system-step (2016-2018, around the
#   January 2017 step), sensor-2009 (DMSP-like only: 2008-2011), dark/zero (the series is zero, or no land pixel
#   is lit, within a year of the flag), low-signal (median lit land pixels over the window below 25),
#   small-unit (area in the smallest tenth), window-edge (a break at the first or last position allowed).
small_cut = float(U.area_geod_km2.quantile(0.10))
small_units = set(U.index[U.area_geod_km2 <= small_cut])
low_by_win = {w: set(nlit.index[nlit[yrs].median(axis=1) < LOW_SIGNAL_NLIT]) for w, yrs in WINDOWS.items()}
low_full = low_by_win[WFULL]
DARKSET = {m: set(DARK[m].stack()[lambda v: v].index) for m in SERIES}

def tags(geo, year, low, m, edge=False):
    t = []
    if year in SEAM_YEARS: t.append('seam')
    if year in D.partial: t.append('partial-year')
    if year in STEP_YEARS: t.append('system-step')
    if year in SENSOR_2009_YEARS: t.append('sensor-2009')
    if any((geo, y) in DARKSET[m] for y in (year - 1, year, year + 1)): t.append('dark/zero')
    if geo in low: t.append('low-signal')
    if geo in small_units: t.append('small-unit')
    if edge: t.append('window-edge')
    return '+'.join(t) if t else 'candidate'

print(f'small-unit: area <= {small_cut:.0f} km² ({len(small_units)} units) | low-signal (median lit land pixels < '
      f'{LOW_SIGNAL_NLIT}): ' + ', '.join(f'{len(v)} units over {k}' for k, v in low_by_win.items()))
S['tags'] = {'small_cut_km2': small_cut, 'small_units': len(small_units),
             'low_signal': {k: len(v) for k, v in low_by_win.items()}}
'''

SPIKES = r'''
# One-year spikes and dips: the distance of a year from the midpoint of its two neighbours, against the robust
# scale (MAD) of that distance over the era's full years (units that are not low-signal); flagged when |z| > 5,
# the move is at least 25 % and the year reverses (up then down, or down then up).
def spikes(m):
    x = lw[m]
    r = x - (x.shift(1, axis=1) + x.shift(-1, axis=1)) / 2
    peak = np.sign(x.diff(axis=1)) == np.sign(x.diff(-1, axis=1))
    ok = [g for g in U.index if g not in low_full]
    sc = {1: ns.mad(r.loc[ok, F1].to_numpy().ravel()), 2: ns.mad(r.loc[ok, F2].to_numpy().ravel())}
    z = r / pd.Series({y: sc[ns.era_of(D, y)] for y in YEARS})
    hit = (z.abs() > Z_SPIKE) & (r.abs() >= MIN_EFFECT) & peak
    out = []
    for geo, y in hit.stack()[lambda v: v].index:
        y = int(y)
        out.append({'geo_id': geo, 'measure': m, 'year': y, 'anomaly_type': 'spike' if r.loc[geo, y] > 0 else 'dip',
                    'score': float(z.loc[geo, y]), 'effect': float(r.loc[geo, y]), 'window': 'all years',
                    'detail': f'one-year reversal; era-{ns.era_of(D, y)} noise scale {sc[ns.era_of(D, y)]:.3f}',
                    'context_tag': tags(geo, y, low_full, m)})
    return out, sc

spike_rows, spike_scale = [], {}
for m in SERIES:
    rows_m, spike_scale[m] = spikes(m)
    spike_rows += rows_m
spike_df = pd.DataFrame(spike_rows)
print('noise scale of a one-year reversal, by era:', {m: {f'era {k}': round(v, 3) for k, v in sc.items()} for m, sc in spike_scale.items()})
spike_df.assign(tagged=spike_df.context_tag.ne('candidate')).groupby(['measure', 'tagged']).size().unstack(fill_value=0)
'''

BREAKS = r'''
# Breaks: each unit's series in a window is cut into linear pieces of at least 3 years by an exact penalised
# least-squares search (penalty 6 sigma^2 log T per extra piece, sigma the unit's noise, floored at the panel's).
# A break is kept as a 'level shift' when the fitted jump is at least 25 %, else as a 'trend change' when the slope
# changes by at least 0.08 a year. Windows: the whole panel and each era's full years.
def breaks(m, wname):
    yrs = np.array(WINDOWS[wname])
    x = lw[m][list(yrs)]
    r = x - (x.shift(1, axis=1) + x.shift(-1, axis=1)) / 2
    sg = ns.mad(r.to_numpy().ravel()) / np.sqrt(1.5)
    low = low_by_win[wname]
    out, n_by_unit = [], {}
    for geo, row in x.iterrows():
        ok = row.notna().to_numpy()
        if ok.sum() < 3 * MIN_SEG:
            continue
        y, t = row.to_numpy()[ok], yrs[ok].astype(float)
        su = max(ns.mad(r.loc[geo].to_numpy()) / np.sqrt(1.5), sg)
        bks = ns.segment(y, t, BREAK_PEN * su ** 2 * np.log(len(y)), min_size=MIN_SEG)
        e, kept = [0] + bks, 0
        for s0, b, s1 in zip(e[:-2], e[1:-1], e[2:]):
            cl, cr = ns.seg_fit(t[s0:b], y[s0:b]), ns.seg_fit(t[b:s1], y[b:s1])
            jump = (cr[0] + cr[1] * t[b]) - (cl[0] + cl[1] * t[b])
            dslope = cr[1] - cl[1]
            if abs(jump) >= MIN_EFFECT:
                kind = 'level shift'
            elif abs(dslope) >= SLOPE_MIN:
                kind = 'trend change'
            else:
                continue
            kept += 1
            edge = b in (MIN_SEG, len(y) - MIN_SEG)
            out.append({'geo_id': geo, 'measure': m, 'year': int(t[b]), 'anomaly_type': kind, 'score': float(jump / su),
                        'effect': float(jump), 'window': wname,
                        'detail': f'piecewise-linear break; slope {cl[1]:+.3f} -> {cr[1]:+.3f} a year',
                        'context_tag': tags(geo, int(t[b]), low, m, edge)})
        n_by_unit[geo] = kept
    return out, pd.Series(n_by_unit, dtype=float)

break_rows, break_units = [], {}
for m in SERIES:
    for w in WINDOWS:
        rows_m, break_units[(m, w)] = breaks(m, w)
        break_rows += rows_m
break_df = pd.DataFrame(break_rows)

fig, axes = plt.subplots(1, 3, figsize=(16, 3.0))
for ax, w in zip(axes, WINDOWS):
    b = break_df[(break_df.measure == M) & (break_df.window == w)]
    cnt = b.year.value_counts().reindex(WINDOWS[w], fill_value=0)
    ax.bar(cnt.index, cnt.values, color=['#d62728' if y in SEAM_YEARS else '#ff7f0e' if y in STEP_YEARS else '#4c72b0' for y in cnt.index])
    ax.set_title(f'{M}: break years, {w}', fontsize=9)
fig.tight_layout(); plt.show()

# Level shifts of the whole-panel window in the seam years, by fifth: how many units the seam cuts.
fifth = U.fifth
seam_ls = {}
for m in SERIES:
    b = break_df[(break_df.measure == m) & (break_df.window == WFULL) & (break_df.anomaly_type == 'level shift')
                 & break_df.year.isin(SEAM_YEARS)]
    seam_ls[m] = (fifth.loc[b.geo_id.unique()].value_counts().reindex(range(1, 6), fill_value=0)
                  / fifth.value_counts().reindex(range(1, 6)))
seam_tab = pd.DataFrame(seam_ls)
seam_tab.index = [f'fifth {q}' for q in seam_tab.index]
seam_n = {m: int(break_df[(break_df.measure == m) & (break_df.window == WFULL) & (break_df.anomaly_type == 'level shift')
                          & break_df.year.isin(SEAM_YEARS)].geo_id.nunique()) for m in SERIES}
print(f'share of units with a level shift in the seam years {sorted(SEAM_YEARS)}, window {WFULL}, by fifth:')
display(seam_tab)
brk = pd.DataFrame({(m, w): {'units with a break': int((v > 0).sum()), 'breaks': int(v.sum()),
                             'in the seam years': int(((break_df.measure == m) & (break_df.window == w) & break_df.year.isin(SEAM_YEARS)).sum()),
                             'in 2016-2018': int(((break_df.measure == m) & (break_df.window == w) & break_df.year.isin(STEP_YEARS)).sum())}
                    for (m, w), v in break_units.items()}).T
brk.index.names = ['series', 'window']
display(brk)
'''

SPATIAL = r'''
# Spatial outliers, the four series: LISA HL and LH units that pass the FDR (the own measure's were computed
# above), for the last-year level and the change within each era; and units whose change within an era is out
# of line with their neighbours' average change (robust z > 3.5 and a gap of at least 25 %).
def spatial_flags(m):
    out = []
    for k, (v0, win, y, lowwin) in LISA_VARS.items():
        v = v0 if m == M else (lwf[m][YEARS[-1]] if k.startswith('level') else
                               lwf[m][int(win.split('-')[1])] - lwf[m][int(win.split('-')[0])])
        L = lisa_own[k] if m == M else ns.lisa(v.to_numpy(), D, permutations=LISA_PERM, seed=ns.SEED)
        for geo in L.index[L.quad.isin(['HL', 'LH']) & (L.q < ALPHA)]:
            out.append({'geo_id': geo, 'measure': m, 'year': y, 'anomaly_type': f'LISA {L.quad[geo]} ({k})',
                        'score': float(L.Ii[geo]), 'effect': float(v[geo]), 'window': win,
                        'detail': f'local Moran: two-sided p {L.p_two[geo]:.4f}, BH q {L.q[geo]:.3f} (folded p {L.p_dir[geo]:.4f})',
                        'context_tag': tags(geo, y, low_by_win[lowwin], m)})
        if k.startswith('change'):
            gap = v - libpysal.weights.lag_spatial(D.W, v.to_numpy())
            z = (gap - gap.median()) / ns.mad(gap.to_numpy())
            a, b = win.split('-')
            for geo in z.index[(z.abs() > Z_SPATIAL) & (gap.abs() >= MIN_EFFECT)]:
                out.append({'geo_id': geo, 'measure': m, 'year': y, 'anomaly_type': f'change out of line with neighbours ({a}→{b})',
                            'score': float(z[geo]), 'effect': float(gap[geo]), 'window': win,
                            'detail': "own change minus the neighbours' average change",
                            'context_tag': tags(geo, y, low_by_win[lowwin], m)})
    return out

spatial_df = pd.DataFrame([r for m in SERIES for r in spatial_flags(m)])
print(f'{len(spatial_df)} spatial-outlier flags over the four series, on {spatial_df.geo_id.nunique() if len(spatial_df) else 0} units')
if len(spatial_df):
    display(pd.crosstab(spatial_df.anomaly_type, spatial_df.measure))
'''

CORRO = r'''
# Corroboration: for each flag of the own measure, the number of the four series that flag the same unit (any
# detector, any window) within one year; 1 = the own measure alone. The auxiliaries share the series' light, so
# agreement is not independent evidence: light per person moves with total light, which the plain mean also tracks.
ALL = pd.concat([spike_df, break_df, spatial_df], ignore_index=True)
ALL['era'] = [ns.era_label(D, y) for y in ALL.year]
idx = ALL.groupby('geo_id').apply(lambda g: list(zip(g.year, g.measure)))
order_m = list(SERIES)

def corro(geo, y):
    ms = {mm for (yy, mm) in idx[geo] if abs(yy - y) <= 1}
    return len(ms), [mm for mm in order_m if mm in ms and mm != M]

own = ALL[ALL.measure == M].copy()
cc = [corro(g, y) for g, y in zip(own.geo_id, own.year)]
own['corroboration'] = [c[0] for c in cc]
own['detail'] = [d0 + ('; also flagged within one year in: ' + ', '.join(c[1]) if c[1] else '; no auxiliary flags the unit within one year')
                 for d0, c in zip(own.detail, cc)]
own['statistic'] = STATISTIC
COLS = ['geo_id', 'ine_mun_id', 'mun_name', 'dept', 'statistic', 'year', 'era', 'window', 'anomaly_type', 'score', 'effect',
        'context_tag', 'corroboration', 'detail']
anom = (own.join(U[['ine_mun_id', 'mun_name', 'dept']], on='geo_id')[COLS]
           .sort_values(['geo_id', 'window', 'year', 'anomaly_type']).reset_index(drop=True))
OUT = ns.write_anomalies(D, anom)
print(f'wrote {ns.rel(OUT)}: {len(anom)} rows (flags of {M}, statistic = {STATISTIC}) on {anom.geo_id.nunique()} units')

kind = anom.anomaly_type.str.replace(r' \(.*\)$', '', regex=True)
TAGS = ['seam', 'partial-year', 'system-step', 'sensor-2009', 'dark/zero', 'low-signal', 'small-unit', 'window-edge']
tag_n = {tg: int(anom.context_tag.str.split('+').apply(lambda l: tg in l).sum()) for tg in TAGS}
print('flags carrying each context tag (a flag can carry several):', tag_n)
display(pd.crosstab(kind, anom.context_tag.where(anom.context_tag == 'candidate', 'tagged'), margins=True))
'''

SHORT = r'''
# The candidates: flags of the own measure with no context tag, by unit, most corroborated first. The shortlist
# is the units with a candidate flag that at least three of the four series corroborate.
cand = anom[anom.context_tag == 'candidate']
by_unit = (cand.groupby(['geo_id', 'mun_name', 'dept'])
               .agg(flags=('year', 'size'), best_corroboration=('corroboration', 'max'),
                    eras=('era', lambda v: ', '.join(sorted(set(v)))),
                    types=('anomaly_type', lambda v: ', '.join(sorted(set(v)))),
                    years=('year', lambda v: ', '.join(map(str, sorted(set(v))))))
               .sort_values(['best_corroboration', 'flags'], ascending=False))
short = by_unit[by_unit.best_corroboration >= 3]
print(f'{len(cand)} candidate flags on {len(by_unit)} units; corroboration of the candidate flags:',
      cand.corroboration.value_counts().sort_index().to_dict(), f'| shortlist (3+ series): {len(short)} units')
display(by_unit.head(15))

pick = list(by_unit.index.get_level_values('geo_id')[:6])
if pick:
    fig, axes = plt.subplots(len(pick), 4, figsize=(16, 2.0 * len(pick)), sharex=True, squeeze=False)
    for i, geo in enumerate(pick):
        for j, m in enumerate(SERIES):
            ax = axes[i, j]; shade(ax)
            ax.plot(YEARS, lw[m].loc[geo], 'k-', lw=1)
            f = ALL[(ALL.geo_id == geo) & (ALL.measure == m)]
            sp = f[f.anomaly_type.isin(['spike', 'dip'])]
            if len(sp):
                ax.plot(sp.year, lw[m].loc[geo, sp.year.tolist()], 'o', color='#d62728', ms=5)
            for yb in set(f[f.anomaly_type.isin(['level shift', 'trend change']) & f.window.isin([WE1, WE2])].year):
                ax.axvline(yb, color='#1f77b4', lw=1.2, ls='--')
            if i == 0: ax.set_title(f'log({m} + eps)', fontsize=9)
            if j == 0: ax.set_ylabel(U.loc[geo, 'mun_name'][:16], fontsize=8)
    fig.suptitle('Most corroborated candidates: red = spike or dip; blue dashes = a break found inside an era', fontsize=10, y=1.0)
    fig.tight_layout(); plt.show()

types = kind.value_counts()
S['flags'] = {
    'rows': len(anom), 'units': int(anom.geo_id.nunique()), 'by_type': {k: int(v) for k, v in types.items()},
    'by_window_type': {f'{w} | {k}': int(v) for (w, k), v in anom.assign(kind=kind).groupby(['window', 'kind']).size().items()},
    'tags': tag_n, 'candidates': len(cand), 'candidate_units': len(by_unit),
    'candidate_corroboration': {int(k): int(v) for k, v in cand.corroboration.value_counts().sort_index().items()},
    'candidates_by_era': {k: int(v) for k, v in cand.era.value_counts().items()},
    'shortlist': [{'geo_id': g, 'mun_name': n, 'dept': d0, **r.to_dict()} for (g, n, d0), r in short.iterrows()],
    'top': [{'geo_id': g, 'mun_name': n, 'dept': d0, **r.to_dict()} for (g, n, d0), r in by_unit.head(5).iterrows()],
    'spike_scale': {m: {f'era {k}': v for k, v in sc.items()} for m, sc in spike_scale.items()},
    'all_series': {m: int((ALL.measure == m).sum()) for m in SERIES},
    'seam_level_shift_units': seam_n, 'seam_level_shift_share_by_fifth': {m: seam_tab[m].to_dict() for m in SERIES},
    'breaks': {f'{m} | {w}': r.to_dict() for (m, w), r in brk.iterrows()},
    'spatial_own': int((spatial_df.measure == M).sum()) if len(spatial_df) else 0,
    'distinct': int(len(anom.assign(kind=kind).drop_duplicates(['geo_id', 'year', 'kind']))),
    'distinct_candidates': int(len(cand.assign(kind=kind[cand.index]).drop_duplicates(['geo_id', 'year', 'kind']))),
    'spikes_by_era': {f'{e} | {c}': int(v) for (e, c), v in
                      anom[kind.isin(['spike', 'dip'])].assign(c=lambda x: np.where(x.context_tag == 'candidate', 'candidate', 'tagged'),
                                                               e=lambda x: [f'era {ns.era_of(D, y)}' for y in x.year])
                      .groupby(['e', 'c']).size().items()},
}
'''

SAVE = r'''
path = ns.save_summary(D, 'anomalies', S)
print('wrote', ns.rel(path))
'''


def build(d, stat):
    b = Book()
    b.md('title')
    b.code(SETUP, dataset=d.id, statistic=stat)
    b.md('series')
    b.code(SERIES)
    b.md('series_after')
    b.md('trans')
    b.code(TRANS)
    b.md('trans_after')
    b.md('maps')
    b.code(MAPS)
    b.md('moran')
    b.code(MORAN)
    b.md('moran_after')
    b.md('lisa')
    b.code(LISA)
    b.md('lisa_after')
    b.md('conv')
    b.code(CONV)
    b.md('conv_after')
    b.md('detect')
    b.code(TAGS)
    b.code(SPIKES)
    b.md('spikes_after')
    b.code(BREAKS)
    b.md('breaks_after')
    b.code(SPATIAL)
    b.md('spatial_after')
    b.md('corro')
    b.code(CORRO)
    b.md('corro_after')
    b.code(SHORT)
    b.md('short_after')
    b.md('summary')
    b.code(SAVE)
    return b


if __name__ == '__main__':
    main(build, render, 'anomaly', 'anomalies', extra=('validation/anomalies.csv',))
