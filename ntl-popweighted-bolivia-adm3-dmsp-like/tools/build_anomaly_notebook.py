"""Builds exports/ntl-popweighted-bolivia-adm3-dmsp-like/bolivia343_dmsplike_space_time_anomalies.ipynb.

A fork of the VIIRS-like panel's builder (../ntl-popweighted-bolivia-adm3-viirs-like/tools/
build_anomaly_notebook.py, version 3.1). The DETECTORS ARE UNCHANGED (AUDIT.md §1.5): the seed, the
log(x + eps) rule, |z| > 5 for spikes and dips, the x6-BIC PELT penalty, the 25 % / 8 %-per-year effect
floors, the low-signal and small-unit tags and the window-edge tag. What the light source changes:
  - the eras are DMSP-OLS (1992-2013) and VIIRS-derived (2014-2024); there is no partial year;
  - the windows are 1992-2024, 1992-2013 and 2014-2024;
  - the context tags are `switch` (flags in 2013-2015, the change of instrument) and `sensor-2009`
    (2008-2011, the 2009 dip and 2010 rise that AUDIT.md PT3 tests), and `system-step` (2016-2018),
    because the pre-registered VT-F test shipped `vnl_phase` (SYSTEM_STEP_ON below);
  - lit means DN > 0; the light is in digital numbers, not radiance;
  - the shortlist counts candidate flags in BOTH eras, which are both observations.

Code cells live here; the markdown narrative is read from a JSON file written by
anomaly_notebook_narrative.py, so the prose is written AFTER an execution and describes actual results.
Run from exports/ntl-popweighted-bolivia-adm3-dmsp-like/:
    ~/miniforge3/bin/python tools/anomaly_notebook_narrative.py /tmp/narrative.json
    ~/miniforge3/bin/python tools/build_anomaly_notebook.py bolivia343_dmsplike_space_time_anomalies.ipynb /tmp/narrative.json
    ~/miniforge3/bin/jupyter nbconvert --to notebook --execute --inplace bolivia343_dmsplike_space_time_anomalies.ipynb
    ~/miniforge3/bin/jupyter nbconvert --to html bolivia343_dmsplike_space_time_anomalies.ipynb
"""
import json
import sys
from pathlib import Path

import nbformat as nbf

OUT = Path(sys.argv[1])
NARR = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')) if len(sys.argv) > 2 else {}
cells = []


def md(key, default='*(narrative pending)*'):
    cells.append(nbf.v4.new_markdown_cell(NARR.get(key, default)))


def code(src):
    cells.append(nbf.v4.new_code_cell(src.strip('\n')))


# ================================================================================================
md('title', '# Bolivia 343, DMSP-like — space-time dynamics and anomalies')

code(r'''
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

import libpysal
import mapclassify
from esda.moran import Moran, Moran_Local
from giddy.markov import Markov, Spatial_Markov
import ruptures as rpt

warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)
warnings.filterwarnings('ignore', category=RuntimeWarning)
pd.set_option('display.width', 170)
pd.set_option('display.max_columns', 30)
pd.set_option('display.precision', 4)
plt.rcParams.update({'figure.dpi': 85, 'savefig.dpi': 85, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.titlesize': 10, 'axes.labelsize': 9,
                     'xtick.labelsize': 8, 'ytick.labelsize': 8, 'legend.fontsize': 8})

DATA     = Path('dmsp-like-via-bolivia343-boundaries')
PANEL    = DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.csv'
BOUNDS   = DATA / 'ntl_popw_bolivia343_annual_boundaries.geojson'   # the VIIRS-like panel's, copied unchanged
ANOM_OUT = DATA / 'bolivia343_dmsplike_anomalies.csv'
POPC     = DATA / 'bolivia343_population_annual_census.csv'          # per-person light on census population

SEED = 20261201
FULL = (1992, 2024)                 # the whole panel
DMSP = (1992, 2013)                 # DMSP-OLS years (de-bloomed, top-coding corrected)
VD   = (2014, 2024)                 # VIIRS-derived years (VIIRS turned into DMSP-like DN by a model trained on 2013)
WINDOWS = [FULL, DMSP, VD]
def wname(win):
    return f'{win[0]}-{win[1]}'
# Chiovelli et al. (2026), section 1, and the authors' code: 1992-2013 are DMSP-OLS annual composites;
# from 2014 the values are EOG's annual VIIRS (VNL v2) passed through an extremely randomised trees model
# trained on 2013. Two instruments, joined at 2013 -> 2014.
DMSP_END = 2013
SWITCH_YEARS = {2013, 2014, 2015}          # a flag in these years is first suspected of being the switch
SENSOR_2009_YEARS = {2008, 2009, 2010, 2011}   # ... in these, of being the 2009 dip / 2010 rise (AUDIT.md PT3)
# The January 2017 step of EOG's VIIRS inputs (VIIRS-like audit, R2). The pre-registered VT-F test (AUDIT.md
# §1.7, item 8; bolivia343_dmsplike_measurement_tests.json) found it in this series too: over 2016 -> 2017 the
# dimmest fifth's median change is +0.242 log points in PWMean_NTL and +0.387 in the lit share, both outside
# their prediction intervals, so vnl_phase ships and flags in 2016-2018 are tagged `system-step`.
SYSTEM_STEP_ON = True
SYSTEM_STEP_YEARS = {2016, 2017, 2018}
Z_SPIKE   = 5.0                     # robust-z threshold for one-year spikes / dips (heavy tails: see §6)
Z_SPATIAL = 3.5                     # robust-z threshold for "out of line with neighbours"
MIN_EFFECT = np.log(1.25)           # nothing smaller than a 25 % move is reported as an anomaly
SLOPE_MIN = 0.08                    # ... nor a trend change smaller than 8 % per year
BREAK_PEN = 6.0                     # PELT penalty = BREAK_PEN * sigma^2 * log(T)  (BIC would be ~3)
MIN_SEG   = 3                       # shortest segment PELT may create (years)
LOW_SIGNAL_NLIT = 25                # a unit with median N_Lit below this is 'low-signal'
print('ruptures', rpt.__version__, '| libpysal', libpysal.__version__, '| geopandas', gpd.__version__)
''')

md('s0')

code(r'''
panel = pd.read_csv(PANEL, dtype={'geo_id': str, 'ine_mun_id': str})
gdf = gpd.read_file(BOUNDS, engine='pyogrio').sort_values('geo_id').reset_index(drop=True)

EXPECTED_COLS = ['geo_id', 'ine_mun_id', 'name', 'name_ascii', 'dept', 'unit_type', 'year', 'date',
                 'Sum_NTL', 'Mean_NTL', 'PWMean_NTL', 'N_Lit', 'N_Valid', 'PWObsShare',
                 'Population', 'Area_km2', 'AreaEA_km2', 'SumArea_NTL', 'N_LitW', 'N_ValidW',
                 'SumLit_NTL', 'PWMeanTV_NTL',
                 'N_LitT', 'N_LitTW', 'Mean_NTL_T', 'SumLit_NTL_T', 'N_Gt63', 'SumGt63_NTL']   # the script's OUT_COLS
checks = {
    'columns == the script\'s OUT_COLS':     list(panel.columns) == EXPECTED_COLS,
    'rows == 343 x 33':                      len(panel) == 343 * 33,
    '343 units':                             panel.geo_id.nunique() == 343,
    'years 1992..2024':                      sorted(panel.year.unique()) == list(range(1992, 2025)),
    'no duplicate (geo_id, year)':           not panel.duplicated(['geo_id', 'year']).any(),
    'ine_mun_id kept as 6-digit text':       panel.ine_mun_id.str.fullmatch(r'\d{6}').all(),
    'Population constant within a unit':     panel.groupby('geo_id').Population.nunique().eq(1).all(),
    'Mean_NTL blank exactly when N_Lit = 0': panel.Mean_NTL.isna().eq(panel.N_Lit.eq(0)).all(),
    'boundaries: 343 unique geo_id':         len(gdf) == 343 and gdf.geo_id.is_unique,
    'boundaries: same keys as the panel':    set(gdf.geo_id) == set(panel.geo_id),
    'boundaries: geometry on every feature': gdf.geometry.notna().all() and not gdf.is_empty.any(),
    'boundaries: (Multi)Polygon only':       gdf.geom_type.isin(['Polygon', 'MultiPolygon']).all(),
}
for k, v in checks.items():
    print(f'{"PASS" if v else "FAIL"}  {k}')
assert all(checks.values()), 'a delivered-file check failed — stop and inspect'

units = panel.drop_duplicates('geo_id').set_index('geo_id')
both = units[['Population', 'Area_km2', 'AreaEA_km2']].join(
    gdf.set_index('geo_id')[['Population', 'Area_km2', 'AreaEA_km2']], rsuffix='_geo')
for c in ['Population', 'Area_km2', 'AreaEA_km2']:
    rel = (both[c] - both[c + '_geo']).abs() / both[c].abs().clip(lower=1e-9)
    print(f'max |rel diff| panel vs boundary file, {c}: {rel.max():.1e}')
ea = gdf.to_crs('ESRI:102033').area / 1e6
print(f'max |equal-area of the delivered geometry / AreaEA_km2 - 1|: '
      f'{(ea / gdf.AreaEA_km2 - 1).abs().max():.1e}')
print(f'\nTotal population (fixed 2024 weight): {units.Population.sum():,.0f}')
''')

md('s0b')

code(r'''
popc = pd.read_csv(POPC, dtype={'geo_id': str, 'ine_mun_id': str})[['geo_id', 'year', 'pop_census']]
panel = panel.merge(popc, on=['geo_id', 'year'], how='left', validate='1:1')
assert panel.pop_census.notna().all()
panel['SumPC_NTL'] = panel.Sum_NTL / panel.pop_census   # light per person, CENSUS population
panel['LitShare']  = panel.N_LitW / panel.N_ValidW      # share of the unit's land that is lit (DN > 0), coverage-weighted

MEASURES = {
    'PWMean_NTL': 'Population-weighted mean DN',
    'SumPC_NTL':  'Total light per person (census population), DN x pixels per person',
    'Mean_NTL':   'Mean DN over LIT pixels (DN > 0)',
    'LitShare':   'Share of observed pixels that are lit (DN > 0)',
}
# One transform for all four, so that "a 25 % move" means the same thing everywhere:
# y = log(x + eps), eps = one tenth of the measure's median positive value. Far above eps this is a
# plain log (changes are relative); near zero it stops a dark unit's 0 -> 1 DN from being "infinite".
EPS = {m: 0.1 * panel.loc[panel[m] > 0, m].median() for m in MEASURES}
YEARS = list(range(FULL[0], FULL[1] + 1))
order = gdf.geo_id.tolist()
wide  = {m: panel.pivot(index='geo_id', columns='year', values=m).loc[order, YEARS] for m in MEASURES}
lw    = {m: np.log(wide[m] + EPS[m]) for m in MEASURES}           # Mean_NTL keeps its NaNs here
lwf   = {m: lw[m].fillna(np.log(EPS[m])) for m in MEASURES}       # ... and reads 0 where spatial tools need a value
nlit  = panel.pivot(index='geo_id', columns='year', values='N_Lit').loc[order, YEARS]
meta  = units.loc[order, ['ine_mun_id', 'name', 'dept', 'unit_type', 'Population', 'AreaEA_km2']]
print('eps per measure:', {m: float(f'{v:.3g}') for m, v in EPS.items()})
print('Sum_NTL is analysed through SumPC_NTL. The census population is interpolated geometrically '
      'between census dates, so log SumPC differs from log Sum by a SMOOTH path per unit: their '
      'one-year anomalies coincide, and the level of SumPC is the credible per-person one (QUALITY §1).')
panel[list(MEASURES)].describe().T
''')

# ================================================================================================
md('s1')

code(r'''
cov = panel.groupby('year').agg(
    min_N_Valid=('N_Valid', 'min'), min_PWObsShare=('PWObsShare', 'min'),
    dark_units=('Sum_NTL', lambda s: int((s == 0).sum())),         # no light at all
    no_lit_px_units=('N_Lit', lambda s: int((s == 0).sum())),      # no lit pixel (DN > 0) touching the unit
    blank_Mean_NTL=('Mean_NTL', lambda s: int(s.isna().sum())),
    blank_PWMean=('PWMean_NTL', lambda s: int(s.isna().sum())))
print(f'PWObsShare >= {cov.min_PWObsShare.min():.6f} in every year; smallest N_Valid {cov.min_N_Valid.min()} pixels.')
cov.T
''')

code(r'''
# Lit means DN > 0, i.e. all positive light, so "no lit pixel" (N_Lit = 0, Mean_NTL blank) and "no light at
# all" (Sum_NTL = 0) differ only where the 93 m sub-grid gives a unit a sliver of a lit pixel that no whole
# light pixel of the unit carries (or the reverse).
unlit = panel[panel.N_Lit == 0]
print(f'{unlit.geo_id.nunique()} units have no lit pixel (N_Lit = 0, Mean_NTL blank) in at least one '
      f'year: {len(unlit)} unit-years; {int((unlit.year <= DMSP_END).sum())} of them in the DMSP years (to {DMSP_END}).')
dark = panel[panel.Sum_NTL == 0]
print(f'{dark.geo_id.nunique()} units have no light at all (Sum_NTL = 0) in at least one '
      f'year: {len(dark)} unit-years; {int((dark.year <= DMSP_END).sum())} of them in the DMSP years (to {DMSP_END}).')
(dark.groupby(['geo_id', 'name', 'dept'])
     .agg(dark_years=('year', 'count'), first=('year', 'min'), last=('year', 'max'),
          population=('Population', 'first'))
     .sort_values('dark_years', ascending=False).head(12))
''')

md('s1b')

code(r'''
nat = panel.groupby('year').apply(lambda g: pd.Series({
    'Total light': g.Sum_NTL.sum(),
    'Lit share': g.N_LitW.sum() / g.N_ValidW.sum(),
    'Mean lit DN': g.SumLit_NTL.sum() / g.N_LitW.sum(),           # lit = DN > 0: SumLit_NTL is all the light
    'Pop-weighted DN': np.average(g.PWMean_NTL, weights=g.Population)}))
dnat = np.log(nat).diff()
# Total light = lit area x mean lit DN (lit = DN > 0, so the identity is exact up to the grids). A real
# change in activity moves TOTAL light. A change in how an instrument separates lit from unlit pixels moves
# the two factors in OPPOSITE directions and leaves the total nearly unchanged. That opposite-sign
# signature is what the switch test looks for.
dnat['composition shift'] = np.where(np.sign(dnat['Lit share']) != np.sign(dnat['Mean lit DN']),
                                     np.minimum(dnat['Lit share'].abs(), dnat['Mean lit DN'].abs()), 0)

fig, ax = plt.subplots(figsize=(12, 3.6))
for c, col in zip(['Total light', 'Lit share', 'Mean lit DN'], ['k', '#1f77b4', '#d62728']):
    ax.plot(dnat.index, dnat[c], '-o', ms=3, color=col, label=f'Δlog {c}')
ax.axhline(0, color='0.6', lw=.6); ax.axvspan(DMSP_END + .5, DMSP_END + 1.5, color='#fde0dd', zorder=0)
ax.set_title('National year-on-year change: total light vs its two factors (pink = 2014, the first VIIRS-derived year)')
ax.legend()
plt.show()
dnat.round(3).loc[dnat['composition shift'].abs().sort_values(ascending=False).index[:8]]
''')

code(r'''
def transition_table(col):
    d = lw[col].diff(axis=1).iloc[:, 1:]                       # unit-level change INTO each year
    med = d.median()
    den = 1.4826 * (med - med.median()).abs().median()
    # Where the median unit's value does not move in most years (LitShare in many dark units), the robust
    # scale is ~0 and z is undefined for it: reported blank (a guard kept from the VIIRS-like notebook).
    z = (med - med.median()) / den if den > 1e-6 else med * np.nan
    return pd.DataFrame({'median unit change': med, 'robust z': z})

trans = {m: transition_table(m) for m in MEASURES}
zt = pd.DataFrame({m: trans[m]['robust z'] for m in MEASURES})
fig, axes = plt.subplots(1, 4, figsize=(16, 3.2), sharex=True)
for ax, m in zip(axes, MEASURES):
    t = trans[m]['median unit change']
    ax.bar(t.index, t.values, color=['#d62728' if y == DMSP_END + 1 else ('#ff7f0e' if y in (2009, 2010) else '#8c8c8c')
                                     for y in t.index])
    ax.axhline(0, color='k', lw=.6); ax.set_title(f'{m}: median unit change into year')
fig.tight_layout(); plt.show()
print('Rank among all 32 transitions (1 = largest |median change|) of the change INTO 2014 (the switch), '
      'into 2009 and into 2010:',
      {m: {y: int(trans[m]['median unit change'].abs().rank(ascending=False)[y]) for y in (2014, 2009, 2010)}
       for m in MEASURES})
zt.loc[[1993, 2003, 2009, 2010, 2011, 2013, 2014, 2015, 2017, 2020, 2021, 2022]].round(1)
''')

code(r'''
# WHO does the switch hit? The 2013 -> 2014 change, by how bright the unit was in 2013 (its last DMSP year).
q = pd.qcut(wide['PWMean_NTL'][DMSP_END].rank(method='first'), 5, labels=['Q1 dimmest', 'Q2', 'Q3', 'Q4', 'Q5 brightest'])
switch_by_q = pd.DataFrame({m: (lw[m][DMSP_END + 1] - lw[m][DMSP_END]).groupby(q).median() for m in MEASURES})
typical = pd.DataFrame({m: lw[m].diff(axis=1)[[y for y in YEARS[1:] if y not in (2009, 2010, DMSP_END + 1)]].stack()
                           .groupby(level=0).median().groupby(q).median() for m in MEASURES})
display(pd.concat({f'median Δlog {DMSP_END}→{DMSP_END + 1}': switch_by_q,
                   'median Δlog in a typical year': typical}, axis=1).round(3))
''')

md('s1c')

code(r'''
# THE 2009-2010 PAIR, described (AUDIT.md PT3 tests it under frozen rules; this is only the view). In 2009
# no pixel over Bolivia reaches the top-coding range (the year's maximum DN is 54: the Earth Engine script's
# DN check, AUDIT.md §1.1, not computed here), and 2010 rises again.
# Nationally, and by how bright the unit was in 2008: the changes into 2009, 2010 and 2011, against a
# typical DMSP year.
q08 = pd.qcut(wide['PWMean_NTL'][2008].rank(method='first'), 5, labels=['Q1 dimmest', 'Q2', 'Q3', 'Q4', 'Q5 brightest'])
pair = {f'median Δlog {a}→{b}': pd.DataFrame({m: (lw[m][b] - lw[m][a]).groupby(q08).median() for m in MEASURES})
        for a, b in [(2008, 2009), (2009, 2010), (2010, 2011)]}
typical_dmsp = pd.DataFrame({m: lw[m].diff(axis=1)[[y for y in range(FULL[0] + 1, DMSP_END + 1)
                                                    if y not in (2009, 2010, 2011)]].stack()
                                 .groupby(level=0).median().groupby(q08).median() for m in MEASURES})
display(pd.concat({**pair, 'median Δlog, typical DMSP year': typical_dmsp}, axis=1).round(3))
dnat.loc[[2007, 2008, 2009, 2010, 2011, 2012]].round(3)
''')

# ================================================================================================
md('s2')

code(r'''
def shade(ax):
    ax.axvspan(FULL[0] - .5, DMSP_END + .5, color='0.93', zorder=0)
    ax.axvspan(DMSP_END + .5, DMSP_END + 1.5, color='#fde0dd', zorder=0)

fig, axes = plt.subplots(1, 4, figsize=(16, 3.2))
for ax, c in zip(axes, nat.columns):
    shade(ax); ax.plot(nat.index, nat[c], 'k-o', ms=3); ax.set_title(f'National {c.lower()}')
fig.suptitle('grey = DMSP-OLS 1992–2013 · pink = 2014, the first VIIRS-derived year · white = VIIRS-derived', fontsize=9, y=1.03)
fig.tight_layout(); plt.show()
nat.loc[[1992, 1993, 2000, 2008, 2009, 2010, 2013, 2014, 2019, 2020, 2024]].round(3)
''')

code(r'''
dept = panel.groupby(['dept', 'year']).apply(lambda g: pd.Series({
    'PWMean': np.average(g.PWMean_NTL, weights=g.Population),
    'Light per person': g.Sum_NTL.sum() / g.Population.sum()})).reset_index()
fig, axes = plt.subplots(1, 2, figsize=(15, 4))
for ax, c in zip(axes, ['PWMean', 'Light per person']):
    shade(ax)
    sns.lineplot(data=dept, x='year', y=c, hue='dept', ax=ax, lw=1.4)
    ax.set_yscale('log'); ax.set_title(f'Department {c} (log scale)'); ax.legend(ncol=3, fontsize=7)
fig.tight_layout(); plt.show()

top10 = meta.Population.nlargest(10).index
fig, ax = plt.subplots(figsize=(15, 3.8)); shade(ax)
for g in top10:
    ax.plot(YEARS, wide['PWMean_NTL'].loc[g], label=meta.loc[g, 'name'][:24], lw=1.3)
ax.set_title('PWMean_NTL — the ten most populous municipalities'); ax.legend(ncol=5, fontsize=7)
plt.show()
dpw = dept.pivot(index='year', columns='dept', values='PWMean')
growth = pd.DataFrame({'1992→2013 (DMSP)':            np.log(dpw.loc[DMSP[1]] / dpw.loc[DMSP[0]]),
                       '2014→2024 (VIIRS-derived)':   np.log(dpw.loc[VD[1]] / dpw.loc[VD[0]]),
                       '2013→2014 (the switch)':      np.log(dpw.loc[VD[0]] / dpw.loc[DMSP[1]])})
growth.sort_values('2014→2024 (VIIRS-derived)', ascending=False).round(3)
''')

# ================================================================================================
md('s3')

code(r'''
gplot = gdf[['geo_id', 'geometry']].copy()
gplot['geometry'] = gplot.geometry.simplify(0.004)      # ~400 m — for drawing only, never for analysis
MAP_YEARS = [1992, 2000, 2008, 2013, 2018, 2024]

def small_multiples(col):
    vals = lwf[col][MAP_YEARS]
    vmin, vmax = np.nanpercentile(vals.values, [2, 99])
    fig, axes = plt.subplots(2, 3, figsize=(12, 8.4))
    for ax, y in zip(axes.flat, MAP_YEARS):
        gplot.assign(v=vals[y].values).plot(column='v', ax=ax, cmap='magma', vmin=vmin, vmax=vmax,
                                            linewidth=0)
        ax.set_title(f'{y}' + ('  (DMSP)' if y <= DMSP_END else '  (VIIRS-derived)')); ax.set_axis_off()
    sm = mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(vmin, vmax), cmap='magma')
    fig.colorbar(sm, ax=axes, fraction=.02, pad=.01, label=f'log({col} + ε)')
    fig.suptitle(MEASURES[col], fontsize=11)
    plt.show()

for col in MEASURES:
    small_multiples(col)
''')

code(r'''
fig, axes = plt.subplots(3, 4, figsize=(16, 12))
for j, col in enumerate(MEASURES):
    for i, (a, b) in enumerate([DMSP, VD, (DMSP_END, DMSP_END + 1)]):
        g = lwf[col][b] - lwf[col][a]
        lim = np.nanpercentile(np.abs(g), 97)
        gplot.assign(v=g.values).plot(column='v', ax=axes[i, j], cmap='RdBu_r', vmin=-lim, vmax=lim,
                                      linewidth=0, legend=True, legend_kwds={'shrink': .55})
        axes[i, j].set_title(f'{col}: Δlog {a}→{b}'); axes[i, j].set_axis_off()
fig.suptitle('Change within each era (rows 1-2) and across the switch itself (row 3): red = brighter, blue = dimmer',
             fontsize=10)
fig.tight_layout(); plt.show()
''')

# ================================================================================================
md('s4')

code(r'''
w_q = libpysal.weights.Queen.from_dataframe(gdf, use_index=False, silence_warnings=True)
islands = list(w_q.islands)
w_knn = libpysal.weights.KNN.from_dataframe(gdf.set_geometry(gdf.representative_point()), k=1)
w = libpysal.weights.attach_islands(w_q, w_knn) if islands else w_q
w.transform = 'r'
card = pd.Series(w.cardinalities)
print('Queen islands (no shared border):', [meta.iloc[i]['name'] for i in islands],
      '-> attached to their nearest neighbour')
print(f'n = {w.n}, neighbours: mean {card.mean():.2f}, min {card.min()}, max {card.max()}')

np.random.seed(SEED)
moran = {m: pd.DataFrame([(y, *(lambda mi: (mi.I, mi.p_sim))(Moran(lwf[m][y].values, w, permutations=999)))
                          for y in YEARS], columns=['year', 'I', 'p_sim']).set_index('year')
         for m in MEASURES}
fig, ax = plt.subplots(figsize=(12, 3.6)); shade(ax)
for m in MEASURES:
    ax.plot(YEARS, moran[m].I, '-o', ms=3, label=m)
ax.set_title("Global Moran's I per year (queen + nearest neighbour for the island, row-standardised)")
ax.legend(); plt.show()
print('Largest permutation p-value over all years (999 permutations):',
      {m: round(moran[m].p_sim.max(), 3) for m in MEASURES})
pd.DataFrame({m: moran[m].I for m in MEASURES}).loc[[1992, 2000, 2008, 2009, 2010, 2013, 2014, 2018, 2024]].round(3)
''')

code(r'''
LISA_COLORS = {'HH': '#d7191c', 'LL': '#2c7bb6', 'LH': '#abd9e9', 'HL': '#fdae61', 'ns': '#ececec'}
QUAD = {1: 'HH', 2: 'LH', 3: 'LL', 4: 'HL'}

def lisa(values, alpha=0.05):
    lm = Moran_Local(values, w, permutations=999, seed=SEED)
    lab = np.array([QUAD[q] for q in lm.q], dtype=object)
    lab[lm.p_sim >= alpha] = 'ns'
    return lab, lm

fig, axes = plt.subplots(2, 3, figsize=(13, 8.6))
lisa_counts = {}
for i, col in enumerate(['PWMean_NTL', 'SumPC_NTL']):
    for j, y in enumerate([1992, 2013, 2024]):
        lab, _ = lisa(lwf[col][y].values)
        lisa_counts[(col, y)] = pd.Series(lab).value_counts()
        gplot.plot(color=[LISA_COLORS[c] for c in lab], ax=axes[i, j], linewidth=0)
        axes[i, j].set_title(f'LISA {col} {y}'); axes[i, j].set_axis_off()
fig.legend(handles=[mpl.patches.Patch(color=v, label=k) for k, v in LISA_COLORS.items()],
           loc='lower center', ncol=5)
plt.show()
pd.DataFrame(lisa_counts).fillna(0).astype(int)
''')

# ================================================================================================
md('s5')

code(r'''
sig = pd.DataFrame({m: lw[m].std() for m in MEASURES})
fig, axes = plt.subplots(1, 3, figsize=(16, 3.6))
shade(axes[0])
for m in MEASURES:
    axes[0].plot(YEARS, sig[m], '-o', ms=3, label=m)
axes[0].set_title('σ-convergence: cross-unit SD of log(x + ε)'); axes[0].legend(fontsize=7)
for ax, col in zip(axes[1:], ['PWMean_NTL', 'SumPC_NTL']):
    for y, c in zip([1992, 2002, 2008, 2013, 2018, 2024], sns.color_palette('viridis', 6)):
        sns.kdeplot(lw[col][y].dropna(), ax=ax, label=str(y), color=c, lw=1.3)
    ax.set_title(f'Cross-unit density of log({col} + ε)'); ax.legend(fontsize=7)
fig.tight_layout(); plt.show()
sig.loc[[1992, 2008, 2009, 2013, 2014, 2024]].round(3)
''')

code(r'''
# ROBUSTNESS (the VIIRS-like audit's finding A2). log(x + eps) uses ONE eps per measure, pooled over both
# eras: where many values sit below eps (dim units, the DMSP years above all) the transform flattens growth.
# So every growth and convergence statement is repeated on PURE logs, on the units whose value is positive
# at both ends of the window.
def beta(m, a, b, pure):
    x0, x1 = wide[m][a], wide[m][b]
    if pure:
        ok = (x0 > 0) & (x1 > 0)
        l0, l1 = np.log(x0[ok]), np.log(x1[ok])
    else:
        ok = x0.notna() & x1.notna()
        l0, l1 = np.log(x0[ok] + EPS[m]), np.log(x1[ok] + EPS[m])
    g = (l1 - l0) / (b - a)
    return np.polyfit(l0, g, 1)[0], g.median(), int(ok.sum())

rows = []
for m in MEASURES:
    for a, b in [DMSP, VD, FULL]:
        be, ge, ne = beta(m, a, b, False)
        bp, gp, npu = beta(m, a, b, True)
        below = (wide[m].loc[:, a:b] < EPS[m]).stack().mean()
        rows.append({'measure': m, 'window': f'{a}-{b}', 'share of unit-years below eps': below,
                     'beta, log(x+eps)': be, 'beta, pure log': bp,
                     'median growth /yr, log(x+eps)': ge, 'median growth /yr, pure log': gp, 'units (pure)': npu})
beta_tab = pd.DataFrame(rows).set_index(['measure', 'window'])
sig_pure = pd.DataFrame({m: np.log(wide[m].where(wide[m] > 0)).std() for m in MEASURES})
display(beta_tab.round(4))
display(pd.concat({'σ log(x+eps)': sig, 'σ pure log': sig_pure}, axis=1)
        .loc[[1992, 2008, 2009, 2013, 2014, 2024]].round(3))
''')

code(r'''
taus = pd.DataFrame({m: {y: stats.kendalltau(wide[m][y - 1], wide[m][y], nan_policy='omit')[0]
                         for y in YEARS[1:]} for m in MEASURES})
fig, ax = plt.subplots(figsize=(12, 3.2)); shade(ax)
for m in MEASURES:
    ax.plot(taus.index, taus[m], '-o', ms=3, label=m)
ax.set_title("Rank stability: Kendall's τ between consecutive years"); ax.legend(fontsize=7); plt.show()
pd.DataFrame({m: {'1992 vs 2013': stats.kendalltau(wide[m][DMSP[0]], wide[m][DMSP[1]], nan_policy='omit')[0],
                  '2014 vs 2024': stats.kendalltau(wide[m][VD[0]], wide[m][VD[1]], nan_policy='omit')[0],
                  '1992 vs 2024': stats.kendalltau(wide[m][FULL[0]], wide[m][FULL[1]], nan_policy='omit')[0],
                  '2013 vs 2014 (across the switch)': stats.kendalltau(wide[m][DMSP_END], wide[m][DMSP_END + 1], nan_policy='omit')[0],
                  '2008 vs 2010 (across 2009)': stats.kendalltau(wide[m][2008], wide[m][2010], nan_policy='omit')[0],
                  'lowest consecutive τ': taus[m].min(), 'year of lowest': int(taus[m].idxmin())}
              for m in MEASURES}).T.round(3)
''')

code(r'''
def markov_summary(col, window, k=5):
    yrs = list(range(window[0], window[1] + 1))
    y = wide[col][yrs].fillna(0)
    rel = (y / y.mean()).values                         # relative to the cross-unit mean of each year
    classes = np.column_stack([mapclassify.Quantiles(rel[:, t], k=k).yb for t in range(rel.shape[1])])
    return Markov(classes, summary=False), Spatial_Markov(rel, w, k=k, m=k, fixed=True, fill_empty_classes=True)

rows, mats = [], {}
for col in ['PWMean_NTL', 'SumPC_NTL']:
    for win in WINDOWS:
        name = wname(win)
        mk, sm = markov_summary(col, win)
        mats[(col, name)] = pd.DataFrame(mk.p, index=[f'Q{i+1}' for i in range(5)], columns=[f'Q{i+1}' for i in range(5)])
        rows.append({'measure': col, 'window': name, 'persistence (mean diagonal)': np.mean(np.diag(mk.p)),
                     'P(stay in Q1)': mk.p[0, 0], 'P(stay in Q5)': mk.p[4, 4],
                     'spatial Markov LR p': sm.LR_p_value, 'spatial Markov Q p': sm.Q_p_value})
markov_tab = pd.DataFrame(rows)
display(markov_tab.round(4))
display(pd.concat({k: v for k, v in mats.items() if k[0] == 'PWMean_NTL'}, axis=1).round(3))
''')

# ================================================================================================
md('s6')

code(r'''
def mad(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return 1.4826 * np.median(np.abs(v - np.median(v))) if len(v) else np.nan

small_cut = meta.AreaEA_km2.quantile(0.10)
small_units = set(meta.index[meta.AreaEA_km2 <= small_cut])
# 'dark/zero' marks a flag within a year of a unit-year where the measure sits at zero: no light at all
# (Sum_NTL = 0) for PWMean_NTL and SumPC_NTL, no lit pixel (N_Lit = 0) for Mean_NTL and LitShare. With lit
# = DN > 0 the two sets differ only by sub-grid slivers (§1).
_set = lambda mask: set(zip(panel.loc[mask, 'geo_id'], panel.loc[mask, 'year']))
DARK = {'PWMean_NTL': _set(panel.Sum_NTL == 0), 'SumPC_NTL': _set(panel.Sum_NTL == 0),
        'Mean_NTL': _set(panel.N_Lit == 0), 'LitShare': _set(panel.N_Lit == 0)}

def era(y):
    return 'DMSP' if y <= DMSP_END else 'VIIRS-derived'

def tags(geo, year, low_signal, measure, edge=False):
    t = []
    if year in SWITCH_YEARS: t.append('switch')
    if year in SENSOR_2009_YEARS: t.append('sensor-2009')
    if SYSTEM_STEP_ON and year in SYSTEM_STEP_YEARS: t.append('system-step')
    if any((geo, y) in DARK[measure] for y in (year - 1, year, year + 1)): t.append('dark/zero')
    if geo in low_signal: t.append('low-signal')
    if geo in small_units: t.append('small-unit')
    if edge: t.append('window-edge')
    return '+'.join(t) if t else 'candidate'

low_by_win = {wname(win): set(nlit.index[nlit[list(range(win[0], win[1] + 1))].median(axis=1) < LOW_SIGNAL_NLIT])
              for win in WINDOWS}
low_full = low_by_win[wname(FULL)]
print(f'small-unit: AreaEA_km2 <= {small_cut:.0f} km² ({len(small_units)} units) | '
      f'low-signal (median N_Lit < {LOW_SIGNAL_NLIT}): '
      + ', '.join(f'{len(v)} units over {k}' for k, v in low_by_win.items()))
''')

code(r'''
spike_rows, spike_scales = [], {}
for m in MEASURES:
    x = lw[m]
    r = x - (x.shift(1, axis=1) + x.shift(-1, axis=1)) / 2        # distance from the neighbours' midpoint
    peak = np.sign(x.diff(axis=1)) == np.sign(x.diff(-1, axis=1))  # up-then-down or down-then-up
    ok_units = [g for g in order if g not in low_full]
    sc = {'DMSP':          mad(r.loc[ok_units, [y for y in YEARS if y <= DMSP_END]].values.ravel()),
          'VIIRS-derived': mad(r.loc[ok_units, [y for y in YEARS if y > DMSP_END]].values.ravel())}
    spike_scales[m] = sc
    z = r / pd.Series({y: sc[era(y)] for y in YEARS})
    hit = (z.abs() > Z_SPIKE) & (r.abs() >= MIN_EFFECT) & peak
    for (geo, y) in hit.stack()[lambda s: s].index:
        spike_rows.append({'geo_id': geo, 'measure': m, 'year': int(y),
                           'anomaly_type': 'spike' if r.loc[geo, y] > 0 else 'dip',
                           'score': float(z.loc[geo, y]), 'effect': float(r.loc[geo, y]),
                           'detail': f'one-year reversal; {era(y)}-era noise scale {sc[era(y)]:.3f}',
                           'context_tag': tags(geo, int(y), low_full, m), 'window': 'all years',
                           'era': era(int(y))})
spike_df = pd.DataFrame(spike_rows)
print('noise scale of a one-year wobble, by era:',
      {m: {k: round(v, 3) for k, v in s.items()} for m, s in spike_scales.items()})
print(f'{len(spike_df)} spikes/dips flagged ({len(spike_df) / (343 * 31 * 4):.2%} of interior unit-year-measures)')
pd.crosstab([spike_df.era, spike_df.measure], spike_df.context_tag)
''')

code(r'''
def seg_fit(t, y):
    c, *_ = np.linalg.lstsq(np.column_stack([np.ones_like(t), t]), y, rcond=None)
    return c

def breaks(m, window):
    yrs = np.arange(window[0], window[1] + 1)
    x = lw[m][list(yrs)]
    r = x - (x.shift(1, axis=1) + x.shift(-1, axis=1)) / 2
    sg = mad(r.values.ravel()) / np.sqrt(1.5)                 # panel-wide noise: the floor for every unit
    low = low_by_win[wname(window)]
    out, n_by_unit = [], {}
    for geo, row in x.iterrows():
        ok = row.notna().values
        if ok.sum() < 3 * MIN_SEG:
            continue
        y, t = row.values[ok], yrs[ok].astype(float)
        su = max(mad(r.loc[geo].values) / np.sqrt(1.5), sg)
        sig = np.column_stack([y, np.ones_like(t), t - t.mean()])
        bks = rpt.Pelt(model='linear', min_size=MIN_SEG, jump=1).fit(sig).predict(pen=BREAK_PEN * su ** 2 * np.log(len(y)))
        e, kept = [0] + bks, 0
        for s0, b, s1 in zip(e[:-2], e[1:-1], e[2:]):
            cl, cr = seg_fit(t[s0:b], y[s0:b]), seg_fit(t[b:s1], y[b:s1])
            jump = (cr[0] + cr[1] * t[b]) - (cl[0] + cl[1] * t[b])
            dslope = cr[1] - cl[1]
            if abs(jump) >= MIN_EFFECT:
                kind = 'level shift'
            elif abs(dslope) >= SLOPE_MIN:
                kind = 'trend change'
            else:
                continue                                        # statistically a break, substantively nothing
            kept += 1
            edge = b in (MIN_SEG, len(y) - MIN_SEG)              # first / last position PELT may use
            out.append({'geo_id': geo, 'measure': m, 'year': int(t[b]), 'anomaly_type': kind,
                        'score': float(jump / su), 'effect': float(jump),
                        'detail': f'PELT piecewise-linear; slope {cl[1]:+.3f} -> {cr[1]:+.3f} per year',
                        'context_tag': tags(geo, int(t[b]), low, m, edge), 'window': f'{window[0]}-{window[1]}',
                        'era': era(int(t[b]))})
        n_by_unit[geo] = kept
    return out, pd.Series(n_by_unit)

break_rows, break_units = [], {}
for m in MEASURES:
    for win in WINDOWS:
        rows, nb = breaks(m, win)
        break_rows += rows
        break_units[(m, f'{win[0]}-{win[1]}')] = nb
break_df = pd.DataFrame(break_rows)

fig, axes = plt.subplots(3, 4, figsize=(16, 8.4))
for j, m in enumerate(MEASURES):
    for i, win in enumerate(WINDOWS):
        b = break_df[(break_df.measure == m) & (break_df.window == f'{win[0]}-{win[1]}')]
        yrs = list(range(win[0], win[1] + 1))
        cnt = b.year.value_counts().reindex(yrs, fill_value=0)
        axes[i, j].bar(cnt.index, cnt.values, color=['#d62728' if y == DMSP_END + 1 else ('#ff7f0e' if y in (2009, 2010) else '#4c72b0')
                                                    for y in cnt.index])
        axes[i, j].set_title(f'{m}: break years, {win[0]}–{win[1]}')
fig.tight_layout(); plt.show()
summary = pd.DataFrame({k: {'units with a reported break': int((v > 0).sum()), 'breaks': int(v.sum()),
                            'of which in 2014 (the switch)': int(((break_df.measure == k[0]) & (break_df.window == k[1]) & (break_df.year == DMSP_END + 1)).sum()),
                            'of which in 2009 or 2010': int(((break_df.measure == k[0]) & (break_df.window == k[1]) & break_df.year.isin([2009, 2010])).sum())}
                        for k, v in break_units.items()}).T
summary
''')

# ================================================================================================
md('s7')

code(r'''
spatial_rows = []

def add_lisa(col, values, what, window):
    lab, lm = lisa(values)
    for i in np.where(np.isin(lab, ['HL', 'LH']))[0]:
        geo = order[i]
        spatial_rows.append({'geo_id': geo, 'measure': col, 'year': FULL[1],
                             'anomaly_type': f'LISA {lab[i]} ({what})', 'score': float(lm.Is[i]),
                             'effect': float(values[i]), 'detail': f'local Moran p_sim {lm.p_sim[i]:.3f}',
                             # INTERPRETATION (not fixed by the frozen rules; AUDIT.md §1.8, deviation log): the
                             # low-signal set of the 2024 level is the 2014-2024 window's, as the VIIRS-like
                             # notebook used its full-VIIRS-years window (2013-2024) there.
                             'context_tag': tags(geo, FULL[1], low_by_win[wname(VD)], col), 'window': window,
                             'era': era(FULL[1])})

for col in MEASURES:
    add_lisa(col, lwf[col][FULL[1]].values, 'level 2024', '2024')           # the level: computed once
    # INTERPRETATION (not fixed by the frozen rules; AUDIT.md §1.8, deviation log): the spatial-change
    # detectors use the two ERA windows, 1992->2013 and 2014->2024, never across the switch, where the
    # VIIRS-like notebook used its two VIIRS windows (2012->2024, 2013->2024).
    for win in (DMSP, VD):                                                   # the change: within each era
        a, b = win
        g = lwf[col][b] - lwf[col][a]
        add_lisa(col, g.values, f'change {a}→{b}', wname(win))
        gap = g - libpysal.weights.lag_spatial(w, g.values)
        z = (gap - gap.median()) / mad(gap.values)
        for geo in z.index[(z.abs() > Z_SPATIAL) & (gap.abs() >= MIN_EFFECT)]:
            spatial_rows.append({'geo_id': geo, 'measure': col, 'year': b,
                                 'anomaly_type': f'change out of line with neighbours ({a}→{b})', 'score': float(z[geo]),
                                 'effect': float(gap[geo]), 'detail': f"own {a}→{b} Δlog minus neighbours' average Δlog",
                                 'context_tag': tags(geo, b, low_by_win[wname(win)], col), 'window': wname(win),
                                 'era': era(b)})
spatial_df = pd.DataFrame(spatial_rows)
print(f'{len(spatial_df)} spatial-outlier flags on {spatial_df.geo_id.nunique()} units')
pd.crosstab(spatial_df.anomaly_type, spatial_df.measure)
''')

# ================================================================================================
md('s8')

code(r'''
def window_stats(m, win):
    yrs = list(range(win[0], win[1] + 1))
    I, s = moran[m].I.loc[yrs], sig[m].loc[yrs]
    nb = break_units[(m, f'{win[0]}-{win[1]}')]
    return {"mean Moran's I": I.mean(), "Moran's I trend /yr": np.polyfit(yrs, I.values, 1)[0],
            'σ first year': s.iloc[0], 'σ last year': s.iloc[-1], 'σ trend /yr': np.polyfit(yrs, s.values, 1)[0],
            'σ trend /yr (pure log)': np.polyfit(yrs, sig_pure[m].loc[yrs].values, 1)[0],
            'share of units with a break': (nb > 0).mean()}

comp = pd.DataFrame({(m, wname(win)): window_stats(m, win) for m in MEASURES for win in WINDOWS}).T
comp.index.names = ['measure', 'window']
comp = comp.join(markov_tab.set_index(['measure', 'window'])[['persistence (mean diagonal)', 'spatial Markov LR p']],
                 how='left')
display(comp.round(4))
# Display only (added after the independent cold read; AUDIT §1.8): the full window spans 33 years against 22 and
# 11, so compare its break share with the UNION of the two era windows, and see when the breaks that only the
# full window finds happen.
print('Units with a break (level shift or trend change): the full window against either era window')
for m in MEASURES:
    full = break_units[(m, '1992-2024')].gt(0)
    eras = (break_units[(m, '1992-2013')].gt(0).reindex(full.index, fill_value=False)
            | break_units[(m, '2014-2024')].gt(0).reindex(full.index, fill_value=False))
    only = full & ~eras
    yb = break_df[(break_df.measure == m) & (break_df.window == '1992-2024') & break_df.geo_id.isin(only[only].index)]
    print(f'  {m}: full window {int(full.sum())}; either era window {int(eras.sum())}; only the full window {int(only.sum())}'
          f' ({len(yb)} breaks, {yb.year.min()}-{yb.year.max()}; {yb[yb.year.between(2013, 2015)].geo_id.nunique()} of these units break in 2013-2015)')
''')

# ================================================================================================
md('s9')

code(r'''
anom = pd.concat([spike_df, break_df, spatial_df], ignore_index=True)
anom = anom.join(meta[['ine_mun_id', 'name', 'dept']], on='geo_id')
# Corroboration: how many of the four measures flag the same unit within one year of this flag. One
# measure moving alone is weaker evidence than all four moving together.
fl = anom.groupby('geo_id').apply(lambda g: list(zip(g.year, g.measure)))
anom['corroboration'] = [len({mm for (yy, mm) in fl[geo] if abs(yy - y) <= 1})
                         for geo, y in zip(anom.geo_id, anom.year)]
COLS = ['geo_id', 'ine_mun_id', 'name', 'dept', 'measure', 'year', 'era', 'window', 'anomaly_type',
        'score', 'effect', 'context_tag', 'corroboration', 'detail']
anom = anom[COLS].sort_values(['geo_id', 'measure', 'window', 'year']).reset_index(drop=True)
anom.to_csv(ANOM_OUT, index=False)
print(f'wrote {ANOM_OUT}: {len(anom)} rows on {anom.geo_id.nunique()} units')
# Distinct flags: one per unit, year, measure and KIND of anomaly, whatever the window (the do-file's rule:
# the window is stripped from the spatial-change types before de-duplicating). Display only.
_kind = (anom.anomaly_type.str.replace(r' \(\d{4}→\d{4}\)$', '', regex=True)
                          .str.replace(r'change \d{4}→\d{4}', 'change', regex=True))
print(f'{len(anom.assign(kind=_kind).drop_duplicates(["geo_id", "year", "measure", "kind"]))} distinct flags '
      '(one per unit, year, measure and kind of anomaly, whatever the window)')
print('flag rows carrying each context tag (a row can carry several):',
      {tg: int(anom.context_tag.str.split('+').apply(lambda l: tg in l).sum())
       for tg in ['switch', 'sensor-2009', 'system-step', 'dark/zero', 'low-signal', 'small-unit', 'window-edge']})
print('Effects are differences in log(x + ε): exp(effect) - 1 is the relative move.')
pd.crosstab(anom.anomaly_type, anom.context_tag.where(anom.context_tag == 'candidate', 'tagged (see context)'),
            margins=True)
''')

code(r'''
cand = anom[anom.context_tag == 'candidate']          # both eras: DMSP and VIIRS-derived are both observations
by_unit = (cand.groupby(['geo_id', 'name', 'dept'])
               .agg(flags=('measure', 'size'), measures=('measure', 'nunique'),
                    best_corroboration=('corroboration', 'max'),
                    eras=('era', lambda s: ', '.join(sorted(set(s)))),
                    types=('anomaly_type', lambda s: ', '.join(sorted(set(s)))),
                    years=('year', lambda s: ', '.join(map(str, sorted(set(s))))))
               .sort_values(['best_corroboration', 'measures', 'flags'], ascending=False))
print('Candidate flags (both eras) by corroboration (measures agreeing within ±1 year):',
      cand.corroboration.value_counts().sort_index().to_dict())
print('... by era:', cand.era.value_counts().to_dict())
print(f'{len(by_unit)} units carry at least one candidate flag; '
      f'{int((by_unit.best_corroboration >= 3).sum())} of them one that 3+ measures corroborate (the shortlist). The most corroborated:')
by_unit.head(15)
''')

code(r'''
pick = by_unit.index.get_level_values('geo_id')[:8]
fig, axes = plt.subplots(len(pick), 4, figsize=(16, 2.0 * len(pick)), sharex=True)
for i, geo in enumerate(pick):
    for j, m in enumerate(MEASURES):
        ax = axes[i, j]; shade(ax)
        ax.plot(YEARS, lw[m].loc[geo], 'k-', lw=1)
        f = anom[(anom.geo_id == geo) & (anom.measure == m)]
        sp = f[f.anomaly_type.isin(['spike', 'dip'])]
        ax.plot(sp.year, lw[m].loc[geo, sp.year.tolist()] if len(sp) else [], 'o', color='#d62728', ms=5)
        for yb in set(f[f.anomaly_type.isin(['level shift', 'trend change']) & f.window.isin([wname(DMSP), wname(VD)])].year):
            ax.axvline(yb, color='#1f77b4', lw=1.2, ls='--')
        if i == 0: ax.set_title(f'log({m} + ε)')
        if j == 0: ax.set_ylabel(meta.loc[geo, 'name'][:16], fontsize=8)
fig.suptitle('Most corroborated candidates: red = spike/dip, blue dashes = a break found in an era window (1992–2013 or 2014–2024)',
             fontsize=10, y=1.0)
fig.tight_layout(); plt.show()
''')

md('s10')

nb = nbf.v4.new_notebook()
nb['cells'] = cells
nb['metadata'] = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3 (ipykernel)', 'language': 'python'},
                  'language_info': {'name': 'python'}}
nbf.write(nb, OUT)
print('wrote', OUT, len(cells), 'cells')
