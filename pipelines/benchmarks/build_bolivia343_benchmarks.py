"""Build the INE and SDSN benchmark files for the Bolivia 343 night-light panel (v3.0).

NTL4Bolivia 2.0: moved from legacy/ntl-popweighted-bolivia-adm3-viirs-like/ (v3.1.1) unchanged in its
rules; only the paths moved, and the unit key table is read from the boundary file instead of a panel.
Its outputs must be byte-identical to the legacy files (checked by pipelines/benchmarks/check_identity.py).

Outputs (all in datasets/_shared/):
  bolivia343_census_benchmarks.csv       unit x census year (1992, 2001, 2012, 2024): population and
                                         household electricity access, on the 343 units of 2024
  bolivia343_population_annual_census.csv  unit x year 1992-2024: census population interpolated
                                         geometrically between census dates, evaluated at 1 July
  bolivia_dept_gdp_ine.csv               department x year 1988-2024: real GDP (INE, bolivianos of
                                         1990), total and non-extractive
  bolivia343_census_assets.csv           (v3.0) unit x census year (2001, 2012, 2024): household asset
                                         and housing shares, and a comparable pooled-PCA asset index
  bolivia343_sdsn_atlas_benchmarks.csv   (v3.0) unit x indicator x Atlas slot: every indicator of SDSN
                                         Bolivia's Atlas ODS 2026 that measures the municipality itself,
                                         and its composite IDS, with kind, expected sign and reference years

Inputs (inputs/ine/, see inputs/ine/README.md for provenance):
  census/cpv1992_population_by_municipio339_redatam.csv    INE REDATAM online, CPV 1992 (339 units)
  census/cpv1992_electricity_by_municipio339_redatam.csv
  census/cpv2001_population_by_municipio339_redatam.csv    INE REDATAM online, CPV 2001 (339 units)
  census/cpv2001_343m_population_electricity.csv           INE "CPV2001 343M" base, read by
  census/cpv2012_343m_population_electricity.csv           tools/redatam_counts.py (343 units)
  census/cpv2024_population_by_municipio_redatam.csv       INE REDATAM online, CPV 2024 (343 units)
  census/cpv2024_electricity_by_municipio_redatam.csv
  gdp/0X0101.xlsx (department tables), gdp/100101.xlsx (Bolivia by department)

Run from pipelines/:  uv run python benchmarks/build_bolivia343_benchmarks.py
Every rule is asserted; the script stops on the first failure.
"""
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

PIPE = Path(__file__).resolve().parents[1]
IN = PIPE / 'inputs' / 'ine'
OUT = PIPE.parent / 'datasets' / '_shared'
OUT.mkdir(parents=True, exist_ok=True)

# Official national census totals (INE), used as asserts.
NATIONAL = {1992: 6_420_792, 2001: 8_274_325, 2012: 10_059_856, 2024: 11_365_333}
CENSUS_DATE = {1992: date(1992, 6, 3), 2001: date(2001, 9, 5), 2012: date(2012, 11, 21),
               2024: date(2024, 3, 23)}

# ---------------------------------------------------------------- 0. the 343 units (key table)
import geopandas as gpd  # noqa: E402
pan = gpd.read_file(f"zip://{PIPE / 'inputs/boundaries/bolivia343_clean_shp.zip'}!bolivia343_clean.shp")
pan = pd.DataFrame(pan.drop(columns='geometry'))
units = pan[['geo_id', 'ine_mun_id', 'name', 'dept']].drop_duplicates().sort_values('ine_mun_id')
assert len(units) == 343 and units.ine_mun_id.is_unique and units.geo_id.is_unique
CODES = set(units.ine_mun_id)

# ---------------------------------------------------------------- 1. the old-to-new bridge
# The 1992 and 2001 online bases use INE's 339-unit geography and its OLD code list. Two things
# differ from 2024 (all VERIFIED 2026-12-02 by matching names within each department, and by
# reproducing INE's 2001 343-unit re-tabulation from its 339-unit one, below):
#  (a) seven codes were renumbered: the same code names a DIFFERENT municipality.
PERMUTED = {'020203': '020206',  # Chua Cocani
            '020204': '020203',  # Huarina
            '020205': '020204',  # Santiago de Huata
            '020206': '020205',  # Huatajata
            '071103': '071105',  # San Ramón
            '071104': '071103',  # San Julián
            '071105': '071104'}  # San Antonio de Lomerío
#  (b) four units of 2024 were carved out of 2001-era units, and five borders moved. INE's 2001
#      base re-tabulated on the 343 units ("CPV2001 343M") counts every piece separately, so the
#      SHARE of an old unit's 2001 population that now lies in each new unit is known exactly. Those
#      shares are the rule the user chose: a piece's share of its parent at the first census that
#      counts it separately, held fixed for earlier censuses (here: 1992).


def old_to_new(code):
    return PERMUTED.get(code, code)


# v3.0: the renumbering is CHECKED BY NAME on every run (it used to be a typed-in dict only): each old
# code's 1992 name must be the 2024 name of the code it maps to.
def _norm(s):
    import unicodedata
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode().lower().replace(' ', '')


_n92 = pd.read_csv(IN / 'census/cpv1992_population_by_municipio339_redatam.csv', dtype={'code_1992': str}) \
         .set_index('code_1992').name_1992
_n24 = units.set_index('ine_mun_id').name
for _old, _new in PERMUTED.items():
    assert _norm(_n92[_old]) == _norm(_n24[_new]), (_old, _n92[_old], _new, _n24[_new])


c01_339 = pd.read_csv(IN / 'census/cpv2001_population_by_municipio339_redatam.csv', dtype={'code_339': str})
c01_339['code'] = c01_339.code_339.map(old_to_new)
c01_339 = c01_339.set_index('code').pop_total
c01 = pd.read_csv(IN / 'census/cpv2001_343m_population_electricity.csv', dtype={'ine_mun_id': str}).set_index('ine_mun_id')
c12 = pd.read_csv(IN / 'census/cpv2012_343m_population_electricity.csv', dtype={'ine_mun_id': str}).set_index('ine_mun_id')
assert len(c01_339) == 339 and c01_339.sum() == NATIONAL[2001]
assert set(c01.index) == CODES and c01.pop_total.sum() == NATIONAL[2001]
assert set(c12.index) == CODES and c12.pop_total.sum() == NATIONAL[2012]

# The 2001 flows F[old, new]: who of each old unit's 2001 population INE places in each new unit.
# Identity everywhere except the documented changes. Each tuple: (old unit, new unit, persons).
NEW_PIECES = {'031304': ['031301'],             # TIOC Raqaypampa      <- Mizque
              '050405': ['050401'],             # San Pedro de Macha   <- Colquechaca
              '051204': ['051202'],             # TIOC Jatun Ayllu Yura <- Tomave
              '080901': ['080501', '080401']}   # TIOC TIM (Beni)      <- San Ignacio, Santa Ana
kept = np.minimum(c01_339, c01.pop_total.reindex(c01_339.index))   # an old unit keeps what stays
F = pd.DataFrame({'old': c01_339.index, 'new': c01_339.index, 'persons': kept.values})
donated = (c01_339 - kept)
donated = donated[donated > 0]                              # persons the 343 base places ELSEWHERE
# Each donor gives to exactly one receiver (VERIFIED: every receiver's surplus below is matched),
# and Beni's TIOC TIM receives from two parents.
RECEIVER = {'010304': '010202', '010401': '010801', '010703': '010701', '030303': '030302',
            '050301': '051101', '031301': '031304', '050401': '050405', '051202': '051204',
            '080501': '080901', '080401': '080901'}
assert set(donated.index) == set(RECEIVER), sorted(set(donated.index) ^ set(RECEIVER))
# v3.0 (AUDIT §6.3, B3): the documented new pieces were never used; they are now a check on RECEIVER.
assert all(RECEIVER[o] == new for new, olds in NEW_PIECES.items() for o in olds)
extra = pd.DataFrame({'old': list(RECEIVER), 'new': [RECEIVER[o] for o in RECEIVER],
                      'persons': [donated[o] for o in RECEIVER]})
F = pd.concat([F, extra], ignore_index=True)
# The flows must reproduce BOTH margins: old units' 2001 totals, and the 343 base's 2001 totals.
assert (F.groupby('old').persons.sum().reindex(c01_339.index) == c01_339).all()
assert (F.groupby('new').persons.sum().reindex(sorted(CODES)) == c01.pop_total.reindex(sorted(CODES))).all()
F['share'] = F.persons / F.old.map(c01_339)
assert np.allclose(F.groupby('old').share.sum(), 1)


def bridge(old_counts):
    """Old-geography counts (indexed by 2024-space code) -> the 343 units, via the 2001 shares."""
    f = F.assign(v=F.old.map(old_counts) * F.share)
    assert f.v.notna().all()
    return f.groupby('new').v.sum().reindex(sorted(CODES))


# ---------------------------------------------------------------- 2. census population, 4 years
p92 = pd.read_csv(IN / 'census/cpv1992_population_by_municipio339_redatam.csv', dtype={'code_1992': str})
p92['code'] = p92.code_1992.map(old_to_new)
assert len(p92) == 339 and p92.pop_total.sum() == NATIONAL[1992] and set(p92.code) == set(c01_339.index)
e92 = pd.read_csv(IN / 'census/cpv1992_electricity_by_municipio339_redatam.csv', dtype={'code_1992': str})
e92['code'] = e92.code_1992.map(old_to_new)
p24 = pd.read_csv(IN / 'census/cpv2024_population_by_municipio_redatam.csv', dtype={'ine_mun_id': str}).set_index('ine_mun_id')
e24 = pd.read_csv(IN / 'census/cpv2024_electricity_by_municipio_redatam.csv', dtype={'ine_mun_id': str}).set_index('ine_mun_id')
assert set(p24.index) == CODES and p24.pop_total.sum() == NATIONAL[2024]

pop92 = bridge(p92.set_index('code').pop_total)
assert abs(pop92.sum() - NATIONAL[1992]) < 1e-6
hh92 = bridge(e92.set_index('code').hh_total)
el92 = bridge(e92.set_index('code').hh_elec_yes)

# Electricity, harmonised to "the dwelling has electricity from any source" (the four censuses ask
# four different questions — documented in METHODS §2.4). Grid-only exists for 2012 and 2024.
rows = []
for y, pop, hh, el, grid, method in [
        (1992, pop92, hh92, el92, None, 'INE 1992 (339 units), shared out with 2001 shares'),
        (2001, c01.pop_total, c01.hh_total, c01.hh_elec_yes, None, 'INE CPV2001 343-unit base'),
        (2012, c12.pop_total, c12.hh_total, c12.hh_total - c12.hh_none, c12.hh_grid, 'INE CPV2012 343-unit base'),
        (2024, p24.pop_total, e24.hh_total, e24.hh_total - e24.hh_none, e24.hh_grid, 'INE CPV2024 (343 units)')]:
    for code in sorted(CODES):
        rows.append(dict(ine_mun_id=code, census_year=y, census_date=CENSUS_DATE[y].isoformat(),
                         pop_census=pop[code], hh_total=hh[code], hh_elec=el[code],
                         hh_elec_grid=(grid[code] if grid is not None else np.nan), source=method))
cb = pd.DataFrame(rows)
cb['elec_rate'] = cb.hh_elec / cb.hh_total
cb['elec_grid_rate'] = cb.hh_elec_grid / cb.hh_total
cb = units[['geo_id', 'ine_mun_id', 'name', 'dept']].merge(cb, on='ine_mun_id')
assert len(cb) == 343 * 4 and cb.hh_total.gt(0).all() and cb.pop_census.gt(0).all()
assert cb.elec_rate.between(0, 1).all()
for y in NATIONAL:
    assert abs(cb.loc[cb.census_year == y, 'pop_census'].sum() - NATIONAL[y]) < 1e-6, y
cb.to_csv(OUT / 'bolivia343_census_benchmarks.csv', index=False, float_format='%.6f')

# ---------------------------------------------------------------- 3. yearly census population
# Geometric (constant-rate) interpolation between census DATES, evaluated at 1 July of each year:
#   P(t) = P(c0) * (P(c1)/P(c0)) ** ((t - c0) / (c1 - c0)),  c0 <= t <= c1
# 1 July 1992 lies after the 1992 census (3 June), so 1992 is an interpolation too. 1 July 2024 lies
# 100 days after the last census and is extrapolated at the 2012-2024 rate (method code 2).
yrs = sorted(CENSUS_DATE)
cd = np.array([CENSUS_DATE[y].toordinal() for y in yrs], float)
P = cb.pivot(index='ine_mun_id', columns='census_year', values='pop_census')[yrs]
ann = []
for t in range(1992, 2025):
    tt = date(t, 7, 1).toordinal()
    k = min(np.searchsorted(cd, tt, side='right') - 1, len(yrs) - 2)
    k = max(k, 0)
    w = (tt - cd[k]) / (cd[k + 1] - cd[k])
    v = P[yrs[k]] * (P[yrs[k + 1]] / P[yrs[k]]) ** w
    meth = 2 if tt > cd[-1] else 1
    ann.append(pd.DataFrame({'ine_mun_id': P.index, 'year': t, 'pop_census': v.values,
                             'pop_census_method': meth}))
ann = units[['geo_id', 'ine_mun_id']].merge(pd.concat(ann), on='ine_mun_id').sort_values(['geo_id', 'year'])
assert len(ann) == 343 * 33 and ann.pop_census.gt(0).all()
ann.to_csv(OUT / 'bolivia343_population_annual_census.csv', index=False, float_format='%.4f')

# ---------------------------------------------------------------- 4. department GDP (INE)
DEPTS = {1: 'Chuquisaca', 2: 'La Paz', 3: 'Cochabamba', 4: 'Oruro', 5: 'Potosí', 6: 'Tarija',
         7: 'Santa Cruz', 8: 'Beni', 9: 'Pando'}
g = []
for k, dept in DEPTS.items():
    x = pd.read_excel(IN / f'gdp/{k:02d}0101.xlsx', header=None)
    hdr = x.iloc[9, 2:].tolist()
    years = [int(str(h)[:4]) for h in hdr]
    prelim = ['(p)' in str(h) for h in hdr]
    lab = x.iloc[:, 1].astype(str).str.strip()

    def row(text, blank_is_zero=False):
        i = lab[lab.str.startswith(text)].index
        assert len(i) == 1, (dept, text)
        v = x.iloc[i[0], 2:].astype(float)
        # INE leaves a cell EMPTY where an activity does not exist in the department (La Paz has no
        # hydrocarbons). Only the two components may be blank; every total must be present.
        assert blank_is_zero or v.notna().all(), (dept, text)
        return v.fillna(0).values
    d = pd.DataFrame({'dept_code': k, 'dept': dept, 'year': years, 'preliminary': np.array(prelim, int),
                      'gdp_mp': row('PRODUCTO INTERNO BRUTO (a precios de mercado)'),
                      'gdp_bp': row('PRODUCTO INTERNO BRUTO (a precios básicos)'),
                      'gdp_extractive': row('2. Extracción de Minas y Canteras'),
                      'gdp_hydrocarbons': row('- Petróleo Crudo y Gas Natural', True),
                      'gdp_mining': row('- Minerales Metálicos y no Metálicos', True)})
    assert np.allclose(d.gdp_hydrocarbons + d.gdp_mining, d.gdp_extractive, rtol=1e-6)
    g.append(d)
g = pd.concat(g, ignore_index=True)
g['gdp_nonextractive_bp'] = g.gdp_bp - g.gdp_extractive
# The national table (by department) must agree with the nine department tables.
nat = pd.read_excel(IN / 'gdp/100101.xlsx', header=None)
nhdr = [int(str(h)[:4]) for h in nat.iloc[9, 2:].tolist()]
for k, dept in DEPTS.items():
    r = nat[nat.iloc[:, 1].astype(str).str.strip().str.upper() == dept.upper()]
    assert len(r) == 1, dept
    v = pd.Series(r.iloc[0, 2:].astype(float).values, index=nhdr)
    mine = g[g.dept_code == k].set_index('year').gdp_mp
    assert np.allclose(v.reindex(mine.index), mine, rtol=1e-6), dept
g.to_csv(OUT / 'bolivia_dept_gdp_ine.csv', index=False, float_format='%.3f')

# ---------------------------------------------------------------- 5. household assets (v3.0)
# Per-item shares of households in the 2001, 2012 and 2024 censuses, on the 343 units of 2024, and one
# comparable wealth index. 2001/2012 come from INE's 343-unit bases, read by tools/redatam_households.py;
# 2024 from INE's REDATAM web server (base PHCCEN24ESPV1), copied off the rendered frequency tables
# (inputs/ine/README.md). Universe in all three: occupied private dwellings with people present, i.e.
# the households that answered the electricity question (the same universe as the electricity benchmark).
# 2024 asks "Sí / No / Sin especificar" for assets; shares exclude "Sin especificar" (about 3.5 %).
A01 = pd.read_csv(IN / 'census/cpv2001_343m_households_assets.csv', dtype={'ine_mun_id': str}).set_index('ine_mun_id')
A12 = pd.read_csv(IN / 'census/cpv2012_343m_households_assets.csv', dtype={'ine_mun_id': str}).set_index('ine_mun_id')
assert set(A01.index) == CODES and set(A12.index) == CODES
assert (A01.hh_total == c01.hh_total.reindex(A01.index)).all(), '2001 asset universe != electricity universe'
assert (A12.hh_total == c12.hh_total.reindex(A12.index)).all(), '2012 asset universe != electricity universe'
L24 = pd.concat([pd.read_csv(IN / f'census/cpv2024_housing_by_municipio_redatam_long_{k}.csv', dtype={'ine_mun_id': str})
                 for k in 'AB'], ignore_index=True)
# The web output appends a whole-country block right after the LAST municipality (090503), under the
# same code. REDATAM omits zero-count categories, so the split is POSITIONAL: in each variable, the
# municipal block of 090503 ends at its first 'Total' row (plus an immediately following 'No Aplica'
# row); everything after it is the national block.
L24['seq'] = np.arange(len(L24))
is_nat = pd.Series(False, index=L24.index)
for v, grp in L24[L24.ine_mun_id == '090503'].groupby('variable', sort=False):
    labs = grp.category.tolist()
    end = labs.index('Total') + 1
    if end < len(labs) and labs[end].startswith('No Aplica'):
        end += 1
    is_nat[grp.index[end:]] = True
nat24 = L24[is_nat]
L24 = L24[~is_nat]
assert not L24.duplicated(['variable', 'ine_mun_id', 'category']).any()
assert set(L24.ine_mun_id) == CODES and L24.groupby('variable').ine_mun_id.nunique().eq(343).all()
W24 = L24.pivot_table(index='ine_mun_id', columns=['variable', 'category'], values='cases', aggfunc='sum').fillna(0)
for v in L24.variable.unique():                               # the national block = the sum of the units
    nb = nat24[nat24.variable == v].groupby('category').cases.sum()
    assert (W24[v].sum().reindex(nb.index) == nb).all(), v
HH24 = W24[('V9', 'Total')]
assert (HH24 == e24.hh_total.reindex(HH24.index)).all(), '2024 asset universe != electricity universe'


def yes(v):                                                   # share among households that answered Sí/No
    return W24[(v, 'Sí')] / (W24[(v, 'Sí')] + W24[(v, 'No')])


def cat(v, *labels, base=None):
    return sum(W24[(v, lab)] for lab in labels) / (HH24 if base is None else base)


S24 = pd.DataFrame({
    'tv': yes('V19.2'), 'vehicle': yes('V18.3'), 'motorcycle': yes('V18.2'), 'bicycle': yes('V18.1'),
    'fridge': yes('V18.6'), 'radio': yes('V19.1'), 'computer': yes('V19.3'), 'internet': yes('INET'),
    'phone': yes('FONO'),
    'floor_earth': cat('V6', 'Tierra'), 'walls_brick': cat('V3', 'Ladrillo, bloque de cemento, hormigón'),
    'roof_straw': cat('V5', 'Paja, palma, caña, barro, jatata, motacú, chuchio'),
    'water_network': cat('V7', 'Cañería de red'), 'water_inside': cat('V8', 'Por cañería dentro de la vivienda'),
    'toilet': cat('V15', 'Sí, usado solo por su hogar', 'Sí, compartido con otros hogares'),
    'sewer': cat('V16', 'A la red de alcantarillado'),
    'sewer_septic': cat('V16', 'A la red de alcantarillado', 'A una cámara séptica'),
    'cook_gas_elec': cat('V10', 'Gas en garrafa', 'Gas por cañería (a domicilio)', 'Electricidad'),
    'cook_wood_dung': cat('V10', 'Leña', 'Guano, bosta o taquia'),
    'kitchen': cat('V12', 'Sí'), 'owned': cat('V17', 'Propia y totalmente pagada', 'Propia y la están pagando'),
    'electricity': 1 - cat('V9', 'No tiene')})
S24['hh_total'] = HH24
ITEMS = ['tv', 'vehicle', 'motorcycle', 'bicycle', 'fridge', 'radio', 'computer', 'internet', 'phone',
         'floor_earth', 'walls_brick', 'roof_straw', 'water_network', 'water_inside', 'toilet', 'sewer',
         'sewer_septic', 'cook_gas_elec', 'cook_wood_dung', 'kitchen', 'owned', 'electricity']
asset_rows = []
for y, A in [(2001, A01), (2012, A12)]:
    s = A[[c for c in ITEMS if c in A.columns]].div(A.hh_total, axis=0)
    s['hh_total'] = A.hh_total
    s['urban_hh_share'] = A.urban / A.hh_total
    s['overcrowded'] = A.overcrowded / A.crowding_known
    asset_rows.append(s.assign(census_year=y))
asset_rows.append(S24.assign(census_year=2024))
ab = pd.concat(asset_rows).reset_index().rename(columns={'index': 'ine_mun_id'})
ab = units[['geo_id', 'ine_mun_id', 'name', 'dept']].merge(ab, on='ine_mun_id')
assert len(ab) == 343 * 3 and ab[[c for c in ITEMS if c in ab]].stack().dropna().between(0, 1).all()   # pandas 3 keeps NaN in stack()
# The 2024 electricity share must reproduce the electricity benchmark exactly (same universe and cells).
chk = ab[ab.census_year == 2024].set_index('ine_mun_id').electricity
assert np.allclose(chk, (e24.hh_total - e24.hh_none).reindex(chk.index) / e24.hh_total.reindex(chk.index))

# The comparable index. Items asked with the same meaning in 2001, 2012 and 2024; electricity is a
# separate benchmark and is excluded, and so are radio (obsolescent), phone (device in 2001, service
# later), tenure (not a wealth item) and the items asked in only two censuses (fridge, computer,
# internet). Deprivation items enter with their sign reversed so that a higher index = better off.
INDEX_ITEMS = ['tv', 'vehicle', 'motorcycle', 'bicycle', 'floor_earth', 'walls_brick', 'roof_straw',
               'water_network', 'water_inside', 'toilet', 'sewer', 'cook_gas_elec', 'kitchen']
NEG = {'floor_earth', 'roof_straw'}
X = ab[INDEX_ITEMS].copy()
for c in NEG:
    X[c] = 1 - X[c]
mu, sd = X.mean(), X.std(ddof=0)
Z = (X - mu) / sd                                              # pooled standardisation over all 3 censuses


def pc1(z):
    w, v = np.linalg.eigh(np.cov(z.values.T))
    load = v[:, -1] * np.sign(v[:, -1].sum())                  # orient: higher = better off
    return load, w[-1] / w.sum()


LOAD, VAR1 = pc1(Z)
ab['asset_index'] = Z.values @ LOAD                            # fixed (pooled) weights -> comparable over time
# Same index without electric appliances (TV), which partly double-count electricity access.
ZNE = Z.drop(columns=['tv'])
LOAD_NE, _ = pc1(ZNE)
ab['asset_index_noelec'] = ZNE.values @ LOAD_NE
# Tucker congruence of each census's own loadings with the pooled ones (pre-registered bar: >= 0.95).
TUCKER = {}
for y in (2001, 2012, 2024):
    ly, _ = pc1(Z[ab.census_year == y])
    TUCKER[y] = float(abs(ly @ LOAD) / np.sqrt((ly @ ly) * (LOAD @ LOAD)))
assert min(TUCKER.values()) >= 0.95, TUCKER                     # the pre-registered bar (AUDIT §6.2.1, amendment 1)
ab.to_csv(OUT / 'bolivia343_census_assets.csv', index=False, float_format='%.6f')

# ---------------------------------------------------------------- 6. SDSN Atlas ODS 2026 (v3.0)
# Every indicator of the Atlas de los ODS en Bolivia 2026 (SDSN Bolivia; CC BY 4.0; Andersen & Argandoña 2026)
# that measures the municipality itself, and the Atlas's composite IDS, copied from quarcs-lab/geo4bolivia
# (inputs/sdsn_atlas/README.md; design in AUDIT.md §6.2, amendment 5). Each of the Atlas's 81 indicators is
# classified exactly once below, so an Atlas release that adds one stops this build until it is classified.
# JOIN ON geo_id: the Atlas's mun_id carries the PRE-2024 INE codes for the seven renumbered units.
# Values are stored at nominal years 2012/2024; ref_start..ref_end give the years each value describes.
import json as _json
import re as _re
CENSUS = 'INE censuses 2012 and 2024'
ATLAS_KEEP = {  # indicator: (kind, family, expected sign, source); sign +1 better conditions, -1 deprivation, 0 no prior
    'index_sdg': ('composite', 'composite: all 15 goals', +1, 'Atlas (81 indicators)'),
    'sdg1_2_mpi': ('census', 'poverty (includes electricity)', -1, CENSUS),
    'sdg1_4_nbi': ('census', 'poverty (includes electricity)', -1, CENSUS),
    'sdg1_4_ssb': ('census', 'basic services (includes electricity)', +1, CENSUS),
    'sdg1_4_eep': ('administrative', 'electricity metering', -1, 'electricity meters, Ministry of Hydrocarbons and Energy'),
    'sdg2_3_pac': ('administrative', 'agriculture', 0, 'agricultural statistics (SIIP)'),
    'sdg2_3_rpa': ('administrative', 'agriculture', 0, 'agricultural statistics (SIIP)'),
    'sdg2_5_idp': ('administrative', 'agriculture', 0, 'agricultural statistics (SIIP)'),
    'sdg3_1_cpp': ('census', 'health', +1, CENSUS),
    'sdg3_3_vih': ('administrative', 'health', 0, 'case notifications, Ministry of Health'),
    'sdg3_3_tub': ('administrative', 'health', 0, 'case notifications, Ministry of Health'),
    'sdg3_3_vec': ('administrative', 'health', 0, 'case notifications, Ministry of Health'),
    'sdg3_7_tfa': ('census', 'health', -1, CENSUS),
    'sdg4_1_asm': ('administrative', 'education', -1, 'education statistics (SIE), Ministry of Education'),
    'sdg4_1_ash': ('administrative', 'education', -1, 'education statistics (SIE), Ministry of Education'),
    'sdg4_2_tam': ('census', 'education', +1, CENSUS),
    'sdg4_2_tah': ('census', 'education', +1, CENSUS),
    'sdg4_3_aem': ('census', 'education', +1, CENSUS),
    'sdg4_3_aeh': ('census', 'education', +1, CENSUS),
    'sdg4_3_esm': ('census', 'education', +1, CENSUS),
    'sdg4_3_esh': ('census', 'education', +1, CENSUS),
    'sdg4_6_alf': ('census', 'education', +1, CENSUS),
    'sdg4_10_pci': ('administrative', 'education', +1, 'Ministry of Education'),
    'sdg4_10_pcs': ('administrative', 'education', +1, 'Ministry of Education'),
    'sdg5_1_pga': ('administrative', 'gender', 0, 'education statistics (SIE), Ministry of Education'),
    'sdg5_1_pgm': ('census', 'gender', 0, CENSUS),
    'sdg5_1_pge': ('census', 'gender', 0, CENSUS),
    'sdg5_1_pgp': ('census', 'gender', 0, CENSUS),
    'sdg5_4_phc': ('census', 'gender', 0, CENSUS),
    'sdg5_5_acm': ('administrative', 'gender', 0, 'Electoral Atlas (OEP)'),
    'sdg6_1_cap': ('census', 'water and sanitation', +1, CENSUS),
    'sdg6_2_cas': ('census', 'water and sanitation', +1, CENSUS),
    'sdg6_3_tar': ('administrative', 'water and sanitation', +1, 'water regulator (AAPS)'),
    'sdg7_1_cep': ('administrative', 'electricity metering', +1, 'electricity meters, Ministry of Hydrocarbons and Energy'),
    'sdg7_1_cae': ('census', 'electrification', +1, CENSUS),
    'sdg7_1_mcc': ('administrative', 'electricity metering', -1, 'electricity meters, Ministry of Hydrocarbons and Energy'),
    'sdg7_1_elc': ('census', 'energy', +1, CENSUS),
    'sdg8_5_tgm': ('census', 'work', 0, CENSUS),
    'sdg8_5_tgh': ('census', 'work', 0, CENSUS),
    'sdg8_6_etm': ('census', 'work', 0, CENSUS),
    'sdg8_6_eth': ('census', 'work', 0, CENSUS),
    'sdg8_9_pot': ('census', 'work', 0, CENSUS),
    'sdg8_10_dsb': ('administrative', 'finance', +1, 'financial regulator (ASFI)'),
    'sdg9_1_vpc': ('administrative', 'infrastructure', 0, 'road administration (ABC)'),
    'sdg9_8_ci': ('census', 'connectivity', +1, CENSUS),
    'sdg9_8_drb': ('administrative', 'connectivity', +1, 'telecom regulator (ATT)'),
    'sdg9_8_tfc': ('census', 'connectivity', +1, CENSUS),
    'sdg10_2_esp': ('census', 'language', -1, CENSUS),
    'sdg10_2_pel': ('census', 'inequality', 0, CENSUS),
    'sdg10_2_mre': ('census', 'inequality', 0, CENSUS),
    'sdg10_2_tpm': ('census', 'inequality', 0, CENSUS),
    'sdg10_2_gip': ('census', 'inequality', 0, CENSUS),
    'sdg10_4_gin': ('census', 'inequality', 0, CENSUS),
    'sdg11_1_thm': ('census', 'housing', -1, CENSUS),
    'sdg11_1_ssb': ('census', 'housing', -1, CENSUS),
    'sdg11_1_ava': ('census', 'housing', +1, CENSUS),
    'sdg11_2_atc': ('administrative', 'urban services', +1, 'vehicle fleet (INE)'),
    'sdg11_6_ipr': ('administrative', 'urban services', +1, 'municipal budgets (Fundación Jubileo)'),
    'sdg11_6_srr': ('census', 'urban services', +1, CENSUS),
    'sdg13_1_fec': ('administrative', 'climate', 0, 'civil defence (VIDECI)'),
    'sdg13_2_ect': ('administrative', 'transport', +1, 'vehicle fleet and fuel sales'),
    'sdg15_1_sap': ('administrative', 'land', 0, 'protected areas (WCS; SDSN Bolivia)'),
    'sdg16_1_thp': ('administrative', 'institutions and violence', 0, 'citizen-security observatory (OBSCD)'),
    'sdg16_6_cep': ('administrative', 'institutions and violence', 0, 'public finance (MEFP)'),
    'sdg16_7_tcs': ('administrative', 'institutions and violence', 0, 'ACLED'),
    'sdg16_9_nic': ('census', 'institutions and violence', +1, CENSUS),
    'sdg17_1_iil': ('administrative', 'public finance', +1, 'public finance (MEFP)'),
    'sdg17_18_ipc': ('administrative', 'public finance', 0, 'public finance (MEFP)'),
}
ATLAS_EXCLUDED = {  # indicator: reason (AUDIT §6.2, amendment 5)
    'sdg11_6_ica': 'satellite (MODIS PM2.5)', 'sdg13_1_icc': 'satellite inputs (MapBiomas land cover and others)',
    'sdg13_2_epb': 'satellite (MapBiomas deforestation)', 'sdg13_2_eci': 'satellite (GFED fires)',
    'sdg15_2_tpb': 'satellite (MapBiomas forest loss)', 'sdg15_5_pbd': 'satellite (MapBiomas)',
    'sdg15_5_pbi': 'satellite (MODIS burned area)', 'sdg8_9_pbt': 'municipal GDP model undocumented (AR-LAT)',
    'sdg2_2_smu': 'modelled: varies only through urbanization (EDSA)', 'sdg2_2_dcn': 'modelled: varies only through urbanization (EDSA)',
    'sdg2_2_osn': 'modelled: varies only through urbanization (EDSA)', 'sdg2_2_pam': 'modelled: varies only through urbanization (EDSA)',
    'sdg3_2_tmi': 'modelled: a department survey rate distributed by census weights (EDSA)',
    'sdg3_2_tmn': 'modelled: a department survey rate distributed by census weights (EDSA)',
}
AT = PIPE / 'inputs' / 'sdsn_atlas'
ATLAS_TABLES = ['sdg'] + [f'sdg{k:02d}' for k in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 16, 17)]


def _period(txt):
    """'2016' -> (2016, 2016); 'average 2013–2015' -> (2013, 2015); '~2012' -> (2012, 2012)."""
    ys = [int(y) for y in _re.findall(r'(\d{4})', txt)]
    return (ys[0], ys[-1])


arows, seen = [], set()
for f in ATLAS_TABLES:
    t = pd.read_csv(AT / f'{f}.csv', dtype={'geo_id': str})
    meta = {x['name']: x for x in _json.loads((AT / f'{f}_datapackage.json').read_text(encoding='utf-8'))['resources'][0]['schema']['fields']}
    for var in [c for c in t.columns if _re.match(r'sdg\d+_', c)] + (['index_sdg'] if f == 'sdg' else []):
        seen.add(var)
        if var in ATLAS_EXCLUDED:
            continue
        assert var in ATLAS_KEEP, f'Atlas indicator {var} is not classified: add it to ATLAS_KEEP or ATLAS_EXCLUDED'
        kind, fam, sign, src = ATLAS_KEEP[var]
        ry = meta[var]['geo:reference_years']
        r = t[['geo_id', 'year', var]].rename(columns={'year': 'atlas_year', var: 'value'})
        r['indicator'], r['title'], r['sdg'] = var, meta[var]['title'], int(meta[var].get('geo:sdg', 0) or 0)
        r['kind'], r['family'], r['expected_sign'], r['source'] = kind, fam, sign, src
        r['ref_period'] = r.atlas_year.map(lambda y: ry[str(y)])
        r['ref_start'] = r.ref_period.map(lambda x: _period(x)[0])
        r['ref_end'] = r.ref_period.map(lambda x: _period(x)[1])
        r['ref_year'] = (r.ref_start + r.ref_end) // 2               # the single year, or the midpoint of an average
        arows.append(r)
assert seen == set(ATLAS_KEEP) | set(ATLAS_EXCLUDED), sorted((set(ATLAS_KEEP) | set(ATLAS_EXCLUDED)) ^ seen)
assert len(ATLAS_KEEP) - 1 + len(ATLAS_EXCLUDED) == 81                # the Atlas's 81 indicators, plus the IDS
at = pd.concat(arows, ignore_index=True)
urb = pd.read_csv(AT / 'sdg.csv', dtype={'geo_id': str})
assert set(at.geo_id) == set(units.geo_id) and at.groupby(['indicator', 'atlas_year']).geo_id.nunique().eq(343).all()
assert not at.duplicated(['geo_id', 'indicator', 'atlas_year']).any()
at = units[['geo_id', 'ine_mun_id', 'name', 'dept']].merge(at, on='geo_id')
at = at.merge(urb.loc[urb.year == 2024, ['geo_id', 'urbanization']].rename(columns={'urbanization': 'urbanization_2024'}),
              on='geo_id', how='left')
at = at.sort_values(['indicator', 'atlas_year', 'geo_id']).reset_index(drop=True)
at.to_csv(OUT / 'bolivia343_sdsn_atlas_benchmarks.csv', index=False, float_format='%.6f')

print('census benchmarks:', len(cb), 'rows; national totals', {y: int(round(cb[cb.census_year == y].pop_census.sum())) for y in yrs})
print('household assets:', len(ab), 'rows; index items', INDEX_ITEMS, '; PC1 variance share', round(VAR1, 3),
      '; Tucker congruence by census', {y: round(v, 3) for y, v in TUCKER.items()})
print('SDSN Atlas benchmarks:', len(at), 'rows,', at.indicator.nunique(), 'indicators', at.drop_duplicates('indicator').kind.value_counts().to_dict(),
      '; missing values', int(at.value.isna().sum()))
print('electricity (any source), national:', {y: round(cb[cb.census_year == y].hh_elec.sum() / cb[cb.census_year == y].hh_total.sum(), 4) for y in yrs})
print('yearly census population:', len(ann), 'rows; 1992 / 2012 / 2024 totals',
      [int(ann[ann.year == t].pop_census.sum()) for t in (1992, 2012, 2024)])
print('department GDP:', len(g), 'rows,', g.year.min(), '-', g.year.max(), '; preliminary from', g[g.preliminary == 1].year.min())
print('1992 bridge: units whose 1992 count was shared out:', sorted(F[F.share < 1].old.unique()))
