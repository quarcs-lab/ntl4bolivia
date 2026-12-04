"""Independent cross-check of the Stata panel built by build_bolivia343_dmsplike_panel_dta.do (version 1.0).

Reads ntl_popw_bolivia343_dmsplike_annual_panel.dta with pandas and checks it against the delivered CSVs, the
light diagnostics and the anomaly table WITHOUT reusing any Stata logic: every derived variable is
recomputed here. It also reads the data signature that Stata stored inside the .dta. A fork of the
VIIRS-like panel's check_bolivia343_panel_dta.py (version 3.1).

Run with any Python that has pandas and numpy:
    python check_bolivia343_dmsplike_panel_dta.py            # build pipeline, from exports/ntl-popweighted-bolivia-adm3-dmsp-like/
    python code/check_bolivia343_dmsplike_panel_dta.py       # data package, from its root
    python check_bolivia343_dmsplike_panel_dta.py DATA_DIR   # any folder holding the data files
The data folder is found next to this script (dmsp-like-via-bolivia343-boundaries/, else ../data/),
or in the current directory's dmsp-like-via-bolivia343-boundaries/.
Prints one PASS/FAIL line per check and exits non-zero if any check fails.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_HERE = Path(__file__).resolve().parent
if len(sys.argv) > 1:
    DATA = Path(sys.argv[1])
elif Path('dmsp-like-via-bolivia343-boundaries').is_dir():
    DATA = Path('dmsp-like-via-bolivia343-boundaries')
elif (_HERE / 'dmsp-like-via-bolivia343-boundaries').is_dir():
    DATA = _HERE / 'dmsp-like-via-bolivia343-boundaries'
else:
    DATA = _HERE.parent / 'data'
DTA = DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.dta'
CSV = DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.csv'
TWIN = DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel_full.csv'
POPC = DATA / 'bolivia343_population_annual_census.csv'
POPW = DATA / 'pop_bolivia343_wpr2025a_2015_2024.csv'
CENSUS = DATA / 'bolivia343_census_benchmarks.csv'
ANOM = DATA / 'bolivia343_dmsplike_anomalies.csv'
DIAG = DATA / 'bolivia343_dmsplike_light_diagnostics.csv'
VERSION = '1.0'
N_VARS = 65
LIT_T = 0                   # lit = DN > 0
LIT_TS = 9                  # strictly lit = DN > 9 (PT1)
N_NOLIT = 4891              # unit-years with no lit pixel (measured on the delivered panel)
N_NOLIT_T = 8794            # unit-years with no strictly lit pixel
MAX_W_OVER = 0.1            # tolerance for a sub-grid weighted count above its whole-pixel count
N_SLIVER0 = 15              # unit-years with a lit sliver on the sub-grid but N_Lit = 0
SLIVER_MAX = 0.04           # the largest such sliver is 0.038 pixel-equivalents

# Stata name -> CSV name, for every column carried over unchanged from the Earth Engine CSV.
CARRIED = {'geo_id': 'geo_id', 'ine_mun_id': 'ine_mun_id', 'mun_name': 'name',
           'mun_name_ascii': 'name_ascii', 'dept': 'dept', 'unit_type': 'unit_type', 'year': 'year',
           'ntl_sum': 'Sum_NTL', 'ntl_sum_area': 'SumArea_NTL', 'ntl_mean_lit': 'Mean_NTL',
           'ntl_pw_mean': 'PWMean_NTL', 'n_px_lit': 'N_Lit', 'n_px_valid': 'N_Valid',
           'n_px_lit_w': 'N_LitW', 'n_px_valid_w': 'N_ValidW', 'pw_obs_share': 'PWObsShare',
           'pop_2024': 'Population', 'area_geod_km2': 'Area_km2', 'area_ea_km2': 'AreaEA_km2',
           'ntl_sum_lit': 'SumLit_NTL', 'ntl_pw_mean_tv': 'PWMeanTV_NTL',
           'n_px_lit_t': 'N_LitT', 'n_px_lit_t_w': 'N_LitTW', 'ntl_mean_lit_t': 'Mean_NTL_T',
           'ntl_sum_lit_t': 'SumLit_NTL_T', 'n_px_gt63': 'N_Gt63', 'ntl_sum_gt63': 'SumGt63_NTL'}
DIAG_COLS = ['fire_share', 'nonres_share', 'gaia_imperv_px']
ORDER = ['mun_id', 'geo_id', 'ine_mun_id', 'mun_name', 'mun_name_ascii', 'dept', 'dept_code',
         'unit_type', 'unit_type_code', 'year', 'era', 'vnl_phase',
         'ntl_pw_mean', 'ntl_pw_mean_tv', 'ntl_sum', 'ntl_sum_area', 'ntl_sum_lit', 'ntl_sum_res', 'ntl_sum_lit_t',
         'ntl_sum_gt63', 'ntl_mean_lit', 'ntl_mean_lit_t',
         'n_px_lit', 'n_px_lit_t', 'n_px_gt63', 'n_px_valid', 'n_px_lit_w', 'n_px_lit_t_w', 'n_px_valid_w', 'pw_obs_share',
         'pop_2024', 'pop_census', 'pop_census_method', 'pop_wp', 'area_ea_km2', 'area_geod_km2',
         'lit_share', 'lit_share_t', 'ntl_pc', 'ntl_pc_census', 'ntl_pc_wp',
         'nonres_share', 'fire_share', 'gaia_imperv_px', 'flag_light_pc10',
         'ln_ntl_pw_mean', 'ln_ntl_pc', 'ln_ntl_mean_lit', 'ln_lit_share',
         'lnp_ntl_sum', 'lnp_ntl_pw_mean', 'lnp_ntl_pc', 'lnp_ntl_pc_census', 'lnp_ntl_pc_wp',
         'lnp_ntl_mean_lit', 'lnp_lit_share', 'lnp_ntl_mean_lit_t', 'lnp_lit_share_t',
         'anom_n', 'anom_n_cand', 'anom_n_spike', 'anom_n_break', 'anom_n_spatial', 'anom_corrob',
         'anom_shortlist']
DEPTS = {1: 'Chuquisaca', 2: 'La Paz', 3: 'Cochabamba', 4: 'Oruro', 5: 'Potosí', 6: 'Tarija',
         7: 'Santa Cruz', 8: 'Beni', 9: 'Pando'}
UNIT_TYPES = {'municipality': 1, 'indigenous_autonomy': 2, 'tioc': 3}
NATIONAL = {1992: 6_420_792, 2001: 8_274_325, 2012: 10_059_856, 2024: 11_365_333}

results = []


def check(name, ok):
    results.append((name, bool(ok)))
    print(f'{"PASS" if ok else "FAIL"}  {name}')


def dta_chars(path):
    """The characteristics stored in a format-118 .dta, as {(varname, charname): contents}. Stata's
    `datasignature set` keeps the signature in _dta[datasignature_si]; pandas does not read these."""
    b = Path(path).read_bytes()
    i, end, out = b.index(b'<characteristics>') + 17, b.index(b'</characteristics>'), {}
    order = 'little' if b'<byteorder>LSF</byteorder>' in b[:200] else 'big'
    while i < end:
        assert b[i:i + 4] == b'<ch>', 'unexpected .dta layout'
        n = int.from_bytes(b[i + 4:i + 8], order)
        body = b[i + 8:i + 8 + n]
        name = lambda x: x.split(b'\0', 1)[0].decode('utf-8')
        out[(name(body[:129]), name(body[129:258]))] = name(body[258:])
        i += 8 + n + 5                                   # '</ch>'
    return out


def same(a, b, rtol=0.0):
    """Equal element-wise, NaN == NaN; exact unless rtol is given."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != b.shape or not np.array_equal(np.isnan(a), np.isnan(b)):
        return False
    m = ~np.isnan(a)
    return np.array_equal(a[m], b[m]) if rtol == 0 else np.allclose(a[m], b[m], rtol=rtol, atol=0)


# ---------------------------------------------------------------- the file itself
head = DTA.read_bytes()[:64]                      # '<stata_dta><header><release>118</release>...'
fmt = int(head.split(b'<release>')[1][:3]) if head.startswith(b'<stata_dta>') else None
with pd.io.stata.StataReader(DTA) as rd:
    data_label = rd.data_label
    var_labels = rd.variable_labels()
    value_labels = rd.value_labels()
    dta = rd.read(convert_categoricals=False, convert_dates=False)   # year is %ty: keep it an integer
check('.dta format 118 (opens in Stata 14+)', fmt == 118)
check(f'dataset label set, names version {VERSION}', f'v{VERSION}' in data_label)
check(f'{N_VARS} variables, in the documented order', len(ORDER) == N_VARS and list(dta.columns) == ORDER)
chars = dta_chars(DTA)
sig = chars.get(('_dta', 'datasignature_si'), '')
check(f'data signature stored by Stata, for {len(dta):,} rows x {N_VARS} variables: {sig}',
      sig.startswith(f'{len(dta)}:{N_VARS}(') and chars.get(('_dta', 'version'), '').startswith(VERSION))
check('11,319 rows = 343 units x 33 years', len(dta) == 11319 and dta.mun_id.nunique() == 343
      and sorted(dta.year.unique()) == list(range(1992, 2025)))
check('sorted by mun_id, year; unique keys', dta[['mun_id', 'year']].equals(
    dta[['mun_id', 'year']].sort_values(['mun_id', 'year']))
      and not dta.duplicated(['mun_id', 'year']).any() and not dta.duplicated(['geo_id', 'year']).any())
check('every variable labelled, labels <= 80 chars',
      all(var_labels.get(v, '').strip() for v in ORDER) and max(len(s) for s in var_labels.values()) <= 80)

# ---------------------------------------------------------------- against the delivered CSV
# float_precision='round_trip': pandas' default fast parser is off by up to 1e-13 (relative) on these
# 17-digit values, while Stata's import delimited parses them exactly (measured 2026-12-02).
csv = pd.read_csv(CSV, dtype={'geo_id': str, 'ine_mun_id': str, 'date': str}, float_precision='round_trip')
csv = csv.set_index(['geo_id', 'year']).sort_index()
d = dta.set_index(['geo_id', 'year'], drop=False).sort_index()
check('same (geo_id, year) keys as the CSV', d.index.equals(csv.index))
for s, c in CARRIED.items():
    if s in ('geo_id', 'year'):
        continue
    if csv[c].dtype == object:
        ok = (d[s].astype(str).values == csv[c].astype(str).values).all()
    else:
        ok = same(d[s].values, csv[c].values)
    check(f'{s} == CSV {c} exactly', ok)
check('accents survived (e.g. Potosí, Autonomía)', (d.dept == 'Potosí').any()
      and d.mun_name.str.contains('Autonomía').any())

# ---------------------------------------------------------------- identifiers, era, partial years
check('mun_id == int(ine_mun_id)', (d.mun_id.astype(int) == d.ine_mun_id.astype(int)).all())
check('dept_code == INE prefix and decodes to dept',
      (d.dept_code.astype(int) == d.ine_mun_id.str[:2].astype(int)).all()
      and (d.dept_code.astype(int).map(DEPTS) == d.dept).all()
      and value_labels.get('dept_lbl') == DEPTS)
check('unit_type_code matches unit_type', (d.unit_type.map(UNIT_TYPES) == d.unit_type_code).all())
u = d.drop_duplicates('geo_id')
check('unit types 335 / 5 / 3, Uru Chipaya (040903) an indigenous autonomy',
      u.unit_type.value_counts().to_dict() == {'municipality': 335, 'indigenous_autonomy': 5, 'tioc': 3}
      and (u.loc[u.ine_mun_id == '040903', 'unit_type'] == 'indigenous_autonomy').all())
check('era: 1 (DMSP) for 1992-2013, 2 (VIIRS-derived) for 2014-2024', (d.era == np.where(d.year <= 2013, 1, 2)).all())
check('vnl_phase: 0 for 1992-2013, 1 for 2014-2016, 2 for 2017-2024',
      (d.vnl_phase == np.select([d.year <= 2013, d.year <= 2016], [0, 1], 2)).all())

# ---------------------------------------------------------------- measure definitions
lit = csv.N_Lit > 0
litT = csv.N_LitT > 0
check('Mean_NTL == SumLit_NTL / N_LitW, and at least 1 (a mean of whole numbers above 0)',
      same(csv.Mean_NTL[lit], csv.SumLit_NTL[lit] / csv.N_LitW[lit], rtol=1e-12) and (csv.Mean_NTL[lit] >= 1 - 1e-9).all())
check(f'Mean_NTL blank exactly when N_Lit == 0 ({N_NOLIT:,} unit-years)',
      (csv.Mean_NTL.isna() == ~lit).all() and int((~lit).sum()) == N_NOLIT)
check(f'Mean_NTL_T == SumLit_NTL_T / N_LitTW, and at least {LIT_TS + 1}',
      same(csv.Mean_NTL_T[litT], csv.SumLit_NTL_T[litT] / csv.N_LitTW[litT], rtol=1e-12)
      and (csv.Mean_NTL_T[litT] >= LIT_TS + 1 - 1e-9).all())
check(f'Mean_NTL_T blank exactly when N_LitT == 0 ({N_NOLIT_T:,} unit-years)',
      (csv.Mean_NTL_T.isna() == ~litT).all() and int((~litT).sum()) == N_NOLIT_T)
check('SumLit_NTL == Sum_NTL (lit = DN > 0 is all positive light)', same(csv.SumLit_NTL, csv.Sum_NTL, rtol=1e-12))
check('SumGt63_NTL <= SumLit_NTL_T <= Sum_NTL; N_Gt63 <= N_LitT <= N_Lit; N_LitTW <= N_LitW',
      (csv.SumLit_NTL_T <= csv.Sum_NTL * (1 + 1e-8)).all()   # 1e-8: two EE reductions of the same pixels differ by <= 4.2e-9 (Colcapirhua)
      and (csv.SumGt63_NTL <= csv.SumLit_NTL_T * (1 + 1e-12) + 1e-12).all()
      and (csv.N_Gt63 <= csv.N_LitT).all() and (csv.N_LitT <= csv.N_Lit).all()
      and (csv.N_LitTW <= csv.N_LitW * (1 + 1e-12) + 1e-12).all())
check(f'sub-grid weighted counts within {MAX_W_OVER:g} of the whole-pixel counts; N_LitW > 0 wherever N_Lit > 0; {N_SLIVER0} slivers (< {SLIVER_MAX}) where N_Lit = 0',
      (csv.N_LitW <= csv.N_Lit + MAX_W_OVER).all() and (csv.N_ValidW <= csv.N_Valid + MAX_W_OVER).all()
      and (csv.N_LitW[lit] > 0).all() and int(((csv.N_LitW > 0) & ~lit).sum()) == N_SLIVER0 and (csv.N_LitW[~lit] < SLIVER_MAX).all())
check('PWMeanTV_NTL blank outside 2015-2024; equal to PWMean_NTL in 2024 (same raster)',
      (csv.PWMeanTV_NTL.isna() == ~csv.index.get_level_values('year').isin(range(2015, 2025))).all()
      and same(csv.xs(2024, level='year').PWMeanTV_NTL, csv.xs(2024, level='year').PWMean_NTL, rtol=1e-12))

# ---------------------------------------------------------------- population series
pc = pd.read_csv(POPC, dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip').set_index(['geo_id', 'year']).sort_index()
pw = pd.read_csv(POPW, dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip').set_index(['geo_id', 'year']).sort_index()
check('pop_census == census CSV, every unit-year', pc.index.equals(d.index) and same(d.pop_census, pc.pop_census)
      and (d.pop_census_method.values == pc.pop_census_method.values).all())
pwr = pw.reindex(d.index)
check('pop_wp == WorldPop CSV (native grid), missing outside 2015-2024',
      list(pw.reset_index().columns) == ['geo_id', 'year', 'ine_mun_id', 'Population', 'PopPixels']
      and same(d.pop_wp, pwr.Population) and (d.pop_wp.isna() == ~d.year.between(2015, 2024)).all())
check('WorldPop 2024 row == the fixed weight pop_2024',
      same(d.loc[d.year == 2024, 'pop_wp'], d.loc[d.year == 2024, 'pop_2024']))
cb = pd.read_csv(CENSUS, dtype={'geo_id': str, 'ine_mun_id': str})
check('census benchmarks: 343 units x 4 censuses, national totals == INE',
      len(cb) == 343 * 4 and all(abs(cb[cb.census_year == y].pop_census.sum() - t) < 1e-3 for y, t in NATIONAL.items()))

# ---------------------------------------------------------------- light diagnostics, carried
dg = pd.read_csv(DIAG, dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip').set_index(['geo_id', 'year']).sort_index()
check('light diagnostics: same keys and ine_mun_id', dg.index.equals(d.index) and (dg.ine_mun_id.values == d.ine_mun_id.values).all())
for v in DIAG_COLS:
    check(f'{v} == light-diagnostics CSV', same(d[v].values, dg[v].values))

# ---------------------------------------------------------------- derived measures, recomputed
lit_share = csv.N_LitW / csv.N_ValidW
ntl_pc = csv.Sum_NTL / csv.Population
check('lit_share == N_LitW / N_ValidW', same(d.lit_share.values, lit_share.values, rtol=1e-15))
lit_share_t = csv.N_LitTW / csv.N_ValidW
check('lit_share_t == N_LitTW / N_ValidW', same(d.lit_share_t.values, lit_share_t.values, rtol=1e-15))
check('ntl_pc == Sum_NTL / Population', same(d.ntl_pc.values, ntl_pc.values, rtol=1e-15))
check('ntl_pc_census == Sum_NTL / pop_census', same(d.ntl_pc_census, csv.Sum_NTL / pc.pop_census, rtol=1e-15))
check('ntl_pc_wp == Sum_NTL / pop_wp', same(d.ntl_pc_wp, csv.Sum_NTL / pwr.Population, rtol=1e-15))
for lnv, x in [('ln_ntl_pw_mean', csv.PWMean_NTL), ('ln_ntl_pc', ntl_pc),
               ('ln_ntl_mean_lit', csv.Mean_NTL), ('ln_lit_share', lit_share)]:
    eps = 0.1 * x[x > 0].median()                       # the notebook's rule
    check(f'{lnv} == ln(x + eps), eps = {eps:.4g}', same(d[lnv].values, np.log(x + eps).values, rtol=1e-12))
for lnv, x in [('lnp_ntl_sum', csv.Sum_NTL), ('lnp_ntl_pw_mean', csv.PWMean_NTL), ('lnp_ntl_pc', ntl_pc),
               ('lnp_ntl_pc_census', csv.Sum_NTL / pc.pop_census), ('lnp_ntl_pc_wp', csv.Sum_NTL / pwr.Population),
               ('lnp_ntl_mean_lit', csv.Mean_NTL), ('lnp_lit_share', lit_share),
               ('lnp_ntl_mean_lit_t', csv.Mean_NTL_T), ('lnp_lit_share_t', lit_share_t)]:
    check(f'{lnv} == ln(x), missing where x <= 0', same(d[lnv].values, np.log(x.where(x > 0)).values, rtol=1e-12))
res = np.where(csv.Sum_NTL == 0, 0.0, csv.Sum_NTL * (1 - dg.nonres_share))
check('ntl_sum_res == Sum_NTL x (1 - nonres_share), 0 where Sum_NTL = 0', same(d.ntl_sum_res.values, res, rtol=1e-15))
yr = csv.index.get_level_values('year')
nat = (csv.Sum_NTL.groupby(yr).transform('sum') / pc.pop_census.groupby(yr).transform('sum'))
flag = (csv.Sum_NTL / pc.pop_census > 10 * nat).astype(int)
check(f'flag_light_pc10 == light per census person > 10x national ({int(flag.sum())} unit-years)',
      (d.flag_light_pc10.astype(int).values == flag.values).all())

# ---------------------------------------------------------------- anomaly flags, recomputed
a = pd.read_csv(ANOM, dtype={'geo_id': str, 'ine_mun_id': str})
fam = np.select([a.anomaly_type.isin(['spike', 'dip']),
                 a.anomaly_type.isin(['level shift', 'trend change']),
                 a.anomaly_type.str.startswith('LISA ') |
                 a.anomaly_type.str.startswith('change out of line with neighbours')],
                ['spike', 'break', 'spatial'], default='')
check('every anomaly row falls in one family', (fam != '').all())
# A flag = one (measure x KIND) at a unit-year; the window is not part of the kind (v2.0 fix).
kind = a.anomaly_type.map(lambda t: re.sub(r'change \d{4}→\d{4}', 'change', re.sub(r' \(\d{4}→\d{4}\)$', '', t)))
check('no window left in the anomaly kind', not kind.str.contains(r'\d{4}→').any())
a = a.assign(family=fam, kind=kind, cand=(a.context_tag == 'candidate').astype(int))
flags = (a.groupby(['geo_id', 'year', 'measure', 'kind', 'family'])
          .agg(cand=('cand', 'max'), corr=('corroboration', 'max')).reset_index())
per = flags.groupby(['geo_id', 'year']).agg(
    anom_n=('family', 'size'), anom_n_cand=('cand', 'sum'),
    anom_n_spike=('family', lambda s: (s == 'spike').sum()),
    anom_n_break=('family', lambda s: (s == 'break').sum()),
    anom_n_spatial=('family', lambda s: (s == 'spatial').sum()),
    anom_corrob=('corr', 'max'))
per = per.reindex(d.index, fill_value=0)
for v in per.columns:
    check(f'{v} == recomputed from the anomaly table', (d[v].astype(int).values == per[v].astype(int).values).all())
short = set(a.loc[(a.context_tag == 'candidate') & (a.corroboration >= 3), 'geo_id'])   # both eras are observations
check(f'anom_shortlist == the notebook shortlist ({len(short)} units)',
      (d.anom_shortlist.astype(int) == d.geo_id.isin(short).astype(int)).all()
      and d.loc[d.anom_shortlist == 1, 'geo_id'].nunique() == len(short))

# ---------------------------------------------------------------- the CSV twin
tw = pd.read_csv(TWIN, dtype={'geo_id': str, 'ine_mun_id': str}, float_precision='round_trip')
ok = list(tw.columns) == ORDER and len(tw) == len(dta)
for v in ORDER:
    if not ok:
        break
    if dta[v].dtype == object:
        ok = (tw[v].fillna('').astype(str).values == dta[v].fillna('').astype(str).values).all()
    else:
        ok = same(tw[v].values, dta[v].values, rtol=1e-15)
check('CSV twin == the .dta, every variable', ok)

n_fail = sum(not ok for _, ok in results)
print(f'\n{len(results) - n_fail} of {len(results)} checks passed.')
sys.exit(1 if n_fail else 0)
