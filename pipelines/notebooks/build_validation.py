"""Builds, executes and exports datasets/<id>/notebooks/validation_<statistic>.ipynb (and .html) for the four
datasets and their two evaluated statistics (ntl_mean, ntl_pw).

    cd pipelines && unset VIRTUAL_ENV
    uv run python notebooks/build_validation.py --dataset viirs-like-original --statistic ntl_pw
    uv run python notebooks/build_validation.py --all

The notebook describes how one evaluated statistic of the dataset relates to benchmarks that do not use night lights:
levels against census population, electrification, a household asset index and SDSN Bolivia's IDS; growth
within each era against the census changes; department GDP (wild-cluster bootstrap); unit trends under
three serial-correlation models; the seam and the January 2017 step by fifth; spatial dependence; and, for
the reharmonized datasets, the link and its interval. It is a descriptive companion of the common
evaluation in evaluation/, not a second evaluation.

Ported from legacy/ntl-popweighted-bolivia-adm3-{viirs,dmsp}-like/tools/build_validation_notebook.py and
validation_notebook_narrative.py; what changed is listed in nbstats.py. The statistics run in the
notebook; validation_text.py renders the markdown from the numbers the notebook writes to
datasets/<id>/validation/notebook_summary.json (under 'statistics' / <statistic> / 'validation').
"""
from nbbuild import Book, main
from validation_text import render

SETUP = r'''
# Setup. The notebook finds the repository from its own folder (datasets/<id>/notebooks/) and reads the
# dataset that folder names, and its statistic STATISTIC (the column M of the panel). The statistics are in pipelines/notebooks/nbstats.py. Every number the text
# quotes is stored in S and written to ../validation/notebook_summary.json by the last cell.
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

DATASET = HERE.parent.name
assert DATASET == '{{dataset}}'
STATISTIC = '{{statistic}}'
B = 1999                   # bootstrap draws: the province bootstrap of r and the wild-cluster bootstrap
pd.set_option('display.width', 200); pd.set_option('display.max_columns', 30)
pd.set_option('display.float_format', ns.fmt_float); pd.set_option('display.max_rows', 80)
plt.rcParams.update({'figure.dpi': 80, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlesize': 10,
                     'axes.labelsize': 9, 'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8})

D = ns.load(DATASET, STATISTIC)
ns.spatial(D)
M, s = D.M, D.s
S = {'params': {'seed': ns.SEED, 'bootstrap_draws': B, 'moran_permutations': 999}}
print(f'{D.d.title} ({DATASET}): statistic {STATISTIC}, column `{M}`, in {s.unit}')
print('panel columns:', ', '.join(D.P.columns))
print('units', len(D.U), '| years', D.years[0], '-', D.years[-1], '| INE provinces (clusters)', D.U.prov_id.nunique(),
      '| contiguity islands attached to their nearest neighbour:', ', '.join(D.U.loc[D.islands, 'mun_name']))
'''

DATA = r'''
# The measure by year: units with light, the share at zero, the median. A zero has no logarithm, so every
# log below drops it and reports how many units remain.
z = D.X.eq(0)
era = pd.Series({y: ns.era_label(D, y) for y in D.years})
tab = pd.DataFrame({'era': era, 'units > 0': (D.X > 0).sum(), 'share zero': z.mean(),
                    'median': D.X.median(), 'p90': D.X.quantile(0.9)})
zf = pd.DataFrame({f'era {k}': z[yrs].groupby(D.U.fifth).apply(lambda g: g.to_numpy().mean())
                   for k, yrs in [(1, D.era1), (2, D.era2)]})
zf.index = [f'fifth {q}' for q in zf.index]
S['data'] = {
    'n_units': len(D.U), 'first_year': D.years[0], 'last_year': D.years[-1], 'n_prov': int(D.U.prov_id.nunique()),
    'n_dept': int(D.U.dept.nunique()), 'era1': list(s.era1), 'era2': list(s.era2), 'era_names': list(s.era_names),
    'seam': list(s.seam), 'partial': list(D.partial), 'unit': s.unit, 'source': s.source, 'label': s.label,
    'kind': D.d.kind, 'weight': D.family, 'islands': list(D.U.loc[D.islands, 'mun_name']),
    'zero_share': float(z.to_numpy().mean()), 'zero_share_era1': float(z[D.era1].to_numpy().mean()),
    'zero_share_era2': float(z[D.era2].to_numpy().mean()),
    'units_ever_zero': int(z.any(axis=1).sum()), 'units_always_zero': int(z.all(axis=1).sum()),
    'units_lit': {int(y): int((D.X[y] > 0).sum()) for y in D.years},
    'zero_share_by_fifth': {k: {int(i[-1]): float(v) for i, v in zf[k].items()} for k in zf},
}
if f'flag_rh_dark_{D.family}' in D.P:
    S['data']['rh_dark_unit_years'] = int(D.P[f'flag_rh_dark_{D.family}'].sum())
fig, ax = plt.subplots(figsize=(9, 2.6))
ax.axvspan(s.seam[0] + .5, s.seam[1] - .5, color='#fde0dd', zorder=0)
ax.plot(D.years, z.mean(), 'k-o', ms=3)
ax.set_ylabel('share of units at zero'); ax.set_title(f'{M}: share of the {len(D.U)} units at zero, by year (pink: the seam)')
plt.show()
display(zf)
tab.loc[[y for y in [1992, 1993, 2001, 2011, 2012, 2013, 2014, 2016, 2017, 2024] if y in tab.index]]
'''

A1 = r'''
# A1. Levels against census size: ln(measure) on ln census population, and on ln population density (census
# population / geodesic area), across units. Census years take their own light year, or the next one when it is
# a partial (April-December) year; for a partial year the census year itself is a sensitivity row.
rows, RESID = [], {}
pairs = [(cy, ns.light_year(D, cy), False) for cy in ns.CENSUS_YEARS] + [(cy, cy, True) for cy in ns.CENSUS_YEARS if cy in D.partial]
for cy, ly, sens in pairs:
    pop = D.cb[cy].pop_census
    df = pd.DataFrame({'lm': D.lnX[ly], 'lpop': np.log(pop), 'ldens': np.log(pop / D.area)})
    for reg, lab in [('lpop', 'ln census population'), ('ldens', 'ln population density')]:
        r, e = ns.ols(df, 'lm', [reg], D)
        rows.append({'census': cy, 'light year': ly, 'sensitivity': sens, 'regressor': lab, **r.to_dict()})
        if reg == 'lpop' and not sens:
            RESID[cy] = e
A1 = pd.DataFrame(rows)
main = A1[~A1.sensitivity]
ratio = main[['se_conley50', 'se_conley100', 'se_conley200']].div(main.se_prov, axis=0)
S['A1'] = {'rows': A1.to_dict('records'), 'conley_ratio_min': float(ratio.min().min()), 'conley_ratio_max': float(ratio.max().max())}
A1.set_index(['census', 'light year', 'regressor']).drop(columns='sensitivity')
'''

A2 = r'''
# A2. Development net of size: partial correlation of ln(measure) with census electrification (1992-2024) and
# the asset index (2001-2024), net of ln census population and ln area (family "census", Holm within it), and
# with SDSN Bolivia's IDS in its two Atlas slots (family "IDS": it has satellite-based inputs, so it is kept
# apart). 95 % interval: province bootstrap of r; p: province-clustered.
rows = []
for cy in ns.CENSUS_YEARS:
    ly = ns.light_year(D, cy)
    base = pd.DataFrame({'lm': D.lnX[ly], 'lpop': np.log(D.cb[cy].pop_census), 'larea': np.log(D.area),
                         'elec': D.cb[cy].elec_rate})
    tests = [('elec', 'electrification')]
    if cy in D.ab:
        base['asset'] = D.ab[cy].asset_index
        tests.append(('asset', 'asset index'))
    for b, lab in tests:
        rows.append({'family': 'census', 'benchmark': lab, 'year': cy, 'light year': ly,
                     **ns.partial_r(base, b, 'lm', ['lpop', 'larea'], D, B=B).to_dict()})
for slot in ns.ATLAS_SLOTS:
    ly = ns.light_year(D, slot)
    base = pd.DataFrame({'lm': D.lnX[ly], 'lpop': np.log(D.cb[slot].pop_census), 'larea': np.log(D.area), 'ids': D.ids[slot]})
    rows.append({'family': 'IDS', 'benchmark': 'IDS (SDSN Atlas)', 'year': D.ids_ref[slot], 'light year': ly,
                 **ns.partial_r(base, 'ids', 'lm', ['lpop', 'larea'], D, B=B).to_dict()})
A2 = ns.holm(pd.DataFrame(rows), by='family')
S['A2'] = {'rows': A2.to_dict('records')}
A2.set_index(['family', 'benchmark', 'year', 'light year'])
'''

A3 = r'''
# A3. Spatial dependence (global Moran's I, row-standardised queen contiguity, 999 permutations): of the level
# ln(measure), and of the residual of A1's regression on ln census population, in the census light years.
rows = {}
for cy in ns.CENSUS_YEARS:
    ly = ns.light_year(D, cy)
    for what, v in [('ln measure', D.lnX[ly]), ('A1 residual', RESID[cy])]:
        rows[(cy, ly, what)] = ns.moran(v, D)
A3 = pd.DataFrame(rows).T
A3.index.names = ['census', 'light year', 'variable']
S['A3'] = {'rows': [{'census': k[0], 'light_year': k[1], 'variable': k[2], **v} for k, v in rows.items()]}
A3
'''

B1 = r'''
# B1. Growth against census changes. For each intercensal window the light window takes the matched light
# years; a window whose light years fall in different eras crosses the seam and is labelled so (the
# evaluation's C3 is the test of those). Controls: the benchmark's initial level, the measure's own initial
# level ln m(a) (F61), ln census population and ln area. The same tests without the measure's own initial
# level are a sensitivity. Holm within each window, specification and family.
WINDOWS = []
for c0, c1 in [(1992, 2001), (2001, 2012), (2012, 2024)]:
    a, b = ns.light_year(D, c0), ns.light_year(D, c1)
    if ns.era_of(D, a) == ns.era_of(D, b):
        WINDOWS.append((c0, c1, a, b, f'within era {ns.era_of(D, a)}'))
    else:
        WINDOWS.append((c0, c1, a, b, 'crosses the seam'))
        if b - D.full2[0] >= 5:
            WINDOWS.append((c0, c1, D.full2[0], b, 'within era 2'))

def bench(k, c0, c1):
    if k == 'electrification':
        return D.cb[c1].elec_rate - D.cb[c0].elec_rate, D.cb[c0].elec_rate
    if k == 'asset index':
        return (D.ab[c1].asset_index - D.ab[c0].asset_index, D.ab[c0].asset_index) if c0 in D.ab else (None, None)
    if k == 'ln population':
        return np.log(D.cb[c1].pop_census / D.cb[c0].pop_census), None
    if k == 'IDS':
        return (D.ids[2024] - D.ids[2012], D.ids[2012]) if (c0, c1) == (2012, 2024) else (None, None)

rows = []
for c0, c1, a, b, kind in WINDOWS:
    for k in ['electrification', 'asset index', 'ln population', 'IDS']:
        y, y0 = bench(k, c0, c1)
        if y is None:
            continue
        G = pd.DataFrame({'dy': y, 'dl': D.lnX[b] - D.lnX[a], 'lm0': D.lnX[a],
                          'lpop': np.log(D.cb[c0].pop_census), 'larea': np.log(D.area)})
        ctrl0 = []
        if y0 is not None:
            G['y0'] = y0
            ctrl0 = ['y0']
        for spec, ctrl in [('own initial level', ctrl0 + ['lm0', 'lpop', 'larea']), ('without it', ctrl0 + ['lpop', 'larea'])]:
            rows.append({'census': f'{c0}->{c1}', 'light': f'{a}->{b}', 'kind': kind, 'spec': spec,
                         'family': 'IDS' if k == 'IDS' else 'census', 'benchmark': f'change in {k}',
                         **ns.partial_r(G, 'dy', 'dl', ctrl, D, B=B).to_dict()})
B1 = ns.holm(pd.DataFrame(rows), by=['light', 'spec', 'family'])
S['B1'] = {'windows': [dict(zip(['c0', 'c1', 'a', 'b', 'kind'], w)) for w in WINDOWS], 'rows': B1.to_dict('records')}
display(B1[B1.spec == 'own initial level'].drop(columns='spec').set_index(['census', 'light', 'kind', 'benchmark']))
print('Sensitivity: without the measure\'s own initial level')
B1[B1.spec == 'without it'].drop(columns='spec').set_index(['census', 'light', 'kind', 'benchmark'])[['partial_r', 'ci_lo', 'ci_hi', 'p_holm', 'n']]
'''

B1B = r'''
# B1b. Era 2 on fitted trends: each unit's change is its OLS trend of ln(measure) over the full years of era 2,
# fitted with a step from 2017 (the January 2017 input step), times the window's length, instead of the
# endpoint difference. Units with light in every year. Census changes 2012 -> 2024; controls as in B1.
yrs = D.full2
X = ns.trend_design(yrs, ns.STEP_YEAR)
Lw = D.lnX[yrs]
Lw = Lw[np.isfinite(Lw).all(axis=1)]
slope = pd.Series(Lw.to_numpy() @ (np.linalg.inv(X.T @ X) @ X.T)[1], index=Lw.index)
rows = []
for k in ['electrification', 'asset index', 'ln population', 'IDS']:
    y, y0 = bench(k, 2012, 2024)
    G = pd.DataFrame({'dy': y, 'dl': slope * (yrs[-1] - yrs[0]), 'lm0': D.lnX[yrs[0]],
                      'lpop': np.log(D.cb[2012].pop_census), 'larea': np.log(D.area)})
    ctrl = ['lm0', 'lpop', 'larea']
    if y0 is not None:
        G['y0'] = y0
        ctrl = ['y0'] + ctrl
    rows.append({'light': f'trend {yrs[0]}-{yrs[-1]}', 'family': 'IDS' if k == 'IDS' else 'census',
                 'benchmark': f'change in {k}', **ns.partial_r(G, 'dy', 'dl', ctrl, D, B=B).to_dict()})
B1b = ns.holm(pd.DataFrame(rows), by='family')
S['B1b'] = {'window': [yrs[0], yrs[-1]], 'units': int(len(Lw)), 'rows': B1b.to_dict('records')}
B1b.set_index(['light', 'family', 'benchmark'])
'''

B2 = r'''
# B2. Department GDP (INE, 9 departments): elasticity of ln GDP to ln department light within each era (the
# era's full years), with department and year fixed effects. Department light is the same measure for the
# department: the unit values weighted by land pixels (plain mean) or by WorldPop 2024 population (PW mean).
# With nine clusters CR1 standard errors over-reject, so p comes from the wild-cluster restricted bootstrap
# (Webb weights, B draws); p_t uses t(8) and is shown for comparison.
Wt = ns.dept_weights(D)
num = (D.X * Wt).groupby(D.U.dept_code).sum()
den = Wt.groupby(D.U.dept_code).sum()
Ld = (num / den).stack().rename('L').reset_index()
dg = D.gdp.merge(Ld, on=['dept_code', 'year']).assign(ly=lambda t: np.log(t.gdp_mp),
                                                    lne=lambda t: np.log(t.gdp_nonextractive_bp), ll=lambda t: np.log(t.L))
rows = {}
for k, yrs in [(1, D.full1), (2, D.full2)]:
    sub = dg[dg.year.isin(yrs)]
    rows[(f'era {k}', f'{yrs[0]}-{yrs[-1]}', 'GDP')] = ns.wild_cluster(sub, 'ly', B=B)
    rows[(f'era {k}', f'{yrs[0]}-{yrs[-1]}', 'non-extractive GDP')] = ns.wild_cluster(sub, 'lne', B=B)
B2 = pd.DataFrame(rows).T
B2.index.names = ['era', 'years', 'outcome']
S['B2'] = {'rows': [{'era': k[0], 'years': k[1], 'outcome': k[2], **v.to_dict()} for k, v in rows.items()]}
B2
'''

B3 = r'''
# B3. Unit trends within each era (F10). The OLS trend of ln(measure) over the era's full years (era 2 with a step
# from 2017), on the units with light in every year. Three tests of each unit's slope at 5 %:
#   pw_naive  Prais-Winsten with one AR(1) coefficient pooled over units from the detrended residuals (the
#             earlier packages' test; the estimate is biased towards zero in short series);
#   pw_bc     the same with the pooled AR(1) bias-corrected: the rho whose expected pooled estimate, simulated
#             for this design, equals the estimate (indirect inference);
#   fixedb    OLS with a Bartlett HAC standard error of bandwidth T (fixed-b), critical value simulated.
# trend_to_sd is the slope per year divided by the residual standard deviation of the unit's own fit.
rows, PER = {}, {}
for k, yrs, step in [(1, D.full1, None), (2, D.full2, ns.STEP_YEAR)]:
    summ, per = ns.unit_trends(D, yrs, step)
    rows[f'era {k}'] = summ
    PER[k] = per
B3 = pd.DataFrame(rows).T
S['B3'] = {'rows': rows}
fig, axes = plt.subplots(1, 2, figsize=(11, 2.8))
for ax, (k, per) in zip(axes, PER.items()):
    ax.hist(per.trend_to_sd.clip(-2, 3), bins=40, color='#4c72b0')
    ax.axvline(0, color='k', lw=.6)
    ax.set_title(f'era {k}: trend / residual s.d. ({len(per)} units)')
plt.show()
B3.drop(columns=['expected_rho_hat_at'])
'''

B4 = r'''
# B4. The seam and the January 2017 step, by fifth (the common fifths of datasets/_shared/units.csv, 1 =
# darkest). The median change of ln(measure) across the seam, and into 2017, for each fifth (units positive at
# both ends), against the medians of the ordinary windows of the same length: inside one era, with no partial
# year, not crossing January 2017 (for the step, era 2's one-year windows only).
def fifth_table(a, b, ords):
    ch = ns.change_by_fifth(D, a, b)
    O = pd.DataFrame({f'{x}->{y}': ns.change_by_fifth(D, x, y)['median'] for x, y in ords})
    t = pd.DataFrame({'units': ch.n, 'change': ch['median'], 'ordinary median': O.median(axis=1),
                      'ordinary min': O.min(axis=1), 'ordinary max': O.max(axis=1)})
    t['change minus ordinary median'] = t.change - t['ordinary median']
    t['outside ordinary range'] = (t.change < t['ordinary min']) | (t.change > t['ordinary max'])
    return t, O.shape[1]

SEAM, n_seam = fifth_table(s.seam[0], s.seam[1], ns.ordinary_windows(D, s.seam[1] - s.seam[0]))
STEP, n_step = fifth_table(2016, 2017, ns.ordinary_windows(D, 1, era_years=D.era2))
S['B4'] = {'seam': SEAM.rename_axis('fifth').reset_index().to_dict('records'), 'seam_windows': n_seam,
           'step': STEP.rename_axis('fifth').reset_index().to_dict('records'), 'step_windows': n_step}
fig, axes = plt.subplots(1, 2, figsize=(11, 3))
for ax, (t, lab) in zip(axes, [(SEAM, f'seam {s.seam[0]}->{s.seam[1]}'), (STEP, '2016->2017')]):
    t5 = t.drop(index='all')
    x = np.arange(len(t5))
    ax.bar(x, t5.change.fillna(0), color='#d62728', width=.5, label=lab)
    ax.vlines(x, t5['ordinary min'], t5['ordinary max'], color='k', lw=3, alpha=.35, label='range of ordinary windows')
    ax.axhline(0, color='k', lw=.6)
    ax.set_xticks(x); ax.set_xticklabels(list(t5.index))
    ax.set_title(f'median change of ln {M}, by fifth (Q1 darkest)'); ax.legend()
plt.show()
display(SEAM)
STEP
'''

LINK = r'''
# C. The link and its interval (reharmonized datasets). Era-1 values are the source's era-1 values times
# exp(link_ln), one link per unit (the link of the statistic's family: link_ln_mean or link_ln_pw); the 95 % interval is the value times exp(-+1.96 link_sd) in era 1 and a single
# value in era 2. An identified link is estimated from the unit's own light at the anchor and shrunk towards its
# group's prior with weight link_weight; an unidentified unit takes the prior.
w = D.family
U1 = D.P.drop_duplicates('geo_id').set_index('geo_id')
lk = U1[['fifth'] + [f'{c}_{w}' for c in ('link_ln', 'link_sd', 'link_common_sd', 'link_weight', 'link_identified')]].copy()
lk.columns = ['fifth', 'link_ln', 'link_sd', 'link_common_sd', 'link_weight', 'link_identified']
LK = pd.read_csv(D.d.folder / 'data' / 'links.csv', dtype={'geo_id': str})
LK = LK[LK.family == w].set_index('geo_id').reindex(lk.index)
lk['prior'] = LK.prior
lk['width_log'] = 2 * 1.96 * lk.link_sd
E1 = D.P[(D.P.era == 1) & (D.P[M] > 0)]
w_obs = np.log(E1[f'{M}_hi'] / E1[f'{M}_lo'])
check = float(np.abs(w_obs.to_numpy() - lk.width_log.reindex(E1.geo_id).to_numpy()).max())
dark1 = D.P[D.P.era == 1].groupby('geo_id')[f'flag_rh_dark_{w}'].mean().reindex(lk.index)
g = lk.groupby('fifth')
T = pd.DataFrame({'units': g.size(), 'identified': g.link_identified.sum(),
                  'link_ln median': g.link_ln.median(), 'link_ln p25': g.link_ln.quantile(.25), 'link_ln p75': g.link_ln.quantile(.75),
                  'link_sd median': g.link_sd.median(), 'interval width (log) median': g.width_log.median(),
                  'hi/lo ratio median': np.exp(g.width_log.median()),
                  'weight median (identified)': lk[lk.link_identified == 1].groupby('fifth').link_weight.median(),
                  'era-1 dark share': dark1.groupby(lk.fifth).mean()})
T.index = [f'fifth {q}' for q in T.index]
I2 = lk.groupby('link_identified').agg(units=('link_ln', 'size'), link_ln_median=('link_ln', 'median'),
                                       link_sd_median=('link_sd', 'median'), width_log_median=('width_log', 'median'))
I2.index = I2.index.map({1: 'identified', 0: 'prior only'})
S['C'] = {'by_fifth': T.reset_index().rename(columns={'index': 'fifth'}).to_dict('records'),
          'identified': I2.reset_index().rename(columns={'link_identified': 'kind'}).to_dict('records'),
          'n_identified': int(lk.link_identified.sum()), 'width_check_max_abs': check,
          'link_ln_median': float(lk.link_ln.median()), 'width_log_median': float(lk.width_log.median()),
          'common_sd': float(lk.link_common_sd.median()),
          'identified_share_by_fifth': lk.groupby('fifth').link_identified.mean().to_dict()}
if f'adj_2017_{w}' in D.P:
    A = D.P[D.P.year >= ns.STEP_YEAR].groupby('fifth')[f'adj_2017_{w}']
    S['C']['adj_2017'] = pd.DataFrame({'median': A.median(), 'share_equal_1': A.apply(lambda v: float((v == 1).mean())),
                                       'share_at_floor_0.5': A.apply(lambda v: float((v <= 0.5 + 1e-12).mean()))}).reset_index().to_dict('records')
fig, axes = plt.subplots(1, 2, figsize=(11, 3))
for q in range(1, 6):
    for idf, col in [(1, '#4c72b0'), (0, '#dd8452')]:
        v = lk[(lk.fifth == q) & (lk.link_identified == idf)]
        jit = np.random.default_rng(q).uniform(-.18, .18, len(v))
        axes[0].plot(q + jit + (0.2 if idf == 0 else -0.2), v.link_ln, 'o', ms=2.5, color=col,
                     label=('identified' if idf else 'prior only') if q == 1 else None)
        axes[1].plot(q + jit + (0.2 if idf == 0 else -0.2), v.width_log, 'o', ms=2.5, color=col)
axes[0].set_title('link_ln by fifth'); axes[0].legend()
axes[1].set_title('era-1 interval width, ln(hi / lo), by fifth')
for ax in axes:
    ax.set_xticks(range(1, 6)); ax.set_xticklabels([f'Q{q}' for q in range(1, 6)])
plt.show()
print('largest |ln(hi/lo) - 3.92 link_sd| over era-1 unit-years with light:', f'{check:.1e}')
display(T)
display(I2)
pd.DataFrame(S['C'].get('adj_2017', []))
'''

WEIGHT = r'''
# D. Population behind the measure (F60). The PW mean weights light by WorldPop 2024, fixed for every year;
# light per person in these notebooks always divides by census population, interpolated between the four
# censuses (datasets/_shared/bolivia343_population_annual_census.csv). Here: WorldPop 2024's unit totals
# against the 2024 census.
wp = D.P.drop_duplicates('geo_id').set_index('geo_id').pop_wp_2024.reindex(D.U.index)
c24 = D.cb[2024].pop_census
lr = np.log(wp / c24)
dep = (wp.groupby(D.U.dept).sum() / c24.groupby(D.U.dept).sum() - 1).sort_values()
from scipy import stats as _st
S['D'] = {'wp_total': float(wp.sum()), 'census_total': float(c24.sum()), 'median_ratio': float(np.exp(lr.median())),
          'p05_ratio': float(np.exp(lr.quantile(.05))), 'p95_ratio': float(np.exp(lr.quantile(.95))),
          'spearman': float(_st.spearmanr(wp, c24)[0]), 'dept_min': [dep.index[0], float(dep.iloc[0])],
          'dept_max': [dep.index[-1], float(dep.iloc[-1])], 'pw': D.family == 'pw'}
display(pd.Series({k: v for k, v in S['D'].items() if not isinstance(v, list)}).to_frame('value'))
(100 * dep).round(1).to_frame('WorldPop 2024 / census 2024 - 1, %')
'''

SAVE = r'''
path = ns.save_summary(D, 'validation', S)
print('wrote', ns.rel(path))
'''


def build(d, stat):
    b = Book()
    b.md('title')
    b.code(SETUP, dataset=d.id, statistic=stat)
    b.md('reading')
    b.md('data')
    b.code(DATA)
    b.md('A')
    b.code(A1)
    b.md('A1')
    b.code(A2)
    b.md('A2')
    b.code(A3)
    b.md('A3')
    b.md('B')
    b.code(B1)
    b.md('B1')
    b.code(B1B)
    b.md('B1b')
    b.code(B2)
    b.md('B2')
    b.code(B3)
    b.md('B3')
    b.code(B4)
    b.md('B4')
    if d.kind == 'reharmonized':
        b.md('C')
        b.code(LINK)
        b.md('C_after')
    b.md('D')
    b.code(WEIGHT)
    b.md('D_after')
    b.md('summary')
    b.code(SAVE)
    return b


if __name__ == '__main__':
    main(build, render, 'validation', 'validation')
