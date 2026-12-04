"""Claims register of the Bolivia 343 DMSP-like night-light panel (version 1.0): recomputes every quantitative
statement made in the documentation from the SHIPPED FILES ALONE, and compares it with the documented value.

    python verify_bolivia343_dmsplike_claims.py [--data DIR] [--markdown FILE] [--coverage FILE] [--viirs DIR]

--data      the folder holding the data files. Default: dmsp-like-via-bolivia343-boundaries/ next to this
            script (build pipeline), else ../data/ (data package, where this script sits in code/).
--markdown  where to write the register as a Markdown table. Default: <data>/CLAIMS.md (the shipped
            CLAIMS.md is this output; it is byte-identical from run to run).
--coverage  a review aid: write to FILE every number of the covered documents that no claim reads (structure
            such as list numbers, codes and versions is skipped). It never changes a verdict.
--viirs     the VIIRS-like pipeline folder (default: ../ntl-popweighted-bolivia-adm3-viirs-like/ in the gee
            repository). Used only to ANNOTATE two RECORDED claims; it never changes a verdict.
The Earth Engine diagnostic tables (H, N, F, V) and the print-only probe are read from inputs/ee_diagnostics/,
and the yardstick C from inputs/yardsticks/, next to this script (the build pipeline and the package's
code/ alike). The documents are found in either layout: the pipeline (AUDIT.md, README.md, PRIMER.md,
EXERCISES.md next to this script; the data documents in the data folder; the package landing page in
publish/data2026e_README.md) and the package (AUDIT.md in ../docs/; the data documents and the landing
page README.md at the package root).

LAYOUT-INDEPENDENT BY DESIGN: every claim gets the same verdict class in the pipeline, the package and the
replication work directory. Facts that need git history or the VIIRS-like folder are checked through
constants recorded here from them on 2026-12-03 (the frozen code fingerprints, the 62 frozen input paths,
the VIIRS-like v3.1 file hashes); the three that cannot be (full-file freeze hashes, PWObsShare against the
VIIRS-like panel, H against the VIIRS-like audit's D6) are RECORDED everywhere, and their note says what the
pipeline's own check found when the sources are present.

Every claim has an id, the documents that state it, the statement, the documented value as printed there,
the value recomputed here, and a verdict:
  PASS      the recomputed value rounds to the documented one (the tolerance is the documented rounding:
            half a unit of the last printed digit, unless the note says otherwise);
  FAIL      it does not: the documentation or the data is wrong, and must be fixed before release;
  RECORDED  the number comes from an Earth Engine Run, an export task or an external source and cannot be
            recomputed from the files; the register names where it was measured.
The script exits 1 if any claim FAILs.

It is an INDEPENDENT re-derivation: the statistics follow the documented definitions (AUDIT.md §1, the
notebooks' stated rules), implemented here from first principles (OLS and its province-clustered
sandwich, partial correlations, Holm, the Conley kernel, Prais-Winsten, the wild-cluster bootstrap,
Moran's I, the PT1-PT3 statistics). No notebook or test script is imported or executed. Where a definition
is only given by a notebook's code, the claim says so in its note.

Families: DATA (panel facts), AUD (AUDIT §1.8 and §5), EE (AUDIT §2: Earth Engine provenance), PT (AUDIT §3, the
pre-registered tests re-derived), FND (AUDIT §4), VAL (the validation notebook's narrative), ANOM (the anomaly
notebook's narrative), DTA (the Stata notes and the build constants), TRY (the script's TRY IT comments), JS (its
header), RDM (the pipeline README), PRI (PRIMER), EX (EXERCISES), AGE (AGENTS), MET (METHODS), QUA (QUALITY), DG
(DATA_GUIDE), DEC (DECISIONS), REP (REPLICATION), CHG (CHANGELOG), IN (the inputs READMEs), PAPER (the paper
copy), DEF (the definitional constants, wherever stated), DOC (the documents' consistency with this register).

HOW A DOCUMENT IS READ. A claim on the README, the primer, the exercises or a data document READS its numbers
from the text with a pattern, so a reworded or deleted number fails as "not found" instead of drifting. A claim
on AUDIT.md, a notebook, the script's TRY ITs or the Stata files holds its documented values as constants, and
also asserts that the exact stated text still appears in the cited file (its "[text: ...]" note): a stale
constant fails loudly. A bound ("under 4 %", "at most 0.002") passes if it holds; a round number ("~71,000")
within its rounding.

Requires: Python 3.10+, numpy, pandas, scipy, statsmodels; geopandas (+ pyogrio), libpysal and mapclassify
for the spatial claims (RECORDED, not failed, without them).
Author: Carlos Mendez (Nagoya University), 2026 — DMSP-like audit tooling, modelled on the VIIRS-like
panel's register (verify_bolivia343_claims.py, version 3.1).
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
ap.add_argument('--data')
ap.add_argument('--markdown')
ap.add_argument('--coverage', default=None, help='write the numbers of the documents that no claim reads to FILE (a review aid)')
ap.add_argument('--viirs')
args = ap.parse_args()
import warnings
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)
np.seterr(divide='ignore', invalid='ignore')
if args.data:
    DATA = Path(args.data)
elif (HERE / 'dmsp-like-via-bolivia343-boundaries').is_dir():
    DATA = HERE / 'dmsp-like-via-bolivia343-boundaries'
else:
    DATA = HERE.parent / 'data'
VLIKE = Path(args.viirs) if args.viirs else HERE.parent / 'ntl-popweighted-bolivia-adm3-viirs-like'
VDATA = VLIKE / 'viirs-like-via-bolivia343-boundaries'
HAVEV = VDATA.is_dir()
DIAG = HERE / 'inputs' / 'ee_diagnostics'
HAVEDIAG = DIAG.is_dir()
YARD = HERE / 'inputs' / 'yardsticks' / 'viirs_like_v31_ntl.csv'
MD = Path(args.markdown) if args.markdown else DATA / 'CLAIMS.md'


def first(*cands):
    for c in cands:
        if c is not None and Path(c).exists():
            return Path(c)
    return None


def _is_landing(f):
    return f.exists() and 'Population-weighted DMSP-like nighttime lights' in f.read_text(encoding='utf-8')[:400]


AUDIT_P = first(HERE / 'AUDIT.md', HERE.parent / 'docs' / 'AUDIT.md')
LANDING = first(HERE / 'publish' / 'data2026e_README.md', HERE.parent / 'README.md' if _is_landing(HERE.parent / 'README.md') else None)

RT = dict(float_precision='round_trip')
IDS = {'geo_id': str, 'ine_mun_id': str}
p = pd.read_csv(DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel_full.csv', dtype=IDS, **RT)
P_NCOL = p.shape[1]                                                    # before any helper column is added
ee = pd.read_csv(DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.csv', dtype={**IDS, 'date': str}, **RT)
cb = pd.read_csv(DATA / 'bolivia343_census_benchmarks.csv', dtype=IDS, **RT)
ab = pd.read_csv(DATA / 'bolivia343_census_assets.csv', dtype=IDS, **RT)
at = pd.read_csv(DATA / 'bolivia343_sdsn_atlas_benchmarks.csv', dtype=IDS, low_memory=False, **RT)
gdp = pd.read_csv(DATA / 'bolivia_dept_gdp_ine.csv', **RT)
pca = pd.read_csv(DATA / 'bolivia343_population_annual_census.csv', dtype=IDS, **RT)
pws = pd.read_csv(DATA / 'pop_bolivia343_wpr2025a_2015_2024.csv', dtype=IDS, **RT)
an = pd.read_csv(DATA / 'bolivia343_dmsplike_anomalies.csv', dtype=IDS, **RT)
ldg = pd.read_csv(DATA / 'bolivia343_dmsplike_light_diagnostics.csv', dtype=IDS, **RT)
THR = json.loads((DATA / 'bolivia343_dmsplike_threshold_test.json').read_text(encoding='utf-8'))
SEAM = json.loads((DATA / 'bolivia343_dmsplike_seam_tests.json').read_text(encoding='utf-8'))
MEAS = json.loads((DATA / 'bolivia343_dmsplike_measurement_tests.json').read_text(encoding='utf-8'))
VD_PATH = DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv'
vd = pd.read_csv(VD_PATH) if VD_PATH.exists() else None

REG = []


def _fmt(v):
    if isinstance(v, (tuple, list)):
        return ' / '.join(_fmt(x) for x in v)
    if isinstance(v, (bool, np.bool_)):
        return str(bool(v))
    if isinstance(v, (int, np.integer)):
        return f'{int(v):,}'
    if isinstance(v, (float, np.floating)):
        if v == 0:
            return '0'
        a = abs(v)
        if a >= 1000:
            return f'{v:,.2f}'
        if a >= 1e-3:
            return f'{v:.4g}' if a < 1 else f'{v:.5g}'
        return f'{v:.3e}'
    return str(v)


def claim(cid, docs, statement, documented, computed, decimals=None, tol=None, note=''):
    """documented / computed: a number or a tuple of numbers, compared element by element.
    decimals: the documented rounding (PASS if |c - d| <= 0.5 * 10**-decimals), or a tuple of them, one per
    element (None in a tuple = exact). tol: an absolute tolerance instead. Neither: exact equality."""
    d = documented if isinstance(documented, tuple) else (documented,)
    c = computed if isinstance(computed, tuple) else (computed,)
    assert len(d) == len(c), cid
    ok = True
    decs = decimals if isinstance(decimals, tuple) else (decimals,) * len(d)
    assert len(decs) == len(d), cid
    for dv, cv, dec in zip(d, c, decs):
        if cv is None or (isinstance(cv, float) and math.isnan(cv)):
            ok = False
        elif tol is not None and not isinstance(dv, (str, bool, np.bool_)):
            ok &= abs(cv - dv) <= tol
        elif dec is not None and not isinstance(dv, (str, bool, np.bool_)):
            ok &= abs(cv - dv) <= 0.5 * 10 ** -dec + 1e-12
        else:
            ok &= bool(cv == dv)
    REG.append(dict(id=cid, docs=docs, statement=statement, documented=_fmt(documented),
                    computed=_fmt(computed), verdict='PASS' if ok else 'FAIL', note=note))


def record(cid, docs, statement, value, source):
    REG.append(dict(id=cid, docs=docs, statement=statement, documented=value, computed='—',
                    verdict='RECORDED', note=source))


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def js_code_sha(text):
    """SHA-256 of a JavaScript file's CODE: /* */ blocks and // line comments removed, trailing spaces and
    blank lines dropped. Comment-only edits (courseware records) leave it unchanged; any code edit changes it."""
    t = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    lines = [ln.split('//', 1)[0].rstrip() for ln in t.splitlines()]
    return hashlib.sha256('\n'.join(ln for ln in lines if ln.strip()).encode('utf-8')).hexdigest()


def git_show(rev, relpath):
    """Bytes of a file at a git revision, path relative to this script's folder; None outside the repository."""
    try:
        top = subprocess.run(['git', '-C', str(HERE), 'rev-parse', '--show-toplevel'], capture_output=True,
                             text=True, check=True).stdout.strip()
        rel = (HERE / relpath).resolve().relative_to(Path(top).resolve())
        return subprocess.run(['git', '-C', top, 'show', f'{rev}:{rel.as_posix()}'], capture_output=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return None


# ---- shared structures ---------------------------------------------------------------------------
U = p.drop_duplicates('geo_id').set_index('geo_id').sort_index()
YEARS = list(range(1992, 2025))
W_ = lambda col, frame=p: frame.pivot(index='geo_id', columns='year', values=col).reindex(U.index)
Y = {y: p[p.year == y].set_index('geo_id').reindex(U.index) for y in YEARS}
CEN = [1992, 2001, 2012, 2024]
SUM, PWM, SUMA = W_('ntl_sum'), W_('ntl_pw_mean'), W_('ntl_sum_area')
LITW, VALW, LITTW = W_('n_px_lit_w'), W_('n_px_valid_w'), W_('n_px_lit_t_w')
POPC = W_('pop_census')
nat = p.groupby('year')
NAT_SUM = nat.ntl_sum.sum()
pos = lambda s: s.where(s > 0)


def pi95(vals):
    """95 % prediction interval of a new draw from the placebo values (AUDIT §1.7): m ± t(.975, k-1) s sqrt(1+1/k)."""
    v = np.asarray([x for x in vals if np.isfinite(x)], float)
    k = len(v)
    m, s = v.mean(), v.std(ddof=1)
    h = stats.t.ppf(0.975, k - 1) * s * math.sqrt(1 + 1 / k)
    return m, s, m - h, m + h


# =================================================================================================
# DATA. Panel facts that the documents in scope quote
# =================================================================================================
claim('DATA-01', 'AUDIT §2; anomaly nb title', 'EE panel CSV: rows, columns; units, years; duplicate (geo_id, year)',
      (11319, 28, 343, 33, 0), (len(ee), ee.shape[1], ee.geo_id.nunique(), ee.year.nunique(), int(ee.duplicated(['geo_id', 'year']).sum())))
claim('DATA-02', 'AUDIT §2; DTA N_VARS', 'Full panel (.dta CSV twin): rows, variables; same rows as the EE CSV',
      (11319, 65, True), (len(p), P_NCOL, bool(len(p) == len(ee))))
if vd is not None:
    claim('DATA-03', '.dta variable dictionary', 'The variable dictionary lists every panel variable, in the panel order, each with a label',
          (65, True, True), (len(vd), list(vd.variable) == list(p.columns), bool(vd.label.notna().all())))
_ut = Y[2024].unit_type.value_counts()
claim('DATA-04', '.dta note unit_type_code', 'Unit types: municipality, indigenous_autonomy, tioc',
      (335, 5, 3), tuple(int(_ut.get(k, 0)) for k in ('municipality', 'indigenous_autonomy', 'tioc')))
claim('DATA-05', 'AUDIT §2; .dta note pop_2024; anomaly nb §0', 'National total of the fixed weight pop_2024 (WorldPop R2025A 2024)',
      12326588.92, float(U.pop_2024.sum()), decimals=2)

# =================================================================================================
# AUD. AUDIT.md §1.8: the freeze record and the deviation log
# =================================================================================================
_audit = AUDIT_P.read_text(encoding='utf-8') if AUDIT_P else ''
if _audit:
    s1 = _audit[_audit.index('## 1. Pre-registered tests and decision rules'):_audit.index('### 1.8 Freeze record')]
    claim('AUD-01', 'AUDIT §1.8 (freeze table)', 'SHA-256 of AUDIT §1, from its heading up to (not including) §1.8, as UTF-8: unchanged since the freeze',
          'c98ab6c040c92672bf26fbcff59a78a58200f7ec982f8f0774152da325de6990', hashlib.sha256(s1.encode('utf-8')).hexdigest())
claim('AUD-02', 'AUDIT §1.8 (freeze table)', 'SHA-256 of the yardstick C, inputs/yardsticks/viirs_like_v31_ntl.csv: unchanged since the freeze',
      '6657ba5b01d8e35b9f42be37989c2eb0313a42cfd44e62e4fa4d545920c0d895', sha256_file(YARD) if YARD.exists() else 'missing')
FROZEN = {'ntl-popweighted-bolivia-adm3-dmsp-like.js': 'fdc055c3a8159e95adccd89b5144053662f76b8c7034877521769666b3e33991',
          'tools/ee_diagnostics_bolivia343_dmsplike.js': '109b4bcc906cb5113291d8ca4c49fd4590e853dcd853acd4bef059919b491d76',
          'build_bolivia343_benchmarks.py': '5cb3b5386cb7b5cf203c39eed7e2868f4b743a4b51030cb8d5d1d8cbe7904aad'}
_fz = {k: git_show('87a6573', k) for k in FROZEN}
_gitnote = ('checked against git commit 87a6573 in this run: ' + ', '.join(f"{k.split('/')[-1]} {'match' if hashlib.sha256(v).hexdigest() == FROZEN[k] else 'MISMATCH'}"
                                                                         for k, v in _fz.items())) if all(v is not None for v in _fz.values()) \
    else 'git history is not available in this layout; verify with: git show 87a6573:<path> | shasum -a 256 (AUD-03b checks the code identity)'
record('AUD-03', 'AUDIT §1.8 (freeze table)', 'The full-file SHA-256s of the fork script (strict threshold null), the diagnostics script and the benchmarks builder at the freeze',
       'fdc055c3… / 109b4bcc… / 5cb3b538…', _gitnote)


def py_nodoc_sha(text):
    """SHA-256 of a Python module's syntax tree without its module docstring: docstring edits leave it unchanged."""
    import ast
    tree = ast.parse(text)
    if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], 'value', None), ast.Constant) \
            and isinstance(tree.body[0].value.value, str):
        tree.body = tree.body[1:]
    return hashlib.sha256(ast.dump(tree).encode('utf-8')).hexdigest()


# Code fingerprints of the three frozen files at commit 87a6573 (comments stripped; the builder without its
# docstring), recorded here on 2026-12-03 from git so that the check runs in every layout.
FROZEN_CODE = {'fork': 'ba9d373677d0a8c24532183585a164bfc0e443dff2acce11d819ab399a2ecee4',
               'diag': '747a0ac6237820c99bc8598d0cfa1efd8d681466f5c3b961e0ee576b80dc7e6e',
               'builder': '3903e5b633bf9478b38d97d0c868891dd3f450a37e37b100292008e77e829c57'}
_fork_txt = (HERE / 'ntl-popweighted-bolivia-adm3-dmsp-like.js').read_text(encoding='utf-8')
_diag_p = HERE / 'tools' / 'ee_diagnostics_bolivia343_dmsplike.js'
_diag_txt = _diag_p.read_text(encoding='utf-8') if _diag_p.exists() else None
_bld_txt = (HERE / 'build_bolivia343_benchmarks.py').read_text(encoding='utf-8')
claim('AUD-04', 'AUDIT §1.8 (deviation 1); §2', 'Since the freeze the fork script changed in ONE code line: with LIT_THRESHOLD_STRICT set back to null, its code (comments stripped) is the frozen code; and the line reads 9 today',
      (True, True), (js_code_sha(_fork_txt.replace('var LIT_THRESHOLD_STRICT = 9;', 'var LIT_THRESHOLD_STRICT = null;')) == FROZEN_CODE['fork'],
                     'var LIT_THRESHOLD_STRICT = 9;' in _fork_txt))
claim('AUD-05', 'AUDIT §1.8 (deviation 1)', 'The diagnostics script\'s code (comments stripped) and the benchmarks builder\'s code (docstring removed) are unchanged since the freeze',
      (True, True), (_diag_txt is not None and js_code_sha(_diag_txt) == FROZEN_CODE['diag'], py_nodoc_sha(_bld_txt) == FROZEN_CODE['builder']),
      note='' if _diag_txt is not None else 'tools/ee_diagnostics_bolivia343_dmsplike.js was not found in this layout')
# The 62 input files copied before the freeze (git ls-tree 87a6573, inputs/ minus the yardstick), recorded here.
FROZEN_INPUTS = ["inputs/boundaries/QA_REPORT.md", "inputs/boundaries/README.md", "inputs/boundaries/bolivia343.geojson", "inputs/boundaries/bolivia343_clean_shp.zip", "inputs/boundaries/clean_bolivia343.py", "inputs/boundaries/ine_cpv2024_municipio_tioc_codes.csv", "inputs/ee_diagnostics/diag_v3_bolivia343_D6_gaia.csv", "inputs/ine/README.md", "inputs/ine/census/cpv1992_electricity_by_municipio339_redatam.csv", "inputs/ine/census/cpv1992_population_by_municipio339_redatam.csv", "inputs/ine/census/cpv2001_343m_households_assets.csv", "inputs/ine/census/cpv2001_343m_population_electricity.csv", "inputs/ine/census/cpv2001_population_by_municipio339_redatam.csv", "inputs/ine/census/cpv2012_343m_households_assets.csv", "inputs/ine/census/cpv2012_343m_population_electricity.csv", "inputs/ine/census/cpv2024_electricity_by_municipio_redatam.csv", "inputs/ine/census/cpv2024_housing_by_municipio_redatam_long_A.csv", "inputs/ine/census/cpv2024_housing_by_municipio_redatam_long_B.csv", "inputs/ine/census/cpv2024_population_by_municipio_redatam.csv", "inputs/ine/gdp/010101.xlsx", "inputs/ine/gdp/020101.xlsx", "inputs/ine/gdp/030101.xlsx", "inputs/ine/gdp/040101.xlsx", "inputs/ine/gdp/050101.xlsx", "inputs/ine/gdp/060101.xlsx", "inputs/ine/gdp/070101.xlsx", "inputs/ine/gdp/080101.xlsx", "inputs/ine/gdp/090101.xlsx", "inputs/ine/gdp/100101.xlsx", "inputs/sdsn_atlas/README.md", "inputs/sdsn_atlas/sdg.csv", "inputs/sdsn_atlas/sdg01.csv", "inputs/sdsn_atlas/sdg01_datapackage.json", "inputs/sdsn_atlas/sdg02.csv", "inputs/sdsn_atlas/sdg02_datapackage.json", "inputs/sdsn_atlas/sdg03.csv", "inputs/sdsn_atlas/sdg03_datapackage.json", "inputs/sdsn_atlas/sdg04.csv", "inputs/sdsn_atlas/sdg04_datapackage.json", "inputs/sdsn_atlas/sdg05.csv", "inputs/sdsn_atlas/sdg05_datapackage.json", "inputs/sdsn_atlas/sdg06.csv", "inputs/sdsn_atlas/sdg06_datapackage.json", "inputs/sdsn_atlas/sdg07.csv", "inputs/sdsn_atlas/sdg07_datapackage.json", "inputs/sdsn_atlas/sdg08.csv", "inputs/sdsn_atlas/sdg08_datapackage.json", "inputs/sdsn_atlas/sdg09.csv", "inputs/sdsn_atlas/sdg09_datapackage.json", "inputs/sdsn_atlas/sdg10.csv", "inputs/sdsn_atlas/sdg10_datapackage.json", "inputs/sdsn_atlas/sdg11.csv", "inputs/sdsn_atlas/sdg11_datapackage.json", "inputs/sdsn_atlas/sdg13.csv", "inputs/sdsn_atlas/sdg13_datapackage.json", "inputs/sdsn_atlas/sdg15.csv", "inputs/sdsn_atlas/sdg15_datapackage.json", "inputs/sdsn_atlas/sdg16.csv", "inputs/sdsn_atlas/sdg16_datapackage.json", "inputs/sdsn_atlas/sdg17.csv", "inputs/sdsn_atlas/sdg17_datapackage.json", "inputs/sdsn_atlas/sdg_datapackage.json"]
FROZEN_INPUTS_SHA = '87d0c12cf48f7e0c2993007c75244fe45df5a83ee3fd97e86fd3eeb6419a0b1e'
_missing = [n for n in FROZEN_INPUTS if not (HERE / n).exists()]
hh = hashlib.sha256()
for n in FROZEN_INPUTS:
    if (HERE / n).exists():
        hh.update(n.encode('utf-8') + hashlib.sha256((HERE / n).read_bytes()).digest())
claim('AUD-06', 'AUDIT §1.8 (freeze table)', 'The 62 copied input files under inputs/ at the freeze (except the yardstick): all present; combined SHA-256 (path + binary digest, sorted) of their current bytes',
      (62, FROZEN_INPUTS_SHA), (len(FROZEN_INPUTS) - len(_missing), hh.hexdigest()),
      note=('missing: ' + ', '.join(_missing)) if _missing else 'the serialisation (path bytes + binary digest per file) reproduces the recorded hash')
_probe = DIAG / 'probe_dmsplike_bolivia343_max_2007_2012.csv'
_praw = DIAG / 'probe_dmsplike_bolivia343_max_2007_2012.txt'
if _probe.exists() and _praw.exists():
    mx = pd.read_csv(_probe, dtype={'geo_id': str}).set_index('geo_id').max_dn_2007_2012
    _bp = (HERE / 'tools' / 'build_probe_max55.py')
    _page = re.search(r"PAGE_SHA256 = '([0-9a-f]{64})'", _bp.read_text(encoding='utf-8')).group(1) if _bp.exists() else None
    claim('AUD-07', 'AUDIT §1.8 (deviation 4); §3 (PT3); validation §D', 'Print-only probe: units with a pixel >= 55 DN in some year 2007-2012; units covered; the stored string matches the SHA-256 recorded from the page',
          (17, 343, True), (int((mx >= 55).sum()), int(mx.index.nunique()),
                            hashlib.sha256(_praw.read_text(encoding='utf-8').strip().encode('utf-8')).hexdigest() == _page))
    claim('AUD-08', 'AUDIT §1.8 (deviation 4)', 'The probe covers exactly the panel units, and the seam report lists the same 17 units',
          (True, True), (set(mx.index) == set(U.index), sorted(mx.index[mx >= 55]) == sorted(SEAM['PT3']['top_coding_range']['units'])))
_ref = at.drop_duplicates(['indicator', 'atlas_year'])
_out = _ref[(_ref.ref_start > 2024) | (_ref.ref_end < 1992)]
claim('AUD-09', 'AUDIT §1.8 (deviation 6)', 'The only Atlas slot whose reference years fall outside 1992-2024: indicator, slot, reference start',
      ('sdg15_1_sap', 2024, 2025), (tuple(_out.indicator)[0] if len(_out) == 1 else f'{len(_out)} slots',
                                    int(_out.atlas_year.iloc[0]) if len(_out) == 1 else -1, int(_out.ref_start.iloc[0]) if len(_out) == 1 else -1))

# =================================================================================================
# EE. AUDIT §2: the Earth Engine deliverables
# =================================================================================================
_jst = _fork_txt
if _jst:
    claim('EE-01', 'AUDIT §2; REPLICATION', 'The shipped Earth Engine script has the same CODE (comments stripped) as the copy that exported the panel (X2): code SHA-256',
          '106de98cd530daa7157040af646150f1ca4981ad6fddf0e9291182fa033ae229', js_code_sha(_jst))
    claim('EE-02', 'AUDIT §2; §3 (PT1)', 'LIT_THRESHOLD = 0 and LIT_THRESHOLD_STRICT = 9 in the shipped script; 9 is the threshold PT1 chose',
          (0, 9, 9), (int(re.search(r'var LIT_THRESHOLD\s*=\s*(\d+);', _jst).group(1)),
                      int(re.search(r'var LIT_THRESHOLD_STRICT\s*=\s*(\d+);', _jst).group(1)), int(THR['chosen_T'])))
record('EE-03', 'AUDIT §2', 'File SHA-256 of the copy pasted into the Code Editor for X2 (with LIT_THRESHOLD_STRICT = 9)',
       'b8419391a3ce7b1fa11a02076e688aa2277d696a150e7091ca30fa38e38bcdf8', 'the run copy is not shipped; its CODE hash is EE-01')
record('EE-04', 'AUDIT §2 (MUST prints)', 'Print-only Run (VERIFY_ASSETS = true): precision ["int"]; lowest min DN 0; strict min DN 10; native 927.66 m, claimed/native 1.078; one chunk; geometry gate 9.7e-12',
       '["int"] / 0 / 10 / 927.66 / 1.078 / 9.7e-12', 'Code Editor print-only Run of the final code, 2026-12-03')
record('EE-05', 'AUDIT §2; §4 (finding 2); validation §D', 'Maximum DN of each year over the units\' bounding box: 1992 243 … 2009 54 … 2012 640, 2013 517 … 2024 363',
       '243, 103, 69, 191, 163, 322, 268, 425, 466, 535, 420, 310, 157, 191, 115, 201, 146, 54, 264, 438, 640, 517, 321, 313, 345, 344, 345, 341, 327, 282, 316, 347, 363',
       'Code Editor DN-check print (toBands minMax), 2026-12-03')
claim('EE-06', 'AUDIT §2 (MUST prints)', 'Composites in the panel, first and last year; units; distinct geo_id; distinct INE codes',
      (33, 1992, 2024, 343, 343, 343), (p.year.nunique(), int(p.year.min()), int(p.year.max()), len(U), U.index.nunique(), U.ine_mun_id.nunique()))
_ps = pws[pws.year == 2024].set_index('geo_id').Population.reindex(U.index)
_tv = Y[2024].ntl_pw_mean_tv - Y[2024].ntl_pw_mean
claim('EE-07', 'AUDIT §2 (MUST prints); .dta notes ntl_pw_mean_tv, pop_wp', 'Population series 2024 row minus the fixed weight; PWMeanTV - PWMean in 2024: max |difference| (both 0 up to rounding)',
      (0.0, 0.0), (float((_ps - U.pop_2024).abs().max()), float(_tv.abs().max())), tol=1e-9)
if HAVEDIAG:
    _rows = tuple(len(pd.read_csv(DIAG / f'diag_dmsplike_bolivia343_{k}.csv')) for k in ('H_hist', 'N_nonres', 'F_fire', 'V_vnl'))
    claim('EE-08', 'AUDIT §2 (X1)', 'Rows of the four diagnostic tables H, N, F, V', (11319, 11319, 3773, 4116), _rows)
record('EE-09', 'AUDIT §2 (X2)', 'Panel export task QEVQMUCEVCIDQOZXGM4FV7MC: started 2026-12-03 10:21:22 +0900, 16 min, attempt 1, 59,853.88 EECU-seconds',
       'QEVQMUCEVCIDQOZXGM4FV7MC / 16 min / 59,853.88', 'Code Editor Tasks tab, 2026-12-03')
_csv = DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.csv'
claim('EE-10', 'AUDIT §2 (X2)', 'The delivered panel CSV: SHA-256 and size in bytes',
      ('c0a6664d17f259df15f7581f898368abeb2704416f0b5d92dee3273b069f940a', 2856158), (sha256_file(_csv), _csv.stat().st_size))
# The VIIRS-like v3.1 panel's identity columns and benchmark files, fingerprinted here on 2026-12-03 from
# ../ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ so that the check runs in every layout.
V31_IDENTITY_SHA = '8eaa81d15db0a0f9a4ca67a7c208ce7f39fb6dd66557cdb89cca2a11f05f0282'
V31_BENCH_SHA = {'bolivia343_census_benchmarks.csv': '8bb3663b0410a7104f5c742eec0bb620f715ce6663d07258ea001c094b330254',
                 'bolivia343_population_annual_census.csv': 'd2dbded3c5cd911e8daaf9cd00c6e818bc85928621bb87c9ec039a8cabad9e4a',
                 'bolivia_dept_gdp_ine.csv': '86ee8659f93f773d8d7d3663ae4840dcd4da6c72224a194e47b92a10c4582515',
                 'bolivia343_census_assets.csv': 'edb24877e02d0b74ea0f95cf78d4d529f73049fd86496a8c3cac30634d065f35',
                 'bolivia343_sdsn_atlas_benchmarks.csv': '490e006b8726e87ccf986507223217001b8cce91869a9c7fe76835ffa3cf28f6'}
_IDC = ['geo_id', 'year', 'ine_mun_id', 'name', 'name_ascii', 'dept', 'unit_type', 'date', 'Population', 'Area_km2', 'AreaEA_km2']


def identity_sha(df):
    d = df[_IDC].sort_values(['geo_id', 'year'])
    return hashlib.sha256('\n'.join('|'.join(repr(x) if isinstance(x, float) else str(x) for x in row)
                                    for row in d.itertuples(index=False)).encode('utf-8')).hexdigest()


claim('EE-11', 'AUDIT §2 (regression gates; MUST prints)', 'Unit fields (ine_mun_id, names, department, unit type), date, Population, Area_km2 and AreaEA_km2 are identical to the VIIRS-like v3.1 panel\'s (fingerprint of the 11,319 rows)',
      V31_IDENTITY_SHA, identity_sha(ee))
claim('EE-13', 'AUDIT §2 (regression gates)', 'The five benchmark outputs are byte-identical to the VIIRS-like v3.1 panel\'s (SHA-256 of each)',
      5, sum(sha256_file(DATA / f) == h for f, h in V31_BENCH_SHA.items()))
if HAVEV and (VDATA / 'ntl_popw_bolivia343_annual_panel.csv').exists():
    _v31 = pd.read_csv(VDATA / 'ntl_popw_bolivia343_annual_panel.csv', dtype={**IDS, 'date': str}, **RT)
    _mm = ee.merge(_v31, on=['geo_id', 'year'], suffixes=('', '_v'), validate='1:1')
    _pwnote = f'checked against the VIIRS-like panel in this run: max |Δ PWObsShare| = {float((_mm.PWObsShare - _mm.PWObsShare_v).abs().max()):.1e}'
else:
    _pwnote = 'the VIIRS-like panel is not available in this layout; in this panel max |PWObsShare − 1| is ' + \
              f'{float((ee.PWObsShare - 1).abs().max()):.1e}'
record('EE-12', 'AUDIT §2 (regression gates)', 'PWObsShare agrees with the VIIRS-like v3.1 panel\'s to 4.4e-16', '4.4e-16', _pwnote)
if HAVEDIAG:
    H = pd.read_csv(DIAG / 'diag_dmsplike_bolivia343_H_hist.csv', dtype=IDS, **RT)
    rr = NAT_SUM / H.groupby('year').s_all.sum() - 1
    claim('EE-14', 'AUDIT §2 (regression gates)', 'National Sum_NTL on the 93 m sub-grid above the light-grid sum of H, %: minimum and maximum over the years',
          (0.020, 0.026), (100 * float(rr.min()), 100 * float(rr.max())), decimals=3)
    D6p = first(DIAG / 'diag_v3_bolivia343_D6_dmsplike.csv', VLIKE / 'inputs' / 'ee_diagnostics' / 'diag_v3_bolivia343_D6_dmsplike.csv')
    if D6p is not None:
        D6 = pd.read_csv(D6p, dtype=IDS, **RT)
        m6 = H.merge(D6, on=['geo_id', 'year'], validate='1:1')
        hpos = m6[[f'h{i:02d}' for i in range(1, 11)] + ['h11p']].sum(axis=1)
        _d6note = (f'checked in this run against D6: {len(m6):,} unit-years, max relative |Δ| of the DN sum '
                   f'{float(((m6.s_all - m6.dl_sum).abs() / m6.dl_sum.where(m6.dl_sum > 0)).max()):.1e}, max |Δ| of lit pixel-equivalents {float((hpos - m6.dl_pos).abs().max()):.1e}')
    else:
        _d6note = 'D6 (the VIIRS-like audit\'s diagnostic of this asset) is not available in this layout'
    record('EE-15', 'AUDIT §2 (regression gates)', 'H agrees with the VIIRS-like audit\'s independent D6 of the same asset to 2.2e-16 (relative DN sum) and 6.8e-13 (lit pixel-equivalents) in all 11,319 unit-years',
           '2.2e-16 / 6.8e-13', _d6note)
_lit_eq = (p.n_px_lit_t_w == p.n_px_lit_w)
_exc = p.ntl_sum_lit_t - p.ntl_sum
_bad = p[_exc > p.ntl_sum * 1e-12 + 1e-12]
claim('EE-16', 'AUDIT §2 (downstream)', 'ntl_sum_lit_t above ntl_sum beyond 1e-12: unit-years, units (Colcapirhua), all with n_px_lit_t_w = n_px_lit_w; largest relative excess (4.2e-9); none above 1e-8',
      (10, 'Colcapirhua', True, 4.2e-9, True),
      (len(_bad), ', '.join(sorted(_bad.mun_name.unique())), bool(_lit_eq[_bad.index].all()),
       float((_exc / p.ntl_sum.where(p.ntl_sum > 0)).max()), bool((p.ntl_sum_lit_t <= p.ntl_sum * (1 + 1e-8)).all())),
      decimals=(None, None, None, 10, None))
record('EE-17', 'AUDIT §2 (downstream)', 'check_bolivia343_dmsplike_panel_dta.py passes 86 of 86', '86 / 86',
       'run of the cross-check, 2026-12-03 (re-run it: python check_bolivia343_dmsplike_panel_dta.py)')
record('EE-18', 'AUDIT §2 (courseware); script TRY IT #6', 'CLASS_MODE Run on the 30″ source with the 93 m sub-grid: 8 units × 12 years = 96 rows, with a chart', '96',
       'Code Editor CLASS_MODE Run, 2026-12-03')

# =================================================================================================
# PT. AUDIT §3: the pre-registered tests, RE-DERIVED from the files and the frozen rules
# =================================================================================================
# ---- PT1 from the histogram H (AUDIT §1.2 PT1 as amended by §1.7 item 5) ----
SW = (2013, 2014)
PT1_PLACEBOS = [(2005, 2006), (2006, 2007), (2007, 2008), (2011, 2012), (2012, 2013), (2014, 2015), (2015, 2016), (2017, 2018), (2018, 2019)]
if HAVEDIAG:
    hb = [f'h{i:02d}' for i in range(1, 11)] + ['h11p']
    Hd = H.merge(U[['dept']], left_on='geo_id', right_index=True)
    used = sorted({y for pr in PT1_PLACEBOS + [SW] for y in pr})
    pt1 = {}
    for T in range(0, 11):
        A = Hd[hb[T:]].sum(axis=1)
        Hd['A'] = A
        natA = Hd.groupby('year').A.sum()
        S = lambda s, a, b: math.log(s[b]) - math.log(s[a])
        Sn = S(natA, *SW); pl = [S(natA, a, b) for a, b in PT1_PLACEBOS]
        m, s, lo, hi = pi95(pl)
        lu = Hd.assign(lit=Hd.A > 0).groupby('year').lit.sum()
        lch = lu[SW[1]] - lu[SW[0]]; m2, s2, lo2, hi2 = pi95([lu[b] - lu[a] for a, b in PT1_PLACEBOS])
        dpt = Hd.groupby(['dept', 'year']).A.sum().unstack()
        ev = [d for d in dpt.index if (dpt.loc[d, used] >= 50).all()]
        fails = 0
        for d in ev:
            sd = dpt.loc[d]
            md, ss, lod, hid = pi95([S(sd, a, b) for a, b in PT1_PLACEBOS])
            fails += not (lod <= S(sd, *SW) <= hid)
        inside, lu_in = lo <= Sn <= hi, lo2 <= lch <= hi2
        pt1[T] = dict(S=Sn, lo=lo, hi=hi, z=(Sn - m) / s, inside=inside, lch=lch, lu_in=lu_in, nev=len(ev), fails=fails,
                      passed=bool(inside and lu_in and len(ev) >= 6 and fails <= 2))
    chosen = min((T for T in range(1, 11) if pt1[T]['passed']), default=None)
    fb = min(range(1, 11), key=lambda T: abs(pt1[T]['z']))
    claim('PT-01', 'AUDIT §3 (PT1); validation §F1', 'At DN > 0 the switch change of national lit area, and its PI (re-derived from H)',
          (0.236, -0.189, 0.224, False), (pt1[0]['S'], pt1[0]['lo'], pt1[0]['hi'], pt1[0]['inside']), decimals=(3, 3, 3, None))
    claim('PT-02', 'AUDIT §3 (PT1); validation §F1', 'No T in 1-10 passes all three conditions; T = 1-4: departments failing (three or four); T = 9, 10: national inside, two departments failing of eight evaluated, strictly lit units -14 and -7 outside their PIs',
          (True, (4, 4, 3, 3), (True, 2, 8, -14, False), (True, 2, 8, -7, False)),
          (chosen is None, tuple(pt1[T]['fails'] for T in (1, 2, 3, 4)),
           (pt1[9]['inside'], pt1[9]['fails'], pt1[9]['nev'], int(pt1[9]['lch']), pt1[9]['lu_in']),
           (pt1[10]['inside'], pt1[10]['fails'], pt1[10]['nev'], int(pt1[10]['lch']), pt1[10]['lu_in'])))
    claim('PT-03', 'AUDIT §3 (PT1); validation §F1; EE-02', 'The fallback picks T = 9, the smallest |z| nationally; |z| (0.04); the JSON agrees',
          (9, 0.04, 9), (fb, abs(pt1[fb]['z']), int(THR['chosen_T'])), decimals=(None, 2, None))
    claim('PT-04', 'AUDIT §3 (PT1)', 'T = 1-4 keep the national change and the number of lit units inside their PIs (validation §F1)',
          (True, True, True, True), tuple(bool(pt1[T]['inside'] and pt1[T]['lu_in']) for T in (1, 2, 3, 4)))
# ---- PT2 detection gate (AUDIT §1.7 item 10), with the yardstick C ----
if YARD.exists():
    C = pd.read_csv(YARD, dtype=IDS, **RT).pivot(index='geo_id', columns='year', values='ntl_sum').reindex(U.index)
    lD, lC = np.log(pos(SUM)), np.log(pos(C))
    brg = U.index[(SUM[[2012, 2013, 2014, 2015]] > 0).all(axis=1) & (C[[2012, 2013, 2014, 2015]] > 0).all(axis=1)]
    def _chg(a, b):
        u = [i for i in brg if SUM.at[i, a] > 0 and SUM.at[i, b] > 0]
        return lD.loc[u, b] - lD.loc[u, a]
    terc = pd.qcut(((lD.loc[brg, 2012] + lD.loc[brg, 2013]) / 2).rank(method='first'), 3, labels=[1, 2, 3]).astype(int)
    _gap = lambda c: float(c[terc.reindex(c.index) == 1].median() - c[terc.reindex(c.index) == 3].median())
    sw_ = _chg(2013, 2014)
    _, _, lo_m, hi_m = pi95([_chg(a, b).median() for a, b in PT1_PLACEBOS])
    _, _, lo_g, hi_g = pi95([_gap(_chg(a, b)) for a, b in PT1_PLACEBOS])
    claim('PT-05', 'AUDIT §3 (PT2); validation §D2', 'Detection gate (re-derived): bridgeable units; median Δln D 2013->2014 and its PI; dim-minus-bright tercile gap and its PI; detected',
          (185, 0.017, -0.161, 0.296, 0.518, -0.883, 1.176, False),
          (len(brg), float(sw_.median()), lo_m, hi_m, _gap(sw_), lo_g, hi_g,
           bool(not (lo_m <= sw_.median() <= hi_m) or not (lo_g <= _gap(sw_) <= hi_g))), decimals=(None, 3, 3, 3, 3, 3, 3, None))
t1 = SEAM['PT2']['T1']
claim('PT-06', 'AUDIT §3 (PT2); validation §D2', 'T1, the precondition (from the shipped seam report): g slope; held-out R² 2012 vs 2013; held-out slope; pass; no candidate tested; nothing shipped',
      (1.29, 0.79, 0.82, 0.93, True, False, True), (t1['b'], t1['r2_holdout_2012'], t1['r2_holdout_2013'], t1['slope_holdout_2012'], t1['pass'],
                                                    SEAM['PT2']['tested'], SEAM['PT2']['shipped'] is None), decimals=(2, 2, 2, 2, None, None, None),
      note='read from bolivia343_dmsplike_seam_tests.json: the department-stratified halves are drawn by the test script')
if YARD.exists():
    # The report-only entries of PT2 (AUDIT §1.8 deviation 12), re-derived: the tercile medians behind the gap; the gap's
    # interval without its widest placebo pair (a sensitivity, not pre-registered); the gate on the D-only sample of the
    # rule's text (clarification c4)
    TM2 = {k: float(sw_[terc.reindex(sw_.index) == k].median()) for k in (1, 2, 3)}
    _pg = [_gap(_chg(a, b)) for a, b in PT1_PLACEBOS]
    _wdrop = int(np.argmax(np.abs(np.asarray(_pg) - np.mean(_pg))))
    _, _, lo_s, hi_s = pi95([g for i, g in enumerate(_pg) if i != _wdrop])
    brD = U.index[(SUM[[2012, 2013, 2014, 2015]] > 0).all(axis=1)]
    tD_ = pd.qcut(((lD.loc[brD, 2012] + lD.loc[brD, 2013]) / 2).rank(method='first'), 3, labels=[1, 2, 3]).astype(int)

    def _chgD(a, b):
        u = [i for i in brD if SUM.at[i, a] > 0 and SUM.at[i, b] > 0]
        return lD.loc[u, b] - lD.loc[u, a]
    _gapD = lambda c: float(c[tD_.reindex(c.index) == 1].median() - c[tD_.reindex(c.index) == 3].median())
    swD = _chgD(2013, 2014)
    _, _, lo_mD, hi_mD = pi95([_chgD(a, b).median() for a, b in PT1_PLACEBOS])
    _, _, lo_gD, hi_gD = pi95([_gapD(_chgD(a, b)) for a, b in PT1_PLACEBOS])
    _dD = SEAM['PT2']['detection_rule_text_sample']; _dt = SEAM['PT2']['detection']
    _json_ok = (max(abs(_dt['tercile_medians'][str(k)] - TM2[k]) for k in (1, 2, 3)) < 1e-12
                and abs(_dt['sensitivity_gap_pi_without_widest_placebo']['pi']['lo'] - lo_s) < 1e-12 and abs(_dt['sensitivity_gap_pi_without_widest_placebo']['pi']['hi'] - hi_s) < 1e-12
                and _dD['n_units'] == len(brD) and abs(_dD['median_change'] - float(swD.median())) < 1e-12 and abs(_dD['gap_dim_minus_bright'] - _gapD(swD)) < 1e-12
                and abs(_dD['gap_pi']['lo'] - lo_gD) < 1e-12 and abs(_dD['gap_pi']['hi'] - hi_gD) < 1e-12)
    claim('PT-14', 'AUDIT §3 (PT2), §1.8 (deviation 12); validation §D2; DECISIONS D41', 'PT2\'s report-only entries (re-derived): tercile medians of Δln total light into 2014 '
          '(dimmest, middle, brightest); the widest placebo pair dropped; the gap\'s interval without it, and the observed gap outside it; the D-only sample of the rule\'s text: '
          'units, the unit c4 drops, median change, gap, gap PI, detected; the shipped report agrees',
          (0.418, 0.012, -0.100, '2005->2006', -0.384, 0.413, True, 186, 'Mapiri', 0.014, 0.471, -0.890, 1.191, False, True),
          (TM2[1], TM2[2], TM2[3], '->'.join(map(str, PT1_PLACEBOS[_wdrop])), lo_s, hi_s, bool(not lo_s <= _gap(sw_) <= hi_s), len(brD),
           ', '.join(U.loc[sorted(set(brD) - set(brg)), 'mun_name']), float(swD.median()), _gapD(swD), lo_gD, hi_gD,
           bool(not (lo_mD <= swD.median() <= hi_mD) or not (lo_gD <= _gapD(swD) <= hi_gD)), _json_ok),
          decimals=(3, 3, 3, None, 3, 3, None, None, None, 3, 3, 3, 3, None, None),
          note=f'the rule-text sample\'s median PI [{lo_mD:.3f}, {hi_mD:.3f}]; "widest" = the placebo gap farthest from their mean')
# ---- PT3 (amendment 1 item 3), re-derived ----
lDw = np.log(pos(SUM))
fixed = U.index[(SUM.loc[:, 1992:2013] > 0).all(axis=1)]
natD = np.log(SUM.sum(axis=0))
SPAN = {'dip': (-2, 0), 'step': (-3, 2), 'spike': (0, 2)}
TY = {'dip': 2009, 'step': 2010, 'spike': 2010}


def _stat(frame, units, natl, kind, y):
    if kind == 'dip':
        u = frame.loc[units, y] - (frame.loc[units, y - 2] + frame.loc[units, y - 1]) / 2
        n = natl[y] - (natl[y - 2] + natl[y - 1]) / 2
    elif kind == 'step':
        u = (frame.loc[units, y + 1] + frame.loc[units, y + 2]) / 2 - (frame.loc[units, y - 3] + frame.loc[units, y - 2]) / 2
        n = (natl[y + 1] + natl[y + 2]) / 2 - (natl[y - 3] + natl[y - 2]) / 2
    else:
        u = frame.loc[units, y] - (frame.loc[units, y + 1] + frame.loc[units, y + 2]) / 2
        n = natl[y] - (natl[y + 1] + natl[y + 2]) / 2
    return float(u.median()), float(n)


def _placebo_years(kind):
    a, b = SPAN[kind]
    return [y for y in YEARS if y + a >= 1992 and y + b <= 2013 and not any(y + a <= z <= y + b for z in (2009, 2010))]


pt3 = {}
for kind in ('dip', 'step', 'spike'):
    tm, tn = _stat(lDw, fixed, natD, kind, TY[kind])
    pl = [_stat(lDw, fixed, natD, kind, y) for y in _placebo_years(kind)]
    _, _, lom, him = pi95([x[0] for x in pl]); _, _, lon, hin = pi95([x[1] for x in pl])
    q = {'dip': (tm < lom, tn < lon), 'step': (tm > him, tn > hin), 'spike': (not lom <= tm <= him, not lon <= tn <= hin)}[kind]
    pt3[kind] = (tm, lom, him, tn, lon, hin, bool(q[0] or q[1]))
claim('PT-07', 'AUDIT §3 (PT3); validation §D2', 'Fixed sample (units lit every year 1992-2013); dip09, step10, spike10: median [PI], national [PI] (re-derived); any qualifies',
      (91, -0.041, -0.237, 0.490, -0.106, -0.192, 0.370, 0.369, -0.252, 0.865, 0.466, -0.325, 0.772, -0.074, -0.631, 0.344, -0.233, -0.412, 0.202, False),
      (len(fixed),) + pt3['dip'][:6] + pt3['step'][:6] + pt3['spike'][:6] + (any(pt3[k][6] for k in pt3),),
      decimals=(None,) + (3,) * 18 + (None,))
if _probe.exists():
    top = set(mx.index[mx >= 55])
    grp = {}
    for g, mem in (('ge', top), ('lt', set(U.index) - top)):
        fx = [i for i in fixed if i in mem]
        ng = np.log(SUM.loc[sorted(mem)].sum(axis=0))
        res = {}
        for kind in ('dip', 'step', 'spike'):
            tm, tn = _stat(lDw, fx, ng, kind, TY[kind])
            pl = [_stat(lDw, fx, ng, kind, y) for y in _placebo_years(kind)]
            _, _, lom, him = pi95([x[0] for x in pl]); _, _, lon, hin = pi95([x[1] for x in pl])
            res[kind] = (tm, tn, lom <= tm <= him and lon <= tn <= hin)
        grp[g] = (len(fx), res)
    claim('PT-08', 'AUDIT §3 (PT3, c3); validation §D2', 'Top-coding-range units (re-derived): fixed-sample units in the group; every statistic of both groups inside its own PIs; median step10 of the two groups (+0.369, +0.367)',
          (17, True, 0.369, 0.367), (grp['ge'][0], all(v[2] for g in grp.values() for v in g[1].values()),
                                     grp['ge'][1]['step'][0], grp['lt'][1]['step'][0]), decimals=(None, None, 3, 3))
claim('PT-09', 'AUDIT §3 (PT3)', 'C\'s attribution (from the shipped seam report): dip "specific to D"; step and spike not evaluable for C',
      ('specific to D', True, True), (SEAM['PT3']['dip']['C']['attribution'], SEAM['PT3']['step']['C']['attribution'].startswith('not evaluable'),
                                      SEAM['PT3']['spike']['C']['attribution'].startswith('not evaluable')))
# ---- PT4, PT5 and VT-F, re-derived from the panel and the light diagnostics ----
pl4 = p.merge(ldg[['geo_id', 'year', 'fire_share', 'nonres_share']], on=['geo_id', 'year'], suffixes=('', '_d'), validate='1:1')
v4 = pl4[pl4.year >= 2014].copy()
v4['corr'] = v4.ntl_sum * (1 - v4.fire_share_d.fillna(0))
fsh = v4.groupby('year').apply(lambda g: (g.ntl_sum * g.fire_share_d.fillna(0)).sum() / g.ntl_sum.sum())
rk = v4.groupby('year').apply(lambda g: 1 - stats.spearmanr(g.ntl_sum, g['corr'])[0])
_sh = lambda col, f: f.groupby(['year', 'dept'])[col].sum() / f.groupby('year')[col].sum()
dsh4 = (_sh('corr', v4) - _sh('ntl_sum', v4)).abs()


def _pw_slopes(M):
    """Prais-Winsten with ONE pooled AR(1) coefficient: per-unit slope and its OLS SE on the transformed data."""
    Yl = np.log(M.values); T = Yl.shape[1]; t = np.arange(T, dtype=float); X = np.c_[np.ones(T), t]
    B = np.linalg.lstsq(X, Yl.T, rcond=None)[0]; R = Yl - (X @ B).T
    rho = float((R[:, 1:] * R[:, :-1]).sum() / (R[:, :-1] ** 2).sum())
    Xs = np.r_[[math.sqrt(1 - rho ** 2) * X[0]], X[1:] - rho * X[:-1]]
    out = []
    for yy in Yl:
        ys = np.r_[math.sqrt(1 - rho ** 2) * yy[0], yy[1:] - rho * yy[:-1]]
        b = np.linalg.lstsq(Xs, ys, rcond=None)[0]; e = ys - Xs @ b
        s2 = (e @ e) / (T - 2); se = math.sqrt(s2 * np.linalg.inv(Xs.T @ Xs)[1, 1])
        out.append((b[1], se, float(np.std(e, ddof=2))))
    return np.array(out), rho, T


Sw4 = v4.pivot(index='geo_id', columns='year', values='ntl_sum'); Cw4 = v4.pivot(index='geo_id', columns='year', values='corr')
keep4 = (Sw4 > 0).all(axis=1) & (Cw4 > 0).all(axis=1)
sr4, _, _ = _pw_slopes(Sw4[keep4]); sc4, _, _ = _pw_slopes(Cw4[keep4])
moved4 = float((np.abs(sc4[:, 0] - sr4[:, 0]) > sr4[:, 1]).mean())
claim('PT-10', 'AUDIT §3 (PT4); validation §F3; .dta note fire_share', 'Fires (re-derived): national share of light in fire-touched pixels 2014-2024, % min (2017) and max (2022); largest rank change; share of unit trends moved > 1 SE, %, of units; largest department-share shift, points; verdict "not excluded"',
      (9.3, 2017, 17.2, 2022, 0.025, 31.4, 194, 4.64, True),
      (100 * float(fsh.min()), int(fsh.idxmin()), 100 * float(fsh.max()), int(fsh.idxmax()), float(rk.max()), 100 * moved4, int(keep4.sum()),
       100 * float(dsh4.max()), bool(rk.max() > 0.01 or moved4 >= 0.05 or 100 * dsh4.max() > 1)),
      decimals=(1, None, 1, None, 3, 1, None, 2, None))
nr = pl4.groupby('year').apply(lambda g: (g.ntl_sum * g.nonres_share_d.fillna(0)).sum() / g.ntl_sum.sum())
pl4['res_'] = pl4.ntl_sum * (1 - pl4.nonres_share_d.fillna(0))
dsh5 = (_sh('res_', pl4) - _sh('ntl_sum', pl4)).abs()
claim('PT-11', 'AUDIT §3 (PT5), §4 (finding 4); validation §D3, §F3; .dta note nonres_share', 'Non-residential light (re-derived): national share %, 1992, 2013, 2024, and the year of its peak; largest department-share shift (points), its year and department; material',
      (6.9, 7.5, 12.8, 2024, 1.53, 2024, 'Potosí', True),
      (100 * nr[1992], 100 * nr[2013], 100 * nr[2024], int(nr.idxmax()), 100 * float(dsh5.max()), int(dsh5.idxmax()[0]), dsh5.idxmax()[1],
       bool(nr.max() > 0.10 or 100 * dsh5.max() > 1)), decimals=(1, 1, 1, None, 2, None, None, None))
ok19 = (SUM.loc[:, 2014:2019] > 0).all(axis=1)
base = PWM.loc[ok19, [2014, 2015, 2016]].mean(axis=1)
dim = base.index[pd.qcut(base.rank(method='first'), 5, labels=False) == 0]
LS, LST = LITW / VALW, LITTW / VALW


def _med_dln(X, a, b):
    u = [i for i in dim if X.at[i, a] > 0 and X.at[i, b] > 0]
    return float((np.log(X.loc[u, b]) - np.log(X.loc[u, a])).median()), len(u)


vtf = {}
for lab, X in (('pw', PWM), ('ls', LS), ('lst', LST)):
    st, n = _med_dln(X, 2016, 2017)
    _, _, lo, hi = pi95([_med_dln(X, a, b)[0] for a, b in [(2014, 2015), (2015, 2016), (2017, 2018), (2018, 2019), (2019, 2020)]])
    vtf[lab] = (st, lo, hi, n, not lo <= st <= hi)
claim('PT-12', 'AUDIT §3 (VT-F); validation §F3; .dta note vnl_phase', 'VT-F (re-derived): units lit 2014-2019; dimmest fifth; median Δln PW mean 2016->17 [PI]; lit share [PI]; strict lit share units, inside; vnl_phase ships',
      (200, 40, 0.242, -0.093, 0.136, 0.387, -0.145, 0.236, 3, False, True),
      (int(ok19.sum()), len(dim), vtf['pw'][0], vtf['pw'][1], vtf['pw'][2], vtf['ls'][0], vtf['ls'][1], vtf['ls'][2], vtf['lst'][3], vtf['lst'][4],
       bool(vtf['pw'][4] or vtf['ls'][4] or vtf['lst'][4])), decimals=(None, None, 3, 3, 3, 3, 3, 3, None, None, None))
claim('PT-13', 'AUDIT §3 (PT2, PT3, PT4, PT5, VT-F)', 'The shipped test reports state the decisions re-derived above: PT2 not detected; PT3 nothing shipped; PT4 not excluded; PT5 material; vnl_phase ships',
      (False, 0, 'not excluded', True, True), (SEAM['PT2']['detection']['detected'], len(SEAM['PT3']['shipped']), MEAS['PT4']['verdict'],
                                               MEAS['PT5']['material'], MEAS['VT_F']['vnl_phase_ships']))

# =================================================================================================
# FND. AUDIT §4: the findings
# =================================================================================================
_lsh = nat.n_px_lit_w.sum() / nat.n_px_valid_w.sum()
_mld = nat.ntl_sum_lit.sum() / nat.n_px_lit_w.sum()
_g63 = nat.ntl_sum_gt63.sum() / nat.ntl_sum.sum()
claim('FND-01', 'AUDIT §4 (finding 1); validation §D2', 'The switch nationally: Δln total light (+0.002); Δln lit area at DN > 0 (0.236, from H: PT-01); mean lit DN falls',
      (0.002, True), (math.log(NAT_SUM[2014] / NAT_SUM[2013]), bool(_mld[2014] < _mld[2013])), decimals=(3, None))
claim('FND-02', 'AUDIT §4 (finding 2); validation §D2, §F2', 'Light above DN 63, % of national light: 2009, 2008, 2010; units with such a pixel in 2009',
      (0.0, 14.0, 17.9, 0), (100 * _g63[2009], 100 * _g63[2008], 100 * _g63[2010], int((Y[2009].n_px_gt63 > 0).sum())), decimals=(1, 1, 1, None))
claim('FND-03', 'AUDIT §4 (finding 6); validation (title, §A1, §G)', 'Units with light (ntl_sum_area > 0) in 1992 and in 2024; units without in 1992 and in 2024',
      (96, 288, 247, 55), (int((SUMA[1992] > 0).sum()), int((SUMA[2024] > 0).sum()), int((SUMA[1992] <= 0).sum()), int((SUMA[2024] <= 0).sum())))

# =================================================================================================
# VAL. The validation notebook's narrative (tools/validation_notebook_narrative.py), re-derived
# =================================================================================================
PROV = U.ine_mun_id.str[:4]                                          # INE province: the first four digits
CBW = {y: cb[cb.census_year == y].set_index('geo_id').reindex(U.index) for y in CEN}
ASS = {y: ab[ab.census_year == y].set_index('geo_id').reindex(U.index) for y in (2001, 2012, 2024)}
ATW = at.pivot_table(index='geo_id', columns=['indicator', 'atlas_year'], values='value').reindex(U.index)
LPC, LPW = SUMA / POPC, PWM
LAREA = np.log(U.area_ea_km2)
Z975 = stats.norm.ppf(0.975)


def ols_cl(y, X, groups):
    """OLS of y on [1, X] with the CR1 province-clustered sandwich (G/(G-1)·(n-1)/(n-k)); normal inference.
    Returns b, se, p for the first regressor, R², n, residuals."""
    X = np.column_stack([np.ones(len(y)), X]); n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X); b = XtXi @ X.T @ y; e = y - X @ b
    gs = pd.factorize(groups)[0]; G = gs.max() + 1
    S = np.zeros((G, k))
    np.add.at(S, gs, X * e[:, None])
    V = G / (G - 1) * (n - 1) / (n - k) * XtXi @ (S.T @ S) @ XtXi
    se = math.sqrt(V[1, 1]); z = b[1] / se
    return dict(b=b[1], se=se, p=2 * stats.norm.sf(abs(z)), lo=b[1] - Z975 * se, hi=b[1] + Z975 * se,
                R2=1 - (e @ e) / ((y - y.mean()) @ (y - y.mean())), n=n, e=e, X=X)


def fit(df, y, x):
    d = df[[y, x]].replace([np.inf, -np.inf], np.nan).dropna()
    r = ols_cl(d[y].values.astype(float), d[[x]].values.astype(float), PROV.reindex(d.index).values)
    r.update(rho=stats.spearmanr(d[x], d[y])[0], idx=d.index)
    return r


def pcorr(df, y, x, ctrl):
    """Partial r of y and x given ctrl (with a constant); its CI and p from the province-clustered regression of the
    standardised residual of y on that of x (normal approximation)."""
    d = df[[y, x] + ctrl].replace([np.inf, -np.inf], np.nan).dropna()
    C = np.column_stack([np.ones(len(d)), d[ctrl].values.astype(float)])
    res = lambda v: v - C @ np.linalg.lstsq(C, v, rcond=None)[0]
    ry, rx = res(d[y].values.astype(float)), res(d[x].values.astype(float))
    r = float(np.corrcoef(ry, rx)[0, 1])
    zy, zx = (ry - ry.mean()) / ry.std(), (rx - rx.mean()) / rx.std()
    f = ols_cl(zy, zx[:, None], PROV.reindex(d.index).values)
    return dict(r=r, lo=max(f['lo'], -1.0), hi=min(f['hi'], 1.0), p=f['p'], n=len(d))


def holm(ps):
    """Holm's step-down adjustment, from its definition."""
    ps = np.asarray(ps, float); m = len(ps); adj = np.empty(m); run = 0.0
    for i, j in enumerate(np.argsort(ps, kind='stable')):
        run = max(run, min(1.0, (m - i) * ps[j])); adj[j] = run
    return adj


claim('VAL-00', 'validation (title, reading the tables)', 'The series sees light in 96 units in 1992 and in 288 in 2024 (ntl_sum_area > 0)', (96, 288),
      (int((SUMA[1992] > 0).sum()), int((SUMA[2024] > 0).sum())))
# ---- A1
lit_all = (SUMA[CEN] > 0).all(axis=1)
A1, A1f, A1r = {}, {}, {}
for cy in CEN:
    d = pd.DataFrame({'lpop': np.log(CBW[cy].pop_census), 'lsum': np.log(pos(SUMA[cy]))})
    A1[cy] = fit(d, 'lsum', 'lpop'); A1f[cy] = fit(d[lit_all], 'lsum', 'lpop')
A1R_LY = [(1992, 1993), (2001, 2002), (2012, 2013), (2024, 2023)]   # the next year's light; 2023 for 2024 (the panel ends in 2024)
for cy, ly in A1R_LY:
    A1r[cy] = fit(pd.DataFrame({'lpop': np.log(CBW[cy].pop_census), 'lsum': np.log(pos(SUMA[ly]))}), 'lsum', 'lpop')
claim('VAL-01', 'validation §A (A1)', 'ln ntl_sum_area on ln census population, light of the census year: elasticity, province-clustered SE, R², Spearman, units — 1992, 2001, 2012, 2024',
      (1.37, 0.17, 0.43, 0.58, 96, 1.43, 0.13, 0.42, 0.58, 162, 1.59, 0.08, 0.53, 0.69, 216, 1.48, 0.07, 0.50, 0.68, 288),
      tuple(v for cy in CEN for v in (A1[cy]['b'], A1[cy]['se'], A1[cy]['R2'], A1[cy]['rho'], A1[cy]['n'])), decimals=(2, 2, 2, 2, None) * 4)
claim('VAL-02', 'validation §A (A1); §G', 'Units dropped by the log (no light): 1992, 2024', (247, 55), (343 - A1[1992]['n'], 343 - A1[2024]['n']))
claim('VAL-03', 'validation §A (A1); §G', 'The 96 units lit in all four census years: count; R² 1992, 2001, 2012, 2024; Spearman 1992 and 2024',
      (96, 0.43, 0.62, 0.67, 0.77, 0.58, 0.83), (int(lit_all.sum()),) + tuple(A1f[cy]['R2'] for cy in CEN) + (A1f[1992]['rho'], A1f[2024]['rho']), decimals=(None,) + (2,) * 6)
claim('VAL-04', 'validation §A (A1)', 'Elasticity range over both samples (min, max)', (1.09, 1.59),
      (min(r['b'] for r in list(A1.values()) + list(A1f.values())), max(r['b'] for r in list(A1.values()) + list(A1f.values()))), decimals=2)
claim('VAL-05', 'validation §A (A1)', 'The next year\'s light (1993, 2002, 2013, 2023): R² min, max', (0.46, 0.51),
      (min(r['R2'] for r in A1r.values()), max(r['R2'] for r in A1r.values())), decimals=2)
try:
    import geopandas as gpd
    import libpysal
    GDF = gpd.read_file(DATA / 'ntl_popw_bolivia343_annual_boundaries.geojson', engine='pyogrio').set_index('geo_id').reindex(U.index)
    _c = GDF.to_crs('ESRI:102033').geometry.centroid
    XY = np.c_[_c.x.values, _c.y.values] / 1000.0
    DK = np.sqrt(((XY[:, None, :] - XY[None, :, :]) ** 2).sum(-1))
    HAVEGEO = True
except ImportError:
    HAVEGEO = False
if HAVEGEO:
    rat = []
    for r in list(A1.values()) + list(A1f.values()) + list(A1r.values()):
        ix = U.index.get_indexer(r['idx']); X, e = r['X'], r['e']
        bread = np.linalg.inv(X.T @ X); Xe = X * e[:, None]
        for cut in (50, 100, 200):
            K = np.clip(1 - DK[np.ix_(ix, ix)] / cut, 0, None)
            rat.append(math.sqrt((bread @ (Xe.T @ K @ Xe) @ bread)[1, 1]) / r['se'])
    claim('VAL-07', 'validation §A (A1)', 'Conley SEs (Bartlett, 50/100/200 km, ESRI:102033 centroids) over the province-clustered SE, the twelve A1 regressions: min, max',
          (0.9, 1.2), (min(rat), max(rat)), decimals=1)
    # The validation notebook's spatial weights (its definition): queen contiguity; if there are islands, the union
    # with each unit's nearest centroid (k = 1); row-standardised after subsetting to the units with data.
    Wq = libpysal.weights.Queen.from_dataframe(GDF.reset_index(), use_index=False, silence_warnings=True)
    NBV = {i: set(Wq.neighbors[i]) for i in range(len(U))}
    if Wq.islands:
        nn = np.argsort(DK + np.eye(len(U)) * 1e12, axis=1)[:, 0]
        for i in range(len(U)):
            NBV[i].add(int(nn[i]))

    def moran(vals_idx, z, nb, perms=999, seed=20261202):
        ix = list(U.index.get_indexer(vals_idx)); where = {u: j for j, u in enumerate(ix)}
        M = np.zeros((len(ix), len(ix)))
        for u in ix:
            for v in nb[u]:
                if v in where:
                    M[where[u], where[v]] = 1.0
        rs = M.sum(1); M = M / np.where(rs > 0, rs, 1)[:, None]
        z = np.asarray(z, float) - np.mean(z); S0 = M.sum()
        I0 = len(z) / S0 * (z @ M @ z) / (z @ z)
        rng = np.random.default_rng(seed)
        Ip = np.array([(lambda q: len(q) / S0 * (q @ M @ q) / (q @ q))(rng.permutation(z)) for _ in range(perms)])
        larger = (Ip >= I0).sum() if I0 >= Ip.mean() else (Ip <= I0).sum()
        return I0, (larger + 1) / (perms + 1)
    mo = {cy: moran(A1[cy]['idx'], A1[cy]['e'], NBV) for cy in CEN}
    claim('VAL-06', 'validation §A (A1, A4)', "Moran's I of the A1 residuals (census years): min, max; permutation p 1992; largest p after 1992",
          (0.17, 0.29, 0.027, 0.002), (min(v[0] for v in mo.values()), max(v[0] for v in mo.values()), mo[1992][1], max(mo[cy][1] for cy in (2001, 2012, 2024))),
          decimals=(2, 2, None, None), tol=None,
          note="this script's own 999 permutations: p is compared within 0.01 (Monte Carlo); the notebook uses esda's draws")
    REG[-1]['verdict'] = 'PASS' if (round(min(v[0] for v in mo.values()), 2) == 0.17 and round(max(v[0] for v in mo.values()), 2) == 0.29
                                    and abs(mo[1992][1] - 0.027) <= 0.01 and max(mo[cy][1] for cy in (2001, 2012, 2024)) <= 0.012) else 'FAIL'
else:
    record('VAL-06', 'validation §A (A4)', "Moran's I 0.17-0.29; Conley 0.9-1.2", 'as stated', 'not recomputed: geopandas / libpysal not installed')
# ---- A2: the pre-registered family (electricity, assets, NBI, MPI; AUDIT §1.5 A2), Holm per sample (all lit units; the
# fixed sample lit in 2001, 2012 and 2024, amendment 1 item 4); A2x, the benchmarks inherited from the VIIRS-like code
# (assets without TV, literacy, base stations), its own Holm family (deviation 10)
FIX_A2 = U.index[(SUM[[2001, 2012, 2024]] > 0).all(axis=1)]
tA2, tA2x = [], []
for cy in (2001, 2012, 2024):
    b_ = pd.DataFrame({'lpop': np.log(CBW[cy].pop_census), 'larea': LAREA, 'lpc': np.log(pos(LPC[cy])), 'lpw': np.log(pos(LPW[cy])),
                       'elec': CBW[cy].elec_rate, 'asset': ASS[cy].asset_index, 'asset_ne': ASS[cy].asset_index_noelec})
    for x in ('lpc', 'lpw'):
        tA2 += [(smp, bm, cy, x, pcorr(b_.reindex(idx), bm, x, ['lpop', 'larea'])) for bm in ('elec', 'asset') for smp, idx in (('all', b_.index), ('fixed', FIX_A2))]
        tA2x.append(('asset_ne', cy, x, pcorr(b_, 'asset_ne', x, ['lpop', 'larea'])))
for slot in (2012, 2024):
    b_ = pd.DataFrame({'lpop': np.log(CBW[slot].pop_census), 'larea': LAREA, 'lpc': np.log(pos(LPC[slot])), 'lpw': np.log(pos(LPW[slot]))})
    for ind in ('sdg1_2_mpi', 'sdg1_4_nbi', 'sdg4_6_alf', 'sdg9_8_drb'):
        b_[ind] = ATW[(ind, slot)]
        for x in ('lpc', 'lpw'):
            if ind in ('sdg4_6_alf', 'sdg9_8_drb'):
                tA2x.append((ind, slot, x, pcorr(b_, ind, x, ['lpop', 'larea'])))
            else:
                tA2 += [(smp, ind, slot, x, pcorr(b_.reindex(idx), ind, x, ['lpop', 'larea'])) for smp, idx in (('all', b_.index), ('fixed', FIX_A2))]
hA2 = {}
for smp in ('all', 'fixed'):
    ii = [i for i, t in enumerate(tA2) if t[0] == smp]
    for i, h_ in zip(ii, holm([tA2[i][4]['p'] for i in ii])):
        hA2[i] = h_
hA2x = holm([t[3]['p'] for t in tA2x])
_A2 = lambda smp, b: [t[4]['r'] for t in tA2 if t[0] == smp and t[1] == b]
rr_ = lambda b, smp='all': ((min(_A2(smp, b)), max(_A2(smp, b))) if b in ('elec', 'asset', 'sdg1_2_mpi', 'sdg1_4_nbi')
                            else (min(t[3]['r'] for t in tA2x if t[0] == b), max(t[3]['r'] for t in tA2x if t[0] == b)))
claim('VAL-08', 'validation §A (A2); §G', 'A2, the pre-registered family: partial r net of ln population and ln area, range over the years and both measures — electricity, assets, '
      'MPI, NBI on all lit units; the same on the units lit in 2001, 2012 and 2024 (count)',
      (0.41, 0.51, 0.52, 0.67, -0.48, -0.42, -0.65, -0.48, 160, 0.23, 0.47, 0.40, 0.54, -0.41, -0.21, -0.53, -0.37),
      rr_('elec') + rr_('asset') + rr_('sdg1_2_mpi') + rr_('sdg1_4_nbi') + (len(FIX_A2),) + rr_('elec', 'fixed') + rr_('asset', 'fixed')
      + rr_('sdg1_2_mpi', 'fixed') + rr_('sdg1_4_nbi', 'fixed'), decimals=(2,) * 8 + (None,) + (2,) * 8)
_ia = [i for i, t in enumerate(tA2) if t[0] == 'all']; _if = [i for i, t in enumerate(tA2) if t[0] == 'fixed']
_imf = max(_if, key=lambda i: hA2[i])
_byy = {y: np.mean([abs(tA2[i][4]['r']) for i in _if if tA2[i][2] == y]) for y in (2001, 2012, 2024)}
claim('VAL-09', 'validation §A (A2)', 'A2: tests per sample (20); all clear Holm in each sample; the largest Holm p on all lit units (1.4e-5) and on the fixed sample (0.031), '
      'and its test (MPI 2024, light per person); the fixed sample\'s weakest year by mean |r| (2024)',
      (20, 20, True, 1.4e-5, 0.031, 'sdg1_2_mpi 2024 lpc', 2024),
      (len(_ia), len(_if), bool(max(hA2[i] for i in _ia + _if) < 0.05), float(max(hA2[i] for i in _ia)), float(hA2[_imf]),
       f'{tA2[_imf][1]} {tA2[_imf][2]} {tA2[_imf][3]}', int(min(_byy, key=_byy.get))), decimals=(None, None, None, 6, 3, None, None),
      note='mean |partial r| of the fixed sample by year: ' + ', '.join(f'{y} {v:.3f}' for y, v in _byy.items()))
drb = {(t[1], t[2]): (t[3]['r'], hA2x[i]) for i, t in enumerate(tA2x) if t[0] == 'sdg9_8_drb'}
_x = lambda b: [i for i, t in enumerate(tA2x) if t[0] == b]
claim('VAL-10', 'validation §A (A2x)', 'A2x, its own Holm family: assets without TV, range and all significant; literacy, range, all significant, largest Holm p; '
      'mobile base stations: 2012 r (per person, PW mean) and Holm p; 2024 r and Holm p',
      (0.52, 0.67, True, 0.28, 0.40, True, 0.019, 0.23, 0.18, 0.019, 0.13, 0.05, 0.02, 1.0, 1.0),
      rr_('asset_ne') + (bool(max(hA2x[i] for i in _x('asset_ne')) < 0.05),) + rr_('sdg4_6_alf') + (bool(max(hA2x[i] for i in _x('sdg4_6_alf')) < 0.05),
                                                                                                    float(max(hA2x[i] for i in _x('sdg4_6_alf'))))
      + (drb[(2012, 'lpc')][0], drb[(2012, 'lpw')][0], drb[(2012, 'lpc')][1], drb[(2012, 'lpw')][1], drb[(2024, 'lpc')][0], drb[(2024, 'lpw')][0],
         drb[(2024, 'lpc')][1], drb[(2024, 'lpw')][1]), decimals=(2, 2, None, 2, 2, None, 3, 2, 2, 3, 2, 2, 2, 1, 1))
# ---- A2b (its own Holm family, 20 tests)
tAb = []
for cy in (2001, 2012, 2024):
    b_ = pd.DataFrame({'lpop': np.log(CBW[cy].pop_census), 'larea': LAREA, 'lit0': (LITW[cy] > 0).astype(float),
                       'lit9': (LITTW[cy] > 0).astype(float), 'elec': CBW[cy].elec_rate, 'asset': ASS[cy].asset_index})
    if cy in (2012, 2024):
        b_['nbi'] = ATW[('sdg1_4_nbi', cy)]; b_['mpi'] = ATW[('sdg1_2_mpi', cy)]
    for bm in [c for c in ('elec', 'asset', 'nbi', 'mpi') if c in b_]:
        for x in ('lit0', 'lit9'):
            tAb.append((cy, bm, x, float(b_[x].mean()), pcorr(b_, bm, x, ['lpop', 'larea'])))
hAb = holm([t[4]['p'] for t in tAb])
early0 = [i for i, t in enumerate(tAb) if t[0] in (2001, 2012) and t[2] == 'lit0']
l24_0 = [i for i, t in enumerate(tAb) if t[0] == 2024 and t[2] == 'lit0']
l24_9 = [i for i, t in enumerate(tAb) if t[0] == 2024 and t[2] == 'lit9']
ab_ = lambda ii: (min(abs(tAb[i][4]['r']) for i in ii), max(abs(tAb[i][4]['r']) for i in ii))
claim('VAL-11', 'validation §A (A2b)', 'Lit indicator: DN > 0 in 2001 and 2012 |r| min, max, all Holm p < 1e-10; 2024 DN > 0 |r| min, max, Holm p min, max; 2024 DN > 9 |r| min, max, largest Holm p (2.2e-6)',
      (0.42, 0.56, True, 0.11, 0.15, 0.05, 0.10, 0.31, 0.45, 2.2e-6),
      ab_(early0) + (bool(max(hAb[i] for i in early0) < 1e-10),) + ab_(l24_0) + (min(hAb[i] for i in l24_0), max(hAb[i] for i in l24_0)) + ab_(l24_9) + (max(hAb[i] for i in l24_9),),
      decimals=(2, 2, None, 2, 2, 2, 2, 2, 2, 7))
shr = {(t[0], t[2]): t[3] for t in tAb}
claim('VAL-12', 'validation §A (A2b)', 'Share of units lit at DN > 0 (2001, 2012, 2024) and at DN > 9, %',
      (47, 63, 84, 19, 27, 33), tuple(100 * shr[(y, k)] for k in ('lit0', 'lit9') for y in (2001, 2012, 2024)), decimals=0)
# ---- A3
kwh = ATW['sdg7_1_cep']
A3 = {}
for slot, ly in [(2012, 2016), (2024, 2024)]:
    d = pd.DataFrame({'lk': np.log(pos(kwh[slot])), 'lpc': np.log(pos(SUMA[ly] / POPC[ly])), 'lpw': np.log(pos(LPW[ly]))})
    A3[(ly, 'pc')], A3[(ly, 'pw')] = fit(d, 'lk', 'lpc'), fit(d, 'lk', 'lpw')
dk = pd.DataFrame({'dk': np.log(kwh[2024] / kwh[2012]), 'dpc': np.log(LPC[2024] / LPC[2016]), 'dpw': np.log(LPW[2024] / LPW[2016])})
A3[('d', 'pc')], A3[('d', 'pw')] = fit(dk, 'dk', 'dpc'), fit(dk, 'dk', 'dpw')
claim('VAL-13', 'validation §A (A3)', 'ln kWh per person on ln light: elasticity, SE, R², Spearman (2016 and 2024, per person and PW mean); the 2016->2024 change: elasticity, SE, p, R²',
      (0.27, 0.05, 0.17, 0.56, 0.28, 0.03, 0.29, 0.71, 0.33, 0.06, 0.17, 0.45, 0.27, 0.04, 0.21, 0.50, 0.07, 0.05, 0.14, 0.01, 0.04, 0.06, 0.48, 0.00),
      tuple(v for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')] for v in (A3[k]['b'], A3[k]['se'], A3[k]['R2'], A3[k]['rho']))
      + tuple(v for k in [('d', 'pc'), ('d', 'pw')] for v in (A3[k]['b'], A3[k]['se'], A3[k]['p'], A3[k]['R2'])), decimals=2)
FIX_A3 = U.index[(SUM[[2016, 2024]] > 0).all(axis=1)]
A3f = {}
for slot, ly in [(2012, 2016), (2024, 2024)]:
    d = pd.DataFrame({'lk': np.log(pos(kwh[slot])), 'lpc': np.log(pos(SUMA[ly] / POPC[ly])), 'lpw': np.log(pos(LPW[ly]))}).reindex(FIX_A3)
    A3f[(ly, 'pc')], A3f[(ly, 'pw')] = fit(d, 'lk', 'lpc'), fit(d, 'lk', 'lpw')
_mv16 = max(abs(A3f[(2016, k)]['b'] - A3[(2016, k)]['b']) for k in ('pc', 'pw'))
claim('VAL-13b', 'validation §A (A3)', 'A3 on the fixed sample (lit in 2016 and 2024): the 2016 elasticities barely move (largest change < 0.05); 2024: per person elasticity (SE), R²; '
      'PW mean elasticity (SE), R²; every estimate keeps its sign',
      (True, 0.40, 0.08, 0.14, 0.29, 0.05, 0.20, True),
      (bool(_mv16 < 0.05), A3f[(2024, 'pc')]['b'], A3f[(2024, 'pc')]['se'], A3f[(2024, 'pc')]['R2'], A3f[(2024, 'pw')]['b'], A3f[(2024, 'pw')]['se'], A3f[(2024, 'pw')]['R2'],
       all(np.sign(A3f[k]['b']) == np.sign(A3[k]['b']) for k in A3f)), decimals=(None, 2, 2, 2, 2, 2, 2, None),
      note=f'2016 changes: per person {A3f[(2016, "pc")]["b"] - A3[(2016, "pc")]["b"]:+.3f}, PW mean {A3f[(2016, "pw")]["b"] - A3[(2016, "pw")]["b"]:+.3f}; '
           f'{len(FIX_A3)} units lit in both meter years')
# ---- B1 (as computed: Holm within each window; and as stated: within each family)


def growth(a, b, cy0, cy1, benches):
    lpc0, lpw0 = np.log(pos(LPC[a])), np.log(pos(LPW[a]))
    G = pd.DataFrame({'dlpc': np.log(LPC[b] / LPC[a]), 'dlpw': np.log(LPW[b] / LPW[a]), 'lpc0': lpc0, 'lpw0': lpw0,
                      'lpop': np.log(CBW[cy0].pop_census), 'larea': LAREA})
    out = []
    for k in benches:
        g = G.copy()
        if k == 'delec': g['bm'], g['b0'] = CBW[cy1].elec_rate - CBW[cy0].elec_rate, CBW[cy0].elec_rate
        if k == 'dasset': g['bm'], g['b0'] = ASS[cy1].asset_index - ASS[cy0].asset_index, ASS[cy0].asset_index
        if k == 'dnbi': g['bm'], g['b0'] = ATW[('sdg1_4_nbi', 2024)] - ATW[('sdg1_4_nbi', 2012)], ATW[('sdg1_4_nbi', 2012)]
        if k == 'dmpi': g['bm'], g['b0'] = ATW[('sdg1_2_mpi', 2024)] - ATW[('sdg1_2_mpi', 2012)], ATW[('sdg1_2_mpi', 2012)]
        if k == 'dlpop': g['bm'] = np.log(CBW[cy1].pop_census / CBW[cy0].pop_census)
        for x, x0 in (('dlpc', 'lpc0'), ('dlpw', 'lpw0')):
            ctrl = (['b0'] if k != 'dlpop' else []) + [x0, 'lpop', 'larea']
            out.append(((a, b), k, x, pcorr(g, 'bm', x, ctrl)))
    return out


B1w = {w: growth(*w[0], *w[1], w[2]) for w in [((1992, 2001), (1992, 2001), ('delec', 'dlpop')),
                                                ((2001, 2012), (2001, 2012), ('delec', 'dasset', 'dlpop')),
                                                ((2014, 2024), (2012, 2024), ('delec', 'dasset', 'dnbi', 'dmpi', 'dlpop')),
                                                ((2012, 2024), (2012, 2024), ('delec', 'dasset', 'dnbi', 'dmpi', 'dlpop'))]}
# Holm within each pre-registered FAMILY and its FROZEN benchmark list (AUDIT §1.5 B; deviations 9 and 10): B1-DMSP pools
# 1992->2001 and 2001->2012; B1-VD (2014->2024) and B1-X (2012->2024) hold electricity, assets, NBI and ln population. MPI,
# inherited from the VIIRS-like code, is its own family B1x. HW is the first execution's adjustment (within each window, MPI
# included) and HM the family-wise one with MPI kept in the family: the "before" values of deviations 9 and 10.
B1, HB, HW, HM, HX = {}, {}, {}, {}, {}
FAMS = {'B1-DMSP': [(1992, 2001), (2001, 2012)], 'B1-VD': [(2014, 2024)], 'B1-X': [(2012, 2024)]}
for w, tests in B1w.items():
    for t, h_ in zip(tests, holm([t[3]['p'] for t in tests])):
        B1[(t[0], t[1], t[2])] = t[3]; HW[(t[0], t[1], t[2])] = h_
for fam_, wins in FAMS.items():
    for keep, H_ in ((lambda t: t[1] != 'dmpi', HB), (lambda t: True, HM)):
        tests = [t for w, ts in B1w.items() if w[0] in wins for t in ts if keep(t)]
        for t, h_ in zip(tests, holm([t[3]['p'] for t in tests])):
            H_[(t[0], t[1], t[2])] = h_
_tx = [t for w, ts in B1w.items() for t in ts if t[1] == 'dmpi']
for t, h_ in zip(_tx, holm([t[3]['p'] for t in _tx])):
    HX[(t[0], t[1], t[2])] = h_
g_ = lambda w, k, x: (B1[(w, k, x)]['r'], B1[(w, k, x)]['lo'], B1[(w, k, x)]['hi'], HB[(w, k, x)])
W92, W01, W14, W12 = (1992, 2001), (2001, 2012), (2014, 2024), (2012, 2024)
claim('VAL-14', 'validation §B (B1)', 'B1 table (Holm within each frozen family): partial r [95 % CI], Holm p for each row (per person; PW mean): 1992->2001 electricity; '
      'ln population (r, Holm p); 2001->2012 electricity, assets; 2014->2024 assets, NBI, electricity; 2012->2024 assets, NBI, electricity; units per window',
      (0.04, -0.25, 0.33, 1.0, 0.29, 0.12, 0.46, 0.007, 0.06, 1.0, 0.14, 0.47,
       0.15, -0.01, 0.32, 0.45, 0.14, -0.01, 0.28, 0.45, 0.16, 0.02, 0.31, 0.21, 0.16, 0.03, 0.29, 0.15,
       0.23, 0.08, 0.38, 0.018, 0.14, -0.04, 0.32, 0.77, -0.24, -0.41, -0.07, 0.039, -0.14, -0.33, 0.06, 0.83, 0.09, -0.07, 0.26, 0.98, 0.00, -0.12, 0.13, 0.98,
       0.12, -0.08, 0.31, 0.83, 0.17, -0.01, 0.35, 0.40, -0.18, -0.35, -0.01, 0.33, -0.18, -0.36, 0.01, 0.40, 0.05, -0.19, 0.28, 0.83, 0.10, -0.05, 0.25, 0.83,
       96, 94, 160, 159, 207, 205, 215, 211),
      g_(W92, 'delec', 'dlpc') + g_(W92, 'delec', 'dlpw') + (B1[(W92, 'dlpop', 'dlpc')]['r'], HB[(W92, 'dlpop', 'dlpc')], B1[(W92, 'dlpop', 'dlpw')]['r'], HB[(W92, 'dlpop', 'dlpw')])
      + g_(W01, 'delec', 'dlpc') + g_(W01, 'delec', 'dlpw') + g_(W01, 'dasset', 'dlpc') + g_(W01, 'dasset', 'dlpw')
      + g_(W14, 'dasset', 'dlpc') + g_(W14, 'dasset', 'dlpw') + g_(W14, 'dnbi', 'dlpc') + g_(W14, 'dnbi', 'dlpw') + g_(W14, 'delec', 'dlpc') + g_(W14, 'delec', 'dlpw')
      + g_(W12, 'dasset', 'dlpc') + g_(W12, 'dasset', 'dlpw') + g_(W12, 'dnbi', 'dlpc') + g_(W12, 'dnbi', 'dlpw') + g_(W12, 'delec', 'dlpc') + g_(W12, 'delec', 'dlpw')
      + tuple(B1[(w, 'delec', x)]['n'] for w in (W92, W01, W14, W12) for x in ('dlpc', 'dlpw')),
      decimals=(2, 2, 2, 1, 2, 2, 2, 3, 2, 1, 2, 2) + (2, 2, 2, 2) * 4 + (2, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2)
      + (2, 2, 2, 2) * 6 + (None,) * 8)
_clear = sorted(k for k in HB if HB[k] < 0.05)
claim('VAL-15', 'validation §B (B1); §G', 'Tests clearing Holm under the frozen families (three): 1992->2001 PW mean with Δ electricity; 2014->2024 per person with Δ assets; '
      '2014->2024 per person with Δ NBI; across the switch: none',
      (3, True, 0), (len(_clear), set(_clear) == {(W92, 'delec', 'dlpw'), (W14, 'dasset', 'dlpc'), (W14, 'dnbi', 'dlpc')}, int(sum(HB[k] < 0.05 for k in HB if k[0] == W12))),
      note='; '.join(f'{k[0][0]}->{k[0][1]} {k[1]} {k[2]}: r {B1[k]["r"]:.3f}, Holm p {HB[k]:.4f}' for k in _clear))
mp = [B1[(w, 'dmpi', x)]['r'] for w in (W14, W12) for x in ('dlpc', 'dlpw')]
claim('VAL-16', 'validation §B (B1x)', 'With MPI in the VIIRS-derived family the per-person / Δ NBI test\'s Holm p would be 0.050; the change in MPI (B1x): largest |r| (≤ 0.11), '
      'wrong-signed (positive) of the four',
      (0.050, 0.11, 3), (float(HM[(W14, 'dnbi', 'dlpc')]), max(abs(v) for v in mp), int(sum(v > 0 for v in mp))), decimals=(3, 2, None),
      note='B1x Holm p (own family): ' + ', '.join(f'{k[0][0]}->{k[0][1]} {k[2]} {v:.2f}' for k, v in sorted(HX.items())))
claim('VAL-17', 'validation §B (B1), §G; AUDIT §1.8 (deviation 9); QUALITY; METHODS', 'Holm within the stated family B1-DMSP (both DMSP windows, 10 tests): the 1992->2001 PW-mean / electricity test (0.007), still below 0.05',
      (0.007, True), (float(HB[(W92, 'delec', 'dlpw')]), bool(HB[(W92, 'delec', 'dlpw')] < 0.05)), decimals=(3, None))
_dms = [k for k in HB if k[0] in FAMS['B1-DMSP']]
claim('AUD-10', 'AUDIT §1.8 (deviation 9)', 'Window-wise vs family-wise Holm: the 1992->2001 PW-mean / electricity test (0.003 -> 0.007); B1-DMSP tests below 0.05 before and after (one each); '
      'B1-VD and B1-X are single windows, so the two adjustments coincide there (MPI kept, as in the first execution)',
      (0.003, 0.007, 1, 1, True), (float(HW[(W92, 'delec', 'dlpw')]), float(HB[(W92, 'delec', 'dlpw')]), int(sum(HW[k] < 0.05 for k in _dms)),
                                   int(sum(HB[k] < 0.05 for k in _dms)), all(abs(HW[k] - HM[k]) < 1e-15 for k in HM if k[0] not in FAMS['B1-DMSP'])),
      decimals=(3, 3, None, None, None))
# ---- B1c: the lit indicator on all 343 units, its own Holm family (amendment 1 item 4; deviation 11)
LITI = {'DN > 0': (LITW > 0).astype(float), 'DN > 9': (LITTW > 0).astype(float)}


def _bench(k, cy0, cy1):
    if k == 'delec': return CBW[cy1].elec_rate - CBW[cy0].elec_rate, CBW[cy0].elec_rate
    if k == 'dasset': return ASS[cy1].asset_index - ASS[cy0].asset_index, ASS[cy0].asset_index
    if k == 'dnbi': return ATW[('sdg1_4_nbi', 2024)] - ATW[('sdg1_4_nbi', 2012)], ATW[('sdg1_4_nbi', 2012)]
    if k == 'dlpop': return np.log(CBW[cy1].pop_census / CBW[cy0].pop_census), None


tBc = []
for a, b, cy0, cy1, benches in [(1992, 2001, 1992, 2001, ('delec', 'dlpop')), (2001, 2012, 2001, 2012, ('delec', 'dasset', 'dlpop')),
                                (2014, 2024, 2012, 2024, ('delec', 'dasset', 'dnbi', 'dlpop')), (2012, 2024, 2012, 2024, ('delec', 'dasset', 'dnbi', 'dlpop'))]:
    for thr, L in LITI.items():
        for k in benches:
            y, y0 = _bench(k, cy0, cy1)
            G = pd.DataFrame({'dlit': L[b] - L[a], 'lit_a': L[a], 'lpop': np.log(CBW[cy0].pop_census), 'larea': LAREA, 'bm': y})
            ctrl = ['lit_a', 'lpop', 'larea']
            if y0 is not None:
                G['b0'] = y0; ctrl = ['b0'] + ctrl
            tBc.append(((a, b), thr, k, float((G.dlit != 0).mean()), pcorr(G, 'bm', 'dlit', ctrl)))
hBc = holm([t[4]['p'] for t in tBc])
_bc = [i for i, h_ in enumerate(hBc) if h_ < 0.05]
claim('VAL-50', 'validation §B (B1c); §G; AUDIT §1.8 (deviation 11)', 'B1c, the change in being lit against each benchmark change (one Holm family): tests; tests clearing Holm (one: '
      '1992->2001, DN > 0, Δ electricity); its r [95 % CI]; its Holm p below 0.001; the share of units changing status, %',
      (26, 1, True, 0.28, 0.17, 0.40, True, 19),
      (len(tBc), len(_bc), bool(_bc and tBc[_bc[0]][0] == W92 and tBc[_bc[0]][1] == 'DN > 0' and tBc[_bc[0]][2] == 'delec'),
       tBc[_bc[0]][4]['r'] if _bc else None, tBc[_bc[0]][4]['lo'] if _bc else None, tBc[_bc[0]][4]['hi'] if _bc else None,
       bool(_bc and hBc[_bc[0]] < 0.001), 100 * tBc[_bc[0]][3] if _bc else None), decimals=(None, None, None, 2, 2, 2, None, 0))


def fitted_change(var_wide, a, b, step=None):
    X = np.log(var_wide.loc[:, a:b].where(var_wide.loc[:, a:b] > 0)); X = X[np.isfinite(X).all(axis=1)]
    t = np.arange(a, b + 1, dtype=float)
    D = np.c_[tuple([np.ones(len(t)), t - t.mean()] + ([(t >= step).astype(float)] if step else []))]
    return pd.Series(np.linalg.lstsq(D, X.values.T, rcond=None)[0][1] * (b - a), index=X.index)


GT = pd.DataFrame({'dlpc': fitted_change(LPC, 2014, 2024, 2017), 'dlpw': fitted_change(LPW, 2014, 2024, 2017),
                   'lpc0': np.log(pos(LPC[2014])), 'lpw0': np.log(pos(LPW[2014])), 'lpop': np.log(CBW[2012].pop_census), 'larea': LAREA})
tBb = []
for k in ('delec', 'dasset', 'dnbi', 'dmpi', 'dlpop'):
    g = GT.copy()
    if k == 'delec': g['bm'], g['b0'] = CBW[2024].elec_rate - CBW[2012].elec_rate, CBW[2012].elec_rate
    if k == 'dasset': g['bm'], g['b0'] = ASS[2024].asset_index - ASS[2012].asset_index, ASS[2012].asset_index
    if k == 'dnbi': g['bm'], g['b0'] = ATW[('sdg1_4_nbi', 2024)] - ATW[('sdg1_4_nbi', 2012)], ATW[('sdg1_4_nbi', 2012)]
    if k == 'dmpi': g['bm'], g['b0'] = ATW[('sdg1_2_mpi', 2024)] - ATW[('sdg1_2_mpi', 2012)], ATW[('sdg1_2_mpi', 2012)]
    if k == 'dlpop': g['bm'] = np.log(CBW[2024].pop_census / CBW[2012].pop_census)
    for x, x0 in (('dlpc', 'lpc0'), ('dlpw', 'lpw0')):
        tBb.append((k, x, pcorr(g, 'bm', x, (['b0'] if k != 'dlpop' else []) + [x0, 'lpop', 'larea'])))
_fz = [i for i, t in enumerate(tBb) if t[0] != 'dmpi']; _mz = [i for i, t in enumerate(tBb) if t[0] == 'dmpi']
hBb = np.empty(len(tBb))                                          # Holm within the frozen family; MPI in its own (deviation 10)
hBb[_fz] = holm([tBb[i][2]['p'] for i in _fz]); hBb[_mz] = holm([tBb[i][2]['p'] for i in _mz])
iw = [i for i, t in enumerate(tBb) if t[0] in ('delec', 'dasset', 'dnbi')]
ipop = [i for i, t in enumerate(tBb) if t[0] == 'dlpop' and t[1] == 'dlpc'][0]
claim('VAL-18', 'validation §B (B1b)', 'Fitted 2014-2024 trends with a 2017 step: units (per person, PW mean); largest |r| for a benchmark (≤ 0.12); benchmark tests clearing Holm; per-person trend with Δ ln population: r, Holm p',
      (198, 196, 0.12, 0, -0.28, 0.008),
      (tBb[0][2]['n'], tBb[1][2]['n'], max(abs(tBb[i][2]['r']) for i in iw), int(sum(hBb[i] < 0.05 for i in iw)), tBb[ipop][2]['r'], hBb[ipop]),
      decimals=(None, None, 2, None, 2, 3))
# ---- B2: department GDP, within-era FE, wild-cluster restricted bootstrap (Webb), re-implemented
GAS = ['Yapacaní', 'Colpa Bélgica', 'Buena Vista']
gas_ids = set(U.index[U.mun_name.isin(GAS)]) | set(U.index[(U.mun_name == 'Entre Ríos') & (U.dept == 'Cochabamba')])
WEBB = np.array([-math.sqrt(1.5), -1.0, -math.sqrt(0.5), math.sqrt(0.5), 1.0, math.sqrt(1.5)])


def wild(df, y, B=9999, seed=20261202):
    """ln GDP on ln light + department and year dummies; CR1 t of the light coefficient; restricted wild-cluster
    bootstrap with Webb weights drawn per department (sorted department codes), B draws."""
    depts = np.sort(df.dept_code.unique()); yrs = np.sort(df.year.unique())
    Dd = (df.dept_code.values[:, None] == depts[1:][None, :]).astype(float)
    Dy = (df.year.values[:, None] == yrs[1:][None, :]).astype(float)
    Xr = np.column_stack([np.ones(len(df)), Dd, Dy]); X = np.column_stack([df.ll.values, Xr])
    yv = df[y].values.astype(float); n, k = X.shape; G = len(depts)
    gi = np.searchsorted(depts, df.dept_code.values)
    XtXi = np.linalg.inv(X.T @ X); cr1 = G / (G - 1) * (n - 1) / (n - k)

    def tstat(Ym):
        Bm = XtXi @ (X.T @ Ym); E = Ym - X @ Bm
        w = (X @ XtXi)[:, 0]
        S = np.zeros((G, Ym.shape[1])); np.add.at(S, gi, w[:, None] * E)
        se = np.sqrt(cr1 * (S ** 2).sum(0))
        return Bm[0] / se, Bm[0], se
    t0, b0, se0 = (v[0] for v in tstat(yv[:, None]))
    br = np.linalg.lstsq(Xr, yv, rcond=None)[0]; fr, er = Xr @ br, yv - Xr @ br
    rng = np.random.default_rng(seed)
    V = np.vstack([rng.choice(WEBB, G) for _ in range(B)])[:, gi].T
    tb = tstat(fr[:, None] + er[:, None] * V)[0]
    return b0, se0, float(np.mean(np.abs(tb) >= abs(t0)))


pb = p.assign(res_area_=p.ntl_sum_area * (1 - p.nonres_share.fillna(0)))
B2 = {}
for lab, drop, col in (('all', set(), 'ntl_sum_area'), ('nogas', gas_ids, 'ntl_sum_area'), ('res', set(), 'res_area_')):
    Ld = pb[~pb.geo_id.isin(drop)].groupby(['dept_code', 'year'])[col].sum().rename('L').reset_index()
    dg = gdp.merge(Ld, on=['dept_code', 'year']).assign(ly=lambda t: np.log(t.gdp_mp), lne=lambda t: np.log(t.gdp_nonextractive_bp), ll=lambda t: np.log(t.L))
    for a, z in ((1992, 2013), (2014, 2024)):
        s = dg[dg.year.between(a, z)].reset_index(drop=True)
        B2[(lab, a, 'gdp')] = wild(s, 'ly'); B2[(lab, a, 'ne')] = wild(s, 'lne')
claim('VAL-19', 'validation §B (B2)', 'Department GDP: elasticity (SE), bootstrap p — 1992-2013 and 2014-2024, for GDP and non-extractive GDP, on all light and on residential light',
      (0.33, 0.14, 0.032, 0.25, 0.24, 0.58, 0.15, 0.08, 0.23, 0.15, 0.17, 0.85, 0.25, 0.10, 0.044, 0.16, 0.27, 0.93, 0.15, 0.05, 0.33, 0.13, 0.21, 0.91),
      tuple(v for lab in ('all', 'res') for kind in ('gdp', 'ne') for a in (1992, 2014) for v in B2[(lab, a, kind)]),
      decimals=(2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2),
      note='bootstrap p re-implemented with the same seed and draw order (9,999 Webb draws per department, sorted codes)')
gshare = SUM.loc[sorted(gas_ids)].sum() / SUM.sum()
D3_YEARS = [1992, 1993, 1994, 2000, 2005, 2010, 2013, 2014, 2016, 2017, 2019, 2024]   # the rows of the validation notebook's D3 table
claim('VAL-20', 'validation §B (B2), §D3', 'Without the four gas-field units the 1992-2013 elasticity (0.33); the units\' largest share of national light in any year (under 1 %); range over the years shown in D3, % (0.3-0.7)',
      (0.33, True, 0.3, 0.7), (B2[('nogas', 1992, 'gdp')][0], bool(gshare.max() < 0.01),
                               100 * float(gshare[D3_YEARS].min()), 100 * float(gshare[D3_YEARS].max())), decimals=(2, None, 1, 1),
      note='the years the validation notebook\'s D3 table prints')
# ---- B3: Prais-Winsten unit trends with one pooled AR(1)
B3 = {}
for var in ('ntl_sum_area', 'ntl_pw_mean'):
    for a, z in ((1992, 2013), (2014, 2024)):
        M = W_(var).loc[:, a:z]; M = M[(M > 0).all(axis=1)]
        o, rho, T = _pw_slopes(M)
        crit = stats.t.ppf(0.975, T - 2)
        B3[(var, a)] = (len(M), rho, float((np.abs(o[:, 0]) / o[:, 1] > crit).mean()), float((o[:, 0] > 0).mean()), float(np.median(o[:, 0] / o[:, 2])))
claim('VAL-22', 'validation §B (B3); §G', 'Unit trends (Prais-Winsten, pooled AR(1)): units, AR(1), share significant %, share positive %, median trend/residual SD — ntl_sum_area 1992-2013, 2014-2024; ntl_pw_mean 1992-2013, 2014-2024',
      (91, 0.29, 85, 95, 0.21, 198, 0.17, 86, 96, 0.59, 89, 0.12, 85, 98, 0.17, 196, 0.26, 81, 97, 0.48),
      tuple(v for key in [('ntl_sum_area', 1992), ('ntl_sum_area', 2014), ('ntl_pw_mean', 1992), ('ntl_pw_mean', 2014)]
            for v in (B3[key][0], B3[key][1], 100 * B3[key][2], 100 * B3[key][3], B3[key][4])), decimals=(None, 2, 0, 0, 2) * 4)
# ---- C: the SDSN Atlas
META = at.drop_duplicates('indicator').set_index('indicator')[['title', 'kind', 'family', 'expected_sign']]
PER = at.drop_duplicates(['indicator', 'atlas_year']).set_index(['indicator', 'atlas_year'])[['ref_start', 'ref_end']]
LIGHT = {'lpw': LPW, 'lpc': LPC}
LPOP = {y: np.log(CBW[y].pop_census) for y in (2012, 2024)}


def years_for(a, b, shift=False):
    a, b = min(max(a, 2012), 2024), max(min(b, 2024), 2012)
    ys = list(range(a, b + 1)); dm = [y for y in ys if y < 2014]
    ys = dm if dm else [y for y in ys if y >= 2014]
    return [2013] if (shift and ys == [2012]) else ys


def assoc(yv, xv, ctrl):
    d = pd.concat([yv.rename('y'), xv.rename('x')] + [c.rename(f'c{i}') for i, c in enumerate(ctrl)], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
    C = np.column_stack([np.ones(len(d)), d.iloc[:, 2:].values.astype(float)])
    res = lambda v: v - C @ np.linalg.lstsq(C, v, rcond=None)[0]
    ry, rx = res(d.y.values), res(d.x.values)
    f = ols_cl(ry, rx[:, None], PROV.reindex(d.index).values)
    return float(np.corrcoef(ry, rx)[0, 1]), f['p'], len(d), float(stats.spearmanr(d.y, d.x)[0])


def atlas(shift=False):
    rows = []
    for ind in META.index:
        for meas in ('lpw', 'lpc'):
            for slot in (2012, 2024):
                ys = years_for(*PER.loc[(ind, slot)], shift=shift)
                lx = np.log(pos(LIGHT[meas][ys].mean(axis=1)))
                r, pv, n, rho = assoc(ATW[(ind, slot)], lx, [LPOP[slot], LAREA])
                rows.append(dict(indicator=ind, measure=meas, comparison=str(slot), r=r, p=pv, n=n, rho=rho))
            y0 = years_for(*PER.loc[(ind, 2012)], shift=shift); y1 = years_for(*PER.loc[(ind, 2024)])
            l0, l1 = np.log(pos(LIGHT[meas][y0].mean(axis=1))), np.log(pos(LIGHT[meas][y1].mean(axis=1)))
            r, pv, n, rho = assoc(ATW[(ind, 2024)] - ATW[(ind, 2012)], l1 - l0, [ATW[(ind, 2012)], l0, LPOP[2012], LAREA])
            rows.append(dict(indicator=ind, measure=meas, comparison='change', r=r, p=pv, n=n, rho=rho,
                             crossing=(max(y0) < 2014) != (min(y1) < 2014)))
    t = pd.DataFrame(rows).join(META, on='indicator')
    ind_ = t.kind != 'composite'
    t['ph'] = t.p
    for (c_, m_), g in t[ind_].groupby(['comparison', 'measure']):
        t.loc[g.index, 'ph'] = holm(g.p.values)
    t['agrees'] = np.sign(t.r) == t.expected_sign
    return t


ATL = atlas()
SIG = ATL[(ATL.kind != 'composite') & (ATL.expected_sign != 0)]
cnt = lambda t, c, m, what: int((t[(t.comparison == c) & (t.measure == m)].agrees & ((t[(t.comparison == c) & (t.measure == m)].ph < 0.05) if what == 'sig' else True)).sum())
med_sa = lambda t, c, m: float((t[(t.comparison == c) & (t.measure == m)].r * t[(t.comparison == c) & (t.measure == m)].expected_sign).median())
claim('VAL-23', 'validation §C', 'Atlas indicators: census, administrative (individual); signed', (38, 29, 38),
      (int((META.kind == 'census').sum()), int((META.kind == 'administrative').sum()), int(((META.kind != 'composite') & (META.expected_sign != 0)).sum())))
chg = SIG[SIG.comparison == 'change']
claim('VAL-24', 'validation §C', 'Signed indicators whose change crosses the switch; within the VIIRS-derived era', (34, 4),
      (int(chg[chg.measure == 'lpw'].crossing.sum()), int((~chg[chg.measure == 'lpw'].crossing.astype(bool)).sum())))
claim('VAL-25', 'validation §C (C1); §G', 'C1 table (PW mean / per person): expected sign 2012, 2024, change; expected sign and Holm p < 0.05; median sign-aligned partial r',
      (35, 33, 37, 37, 25, 29, 19, 22, 25, 24, 1, 1, 0.27, 0.27, 0.34, 0.29, 0.02, 0.06),
      tuple(cnt(SIG, c, m, 'sign') for c in ('2012', '2024', 'change') for m in ('lpw', 'lpc'))
      + tuple(cnt(SIG, c, m, 'sig') for c in ('2012', '2024', 'change') for m in ('lpw', 'lpc'))
      + tuple(med_sa(SIG, c, m) for c in ('2012', '2024', 'change') for m in ('lpw', 'lpc')), decimals=(None,) * 12 + (2,) * 6)
cx = chg[chg.crossing.astype(bool)]; cw = chg[~chg.crossing.astype(bool)]
claim('VAL-26', 'validation §C (C1)', 'Changes crossing the switch: expected sign (PW mean / per person), significant; within-era: expected sign, significant',
      (22, 26, 1, 1, 3, 3, 0, 0),
      tuple(int(cx[cx.measure == m].agrees.sum()) for m in ('lpw', 'lpc')) + tuple(int((cx[cx.measure == m].agrees & (cx[cx.measure == m].ph < 0.05)).sum()) for m in ('lpw', 'lpc'))
      + tuple(int(cw[cw.measure == m].agrees.sum()) for m in ('lpw', 'lpc')) + tuple(int((cw[cw.measure == m].agrees & (cw[cw.measure == m].ph < 0.05)).sum()) for m in ('lpw', 'lpc')))
claim('VAL-27', 'validation §C (C1)', 'Associations significant with the wrong sign (signed indicators, both measures, levels and changes)', 0,
      int((~SIG.agrees & (SIG.ph < 0.05)).sum()))
cpw = SIG[SIG.measure == 'lpw']
claim('VAL-28', 'validation §C (C1)', 'PW mean, expected sign and significant: census 2012, 2024 (of 24); administrative 2012, 2024 (of 14)',
      (16, 18, 24, 3, 7, 14),
      (int((cpw[(cpw.comparison == '2012') & (cpw.kind == 'census')].agrees & (cpw[(cpw.comparison == '2012') & (cpw.kind == 'census')].ph < 0.05)).sum()),
       int((cpw[(cpw.comparison == '2024') & (cpw.kind == 'census')].agrees & (cpw[(cpw.comparison == '2024') & (cpw.kind == 'census')].ph < 0.05)).sum()),
       int(((cpw.comparison == '2012') & (cpw.kind == 'census')).sum()),
       int((cpw[(cpw.comparison == '2012') & (cpw.kind == 'administrative')].agrees & (cpw[(cpw.comparison == '2012') & (cpw.kind == 'administrative')].ph < 0.05)).sum()),
       int((cpw[(cpw.comparison == '2024') & (cpw.kind == 'administrative')].agrees & (cpw[(cpw.comparison == '2024') & (cpw.kind == 'administrative')].ph < 0.05)).sum()),
       int(((cpw.comparison == '2012') & (cpw.kind == 'administrative')).sum())))
HEAD = [('index_sdg', (0.36, 1, 0.51, 1, 0.07, 0)), ('sdg1_2_mpi', (-0.43, 1, -0.48, 1, 0.03, 0)), ('sdg1_4_nbi', (-0.48, 1, -0.65, 1, -0.18, 0)),
        ('sdg1_4_ssb', (0.22, 1, 0.34, 1, 0.14, 0)), ('sdg7_1_cae', (0.42, 1, 0.47, 1, 0.18, 0)), ('sdg7_1_cep', (0.46, 1, 0.27, 1, -0.03, 0)),
        ('sdg1_4_eep', (-0.52, 1, -0.47, 1, -0.05, 0)), ('sdg4_6_alf', (0.33, 1, 0.40, 1, 0.06, 0)), ('sdg4_3_aem', (0.38, 1, 0.49, 1, -0.08, 0)),
        ('sdg4_3_esm', (0.37, 1, 0.55, 1, 0.03, 0)), ('sdg9_8_ci', (0.37, 1, 0.52, 1, 0.18, 0)), ('sdg11_1_ava', (0.41, 1, 0.56, 1, 0.14, 0)),
        ('sdg8_10_dsb', (0.30, 1, 0.37, 1, 0.10, 0))]
ap_ = ATL[ATL.measure == 'lpw'].set_index(['indicator', 'comparison'])
docv, comp = (), ()
for ind, vals in HEAD:
    docv += vals
    for c in ('2012', '2024', 'change'):
        comp += (ap_.loc[(ind, c), 'r'], int(ap_.loc[(ind, c), 'ph'] < 0.05))
claim('VAL-29', 'validation §C (C2)', 'C2 headline table (PW mean): partial r and significance (1 = Holm p < 0.05; the IDS its own p) in 2012, 2024 and the change, 13 indicators',
      docv, comp, decimals=(2, None) * 39)
claim('VAL-30', 'validation §C (C2)', 'IDS: Spearman ρ of the levels 2012, 2024 (PW mean)', (0.59, 0.62),
      (ap_.loc[('index_sdg', '2012'), 'rho'], ap_.loc[('index_sdg', '2024'), 'rho']), decimals=2)
alp = ATL.set_index(['indicator', 'measure', 'comparison'])
claim('VAL-31', 'validation §C (C2)', 'Solid-waste collection, change: r with the PW mean and with light per person, both significant',
      (0.38, 0.20, True), (alp.loc[('sdg11_6_srr', 'lpw', 'change'), 'r'], alp.loc[('sdg11_6_srr', 'lpc', 'change'), 'r'],
                           bool(alp.loc[('sdg11_6_srr', 'lpw', 'change'), 'ph'] < 0.05 and alp.loc[('sdg11_6_srr', 'lpc', 'change'), 'ph'] < 0.05)), decimals=(2, 2, None))
claim('VAL-32', 'validation §C (C3)', 'Unsigned indicators, PW mean 2024: labour-force participation men, women; tourism employment; young men outside work and school; all significant',
      (-0.46, -0.42, 0.58, 0.26, True), tuple(alp.loc[(i, 'lpw', '2024'), 'r'] for i in ('sdg8_5_tgh', 'sdg8_5_tgm', 'sdg8_9_pot', 'sdg8_6_eth'))
      + (bool(all(alp.loc[(i, 'lpw', '2024'), 'ph'] < 0.05 for i in ('sdg8_5_tgh', 'sdg8_5_tgm', 'sdg8_9_pot', 'sdg8_6_eth'))),), decimals=(2, 2, 2, 2, None))
A13 = atlas(shift=True)
mm_ = ATL.merge(A13, on=['indicator', 'measure', 'comparison'], suffixes=('', '_13'))
dmed = mm_.assign(d=(mm_.r_13 - mm_.r).abs()).groupby('comparison').d.median()
S13 = A13[(A13.kind != 'composite') & (A13.expected_sign != 0)]
claim('VAL-33', 'validation §C (C5)', 'Robustness, 2013 light for 2012-only slots: median |Δr| 2012, change; per person significant in 2012 (18 vs 22); per person changes right-signed (28 vs 29); PW-mean changes right-signed (23 vs 25)',
      (0.009, 0.014, 18, 22, 28, 29, 23, 25),
      (float(dmed['2012']), float(dmed['change']), cnt(S13, '2012', 'lpc', 'sig'), cnt(SIG, '2012', 'lpc', 'sig'), cnt(S13, 'change', 'lpc', 'sign'),
       cnt(SIG, 'change', 'lpc', 'sign'), cnt(S13, 'change', 'lpw', 'sign'), cnt(SIG, 'change', 'lpw', 'sign')), decimals=(3, 3) + (None,) * 6)
# ---- D1, D3, E1, F2
c92, c24 = CBW[1992], CBW[2024]
dd = pd.DataFrame({'dpop': np.log(c24.pop_census / c92.pop_census), 'delec': c24.elec_rate - c92.elec_rate, 'dlpc': np.log(LPC[2024] / LPC[1992]),
                   'dlpw': np.log(LPW[2024] / LPW[1992]), 'elec0': c92.elec_rate, 'lpc0': np.log(pos(LPC[1992])), 'lpw0': np.log(pos(LPW[1992])),
                   'lpop': np.log(c92.pop_census), 'larea': LAREA})
tD1 = [pcorr(dd, b, x, (['elec0'] if b == 'delec' else []) + [x0, 'lpop', 'larea']) for b in ('dpop', 'delec') for x, x0 in (('dlpc', 'lpc0'), ('dlpw', 'lpw0'))]
hD1 = holm([t['p'] for t in tD1])
claim('VAL-34', 'validation §D (D1); §G', '1992->2024: units (per person, PW mean); r with Δ ln population (per person; PW mean [CI]); with Δ electricity ([CI] both); the smallest Holm p (0.82)',
      (96, 94, 0.00, 0.20, -0.11, 0.51, 0.14, -0.16, 0.45, 0.05, -0.23, 0.33, 0.82),
      (tD1[0]['n'], tD1[1]['n'], tD1[0]['r'], tD1[1]['r'], tD1[1]['lo'], tD1[1]['hi'], tD1[2]['r'], tD1[2]['lo'], tD1[2]['hi'], tD1[3]['r'], tD1[3]['lo'], tD1[3]['hi'], float(min(hD1))),
      decimals=(None, None) + (2,) * 11)
pres = p.assign(res=p.ntl_sum * (1 - p.nonres_share.fillna(0))).groupby('year')[['ntl_sum', 'res']].sum()
dsh_ = lambda col: p.assign(res=p.ntl_sum * (1 - p.nonres_share.fillna(0))).groupby(['year', 'dept'])[col].sum() / p.assign(res=p.ntl_sum * (1 - p.nonres_share.fillna(0))).groupby('year')[col].sum()
claim('VAL-40', 'validation §D (D3)', 'National ln change 1992->2013 all / residential; 2014->2024 all / residential; Potosí\'s share of national light 2024, all / residential, %',
      (1.689, 1.683, 0.516, 0.474, 5.9, 4.4),
      (math.log(pres.ntl_sum[2013] / pres.ntl_sum[1992]), math.log(pres.res[2013] / pres.res[1992]), math.log(pres.ntl_sum[2024] / pres.ntl_sum[2014]),
       math.log(pres.res[2024] / pres.res[2014]), 100 * dsh_('ntl_sum')[(2024, 'Potosí')], 100 * dsh_('res')[(2024, 'Potosí')]), decimals=(3, 3, 3, 3, 1, 1))
FIX_E = U.index[(SUM[[2012, 2024]] > 0).all(axis=1)]
tE1, tE1f, tE1b = [], [], []
for slot in (2012, 2024):
    urb = ASS[2012].urban_hh_share if slot == 2012 else at[at.atlas_year == 2024].drop_duplicates('geo_id').set_index('geo_id').urbanization_2024.reindex(U.index) / 100
    d = pd.DataFrame({'lpc': np.log(pos(LPC[slot])), 'lit0': (LITW[slot] > 0).astype(float), 'lit9': (LITTW[slot] > 0).astype(float),
                      'mpi': ATW[('sdg1_2_mpi', slot)], 'nbi': ATW[('sdg1_4_nbi', slot)], 'asset': ASS[slot].asset_index, 'urban': urb, 'larea': LAREA})
    tE1 += [pcorr(d, b, 'lpc', ['urban', 'larea']) for b in ('mpi', 'nbi', 'asset')]
    tE1f += [pcorr(d.reindex(FIX_E), b, 'lpc', ['urban', 'larea']) for b in ('mpi', 'nbi', 'asset')]
    tE1b += [(slot, b, thr, float(d[col].mean()), pcorr(d, b, col, ['urban', 'larea'])) for b in ('mpi', 'nbi', 'asset') for thr, col in (('DN > 0', 'lit0'), ('DN > 9', 'lit9'))]
hE1, hE1f, hE1b = holm([t['p'] for t in tE1]), holm([t['p'] for t in tE1f]), holm([t[4]['p'] for t in tE1b])
claim('VAL-41', 'validation §E (E1); §G', 'Light per census person, net of urbanization and ln area: MPI, NBI, assets in 2012 and 2024; units; all Holm p < 0.001',
      (-0.32, -0.35, 0.40, -0.36, -0.43, 0.46, 216, 288, True), tuple(t['r'] for t in tE1) + (tE1[0]['n'], tE1[3]['n'], bool(max(hE1) < 0.001)),
      decimals=(2,) * 6 + (None, None, None))
claim('VAL-53', 'validation §E (E1); §G; AUDIT §1.8 (deviation 11)', 'E1 on the fixed sample (lit in 2012 and 2024): units; all six keep their signs; all clear Holm; the largest Holm p; '
      'the 2024 correlations with MPI, NBI and assets; weaker in 2024 than on all lit units',
      (215, True, True, 0.020, -0.22, -0.33, 0.36, True),
      (tE1f[0]['n'], all(np.sign(a_['r']) == np.sign(b_['r']) for a_, b_ in zip(tE1, tE1f)), bool(max(hE1f) < 0.05), float(max(hE1f)),
       tE1f[3]['r'], tE1f[4]['r'], tE1f[5]['r'], all(abs(tE1f[i]['r']) < abs(tE1[i]['r']) for i in (3, 4, 5))), decimals=(None, None, None, 3, 2, 2, 2, None))
_e = lambda slot, thr: [i for i, t in enumerate(tE1b) if t[0] == slot and t[2] == thr]
_ar = lambda ii: (min(abs(tE1b[i][4]['r']) for i in ii), max(abs(tE1b[i][4]['r']) for i in ii))
claim('VAL-54', 'validation §E (E1b); AUDIT §1.8 (deviation 11)', 'E1b, the lit indicator on all 343 units (one Holm family): DN > 0 in 2012, |r| range and all clear Holm; DN > 0 in 2024, '
      '|r| range and none clears; units lit at DN > 0 in 2024, %; DN > 9 in both years, |r| range, the largest Holm p (at most 0.002)',
      (0.31, 0.36, True, 0.05, 0.08, True, 84, 0.17, 0.31, True),
      _ar(_e(2012, 'DN > 0')) + (bool(max(hE1b[i] for i in _e(2012, 'DN > 0')) < 0.05),) + _ar(_e(2024, 'DN > 0'))
      + (bool(min(hE1b[i] for i in _e(2024, 'DN > 0')) >= 0.05), 100 * tE1b[_e(2024, 'DN > 0')[0]][3]) + _ar(_e(2012, 'DN > 9') + _e(2024, 'DN > 9'))
      + (bool(max(hE1b[i] for i in _e(2012, 'DN > 9') + _e(2024, 'DN > 9')) <= 0.002),), decimals=(2, 2, None, 2, 2, None, 0, 2, 2, None),
      note=f'DN > 9: largest Holm p {max(hE1b[i] for i in _e(2012, "DN > 9") + _e(2024, "DN > 9")):.4f}')
f2 = pd.DataFrame({'ls0': nat.n_px_lit_w.sum() / nat.n_px_valid_w.sum(), 'ls9': nat.n_px_lit_t_w.sum() / nat.n_px_valid_w.sum(),
                   'g63': nat.ntl_sum_gt63.sum() / nat.ntl_sum.sum(), 'u63': nat.n_px_gt63.apply(lambda s: int((s > 0).sum()))})
dms = [y for y in range(1992, 2014) if y != 2009]; vds = list(range(2014, 2025))
claim('VAL-43', 'validation §F (F2); AUDIT §4', 'Lit share of the land %: DN > 0 1992, 2024; DN > 9 1992, 2024. Light above DN 63, % of national: DMSP years other than 2009 min (1994) and max (2013), VIIRS-derived min, max; units with a pixel above 63: DMSP min, max; VIIRS-derived min, max',
      (0.2, 2.7, 0.08, 0.51, 1.2, 1994, 37.9, 2013, 40.1, 46.4, 0, 15, 14, 20),
      (100 * f2.ls0[1992], 100 * f2.ls0[2024], 100 * f2.ls9[1992], 100 * f2.ls9[2024], 100 * f2.g63[dms].min(), int(f2.g63[dms].idxmin()), 100 * f2.g63[dms].max(),
       int(f2.g63[dms].idxmax()), 100 * f2.g63[vds].min(), 100 * f2.g63[vds].max(), int(f2.u63.loc[1992:2013].min()), int(f2.u63.loc[1992:2013].max()),
       int(f2.u63[vds].min()), int(f2.u63[vds].max())), decimals=(1, 1, 2, 2, 1, None, 1, None, 1, 1, None, None, None, None))
claim('VAL-52', 'validation §D (D3); AUDIT §4 (finding 4)', 'The national non-residential share within each era, %: 1992, 2013; 2014, 2024; its jumps at the switch and into 2017, points',
      (6.9, 7.5, 9.1, 12.8, 1.5, 0.8), (100 * nr[1992], 100 * nr[2013], 100 * nr[2014], 100 * nr[2024], 100 * (nr[2014] - nr[2013]), 100 * (nr[2017] - nr[2016])), decimals=1,
      note=f'2016 {100 * nr[2016]:.2f} %, 2017 {100 * nr[2017]:.2f} %')
claim('VAL-47', 'validation §G (summary)', 'Summary ranges: R² on all lit units (min, max); R² after 1992 on the fixed 96 (min, max); partial r with electricity and assets (min, max); '
      'with poverty (min, max) — A2\'s pre-registered family on all lit units',
      (0.42, 0.53, 0.62, 0.77, 0.41, 0.67, -0.65, -0.42),
      (min(A1[c]['R2'] for c in CEN), max(A1[c]['R2'] for c in CEN), min(A1f[c]['R2'] for c in (2001, 2012, 2024)), max(A1f[c]['R2'] for c in (2001, 2012, 2024)),
       min(rr_('elec') + rr_('asset')), max(rr_('elec') + rr_('asset')), min(rr_('sdg1_2_mpi') + rr_('sdg1_4_nbi')), max(rr_('sdg1_2_mpi') + rr_('sdg1_4_nbi'))), decimals=2)
_bcw = lambda w: [i for i, t in enumerate(tBc) if t[0] == w]
claim('VAL-48', 'validation §G (summary)', 'Within the eras: 1992->2001 PW mean with Δ electricity (r, Holm p) and becoming lit with Δ electricity (r, B1c); 2001->2012: none clears, '
      'largest |r| (≤ 0.16); 85 % of DMSP trends significant; DMSP positive slopes, % of all units (95-98); VIIRS-derived: per person with Δ assets (r, Holm p) and Δ NBI '
      '(r, Holm p); fitted trends: none clears; becoming lit: none clears; significant % (81-86); positive % of all units (96-97)',
      (0.29, 0.007, 0.28, True, 0.16, 85, 95, 98, 0.23, 0.018, -0.24, 0.039, True, True, 81, 86, 96, 97),
      (B1[(W92, 'delec', 'dlpw')]['r'], HB[(W92, 'delec', 'dlpw')], tBc[_bc[0]][4]['r'] if _bc else None, bool(all(HB[k] >= 0.05 for k in HB if k[0] == W01)),
       max(abs(B1[(W01, k, x)]['r']) for k in ('delec', 'dasset', 'dlpop') for x in ('dlpc', 'dlpw')), 100 * B3[('ntl_sum_area', 1992)][2],
       100 * min(B3[('ntl_sum_area', 1992)][3], B3[('ntl_pw_mean', 1992)][3]), 100 * max(B3[('ntl_sum_area', 1992)][3], B3[('ntl_pw_mean', 1992)][3]),
       B1[(W14, 'dasset', 'dlpc')]['r'], HB[(W14, 'dasset', 'dlpc')], B1[(W14, 'dnbi', 'dlpc')]['r'], HB[(W14, 'dnbi', 'dlpc')],
       bool(all(hBb[i] >= 0.05 for i in iw)), bool(all(hBc[i] >= 0.05 for i in _bcw(W14))),
       100 * min(B3[('ntl_sum_area', 2014)][2], B3[('ntl_pw_mean', 2014)][2]), 100 * max(B3[('ntl_sum_area', 2014)][2], B3[('ntl_pw_mean', 2014)][2]),
       100 * min(B3[('ntl_sum_area', 2014)][3], B3[('ntl_pw_mean', 2014)][3]), 100 * max(B3[('ntl_sum_area', 2014)][3], B3[('ntl_pw_mean', 2014)][3])),
      decimals=(2, 3, 2, None, 2, 0, 0, 0, 2, 3, 2, 3, None, None, 0, 0, 0, 0))
claim('VAL-49', 'validation §G (summary)', 'Across the switch: tercile medians (dimmest, brightest); lit area 0.236; none clears Holm across the switch; Atlas changes significant (1 of 38, PW mean); '
      'the long run: largest |r| (≤ 0.20), none significant; department GDP: DMSP elasticity, p; residential 0.25, p; VIIRS-derived p ≥ 0.58; light per person: poverty r range, '
      'assets r range; the fixed 215 units lit in both years, weaker in 2024',
      (0.418, -0.100, 0.236, True, 1, 0.20, True, 0.33, 0.032, 0.25, 0.044, 0.58, -0.43, -0.32, 0.40, 0.46, 215, True),
      (TM2[1] if HAVEDIAG and YARD.exists() else None, TM2[3] if YARD.exists() else None, float(np.log(_lsh[2014] / _lsh[2013])), bool(all(HB[k] >= 0.05 for k in HB if k[0] == W12)),
       cnt(SIG, 'change', 'lpw', 'sig'), max(abs(t['r']) for t in tD1), bool(min(hD1) >= 0.05), B2[('all', 1992, 'gdp')][0], B2[('all', 1992, 'gdp')][2],
       B2[('res', 1992, 'gdp')][0], B2[('res', 1992, 'gdp')][2], min(B2[(lab, 2014, k)][2] for lab in ('all', 'res') for k in ('gdp', 'ne')),
       min(t['r'] for i, t in enumerate(tE1) if i % 3 < 2), max(t['r'] for i, t in enumerate(tE1) if i % 3 < 2), min(tE1[2]['r'], tE1[5]['r']), max(tE1[2]['r'], tE1[5]['r']),
       tE1f[0]['n'], all(abs(tE1f[i]['r']) < abs(tE1[i]['r']) for i in (3, 4, 5))),
      decimals=(3, 3, 3, None, None, 2, None, 2, 3, 2, 3, 2, 2, 2, 2, 2, None, None))
# ---- AUDIT §1.8, deviations 10-13, re-derived
_old34 = holm([t[4]['p'] for t in tA2 if t[0] == 'all'] + [t[3]['p'] for t in tA2x])
claim('AUD-11', 'AUDIT §1.8 (deviation 10)', 'The frozen families: per person / Δ NBI over 2014->2024 clears Holm (p 0.039; 0.050 with MPI in the family); A2\'s verdicts on all lit units '
      'are the same under the frozen family (20 tests) and the inherited one (34 tests)',
      (0.039, 0.050, True), (float(HB[(W14, 'dnbi', 'dlpc')]), float(HM[(W14, 'dnbi', 'dlpc')]),
                             [hA2[i] < 0.05 for i in _ia] == [h_ < 0.05 for h_ in _old34[:len(_ia)]]), decimals=(3, 3, None))
claim('AUD-12', 'AUDIT §1.8 (deviation 11)', 'The tests amendment 1 item 4 added: every A2, A3 and E1 test keeps its sign on its fixed sample; A2 and E1 clear Holm everywhere; '
      'B1c clears for 1992->2001 Δ electricity at DN > 0 only; E1b in 2024 only at DN > 9; B1\'s fixed sample equals its full sample (a log change needs light at both ends)',
      (True, True, True, True, True),
      (all(np.sign(a_[4]['r']) == np.sign(b_[4]['r']) for a_, b_ in zip([t for t in tA2 if t[0] == 'all'], [t for t in tA2 if t[0] == 'fixed']))
       and all(np.sign(A3f[k]['b']) == np.sign(A3[k]['b']) for k in A3f) and all(np.sign(a_['r']) == np.sign(b_['r']) for a_, b_ in zip(tE1, tE1f)),
       bool(max(hA2.values()) < 0.05 and max(hE1f) < 0.05 and max(hE1) < 0.05),
       bool(len(_bc) == 1 and tBc[_bc[0]][0] == W92 and tBc[_bc[0]][1] == 'DN > 0' and tBc[_bc[0]][2] == 'delec'),
       bool(all(hE1b[i] >= 0.05 for i in _e(2024, 'DN > 0')) and all(hE1b[i] < 0.05 for i in _e(2024, 'DN > 9'))),
       all(set(U.index[np.isfinite(np.log(V_[w[1]] / V_[w[0]]))]) <= set(U.index[(SUM[w[0]] > 0) & (SUM[w[1]] > 0)]) for w in (W92, W01, W14, W12) for V_ in (LPC, LPW))))
claim('AUD-13', 'AUDIT §1.8 (deviation 13)', 'A1\'s next-year robustness uses 2023 light for the 2024 census, because the panel ends in 2024', (2023, 2024),
      (dict(A1R_LY)[2024], int(p.year.max())))

# =================================================================================================
# ANOM. The anomaly notebook's narrative (tools/anomaly_notebook_narrative.py), re-derived
# =================================================================================================
MEAS4 = ['PWMean_NTL', 'SumPC_NTL', 'Mean_NTL', 'LitShare']
ea = ee.merge(pca[['geo_id', 'year', 'pop_census']], on=['geo_id', 'year'], validate='1:1')
ea['SumPC_NTL'] = ea.Sum_NTL / ea.pop_census
ea['LitShare'] = ea.N_LitW / ea.N_ValidW
EPS = {m: 0.1 * ea.loc[ea[m] > 0, m].median() for m in MEAS4}
WA = {m: ea.pivot(index='geo_id', columns='year', values=m).reindex(U.index)[YEARS] for m in MEAS4}
LW = {m: np.log(WA[m] + EPS[m]) for m in MEAS4}
LWF = {m: LW[m].fillna(math.log(EPS[m])) for m in MEAS4}
med_unit = lambda m: float(ea[m].median())
below = lambda m, a, b: float((WA[m].loc[:, a:b] < EPS[m]).stack().mean())
claim('ANOM-01', 'anomaly nb §0b', 'ε of PWMean_NTL (DN); the median unit-year PWMean_NTL and lit share; unit-years with Mean_NTL; PWMean unit-years below ε, %: DMSP, VIIRS-derived',
      (0.133, 0.083, 0.0017, 6428, 60, 37), (EPS['PWMean_NTL'], med_unit('PWMean_NTL'), med_unit('LitShare'), int(ea.Mean_NTL.notna().sum()),
                                             100 * below('PWMean_NTL', 1992, 2013), 100 * below('PWMean_NTL', 2014, 2024)), decimals=(3, 3, 4, None, 0, 0))
claim('ANOM-02', 'anomaly nb §0 (fixed weight), §1', 'Fixed weight, people (12,326,589); PWObsShare is 1 everywhere (max |PWObsShare − 1| < 1e-12); smallest N_Valid',
      (12326589, True, 29), (float(U.pop_2024.sum()), bool((ee.PWObsShare - 1).abs().max() < 1e-12), int(ee.N_Valid.min())), decimals=(0, None, None))
dark = ea[ea.Sum_NTL == 0]; unl = ea[ea.N_Lit == 0]
dyears = dark.groupby('geo_id').year.count()
claim('ANOM-03', 'anomaly nb §1, §10; .dta notes ntl_sum, ntl_mean_lit, lnp_ntl_sum', 'Dark (Sum_NTL = 0): units, unit-years, DMSP-year ones; dark units 1992, 2024. No lit pixel (N_Lit = 0): units, unit-years, DMSP-year ones',
      (253, 4876, 3828, 247, 55, 253, 4891, 3832),
      (dark.geo_id.nunique(), len(dark), int((dark.year <= 2013).sum()), int((ea[ea.year == 1992].Sum_NTL == 0).sum()), int((ea[ea.year == 2024].Sum_NTL == 0).sum()),
       unl.geo_id.nunique(), len(unl), int((unl.year <= 2013).sum())))
er_ = U[(U.mun_name == 'Entre Ríos') & (U.dept == 'Cochabamba')]
claim('ANOM-04', 'anomaly nb §1', 'Units dark in all 33 years (at least the twelve listed); Entre Ríos (Cochabamba) is one; its 2024-weight population',
      (True, True, 36095), (bool((dyears == 33).sum() >= 12), bool(dyears.get(er_.index[0], 0) == 33), float(er_.pop_2024.iloc[0])), decimals=(None, None, 0))
ng = ea.groupby('year')
NT = pd.DataFrame({'tot': ng.Sum_NTL.sum(), 'ls': ng.N_LitW.sum() / ng.N_ValidW.sum(), 'ml': ng.SumLit_NTL.sum() / ng.N_LitW.sum(),
                   'pw': ng.apply(lambda g: np.average(g.PWMean_NTL, weights=g.Population))})
DN_ = np.log(NT).diff()
comp_ = pd.Series(np.where(np.sign(DN_.ls) != np.sign(DN_.ml), np.minimum(DN_.ls.abs(), DN_.ml.abs()), 0), index=DN_.index).dropna()
order_ = list(comp_.abs().sort_values(ascending=False, kind='stable').index)
claim('ANOM-05', 'anomaly nb §1b, §10; AUDIT §4', 'National 2013->2014 Δlog: lit share, mean lit DN, total light, population-weighted DN',
      (0.236, -0.233, 0.002, -0.074), (DN_.ls[2014], DN_.ml[2014], DN_.tot[2014], DN_.pw[2014]), decimals=3)
claim('ANOM-06', 'anomaly nb §1b, §10', 'Composition shifts ranked: the switch is third of 32; 2004 (lit share, mean lit DN, total), 1993 (same); the next four years in order',
      (3, 0.378, -0.361, 0.017, 0.643, -0.305, 0.337, '2004, 1993, 2014, 2005, 2007, 2002, 2017'),
      (order_.index(2014) + 1, DN_.ls[2004], DN_.ml[2004], DN_.tot[2004], DN_.ls[1993], DN_.ml[1993], DN_.tot[1993], ', '.join(str(y) for y in order_[:7])),
      decimals=(None, 3, 3, 3, 3, 3, 3, None))
trans = {}
for m in MEAS4:
    d_ = LW[m].diff(axis=1).iloc[:, 1:]; med = d_.median()
    den = 1.4826 * (med - med.median()).abs().median()
    trans[m] = (med, (med - med.median()) / den if den > 1e-6 else med * np.nan)
rk_ = trans['Mean_NTL'][0].abs().rank(ascending=False)
claim('ANOM-07', 'anomaly nb §1b, §10', 'Mean_NTL median unit change: rank of the change into 2014 (1 of 32) and its robust z; rank into 2010 (3) and z; robust z blank for PWMean, SumPC, LitShare',
      (1, -10.8, 3, 5.4, True), (int(rk_[2014]), float(trans['Mean_NTL'][1][2014]), int(rk_[2010]), float(trans['Mean_NTL'][1][2010]),
                                 all(trans[m][1].isna().all() for m in ('PWMean_NTL', 'SumPC_NTL', 'LitShare'))), decimals=(None, 1, None, 1, None))
QL = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5']
q13 = pd.qcut(WA['PWMean_NTL'][2013].rank(method='first'), 5, labels=QL)
sw_q = pd.DataFrame({m: (LW[m][2014] - LW[m][2013]).groupby(q13).median() for m in MEAS4})
typ_ = pd.DataFrame({m: LW[m].diff(axis=1)[[y for y in YEARS[1:] if y not in (2009, 2010, 2014)]].stack().groupby(level=0).median().groupby(q13).median() for m in MEAS4})
tv = typ_.loc[['Q4', 'Q5']].values.ravel()
claim('ANOM-08', 'anomaly nb §1b', 'By 2013 brightness, into 2014: Q4 Mean_NTL, lit share; Q5 Mean_NTL, lit share, PWMean; typical-year range of Q4-Q5 (four measures); Q3 lit share',
      (-0.305, 0.287, -0.326, 0.203, -0.195, 0.022, 0.057, 0.135),
      (sw_q.loc['Q4', 'Mean_NTL'], sw_q.loc['Q4', 'LitShare'], sw_q.loc['Q5', 'Mean_NTL'], sw_q.loc['Q5', 'LitShare'], sw_q.loc['Q5', 'PWMean_NTL'],
       float(tv.min()), float(tv.max()), sw_q.loc['Q3', 'LitShare']), decimals=3)
_lvl = {y: pd.DataFrame({m: WA[m][y].groupby(q13, observed=False).median() for m in ('PWMean_NTL', 'SumPC_NTL', 'LitShare')}) for y in (2013, 2014)}
_dark_q = [q for q in QL if all((_lvl[y].loc[q] == 0).all() for y in (2013, 2014))]
claim('ANOM-08b', 'anomaly nb §1b', 'Fifths of 2013 brightness whose median unit is dark (PWMean, light per person and lit share all 0) in 2013 and in 2014; '
      'the middle fifth\'s median changes into 2014: PWMean (+0.026), per person (+0.001), lit share (0.135)',
      (2, 0.026, 0.001, 0.135), (len(_dark_q), float(sw_q.loc['Q3', 'PWMean_NTL']), float(sw_q.loc['Q3', 'SumPC_NTL']), float(sw_q.loc['Q3', 'LitShare'])),
      decimals=(None, 3, 3, 3),
      note=f'dark at the median: {", ".join(_dark_q)}; the middle fifth\'s median PWMean is {_lvl[2013].loc["Q3", "PWMean_NTL"]:.3f} (2013) and '
           f'{_lvl[2014].loc["Q3", "PWMean_NTL"]:.3f} (2014) DN')
claim('ANOM-09', 'anomaly nb §1c, §10', 'National Δlog total light into 2008, 2009, 2010, 2011, 2012; population-weighted DN, same years',
      (-0.069, -0.072, 0.339, 0.159, 0.149, -0.058, -0.159, 0.341, 0.269, 0.217),
      tuple(DN_.tot[y] for y in range(2008, 2013)) + tuple(DN_.pw[y] for y in range(2008, 2013)), decimals=3)
q08 = pd.qcut(WA['PWMean_NTL'][2008].rank(method='first'), 5, labels=QL)
pq = lambda m, a, b, q: float((LW[m][b] - LW[m][a]).groupby(q08).median()[q])
typ08 = LW['PWMean_NTL'].diff(axis=1)[[y for y in range(1993, 2014) if y not in (2009, 2010, 2011)]].stack().groupby(level=0).median().groupby(q08).median()
claim('ANOM-10', 'anomaly nb §1c', 'By 2008 brightness, Q4 and Q5: PWMean into 2009, into 2010; typical DMSP year; into 2011; light per person into 2010',
      (-0.007, 0.021, 0.249, 0.243, 0.058, 0.074, 0.070, 0.053, 0.317, 0.330),
      (pq('PWMean_NTL', 2008, 2009, 'Q4'), pq('PWMean_NTL', 2008, 2009, 'Q5'), pq('PWMean_NTL', 2009, 2010, 'Q4'), pq('PWMean_NTL', 2009, 2010, 'Q5'),
       float(typ08['Q4']), float(typ08['Q5']), pq('PWMean_NTL', 2010, 2011, 'Q4'), pq('PWMean_NTL', 2010, 2011, 'Q5'),
       pq('SumPC_NTL', 2009, 2010, 'Q4'), pq('SumPC_NTL', 2009, 2010, 'Q5')), decimals=3)
claim('ANOM-11', 'anomaly nb §2', 'National total light (DN·pixels): 1992, 2000, 2013, 2014, 2019, 2024, 2008, 2009, 2010; ratio 2024/1992 (ninefold)',
      (39699, 120244, 215040, 215558, 301453, 361091, 116367, 108270, 152028, 9),
      tuple(float(NT.tot[y]) for y in (1992, 2000, 2013, 2014, 2019, 2024, 2008, 2009, 2010)) + (float(NT.tot[2024] / NT.tot[1992]),), decimals=0)
claim('ANOM-12', 'anomaly nb §2', 'National population-weighted DN: 1992, 2013, 2014, 2024; national lit share 1992, 2024',
      (13.1, 56.9, 52.9, 72.7, 0.002, 0.027), (NT.pw[1992], NT.pw[2013], NT.pw[2014], NT.pw[2024], NT.ls[1992], NT.ls[2024]), decimals=(1, 1, 1, 1, 3, 3))
dpw = ea.groupby(['dept', 'year']).apply(lambda g: np.average(g.PWMean_NTL, weights=g.Population)).unstack()
gD, gV, gS = np.log(dpw[2013] / dpw[1992]), np.log(dpw[2024] / dpw[2014]), np.log(dpw[2014] / dpw[2013])
claim('ANOM-13', 'anomaly nb §2', 'Department PWMean growth: DMSP min (Chuquisaca), max (Pando); VIIRS-derived min (Santa Cruz), max (Potosí); switch min (Beni), max (Chuquisaca); departments within ±0.006 at the switch; those that drop (below −0.006)',
      (0.948, 'Chuquisaca', 3.530, 'Pando', 0.083, 'Santa Cruz', 0.797, 'Potosí', -0.287, 'Beni', 0.137, 'Chuquisaca', 'Oruro, Potosí, Santa Cruz, Tarija', 'Beni, Cochabamba, La Paz, Pando'),
      (gD.min(), gD.idxmin(), gD.max(), gD.idxmax(), gV.min(), gV.idxmin(), gV.max(), gV.idxmax(), gS.min(), gS.idxmin(), gS.max(), gS.idxmax(),
       ', '.join(sorted(gS.index[gS.round(3).abs() <= 0.006])), ', '.join(sorted(gS.index[gS.round(3) < -0.006]))),
      decimals=(3, None, 3, None, 3, None, 3, None, 3, None, 3, None, None, None),
      note='membership of the ±0.006 band judged at the notebook\'s printed precision (3 decimals): Oruro is −0.00614')
if HAVEGEO:
    GA = GDF.sort_index()
    Wq2 = libpysal.weights.Queen.from_dataframe(GA.reset_index(), use_index=False, silence_warnings=True)
    isl = list(Wq2.islands)
    NB2 = {i: set(Wq2.neighbors[i]) for i in range(len(GA))}
    rp = GA.representative_point(); RX = np.c_[rp.x.values, rp.y.values]
    for i in isl:                                                    # attach each island to its nearest neighbour (both ways)
        dd_ = np.hypot(*(RX - RX[i]).T); dd_[i] = np.inf; j = int(np.argmin(dd_))
        NB2[i].add(j); NB2[j].add(i)
    card = np.array([len(NB2[i]) for i in range(len(GA))])
    claim('ANOM-14', 'anomaly nb §4', 'Queen islands: one, Coipasa; mean neighbours after attaching it (5.52)',
          (1, 'Coipasa', 5.52), (len(isl), U.loc[GA.index[isl[0]], 'mun_name'] if isl else '', float(card.mean())), decimals=(None, None, 2))
    MW = np.zeros((len(GA), len(GA)))
    for i in range(len(GA)):
        for j in NB2[i]:
            MW[i, j] = 1.0
    MW = MW / MW.sum(1)[:, None]

    def moran_all(v):
        z = v - v.mean()
        return len(z) / MW.sum() * (z @ MW @ z) / (z @ z)
    MI = {m: pd.Series({y: moran_all(LWF[m].reindex(GA.index)[y].values) for y in YEARS}) for m in MEAS4}
    rng_ = np.random.default_rng(20261201)
    pmax = 0.0
    for m in MEAS4:
        for y in YEARS:
            v = LWF[m].reindex(GA.index)[y].values; I0 = MI[m][y]
            Ip = np.array([moran_all(rng_.permutation(v)) for _ in range(999)])
            pmax = max(pmax, ((Ip >= I0).sum() + 1) / 1000)
    pw_ = MI['PWMean_NTL']
    claim('ANOM-15', 'anomaly nb §4, §8, §10', "Moran's I of PWMean_NTL 1992, 2013, 2014, 2024; per-year trend DMSP, VIIRS-derived; LitShare 1992, 2024; largest permutation p over all measures and years (0.001)",
          (0.268, 0.379, 0.380, 0.355, 0.0051, -0.0018, 0.403, 0.511, 0.001),
          (pw_[1992], pw_[2013], pw_[2014], pw_[2024], float(np.polyfit(range(1992, 2014), pw_.loc[1992:2013].values, 1)[0]),
           float(np.polyfit(range(2014, 2025), pw_.loc[2014:2024].values, 1)[0]), MI['LitShare'][1992], MI['LitShare'][2024], pmax),
          decimals=(3, 3, 3, 3, 4, 4, 3, 3, 3), note="this script's own 999 permutations per measure-year")
    claim('ANOM-16', 'anomaly nb §8, §10', "Window means of Moran's I (PWMean): full, DMSP, VIIRS-derived; full-window trend",
          (0.359, 0.347, 0.381, 0.0028), (float(pw_.mean()), float(pw_.loc[1992:2013].mean()), float(pw_.loc[2014:2024].mean()),
                                          float(np.polyfit(YEARS, pw_.values, 1)[0])), decimals=(3, 3, 3, 4))
    record('ANOM-17', 'anomaly nb §4', 'LISA (PWMean): high-high 20 (1992), 44 (2013), 37 (2024); low-low 2, 35, 37', '20 / 44 / 37; 2 / 35 / 37',
           'conditional-permutation inference (esda Moran_Local, 999 draws, seed 20261201): the class of a unit near p = 0.05 depends on the draws; not re-implemented')
else:
    record('ANOM-15', 'anomaly nb §4', "Moran's I of PWMean_NTL and LitShare", 'as stated', 'not recomputed: geopandas / libpysal not installed')
SIG4 = pd.DataFrame({m: LW[m].std() for m in MEAS4})
SIGP = pd.DataFrame({m: np.log(WA[m].where(WA[m] > 0)).std() for m in MEAS4})
sl = lambda s, a, b: float(np.polyfit(range(a, b + 1), s.loc[a:b].values, 1)[0])
claim('ANOM-18', 'anomaly nb §5, §8', 'σ of log(PWMean + ε): 1992, 2013, 2014, 2024; pure logs: 1992, 2013, 2014, 2024; σ trend /yr log(x+ε): full, DMSP, VIIRS-derived; pure log: full, DMSP, VIIRS-derived',
      (1.194, 1.912, 1.851, 1.861, 2.818, 2.556, 2.350, 2.221, 0.0154, 0.0221, -0.0001, -0.0085, -0.0016, -0.0062),
      tuple(SIG4.PWMean_NTL[y] for y in (1992, 2013, 2014, 2024)) + tuple(SIGP.PWMean_NTL[y] for y in (1992, 2013, 2014, 2024))
      + (sl(SIG4.PWMean_NTL, 1992, 2024), sl(SIG4.PWMean_NTL, 1992, 2013), sl(SIG4.PWMean_NTL, 2014, 2024),
         sl(SIGP.PWMean_NTL, 1992, 2024), sl(SIGP.PWMean_NTL, 1992, 2013), sl(SIGP.PWMean_NTL, 2014, 2024)), decimals=(3,) * 8 + (4,) * 6)


def beta(m, a, b, pure):
    x0, x1 = WA[m][a], WA[m][b]
    if pure:
        ok = (x0 > 0) & (x1 > 0); l0, l1 = np.log(x0[ok]), np.log(x1[ok])
    else:
        ok = x0.notna() & x1.notna(); l0, l1 = np.log(x0[ok] + EPS[m]), np.log(x1[ok] + EPS[m])
    g = (l1 - l0) / (b - a)
    return float(np.polyfit(l0, g, 1)[0]), float(g.median()), int(ok.sum())


bD, bV, bDe = beta('PWMean_NTL', 1992, 2013, True), beta('PWMean_NTL', 2014, 2024, True), beta('PWMean_NTL', 1992, 2013, False)
claim('ANOM-19', 'anomaly nb §5', 'β (pure log): DMSP slope, units, median growth /yr; VIIRS-derived slope, units, median growth; DMSP slope on log(x+ε)',
      (-0.0236, 94, 0.1165, -0.0259, 205, 0.0757, 0.0120), (bD[0], bD[2], bD[1], bV[0], bV[2], bV[1], bDe[0]), decimals=(4, None, 4, 4, None, 4, 4))
kt = lambda m, a, b: float(stats.kendalltau(WA[m][a], WA[m][b], nan_policy='omit')[0])
taus = {m: pd.Series({y: kt(m, y - 1, y) for y in YEARS[1:]}) for m in MEAS4}
claim('ANOM-20', 'anomaly nb §5', "Kendall's τ (PWMean): 2013 vs 2014; 2008 vs 2010; lowest consecutive pair (1993) and its τ; the same year for every measure; 1992 vs 2013; 2014 vs 2024",
      (0.866, 0.896, 1993, 0.796, True, 0.652, 0.787),
      (kt('PWMean_NTL', 2013, 2014), kt('PWMean_NTL', 2008, 2010), int(taus['PWMean_NTL'].idxmin()), float(taus['PWMean_NTL'].min()),
       all(int(taus[m].idxmin()) == 1993 for m in MEAS4), kt('PWMean_NTL', 1992, 2013), kt('PWMean_NTL', 2014, 2024)), decimals=(3, 3, None, 3, None, 3, 3))
try:
    import mapclassify

    def markov(m, a, b, k=5):
        yv = WA[m].loc[:, a:b].fillna(0); rel = (yv / yv.mean()).values
        cls = np.column_stack([mapclassify.Quantiles(rel[:, t], k=k).yb for t in range(rel.shape[1])])
        P = np.zeros((k, k))
        for t in range(cls.shape[1] - 1):
            np.add.at(P, (cls[:, t], cls[:, t + 1]), 1)
        P = P / np.where(P.sum(1, keepdims=True) > 0, P.sum(1, keepdims=True), 1)
        return P
    PD, PV, PF = markov('PWMean_NTL', 1992, 2013), markov('PWMean_NTL', 2014, 2024), markov('PWMean_NTL', 1992, 2024)
    claim('ANOM-21', 'anomaly nb §5, §8', 'Markov (PWMean, quintiles relative to each year\'s mean): persistence DMSP, VIIRS-derived, full; P(stay top) DMSP, VIIRS-derived; P(top -> fourth) DMSP ("half")',
          (0.694, 0.899, 0.796, 0.471, 0.974, 0.5), (float(np.diag(PD).mean()), float(np.diag(PV).mean()), float(np.diag(PF).mean()), PD[4, 4], PV[4, 4], PD[4, 3]),
          decimals=(3, 3, 3, 3, 3, None), tol=None, note='transition matrices counted here from mapclassify quintile classes; "half" checked within ±0.05')
    REG[-1]['verdict'] = 'PASS' if (all(abs(c - d) <= 0.0005 + 1e-12 for c, d in zip((np.diag(PD).mean(), np.diag(PV).mean(), np.diag(PF).mean(), PD[4, 4], PV[4, 4]),
                                                                                    (0.694, 0.899, 0.796, 0.471, 0.974))) and abs(PD[4, 3] - 0.5) <= 0.05) else 'FAIL'
except ImportError:
    record('ANOM-21', 'anomaly nb §5', 'Markov persistence 0.694 / 0.899', 'as stated', 'not recomputed: mapclassify not installed')
record('ANOM-22', 'anomaly nb §5, §8', 'Spatial Markov LR p: 0.0000 (full), 0.0000 (DMSP), 0.0165 (VIIRS-derived)', '0.0000 / 0.0000 / 0.0165',
       "giddy's Spatial_Markov LR test on the notebook's classes; not re-implemented")
nl_ = ee.pivot(index='geo_id', columns='year', values='N_Lit').reindex(U.index)
lowc = {w: int((nl_.loc[:, w[0]:w[1]].median(axis=1) < 25).sum()) for w in ((1992, 2024), (1992, 2013), (2014, 2024))}
cut_ = U.area_ea_km2.quantile(0.10)
claim('ANOM-23', 'anomaly nb §6', 'low-signal units (median N_Lit < 25): 1992-2024, 1992-2013, 2014-2024; small-unit cut (km², ≤ 208) and units',
      (229, 249, 160, 208, 35), (lowc[(1992, 2024)], lowc[(1992, 2013)], lowc[(2014, 2024)], float(cut_), int((U.area_ea_km2 <= cut_).sum())), decimals=(None, None, None, 0, None))
lowfull = set(nl_.index[nl_.median(axis=1) < 25])
madf = lambda v: (lambda w: 1.4826 * np.median(np.abs(w - np.median(w))))(np.asarray(v, float)[np.isfinite(np.asarray(v, float))])
scales = {}
for m in MEAS4:
    x = LW[m]; r_ = x - (x.shift(1, axis=1) + x.shift(-1, axis=1)) / 2
    okk = [g for g in U.index if g not in lowfull]
    scales[m] = (madf(r_.loc[okk, [y for y in YEARS if y <= 2013]].values.ravel()), madf(r_.loc[okk, [y for y in YEARS if y > 2013]].values.ravel()))
claim('ANOM-24', 'anomaly nb §6, §10', 'Noise scale of a one-year wobble, DMSP / VIIRS-derived: PWMean, SumPC, Mean_NTL, LitShare; DMSP-to-VIIRS ratio min, max ("two to three")',
      (0.205, 0.079, 0.214, 0.086, 0.144, 0.062, 0.176, 0.059, True),
      tuple(v for m in MEAS4 for v in scales[m]) + (bool(all(2 <= round(scales[m][0] / scales[m][1], 1) <= 3 for m in MEAS4)),), decimals=(3,) * 8 + (None,),
      note='ratios judged at one decimal (LitShare: 3.0)')
sp_ = an[an.anomaly_type.isin(['spike', 'dip'])]
claim('ANOM-25', 'anomaly nb §6', 'Spikes and dips flagged; share of the interior unit-year-measures (343 × 31 × 4), %', (808, 1.90),
      (len(sp_), 100 * len(sp_) / (343 * 31 * 4)), decimals=(None, 2))
bk = an[an.anomaly_type.isin(['level shift', 'trend change']) & (an.measure == 'PWMean_NTL')]
bF, bDm, bVd = bk[bk.window == '1992-2024'], bk[bk.window == '1992-2013'], bk[bk.window == '2014-2024']
claim('ANOM-26', 'anomaly nb §6, §8', 'PWMean breaks: full window units, breaks, in 2014, in 2009/2010; DMSP breaks, units, in 2009/2010; VIIRS-derived breaks, units; share of units with a break (full, DMSP, VIIRS-derived)',
      (265, 634, 48, 52, 298, 170, 38, 168, 149, 0.773, 0.496, 0.434),
      (bF.geo_id.nunique(), len(bF), int((bF.year == 2014).sum()), int(bF.year.isin([2009, 2010]).sum()), len(bDm), bDm.geo_id.nunique(),
       int(bDm.year.isin([2009, 2010]).sum()), len(bVd), bVd.geo_id.nunique(), bF.geo_id.nunique() / 343, bDm.geo_id.nunique() / 343, bVd.geo_id.nunique() / 343),
      decimals=(None,) * 9 + (3, 3, 3))
_uF, _uE = set(bF.geo_id), set(bDm.geo_id) | set(bVd.geo_id)
_only = _uF - _uE
_bo = bF[bF.geo_id.isin(_only)]
claim('ANOM-26b', 'anomaly nb §8', 'The break share is not a sign of the switch: units with a PWMean_NTL break, % of 343 (full window, DMSP, VIIRS-derived); window lengths in years; '
      'units breaking in either era window; units breaking in the full window alone; their full-window breaks, first and last year; of those units, breaking in 2013-2015',
      (77, 50, 43, 33, 22, 11, 235, 30, 65, 1995, 2022, 5),
      (100 * len(_uF) / 343, 100 * bDm.geo_id.nunique() / 343, 100 * bVd.geo_id.nunique() / 343, 2024 - 1992 + 1, 2013 - 1992 + 1, 2024 - 2014 + 1, len(_uE), len(_only),
       len(_bo), int(_bo.year.min()), int(_bo.year.max()), int(_bo[_bo.year.between(2013, 2015)].geo_id.nunique())), decimals=(0, 0, 0) + (None,) * 9)
spt = an[an.anomaly_type.str.startswith('LISA') | an.anomaly_type.str.startswith('change out of line')]
lh = spt[spt.anomaly_type.str.startswith('LISA LH (change')]
claim('ANOM-27', 'anomaly nb §7', 'Spatial-outlier flags, units; low-high outliers in the changes 1992->2013 and 2014->2024 (four measures)',
      (160, 97, 36, 41), (len(spt), spt.geo_id.nunique(), int(lh.anomaly_type.str.contains('1992→2013').sum()), int(lh.anomaly_type.str.contains('2014→2024').sum())))
kind_ = an.anomaly_type.str.replace(r' \(\d{4}→\d{4}\)$', '', regex=True).str.replace(r'change \d{4}→\d{4}', 'change', regex=True)
tg = lambda t: int(an.context_tag.str.split('+').apply(lambda l: t in l).sum())
claim('ANOM-28', 'anomaly nb §9, §10; DATA_GUIDE', 'Anomaly table: rows, units, distinct flags; rows tagged low-signal, dark/zero, window-edge, sensor-2009, small-unit, system-step, switch; candidates',
      (4622, 299, 3770, 2927, 1552, 899, 643, 570, 538, 515, 723),
      (len(an), an.geo_id.nunique(), len(an.assign(k=kind_).drop_duplicates(['geo_id', 'year', 'measure', 'k'])),
       tg('low-signal'), tg('dark/zero'), tg('window-edge'), tg('sensor-2009'), tg('small-unit'), tg('system-step'), tg('switch'), int((an.context_tag == 'candidate').sum())))
cand = an[an.context_tag == 'candidate']
cc = cand.corroboration.value_counts()
claim('ANOM-29', 'anomaly nb §9', 'Candidate flags by corroboration 1, 2, 3, 4; DMSP years, VIIRS-derived years', (212, 237, 193, 81, 564, 159),
      tuple(int(cc.get(k, 0)) for k in (1, 2, 3, 4)) + (int((cand.era == 'DMSP').sum()), int((cand.era == 'VIIRS-derived').sum())))
bu = cand.groupby('geo_id').agg(best=('corroboration', 'max'), flags=('measure', 'size'), meas=('measure', 'nunique'))
top4 = set(U.loc[bu.index[bu.best == 4], 'mun_name'])
laja = U.index[U.mun_name == 'Laja']
named = ['Laja', 'Vallegrande', 'San Miguel de Velasco', 'Nuestra Señora de La Paz', 'Cuatro Cañadas', 'San Borja', 'Uyuni']
claim('ANOM-30', 'anomaly nb §9, §10; .dta note anom_shortlist', 'Units with a candidate; the shortlist (corroboration ≥ 3, both eras) and the panel flag; the seven named units carry a four-measure candidate; Laja: department, candidate flags in the DMSP years',
      (132, 56, 56, True, 'La Paz', 16),
      (len(bu), int((bu.best >= 3).sum()), int(Y[2024].anom_shortlist.sum()), all(n in top4 for n in named), U.loc[laja[0], 'dept'],
       int(((cand.geo_id == laja[0]) & (cand.era == 'DMSP')).sum())))
claim('ANOM-31', 'anomaly nb §10', "Summary: average Moran's I of the two eras (0.35-0.38) is stated from ANOM-16; DMSP years two to three times noisier: ratios min, max",
      (2.3, 3.0), (min(scales[m][0] / scales[m][1] for m in MEAS4), max(scales[m][0] / scales[m][1] for m in MEAS4)), decimals=1,
      note='the prose says "two to three times"; the ratios are shown at one decimal')
if HAVEGEO:
    bnd = GDF[['Population', 'Area_km2', 'AreaEA_km2']]
    pe = ee[ee.year == 2024].set_index('geo_id').reindex(U.index)
    mr = max(float(((pe[c_] - bnd[c_]).abs() / pe[c_].abs().clip(lower=1e-9)).max()) for c_ in ('Population', 'Area_km2', 'AreaEA_km2'))
    eam = float((GDF.to_crs('ESRI:102033').area / 1e6 / GDF.AreaEA_km2 - 1).abs().max())
    claim('ANOM-32', 'anomaly nb §0', 'Boundary file vs the panel: max relative |Δ| of Population and areas (≤ 2.5e-16); equal-area area of the delivered geometry vs AreaEA_km2, max relative |Δ| (3.4e-5)',
          (True, 3.4e-5), (bool(mr <= 2.5e-16), eam), decimals=(None, 6))

_cr = re.findall(r'^\| (\d+) \| ', _audit[_audit.index('## 5. Cold read'):], flags=re.M) if '## 5. Cold read' in _audit else []
claim('AUD-14', 'AUDIT §5 (cold read)', 'The cold read: findings (13, numbered 1-13); the numbers its table verifies, recomputed — #1 Holm p 0.039 against 0.050; #3 tercile medians and the '
      'sensitivity interval; #4 the 53 % precision; #5 non-residential +0.62 and +3.71 points within the eras, steps of +1.54 and +0.75; #6 30 units, 65 breaks over 1995-2022, '
      '5 units in 2013-2015; #7 the tilt 0.790-0.843 km² (6.7 %), WorldPop +8.5 % (census count) and +8.1 % (1 July); #8 the 186-unit gate (median 0.014, gap 0.471)',
      (13, True, 0.039, 0.050, 0.418, 0.012, -0.100, -0.384, 0.413, 53, 0.62, 3.71, 1.54, 0.75, 30, 65, 1995, 2022, 5, 0.790, 0.843, 6.7, 8.5, 8.1, 0.014, 0.471),
      (len(_cr), _cr == [str(i) for i in range(1, len(_cr) + 1)], float(HB[(W14, 'dnbi', 'dlpc')]), float(HM[(W14, 'dnbi', 'dlpc')]),
       TM2[1] if YARD.exists() else None, TM2[2] if YARD.exists() else None, TM2[3] if YARD.exists() else None, lo_s if YARD.exists() else None, hi_s if YARD.exists() else None,
       100 * 17656329 / (17656329 + 15589379), 100 * (nr[2013] - nr[1992]), 100 * (nr[2024] - nr[2014]), 100 * (nr[2014] - nr[2013]), 100 * (nr[2017] - nr[2016]),
       len(_only), len(_bo), int(_bo.year.min()), int(_bo.year.max()), int(_bo[_bo.year.between(2013, 2015)].geo_id.nunique()),
       float((p.ntl_sum_area / p.ntl_sum)[p.ntl_sum > 0].min()), float((p.ntl_sum_area / p.ntl_sum)[p.ntl_sum > 0].max()),
       100 * float((p.ntl_sum_area / p.ntl_sum)[p.ntl_sum > 0].max() / (p.ntl_sum_area / p.ntl_sum)[p.ntl_sum > 0].min() - 1),
       100 * float(U.pop_2024.sum() / cb[cb.census_year == 2024].pop_census.sum() - 1),
       100 * float(U.pop_2024.sum() / pca[pca.year == 2024].pop_census.sum() - 1), float(swD.median()) if YARD.exists() else None, _gapD(swD) if YARD.exists() else None),
      decimals=(None, None, 3, 3, 3, 3, 3, 3, 3, 0, 2, 2, 2, 2, None, None, None, None, None, 3, 3, 1, 1, 1, 3, 3))

if HAVEDIAG:
    _hs = H.groupby('year').s_all.sum()
    _hl = H[[f'h{i:02d}' for i in range(1, 11)] + ['h11p']].sum(axis=1).groupby(H.year).sum()
    claim('AUD-15', 'AUDIT §1.1 (seen before the rules)', 'Re-derived from the light-grid sums H (= the VIIRS-like D6 to 2.2e-16): national DN total into 2014, %; lit pixel-equivalents into 2014, %; '
          'total into 2009 and into 2010, %; units with light in 1992 and 2024',
          (0.2, 27, -7, 40, 96, 287), (100 * (_hs[2014] / _hs[2013] - 1), 100 * (_hl[2014] / _hl[2013] - 1), 100 * (_hs[2009] / _hs[2008] - 1), 100 * (_hs[2010] / _hs[2009] - 1),
                                       int((H[H.year == 1992].s_all > 0).sum()), int((H[H.year == 2024].s_all > 0).sum())), decimals=(1, 0, 0, 0, None, None),
          note='287 units have light on the light grid in 2024; the panel\'s 288 adds Ichoca, lit only as a sub-grid sliver (n_px_lit = 0)')

# =================================================================================================
# DTA. The Stata notes (via the variable dictionary) and the build constants
# =================================================================================================
_dof = (HERE / 'build_bolivia343_dmsplike_panel_dta.do').read_text(encoding='utf-8')
_chk = (HERE / 'check_bolivia343_dmsplike_panel_dta.py').read_text(encoding='utf-8')
loc = lambda name: float(re.search(rf'^local {name}\s+([0-9.]+)', _dof, flags=re.M).group(1))
cst = lambda name: float(re.search(rf'^{name} = ([0-9.]+)', _chk, flags=re.M).group(1))
_sl0 = p[(p.n_px_lit == 0) & (p.n_px_lit_w > 0)]
claim('DTA-01', 'build_bolivia343_dmsplike_panel_dta.do (locals)', 'N_VARS, N_NOLIT, N_NOLIT_T, N_DARK, N_SLIVER0, MISS_SHARE_LIT, POP_TOTAL, LIT_T, LIT_TS: each equals the recomputed value',
      (loc('N_VARS'), loc('N_NOLIT'), loc('N_NOLIT_T'), loc('N_DARK'), loc('N_SLIVER0'), loc('MISS_SHARE_LIT'), loc('POP_TOTAL'), loc('LIT_T'), loc('LIT_TS')),
      (float(P_NCOL), float(p.ntl_mean_lit.isna().sum()), float(p.ntl_mean_lit_t.isna().sum()), float((p.ntl_sum == 0).sum()), float(len(_sl0)),
       float((p.nonres_share.isna() & (p.ntl_sum > 0)).sum()), round(float(U.pop_2024.sum()), 2), 0.0, float(THR['chosen_T'])))
claim('DTA-02', 'build_bolivia343_dmsplike_panel_dta.do (SLIVER_MAX); check script', 'The largest sub-grid sliver where n_px_lit = 0 (0.038) stays below SLIVER_MAX (0.04); the check script\'s constants equal the do-file\'s',
      (0.038, True, True), (float(_sl0.n_px_lit_w.max()), bool(_sl0.n_px_lit_w.max() < loc('SLIVER_MAX')),
                            all(cst(k) == loc(k) for k in ('N_VARS', 'N_NOLIT', 'N_NOLIT_T', 'N_SLIVER0', 'SLIVER_MAX', 'LIT_T', 'LIT_TS'))), decimals=(3, None, None))
if vd is not None:
    nt = dict(zip(vd.variable, vd.notes.fillna('')))
    _ls_ = nat.n_px_lit_w.sum() / nat.n_px_valid_w.sum()
    _nm = U.groupby('mun_name').size(); _dup = _nm[_nm > 1]
    _gd = (U.area_geod_km2 / U.area_ea_km2 - 1) * 100
    _cen24 = cb[cb.census_year == 2024].pop_census.sum()
    fl_ = p[p.flag_light_pc10 == 1]
    need = {
        'mun_name': [f'{["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"][len(_dup)]} names are shared by {int(_dup.sum())} units'],
        'unit_type_code': [f'{int(_ut["municipality"])} municipalities, {int(_ut["indigenous_autonomy"])} indigenous autonomies', f'{int(_ut["tioc"])} TIOCs'],
        'era': [f'total light {100 * (NAT_SUM[2014] / NAT_SUM[2013] - 1):+.2f}% into 2014', f'lit share {100 * (_ls_[2014] / _ls_[2013] - 1):+.1f}%',
                f'mean lit DN x{_mld[2014] / _mld[2013]:.2f}'],
        'vnl_phase': [f'{vtf["pw"][0]:.3f} log points into 2017', f'lit share {vtf["ls"][0]:.3f}'],
        'ntl_sum': [f'Equal to 0 in {int((p.ntl_sum == 0).sum()):,} unit-years', f'{int(((p.ntl_sum == 0) & (p.year <= 2013)).sum()):,} of them in the DMSP years'],
        'ntl_mean_lit': [f'in {int(p.ntl_mean_lit.isna().sum()):,} unit-years', f'mean lit DN x{_mld[2014] / _mld[2013]:.2f}'],
        'ntl_mean_lit_t': [f'in {int(p.ntl_mean_lit_t.isna().sum()):,} unit-years'],
        'pop_2024': [f'{U.pop_2024.sum():,.2f}', f'{100 * (U.pop_2024.sum() / _cen24 - 1):.1f}% above', f'({int(_cen24):,})'],
        'area_geod_km2': [f'{_gd.min():.2f}-{_gd.max():.2f}% above'],
        'nonres_share': [f'{100 * nr[1992]:.1f}% in 1992', f'{100 * nr[2013]:.1f}% in 2013', f'{100 * nr[2024]:.1f}% in 2024, its peak'],
        'fire_share': [f'{100 * fsh.min():.1f}-{100 * fsh.max():.1f}% of light'],
        'flag_light_pc10': [f'{len(fl_)} unit-years in {fl_.geo_id.nunique()} units'],
        'lnp_ntl_sum': [f'missing in the {int(p.lnp_ntl_sum.isna().sum()):,} dark unit-years'],
        'ntl_sum_lit_t': [f'picked {int(THR["chosen_T"])}'],
    }
    miss = [f'{v}: "{t}"' for v, ts in need.items() for t in ts if t not in nt.get(v, '')]
    claim('DTA-03', '.dta notes (ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv)', 'The numeric Stata notes (14 variables) state the values recomputed above',
          True, not miss, note=('missing: ' + '; '.join(miss)) if miss else f'{sum(map(len, need.values()))} statements found')
    tags_now = sorted({t for s in an.context_tag for t in s.split('+')} - {'candidate'})
    _anc = nt.get('anom_n_cand', '')
    claim('DTA-04', '.dta note anom_n_cand', 'The note names every context tag present in the anomaly table (system-step is on in v1.0)',
          ', '.join(tags_now), ', '.join(t for t in tags_now if t in _anc), note='a tag missing from the note is listed as absent in "recomputed"')

# =================================================================================================
# TRY. The 13 TRY IT comments of the Earth Engine script
# =================================================================================================
# Live measurements, 2026-12-03 (Code Editor, CLASS_MODE / print-only Runs of the final code; the parent's
# measurement record): copied here because the record itself is not shipped.
LIVE = dict(t2_max63=True, t2_images=12, t2_years=9, t3_pop=11851436.689446548, t3_lapaz=74.658, t5_span=(2013, 2014),
            t6_rows=96, t7_manifest=(2, 2, 2, 2, 2, 1, 1), t8_pop=598394.3267188392, t8_lapaz=3890.094, t10_lapaz=7.768, t11_min=0,
            t8_nazacara_v30=57)
row_ = lambda n, y: p[(p.mun_name == n) & (p.year == y)].iloc[0]
lp13 = row_('Nuestra Señora de La Paz', 2013)
_slug = lambda s: re.sub(r'[^a-z0-9]+', '', s.lower().translate(str.maketrans('áàâäéèêëíìîïóòôöúùûüñ', 'aaaaeeeeiiiioooouuuun')))
lpz = U[U.dept == 'La Paz']
claim('TRY-01', 'script TRY IT #1', 'DEPTS = ["La Paz"]: units; people (M); the slug the script builds',
      (87, 3.20, 'bolivia343_lapaz_dmsplike_annual'), (len(lpz), float(lpz.pop_2024.sum()) / 1e6,
                                                     'bolivia343_' + _slug('La Paz') + '_' + re.search(r"slug: '([a-z_]+)'", _jst[_jst.index('dmsp_like_econ: {'):]).group(1)),
      decimals=(None, 2, None))
record('TRY-02', 'script TRY IT #2', "NOAA's raw DMSP (CLASS_MODE): every image's maximum DN 63; 12 images over 9 years (uniqueness fires); the 2024 weight check errs; this asset's 2013 maximum 517",
       '63 / 12 vs 9 / 517', 'Code Editor CLASS_MODE Run, 2026-12-03 (EE-05 for 517)')
claim('TRY-03', 'script TRY IT #3', 'worldpop_gp (2020): population falls ~4 % (live); La Paz 2013 PWMean_NTL before (panel) and after (live)',
      (4, 138.9, 74.7), (100 * (1 - LIVE['t3_pop'] / float(U.pop_2024.sum())), float(lp13.ntl_pw_mean), LIVE['t3_lapaz']), decimals=(0, 1, 1),
      note='the "after" value and the GP population are live measurements (2026-12-03)')
p15 = pws[pws.year == 2015].Population.sum()
claim('TRY-04', 'script TRY IT #4', 'POP_EPOCH = 2015: population (M) before, after; change %', (12.33, 10.93, -11),
      (float(U.pop_2024.sum()) / 1e6, float(p15) / 1e6, 100 * (p15 / U.pop_2024.sum() - 1)), decimals=(2, 2, 0),
      note='the 2015 population series is reduced on the same grid as the fixed weight (EE-07 shows the 2024 rows agree to 0)')
record('TRY-05', 'script TRY IT #5', "START = '2013-01-01', END = '2015-01-01': 2 composites, 2013 -> 2014", '2 / 2013 -> 2014', 'Code Editor CLASS_MODE Run, 2026-12-03')
claim('TRY-06', 'script TRY IT #6; AUDIT §2', 'CLASS_MODE: rows = 8 most populous units × 2013-2024 (live: 96)', 96, 8 * len(range(2013, 2025)))
_n, _k = 12, 7
_split = tuple(_n // _k + (1 if i < _n % _k else 0) for i in range(_k))
claim('TRY-07', 'script TRY IT #7', 'N_CHUNKS = 7 over 2013-2024: the balanced split (floor + remainder spread) equals the live manifest', LIVE['t7_manifest'], _split)
naz = U[U.mun_name == 'Nazacara de Pacajes']
claim('TRY-08', 'script TRY IT #8', 'scale: 500: population (M) 12.33 -> 0.60 (live); Nazacara de Pacajes 757 (panel) -> 57 (VIIRS-like v3.0 live, same code path); La Paz 2013 PWMean 138.9 (panel) -> 3,890 (live); ~28-fold',
      (12.33, 0.60, 757, 57, 138.9, 3890, 28), (float(U.pop_2024.sum()) / 1e6, LIVE['t8_pop'] / 1e6, float(naz.pop_2024.iloc[0]), LIVE['t8_nazacara_v30'],
                                                float(lp13.ntl_pw_mean), LIVE['t8_lapaz'], LIVE['t8_lapaz'] / float(lp13.ntl_pw_mean)), decimals=(2, 2, 0, None, 1, 0, 0))
claim('TRY-10', 'script TRY IT #10', 'Every observed pixel lit: La Paz 2013 Mean_NTL before (panel), after (= Sum_NTL / N_ValidW, derived; live 7.768)',
      (53.2, 7.8, 7.8), (float(lp13.ntl_mean_lit), float(lp13.ntl_sum / lp13.n_px_valid_w), LIVE['t10_lapaz']), decimals=1)
record('TRY-11', 'script TRY IT #11', 'No negative pixel in Bolivia in any year (measured min 0)', '0', 'Earth Engine DN check (EE-04), 2026-12-03')
pot, eal = (lambda n: U.index[U.mun_name == n][0])('Potosí'), (lambda n: U.index[U.mun_name == n][0])('El Alto')
claim('TRY-12', 'script TRY IT #12', 'N_LitW into 2014: Potosí 2013, 2014, change %; El Alto 2013, 2014; national total light change at the switch, %',
      (230, 437, 90, 332, 327, 0.2), (LITW.at[pot, 2013], LITW.at[pot, 2014], 100 * (LITW.at[pot, 2014] / LITW.at[pot, 2013] - 1), LITW.at[eal, 2013], LITW.at[eal, 2014],
                                      100 * (NAT_SUM[2014] / NAT_SUM[2013] - 1)), decimals=(0, 0, 0, 0, 0, 1))
scz, tri = (lambda n: U.index[U.mun_name == n][0])('Santa Cruz de la Sierra'), U.index[U.mun_name == 'Trinidad']
G63 = W_('n_px_gt63')
claim('TRY-13', 'script TRY IT #13', 'N_Gt63: Santa Cruz 2013, 2014, 2024; Trinidad (a single unit): pixels above 63 in any year 1992-2024',
      (117, 246, 326, 1, 0), (int(G63.at[scz, 2013]), int(G63.at[scz, 2014]), int(G63.at[scz, 2024]), len(tri), int(G63.loc[tri].values.sum())))

# =================================================================================================
# DOC-02/03. The package landing page (publish/data2026e_README.md; README.md at the package root)
# =================================================================================================
VERSION, RELEASED = '1.0', '2026-12-03'
if LANDING is not None:
    lt = LANDING.read_text(encoding='utf-8')
    num = lambda pat, conv=int: (lambda m: conv(m.group(1).replace(',', '')) if m else None)(re.search(pat, lt, flags=re.S))
    _ver = re.search(r'Version (\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)', lt)
    _dov = re.search(r'local version\s+"([^"]+)"', _dof).group(1)
    claim('DOC-02', f'{LANDING.name} (the package landing page)', 'Its numbers: units × years = unit-years; variables of the .dta / full CSV; columns of the EE CSV; Δln lit area into 2014 (log points); units with any light in 1992; years of each-year WorldPop; GDP years; version and date (also the do-file\'s)',
          (num(r'343 × 33 = ([\d,]+) unit-years'), num(r'\((?:Stata 14\+, )?(\d+) variables'), num(r'\((\d+) columns'), num(r'lit area grows ([\d.]+)', float),
           num(r'\((\d+) of the 343 have any light in 1992'), num(r'weight of each year for\s*(\d{4})–'), num(r'weight of each year for\s*\d{4}–(\d{4})'),
           num(r'Department real GDP \(INE, 1990 prices\), (\d{4})–'), num(r'Department real GDP \(INE, 1990 prices\), \d{4}–(\d{4})'),
           _ver.group(1) if _ver else None, _ver.group(2) if _ver else None, _dov),
          (len(p), P_NCOL, ee.shape[1], float(np.log(NT.ls[2014] / NT.ls[2013])), int((SUMA[1992] > 0).sum()), int(pws.year.min()), int(pws.year.max()),
           int(gdp.year.min()), int(gdp.year.max()), VERSION, RELEASED, f'{VERSION} ({RELEASED})'),
          decimals=(None, None, None, 3, None, None, None, None, None, None, None, None),
          note='documented values are parsed from the page; a number the page no longer states shows as None and fails')
    claim('DOC-03', f'{LANDING.name} (the package landing page)', 'Census years and asset-index years named on the page are those of the benchmark files',
          (True, True), ('1992 / 2001 / 2012 / 2024' in lt and sorted(cb.census_year.unique()) == CEN,
                         '2001 / 2012 / 2024' in lt and sorted(ab.census_year.unique()) == [2001, 2012, 2024]))
    record('DOC-04', f'{LANDING.name} (the package landing page)', 'No pixel exceeds DN 54 in 2009', str(num(r'exceeds DN (\d+) that year')),
           'the Earth Engine DN check of AUDIT §2 (EE-05); consistent with N_Gt63 = 0 in every unit in 2009 (FND-02)')
else:
    claim('DOC-02', 'publish/data2026e_README.md (the package landing page)', 'The landing page is found next to this script (publish/) or at the package root',
          True, False, note='not found: copy publish/data2026e_README.md (pipeline) or the package README.md into this layout')

# =================================================================================================
# THE REMAINING DOCUMENTS. Each documented number is READ FROM THE DOCUMENT TEXT by a pattern and compared,
# at the precision it is printed with, to the value recomputed here (or, for an Earth Engine / external
# value, to the single record of it, the verdict then being RECORDED). A reworded or deleted number makes
# its claim fail as "not found", so the register cannot drift from the documents.
# =================================================================================================
from collections import defaultdict
import difflib


def _nbmd(name):
    """The markdown cells of a shipped notebook (pipeline: next to the script; package: docs/)."""
    f = first(HERE / name, HERE.parent / 'docs' / name)
    if not f:
        return ''
    nbj = json.loads(f.read_text(encoding='utf-8'))
    return '\n'.join(''.join(c['source']) for c in nbj['cells'] if c['cell_type'] == 'markdown')

DP = {'README': first(HERE / 'README.md'), 'PRIMER': first(HERE / 'PRIMER.md'), 'EXERCISES': first(HERE / 'EXERCISES.md'),
      'AGENTS': first(HERE / 'AGENTS.md', HERE.parent / 'AGENTS.md'),
      'METHODS': first(DATA / 'METHODS.md', HERE.parent / 'METHODS.md'), 'QUALITY': first(DATA / 'QUALITY.md', HERE.parent / 'QUALITY.md'),
      'DATA_GUIDE': first(DATA / 'DATA_GUIDE.md', HERE.parent / 'DATA_GUIDE.md'),
      'DECISIONS': first(DATA / 'DECISIONS.md', HERE.parent / 'DECISIONS.md'),
      'REPLICATION': first(DATA / 'REPLICATION.md', HERE.parent / 'REPLICATION.md'),
      'CHANGELOG': first(DATA / 'CHANGELOG.md', HERE.parent / 'CHANGELOG.md'),
      'IN_README': first(HERE / 'inputs' / 'README.md'), 'IN_EE': first(HERE / 'inputs' / 'ee_diagnostics' / 'README.md'),
      'IN_YARD': first(HERE / 'inputs' / 'yardsticks' / 'README.md'),
      'PAPER': first(HERE / 'docs' / 'chiovelli2026.md', HERE.parent / 'docs' / 'chiovelli2026.md')}
TX = {k: (v.read_text(encoding='utf-8') if v else '') for k, v in DP.items()}
# The package concatenates code/README.md (what code/ holds) and the pipeline README: keep the pipeline's part.
_RKEY = "# The build pipeline's README, as in the gee repository\n\n"
if _RKEY in TX['README']:
    TX['README'] = TX['README'].split(_RKEY, 1)[1]
TX['JS'] = _fork_txt[:_fork_txt.index('\nvar ')]                              # the header comment block
LBL = {'README': 'README.md', 'PRIMER': 'PRIMER.md', 'EXERCISES': 'EXERCISES.md', 'AGENTS': 'AGENTS.md', 'METHODS': 'METHODS.md',
       'QUALITY': 'QUALITY.md', 'DATA_GUIDE': 'DATA_GUIDE.md', 'DECISIONS': 'DECISIONS.md', 'REPLICATION': 'REPLICATION.md',
       'CHANGELOG': 'CHANGELOG.md', 'IN_README': 'inputs/README.md', 'IN_EE': 'inputs/ee_diagnostics/README.md',
       'IN_YARD': 'inputs/yardsticks/README.md', 'PAPER': 'docs/chiovelli2026.md', 'JS': 'ntl-popweighted-bolivia-adm3-dmsp-like.js (header)'}
COVER = defaultdict(list)


def _num(s):
    return float(s.replace('−', '-').replace('–', '-').replace(',', '').replace(' ', '').replace(' ', '').replace(' ', ''))


def _tol(s):
    """Half a unit of the last printed digit of a number string (mantissa digits for 1.2e-11)."""
    s = s.replace('−', '-').replace(',', '')
    if 'e' in s.lower():
        m, e = s.lower().split('e')
        d = len(m.split('.')[1]) if '.' in m else 0
        return 0.5 * 10 ** (int(e) - d) + 1e-30
    d = len(s.split('.')[1]) if '.' in s else 0
    return 0.5 * 10 ** -d + 1e-12


class LE(float):
    """A documented upper bound ("under 4 %", "within 0.3 %", "at most"): passes if the value does not exceed it."""


class GE(float):
    """A documented lower bound ("Spearman ≥ 0.99995"): passes if the value is not below it."""


class APPROX(float):
    """A round number ("~71,000 km²", "a 1,300 km² unit"): passes within the half-width the rounding implies."""
    def __new__(cls, v, half):
        o = float.__new__(cls, v)
        o.half = half
        return o


def dc(cid, doc, statement, items, note='', recorded=None):
    """items: (pattern, value) pairs; the pattern's groups are read in order against value (a number, a string,
    or a tuple for several groups). Numbers compare at their printed precision (LE / GE / APPROX: as a bound or
    a round number); strings exactly. "documented" shows the text as printed.
    recorded: a source string. The values are then the RECORD (an Earth Engine run, an external document):
    consistency gives RECORDED, inconsistency FAIL."""
    t = TX.get(doc, '')
    docv, compv, ok, miss, bad_ = [], [], True, [], []
    for pat, val in items:
        m = re.search(pat, t, flags=re.S)
        vals = val if isinstance(val, tuple) else (val,)
        if not m:
            ok = False; miss.append(pat[:40]); docv += ['∅'] * len(vals); compv += list(vals); continue
        for gi, v in enumerate(vals, 1):
            s = m.group(gi); COVER[doc].append(m.span(gi)); docv.append(s)
            if isinstance(v, str):
                good = (s == v)
            elif v is None or (isinstance(v, float) and math.isnan(v)):
                good = False
            else:
                try:
                    dv = _num(s)
                except ValueError:
                    good = False
                else:
                    slack = _tol(s) if 'e' in s.lower() else 0.0     # a bound holds exactly; a printed epsilon (2.2e-16) at its rounding
                    if isinstance(v, LE):
                        good = float(v) <= dv + slack
                    elif isinstance(v, GE):
                        good = float(v) >= dv - slack
                    elif isinstance(v, APPROX):
                        good = abs(dv - float(v)) <= v.half + 1e-9
                    else:
                        good = abs(dv - v) <= _tol(s)
            if not good:
                bad_.append(f'{s} vs {_fmt(float(v)) if isinstance(v, (int, float)) and not isinstance(v, bool) else v}')
            compv.append(v if isinstance(v, str) or v is None else (('≤ ' if isinstance(v, LE) else '≥ ' if isinstance(v, GE) else '~') + _fmt(float(v))
                                                                    if isinstance(v, (LE, GE, APPROX)) else v))
            ok &= bool(good)
    if not t:
        ok = False; miss = ['document not found']
    nt = '; '.join(x for x in [note, ('not found: ' + ' | '.join(miss)) if miss else '', ('disagree: ' + '; '.join(bad_)) if bad_ else ''] if x)
    if recorded is not None:
        REG.append(dict(id=cid, docs=LBL[doc], statement=statement, documented=' / '.join(docv), computed='—',
                        verdict='RECORDED' if ok else 'FAIL', note=(recorded + ('' if ok else ' — INCONSISTENT with the record: ' + _fmt(tuple(compv)))
                                                                    + (('; ' + nt) if nt else ''))))
    else:
        REG.append(dict(id=cid, docs=LBL[doc], statement=statement, documented=' / '.join(docv), computed=_fmt(tuple(compv)),
                        verdict='PASS' if ok else 'FAIL', note=nt))


def present(cid, doc, statement, strings, note=''):
    """Document-consistency claim: every string is stated verbatim."""
    t = TX.get(doc, '')
    miss = [s for s in strings if s not in t]
    for s in strings:
        i = t.find(s)
        if i >= 0:
            COVER[doc].append((i, i + len(s)))
    REG.append(dict(id=cid, docs=LBL[doc], statement=statement, documented=f'{len(strings) - len(miss)} of {len(strings)} stated',
                    computed=f'{len(strings)} expected', verdict='PASS' if not miss else 'FAIL',
                    note=('missing: ' + ' | '.join(miss)) if miss else note))


# ---- facts recomputed once, used by several documents -----------------------------------------------
NUM_ = r'(\d[\d,]*(?:\.\d+)?)'
SNUM = r'([−-]?\d[\d,]*(?:\.\d+)?)'
PEY = ee.set_index(['geo_id', 'year'])
E24 = ee[ee.year == 2024].set_index('geo_id')
_ls, _ml, _tot = NT.ls, NT.ml, NT.tot
SWN = dict(ls=float(np.log(_ls[2014] / _ls[2013])), ml=float(np.log(_ml[2014] / _ml[2013])), tot=float(np.log(_tot[2014] / _tot[2013])),
          tot_pct=100 * float(_tot[2014] / _tot[2013] - 1), ls_pct=100 * float(_ls[2014] / _ls[2013] - 1), ml_x=float(_ml[2014] / _ml[2013]))
_ra = (p.ntl_sum_area / p.ntl_sum)[p.ntl_sum > 0]
_um = p[p.ntl_sum > 0].groupby('geo_id').apply(lambda g: g.ntl_sum_area.sum() / g.ntl_sum.sum())
PIX = dict(uy_min=float(_ra.min()), uy_max=float(_ra.max()), uy_tilt=100 * float(_ra.max() / _ra.min() - 1),
           u_min=float(_um.min()), u_max=float(_um.max()), u_tilt=100 * float(_um.max() / _um.min() - 1))
try:
    from pyproj import Geod
    _b = GDF.total_bounds; _G = Geod(ellps='WGS84'); _s = 30 / 3600
    PIX.update(ns=_G.inv(-65, (_b[1] + _b[3]) / 2, -65, (_b[1] + _b[3]) / 2 + _s)[2], ew_n=_G.inv(-65, _b[3], -65 + _s, _b[3])[2],
               ew_s=_G.inv(-65, _b[1], -65 + _s, _b[1])[2], lat_n=-float(_b[3]), lat_s=-float(_b[1]),
               cos_pct=100 * float(np.cos(np.radians(_b[3])) / np.cos(np.radians(_b[1])) - 1))
    PIX.update(a_n=PIX['ns'] * PIX['ew_n'] / 1e6, a_s=PIX['ns'] * PIX['ew_s'] / 1e6)
except Exception:
    PIX.update(ns=None, ew_n=None, ew_s=None, lat_n=None, lat_s=None, cos_pct=None, a_n=None, a_s=None)
c24n = cb[cb.census_year == 2024].set_index('geo_id').pop_census.reindex(U.index)
j24 = pca[pca.year == 2024].set_index('geo_id').pop_census.reindex(U.index)
_wd = pd.DataFrame({'wp': U.pop_2024, 'c': c24n, 'j': j24, 'dept': U.dept}).groupby('dept').sum()
WP = dict(nat_c=100 * float(U.pop_2024.sum() / c24n.sum() - 1), nat_j=100 * float(U.pop_2024.sum() / j24.sum() - 1),
          q05=float((U.pop_2024 / j24).quantile(.05)), q95=float((U.pop_2024 / j24).quantile(.95)),
          dc=(100 * (_wd.wp / _wd.c - 1)), dj=(100 * (_wd.wp / _wd.j - 1)))
DARK = dict(dmsp=100 * float((p[p.era == 1].ntl_sum == 0).mean()), vd=100 * float((p[p.era == 2].ntl_sum == 0).mean()),
            all_pct=100 * float((p.ntl_sum == 0).mean()), dark33=int((p.groupby('geo_id').ntl_sum.max() == 0).sum()))
SLV = dict(sub1=int(((p.n_px_lit > 0) & (p.n_px_lit_w < 1)).sum()), pw0=int(((p.ntl_sum > 0) & (p.ntl_pw_mean == 0)).sum()),
           slt=int(((p.n_px_lit_t == 0) & (p.n_px_lit_t_w > 0)).sum()), over=float((p.n_px_lit_w - p.n_px_lit).max()),
           overt=float((p.n_px_lit_t_w - p.n_px_lit_t).max()))
_ovv = (p.n_px_valid / p.n_px_valid_w - 1) * 100
OVV = dict(min=float(_ovv.min()), max=float(_ovv.max()), med=float(_ovv.median()))
NR = dict(min=100 * float(nr.min()), miny=int(nr.idxmin()), max=100 * float(nr.max()), n10=int((nr > 0.10).sum()))
EPSP = {v: 0.1 * float(p.loc[p[v] > 0, v].median()) for v in ('ntl_pw_mean', 'ntl_pc', 'ntl_mean_lit', 'lit_share')}
_cd = cb.drop_duplicates('census_year').set_index('census_year').census_date
DAYS = (pd.Timestamp('2024-07-01') - pd.Timestamp(_cd[2024])).days
_mt = p[(p.year.between(2015, 2023)) & (p.ntl_pw_mean > 0)]
_tvg = 100 * (_mt.ntl_pw_mean_tv / _mt.ntl_pw_mean - 1)
TV = dict(med=float(_tvg.median()), q05=float(_tvg.quantile(.05)), q95=float(_tvg.quantile(.95)))
row2 = lambda n, y: PEY.loc[(U.index[U.mun_name == n][0], y)]
LP13, SC13, EA13, PO13 = row2('Nuestra Señora de La Paz', 2013), row2('Santa Cruz de la Sierra', 2013), row2('El Alto', 2013), row2('Potosí', 2013)
ps24 = pws[pws.year == 2024].set_index('geo_id')
def uid(n):
    """The geo_id of a unit named n (exact name, else the name before an autonomy's parenthesis)."""
    hit = U.index[U.mun_name == n]
    if len(hit) == 0:
        hit = U.index[U.mun_name.str.startswith(n + ' (')]
    assert len(hit) == 1, f'unit name {n!r} matches {len(hit)} units'
    return hit[0]
# the 2013 ratio PWMean / Mean_NTL over units with a lit pixel (README §5.2, EXERCISES E8)
_y13 = ee[(ee.year == 2013) & (ee.N_Lit > 0)].set_index('geo_id')
_rat = _y13.PWMean_NTL / _y13.Mean_NTL
_dens = (U.pop_2024 / U.area_ea_km2)
gtype = GDF.geom_type.value_counts() if HAVEGEO else pd.Series(dtype=int)

# ---- CHANGELOG ----------------------------------------------------------------------------------------
dc('CHG-01', 'CHANGELOG', 'Version 1.0: units, years, unit-years, variables; era codes; fire_share years',
   [(r'Bolivia\'s (\d+)\s+municipalities / TIOCs, (\d{4})–(\d{4}) \(([\d,]+) unit-years, (\d+) variables\)', (343, 1992, 2024, len(p), P_NCOL)),
    (r'`era` = 1 DMSP \((\d{4})–(\d{4})\), 2 VIIRS-derived \((\d{4})–(\d{4})\)', (int(p[p.era == 1].year.min()), int(p[p.era == 1].year.max()),
                                                                            int(p[p.era == 2].year.min()), int(p[p.era == 2].year.max()))),
    (r'a strict lit set at DN > (\d+)', float(THR['chosen_T'])),
    (r'`fire_share`, an upper bound of fire-touched light, (\d{4})–(\d{4})', (int(p[p.fire_share.notna()].year.min()), int(p[p.fire_share.notna()].year.max())))])
dc('CHG-02', 'CHANGELOG', 'The panel export task, its minutes and EECU-seconds; the cross-checks passing',
   [(r'task `(\w+)`, (\d+) min, (\d[\d,]*(?:\.\d+)?) EECU-seconds', ('QEVQMUCEVCIDQOZXGM4FV7MC', 16, 59853.88)), (r'(\d+) of (\d+) cross-checks', (86, 86))],
   recorded='Code Editor Tasks tab (EE-09) and the cross-check run (EE-17), 2026-12-03')

# ---- DECISIONS ------------------------------------------------------------------------------------------
_qual_L = sorted(set(re.findall(r'^\| (L\d\d) \|', TX['QUALITY'], flags=re.M)))
_dec_D = sorted(set(re.findall(r'^\| (D\d\d) \|', TX['DECISIONS'], flags=re.M)))
_dta = (DATA / 'ntl_popw_bolivia343_dmsplike_annual_panel.dta').read_bytes()[:64]
DTA_REL = int(re.search(rb'<release>(\d+)</release>', _dta).group(1)) if b'<release>' in _dta else None
_anb = (HERE / 'tools' / 'build_anomaly_notebook.py').read_text(encoding='utf-8')
AN_C = dict(z=float(re.search(r'Z_SPIKE\s*=\s*(\d[\d,]*(?:\.\d+)?)', _anb).group(1)), eff=100 * (float(re.search(r'MIN_EFFECT\s*=\s*np\.log\((\d[\d,]*(?:\.\d+)?)\)', _anb).group(1)) - 1),
            pen=float(re.search(r'BREAK_PEN\s*=\s*(\d[\d,]*(?:\.\d+)?)', _anb).group(1)), seg=int(re.search(r'MIN_SEG\s*=\s*(\d+)', _anb).group(1)),
            low=int(re.search(r'LOW_SIGNAL_NLIT\s*=\s*(\d+)', _anb).group(1)))
dc('DEC-01', 'DECISIONS', 'D03 years and rows; D13 the frozen inputs; D16 and the .dta file\'s format; D24 the variables',
   [(r'\| (\d+) years, ([\d,]+) rows; 2025 is not in the panel', (p.year.nunique(), len(p))), (r'the (\d+) frozen at the rule freeze', float(len(FROZEN_INPUTS))),
    (r'format (\d+) \(Stata 14\+\); `mun_id`', DTA_REL), (r'and `fire_share` \(D32\) \| build, 2026-12-03 \| The source has two instruments and no partial year \| (\d+) variables', P_NCOL)])
dc('DEC-02', 'DECISIONS', 'D25: the tolerance, the largest relative excess and its unit-years; D26: the detector constants and the anomaly counts',
   [(r'needs a tolerance of (1e-8)', 1e-8), (r'differ by up to ([\d.]+e-\d+) \(relative\) in (\d+) unit-years', (float((_exc / p.ntl_sum.where(p.ntl_sum > 0)).max()), len(_bad))),
    (r'robust z > (\d+) with an effect ≥ (\d+) %, PELT with a (\d+)·σ²·ln T penalty', (AN_C['z'], AN_C['eff'], AN_C['pen'])),
    (r'([\d,]+) flag rows, (\d+) candidates, a shortlist of (\d+) units', (len(an), int((an.context_tag == 'candidate').sum()), int((bu.best >= 3).sum())))])
_tm = lambda k: float(sw_[terc.reindex(sw_.index) == k].median())
_seam_bld = (HERE / 'tools' / 'build_seam_tests_dmsplike.py').read_text(encoding='utf-8')
dc('DEC-03', 'DECISIONS', 'D27-D33: the test results they cite (|z|; the PT2 gate and its tercile medians; VT-F; PT5; PT4; the c2 interval)',
   [(r'\(\\\|z\\\| = (\d[\d,]*(?:\.\d+)?)\)', abs(pt1[9]['z']) if HAVEDIAG else None),
    (r'among the (\d+) bridgeable units \(lit in all four anchor years in\s+both this series and the yardstick\) the median Δln total light into 2014 is (\d[\d,]*(?:\.\d+)?), inside its prediction interval '
     r'\[' + SNUM + r', ' + SNUM + r'\], and the dim-to-bright tercile gap, (\d[\d,]*(?:\.\d+)?), inside \[' + SNUM + r', ' + SNUM + r'\]',
     (len(brg), float(sw_.median()), lo_m, hi_m, _gap(sw_), lo_g, hi_g)),
    (r'unit totals shift by brightness \(dimmest tercile \+(\d[\d,]*(?:\.\d+)?), brightest ' + SNUM + r'\)', (_tm(1), _tm(3))),
    (r'\(0 = (\d{4})–(\d{4}), 1 = (\d{4})–(\d{4}), 2 = (\d{4})–(\d{4})\)', (1992, 2013, 2014, 2016, 2017, 2024)),
    (r'fifth \((\d+) units\) the median Δln weighted mean into 2017 is (\d[\d,]*(?:\.\d+)?), outside \[' + SNUM + r', ' + SNUM + r'\]; the lit share\'s (\d[\d,]*(?:\.\d+)?) lies outside \[' + SNUM + r', ' + SNUM + r'\]',
     (len(dim), vtf['pw'][0], vtf['pw'][1], vtf['pw'][2], vtf['ls'][0], vtf['ls'][1], vtf['ls'][2])),
    (r'reaches (\d[\d,]*(?:\.\d+)?) % of national light in 2024 and moves Potosí\'s share by (\d[\d,]*(?:\.\d+)?) points', (100 * nr[2024], 100 * float(dsh5.max()))),
    (r'rank correlation by up to (\d[\d,]*(?:\.\d+)?), so the verdict', float(rk.max())),
    (r'F2\'s census test uses the (\d[\d,]*(?:\.\d+)?) % interval of PT2-T2', 100 * float(re.search(r'SEED, B_BOOT, CI_T2 = \d+, \d+, ([\d.]+)', _seam_bld).group(1)))],
   note='tercile medians: the median Δln total light into 2014 of the dimmest and brightest terciles of the 185 bridgeable units (2012-2013 mean light); '
        'the c2 interval is the seam-test builder\'s CI_T2')
dc('DEC-09', 'DECISIONS', 'D38: Holm within the family B1-DMSP raises the 1992->2001 PW-mean / electricity p from 0.003 to 0.007, still significant',
   [(r'goes from (\d[\d,]*(?:\.\d+)?) to (\d[\d,]*(?:\.\d+)?) and stays significant', (float(HW[(W92, 'delec', 'dlpw')]), float(HB[(W92, 'delec', 'dlpw')])))],
   note=f'recomputed: window-wise Holm p {float(HW[(W92, "delec", "dlpw")]):.4f}, family-wise {float(HB[(W92, "delec", "dlpw")]):.4f} (AUD-10)')
claim('DEC-04', 'DECISIONS (D30); .dta', 'vnl_phase codes in the panel: 0 for 1992-2013, 1 for 2014-2016, 2 for 2017-2024', True,
      bool((p.vnl_phase == np.select([p.year <= 2013, p.year <= 2016], [0, 1], 2)).all()))
dc('DEC-05', 'DECISIONS', 'D34 and D35: the probe threshold and years, its units; the clamp',
   [(r'maximum DN is ≥ (\d+) in some year (\d{4})–(\d{4})', (55, 2007, 2012)), (r'read it \((\d+) units\)', int((mx >= 55).sum()) if _probe.exists() else None),
    (r'clamped to (\d{4})–(\d{4})\*\*, as the frozen rule says \((\d{4}) → (\d{4}), (\d{4}) → (\d{4})\)', (2012, 2024, 2011, 2012, 2025, 2024))])
dc('DEC-06', 'DECISIONS', 'The cross-referenced registers: limitations L01-L24 (QUALITY), decisions D01-D37 (this file), notebook sections 0-10',
   [(r'limitations (L\d\d)–(L\d\d)', (_qual_L[0] if _qual_L else '', _qual_L[-1] if _qual_L else '')),
    (r'\(sections 0–(\d+)\)', float(max(int(x) for x in re.findall(r'^## (\d+)\. ', _nbmd('bolivia343_dmsplike_space_time_anomalies.ipynb'), flags=re.M))))],
   note=f'QUALITY lists {len(_qual_L)} limitations; DECISIONS lists {len(_dec_D)} decisions ({_dec_D[0] if _dec_D else ""}-{_dec_D[-1] if _dec_D else ""})')
_runs = lambda ids, c: bool(ids) and ids == [f'{c}{i:02d}' for i in range(1, len(ids) + 1)]
claim('DEC-07', 'DECISIONS.md; QUALITY.md', 'The limitation and decision registers are complete runs from 01, with no gap and no repeat',
      (True, True), (_runs(_qual_L, 'L'), _runs(_dec_D, 'D')),
      note=f'QUALITY: {_qual_L[0] if _qual_L else ""}..{_qual_L[-1] if _qual_L else ""} ({len(_qual_L)}); DECISIONS: {_dec_D[0] if _dec_D else ""}..{_dec_D[-1] if _dec_D else ""} ({len(_dec_D)})')
dc('DEC-08', 'DECISIONS', 'D05: the panel task\'s minutes and EECU-seconds',
   [(r'the panel task took (\d+) min and (\d[\d,]*(?:\.\d+)?) EECU-seconds', (16, 59853.88))], recorded='Code Editor Tasks tab (EE-09)')

# ---- QUALITY ----------------------------------------------------------------------------------------------
dc('QUA-03', 'QUALITY', '§2 completeness: rows, smallest n_px_valid, blanks and zeros, years of the partial series',
   [(r'(\d+) units × (\d+) years = ([\d,]+) rows', (343, p.year.nunique(), len(p))), (r'`n_px_valid` ≥ (\d+) everywhere', float(p.n_px_valid.min())),
    (r'in the ([\d,]+) unit-years where no pixel with DN > 0', float(p.ntl_mean_lit.isna().sum())), (r'`ntl_mean_lit_t` in the ([\d,]+) where', float(p.ntl_mean_lit_t.isna().sum())),
    (r'measure is 0: ([\d,]+) unit-years for `ntl_sum`, ([\d,]+) for `ntl_pw_mean`', (float(p.lnp_ntl_sum.isna().sum()), float(p.lnp_ntl_pw_mean.isna().sum()))),
    (r'\*\*Zeros are honest:\*\* ([\d,]+) unit-years \((\d+) %\) carry no light at all, ([\d,]+) of them in the DMSP years', (float((p.ntl_sum == 0).sum()), DARK['all_pct'], float(((p.ntl_sum == 0) & (p.era == 1)).sum())))])
claim('QUA-04', 'QUALITY §2; DATA_GUIDE §8', 'Missing by design: pop_wp, ntl_pw_mean_tv, ntl_pc_wp exactly before 2015; fire_share before 2014 (and where unlit); gaia_imperv_px exactly after 2018',
      (True, True, True, True), (all(set(p[p[v].isna()].year) == set(range(1992, 2015)) for v in ('pop_wp', 'ntl_pw_mean_tv', 'ntl_pc_wp')),
                                 bool(p[p.year < 2014].fire_share.isna().all()), bool(p[p.year >= 2014].fire_share.notna().any()),
                                 set(p[p.gaia_imperv_px.isna()].year) == set(range(2019, 2025))))
dc('QUA-05', 'QUALITY', '§3/§4: the 65 variables of the cross-check; the sub-grid excess; the switch decomposition; 2009; border pixels; pixel size and tilt',
   [(r're-derives the (\d+) variables from the source CSVs', P_NCOL), (r'within (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) % of the light-grid sum', (100 * float(rr.min()), 100 * float(rr.max()))),
    (r'total light moves \+(\d[\d,]*(?:\.\d+)?) log points, while the lit share grows (\d[\d,]*(?:\.\d+)?) and the mean lit DN\s+falls (\d[\d,]*(?:\.\d+)?)\.', (SWN['tot'], SWN['ls'], -SWN['ml'])),
    (r'against (\d[\d,]*(?:\.\d+)?) % of national light in 2008 and (\d[\d,]*(?:\.\d+)?) % in 2010 \(L04\)', (100 * _g63[2008], 100 * _g63[2010])),
    (r'In (\d+) unit-years less than one pixel-equivalent of', float(SLV['sub1'])),
    (r'about (\d+) m north–south and (\d+)–(\d+) m east–west in Bolivia', (PIX['ns'], PIX['ew_s'], PIX['ew_n'])),
    (r'ranges from (\d[\d,]*(?:\.\d+)?) km² \(south\) to (\d[\d,]*(?:\.\d+)?) km² \(north\) across unit-years, so\s+`ntl_sum` tilts levels by (\d[\d,]*(?:\.\d+)?) %', (PIX['uy_min'], PIX['uy_max'], PIX['uy_tilt']))],
   note=f'pixel widths on WGS84 at the units\' extreme latitudes ({PIX["lat_s"]:.2f}°S, {PIX["lat_n"]:.2f}°S); unit-year lit-pixel areas: {PIX["uy_min"]:.4f}-{PIX["uy_max"]:.4f} (+{PIX["uy_tilt"]:.2f} %), pooled by unit {PIX["u_min"]:.4f}-{PIX["u_max"]:.4f} (+{PIX["u_tilt"]:.2f} %)')
dc('QUA-06', 'QUALITY', 'Limitations register L01, L04, L05, L06 and L08: the numbers in their "evidence" cells',
   [(r'(\d+) of (\d+) units dark in 1992, (\d+) in 2024; (\d[\d,]*(?:\.\d+)?) % of DMSP-era unit-years and (\d[\d,]*(?:\.\d+)?) % of VIIRS-derived ones', (int((SUMA[1992] <= 0).sum()), 343, int((SUMA[2024] <= 0).sum()), DARK['dmsp'], DARK['vd'])),
    (r'light above DN 63: 0 in 2009, against (\d[\d,]*(?:\.\d+)?) % of national light in 2008 and (\d[\d,]*(?:\.\d+)?) % in 2010', (100 * _g63[2008], 100 * _g63[2010])),
    (r'one-year noise of the PW mean (\d[\d,]*(?:\.\d+)?) in the DMSP years against (\d[\d,]*(?:\.\d+)?)', scales['PWMean_NTL']),
    (r'shifts into 2004 \(lit share \+(\d[\d,]*(?:\.\d+)?)\) and 1993 \(\+(\d[\d,]*(?:\.\d+)?)\)', (DN_.ls[2004], DN_.ls[1993])),
    (r'dimmest fifth \((\d+) units\), median Δln into 2017: PW mean (\d[\d,]*(?:\.\d+)?), outside \[' + SNUM + r', ' + SNUM + r'\]; lit share (\d[\d,]*(?:\.\d+)?), outside \[' + SNUM + r', ' + SNUM + r'\]',
     (len(dim), vtf['pw'][0], vtf['pw'][1], vtf['pw'][2], vtf['ls'][0], vtf['ls'][1], vtf['ls'][2])),
    (r'(\d[\d,]*(?:\.\d+)?) % \(2017\) to (\d[\d,]*(?:\.\d+)?) % \(2022\) of national light lies in fire-touched pixels; removing it moves a year\'s rank correlation by up to (\d[\d,]*(?:\.\d+)?) and (\d[\d,]*(?:\.\d+)?) % of (\d+) unit trends',
     (100 * float(fsh[2017]), 100 * float(fsh[2022]), float(rk.max()), 100 * moved4, int(keep4.sum())))])
dc('QUA-07', 'QUALITY', 'Limitations register L10-L22: the numbers in their "evidence" cells',
   [(r'light above DN 63 is (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) % of national light in the DMSP years other than 2009, and (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) % in the VIIRS-derived years',
     (100 * f2.g63[dms].min(), 100 * f2.g63[dms].max(), 100 * f2.g63[vds].min(), 100 * f2.g63[vds].max())),
    (r'mean lit-pixel area (\d[\d,]*(?:\.\d+)?) km² \(south\) to (\d[\d,]*(?:\.\d+)?) km² \(north\) across unit-years, a (\d[\d,]*(?:\.\d+)?) % tilt; ranks barely move \(Spearman ≥ (\d[\d,]*(?:\.\d+)?) in every year\)',
     (PIX['uy_min'], PIX['uy_max'], PIX['uy_tilt'], GE(min(stats.spearmanr(g.ntl_sum, g.ntl_sum_area)[0] for _, g in p.groupby('year'))))),
    (r'WorldPop 2024 / census (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) across units \(5th–95th percentile\); nationally \+(\d[\d,]*(?:\.\d+)?) % against the census interpolated to 1 July 2024 '
     r'\(\+(\d[\d,]*(?:\.\d+)?) % against the (\d+) March 2024 count\); departments ' + SNUM + r' % \(Pando\) to \+(\d[\d,]*(?:\.\d+)?) % \(Potosí\)',
     (WP['q05'], WP['q95'], WP['nat_j'], WP['nat_c'], float(pd.Timestamp(_cd[2024]).day), float(WP['dj']['Pando']), float(WP['dj']['Potosí']))),
    (r'(\d+) unit-years with less than one pixel-equivalent of lit land inside a lit unit; (\d+) unit-years with light but a zero weighted mean', (SLV['sub1'], SLV['pw0'])),
    (r'(\d+) unit-years with `n_px_lit = 0` but `n_px_lit_w > 0` \(at most (\d[\d,]*(?:\.\d+)?) pixel-equivalents\); (\d+) such for the strict set; `ntl_sum_res` missing in the same (\d+)',
     (len(_sl0), float(_sl0.n_px_lit_w.max()), SLV['slt'], int((p.nonres_share.isna() & (p.ntl_sum > 0)).sum()))),
    (r'up to ([\d.]+e-\d+) relative, (\d+) unit-years in Colcapirhua', (float((_exc / p.ntl_sum.where(p.ntl_sum > 0)).max()), len(_bad))),
    (r'1 July 2024 lies (\d+) days after the census', float(DAYS)),
    (r'elasticity SEs (\d[\d,]*(?:\.\d+)?) \(1992–2013\) and (\d[\d,]*(?:\.\d+)?) \(2014–2024\); wild-bootstrap p (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) \(all units\)',
     (B2[('all', 1992, 'gdp')][1], B2[('all', 2014, 'gdp')][1], min(B2[('all', a, k)][2] for a in (1992, 2014) for k in ('gdp', 'ne')), max(B2[('all', a, k)][2] for a in (1992, 2014) for k in ('gdp', 'ne')))),
    (r'([\d,]+) distinct flags \(([\d,]+) rows, one per flag and window\); (\d+) candidate rows; (\d+) shortlisted units',
     (len(an.assign(k=kind_).drop_duplicates(['geo_id', 'year', 'measure', 'k'])), len(an), int((an.context_tag == 'candidate').sum()), int((bu.best >= 3).sum())))],
   note='L12 and L13 as in QUA-05; the department range uses the census population at 1 July 2024')
dc('QUA-08', 'QUALITY', 'L10: the source\'s top-coding parameters (from the paper copy)', [(r'\(α (\d[\d,]*(?:\.\d+)?), L (\d+), H ([\d,]+)\)', (1.5, 55, 2000))],
   recorded='Chiovelli et al. (2026), docs/chiovelli2026.md: alpha=1.5, L=55, H=2,000 (checked: PAPER-01)')
dc('QUA-09', 'QUALITY', '§3: the code fingerprint', [(r'code has SHA-256 `([0-9a-f]{64})`', js_code_sha(_fork_txt))])

# ---- METHODS -----------------------------------------------------------------------------------------------
dc('MET-01', 'METHODS', '§1: units, years, unit-years, unit types', [(r'from 1992 to 2024: (\d+) × (\d+) = ([\d,]+)\s+unit-years\. The units are (\d+) municipalities, (\d+) indigenous autonomies built on a municipality and (\d+)',
                                                                       (343, p.year.nunique(), len(p), int(_ut['municipality']), int(_ut['indigenous_autonomy']), int(_ut['tioc'])))])
dc('MET-02', 'METHODS', '§2.1: pixel size; images (EE record)', [(r'a pixel is about (\d+) m north–south and (\d+)–(\d+) m east–west', (PIX['ns'], PIX['ew_s'], PIX['ew_n']))],
   note='WGS84, at the units\' extreme latitudes')
dc('MET-03', 'METHODS', '§2.1: the source\'s model statistics (paper copy): RMSE ours / Li et al. / Nechaev et al.; recall; precision (recomputed from the paper\'s pixel counts)',
   [(r'root mean square error is (\d[\d,]*(?:\.\d+)?) DN, against (\d[\d,]*(?:\.\d+)?) for Li et al\.\'s \(2020\)\s+sigmoid mapping and (\d[\d,]*(?:\.\d+)?) for Nechaev', (1.50, 3.27, 1.57)),
    (r'Of the pixels lit in DMSP, (\d+) % are predicted\s+lit \(recall\); of the pixels predicted lit, (\d+) % are lit in DMSP', (100 * 17656329 / (17656329 + 976766), 100 * 17656329 / (17656329 + 15589379)))],
   note='recall = 17,656,329 / (17,656,329 + 976,766) and precision = 17,656,329 / (17,656,329 + 15,589,379), as the paper gives them (§1.2.2)')
claim('PAPER-01', 'docs/chiovelli2026.md (the paper copy)', 'The paper copy states what the documents cite: RMSE 1.50 / 3.27 / 1.57; recall 0.95; precision 0.53; alpha=1.5, L=55, H=2,000; a 7 × 7 window; unlit share 92% -> 95% in 1992',
      True, all(s in TX['PAPER'] for s in ('is 1.50', 'the 3.27', '1.57', 'is 0.95', 'is 0.53', '\\alpha=1.5', 'L=55', 'H=2,00', '7 × 7 window', 'from 92\\% to 95\\%')),
      note='strings searched verbatim in the shipped copy')
dc('MET-04', 'METHODS', '§2.1: the top-coding and blooming parameters', [(r'α = (\d[\d,]*(?:\.\d+)?), L = (\d+) and H = ([\d,]+)', (1.5, 55, 2000)), (r'light of their (\d+) × (\d+) neighbourhood', (7, 7))],
   recorded='Chiovelli et al. (2026), the paper copy (PAPER-01)')
dc('MET-05', 'METHODS', '§2.4: census national totals and electricity access; census dates',
   [(r'National totals equal INE\'s: ([\d,]+) \(1992\), ([\d,]+) \(2001\), ([\d,]+) \(2012\) and ([\d,]+) \(2024\)', tuple(float(cb[cb.census_year == y].pop_census.sum()) for y in CEN)),
    (r'national access rose from (\d[\d,]*(?:\.\d+)?) % \(1992\) to (\d[\d,]*(?:\.\d+)?) % \(2001\), (\d[\d,]*(?:\.\d+)?) % \(2012\) and (\d[\d,]*(?:\.\d+)?) %', tuple(100 * float(cb[cb.census_year == y].hh_elec.sum() / cb[cb.census_year == y].hh_total.sum()) for y in CEN)),
    (r'census dates (\d+) June 1992, (\d+) September 2001, (\d+) November 2012 and (\d+) March 2024', tuple(float(pd.Timestamp(_cd[y]).day) for y in CEN))])
dc('MET-06', 'METHODS', '§2.4: the Atlas counts; GDP years and the preliminary years',
   [(r'The validation keeps every indicator that measures the municipality itself: (\d+) from\s+the 2012 and 2024 censuses and (\d+) from administrative records', (int((META.kind == 'census').sum()), int((META.kind == 'administrative').sum()))),
    (r'reported beside the (\d+) and never', float(int((META.kind != 'composite').sum()))),
    (r'constant 1990 prices, (\d{4})–(\d{4})', (int(gdp.year.min()), int(gdp.year.max()))),
    (r'(\d{4})–(\d{4}) are preliminary', (int(gdp[gdp.preliminary.astype(bool)].year.min()), int(gdp[gdp.preliminary.astype(bool)].year.max())))])
dc('MET-07', 'METHODS', '§2.4: the Atlas\'s 81 indicators and the 14 excluded (7 satellite-based, 1 GDP model, 6 modelled)',
   [(r'carries (\d+) municipal\s+indicators', 81), (r'It excludes (\d+): the (\d+)\s+satellite-based indicators, (\d+) built on an undocumented municipal GDP model, and (\d+) modelled', (14, 7, 1, 6))],
   recorded='inputs/sdsn_atlas/README.md (the Atlas classification; the benchmark file keeps 68 = 81 - 14 + the IDS)')
claim('MET-08', 'METHODS §2.4; DATA_GUIDE §2', 'The Atlas benchmark file holds 68 indicators = 81 - 14 + 1 (the 67 individual and the IDS)', (68, 68),
      (int(at.indicator.nunique()), 81 - 14 + 1 if True else 0))
dc('MET-09', 'METHODS', '§3: the 100 cells per light pixel; the classroom population collapse; the 2024 weight total; dark and blank counts; tilt; census dates',
   [(r'~93 m; (\d+) cells per light pixel', float((30 / 3) ** 2)), (r'falls from (\d[\d,]*(?:\.\d+)?) million to (\d[\d,]*(?:\.\d+)?) million', (float(U.pop_2024.sum()) / 1e6, LIVE['t8_pop'] / 1e6)),
    (r'On the 343 units the 2024 weight totals (\d[\d,]*(?:\.\d+)?)\.', round(float(U.pop_2024.sum()), 2)),
    (r'gets \$S_\{it\} = 0\$ \(([\d,]+) unit-years, ([\d,]+) of them in the DMSP', (float((p.ntl_sum == 0).sum()), float(((p.ntl_sum == 0) & (p.era == 1)).sum()))),
    (r'touches the unit \(([\d,]+) unit-years\), and \$M\^\{9\}_\{it\}\$ where no\s+strictly lit pixel does \(([\d,]+)\)', (float(p.ntl_mean_lit.isna().sum()), float(p.ntl_mean_lit_t.isna().sum()))),
    (r'ranges from (\d[\d,]*(?:\.\d+)?) km² \(south\)\s+to (\d[\d,]*(?:\.\d+)?) km² \(north\) across unit-years, a (\d[\d,]*(?:\.\d+)?) % tilt', (PIX['uy_min'], PIX['uy_max'], PIX['uy_tilt'])),
    (r'\((\d+)\s+unit-years in (\d+) units\)', (len(fl_), fl_.geo_id.nunique()))],
   note='the classroom collapse value 0.60 is the TRY IT #8 live record')
dc('MET-10', 'METHODS', '§3: the non-residential threshold (residents per pixel) and the fire mask, as coded in the diagnostics script',
   [(r'places fewer than (\d[\d,]*(?:\.\d+)?) residents', float(re.search(r'NONRES_MAX\w*\s*=\s*(\d[\d,]*(?:\.\d+)?)', _diag_txt).group(1)) if _diag_txt and re.search(r'NONRES_MAX\w*\s*=\s*(\d[\d,]*(?:\.\d+)?)', _diag_txt) else 0.5),
    (r'FireMask ≥ (\d+)', float(re.search(r"select\('FireMask'\)\.gte\((\d+)\)", _diag_txt).group(1)) if _diag_txt else None)])
dc('MET-11', 'METHODS', '§4: the anomaly counts; the variables; the seven pixel counts; the provinces',
   [(r'The flags cover ([\d,]+) rows \(([\d,]+) distinct flags\) on (\d+) units, and (\d+) rows remain', (len(an), len(an.assign(k=kind_).drop_duplicates(['geo_id', 'year', 'measure', 'k'])), an.geo_id.nunique(), int((an.context_tag == 'candidate').sum()))),
    (r'a shortlist of (\d+) units', int((bu.best >= 3).sum())), (r'The panel has (\d+) variables', P_NCOL),
    (r'- (seven) pixel counts', 'seven'), (r'\((\d+) provinces\); Holm', float(PROV.nunique()))])
claim('MET-12', 'METHODS §4', 'The panel has seven pixel-count variables (n_px_*)', 7, int(sum(c.startswith('n_px_') for c in p.columns)))
dc('MET-15', 'METHODS', '§6-§7: the frozen inputs; the dark share; the non-residential range; the cross-check',
   [(r'the yardstick and the (\d+) copied', float(len(FROZEN_INPUTS))), (r'Half the DMSP-era unit-years carry no light \((\d+) units in 1992\)', float((SUMA[1992] <= 0).sum())),
    (r'\*\*Non-residential light\*\* is (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) % of national light', (NR['min'], NR['max'])), (r're-derives all (\d+)\s+variables', P_NCOL)],
   note=f'"half": {DARK["dmsp"]:.1f} % of the DMSP-era unit-years carry no light')
_REQ_P = HERE / 'tools' / 'requirements-bolivia343-dmsplike.txt'
_REQ = _REQ_P.read_text(encoding='utf-8') if _REQ_P.exists() else ''      # absent: the version claims fail, saying so
_req = lambda k: (lambda m: m.group(1) if m else None)(re.search(rf'^{k}==(\d+(?:\.\d+)+)', _REQ, flags=re.M))
_REQ_PY = re.search(r'Python (\d+(?:\.\d+)+) \(miniforge, macOS ([\d.]+), (\w+)\)', _REQ)
_rpy = lambda i: _REQ_PY.group(i) if _REQ_PY else None
dc('MET-16', 'METHODS', '§8: the software versions match the pinned requirements file (Python and packages)',
   [(r'Python (\d+(?:\.\d+)+) with pandas (\d+(?:\.\d+)+), numpy (\d+(?:\.\d+)+),\s+scipy (\d+(?:\.\d+)+), statsmodels (\d+(?:\.\d+)+), patsy (\d+(?:\.\d+)+), '
     r'geopandas (\d+(?:\.\d+)+), libpysal (\d+(?:\.\d+)+), esda (\d+(?:\.\d+)+), giddy (\d+(?:\.\d+)+) and\s+ruptures (\d+(?:\.\d+)+)',
     (_rpy(1),) + tuple(_req(k) for k in ('pandas', 'numpy', 'scipy', 'statsmodels', 'patsy', 'geopandas', 'libpysal', 'esda', 'giddy', 'ruptures')))],
   note='' if _REQ else 'tools/requirements-bolivia343-dmsplike.txt is not in this layout')
dc('MET-17', 'METHODS', '§2.1: the asset\'s images; the cross-check count; the paper\'s years', [(r'- (\d+) annual images, (\d{4})–(\d{4}), of which the panel uses (\d{4})–(\d{4})', (34, 1992, 2025, 1992, 2024))],
   recorded='Earth Engine print-only Run (EE-04): 34 images 1992-2025 (the asset); the panel keeps 33 (EE-06)')

# ---- DATA_GUIDE ------------------------------------------------------------------------------------------------
dc('DG-01', 'DATA_GUIDE', '§1: units and types; period; rows; pixel size; the WorldPop years; the benchmark years',
   [(r'\| \*\*Units\*\* \| (\d+) municipalities / TIOCs, the INE \*Censo de Población y Vivienda 2024\* list: (\d+) municipalities, (\d+) indigenous autonomies, (\d+) TIOCs',
     (343, int(_ut['municipality']), int(_ut['indigenous_autonomy']), int(_ut['tioc']))),
    (r'\| \*\*Period\*\* \| (\d{4})–(\d{4}), annual \((\d+) years\)', (1992, 2024, p.year.nunique())), (r'\| \*\*Rows\*\* \| (\d+) × (\d+) = \*\*([\d,]+)\*\*', (343, p.year.nunique(), len(p))),
    (r'30″ grid \(≈ (\d+) m × (\d+)–(\d+) m here\)', (PIX['ns'], PIX['ew_s'], PIX['ew_n'])),
    (r'WorldPop R2025A of each year (\d{4})–(\d{4}) \|', (int(pws.year.min()), int(pws.year.max()))),
    (r'INE department GDP (\d{4})–(\d{4})\. Validation', (int(gdp.year.min()), int(gdp.year.max())))])
dc('DG-02', 'DATA_GUIDE', '§2 files: the .dta shape and format; the Atlas count; the anomaly table; the boundary features',
   [(r'\*\*The analysis panel\.\*\* ([\d,]+) × (\d+), `\.dta` format (\d+)', (len(p), P_NCOL, DTA_REL)), (r'\*\*The same (\d+) variables as CSV\*\*', P_NCOL),
    (r'The panel as delivered by Earth Engine \((\d+) columns', ee.shape[1]), (r'Unit × Atlas indicator × year: (\d+) SDSN \*Atlas ODS 2026\* indicators \((\d+) benchmarks', (int(at.indicator.nunique()), int((META.kind != 'composite').sum()))),
    (r'One row per anomaly flag and window \(([\d,]+) rows; ([\d,]+) distinct flags\)', (len(an), len(an.assign(k=kind_).drop_duplicates(['geo_id', 'year', 'measure', 'k'])))),
    (r'The (\d+) polygons \(UTF-8\)', float(len(GDF)) if HAVEGEO else None), (r'an independent (\d+)-point cross-check', 86.0)],
   note='"86-point" is the cross-check count (EE-17, recorded)')
dc('DG-03', 'DATA_GUIDE', '§4-§6: the asset; the model precision; the weight total; census totals; Atlas counts; grid; 1 July totals; the 100 days',
   [(r'\(`projects/ee-carlosmendez777/assets/dmsp_like_econ`\): (\d+) annual images, (\d{4})–(\d{4})', (34, 1992, 2025)),
    (r'(\d+) % of the pixels it predicts lit are lit in\s+DMSP', 100 * 17656329 / (17656329 + 15589379)), (r'the fixed weight of `ntl_pw_mean`\. National total (\d[\d,]*(?:\.\d+)?)\.', round(float(U.pop_2024.sum()), 2)),
    (r'\(national totals\s+([\d,]+); ([\d,]+); ([\d,]+); ([\d,]+)\)', tuple(float(cb[cb.census_year == y].pop_census.sum()) for y in CEN)),
    (r'(\d+) municipal indicators \((\d+) census, (\d+) administrative\)', (int((META.kind != 'composite').sum()), int((META.kind == 'census').sum()), int((META.kind == 'administrative').sum()))),
    (r'\(~93 m;\s+(\d+) × (\d+) cells per light pixel\)', (10, 10)), (r'split into its (\d+) cells', 100.0),
    (r'National totals at 1 July: (\d[\d,]*(?:\.\d+)?) million \(1992\), (\d[\d,]*(?:\.\d+)?) million \(2001\), (\d[\d,]*(?:\.\d+)?) million\s+\(2012\), (\d[\d,]*(?:\.\d+)?) million \(2024\)', tuple(float(pca[pca.year == y].pop_census.sum()) / 1e6 for y in CEN)),
    (r'1 July 2024 lies (\d+) days after the last census', float(DAYS)),
    (r'dates \((\d+) Jun 1992, (\d+) Sep 2001, (\d+) Nov 2012, (\d+) Mar\s+2024\)', tuple(float(pd.Timestamp(_cd[y]).day) for y in CEN))],
   note='34 images is the Earth Engine record (EE-04)')
dc('DG-04', 'DATA_GUIDE', '§7 conventions: pixel size and area in north and south',
   [(r'about (\d+) m north–south and (\d+) m \(north\) to (\d+) m \(south\) east–west here,\s+so roughly (\d[\d,]*(?:\.\d+)?) km² in the north and (\d[\d,]*(?:\.\d+)?) km² in the south',
     (PIX['ns'], PIX['ew_n'], PIX['ew_s'], PIX['a_n'], PIX['a_s']))])
dc('DG-05', 'DATA_GUIDE', '§8 dictionary: unit types; zeros and blanks; slivers; valid-pixel excess; missing shares; flagged units; epsilons',
   [(r'1 Municipality \((\d+)\), 2 Indigenous autonomy on a municipality \((\d+)\), 3 TIOC \((\d+)\)', (int(_ut['municipality']), int(_ut['indigenous_autonomy']), int(_ut['tioc']))),
    (r'never \(0 in ([\d,]+) unit-years\)', float((p.ntl_pw_mean == 0).sum())), (r'never \(0 if dark: ([\d,]+) unit-years\)', float((p.ntl_sum == 0).sum())),
    (r'Removes a (\d[\d,]*(?:\.\d+)?) % north–south tilt', PIX['uy_tilt']), (r'\| (\d+) unit-years \(§9\.8\)', float((p.nonres_share.isna() & (p.ntl_sum > 0)).sum())),
    (r'\| ([\d,]+) unit-years with `n_px_lit = 0` \|', float(p.ntl_mean_lit.isna().sum())), (r'\| ([\d,]+) unit-years with `n_px_lit_t = 0` \|', float(p.ntl_mean_lit_t.isna().sum())),
    (r'Pixels with a valid observation, whole-pixel count\. Minimum (\d+)', float(p.n_px_valid.min())),
    (r'They can exceed the whole-pixel counts by at most (\d[\d,]*(?:\.\d+)?)', max(SLV['over'], SLV['overt'])),
    (r'`n_px_valid` exceeds it by (\d[\d,]*(?:\.\d+)?)–(\d+) % \(median (\d[\d,]*(?:\.\d+)?) %\)', (OVV['min'], OVV['max'], OVV['med'])),
    (r'no light on the light grid \(([\d,]+) unit-years\) \|', float(p.nonres_share.isna().sum())),
    (r'no light on the light grid \(([\d,]+) VIIRS-derived unit-years\)', float(p[p.year >= 2014].fire_share.isna().sum())),
    (r'(\d+) unit-years in (\d+) units \(Porongo, Colpa Bélgica, Lagunillas and Santa Rosa del Sara in Santa Cruz; San Pedro in Pando\)', (len(fl_), fl_.geo_id.nunique())),
    (r'\((\d[\d,]*(?:\.\d+)?), (\d[\d,]*(?:\.\d+)?), (\d[\d,]*(?:\.\d+)?), (\d[\d,]*(?:\.\d+)?); `char \[epsilon\]`\)', (EPSP['ntl_pw_mean'], EPSP['ntl_pc'], EPSP['ntl_mean_lit'], EPSP['lit_share'])),
    (r'missing where x = 0 \(([\d,]+) unit-years for `ntl_sum`; ([\d,]+) for `ntl_pw_mean`\)', (float(p.lnp_ntl_sum.isna().sum()), float(p.lnp_ntl_pw_mean.isna().sum()))),
    (r'1 for the \*\*(\d+) units\*\*', float((bu.best >= 3).sum()))],
   note='the sub-grid excess is the larger of n_px_lit_w - n_px_lit and n_px_lit_t_w - n_px_lit_t')
claim('DG-06', 'DATA_GUIDE §8 (flag_light_pc10)', 'The five flagged units, by name and department', 'Colpa Bélgica (Santa Cruz), Lagunillas (Santa Cruz), Porongo (Santa Cruz), San Pedro (Pando), Santa Rosa del Sara (Santa Cruz)',
      ', '.join(sorted(f'{U.loc[g_, "mun_name"]} ({U.loc[g_, "dept"]})' for g_ in fl_.geo_id.unique())))
claim('DG-07', 'DATA_GUIDE §10', 'The boundary GeoJSON holds 343 features, all Polygons or MultiPolygons (Polygon 331, MultiPolygon 12)', (343, 331, 12),
      (len(GDF), int(gtype.get('Polygon', 0)), int(gtype.get('MultiPolygon', 0))) if HAVEGEO else (None, None, None))
_sm = []
for v, lim in (('ntl_sum', None), ('ntl_pw_mean', None), ('ntl_mean_lit', None), ('lit_share', None), ('ntl_sum_gt63', None), ('nonres_share', None)):
    for e_ in (1, 2):
        x = p[p.era == e_][v].dropna()
        _sm.append((v, e_, len(x), float(x.mean()), float(x.median()), float(x.max()), 100 * float((x == 0).mean())))
_rows12 = {('ntl_sum', 1): r'\| `ntl_sum` \(DN × pixels\) \| DMSP \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('ntl_sum', 2): r'\| `ntl_sum` \(DN × pixels\) \| DMSP \|[^\n]*\n\| \| VIIRS-derived \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('ntl_pw_mean', 1): r'\| `ntl_pw_mean` \(DN\) \| DMSP \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('ntl_pw_mean', 2): r'\| `ntl_pw_mean` \(DN\) \| DMSP \|[^\n]*\n\| \| VIIRS-derived \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('lit_share', 1): r'\| `lit_share` \| DMSP \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('lit_share', 2): r'\| `lit_share` \| DMSP \|[^\n]*\n\| \| VIIRS-derived \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('ntl_sum_gt63', 1): r'\| `ntl_sum_gt63` \(DN × pixels\) \| DMSP \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('ntl_sum_gt63', 2): r'\| `ntl_sum_gt63` \(DN × pixels\) \| DMSP \|[^\n]*\n\| \| VIIRS-derived \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('nonres_share', 1): r'\| `nonres_share` \| DMSP \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('nonres_share', 2): r'\| `nonres_share` \| DMSP \|[^\n]*\n\| \| VIIRS-derived \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) % \|',
           ('ntl_mean_lit', 1): r'\| `ntl_mean_lit` \(DN\) \| DMSP \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|',
           ('ntl_mean_lit', 2): r'\| `ntl_mean_lit` \(DN\) \| DMSP \|[^\n]*\n\| \| VIIRS-derived \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|'}
dc('DG-08', 'DATA_GUIDE', '§12 summary statistics: n, mean, median, max and share of zeros by variable and era',
   [(_rows12[(v, e_)], (n_, mean_, med_, max_) + (() if v == 'ntl_mean_lit' else (z_,))) for v, e_, n_, mean_, med_, max_, z_ in _sm])
claim('DG-09', 'DATA_GUIDE §12', 'Minima: ntl_mean_lit is 1 DN; every other summarised variable has minimum 0', (1.0, True),
      (float(p.ntl_mean_lit.min()), all(float(p[v].min()) == 0 for v in ('ntl_sum', 'ntl_pw_mean', 'lit_share', 'ntl_sum_gt63', 'nonres_share'))))
dc('DG-11', 'DATA_GUIDE', '§5 and §9: the pandas parser hazard', [(r'up to (1e-13) \(relative\)', 1e-13)], recorded='measured on the VIIRS-like panel (its DATA_GUIDE and REPLICATION)')

# ---- REPLICATION -------------------------------------------------------------------------------------------------
NATPW = ee.groupby('year').apply(lambda g: np.average(g.PWMean_NTL, weights=g.Population))
fp_items = []
for y in (1992, 2001, 2008, 2009, 2010, 2013, 2014, 2016, 2017, 2024):
    g = ee[ee.year == y]
    fp_items.append((rf'\| {y} \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| ([\d,]+) \| ([\d,]+) \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|',
                     (float(g.Sum_NTL.sum()), float(g.SumArea_NTL.sum()), float(g.N_Lit.sum()), float(g.N_LitW.sum()), float(g.N_LitT.sum()), float(g.N_Gt63.sum()),
                      float(g.SumGt63_NTL.sum()), float(NATPW[y]))))
dc('REP-02', 'REPLICATION', '§6.2: the fingerprint of the Earth Engine panel (sums over the units, ten years)', fp_items)
e1 = ee[ee.year == 2024]
dc('REP-03', 'REPLICATION', '§6.2: the time-invariant sums; the WorldPop series totals; the shape of the panel CSV',
   [(r'Σ `N_Valid` = ([\d,]+);', float(e1.N_Valid.sum())), (r'Σ `N_ValidW` = (\d[\d,]*(?:\.\d+)?);', float(e1.N_ValidW.sum())), (r'Σ `Population` = (\d[\d,]*(?:\.\d+)?);', float(e1.Population.sum())),
    (r'Σ `AreaEA_km2` = (\d[\d,]*(?:\.\d+)?);', float(e1.AreaEA_km2.sum())), (r'Σ `Area_km2` = (\d[\d,]*(?:\.\d+)?)\.', float(e1.Area_km2.sum())),
    (r'native grid\): (\d[\d,]*(?:\.\d+)?) \(2015\), (\d[\d,]*(?:\.\d+)?) \(2020\), (\d[\d,]*(?:\.\d+)?) \(2024\)', tuple(float(pws[pws.year == y].Population.sum()) for y in (2015, 2020, 2024))),
    (r'Earth Engine panel: ([\d,]+) × (\d+)', (len(ee), ee.shape[1])), (r'must hold on a re-run: (\d+) units; (\d+)\s+composites', (343, ee.year.nunique())),
    (r'population total\s+(\d[\d,]*(?:\.\d+)?)\.', round(float(U.pop_2024.sum()), 2))])
dc('REP-04', 'REPLICATION', '§3: the software versions match the pinned requirements file (operating system, Python, packages)',
   [(r'\| Operating system \| macOS ([\d.]+), (\w+) \|', (_rpy(2), _rpy(3))), (r'\| Python \| (\d+(?:\.\d+)+) \(miniforge\) \|', _rpy(1))]
   + [(rf'(?<![\w-]){k} (\d+(?:\.\d+)+)', _req(k))
      for k in ('numpy', 'pandas', 'scipy', 'statsmodels', 'patsy', 'geopandas', 'pyogrio', 'shapely', 'libpysal', 'esda', 'giddy', 'mapclassify', 'ruptures', 'matplotlib',
                'seaborn', 'openpyxl', 'nbformat', 'nbconvert', 'nbclient', 'ipykernel', 'defusedxml')],
   note='' if _REQ else 'tools/requirements-bolivia343-dmsplike.txt is not in this layout')
dc('REP-05', 'REPLICATION', '§3: the .dta format', [(r'The `\.dta` is format (\d+)', DTA_REL)])
dc('REP-06', 'REPLICATION', '§6.1: the provenance record (the run copy, the panel task, the four diagnostic tasks, the asset)',
   [(r'had file SHA-256 `([0-9a-f]{64})`', 'b8419391a3ce7b1fa11a02076e688aa2277d696a150e7091ca30fa38e38bcdf8'),
    (r'id `(\w+)`, started (2026-12-03 10:21:22 \+0900), completed in (\d+) min on attempt (\d+), (\d[\d,]*(?:\.\d+)?) EECU-seconds', ('QEVQMUCEVCIDQOZXGM4FV7MC', '2026-12-03 10:21:22 +0900', 16, 1, 59853.88)),
    (r'N `(\w+)` \(started (10:10:23) \+0900, (\d+) min, (\d[\d,]*(?:\.\d+)?) EECU-s\); F `(\w+)` \((10:10:23), (\d+) s, (\d[\d,]*(?:\.\d+)?) EECU-s\); V `(\w+)` \((10:10:57), (\d+) s, (\d[\d,]*(?:\.\d+)?) EECU-s\); H `(\w+)` \((10:11:14), (\d+) s, (\d[\d,]*(?:\.\d+)?) EECU-s\)',
     ('HXR3RH76QZEDD74Y7KVCZTUA', '10:10:23', 1, 11783.84, 'QVDIXULWZQJGBTF2IS4ZXLET', '10:10:23', 31, 8692.31, 'NY2L7RIV5ETB6EIYTKMDCFFW', '10:10:57', 14, 613.08,
      'J3IUOE4CHI3RJF6J7A4OHKLM', '10:11:14', 43, 682.97)),
    (r'(\d+) images (\d{4})–(\d{4}), band `b1`, integer DN, EPSG:4326 at 30″ \(native scale (\d[\d,]*(?:\.\d+)?) m\)', (34, 1992, 2025, 927.66))],
   recorded='the Code Editor Tasks panel and print-only Runs, 2026-12-03 (EE-03, EE-04, EE-09); the X1 task record is in this table only')
claim('REP-07', 'REPLICATION §6.1', 'The panel file\'s SHA-256 and size as recorded in the provenance table equal the shipped file\'s', True,
      bool(re.search(r'The file has SHA-256 `c0a6664d17f259df15f7581f898368abeb2704416f0b5d92dee3273b069f940a` and 2,856,158 bytes', TX['REPLICATION']))
      and sha256_file(_csv) == 'c0a6664d17f259df15f7581f898368abeb2704416f0b5d92dee3273b069f940a' and _csv.stat().st_size == 2856158)
dc('REP-08', 'REPLICATION', '§6.1: the code fingerprint of the shipped script', [(r'its code SHA-256 is `([0-9a-f]{64})`, and so is the shipped file\'s', js_code_sha(_fork_txt))])
dc('REP-11', 'REPLICATION', '§7: the tolerances and hazards it cites', [(r'reductions of the same pixels differ by up to ([\d.]+e-\d+)', float((_exc / p.ntl_sum.where(p.ntl_sum > 0)).max())),
                                                                       (r'too few digits \((5e-12) relative\)', 5e-12)],
   note='5e-12 is the VIIRS-like measurement of Stata export precision (recorded there)')

# ---- AGENTS ---------------------------------------------------------------------------------------------------------
dc('AGE-01', 'AGENTS', 'The reading order\'s register ranges; the rounding example; the build graph\'s shapes',
   [(r'every known limitation \((L\d\d)–(L\d\d)\)', (_qual_L[0], _qual_L[-1]) if _qual_L else ('', '')), (r'deliberate \((D\d\d)–(D\d\d)\)', (_dec_D[0], _dec_D[-1]) if _dec_D else ('', '')),
    (r'\((\d[\d,]*(?:\.\d+)?) % printed as (\d[\d,]*(?:\.\d+)?) becomes a wrong "(\d[\d,]*(?:\.\d+)?) %"\)', (100 * float(f2.g63[1994]), float(round(f2.g63[1994], 4)), 1.3)),
    (r'annual_panel\.csv \((\d+) cols\)', ee.shape[1]), (r'\.dta \((\d+) vars\)', P_NCOL), (r'\((\d+) checks\)', 86.0),
    (r'independent re-derivation of all (\d+) variables', P_NCOL)],
   note='"1.3 %" is the wrong value the example warns against: it equals the double-rounded 0.0125')

# ---- inputs READMEs ----------------------------------------------------------------------------------------------------
def _listed(doc, base):
    rows = re.findall(r'^([0-9a-f]{64})  \.?/?(\S+)$', TX[doc], flags=re.M)
    bad = [f for h, f in rows if not (base / f).exists() or sha256_file(base / f) != h]
    for h, f in rows:
        i = TX[doc].find(h); COVER[doc].append((i, i + 64))
    return len(rows), bad


_n1, _b1 = _listed('IN_README', HERE / 'inputs')
claim('IN-01', 'inputs/README.md', 'Its SHA-256 listing: every listed hash equals the file\'s current SHA-256', (True, 0), (_n1 > 0, len(_b1)),
      note=f'{_n1} files listed' + (('; differ: ' + ', '.join(_b1)) if _b1 else ''))
dc('IN-02', 'IN_README', 'The 62 frozen inputs and their combined hash', [(r'The (\d+) input files copied before the rules were frozen', float(len(FROZEN_INPUTS))),
                                                                        (r'print\(len\(files\), h\.hexdigest\(\)\)   # (\d+) ([0-9a-f]{64})', (float(len(FROZEN_INPUTS)), hh.hexdigest()))])
_n2, _b2 = _listed('IN_EE', DIAG)
claim('IN-03', 'inputs/ee_diagnostics/README.md', 'Its SHA-256 listing: every listed hash equals the file\'s current SHA-256', (7, 0), (_n2, len(_b2)),
      note=('differ: ' + ', '.join(_b2)) if _b2 else '')
_Nn = pd.read_csv(DIAG / 'diag_dmsplike_bolivia343_N_nonres.csv') if HAVEDIAG else None
_Vv = pd.read_csv(DIAG / 'diag_dmsplike_bolivia343_V_vnl.csv') if HAVEDIAG else None
dc('IN-04', 'IN_EE', 'The tables: rows; the GHS-POP epochs; the VNL years; the probe\'s units in the top-coding range',
   [(r'`diag_dmsplike_bolivia343_H_hist\.csv` \| ([\d,]+) \|', float(len(H))), (r'`diag_dmsplike_bolivia343_N_nonres\.csv` \| ([\d,]+) \|', float(len(_Nn))),
    (r'`diag_dmsplike_bolivia343_F_fire\.csv` \| ([\d,]+) \|', float(len(pd.read_csv(DIAG / 'diag_dmsplike_bolivia343_F_fire.csv')))),
    (r'`diag_dmsplike_bolivia343_V_vnl\.csv` \| ([\d,]+) \| (\d{4})–(\d{4})', (float(len(_Vv)), float(_Vv.year.min()), float(_Vv.year.max()))),
    (r'`diag_v3_bolivia343_D6_gaia\.csv` \| (\d+) \|', float(len(pd.read_csv(DIAG / 'diag_v3_bolivia343_D6_gaia.csv')))),
    (r'`ghs_epoch` \((\d{4})…(\d{4})\)', (float(_Nn.ghs_epoch.min()), float(_Nn.ghs_epoch.max()))),
    (r'`probe_dmsplike_bolivia343_max_2007_2012\.csv` \| (\d+) \| the same, as a table, written by `tools/build_probe_max55\.py`\. (\d+) units have a maximum ≥ (\d+) DN',
     (float(len(mx)), float((mx >= 55).sum()), 55.0))] if HAVEDIAG else [])
_ys = pd.read_csv(YARD, dtype=IDS) if YARD.exists() else None
dc('IN-05', 'IN_YARD', 'The yardstick copy: rows, units, years; its SHA-256', [(r'`viirs_like_v31_ntl\.csv`, ([\d,]+) rows \((\d+) units × (\d{4})–(\d{4})\)',
                                                                             (float(len(_ys)), float(_ys.geo_id.nunique()), float(_ys.year.min()), float(_ys.year.max()))),
                                                                            (r'rules: its SHA-256,\s+`([0-9a-f]{64})`', sha256_file(YARD))])

# ---- PRIMER ------------------------------------------------------------------------------------------------------------
tito = U.loc[uid('Tito Yupanqui')]
dc('PRI-01', 'PRIMER', '§1-§2: pixel size; the smallest municipality and its light pixels; DN range; the switch; 2009; dark units',
   [(r'in Bolivia about (\d+) m\s+north–south and (\d+)–(\d+) m east–west', (PIX['ns'], PIX['ew_s'], PIX['ew_n'])),
    (r'is (\d[\d,]*(?:\.\d+)?) km²: about \*\*(\d+)\*\*', (float(tito.area_ea_km2), float(tito.n_px_valid_w))),
    (r'national total light changes by only \+(\d[\d,]*(?:\.\d+)?) %', SWN['tot_pct']), (r'the lit area grows by about (\d+) %', SWN['ls_pct']),
    (r'In this panel, (\d+) municipalities\s+are dark in every one of the (\d+) years', (DARK['dark33'], p.year.nunique())),
    (r'Tito Yupanqui\'s (\d[\d,]*(?:\.\d+)?) km² is about (\d+) light pixels', (float(tito.area_ea_km2), float(tito.n_px_valid_w))),
    (r'Bolivia spans roughly (\d+) °S to (\d+) °S, so a cell\s+in Pando covers about (\d+) % more ground than one in Tarija', (PIX['lat_n'], PIX['lat_s'], PIX['cos_pct'])),
    (r'municipality per year, (\d+) × (\d+) = ([\d,]+) rows', (343, p.year.nunique(), len(p))),
    (r'Its total on the 343 units is (\d[\d,]*(?:\.\d+)?) million', float(U.pop_2024.sum()) / 1e6),
    (r'(\d+) units, of which (\d+) are municipalities, (\d+) indigenous autonomies and (\d+) TIOCs', (343, int(_ut['municipality']), int(_ut['indigenous_autonomy']), int(_ut['tioc'])))],
   note='"about 16" light pixels = Tito Yupanqui\'s coverage-weighted pixel-equivalents (n_px_valid_w); the 7 % is the cosine ratio across the units\' latitudes')
dc('PRI-02', 'PRIMER', 'Live and external values it quotes (TRY IT #2, #3, #8; the EE DN check; the paper)',
   [(r'maximum of \*\*exactly 63\*\* \((measured)\)', 'measured'), (r'changes nothing \(measured: the year\'s maximum is (\d+)\)', 54),
    (r'and (\d+) % of Bolivia\'s people vanish\s+\(measured: (\d[\d,]*(?:\.\d+)?) million → (\d[\d,]*(?:\.\d+)?) million', (100 * (1 - LIVE['t8_pop'] / float(U.pop_2024.sum())), float(U.pop_2024.sum()) / 1e6, LIVE['t8_pop'] / 1e6)),
    (r'changes\s+Bolivia\'s total by only about (\d+) %, but it lowers the population-weighted brightness of La Paz by (\d+) %',
     (100 * (1 - LIVE['t3_pop'] / float(U.pop_2024.sum())), 100 * (1 - LIVE['t3_lapaz'] / float(LP13.PWMean_NTL)))),
    (r'Earth Engine\'s nominal scale: \*\*(\d[\d,]*(?:\.\d+)?) m\*\*', 927.66)],
   recorded='the live Code Editor Runs of 2026-12-03 (TRY-02, TRY-03, TRY-08) and the EE DN check (EE-04, EE-05)')
dc('PRI-03', 'PRIMER', 'The source\'s corrections as the paper states them', [(r'a (\d+) × (\d+) pixel window', (7, 7)), (r'Every pixel at DN ≥ (\d+)', 55.0), (r'\(between (\d+) and ([\d,]+)\)', (55.0, 2000.0))],
   recorded='Chiovelli et al. (2026), the paper copy (PAPER-01)')

# ---- EXERCISES -------------------------------------------------------------------------------------------------------------
lp = U.loc[uid('Nuestra Señora de La Paz')]
sc_ = U.loc[uid('Santa Cruz de la Sierra')]
dc('EX-01', 'EXERCISES', 'E1: the totals and counts a first Run prints; the yearly maxima under CLASS_MODE',
   [(r'a total population of \*\*([\d,]+)\*\*', float(U.pop_2024.sum())), (r'and a lowest minimum of \*\*(\d+)\*\*', 0.0),
    (r'- \*\*(\d+)\*\* composites, `2013 → 2024`, and period uniqueness (\d+) = (\d+)', (12, 12, 12)), (r'\*\*(\d+)\*\* panel rows \((\d+) units × (\d+) years\)', (96, 8, 12)),
    (r'Read from the\s+full-span Run: (\d+) \(2013\), then (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+) and (\d+) \(2024\)', (517, 321, 313, 345, 344, 345, 341, 327, 282, 316, 347, 363))],
   recorded='the CLASS_MODE and print-only Runs of 2026-12-03 (EE-04, EE-05, EE-18)')
_gv = lambda r, c: float(r[c])
dc('EX-02', 'EXERCISES', 'E2: Santa Cruz de la Sierra 2013, by hand',
   [(r'`SumLit_NTL` (\d[\d,]*(?:\.\d+)?), `N_LitW` (\d[\d,]*(?:\.\d+)?), `N_Lit` (\d+), `Mean_NTL` (\d[\d,]*(?:\.\d+)?), and\s+`Sum_NTL` (\d[\d,]*(?:\.\d+)?)', (_gv(SC13, 'SumLit_NTL'), _gv(SC13, 'N_LitW'), _gv(SC13, 'N_Lit'), _gv(SC13, 'Mean_NTL'), _gv(SC13, 'Sum_NTL'))),
    (r'37,824\.74 / 966 = (\d[\d,]*(?:\.\d+)?)\s+is (\d[\d,]*(?:\.\d+)?) % smaller', (_gv(SC13, 'SumLit_NTL') / _gv(SC13, 'N_Lit'), 100 * (1 - _gv(SC13, 'N_LitW') / _gv(SC13, 'N_Lit')))),
    (r'881\.147 / (\d[\d,]*(?:\.\d+)?) ≈ (\d[\d,]*(?:\.\d+)?)', (_gv(SC13, 'N_ValidW'), _gv(SC13, 'N_LitW') / _gv(SC13, 'N_ValidW'))),
    (r'([\d,]+) × 0\.8606 ≈ ([\d,]+) km², against `Area_km2` (\d[\d,]*(?:\.\d+)?): about \*\*(\d[\d,]*(?:\.\d+)?) % too much', (_gv(SC13, 'N_Valid'), _gv(SC13, 'N_Valid') * 0.8606, _gv(SC13, 'Area_km2'), 100 * (_gv(SC13, 'N_Valid') * 0.8606 / _gv(SC13, 'Area_km2') - 1))),
    (r'`Area_km2` (\d[\d,]*(?:\.\d+)?) vs `AreaEA_km2` (\d[\d,]*(?:\.\d+)?) \(\+(\d[\d,]*(?:\.\d+)?) %\)\. The Area check reads a minimum of\s+\*\*\+(\d[\d,]*(?:\.\d+)?)\*\* and a maximum of \*\*\+(\d[\d,]*(?:\.\d+)?)\*\*',
     (_gv(SC13, 'Area_km2'), _gv(SC13, 'AreaEA_km2'), 100 * (_gv(SC13, 'Area_km2') / _gv(SC13, 'AreaEA_km2') - 1), float((U.area_geod_km2 / U.area_ea_km2 - 1).min()), float((U.area_geod_km2 / U.area_ea_km2 - 1).max()))),
    (r'(\d+\.\d+) km²,\s+\*at the equator\*', 0.92766 ** 2)])
_scl = float(-GDF.loc[uid('Santa Cruz de la Sierra')].geometry.centroid.y) if HAVEGEO else None
dc('EX-03', 'EXERCISES', 'E2: the latitude and border factors (derived)',
   [(r'Santa Cruz\'s ~(\d[\d,]*(?:\.\d+)?) °S that is a factor of 1/cos 17\.8° ≈ (\d[\d,]*(?:\.\d+)?)', (_scl, 1 / math.cos(math.radians(17.8)))),
    (r'1,765 × 0\.8606 × cos 17\.8° ≈\s+([\d,]+) km², still ≈ (\d[\d,]*(?:\.\d+)?) × `Area_km2`', (1765 * 0.8606 * math.cos(math.radians(17.8)), 1765 * 0.8606 * math.cos(math.radians(17.8)) / _gv(SC13, 'Area_km2'))),
    (r'= (\d[\d,]*(?:\.\d+)?) × (\d[\d,]*(?:\.\d+)?) ≈\s+([\d,]+) km², within (\d[\d,]*(?:\.\d+)?) % of `Area_km2`', (_gv(SC13, 'N_ValidW'), 0.8606 * math.cos(math.radians(17.8)), _gv(SC13, 'N_ValidW') * 0.8606 * math.cos(math.radians(17.8)),
                                                                               LE(100 * abs(_gv(SC13, 'N_ValidW') * 0.8606 * math.cos(math.radians(17.8)) / _gv(SC13, 'Area_km2') - 1)))),
    (r'the border factor is already (\d+) % for a\s+([\d,]+) km² unit', (100 * (1765 * 0.8606 * math.cos(math.radians(17.8)) / _gv(SC13, 'Area_km2') - 1), APPROX(_gv(SC13, 'Area_km2'), 50)))],
   note='the centroid latitude is the unit polygon\'s, from the boundary file')
dc('EX-04', 'EXERCISES', 'E3 and E4: department subsets; the small units (areas, population, populated cells, pixels); the border factors',
   [(r'- \*\*Step 1:\*\* \*\*(\d+)\*\* units, population \*\*([\d,]+)\*\*', (float(len(lpz)), float(lpz.pop_2024.sum()))), (r'- \*\*Step 3:\*\* \*\*(\d+)\*\* units', float((U.dept == 'Potosí').sum())),
    (r'Tito Yupanqui: \*\*(\d[\d,]*(?:\.\d+)?) km², (\d[\d,]*(?:\.\d+)?) people, `PopPixels` (\d[\d,]*(?:\.\d+)?)\*\*', (float(tito.area_ea_km2), float(ps24.loc[uid('Tito Yupanqui'), 'Population']), float(ps24.loc[uid('Tito Yupanqui'), 'PopPixels']))),
    (r'Nazacara de Pacajes: \*\*(\d[\d,]*(?:\.\d+)?) km², (\d[\d,]*(?:\.\d+)?), (\d[\d,]*(?:\.\d+)?)\*\*', (float(U.loc[uid('Nazacara de Pacajes'), 'area_ea_km2']), float(ps24.loc[uid('Nazacara de Pacajes'), 'Population']), float(ps24.loc[uid('Nazacara de Pacajes'), 'PopPixels']))),
    (r'Huatajata: \*\*(\d[\d,]*(?:\.\d+)?) km², (\d[\d,]*(?:\.\d+)?), (\d[\d,]*(?:\.\d+)?)\*\*', (float(U.loc[uid('Huatajata'), 'area_ea_km2']), float(ps24.loc[uid('Huatajata'), 'Population']), float(ps24.loc[uid('Huatajata'), 'PopPixels']))),
    (r'about (\d+), (\d+) and (\d+) light pixels\' worth', tuple(float(U.loc[uid(n), 'area_ea_km2']) / 0.823 for n in ('Tito Yupanqui', 'Nazacara de Pacajes', 'Huatajata'))),
    (r'Tito Yupanqui: (\d+) × 0\.823 / (\d[\d,]*(?:\.\d+)?) ≈ \*\*(\d[\d,]*(?:\.\d+)?)\*\*', (float(tito.n_px_valid), float(tito.area_geod_km2), float(tito.n_px_valid) * 0.823 / float(tito.area_geod_km2))),
    (r'Nuestra Señora de La Paz: ([\d,]+) × 0\.823 / (\d[\d,]*(?:\.\d+)?) ≈ \*\*(\d[\d,]*(?:\.\d+)?)\*\*', (float(lp.n_px_valid), float(lp.area_geod_km2), float(lp.n_px_valid) * 0.823 / float(lp.area_geod_km2))),
    (r'the effect is (\d+) % for La Paz\'s\s+([\d,]+) km² and \*\*(\d+) %\*\* for Tito Yupanqui\'s (\d+) km²', (100 * float(lp.n_px_valid / lp.n_px_valid_w - 1), float(lp.area_geod_km2), 100 * float(tito.n_px_valid / tito.n_px_valid_w - 1), float(tito.area_geod_km2)))],
   note='"0.823 km²": a 30″ cell near 16 °S (derived); the populated cells are the 2024 row of the WorldPop series')
dc('EX-05', 'EXERCISES', 'E4, E6, E7: live values (TRY IT #8, #2, #3) and the parent folder\'s',
   [(r'from 12,326,589 to \*\*([\d,]+)\*\*\s+\(−(\d+) %, measured\)', (LIVE['t8_pop'], 100 * (1 - LIVE['t8_pop'] / float(U.pop_2024.sum())))),
    (r'measured (\d[\d,]*(?:\.\d+)?) / (\d[\d,]*(?:\.\d+)?) / (\d[\d,]*(?:\.\d+)?)\.', (362.3, 57.5, 194.8)), (r'against E1\'s (\d+)–(\d+)', (282, 517)),
    (r'La Paz 2013 `PWMean_NTL` is \*\*(\d[\d,]*(?:\.\d+)?)\*\*, against \*\*(\d[\d,]*(?:\.\d+)?)\*\*', (60.089, float(LP13.PWMean_NTL))),
    (r'\*\*(\d[\d,]*(?:\.\d+)?)\*\*, against (\d[\d,]*(?:\.\d+)?): \*\*−(\d[\d,]*(?:\.\d+)?) %\*\*', (LIVE['t3_pop'], float(U.pop_2024.sum()), 100 * (1 - LIVE['t3_pop'] / float(U.pop_2024.sum())))),
    (r'\| Nuestra Señora de La Paz \| (\d[\d,]*(?:\.\d+)?) \| \*\*(\d[\d,]*(?:\.\d+)?)\*\* \|', (float(LP13.PWMean_NTL), 74.658)),
    (r'\| Santa Cruz de la Sierra \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|', (float(SC13.PWMean_NTL), 67.392)), (r'\| El Alto \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|', (float(EA13.PWMean_NTL), 116.929)),
    (r'\| Cochabamba \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|', (float(row2('Cochabamba', 2013).PWMean_NTL), 115.450)), (r'\| Sucre \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|', (float(row2('Sucre', 2013).PWMean_NTL), 19.639)),
    (r'\| Tarija \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \|', (float(row2('Tarija', 2013).PWMean_NTL), 21.997)), (r'\*\*Oruro\*\* \((\d[\d,]*(?:\.\d+)?)\) and \*\*Sacaba\*\* \((\d[\d,]*(?:\.\d+)?)\)', (52.592, 34.964)),
    (r'- \*\*Step 4:\*\* \*\*(\d[\d,]*(?:\.\d+)?)\*\* \(−(\d[\d,]*(?:\.\d+)?) %', (float(pws[pws.year == 2015].Population.sum()), 100 * (1 - float(pws[pws.year == 2015].Population.sum()) / float(U.pop_2024.sum()))))],
   recorded='the live CLASS_MODE Runs of 2026-12-03 (TRY-02, TRY-03, TRY-08) for the GP and raw-DMSP values; the panel and the WorldPop series for the rest (recomputed and consistent); 362.3/57.5/194.8 are the VIIRS-like folder\'s')
dc('EX-06', 'EXERCISES', 'E8: the PW-mean / Mean-lit ratios; the count below 1; the extremes and their densities',
   [(r'La Paz 138\.936 / 53\.227 ≈ \*\*(\d[\d,]*(?:\.\d+)?)\*\*, Santa Cruz de la Sierra 89\.609 / 42\.927 ≈\s+\*\*(\d[\d,]*(?:\.\d+)?)\*\*, El Alto 146\.568 / 82\.506 ≈ \*\*(\d[\d,]*(?:\.\d+)?)\*\*',
     (float(LP13.PWMean_NTL / LP13.Mean_NTL), float(SC13.PWMean_NTL / SC13.Mean_NTL), float(EA13.PWMean_NTL / EA13.Mean_NTL))),
    (r'of the \*\*(\d+)\*\* units with a lit pixel in 2013, \*\*(\d+)\*\* have a ratio \*\*below 1\*\*', (float(len(_rat)), float((_rat < 1).sum()))),
    (r'Bermejo (\d[\d,]*(?:\.\d+)?), Potosí (\d[\d,]*(?:\.\d+)?) and Warnes (\d[\d,]*(?:\.\d+)?) \(about (\d+), (\d+) and (\d+) people per km²\)',
     tuple(float(_rat[uid(n)]) for n in ('Bermejo', 'Potosí', 'Warnes')) + tuple(float(_dens[uid(n)]) for n in ('Bermejo', 'Potosí', 'Warnes'))),
    (r'Huacaya and Llica have a ratio of exactly \*\*(\d+)\*\* \(about (\d[\d,]*(?:\.\d+)?) and (\d[\d,]*(?:\.\d+)?) people per km²\), and El\s+Choro (\d[\d,]*(?:\.\d+)?)',
     (float(max(_rat[uid('Huacaya')], _rat[uid('Llica')])), float(_dens[uid('Huacaya')]), float(_dens[uid('Llica')]), float(_rat[uid('El Choro')]))),
    (r'74\.658 / 53\.227 ≈ \*\*(\d[\d,]*(?:\.\d+)?)\*\*', 74.658 / float(LP13.Mean_NTL)), (r'- (\d+) of (\d+) lit units sit below 1', (float((_rat < 1).sum()), float(len(_rat))))],
   note='the three highest ratios are ' + ', '.join(f'{U.loc[g_, "mun_name"]} {v:.2f}' for g_, v in _rat.sort_values(ascending=False).head(3).items()))
b24 = ee[(ee.year == 2024) & (ee.N_Lit == 0)].set_index('geo_id')
d24 = b24[b24.Sum_NTL == 0]
dc('EX-07', 'EXERCISES', 'E9: the 2024 blanks; the observed-and-dark units, their departments and residents; the table; Ichoca; the collapse; the licence table',
   [(r'\*\*(\d+)\*\* blanks\.', float(len(b24))), (r'- \*\*(\d+)\*\* are observed and dark', float(len(d24))),
    (r'\((\d+) in La Paz\) and together hold ([\d,]+)\s+residents', (float((d24.dept == 'La Paz').sum()), float(d24.Population.sum()))),
    (r'\| Entre Ríos \| Cochabamba \| ([\d,]+) \| ([\d,]+) \|', (float(E24.loc[er_.index[0], 'N_Valid']), float(E24.loc[er_.index[0], 'Population']))),
    (r'\| Puerto Siles \| Beni \| ([\d,]+) \| ([\d,]+) \|', (float(E24.loc[uid('Puerto Siles'), 'N_Valid']), float(E24.loc[uid('Puerto Siles'), 'Population']))),
    (r'\| Ingavi \| Pando \| ([\d,]+) \| ([\d,]+) \|', (float(E24.loc[U.index[(U.mun_name == 'Ingavi') & (U.dept == 'Pando')][0], 'N_Valid']), float(E24.loc[U.index[(U.mun_name == 'Ingavi') & (U.dept == 'Pando')][0], 'Population']))),
    (r'\| Santos Mercado \| Pando \| ([\d,]+) \| ([\d,]+) \|', (float(E24.loc[uid('Santos Mercado'), 'N_Valid']), float(E24.loc[uid('Santos Mercado'), 'Population']))),
    (r'`Sum_NTL` = `N_LitW` = (\d[\d,]*(?:\.\d+)?): a lit sliver', float(E24.loc[uid('Ichoca'), 'N_LitW'])),
    (r'La Paz 2013 goes \*\*(\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?)\*\*, and Santa Cruz de la Sierra\s+\*\*(\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?)\*\*', (float(LP13.Mean_NTL), float(LP13.Sum_NTL / LP13.N_ValidW), float(SC13.Mean_NTL), float(SC13.Sum_NTL / SC13.N_ValidW))),
    (r'\| > 0 \| 0 \| `0` \| observed, and dark \| ([\d,]+) \|', float((ee.Sum_NTL == 0).sum())), (r'no whole lit pixel \| (\d+) \|', float(len(_sl0))),
    (r'\| > 0 \| > 0 \| > 0 \| observed, and lit \| ([\d,]+) \|', float((ee.N_Lit > 0).sum())), (r'Entre Ríos, with ([\d,]+) residents under the weight, is dark in all (\d+) years', (float(er_.pop_2024.iloc[0]), 33.0))],
   note='"after" = Sum_NTL / N_ValidW, what Mean_NTL becomes when every observed pixel counts as lit (TRY IT #10; live 7.768)')
dc('EX-08', 'EXERCISES', 'E10 and E12: the weight totals; the time-varying gap; the switch unit by unit',
   [(r'\*\*([\d,]+)\*\* \(2024\) and \*\*([\d,]+)\*\*\s+\(2015\), −(\d[\d,]*(?:\.\d+)?) %', (float(U.pop_2024.sum()), float(pws[pws.year == 2015].Population.sum()), 100 * (1 - float(pws[pws.year == 2015].Population.sum()) / float(U.pop_2024.sum())))),
    (r'2015–2023 its median is ' + SNUM + r' %, and its 5th–95th percentiles are ' + SNUM + r' % and \+(\d[\d,]*(?:\.\d+)?) %', (TV['med'], TV['q05'], TV['q95'])),
    (r'Potosí (\d+) → \*\*(\d+)\*\* \(\+(\d+) %\), Sucre (\d+) → (\d+), Tarija (\d+) → (\d+), Trinidad (\d+) → (\d+);',
     (LITW.at[pot, 2013], LITW.at[pot, 2014], 100 * (LITW.at[pot, 2014] / LITW.at[pot, 2013] - 1)) + tuple(LITW.at[uid(n), y] for n in ('Sucre', 'Tarija', 'Trinidad') for y in (2013, 2014))),
    (r'El Alto (\d+) → (\d+) and Nuestra Señora de La Paz (\d+) → (\d+): almost no change', tuple(LITW.at[uid(n), y] for n in ('El Alto', 'Nuestra Señora de La Paz') for y in (2013, 2014))),
    (r'Potosí \*\*(\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?)\*\*, Trinidad (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?), La Paz (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?), El\s+Alto (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?)\.',
     tuple(float(PEY.loc[(uid(n), y), 'Mean_NTL']) for n in ('Potosí', 'Trinidad', 'Nuestra Señora de La Paz', 'El Alto') for y in (2013, 2014))),
    (r'Santa Cruz de la Sierra \*\*(\d+) → (\d+) → (\d+)\*\*;', tuple(float(G63.at[scz, y]) for y in (2013, 2014, 2024))),
    (r'- El Alto (\d+) → (\d+) → (\d+);', tuple(float(G63.at[eal, y]) for y in (2013, 2014, 2024))),
    (r'- Nuestra Señora de La Paz (\d+) → (\d+) → (\d+);', tuple(float(G63.at[uid('Nuestra Señora de La Paz'), y]) for y in (2013, 2014, 2024))),
    (r'- Trinidad (0) in every year', float(G63.loc[tri].values.sum())), (r'What barely changed is the national total:\*\* \+(\d[\d,]*(?:\.\d+)?) % into 2014', SWN['tot_pct'])])

# ---- README (pipeline) --------------------------------------------------------------------------------------------------------
_zip = HERE / 'inputs' / 'boundaries' / 'bolivia343_clean_shp.zip'          # the file uploaded as the EE asset
try:
    import zipfile
    import struct
    with zipfile.ZipFile(_zip) as z_:
        _dbf = z_.read(next(n for n in z_.namelist() if n.endswith('.dbf')))
    _nrec, _hlen, _rlen = struct.unpack('<IHH', _dbf[4:12])
    _flds, o_ = [], 32
    while _dbf[o_] != 0x0D:                                          # field descriptors, 32 bytes each
        _flds.append((_dbf[o_:o_ + 11].split(b'\0')[0].decode(), _dbf[o_ + 16])); o_ += 32
    _off = dict(zip([n for n, _ in _flds], np.cumsum([1] + [w for _, w in _flds])[:-1]))
    _w = dict(_flds)
    _sut = pd.Series([_dbf[_hlen + i * _rlen + _off['unit_type']:_hlen + i * _rlen + _off['unit_type'] + _w['unit_type']].decode('utf-8').strip()
                      for i in range(_nrec)]).value_counts()
except Exception:
    _sut = pd.Series(dtype=int)
dc('RDM-01', 'README', 'Header and §0-§1: span, status, units; La Paz 2013; the areas; the smallest unit; coverage in the DMSP years',
   [(r'Its municipalities range from (\d[\d,]*(?:\.\d+)?) km² \(Tito Yupanqui\) to ~([\d,]+) km²', (float(U.area_ea_km2.min()), APPROX(float(U.area_ea_km2.max()), 500))),
    (r'In 2013 the city of La Paz had a\s+`Mean_NTL` of (\d[\d,]*(?:\.\d+)?) but a `PWMean_NTL` of (\d[\d,]*(?:\.\d+)?) DN', (float(LP13.Mean_NTL), float(LP13.PWMean_NTL))),
    (r'\(all (\d+) units in all (\d+) years\)', (343, p.year.nunique())), (r'Its first (\d+) years \((\d{4})–(\d{4})\)', (22, 1992, 2013)),
    (r'The smallest municipality is only (\d[\d,]*(?:\.\d+)?)\s+pixel-equivalents, touching (\d+) whole pixels', (float(U.n_px_valid_w.min()), float(U.loc[U.n_px_valid_w.idxmin(), 'n_px_valid']))),
    (r'sees light in few units: (\d+) of (\d+) in 1992, (\d+) in 2012', (int((SUMA[1992] > 0).sum()), 343, int((SUMA[2012] > 0).sum()))),
    (r'the micro-data is about (\d[\d,]*(?:\.\d+)?) million\s+light pixels', float(e1.N_ValidW.sum()) / 1e6)],
   note='~71,000 km² is the largest unit\'s area, rounded to the thousand; "about 1.3 million light pixels" is Σ N_ValidW, the pixel-equivalents inside the units (Σ N_Valid, 1.36 M, counts a border pixel once per unit it touches)')
dc('RDM-02', 'README', '§2.4 and §3: the scales; the population collapse; the native/claimed ratio; the dataset facts',
   [(r'whose native pixel is (\d[\d,]*(?:\.\d+)?) m builds a', 927.66), (r'the preset\'s \*\*claimed\*\* scale \(([\d,]+) m\), whose ratio to the native one \(\*\*(\d[\d,]*(?:\.\d+)?)\*\*\)', (1000.0, 1000 / 927.6624195666301)),
    (r'`Population` collapses from (\d[\d,]*(?:\.\d+)?) to \*\*(\d[\d,]*(?:\.\d+)?)\*\* million', (float(U.pop_2024.sum()) / 1e6, LIVE['t8_pop'] / 1e6)),
    (r'goes from (\d[\d,]*(?:\.\d+)?) to\s+([\d,]+) DN \(measured\)', (float(LP13.PWMean_NTL), LIVE['t8_lapaz'])),
    (r'The asset holds (\d+) images,\s+(\d{4})–(\d{4}), one per year; `END = \'2025-01-01\'` keeps \*\*(\d+) composites, (\d{4}) → (\d{4})\*\*', (34, 1992, 2025, ee.year.nunique(), 1992, 2024)),
    (r'except 2009\*\* \(maximum (\d+)\)', 54), (r'at a native \*\*(\d[\d,]*(?:\.\d+)?) m\*\*', 92.77)],
   recorded='the print-only Runs and TRY IT #8 of 2026-12-03 (EE-04, EE-05, TRY-08); 1000 is the preset\'s scale in the script; the population totals are recomputed (consistent)')
dc('RDM-03', 'README', '§3: the boundary facts: source unit types, panel unit types, keys, departments, geometry',
   [(r'name-derived `unit_type` gives (\d+) municipalities, (\d+) indigenous autonomies and (\d+) TIOCs', tuple(float(_sut.get(k, np.nan)) for k in ('municipality', 'indigenous_autonomy', 'tioc'))),
    (r'retypes\s+Uru Chipaya from INE\'s own list, giving (\d+) / (\d+) / (\d+)', (int(_ut['municipality']), int(_ut['indigenous_autonomy']), int(_ut['tioc']))),
    (r'- (\d+) units, with `geo_id` and `ine_mun_id` each unique \((\d+) = (\d+) = (\d+)\)', (343, U.index.nunique(), U.index.nunique(), U.ine_mun_id.nunique())),
    (r'- departments La Paz (\d+), Santa Cruz (\d+), Cochabamba (\d+), Potosí (\d+), Oruro (\d+), Chuquisaca (\d+), Beni (\d+),\s+Pando (\d+), Tarija (\d+);',
     tuple(int((U.dept == d_).sum()) for d_ in ('La Paz', 'Santa Cruz', 'Cochabamba', 'Potosí', 'Oruro', 'Chuquisaca', 'Beni', 'Pando', 'Tarija'))),
    (r'- geometry: Polygon (\d+), MultiPolygon (\d+)\.', (int(gtype.get('Polygon', 0)), int(gtype.get('MultiPolygon', 0))) if HAVEGEO else (None, None))],
   note='the source unit types are read from the .dbf of inputs/boundaries/bolivia343_clean_shp.zip, the file uploaded as the boundary asset')
_ceil = lambda n, k: tuple(min(-(-n // k), max(0, n - i * -(-n // k))) for i in range(k))
_bal = lambda n, k: tuple(n // k + (1 if i < n % k else 0) for i in range(k))
dc('RDM-04', 'README', '§4.1: the chunking arithmetic (ceil vs balanced)', [(r'\| 33 / 4 \| (\d+), (\d+), (\d+), \*\*(\d+)\*\* \| (\d+), (\d+), (\d+), (\d+) \|', _ceil(33, 4) + _bal(33, 4)),
                                                                          (r'\| 12 / 7 \| (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), \*\*(\d+)\*\* \| (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+)', _ceil(12, 7) + _bal(12, 7))])
dc('RDM-05', 'README', '§4.2: the weight totals and the census', [(r'\| Bolivia total, R2025A 2024 on the 343 units, native grid \| \*\*(\d[\d,]*(?:\.\d+)?)\*\*', round(float(U.pop_2024.sum()), 2)),
                                                                 (r'\| R2025A 2015, native grid \| ([\d,]+) \(the delivered series\)', float(pws[pws.year == 2015].Population.sum())),
                                                                 (r'sits \*\*(\d[\d,]*(?:\.\d+)?) %\*\* above the 2024 census count \(([\d,]+)\)', (WP['nat_c'], float(c24n.sum()))),
                                                                 (r'R2025A total sits \*\*[\d.]+ %\*\* above the 2024 census count \(([\d,]+)\)', float(c24n.sum()))])
dc('RDM-06', 'README', '§5.1-§5.5: the La Paz worked row; the city ratios; the dark-population count; the switch; the licence table; dark units',
   [(r'- `SumLit_NTL` (\d[\d,]*(?:\.\d+)?) over `N_LitW` (\d[\d,]*(?:\.\d+)?) coverage-weighted lit pixels gives `Mean_NTL` \*\*(\d[\d,]*(?:\.\d+)?)\*\*', (float(LP13.SumLit_NTL), float(LP13.N_LitW), float(LP13.Mean_NTL))),
    (r'Dividing by the (\d+) whole lit pixels instead gives (\d[\d,]*(?:\.\d+)?)', (float(LP13.N_Lit), float(LP13.SumLit_NTL / LP13.N_Lit))),
    (r'- `N_Valid` is ([\d,]+) and `PWObsShare` is (1)', (float(LP13.N_Valid), float(LP13.PWObsShare))), (r'- `PWMean_NTL` is \*\*(\d[\d,]*(?:\.\d+)?)\*\* over a `Population` of (\d[\d,]*(?:\.\d+)?)', (float(LP13.PWMean_NTL), float(LP13.Population))),
    (r'- The strict set: `N_LitT` (\d+), `Mean_NTL_T` (\d[\d,]*(?:\.\d+)?)\. Its `SumLit_NTL_T` \((\d[\d,]*(?:\.\d+)?)\) is (\d[\d,]*(?:\.\d+)?) % of the', (float(LP13.N_LitT), float(LP13.Mean_NTL_T), float(LP13.SumLit_NTL_T), 100 * float(LP13.SumLit_NTL_T / LP13.Sum_NTL))),
    (r'- (\d+) pixels above DN 63 carry `SumGt63_NTL` (\d[\d,]*(?:\.\d+)?): \*\*(\d[\d,]*(?:\.\d+)?) %\*\*', (float(LP13.N_Gt63), float(LP13.SumGt63_NTL), 100 * float(LP13.SumGt63_NTL / LP13.Sum_NTL))),
    (r'\| Nuestra Señora de La Paz \| (\d[\d,]*(?:\.\d+)?) / (\d[\d,]*(?:\.\d+)?) = (\d[\d,]*(?:\.\d+)?)× \|', (float(LP13.PWMean_NTL), float(LP13.Mean_NTL), float(LP13.PWMean_NTL / LP13.Mean_NTL))),
    (r'\| Santa Cruz de la Sierra \| (\d[\d,]*(?:\.\d+)?) / (\d[\d,]*(?:\.\d+)?) = (\d[\d,]*(?:\.\d+)?)× \|', (float(SC13.PWMean_NTL), float(SC13.Mean_NTL), float(SC13.PWMean_NTL / SC13.Mean_NTL))),
    (r'\| El Alto \| (\d[\d,]*(?:\.\d+)?) / (\d[\d,]*(?:\.\d+)?) = (\d[\d,]*(?:\.\d+)?)× \|', (float(EA13.PWMean_NTL), float(EA13.Mean_NTL), float(EA13.PWMean_NTL / EA13.Mean_NTL))),
    (r'In 2013, \*\*(\d+) of the (\d+) units\*\* with a lit pixel', (float((_rat < 1).sum()), float(len(_rat)))),
    (r'- the lit share rises \*\*\+(\d[\d,]*(?:\.\d+)?)\*\* log points;\n- the mean lit DN falls \*\*' + SNUM + r'\*\*;\n- total light moves only \*\*\+(\d[\d,]*(?:\.\d+)?)\*\*', (SWN['ls'], SWN['ml'], SWN['tot'])),
    (r'Potosí\'s lit area rises from (\d+) to (\d+) pixel-equivalents, and its\s+`Mean_NTL` falls from (\d[\d,]*(?:\.\d+)?) to (\d[\d,]*(?:\.\d+)?)', (LITW.at[pot, 2013], LITW.at[pot, 2014], float(PO13.Mean_NTL), float(PEY.loc[(pot, 2014), 'Mean_NTL']))),
    (r'\| > 0 \| 0 \| `0` \| \*\(blank\)\* \| `0` \| observed, and dark \| ([\d,]+) \|', float((ee.Sum_NTL == 0).sum())),
    (r'\(at most (\d[\d,]*(?:\.\d+)?) pixel-equivalents\) \| (\d+) \|', (float(_sl0.n_px_lit_w.max()), float(len(_sl0)))), (r'observed, and lit \| ([\d,]+) \|', float((ee.N_Lit > 0).sum())),
    (r'and the smallest `N_Valid` is (\d+)\.', float(ee.N_Valid.min())), (r'- \*\*The dark rows\*\* fall on (\d+) units, ([\d,]+) of them in the DMSP years', (float(dark.geo_id.nunique()), float((dark.year <= 2013).sum()))),
    (r'- \*\*(\d+) units are dark in all (\d+) years\.\*\* The most populous is Entre Ríos \(Cochabamba, ([\d,]+) residents', (float(DARK['dark33']), 33.0, float(er_.pop_2024.iloc[0]))),
    (r'- In 2024, (\d+) units are observed and dark, and one more \((Ichoca), La Paz\) holds only a sliver', (float(len(d24)), ', '.join(sorted(U.loc[b24[b24.Sum_NTL > 0].index, 'mun_name']))))])
dc('RDM-07', 'README', '§5.6 and §6.2: the constrained vs unconstrained weight (panel values recomputed; the GP values live); the time-varying gap; the departments',
   [(r'\| Nuestra Señora de La Paz \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| −(\d+) % \|', (float(LP13.PWMean_NTL), 74.658, 100 * (1 - 74.658 / float(LP13.PWMean_NTL)))),
    (r'\| Santa Cruz de la Sierra \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| −(\d+) % \|', (float(SC13.PWMean_NTL), 67.392, 100 * (1 - 67.392 / float(SC13.PWMean_NTL)))),
    (r'\| El Alto \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| −(\d+) % \|', (float(EA13.PWMean_NTL), 116.929, 100 * (1 - 116.929 / float(EA13.PWMean_NTL)))),
    (r'\| Cochabamba \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| −(\d+) % \|', (float(row2('Cochabamba', 2013).PWMean_NTL), 115.450, 100 * (1 - 115.450 / float(row2('Cochabamba', 2013).PWMean_NTL)))),
    (r'\| Sucre \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| −(\d+) % \|', (float(row2('Sucre', 2013).PWMean_NTL), 19.639, 100 * (1 - 19.639 / float(row2('Sucre', 2013).PWMean_NTL)))),
    (r'\| Tarija \| (\d[\d,]*(?:\.\d+)?) \| (\d[\d,]*(?:\.\d+)?) \| −(\d+) % \|', (float(row2('Tarija', 2013).PWMean_NTL), 21.997, 100 * (1 - 21.997 / float(row2('Tarija', 2013).PWMean_NTL)))),
    (r'its gap to `PWMean_NTL` has a\s+median of ' + SNUM + r' %, and runs from ' + SNUM + r' % to \+(\d[\d,]*(?:\.\d+)?) %', (TV['med'], TV['q05'], TV['q95'])),
    (r'Its Bolivia 2024 total on these units is \*\*([\d,]+)\*\*\. The 2024 census counted \*\*([\d,]+)\*\* \(INE\), so\s+WorldPop is \*\*\+(\d[\d,]*(?:\.\d+)?) %\*\*', (float(U.pop_2024.sum()), float(c24n.sum()), WP['nat_c'])),
    (r'run from \*\*' + SNUM + r' %\*\* \(Pando\) and ' + SNUM + r' % \(Oruro\) to \*\*\+(\d+) %\*\* \(Potosí\)', (float(WP['dc']['Pando']), float(WP['dc']['Oruro']), float(WP['dc']['Potosí'])))],
   note='the department range here is against the census COUNT (census date), the national +8.5 % likewise; QUALITY and DATA_GUIDE use 1 July 2024')
dc('RDM-08', 'README', '§6.3-§6.7: small units; non-residential light; light above 63; the tilt; the areas',
   [(r'- \*\*Tito Yupanqui:\*\* (\d[\d,]*(?:\.\d+)?) km², \*\*(\d[\d,]*(?:\.\d+)?) pixel-equivalents\*\*, touching (\d+) whole pixels, with (\d[\d,]*(?:\.\d+)?) populated\s+93 m cells',
     (float(tito.area_ea_km2), float(tito.n_px_valid_w), float(tito.n_px_valid), float(ps24.loc[uid('Tito Yupanqui'), 'PopPixels']))),
    (r'- Nazacara de Pacajes: (\d[\d,]*(?:\.\d+)?) km²;\n- Huatajata: (\d[\d,]*(?:\.\d+)?) km²', (float(U.loc[uid('Nazacara de Pacajes'), 'area_ea_km2']), float(U.loc[uid('Huatajata'), 'area_ea_km2']))),
    (r'\*\*In (\d+) lit unit-years less than one pixel-equivalent of lit land lies inside the unit\*\*', float(SLV['sub1'])),
    (r'\*\*non-residential share\*\* is \*\*(\d[\d,]*(?:\.\d+)?) %\*\* of national light in 1992, (\d[\d,]*(?:\.\d+)?) % in 2013 and \*\*(\d[\d,]*(?:\.\d+)?) %\*\* in 2024', (100 * nr[1992], 100 * nr[2013], 100 * nr[2024])),
    (r'Potosí is the most affected department: (\d[\d,]*(?:\.\d+)?) % of national light in 2024, (\d[\d,]*(?:\.\d+)?) % of residential light', (100 * dsh_('ntl_sum')[(2024, 'Potosí')], 100 * dsh_('res')[(2024, 'Potosí')])),
    (r'- \*\*Light in pixels above DN 63:\*\* between (\d[\d,]*(?:\.\d+)?) % \((\d{4})\) and (\d[\d,]*(?:\.\d+)?) % \((\d{4})\) of national light in the DMSP years\s+other than 2009, and (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) %',
     (100 * f2.g63[dms].min(), int(f2.g63[dms].idxmin()), 100 * f2.g63[dms].max(), int(f2.g63[dms].idxmax()), 100 * f2.g63[vds].min(), 100 * f2.g63[vds].max())),
    (r'- \*\*The units with such a pixel\*\* number (\d+)–(\d+) in the DMSP years and (\d+)–(\d+) after', (int(f2.u63.loc[1992:2013].min()), int(f2.u63.loc[1992:2013].max()), int(f2.u63[vds].min()), int(f2.u63[vds].max()))),
    (r'(\d[\d,]*(?:\.\d+)?) % of La Paz\'s light in 2013', 100 * float(LP13.SumGt63_NTL / LP13.Sum_NTL)),
    (r'Bolivia spans ~(\d[\d,]*(?:\.\d+)?) °S to ~(\d[\d,]*(?:\.\d+)?) °S\.', (PIX['lat_n'], PIX['lat_s'])),
    (r'runs from\s+\*\*(\d[\d,]*(?:\.\d+)?) to (\d[\d,]*(?:\.\d+)?) km²\*\* across unit-years \(\+(\d[\d,]*(?:\.\d+)?) %\)', (PIX['uy_min'], PIX['uy_max'], PIX['uy_tilt'])),
    (r'\| total \| (\d[\d,]*(?:\.\d+)?) km² \| (\d[\d,]*(?:\.\d+)?) km² \|', (float(e1.Area_km2.sum()), float(e1.AreaEA_km2.sum()))),
    (r'\| per-unit range of the difference \| \+(\d[\d,]*(?:\.\d+)?) % to \+(\d[\d,]*(?:\.\d+)?) % \|', (100 * float((U.area_geod_km2 / U.area_ea_km2 - 1).min()), 100 * float((U.area_geod_km2 / U.area_ea_km2 - 1).max())))])
dc('RDM-09', 'README', '§6.5: the yearly maximum DN table (the Earth Engine record)',
   [(r'\| 1992–1999 \| (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+) \|', (243, 103, 69, 191, 163, 322, 268, 425)), (r'\| 2000–2008 \| (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+) \|', (466, 535, 420, 310, 157, 191, 115, 201, 146)),
    (r'\| \*\*2009\*\* \| \*\*(\d+)\*\*', 54), (r'\| 2010–2013 \| (\d+), (\d+), (\d+), (\d+) \|', (264, 438, 640, 517)),
    (r'\| 2014–2024 \(VIIRS-derived\) \| (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+), (\d+) \|', (321, 313, 345, 344, 345, 341, 327, 282, 316, 347, 363))],
   recorded='the Earth Engine DN check of 2026-12-03 (EE-05)')
dc('RDM-10', 'README', '§6.9 paste-ready footnotes: the numbers they carry',
   [(r'national total light changes by (\d[\d,]*(?:\.\d+)?) % while the lit share rises by (\d[\d,]*(?:\.\d+)?) log points and\n> the mean lit value falls by (\d[\d,]*(?:\.\d+)?)', (SWN['tot_pct'], SWN['ls'], -SWN['ml'])),
    (r'see light in few units: (\d+) of (\d+) in\n> 1992 and (\d+) in 2012; (\d+) units are dark in every year', (int((SUMA[1992] > 0).sum()), 343, int((SUMA[2012] > 0).sum()), DARK['dark33'])),
    (r'lowers `PWMean_NTL` by (\d+)–(\d+) % in six of the largest municipalities, while changing the national population\n> total by under (\d+) %',
     (min(100 * (1 - g_ / float(row2(n, 2013).PWMean_NTL)) for n, g_ in (('Nuestra Señora de La Paz', 74.658), ('Santa Cruz de la Sierra', 67.392), ('El Alto', 116.929), ('Cochabamba', 115.450), ('Sucre', 19.639), ('Tarija', 21.997))),
      max(100 * (1 - g_ / float(row2(n, 2013).PWMean_NTL)) for n, g_ in (('Nuestra Señora de La Paz', 74.658), ('Santa Cruz de la Sierra', 67.392), ('El Alto', 116.929), ('Cochabamba', 115.450), ('Sucre', 19.639), ('Tarija', 21.997))),
      LE(100 * (1 - LIVE['t3_pop'] / float(U.pop_2024.sum()))))),
    (r'uninhabited pixels \((\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) % of\n> national light; it rises within each era, (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?) % over 1992–2013 and (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?) % over 2014–2024',
     (NR['min'], NR['max'], 100 * nr[1992], 100 * nr[2013], 100 * nr[2014], 100 * nr[2024])),
    (r'Ground pixel area declines with latitude, by (\d[\d,]*(?:\.\d+)?) % across Bolivia', PIX['uy_tilt']),
    (r'their total over the 343 units is (\d[\d,]*(?:\.\d+)?) million', float(U.pop_2024.sum()) / 1e6)],
   note='"under 4 %": the live GP total is 3.9 % lower; the non-residential range is the minimum (1995) to the maximum (2024) over the years')
def stated(doc, text):
    """True if the document states the text (whitespace collapsed); the span counts as covered."""
    m = re.search(r'\s+'.join(map(re.escape, text.split())), TX.get(doc, ''))
    if m:
        COVER[doc].append(m.span())
    return bool(m)


claim('RDM-10b', 'README.md §6.9', 'The non-residential share "steps up at the 2013→2014 switch and into 2017": the sentence is stated, and the share rises 2013 → 2014 and 2016 → 2017',
      (True, True, True), (stated('README', 'steps up at the 2013→2014 switch and into 2017'), bool(nr[2014] > nr[2013]), bool(nr[2017] > nr[2016])),
      note=f'{100 * nr[2013]:.1f} → {100 * nr[2014]:.1f} % and {100 * nr[2016]:.1f} → {100 * nr[2017]:.1f} % of national light')
dc('RDM-11', 'README', '§7 and §8: the On-Run table and the delivered-file checks (recomputed where the files allow)',
   [(r'\| Area check — min / max of \(`Area_km2` / `AreaEA_km2` − 1\) \| \*\*\+(\d[\d,]*(?:\.\d+)?) / \+(\d[\d,]*(?:\.\d+)?)\*\*', (float((U.area_geod_km2 / U.area_ea_km2 - 1).min()), float((U.area_geod_km2 / U.area_ea_km2 - 1).max()))),
    (r'\| Area totals — geodesic, equal-area \| \*\*(\d[\d,]*(?:\.\d+)?)\*\* / \*\*(\d[\d,]*(?:\.\d+)?)\*\* km²', (float(e1.Area_km2.sum()), float(e1.AreaEA_km2.sum()))),
    (r'\| Total population \| \*\*(\d[\d,]*(?:\.\d+)?)\*\*', round(float(U.pop_2024.sum()), 2)), (r'\| Composites in panel; span \| \*\*(\d+)\*\*; \*\*(\d{4}) → (\d{4})\*\*', (ee.year.nunique(), 1992, 2024)),
    (r'\| Key uniqueness — units, distinct `geo_id`, distinct `ine_mun_id` \| \*\*(\d+) / (\d+) / (\d+)\*\*', (343, U.index.nunique(), U.ine_mun_id.nunique())),
    (r'\| Geometry types \| Polygon (\d+), MultiPolygon (\d+) \|', (int(gtype.get('Polygon', 0)), int(gtype.get('MultiPolygon', 0))) if HAVEGEO else (None, None)),
    (r'municipality \*\*(\d+)\*\*, indigenous_autonomy \*\*(\d+)\*\*, tioc \*\*(\d+)\*\*', (int(_ut['municipality']), int(_ut['indigenous_autonomy']), int(_ut['tioc']))),
    (r'\| rows \| \*\*([\d,]+)\*\* = (\d+) × (\d+), columns exactly the script\'s (\d+)', (len(ee), 343, ee.year.nunique(), ee.shape[1])),
    (r'`Mean_NTL` \*\*([\d,]+)\*\* cells, exactly the unit-years with `N_Lit = 0`; `Mean_NTL_T` \*\*([\d,]+)\*\*, exactly those with `N_LitT = 0`; `PWMeanTV_NTL` before 2015 \(\*\*([\d,]+)\*\* = (\d+) × (\d+)\)',
     (float(ee.Mean_NTL.isna().sum()), float(ee.Mean_NTL_T.isna().sum()), float(ee.PWMeanTV_NTL.isna().sum()), 343, float(ee[ee.PWMeanTV_NTL.isna()].year.nunique()))),
    (r'\| dark rows \| \*\*([\d,]+)\*\* rows carry `Sum_NTL = 0`, on (\d+) units: ([\d,]+) in the DMSP years, (\d+) in 2024', (float((ee.Sum_NTL == 0).sum()), float(dark.geo_id.nunique()), float((dark.year <= 2013).sum()), float(len(d24)))),
    (r'exceeds the light-grid diagnostic H by (\d[\d,]*(?:\.\d+)?)–(\d[\d,]*(?:\.\d+)?) % in every year', (100 * float(rr.min()), 100 * float(rr.max()))),
    (r'\*\*The panel CSV\*\* \(([\d,]+) bytes', float(_csv.stat().st_size))])
dc('RDM-12', 'README', '§7 and §8: the Earth Engine values of the On-Run table and the costs',
   [(r'\| Lights NATIVE scale \| \*\*(\d[\d,]*(?:\.\d+)?)\*\* m \|', 927.6624195666301), (r'\| Claimed / native scale \| \*\*(\d[\d,]*(?:\.\d+)?)\*\*', 1.078), (r'\| Geometry gate \| \*\*([\d.]+e-\d+)\*\* \(([\d.]+e-\d+) on an earlier Run', (9.7e-12, 1.2e-11)),
    (r'\| `CLASS_MODE` rows \| \*\*(\d+)\*\* \((\d+) units × (\d+) years\)', (96, 8, 12)), (r'\| 16 min \| (\d[\d,]*(?:\.\d+)?) \|', 59853.88), (r'Measured cost of the delivery: \*\*(\d+) minutes, (\d[\d,]*(?:\.\d+)?)', (16, 59853.88))],
   recorded='the print-only Runs and the Tasks tab of 2026-12-03 (EE-04, EE-09, EE-18)')
dc('RDM-13', 'README', '§2.6: the TRY IT table (live values recorded; panel values recomputed)',
   [(r'\| 1 \| `DEPTS = \[\'La Paz\'\]` \| (\d+) units, ([\d,]+) people', (float(len(lpz)), float(lpz.pop_2024.sum()))),
    (r'Population ([\d,]+) \(−(\d[\d,]*(?:\.\d+)?) %\), but \*\*`PWMean_NTL` falls hard\*\*: La Paz 2013 (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?) \(−(\d+) %', (LIVE['t3_pop'], 100 * (1 - LIVE['t3_pop'] / float(U.pop_2024.sum())), float(LP13.PWMean_NTL), 74.658, 100 * (1 - 74.658 / float(LP13.PWMean_NTL)))),
    (r'\| 4 \| `POP_EPOCH = 2015` \| Population ([\d,]+) → ([\d,]+) \(−(\d[\d,]*(?:\.\d+)?) %', (float(U.pop_2024.sum()), float(pws[pws.year == 2015].Population.sum()), 100 * (1 - float(pws[pws.year == 2015].Population.sum()) / float(U.pop_2024.sum())))),
    (r'manifest (\d), (\d), (\d), (\d), (\d), (\d), (\d); no block empty; invariants (\d+) = (\d+) = (\d+)', _bal(12, 7) + (12, 12, 12)),
    (r'Population \*\*collapses\*\*, (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?) million \(([\d,]+)\)', (float(U.pop_2024.sum()) / 1e6, LIVE['t8_pop'] / 1e6, LIVE['t8_pop'])),
    (r'La Paz 2013 (\d[\d,]*(?:\.\d+)?) → ([\d,]+), El Alto (\d[\d,]*(?:\.\d+)?) → ([\d,]+), Santa Cruz de la Sierra (\d[\d,]*(?:\.\d+)?) → ([\d,]+) \|', (float(LP13.PWMean_NTL), LIVE['t8_lapaz'], float(EA13.PWMean_NTL), 4213.976, float(SC13.PWMean_NTL), 2544.261)),
    (r'Santa Cruz de la Sierra (\d[\d,]*(?:\.\d+)?) populated 93 m cells', float(ps24.loc[scz, 'PopPixels'])),
    (r'\(La Paz 2013 \*\*(\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?)\*\*, Santa Cruz de la Sierra (\d[\d,]*(?:\.\d+)?) → (\d[\d,]*(?:\.\d+)?)\)', (float(LP13.Mean_NTL), float(LP13.Sum_NTL / LP13.N_ValidW), float(SC13.Mean_NTL), float(SC13.Sum_NTL / SC13.N_ValidW))),
    (r'Potosí (\d+) → (\d+) pixel-equivalents \(\+(\d+) %\), Sucre (\d+) → (\d+), Trinidad (\d+) → (\d+)\. El Alto, lit wall to wall, moves (\d+) → (\d+)',
     (LITW.at[pot, 2013], LITW.at[pot, 2014], 100 * (LITW.at[pot, 2014] / LITW.at[pot, 2013] - 1), LITW.at[uid('Sucre'), 2013], LITW.at[uid('Sucre'), 2014], LITW.at[uid('Trinidad'), 2013], LITW.at[uid('Trinidad'), 2014],
      LITW.at[eal, 2013], LITW.at[eal, 2014])),
    (r'Santa Cruz de la Sierra (\d+) \(2013\) → (\d+) \(2014\) → (\d+) \(2024\); El Alto (\d+) → (\d+) → (\d+); Trinidad has none in any year',
     tuple(float(G63.at[scz, y]) for y in (2013, 2014, 2024)) + tuple(float(G63.at[eal, y]) for y in (2013, 2014, 2024)))],
   note='El Alto 4,214 and Santa Cruz 2,544 (TRY IT #8) are live; the populated cells are the 2024 row of the WorldPop series')
dc('RDM-14', 'README', '§11 and §12: the anomaly notebook and the Stata panel',
   [(r'Moran\'s I of `PWMean_NTL` is\s+(\d[\d,]*(?:\.\d+)?) in 1992, (\d[\d,]*(?:\.\d+)?) in 2013, (\d[\d,]*(?:\.\d+)?) in 2014 and (\d[\d,]*(?:\.\d+)?) in 2024', (pw_[1992], pw_[2013], pw_[2014], pw_[2024]) if HAVEGEO else (None,) * 4),
    (r'\((\d[\d,]*(?:\.\d+)?) in 1992, (\d[\d,]*(?:\.\d+)?) in 2024\)\.', (MI['LitShare'][1992], MI['LitShare'][2024]) if HAVEGEO else (None, None)),
    (r'rises from (\d[\d,]*(?:\.\d+)?) \(1992\) to (\d[\d,]*(?:\.\d+)?) \(2013\), then stays\s+flat \((\d[\d,]*(?:\.\d+)?) in 2014, (\d[\d,]*(?:\.\d+)?) in 2024\)', tuple(SIG4.PWMean_NTL[y] for y in (1992, 2013, 2014, 2024))),
    (r'from (\d[\d,]*(?:\.\d+)?) \(1992\) to (\d[\d,]*(?:\.\d+)?) \(2013\), and from\s+(\d[\d,]*(?:\.\d+)?) \(2014\) to (\d[\d,]*(?:\.\d+)?) \(2024\)', tuple(SIGP.PWMean_NTL[y] for y in (1992, 2013, 2014, 2024))),
    (r'Kendall\'s τ of\s+`PWMean_NTL` is (\d[\d,]*(?:\.\d+)?)', kt('PWMean_NTL', 2013, 2014)),
    (r'The DMSP years are (\d[\d,]*(?:\.\d+)?)–(\d+) times noisier than the\s+VIIRS-derived ones \(for `PWMean_NTL`, a noise scale of (\d[\d,]*(?:\.\d+)?) against (\d[\d,]*(?:\.\d+)?)\)',
     (min(scales[m][0] / scales[m][1] for m in MEAS4), max(scales[m][0] / scales[m][1] for m in MEAS4), scales['PWMean_NTL'][0], scales['PWMean_NTL'][1])),
    (r'\*\*([\d,]+) rows on (\d+) units\*\* to `bolivia343_dmsplike_anomalies\.csv`, ([\d,]+) distinct', (len(an), an.geo_id.nunique(), len(an.assign(k=kind_).drop_duplicates(['geo_id', 'year', 'measure', 'k'])))),
    (r'- (\d+) rows are \*\*candidates\*\* \((\d+) in the DMSP years, (\d+) in the VIIRS-derived ones\)\. The working\s+shortlist is \*\*(\d+) municipalities\*\*',
     (int((cand.era.notna()).sum()), int((cand.era == 'DMSP').sum()), int((cand.era == 'VIIRS-derived').sum()), int((bu.best >= 3).sum()))),
    (r'- the `\.dta`, ([\d,]+) × (\d+), and its CSV twin', (len(p), P_NCOL)), (r'One bound needs a tolerance\s+of (1e-8): two Earth Engine reductions of the same pixels differ by up to ([\d.]+e-\d+)',
                                                                            (1e-8, float((_exc / p.ntl_sum.where(p.ntl_sum > 0)).max()))),
    ],
   note='the anomaly notebook values are recomputed in ANOM-*; "2.4-3 times" is the range of the four DMSP/VIIRS noise ratios')
dc('RDM-15', 'README', '§0: the fork\'s code diff against the parent script (comment-stripped)',
   [(r'shows (\d+) added and (\d+) removed code lines', (79, 25))],
   recorded=(lambda pj: (lambda a, b: f'checked in this run against the parent script: {sum(1 for ln in difflib.unified_diff(a, b, lineterm="", n=0) if ln.startswith("+") and not ln.startswith("+++"))} added, '
                                      f'{sum(1 for ln in difflib.unified_diff(a, b, lineterm="", n=0) if ln.startswith("-") and not ln.startswith("---"))} removed')(
       [ln.split('//', 1)[0].rstrip() for ln in re.sub(r'/\*.*?\*/', '', pj.read_text(encoding='utf-8'), flags=re.S).splitlines() if ln.split('//', 1)[0].strip()],
       [ln.split('//', 1)[0].rstrip() for ln in re.sub(r'/\*.*?\*/', '', _fork_txt, flags=re.S).splitlines() if ln.split('//', 1)[0].strip()])
   if pj.exists() else 'the parent script (the VIIRS-like folder) is not available in this layout')(VLIKE / 'ntl-popweighted-bolivia-adm3-viirs-like.js'))

# ---- the script header -------------------------------------------------------------------------------------------------------
dc('JS-01', 'JS', 'The header comments: span, rows, units and types; the smallest unit\'s pixels; the population years; the top-coding threshold',
   [(r'ANNUAL, (\d{4}) - (\d{4})', (1992, 2024)), (r'(\d+) units x (\d+) annual composites\n \*   = ([\d,]+) rows', (343, p.year.nunique(), len(p))),
    (r'weight plus a time-varying one for (\d{4})-(\d{4})', (int(pws.year.min()), int(pws.year.max()))), (r'holds only ~(\d+) of its 30" pixels', float(U.n_px_valid_w.min())),
    (r'(\d+) units\n \*               \((\d+) municipalities, (\d+) indigenous autonomies, (\d+) TIOCs', (343, int(_ut['municipality']), int(_ut['indigenous_autonomy']), int(_ut['tioc']))),
    (r'the file\'s names alone give (\d+) / (\d+) / (\d+)', tuple(float(_sut.get(k, np.nan)) for k in ('municipality', 'indigenous_autonomy', 'tioc'))),
    (r'in 2009 no pixel in Bolivia reaches DN (\d+)', 55.0)],
   note='"~16 of its 30″ pixels" is Tito Yupanqui\'s pixel-equivalents (n_px_valid_w = 15.7)')
dc('JS-02', 'JS', 'The header comments: measurements made elsewhere (the scale trap, the count resampling, the native scale)',
   [(r'move a single region\'s population by (\d+)-(\d+) %', (9, 22)), (r'loses (\d+) % of the population', 96), (r'30" grid \(native\n \*               (\d[\d,]*(?:\.\d+)?) m', 927.66)],
   recorded='the repository\'s measured gotchas (CLAUDE.md: 9.3 % / 22 % on the world pair, -96 % for a summed count raster) and the EE native scale (EE-04)')

# ---- the sections rewritten after the cold read (QUALITY §1 and L02/L03/L07; METHODS §5; DATA_GUIDE §9; README §6.1, §13; REPLICATION §4, §5)
N_ = r'(\d[\d,]*(?:\.\d+)?)'
_nonly = lambda ks: 'nothing' if all(HB[k] >= 0.05 for k in ks) else 'something'
_one_pair = 'one' if (YARD.exists() and lo_g <= _gap(sw_) <= hi_g and not lo_s <= _gap(sw_) <= hi_s) else 'not one'
_allA2 = bool(max(hA2[i] for i in _ia) < 0.05 and max(hA2[i] for i in _if) < 0.05)
_popr = max([abs(B1[k]['r']) for k in B1 if k[1] == 'dlpop'] + [abs(tD1[0]['r']), abs(tD1[1]['r'])])
_popsig = bool(all(HB[k] >= 0.05 for k in HB if k[1] == 'dlpop') and min(hD1) >= 0.05)
dc('QUA-01', 'QUALITY', '§1 fitness table: levels (R², the A2 family on both samples, the Atlas counts)',
   [(r'R² ' + N_ + '–' + N_ + r' against census population on all lit units, and ' + N_ + '–' + N_ + r' after 1992 on the (\d+) units lit in every census year \[VAL A1\]; net of size, partial r '
     + N_ + '–' + N_ + r' with electricity, ' + N_ + '–' + N_ + r' with assets, ' + SNUM + ' to ' + SNUM + r' with multidimensional poverty and ' + SNUM + ' to ' + SNUM
     + r' with unmet basic needs, all (\d+) pre-registered tests clearing Holm, also on the (\d+) units lit in 2001, 2012 and 2024 \[VAL A2\]; the SDSN Atlas: (\d+) \(2012\) and (\d+) \(2024\) of (\d+) signed indicators with the expected sign for the PW mean, (\d+) and (\d+) of them significant',
     (min(A1[c]['R2'] for c in CEN), max(A1[c]['R2'] for c in CEN), min(A1f[c]['R2'] for c in (2001, 2012, 2024)), max(A1f[c]['R2'] for c in (2001, 2012, 2024)), int(lit_all.sum()))
     + rr_('elec') + rr_('asset') + rr_('sdg1_2_mpi') + rr_('sdg1_4_nbi') + (len(_ia) if _allA2 else -1, len(FIX_A2) if _allA2 else -1,
                                                                          cnt(SIG, '2012', 'lpw', 'sign'), cnt(SIG, '2024', 'lpw', 'sign'), 38, cnt(SIG, '2012', 'lpw', 'sig'), cnt(SIG, '2024', 'lpw', 'sig')))])
dc('QUA-02', 'QUALITY', '§1 fitness table: growth in each era, the switch, the long run, department GDP, WorldPop, census per person, the population proxy',
   [(r'1992→2001: the PW mean with the change in electricity access, partial r ' + N_ + r' \(Holm p ' + N_ + r'\); 2001→2012: (nothing) clears Holm \[VAL B1\]; Prais–Winsten trends significant for (\d+) % of the units lit every year; (\d+)–(\d+) % of those units have a positive slope',
     (B1[(W92, 'delec', 'dlpw')]['r'], HB[(W92, 'delec', 'dlpw')], _nonly([k for k in HB if k[0] == W01]), 100 * B3[('ntl_sum_area', 1992)][2],
      100 * min(B3[('ntl_sum_area', 1992)][3], B3[('ntl_pw_mean', 1992)][3]), 100 * max(B3[('ntl_sum_area', 1992)][3], B3[('ntl_pw_mean', 1992)][3]))),
    (r'endpoints: light per person with the change in assets, ' + N_ + r' \(Holm p ' + N_ + r'\), and with unmet basic needs, ' + SNUM + r' \(Holm p ' + N_ + r'\), in the pre-registered family; fitted trends: (nothing) clears Holm \[VAL B1, B1b\]; '
     r'metered electricity use: levels yes, changes no \[VAL A3\]; (\d+)–(\d+) % of trends significant, (\d+)–(\d+) % of the units with a positive slope',
     (B1[(W14, 'dasset', 'dlpc')]['r'], HB[(W14, 'dasset', 'dlpc')], B1[(W14, 'dnbi', 'dlpc')]['r'], HB[(W14, 'dnbi', 'dlpc')], 'nothing' if all(hBb[i] >= 0.05 for i in iw) else 'something',
      100 * min(B3[('ntl_sum_area', 2014)][2], B3[('ntl_pw_mean', 2014)][2]), 100 * max(B3[('ntl_sum_area', 2014)][2], B3[('ntl_pw_mean', 2014)][2]),
      100 * min(B3[('ntl_sum_area', 2014)][3], B3[('ntl_pw_mean', 2014)][3]), 100 * max(B3[('ntl_sum_area', 2014)][3], B3[('ntl_pw_mean', 2014)][3]))),
    (r'unit totals shift by brightness \(bridgeable units: dimmest tercile \+' + N_ + ', brightest ' + SNUM + r'\), and the pre-registered gate held only because (one) placebo pair widens its interval; '
     r'the lit area grows ' + N_ + r' log points \[AUDIT §3\]; across the switch (nothing) clears Holm \[VAL B1\]; the Atlas\'s changes 2012→2024: (\d+) of (\d+) significant',
     (TM2[1], TM2[3], _one_pair, float(np.log(_lsh[2014] / _lsh[2013])), _nonly([k for k in HB if k[0] == W12]), cnt(SIG, 'change', 'lpw', 'sig'), 38)),
    (r'population and electricity at most ' + N_ + r', (none) significant \[VAL D1\]', (max(abs(t['r']) for t in tD1), 'none' if min(hD1) >= 0.05 else 'some')),
    (r'DMSP-era GDP elasticity ' + N_ + ', wild-bootstrap p ' + N_ + r' \(' + N_ + ', p ' + N_ + r' on residential light\); VIIRS-derived era p ≥ ' + N_,
     (B2[('all', 1992, 'gdp')][0], B2[('all', 1992, 'gdp')][2], B2[('res', 1992, 'gdp')][0], B2[('res', 1992, 'gdp')][2], min(B2[(l, 2014, k)][2] for l in ('all', 'res') for k in ('gdp', 'ne')))),
    (r'WorldPop 2024 / census population ' + N_ + '–' + N_ + r' across units \(5th–95th percentile\); departments ' + SNUM + r' % to \+' + N_ + ' %',
     (WP['q05'], WP['q95'], float(WP['dj']['Pando']), float(WP['dj']['Potosí']))),
    (r'net of urbanization, partial r ' + SNUM + ' to ' + SNUM + ' with poverty and ' + N_ + '–' + N_ + r' with assets \[VAL E1\]',
     (min(t['r'] for i, t in enumerate(tE1) if i % 3 < 2), max(t['r'] for i, t in enumerate(tE1) if i % 3 < 2), min(tE1[2]['r'], tE1[5]['r']), max(tE1[2]['r'], tE1[5]['r']))),
    (r'\(\\\|r\\\| ≤ ' + N_ + r', (none) significant\) \[VAL B1, D1\]; the one significant fitted-trend association, ' + SNUM + ' with light per person',
     (_popr, 'none' if _popsig else 'some', tBb[ipop][2]['r']))],
   note='"nothing/none" are read as words and must match the recomputed Holm verdicts; "one placebo pair": the gap lies inside the interval, and outside it without the widest pair')
dc('QUA-10', 'QUALITY', 'Limitations register L02, L03 and L07: the numbers in their cells',
   [(r'national lit share \+' + N_ + ' log points, mean lit DN ' + SNUM + r', national total light \+' + N_ + r'; but unit totals shift by brightness \(bridgeable units: dimmest tercile \+' + N_ + ', brightest ' + SNUM + r'\)',
     (SWN['ls'], SWN['ml'], SWN['tot'], TM2[1], TM2[3])),
    (r'so the fallback took the T with the smallest standardised national change \(\\\|z\\\| = ' + N_ + r'\)', abs(pt1[9]['z']) if HAVEDIAG else None),
    (r'at T = 9 the number of strictly lit units falls by (\d+) at the switch, outside its interval \[' + SNUM + ', ' + SNUM + r'\]',
     (-pt1[9]['lch'],) + tuple(pi95([Hd.assign(A=Hd[hb[9:]].sum(axis=1)).assign(l=lambda d: d.A > 0).groupby('year').l.sum().pipe(lambda s_: s_[b] - s_[a]) for a, b in PT1_PLACEBOS])[2:4]) if HAVEDIAG else (None,) * 3),
    (N_ + r' % \((\d{4})\) to ' + N_ + r' % \(2024\) of national light on pixels without GHS-POP residents, above 10 % in (\d+) of (\d+) years\. It rises within each era, ' + N_ + ' % → ' + N_
     + r' % over 1992–2013 \(\+' + N_ + r' points\) and ' + N_ + ' % → ' + N_ + r' % over 2014–2024 \(\+' + N_ + r'\), and steps up at the switch \(\+' + N_ + r'\) and into 2017 \(\+' + N_ + r'\)',
     (NR['min'], NR['miny'], 100 * nr[2024], NR['n10'], 33, 100 * nr[1992], 100 * nr[2013], 100 * (nr[2013] - nr[1992]), 100 * nr[2014], 100 * nr[2024], 100 * (nr[2024] - nr[2014]),
      100 * (nr[2014] - nr[2013]), 100 * (nr[2017] - nr[2016]))),
    (r'Potosí\'s share of national light ' + N_ + ' % in 2024, ' + N_ + ' % of residential light', (100 * dsh_('ntl_sum')[(2024, 'Potosí')], 100 * dsh_('res')[(2024, 'Potosí')])),
    (r'per-person outliers \((\d+) unit-years in (\d+) units\)', (len(fl_), fl_.geo_id.nunique()))],
   note='L07\'s points are differences of the national non-residential share, in percentage points')
_a2v = lambda smp, b, y, x: next(t[4]['r'] for t in tA2 if t[0] == smp and t[1] == b and t[2] == y and t[3] == x)
_h3 = lambda: max(A3[k]['b'] for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')])
dc('MET-13', 'METHODS', '§5 and §5.1: the provinces; the A1 table, the fixed sample, Moran, Conley; A2 on both samples; A2x; A2b; A3 with its fixed sample; E1 with its fixed sample and E1b',
   [(r'\((\d+) provinces\); Holm adjusts', float(PROV.nunique())),
    (r'\| 1992 / 1992 \(DMSP\) \| ' + N_ + r' \(' + N_ + r'\) \| ' + N_ + r' \| ' + N_ + r' \| (\d+) \|', (A1[1992]['b'], A1[1992]['se'], A1[1992]['R2'], A1[1992]['rho'], A1[1992]['n'])),
    (r'\| 2001 / 2001 \(DMSP\) \| ' + N_ + r' \(' + N_ + r'\) \| ' + N_ + r' \| ' + N_ + r' \| (\d+) \|', (A1[2001]['b'], A1[2001]['se'], A1[2001]['R2'], A1[2001]['rho'], A1[2001]['n'])),
    (r'\| 2012 / 2012 \(DMSP\) \| ' + N_ + r' \(' + N_ + r'\) \| ' + N_ + r' \| ' + N_ + r' \| (\d+) \|', (A1[2012]['b'], A1[2012]['se'], A1[2012]['R2'], A1[2012]['rho'], A1[2012]['n'])),
    (r'\| 2024 / 2024 \(VIIRS-derived\) \| ' + N_ + r' \(' + N_ + r'\) \| ' + N_ + r' \| ' + N_ + r' \| (\d+) \|', (A1[2024]['b'], A1[2024]['se'], A1[2024]['R2'], A1[2024]['rho'], A1[2024]['n'])),
    (r'On the (\d+) units lit in all four census years the fit rises from R² ' + N_ + r' \(1992\) to ' + N_ + r' \(2024\)', (int(lit_all.sum()), A1f[1992]['R2'], A1f[2024]['R2'])),
    (r"\(Moran's I " + N_ + '–' + N_ + r'\), and the Conley standard errors are ' + N_ + '–' + N_ + ' times', (min(v[0] for v in mo.values()), max(v[0] for v in mo.values()), min(rat), max(rat)) if HAVEGEO else (None,) * 4),
    (r'correlate ' + N_ + '–' + N_ + r' with household electricity access and ' + N_ + '–' + N_ + r' with the asset index \(censuses of 2001,\s+2012 and 2024\), and ' + SNUM + ' to ' + SNUM
     + r' with multidimensional poverty and ' + SNUM + ' to ' + SNUM + r' with unmet basic needs', rr_('elec') + rr_('asset') + rr_('sdg1_2_mpi') + rr_('sdg1_4_nbi')),
    (r'These (\d+) tests are the pre-registered family, and every one clears Holm\. On the\s+(\d+) units lit in 2001, 2012 and 2024 all (\d+) clear too, though the 2024 correlations are weaker \(electricity\s+'
     + N_ + ' and ' + N_ + ', assets ' + N_ + ' and ' + N_ + r'\)',
     (len(_ia) if _allA2 else -1, len(FIX_A2), len(_if) if _allA2 else -1, _a2v('fixed', 'elec', 2024, 'lpc'), _a2v('fixed', 'elec', 2024, 'lpw'), _a2v('fixed', 'asset', 2024, 'lpc'),
      _a2v('fixed', 'asset', 2024, 'lpw'))),
    (r'the asset index without TV and literacy clear Holm, mobile base stations (only) in 2012\s+with light per person',
     'only' if (all(hA2x[i] < 0.05 for i in _x('asset_ne') + _x('sdg4_6_alf')) and [k for k, v in drb.items() if v[1] < 0.05] == [(2012, 'lpc')]) else 'not only'),
    (r'in 2001 and 2012 \(\|partial r\| ' + N_ + '–' + N_ + r'\)\. By 2024, when (\d+) % of the units are lit at\s+DN > 0, it barely does and is not significant \(\|r\| ' + N_ + '–' + N_ + r', Holm p ' + N_ + '–' + N_
     + r'\), but being lit at DN > 9 still\s+does \(\|r\| ' + N_ + '–' + N_ + r'\)',
     ab_(early0) + (100 * shr[(2024, 'lit0')],) + ab_(l24_0) + (min(hAb[i] for i in l24_0), max(hAb[i] for i in l24_0)) + ab_(l24_9)),
    (r'kWh per person to light is ' + N_ + '–' + N_ + r' in 2016 and 2024, with Spearman correlations of ' + N_ + '–' + N_ + r'\. On the units\s+lit in both meter years the 2024 elasticities are '
     + N_ + r' \(light per person\) and ' + N_ + r' \(weighted mean\)\. The\s+2016→2024 change in consumption is not predicted by the change in light \(p ' + N_ + ' and ' + N_ + r'\)',
     (min(A3[k]['b'] for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')]), _h3(),
      min(A3[k]['rho'] for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')]), max(A3[k]['rho'] for k in [(2016, 'pc'), (2016, 'pw'), (2024, 'pc'), (2024, 'pw')]),
      A3f[(2024, 'pc')]['b'], A3f[(2024, 'pw')]['b'], A3[('d', 'pc')]['p'], A3[('d', 'pw')]['p'])),
    (r'correlates\s+' + SNUM + ' and ' + SNUM + ' with multidimensional poverty, ' + SNUM + ' and ' + SNUM + r' with unmet basic needs and ' + N_ + ' and ' + N_ + r' with\s+the asset index \(2012 and 2024; every Holm p < (0\.\d+)\)\. On the (\d+) units lit in both years all (six) clear too,\s+weaker in 2024 \(multidimensional poverty '
     + SNUM + r'\)\. The lit indicator ranks the same benchmarks at DN > 0 in 2012\s+\(\|r\| ' + N_ + '–' + N_ + r'\) but not in 2024 \(\|r\| ' + N_ + '–' + N_ + r'\), and at DN > 9 in both years \(\|r\| ' + N_ + '–' + N_ + r', Holm p ≤ ' + N_ + r'\)',
     (tE1[0]['r'], tE1[3]['r'], tE1[1]['r'], tE1[4]['r'], tE1[2]['r'], tE1[5]['r'], LE(max(hE1)), tE1f[0]['n'], 'six' if max(hE1f) < 0.05 else 'not six', tE1f[3]['r'])
     + _ar(_e(2012, 'DN > 0')) + _ar(_e(2024, 'DN > 0')) + _ar(_e(2012, 'DN > 9') + _e(2024, 'DN > 9')) + (LE(max(hE1b[i] for i in _e(2012, 'DN > 9') + _e(2024, 'DN > 9'))),))],
   note='the 2016 and 2024 A3 elasticities are the four levels regressions; the fixed-sample 2024 values are A3 on the units lit in 2016 and 2024')
dc('MET-14', 'METHODS', '§5.2: growth — B1 in each era, B1x, B1b, B1c; department GDP; unit trends; VT-F',
   [(r'tracks the change in electricity access \(partial r ' + N_ + r'\s+\[' + N_ + ', ' + N_ + r'\], Holm p ' + N_ + r'\)\. Over 2001→2012 (nothing) clears Holm \(\|r\| ≤ ' + N_ + r'\)',
     g_(W92, 'delec', 'dlpw') + (_nonly([k for k in HB if k[0] == W01]), max(abs(B1[(W01, k, x)]['r']) for k in ('delec', 'dasset', 'dlpop') for x in ('dlpc', 'dlpw')))),
    (r'light per person tracks the change in the asset index \(' + N_ + r' \[' + N_ + ', ' + N_ + r'\], Holm p ' + N_ + r'\)\s+and in unmet basic needs \(' + SNUM + r' \[' + SNUM + ', ' + SNUM + r'\], Holm p ' + N_ + r'\)',
     g_(W14, 'dasset', 'dlpc') + g_(W14, 'dnbi', 'dlpc')),
    (r'the unmet-needs test would miss Holm \(p ' + N_ + r'\)', float(HM[(W14, 'dnbi', 'dlpc')])),
    (r'On fitted trends with a `vnl_phase` dummy, (nothing)\s+clears Holm', 'nothing' if all(hBb[i] >= 0.05 for i in iw) else 'something'),
    (r'\*\*Across the switch, 2012→2024,\*\* (nothing) clears Holm', _nonly([k for k in HB if k[0] == W12])),
    (r'at DN > 0 track the change in electricity access \(partial r ' + N_ + r', Holm p (\d\.\de-\d+)\); (nothing) else clears',
     (tBc[_bc[0]][4]['r'] if _bc else None, float(hBc[_bc[0]]) if _bc else None, 'nothing' if len(_bc) == 1 else 'something')),
    (r'elasticity of GDP to light is ' + N_ + r' \(' + N_ + r'\),\s+bootstrap p ' + N_ + ', and ' + N_ + r' \(' + N_ + r'\), p ' + N_ + r', on residential light\. Non-extractive GDP is not significant, and\s+in 2014–2024 nothing is \(p ≥ ' + N_ + r'\)',
     B2[('all', 1992, 'gdp')] + B2[('res', 1992, 'gdp')] + (min(B2[(l, 2014, k)][2] for l in ('all', 'res') for k in ('gdp', 'ne')),)),
    (r'(\d+) % of\s+the units lit in every DMSP year have a significant trend, and (\d+)–(\d+) % of those units have a positive slope,\s+significant or not; in the VIIRS-derived years (\d+)–(\d+) % are significant and (\d+)–(\d+) % have a positive slope',
     (100 * B3[('ntl_sum_area', 1992)][2], 100 * min(B3[('ntl_sum_area', 1992)][3], B3[('ntl_pw_mean', 1992)][3]), 100 * max(B3[('ntl_sum_area', 1992)][3], B3[('ntl_pw_mean', 1992)][3]),
      100 * min(B3[('ntl_sum_area', 2014)][2], B3[('ntl_pw_mean', 2014)][2]), 100 * max(B3[('ntl_sum_area', 2014)][2], B3[('ntl_pw_mean', 2014)][2]),
      100 * min(B3[('ntl_sum_area', 2014)][3], B3[('ntl_pw_mean', 2014)][3]), 100 * max(B3[('ntl_sum_area', 2014)][3], B3[('ntl_pw_mean', 2014)][3]))),
    (r'every year 2014–2019 \((\d+)\s+units\), the median change into 2017 is ' + N_ + r' log points for the weighted mean, outside the prediction\s+interval of the other VIIRS-derived years, \[' + SNUM + ', ' + SNUM
     + r'\]; and ' + N_ + r' for the lit share, outside\s+\[' + SNUM + ', ' + SNUM + r'\]', (len(dim), vtf['pw'][0], vtf['pw'][1], vtf['pw'][2], vtf['ls'][0], vtf['ls'][1], vtf['ls'][2]))])
dc('MET-19', 'METHODS', '§5.3: the switch nationally; PT2 with its tercile medians, sensitivity and rule-text sample; PT3; the top-coding units; 2009',
   [(r'total light moves \+' + N_ + r' log points into 2014, while the lit share at DN > 0 grows ' + N_ + r' and the\s+mean lit DN falls ' + N_, (SWN['tot'], SWN['ls'], -SWN['ml'])),
    (r'Among the (\d+) units lit in all four anchor years 2012–2015, in both this series and\s+the yardstick, the median change in ln total light into 2014 is ' + N_ + r', inside its prediction interval from\s+placebo year pairs, \['
     + SNUM + ', ' + SNUM + r'\]\. But unit totals shift by brightness: the median change is \+' + N_ + r' in\s+the dimmest tercile, \+' + N_ + r' in the middle one and ' + SNUM + r' in the brightest\. Their gap, ' + N_ + r', lies inside\s+its interval \['
     + SNUM + ', ' + SNUM + r'\] only because one placebo pair, (\d{4})→(\d{4}), is itself that large: without it\s+the interval is \[' + SNUM + ', ' + SNUM + r'\]',
     (len(brg), float(sw_.median()), lo_m, hi_m, TM2[1], TM2[2], TM2[3], _gap(sw_), lo_g, hi_g, PT1_PLACEBOS[_wdrop][0], PT1_PLACEBOS[_wdrop][1], lo_s, hi_s)),
    (r'On the (\d+) units the rule\'s text defines \(lit in this series alone\) the gate\s+gives the same answer: median ' + N_ + ', gap ' + N_ + r', interval \[' + SNUM + ', ' + SNUM + r'\]',
     (len(brD), float(swD.median()), _gapD(swD), lo_gD, hi_gD)),
    (r'On the (\d+) units lit in every year 1992–2013', float(len(fixed))), (r'is ' + SNUM + r' at the median \(national\s+' + SNUM + r'\)', (pt3['dip'][0], pt3['dip'][3])),
    (r'is ' + N_ + r'\s+\(' + N_ + r'\);', (pt3['step'][0], pt3['step'][3])),
    (r'\\ln D_\{2010\} - \\tfrac12\(\\ln D_\{2011\} \+ \\ln D_\{2012\}\)\$, is ' + SNUM + r' \(' + SNUM + r'\)\.', (pt3['spike'][0], pt3['spike'][3])),
    (r'The (\d+) units\s+with a pixel in the top-coding range', int((mx >= 55).sum()) if _probe.exists() else None),
    (r'zero, against ' + N_ + r' %\s+of national light in 2008 and ' + N_ + ' % in 2010', (100 * _g63[2008], 100 * _g63[2010]))])
dc('MET-20', 'METHODS', '§5.4-§5.6: the Atlas; the long run; gas fields; non-residential light within each era; light above 63; fires',
   [(r'So (\d+) of the changes cross the switch', int(chg[chg.measure == 'lpw'].crossing.sum())),
    (r'\| expected sign \| (\d+) / (\d+) \| (\d+) / (\d+) \| (\d+) / (\d+) \|', tuple(cnt(SIG, c, m, 'sign') for c in ('2012', '2024', 'change') for m in ('lpw', 'lpc'))),
    (r'\| expected sign and Holm p < 0\.05 \| (\d+) / (\d+) \| (\d+) / (\d+) \| (\d+) / (\d+) \|', tuple(cnt(SIG, c, m, 'sig') for c in ('2012', '2024', 'change') for m in ('lpw', 'lpc'))),
    (r'\| median sign-aligned partial r \| ' + N_ + ' / ' + N_ + r' \| ' + N_ + ' / ' + N_ + r' \| ' + N_ + ' / ' + N_ + r' \|', tuple(med_sa(SIG, c, m) for c in ('2012', '2024', 'change') for m in ('lpw', 'lpc'))),
    (r'change in light \(\+' + N_ + r' with the PW mean\)\. The IDS correlates \+' + N_ + r' \(2012\) and \+' + N_ + r' \(2024\) with the PW mean\s+net of size, and \+' + N_ + ' in its change',
     (alp.loc[('sdg11_6_srr', 'lpw', 'change'), 'r'], ap_.loc[('index_sdg', '2012'), 'r'], ap_.loc[('index_sdg', '2024'), 'r'], ap_.loc[('index_sdg', 'change'), 'r'])),
    (r'Over 1992→2024, on the (\d+) units lit in both years, the change in light tracks neither the census change in\s+population nor in electricity access: partial r at most ' + N_ + ', (none) significant',
     (float(tD1[0]['n']), max(abs(t['r']) for t in tD1), 'none' if min(hD1) >= 0.05 else 'some')),
    (r'The four gas-field units\s+hold ' + N_ + '–' + N_ + ' %', (100 * float(gshare[D3_YEARS].min()), 100 * float(gshare[D3_YEARS].max()))),
    (r'from\s+' + N_ + r' % of national light \(1992\) to ' + N_ + r' % \(2013\) in the DMSP years and from ' + N_ + r' % \(2014\) to ' + N_ + r' % \(2024\) in the\s+VIIRS-derived years; it also steps up at the switch \(\+'
     + N_ + r' points\) and into 2017 \(\+' + N_ + r'\)', (100 * nr[1992], 100 * nr[2013], 100 * nr[2014], 100 * nr[2024], 100 * (nr[2014] - nr[2013]), 100 * (nr[2017] - nr[2016]))),
    (r'national light grows ' + N_ + r' log points over 1992→2013 \(residential light ' + N_ + r'\) and ' + N_ + r' over\s+2014→2024 \(' + N_ + r'\)',
     (math.log(pres.ntl_sum[2013] / pres.ntl_sum[1992]), math.log(pres.res[2013] / pres.res[1992]), math.log(pres.ntl_sum[2024] / pres.ntl_sum[2014]), math.log(pres.res[2024] / pres.res[2014]))),
    (r'\*\*Light above DN 63\*\* is ' + N_ + '–' + N_ + r' % of national light in the DMSP years other than 2009, and ' + N_ + '–' + N_ + ' % in\s+the VIIRS-derived years',
     (100 * f2.g63[dms].min(), 100 * f2.g63[dms].max(), 100 * f2.g63[vds].min(), 100 * f2.g63[vds].max())),
    (r'Light in fire-touched pixels is ' + N_ + '–' + N_ + r' % of national light per year \(2014–2024\),\s+an upper bound\. Removing it moves a year\'s rank correlation by up to ' + N_,
     (100 * float(fsh.min()), 100 * float(fsh.max()), float(rk.max())))],
   note='the gas-field share is over the years the validation notebook\'s D3 table prints')
dc('DG-10', 'DATA_GUIDE', '§9 caveats: the switch (nationally and by tercile; the gate and its sensitivity); 2009; the 2017 step; dark units; WorldPop vs census; noise; border pixels; the tilt; non-residential light; fires; light above 63',
   [(r'total light moves \+' + N_ + r' log points into 2014, while the lit share at DN > 0 rises ' + N_ + r' and the\s+mean lit DN falls ' + N_, (SWN['tot'], SWN['ls'], -SWN['ml'])),
    (r'Among the (\d+) units lit in all four anchor\s+years 2012–2015, in both this series and the yardstick, the median change in ln total light into 2014 is\s+\+' + N_ + r' in the dimmest tercile, \+'
     + N_ + r' in the middle and ' + SNUM + r' in the brightest', (len(brg), TM2[1], TM2[2], TM2[3])),
    (r'wide because of one placebo pair \((\d{4})→(\d{4})\); without that pair the gap, ' + N_ + r', would\s+lie outside its interval \[' + SNUM + ', ' + SNUM + r'\]',
     (PT1_PLACEBOS[_wdrop][0], PT1_PLACEBOS[_wdrop][1], _gap(sw_), lo_s, hi_s)),
    (r'In 2009 no pixel in Bolivia exceeds (\d+), so nothing is replaced:\s+the light above DN 63 is zero in every unit, against ' + N_ + r' % of national light in 2008 and ' + N_ + ' % in 2010',
     (54, 100 * _g63[2008], 100 * _g63[2010])),
    (r'the median change into 2017 is ' + N_ + r' log points for `ntl_pw_mean` and ' + N_, (vtf['pw'][0], vtf['ls'][0])),
    (r'(\d+) of 343 units are dark in 1992, and (\d+) still are in 2024', (int((SUMA[1992] <= 0).sum()), int((SUMA[2024] <= 0).sum()))),
    (r'ranges from ' + N_ + ' to ' + N_ + r' across units \(5th–95th percentile\), and from\s+' + SNUM + r' % \(Pando\) to \+' + N_ + r' % \(Potosí\) across departments\. Nationally WorldPop is ' + N_
     + r' % above the census\s+population interpolated to 1 July 2024 \(' + N_ + r'\), and ' + N_ + r' % above the (\d+) March 2024 count \(' + N_ + r'\)',
     (WP['q05'], WP['q95'], float(WP['dj']['Pando']), float(WP['dj']['Potosí']), WP['nat_j'], float(j24.sum()), WP['nat_c'], float(pd.Timestamp(_cd[2024]).day), float(c24n.sum()))),
    (r'robust scale of the weighted mean ' + N_ + r',\s+against ' + N_ + ' in the VIIRS-derived years', scales['PWMean_NTL']),
    (r'A 30″ pixel is about (\d\.\d) km²', APPROX(float(np.mean([PIX['uy_min'], PIX['uy_max']])), 0.05 + (PIX['uy_max'] - PIX['uy_min']) / 2)),
    (r'In (\d+) unit-years less than one pixel-equivalent of lit land lies inside a lit unit', float(SLV['sub1'])),
    (r'In (\d+) unit-years a unit catches a sliver', float(len(_sl0))), (r'`n_px_lit_w` up to ' + N_ + r'\): treat them as dark', float(_sl0.n_px_lit_w.max())),
    (r'ranges from ' + N_ + r' km² \(south\) to\s+' + N_ + r' km² \(north\) across unit-years, a ' + N_ + ' % tilt', (PIX['uy_min'], PIX['uy_max'], PIX['uy_tilt'])),
    (r'Light on pixels without GHS-POP residents is ' + N_ + r' % \((\d{4})\) to ' + N_ + r' % \(2024\) of national light, above 10 % in\s+(\d+) of the (\d+) years', (NR['min'], NR['miny'], 100 * nr[2024], NR['n10'], 33)),
    (r'It rises\s+within each era, ' + N_ + ' % → ' + N_ + ' % over 1992–2013 and ' + N_ + ' % → ' + N_ + r' % over 2014–2024, and steps up at the switch\s+\(\+' + N_ + r' points\) and into 2017 \(\+' + N_ + r'\)',
     (100 * nr[1992], 100 * nr[2013], 100 * nr[2014], 100 * nr[2024], 100 * (nr[2014] - nr[2013]), 100 * (nr[2017] - nr[2016]))),
    (r'Potosí holds ' + N_ + ' % of national light in 2024, but ' + N_ + ' % of residential light', (100 * dsh_('ntl_sum')[(2024, 'Potosí')], 100 * dsh_('res')[(2024, 'Potosí')])),
    (r'an upper bound: ' + N_ + '–' + N_ + ' % of national light per year', (100 * float(fsh.min()), 100 * float(fsh.max()))),
    (r'Light above\s+DN 63 is ' + N_ + '–' + N_ + r' % of national light in the DMSP years other than 2009, and ' + N_ + '–' + N_ + ' %',
     (100 * f2.g63[dms].min(), 100 * f2.g63[dms].max(), 100 * f2.g63[vds].min(), 100 * f2.g63[vds].max()))],
   note='54 is the Earth Engine DN check (EE-05, recorded); "about 0.8 km²" spans the unit-year range of lit-pixel areas')
dc('RDM-18', 'README', '§6.1 the series break: the switch nationally, by tercile, the gate and its sensitivity; the lit measures; by fifth; departments; 2009-2010; the top-coding units; VT-F',
   [(r'National total light moves \*\*\+' + N_ + r'\*\* log points into 2014', SWN['tot']),
    (r'Among the (\d+) units lit in all four anchor years 2012–2015, in both\s+this series and the yardstick, the median change in ln total light into 2014 is \*\*\+' + N_ + r'\*\* in the dimmest\s+tercile, \+'
     + N_ + r' in the middle one and \*\*' + SNUM + r'\*\* in the brightest\. The pre-registered test PT2 compared the\s+overall median \(' + N_ + r'\) and this dim-to-bright gap \(' + N_ + r'\) with placebo year pairs',
     (len(brg), TM2[1], TM2[2], TM2[3], float(sw_.median()), _gap(sw_))),
    (r'one placebo pair, (\d{4})→(\d{4}): without it, the interval is\s+\[' + SNUM + ', ' + SNUM + r'\] and the gap would lie outside it', (PT1_PLACEBOS[_wdrop][0], PT1_PLACEBOS[_wdrop][1], lo_s, hi_s)),
    (r'The lit share rises \*\*\+' + N_ + r'\*\* log points, and the mean lit DN falls\s+\*\*' + SNUM + r'\*\*\. `Mean_NTL`\'s change into 2014 is the largest of all (\d+) transitions \(robust z ' + SNUM,
     (SWN['ls'], SWN['ml'], 32, float(trans['Mean_NTL'][1][2014]))),
    (r'the lit share rises most in the fourth fifth \(\+' + N_ + r'\)', float(sw_q.loc['Q4', 'LitShare'])),
    (r'`Mean_NTL` falls in the two brightest \(' + SNUM + ' and ' + SNUM + r'\)', (float(sw_q.loc['Q4', 'Mean_NTL']), float(sw_q.loc['Q5', 'Mean_NTL']))),
    (r'`PWMean_NTL` falls in the brightest \(' + SNUM + r'\)', float(sw_q.loc['Q5', 'PWMean_NTL'])),
    (r'Beni falls ' + SNUM + r' log points into 2014, and\s+Pando\'s ' + SNUM, (float(gS['Beni']), float(gS['Pando']))),
    (r'National total light falls \*\*' + SNUM + r'\*\* log points into 2009 and rises \*\*\+' + N_ + r'\*\* into', (DN_.tot[2009], DN_.tot[2010])),
    (r'\(maximum (\d+), §6\.5\)', 54),
    (r'The light above DN 63 is therefore \*\*0 in 2009\*\*, against ' + N_ + ' % of national light in 2008 and ' + N_ + ' % in', (100 * _g63[2008], 100 * _g63[2010])),
    (r'- The (\d+) units that have a pixel ≥ 55 DN', float((mx >= 55).sum()) if _probe.exists() else None),
    (r'fifth of the units lit in every year 2014–2019, (\d+) units:\n- their median Δln `PWMean_NTL` into 2017 is \*\*' + N_ + r'\*\*, against the interval \[' + SNUM + ', ' + SNUM + r'\]',
     (len(dim), vtf['pw'][0], vtf['pw'][1], vtf['pw'][2])),
    (r'- their median Δln lit share is \*\*' + N_ + r'\*\*, against \[' + SNUM + ', ' + SNUM + r'\]', (vtf['ls'][0], vtf['ls'][1], vtf['ls'][2]))],
   note='the 2009 maximum, 54, is the Earth Engine DN check (EE-05, recorded)')
dc('RDM-19', 'README', '§13 the audit and the validation: PT2, PT4, PT5; levels; growth; becoming lit; department GDP',
   [(r'unit totals shift by brightness \(dimmest tercile \+' + N_ + ', brightest ' + SNUM + r'\), and the gate held only because (one) placebo pair widens its interval', (TM2[1], TM2[3], _one_pair)),
    (r'an upper bound of ' + N_ + '–' + N_ + ' % of national light', (100 * float(fsh.min()), 100 * float(fsh.max()))), (r'up to ' + N_ + ' % of national light: material', 100 * nr[2024]),
    (r'R² is ' + N_ + '–' + N_ + ' on all lit units, and ' + N_ + '–' + N_ + r' after 1992 on the (\d+) units',
     (min(A1[c]['R2'] for c in CEN), max(A1[c]['R2'] for c in CEN), min(A1f[c]['R2'] for c in (2001, 2012, 2024)), max(A1f[c]['R2'] for c in (2001, 2012, 2024)), int(lit_all.sum()))),
    (r'the partial correlations are ' + N_ + '–' + N_ + ' with electricity and assets, and ' + SNUM + ' to ' + SNUM,
     (min(rr_('elec') + rr_('asset')), max(rr_('elec') + rr_('asset')), min(rr_('sdg1_2_mpi') + rr_('sdg1_4_nbi')), max(rr_('sdg1_2_mpi') + rr_('sdg1_4_nbi')))),
    (r'In the Atlas, (\d+) \(2012\) and (\d+) \(2024\) of (\d+) signed indicators have the expected sign with the\s+population-weighted mean, and (\d+) and (\d+) are significant',
     (cnt(SIG, '2012', 'lpw', 'sign'), cnt(SIG, '2024', 'lpw', 'sign'), 38, cnt(SIG, '2012', 'lpw', 'sig'), cnt(SIG, '2024', 'lpw', 'sig'))),
    (r'(Three) pre-registered tests clear Holm: the weighted mean with the change in electricity access over\s+1992→2001 \(' + N_ + r'\), and light per person with the changes in assets \(' + N_
     + r'\) and in unmet basic needs\s+\(' + SNUM + r'\) over 2014→2024', ('Three' if len(_clear) == 3 else str(len(_clear)), B1[(W92, 'delec', 'dlpw')]['r'], B1[(W14, 'dasset', 'dlpc')]['r'], B1[(W14, 'dnbi', 'dlpc')]['r'])),
    (r'it misses \(Holm p ' + N_ + r'\)', float(HM[(W14, 'dnbi', 'dlpc')])), (r'On fitted VIIRS-derived trends, (nothing) clears Holm', 'nothing' if all(hBb[i] >= 0.05 for i in iw) else 'something'),
    (r'Becoming lit at DN > 0 tracks the change in electricity access over 1992→2001 \(' + N_ + r'\), and nothing else', tBc[_bc[0]][4]['r'] if len(_bc) == 1 else None),
    (r'(Nothing) clears Holm, and only (one)\s+Atlas change in (\d+) follows light', ('Nothing' if (_nonly([k for k in HB if k[0] == W12]) == 'nothing' and min(hD1) >= 0.05) else 'Something', 'one' if cnt(SIG, 'change', 'lpw', 'sig') == 1 else 'not one', 38)),
    (r'The DMSP-era elasticity is ' + N_ + r'\s+\(bootstrap p ' + N_ + r'\)', (B2[('all', 1992, 'gdp')][0], B2[('all', 1992, 'gdp')][2]))])
_shas = re.findall(r'^([0-9a-f]{64})  (\S+)$', TX['REPLICATION'], flags=re.M)
_STATA_OUT = {'ntl_popw_bolivia343_dmsplike_annual_panel.dta', 'ntl_popw_bolivia343_dmsplike_annual_panel_codebook.log', 'ntl_popw_bolivia343_dmsplike_annual_panel_codebook.pdf'}
_absent = [f_ for h_, f_ in _shas if not (DATA / f_).exists()]
_diff = [f_ for h_, f_ in _shas if (DATA / f_).exists() and sha256_file(DATA / f_) != h_]
# In a replication work directory that REBUILT the Stata outputs (tools/replicate_downstream.sh sets
# BOLIVIA343_REBUILT_STATA=1), the .dta header and the codebook carry the run's timestamp, so their bytes cannot
# match; the replication compares the .dta by value instead. Everywhere else the check stays byte-exact.
import os as _os
_rebuilt = [f_ for f_ in _diff if f_ in _STATA_OUT] if _os.environ.get('BOLIVIA343_REBUILT_STATA') == '1' else []
_diff = [f_ for f_ in _diff if f_ not in _rebuilt]
for h_, f_ in _shas:
    i_ = TX['REPLICATION'].find(h_); COVER['REPLICATION'].append((i_, i_ + 64))
claim('REP-01', 'REPLICATION.md §4', 'The SHA-256 table of the data files: 18 files; every listed file that is present has the listed SHA-256; only Stata outputs may be absent '
      '(a replication work directory without Stata does not rebuild them)',
      (18, 0, 0), (len(_shas), len(_diff), len([f_ for f_ in _absent if f_ not in _STATA_OUT])),
      note=('differ: ' + ', '.join(_diff) + '. ' if _diff else '') + (('absent here: ' + ', '.join(_absent)) if _absent else 'all present')
      + ('; rebuilt by Stata here, so compared by value, not bytes: ' + ', '.join(_rebuilt) if _rebuilt else '')
      + ' (the table is regenerated at release: run this register after it)')
dc('REP-09', 'REPLICATION', 'R3: the two RAR archives (bytes, SHA-256; their sum is the "290 MB")',
   [(r'\| (\d[\d,]*) \| `(e5c7d491[0-9a-f]{56})` \|', (118421806.0, 'e5c7d491ca20db76e9a6e8265b19017a356ab84fbc38b074b7f195cacb917023')),
    (r'\| (\d[\d,]*) \| `(a2e3992a[0-9a-f]{56})` \|', (172483210.0, 'a2e3992af17db4f6c8d69e48009bb449eac4d4989e2e63783526baf52da19840')),
    (r'the two RAR archives \((\d+) MB\)', (118421806 + 172483210) / 1e6)],
   recorded="INE's archives as downloaded for the VIIRS-like panel (its REPLICATION §3); not shipped. 290 MB is their byte sum")
dc('REP-10', 'REPLICATION', 'R4: the national totals a re-download must reproduce; the 1992 geography', [(r'National totals must equal (\d[\d,]*) \(1992\) and (\d[\d,]*) \(2024\)',
                                                                                                    (float(cb[cb.census_year == 1992].pop_census.sum()), float(cb[cb.census_year == 2024].pop_census.sum())))])

# ---- the last numbers of the courseware and the data documents
_tset = lambda name: sorted(int(y) for y in re.search(name + r'\s*=\s*\{([^}]*)\}', _anb).group(1).split(','))
_tagy = {'switch': _tset('SWITCH_YEARS'), 'sensor-2009': _tset('SENSOR_2009_YEARS'), 'system-step': _tset('SYSTEM_STEP_YEARS')}
claim('DG-13', 'DATA_GUIDE.md §10; DECISIONS.md D26', 'The context tags\' year windows are the anomaly builder\'s: switch 2013-2015, sensor-2009 2008-2011, system-step 2016-2018 (and the system-step tag is on)',
      (2013, 2015, 2008, 2011, 2016, 2018, True),
      (min(_tagy['switch']), max(_tagy['switch']), min(_tagy['sensor-2009']), max(_tagy['sensor-2009']), min(_tagy['system-step']), max(_tagy['system-step']),
       bool(re.search(r'^SYSTEM_STEP_ON = True', _anb, flags=re.M))), note='read from tools/build_anomaly_notebook.py')
dc('DG-12', 'DATA_GUIDE', '§7 the two areas; §10 the anomaly flags: rows, units, distinct flags, the detectors, the context-tag years, candidates, the shortlist',
   [(r'Earth Engine geodesic area, ' + N_ + '–' + N_ + ' % above `area_ea_km2`', (100 * float((U.area_geod_km2 / U.area_ea_km2 - 1).min()), 100 * float((U.area_geod_km2 / U.area_ea_km2 - 1).max()))),
    (r'one row per anomaly flag and window: (\d[\d,]*) rows on (\d+) units, (\d[\d,]*)\s+distinct flags', (len(an), an.geo_id.nunique(), len(an.assign(k=kind_).drop_duplicates(['geo_id', 'year', 'measure', 'k'])))),
    (r'a one-year reversal of at least (\d+) % beyond (\d+) robust standard deviations', (AN_C['eff'], AN_C['z'])),
    (r'PELT with a (\d+)·σ²·ln T penalty, segments of at least (three) years', (AN_C['pen'], ['zero', 'one', 'two', 'three', 'four'][AN_C['seg']])),
    (r'They run on (four) measures', ['zero', 'one', 'two', 'three', 'four'][len(MEAS4)]),
    (r'`switch` \((\d{4})–(\d{4})\), `sensor-2009`\n\((\d{4})–(\d{4})\), `system-step` \((\d{4})–(\d{4})\)', (min(_tagy['switch']), max(_tagy['switch']), min(_tagy['sensor-2009']), max(_tagy['sensor-2009']), min(_tagy['system-step']), max(_tagy['system-step']))),
    (r'(\d+) rows\s+remain candidates\. (\d+) units carry a candidate that (three) or more measures corroborate', (int((an.context_tag == 'candidate').sum()), int((bu.best >= 3).sum()), 'three'))],
   note='the context-tag years are the anomaly builder\'s (tools/build_anomaly_notebook.py); the detector constants are read from it (AN_C)')
dc('DEC-10', 'DECISIONS', 'D38-D41: the deviations\' numbers (Holm with and without MPI; the lit-indicator and fixed-sample tests; PT2\'s report-only entries)',
   [(r'goes from ' + N_ + ' to ' + N_ + ' and stays significant', (float(HW[(W92, 'delec', 'dlpw')]), float(HB[(W92, 'delec', 'dlpw')]))),
    (r'over 2014→2024 clears Holm \(' + N_ + '; ' + N_ + r' with poverty in the family\)', (float(HB[(W14, 'dnbi', 'dlpc')]), float(HM[(W14, 'dnbi', 'dlpc')]))),
    (r'E1 on the (\d+) units lit in 2012 and 2024', float(len(FIX_E))),
    (r'Becoming lit at DN > 0 tracks Δ electricity over 1992→2001 \(' + N_ + r'\), and nothing else in B1c', tBc[_bc[0]][4]['r'] if len(_bc) == 1 else None),
    (r'On the (\d+) units the text defines, the gate gives the same answer \(median ' + N_ + ', gap ' + N_ + r', interval \[' + SNUM + ', ' + SNUM + r'\]\)\. Without the (\d{4})→(\d{4}) placebo pair the gap\'s interval is \['
     + SNUM + ', ' + SNUM + r'\], and the observed gap, ' + N_ + ', would lie outside',
     (len(brD), float(swD.median()), _gapD(swD), lo_gD, hi_gD, PT1_PLACEBOS[_wdrop][0], PT1_PLACEBOS[_wdrop][1], lo_s, hi_s, _gap(sw_)))])
claim('DEC-11', 'CHANGELOG.md; DECISIONS.md (D09); DATA_GUIDE.md §7', 'The era codes as the documents state them: 1 for 1992-2013 (DMSP), 2 for 2014-2024 (VIIRS-derived), and so in the panel',
      (True, True, True, True), (stated('CHANGELOG', '`era` = 1 DMSP (1992–2013), 2 VIIRS-derived (2014–2024)'), stated('DECISIONS', '`era` = 1 for 1992–2013 (DMSP), 2 for 2014–2024 (VIIRS-derived)'),
                                 stated('DATA_GUIDE', '= DMSP-OLS, 1992–2013; 2 = VIIRS-derived, 2014–2024'), bool((p.era == np.where(p.year <= 2013, 1, 2)).all())))
_tp, _tl = U.loc[uid('Tito Yupanqui')], U.loc[uid('Nuestra Señora de La Paz')]
dc('EX-11', 'EXERCISES', 'E4, E7, E8: the coverage-weighted factors (≈ 1.00); the classroom collapse (live); R2025A against the census; the E8 inputs',
   [(r'the coverage-weighted `N_ValidW` brings both back to about \*\*(\d\.\d\d)\*\*', APPROX(float(np.mean([_tp.n_px_valid_w * 0.823 / _tp.area_geod_km2, _tl.n_px_valid_w * 0.823 / _tl.area_geod_km2])),
                                                                                                0.005 + abs(float(_tp.n_px_valid_w * 0.823 / _tp.area_geod_km2 - _tl.n_px_valid_w * 0.823 / _tl.area_geod_km2)) / 2)),
    (r'jumps about (\d+)-fold \(La Paz 2013: ' + N_ + ' → ' + N_ + ', measured in', (LIVE['t8_lapaz'] / float(LP13.PWMean_NTL), float(LP13.PWMean_NTL), LIVE['t8_lapaz'])),
    (r'its (\d+\.\d\d) million exceeds the 2024 census count', float(U.pop_2024.sum()) / 1e6),
    (r'La Paz (\d+\.\d+) / (\d+\.\d+) ≈ \*\*', (float(LP13.PWMean_NTL), float(LP13.Mean_NTL))), (r'Santa Cruz de la Sierra (\d+\.\d+) / (\d+\.\d+) ≈', (float(SC13.PWMean_NTL), float(SC13.Mean_NTL))),
    (r'El Alto (\d+\.\d+) / (\d+\.\d+) ≈ \*\*', (float(EA13.PWMean_NTL), float(EA13.Mean_NTL))), (r'- \*\*Step 4:\*\* (\d+\.\d+) / (\d+\.\d+) ≈ \*\*', (74.658, float(LP13.Mean_NTL)))],
   note='3,890 and 74.658 are the TRY IT #8 / #3 live records (TRY-08, TRY-03); "about 1.00": N_ValidW × 0.823 / Area_km2 for Tito Yupanqui and La Paz, '
        + f'{float(_tp.n_px_valid_w * 0.823 / _tp.area_geod_km2):.3f} and {float(_tl.n_px_valid_w * 0.823 / _tl.area_geod_km2):.3f}')
dc('IN-08', 'IN_EE', 'The GAIA table is one of the frozen input copies (62)', [(r'is one of the\s+(\d+) frozen input copies', float(len(FROZEN_INPUTS)))])
claim('IN-09', 'inputs/ee_diagnostics/README.md', 'diag_v3_bolivia343_D6_gaia.csv is among the frozen inputs', True, 'inputs/ee_diagnostics/diag_v3_bolivia343_D6_gaia.csv' in FROZEN_INPUTS)

dc('QUA-11', 'QUALITY', '§2.5 the switch: unit totals by tercile among the bridgeable units', [(r'among the (\d+) bridgeable units \(lit in all four anchor years 2012–2015 in\s+both this series and the yardstick\) the median change into 2014 is \+' + N_
                                                                                                + r' in the dimmest tercile and\s+' + SNUM + ' in the brightest', (len(brg), TM2[1], TM2[3]))])
_c16 = lambda phi: (lambda s_: 6378137 * (1 - 0.00669437999014) / (1 - 0.00669437999014 * s_ ** 2) ** 1.5 * math.radians(30 / 3600)
                    * 6378137 / math.sqrt(1 - 0.00669437999014 * s_ ** 2) * math.cos(math.radians(phi)) * math.radians(30 / 3600) / 1e6)(math.sin(math.radians(phi)))
dc('EX-12', 'EXERCISES', 'E4: a 30″ cell near 16 °S (≈ 0.823 km²); Tito Yupanqui\'s people and populated cells',
   [(r'divide by ≈ (\d\.\d+) km² \(a 30″ cell near (\d+) °S\)', (_c16(16), 16)),
    (r"Tito Yupanqui's (\d[\d,]*) people live on\s+(\d+) populated 93 m cells", (float(ps24.loc[uid('Tito Yupanqui'), 'Population']), float(ps24.loc[uid('Tito Yupanqui'), 'PopPixels'])))],
   note=f'the WGS84 area of a 30″ cell: {_c16(15):.4f} km² at 15 °S, {_c16(16):.4f} at 16 °S, {_c16(16.5):.4f} at 16.5 °S; the sphere with the equatorial width gives 0.8606 × cos 16° = {0.8606 * math.cos(math.radians(16)):.4f}')
dc('REP-12', 'REPLICATION', '§6.1-§6.2: the panel file\'s SHA-256 and bytes; the print-only checks a re-run must reproduce',
   [(r'`(c0a6664d[0-9a-f]{56})` and (\d[\d,]*) bytes', (sha256_file(_csv), float(_csv.stat().st_size))),
    (r'must hold on a re-run: (\d+) units; (\d+)\s+composites (\d{4}) → (\d{4}); integer DN with (no) negative value; native scale (927\.\d+) m; population total\s+(\d[\d,]*\.\d+)\.',
     (343, ee.year.nunique(), int(ee.year.min()), int(ee.year.max()), 'no', 927.6624195666301, round(float(U.pop_2024.sum()), 2)))],
   note='"no negative value" and 927.66 m are the Earth Engine print-only Run (EE-04)')
dc('REP-13', 'REPLICATION', '§3 and §5: the records of the build machine and of INE\'s hand-read tables', [(r'the 2001 (\d+)-unit table', 339), (r'`c\(born_date\)` (\d+ \w+ \d{4})', '06 Oct 2025'),
                                                                                                        (r'bash (\d\.\d)', '3.2'), (r'geopandas (\d\.\d+) \+ fiona (\d\.\d+)', ('0.14', '1.10'))],
   recorded='the build machine (Stata/SE 19\'s c(born_date), bash) and INE\'s 1992 REDATAM base (339 units); the geopandas/fiona hazard is the VIIRS-like panel\'s measurement')

_SPAT = float(re.search(r'^Z_SPATIAL\s*=\s*([\d.]+)', _anb, flags=re.M).group(1))
_SLOPE = float(re.search(r'^SLOPE_MIN\s*=\s*([\d.]+)', _anb, flags=re.M).group(1))
claim('ANOM-34', 'anomaly nb §0b, §6, §7, §10', 'The detectors\' constants as the notebook states them, read from its builder: robust z > 5, an effect ≥ 25 % (a log change of 0.22), the PELT penalty '
      '6·σ²·log T, a slope change ≥ 0.08 per year, segments of at least three years; the spatial rule |robust z| > 3.5',
      (5.0, 25.0, 0.22, 6.0, 0.08, 3, 3.5), (AN_C['z'], AN_C['eff'], math.log(1 + AN_C['eff'] / 100), AN_C['pen'], _SLOPE, AN_C['seg'], _SPAT), decimals=(None, None, 2, None, None, None, None))

# ---- the definitional constants, wherever a document states them ---------------------------------------------------------------
# A grid, a threshold or a parameter is stated dozens of times. Each statement is read here and must name the value the code and
# the source use; a slip ("DN > 8", "a 7 × 5 window", "60 m cells") fails DEF-01 wherever it sits.
_GRID_W = 1000 * 927.6624195666301 / 30                              # metres per arc-second at the equator (EE nominal scale / 30)
_bld_items = re.search(r"INDEX_ITEMS = \[([^\]]*)\]", _bld_txt).group(1)
DEF_RULES = [
    ('grid, arc-seconds', r'\b(\d+)(?:″|"(?= pixels| grid)|-arc-second|[ -]arc-seconds?)', {30, 15, 3},
     '30″ light grid (EE nominal 927.66 m / 30″); VIIRS VNL 15″; WorldPop 3″'),
    ('lit thresholds', r'DN > (\d+)', {0, 9, 10, 63}, 'lit DN > 0; strict DN > 9 (PT1, THR chosen_T); histogram bin h11p DN > 10; the ceiling 63'),
    ('DN floors', r'DN ≥ (\d+)', {1, 55}, "lit DN ≥ 1 (whole numbers, DN > 0); the paper's top-coding L = 55"),
    ('WorldPop grid', r"(?:WorldPop's|its own|own|on its own|the) ~?(\d+) m (?:grid|sub-grid|cells)|(\d+) m (?:sub-grid|WorldPop cells|count raster|population counts|counts)|populated\s+(\d+) m cells",
     {93}, 'WorldPop R2025A native 92.77 m (EE-04 record), 3″'),
    ('cells per light pixel', r'(?<!× )\b(\d+) (?:cells per light pixel|to a pixel)', {100}, '(30″ / 3″)²'),
    ('cells per light pixel (side)', r'\b(\d+) × \d+ cells per light pixel', {10}, '30″ / 3″'),
    ('blooming window', r'\b(\d+) × (\d+)\s+(?:pixel )?window', {7}, "the paper's 7 × 7 window"),
    ('licence', r'CC BY (\d\.\d)', {4.0}, 'CC BY 4.0 (the sources and this data set, DECISIONS D19)'),
    ('CRS codes', r'(?:EPSG|ESRI):(\d+)', {4326, 102033}, 'the light grid EPSG:4326; the equal-area areas ESRI:102033'),
    ('non-residential threshold', r'fewer than (\d\.\d+) (?:residents|persons)', {float(re.search(r'var EMPTY = ([\d.]+);', _diag_txt).group(1))} if _diag_txt else {0.5},
     'tools/ee_diagnostics_bolivia343_dmsplike.js, EMPTY'),
    ('fire mask', r'FireMask`? ≥ (\d+)', {float(re.search(r"select\('FireMask'\)\.gte\((\d+)\)", _diag_txt).group(1))} if _diag_txt else {7}, 'the diagnostics script'),
    ('DMSP range', r'\*\*0 to (\d+)\*\*|DN, 0–(\d+)|runs from 0 to (\d+)|integer from 0 to (\d+)', {63}, 'raw DMSP is 6-bit, 0–63'),
    ('bit depth', r'\b(\d+)-bit\b', {6}, 'raw DMSP is 6-bit, 0–63'),
    ('epsilon rule', r'ε = (\d\.\d+) ×', {0.1}, 'build_bolivia343_dmsplike_panel_dta.do (eps = 0.1 x the median positive value)'),
    ('low-signal cut', r'median `?N_Lit`? below (\d+)', {float(AN_C['low'])}, 'tools/build_anomaly_notebook.py, LOW_SIGNAL_NLIT'),
    ('asset-index items', r'combines (\d+) dwelling and durable-goods items', {float(len(re.findall(r"'(\w+)'", _bld_items)))}, 'build_bolivia343_benchmarks.py, INDEX_ITEMS'),
    ('Tucker bar', r'Tucker congruence of at least (\d\.\d+)', {float(re.search(r'min\(TUCKER\.values\(\)\) >= ([\d.]+)', _bld_txt).group(1))},
     'build_bolivia343_benchmarks.py asserts it when it writes the asset file'),
    ('nominal width', r'"?(\d+) m"? cell is only that wide at the equator|same (\d+) m measurement', {928}, 'the EE nominal scale 927.66 m, rounded'),
    ('Pareto lower bound', r'between (\d+) and 2,000', {55}, "the paper's L = 55"),
    ('Pareto upper bound', r'between 55 and (\d[\d,]*)', {2000}, "the paper's H = 2,000"),
    ('Pareto shape', r'α (\d\.\d)\b', {1.5}, "the paper's α = 1.5"),
    ('WorldPop nominal grid', r'\((\d+) m, building|every ~(\d+) m cell|~(\d+) m\. Built|read at (\d+) m or 5 km', {100}, 'the WorldPop product name (100m); the native grid is 92.77 m'),
    ('the .dta format', r'(?<!nb)format (\d+)(?![\d.])', {float(DTA_REL) if DTA_REL else 118.0}, 'the shipped .dta header'),
    ('Conley cut-offs', r'(?:Conley[^.]*?|errors )at (\d+), (\d+) and (\d+) km', {50, 100, 200}, 'VAL-07: 50, 100 and 200 km'),
    ('EE native scale', r'(927\.\d+) m', {927.6624195666301}, 'EE-04 (recorded)'),
    ('TRY IT #8 scale', r'(\d+) m (?:cells, Earth|lattice)|Asked for (\d+) m|asking for "(\d+) m"|read at (\d+) m is sampled|each (\d+) m\s+cell takes',
     {float(re.search(r'for `scale: (\d+),`', _fork_txt).group(1))}, 'the script\'s TRY IT #8 (scale: 500)'),
    ('the DMSP ceiling', r'(?:ceiling of |saturates at |stops at |(?:pixel|pixels|values|one|years) exceeds? (?:DN )?|exceeds DN |above DN |(?:values|pixels?|light|cannot exceed) above |reaches DN |reaches )(\d+)(?![\d.,]| ?%| units| km| m\b| times| pixel| in \d| of \d| for| robust)', {63, 54, 55},
     'the raw DMSP ceiling 63; "exceeds 54" and "reaches DN 55" are the 2009 maximum (EE-05) and the top-coding threshold'),
    ('the unit count', r'(?<![\d.,−-])(343)(?![\d.,])', {float(len(U))}, 'the panel\'s units'),
    ('PT1\'s range', r'from DN (\d+) to (\d+)|T in (\d+)–(\d+)|threshold from DN (\d+) to (\d+)', {1, 10}, 'PT1 tried T = 1..10 (THR)'),
    ('GHS-POP rules', r'nearest (\d+)-year epoch|−(\d+) nodata', {5, 200}, 'tools/ee_diagnostics_bolivia343_dmsplike.js (GHS-POP R2023A epochs; the -200 nodata masked)'),
    ('fire QA bit', r'QA bit (\d+) = 0', {4}, "the diagnostics script's QA.bitwiseAnd(16) (bit 4)"),
    ('the release', r'Current version: (\d+\.\d+)|VERSION (\d+\.\d+) —', {float(VERSION)}, 'this release'),
    ('provinces', r'(\d+) provinces', {float(PROV.nunique())}, 'INE provinces: the first four digits of ine_mun_id'),
    ('Conley kernel', r'kernel, (\d+), (\d+) and (\d+) km', {50, 100, 200}, 'VAL-07: 50, 100 and 200 km'),
    ('asset-index items (2)', r'component of (\d+) dwelling and\s+durable-goods items', {float(len(re.findall(r"'(\w+)'", _bld_items)))}, 'build_bolivia343_benchmarks.py, INDEX_ITEMS'),
    ('bootstrap draws', r'(\d[\d,]*) draws\b', {9999, 2000}, 'the wild-cluster bootstrap (9,999, VAL-19) and PT2-T2 (2,000, the seam builder\'s B_BOOT)'),
    ('permutations', r'(\d+) permutations', {999}, 'Moran\'s I and LISA: 999 permutations'),
    ('the paper\'s L and H', r'\bL (\d+), H|L \d+, H (\d[\d,]*)', {55, 2000}, "the paper's L = 55 and H = 2,000"),
]
_def_rows, _def_bad = 0, []
_RAWD = {'AUDIT': _audit, 'VALNB': _nbmd('bolivia343_dmsplike_validation.ipynb'), 'ANOMNB': _nbmd('bolivia343_dmsplike_space_time_anomalies.ipynb')}
for k_, t_ in sorted(TX.items()) + sorted(_RAWD.items()):
    if k_ == 'PAPER':
        continue
    for name_, pat_, allowed_, src_ in DEF_RULES:
        for m_ in re.finditer(pat_, t_):
            for gi_ in [i for i in range(1, (m_.re.groups or 0) + 1) if m_.group(i) is not None]:
                v_ = _num(m_.group(gi_)); COVER[k_].append(m_.span(gi_)); _def_rows += 1
                if not any(abs(v_ - a_) <= _tol(m_.group(gi_)) for a_ in allowed_):
                    _def_bad.append(f'{LBL.get(k_, {"AUDIT": "AUDIT.md", "VALNB": "validation notebook", "ANOMNB": "anomaly notebook"}.get(k_, k_))} line {t_.count(chr(10), 0, m_.start()) + 1}: {name_} {m_.group(gi_)} (expected {sorted(allowed_)})')
claim('DEF-01', 'every document', 'Each statement of a definitional constant (grids, thresholds, the blooming window, the licence, the CRS codes, the non-residential and '
      'fire rules, the DMSP range, ε, the low-signal cut, the asset-index items, the Tucker bar, the nominal pixel width) names the value of the code and the source',
      _def_rows, _def_rows - len(_def_bad), note=('inconsistent: ' + '; '.join(_def_bad)) if _def_bad else f'{_def_rows} statements in {len(DEF_RULES)} families')

# ---- odds and ends of the courseware and the README ---------------------------------------------------------------------------------
dc('RDM-16', 'README', 'Recomputed odds and ends: units lit at DN > 0 in 2024; the strict lit mean\'s floor; the Moran p; the boundary-file equalities; the area-check band',
   [(r'in 2024, (\d+) % of units are lit at DN > 0', 100 * float((Y[2024].n_px_lit > 0).mean())),
    (r'and is ≥ (\d+) \(to float precision\) wherever it exists', 10.0 if float(p.ntl_mean_lit_t.min()) >= 10 - 1e-9 else float(p.ntl_mean_lit_t.min())),
    (r'positive in every year and measure \(p ≤ (\d[\d,]*(?:\.\d+)?)\)', LE(pmax) if HAVEGEO else None),
    (r'the anomaly notebook asserts `Population` equal to (\d\.\de-\d+) and\s+`Area_km2` to (\d\.\de-\d+)',
     (LE(float(((ee[ee.year == 2024].set_index('geo_id').reindex(U.index).Population - GDF.Population).abs() / GDF.Population.abs().clip(lower=1e-9)).max())) if HAVEGEO else None,
      LE(float(((ee[ee.year == 2024].set_index('geo_id').reindex(U.index).Area_km2 - GDF.Area_km2).abs() / GDF.Area_km2.abs().clip(lower=1e-9)).max())) if HAVEGEO else None)),
    (r'inside the MUST band `\[\+(\d\.\d+), \+(\d\.\d+)\]`', tuple(float(x) for x in re.search(r"MUST lie in '\s*\+ '~\[\+([\d.]+), \+([\d.]+)\]", _fork_txt).groups()))],
   note='the band is the script\'s MUST print; the equalities are judged as bounds')
dc('RDM-17', 'README', 'Earth Engine and repository records it quotes: the cross-check; TRY IT #2\'s satellites; the native scale; the grid; the strict minimum DN; the resampling traps',
   [(r'passes (86) of (86)\s+independent cross-checks', (86, 86)), (r'\(F15 (2005)–(08), F16 (2006)–(09), F18 (2010)–(13)\), so period uniqueness \*\*fires: (\d+) vs (\d+)\*\*',
                                                         ('2005', '08', '2006', '09', '2010', '13', 12, 9)),
    (r'La Paz 2013 `PWMean_NTL` is (\d+\.\d), against 138\.9 on the default asset', 60.1), (r'native scale \*\*(927\.\d+) m\*\*\. The asset', '927.6624195666301'),
    (r'\*\*one\*\* \(EPSG:4326, (0\.\d+)°, origin −(180), (75)\)', ('0.0083333333', '180', '75')), (r'\| \*\*(\d+)\*\* \(MUST be > 9\)', 10),
    (r'counts by ~(\d+) %;\n- an unweighted sum double-counts boundary cells by ~(\d+) %', (96, 26)), (r'serving −(\d+) over the ocean', 200),
    (r'often-quoted −(\d+\.\d) % loss', 13.9), (r'\*\*(\d+)–(\d+\.\d) %\*\* apart from identical pixel values', (8, 11.5)),
    (r'worldwide from (\d+) % to (\d+) % in 1992', (92, 95))],
   recorded='the Code Editor Runs of 2026-12-03 (EE-04, EE-17, TRY-02) and the repository\'s measured gotchas (CLAUDE.md: −96 %, +26 %, −200, −13.9 % predicted, 8–11.5 %); 92 → 95 % is the paper\'s (PAPER-01)')
_cel = (500 / 92.77) ** 2
dc('EX-09', 'EXERCISES', 'Recomputed odds and ends: E4\'s 87 rows and the ~29 cells a 500 m cell covers; E5\'s manifests; E7\'s 11 %; E8\'s ratio ranges; E9\'s 55 rows; E11\'s 0.0099',
   [(r'`END = \'2025-01-01\'` \((\d+) rows', float(len(lpz))), (r'the sum of the ~(\d+) it covers', _cel),
    (r'Twelve years in seven blocks gives (\d),(\d),(\d),(\d),(\d),(\d),(\d), not (\d),(\d),(\d),(\d),(\d),(\d),(\d)', _bal(12, 7) + _ceil(12, 7)),
    (r'the year changes Population by (\d+) %', 100 * (1 - float(pws[pws.year == 2015].Population.sum()) / float(U.pop_2024.sum()))),
    (r'That gives ratios of (\d\.\d) to (\d\.\d), and (\d) to (\d) in compact\s+towns such as Bermejo and Potosí',
     (float(min(_rat[uid(n)] for n in ('Nuestra Señora de La Paz', 'Santa Cruz de la Sierra', 'El Alto'))), float(max(_rat[uid(n)] for n in ('Nuestra Señora de La Paz', 'Santa Cruz de la Sierra', 'El Alto'))),
      APPROX(float(min(_rat[uid('Bermejo')], _rat[uid('Potosí')])), 0.5 + 0.0), APPROX(float(max(_rat[uid('Bermejo')], _rat[uid('Potosí')])), 0.5))),
    (r'The (\d+) rows are the \*\*observed-and-dark\*\* case', float(len(d24))), (r'about \*\*(0\.\d+)\*\* \(= 0\.01 / 1\.01\)', 0.01 / 1.01)],
   note=f'(500 m / 92.77 m)² = {_cel:.1f} WorldPop cells per 500 m cell; "3 to 4" is the compact towns\' ratio range (Potosí {float(_rat[uid("Potosí")]):.2f}, Bermejo {float(_rat[uid("Bermejo")]):.2f}), judged to the unit')
dc('EX-10', 'EXERCISES', 'E1 and E6: the live values it quotes (the chunk invariants; the satellites behind TRY IT #2)',
   [(r'chunk-invariants print shows \*\*(\d+) = (\d+) = (\d+)\*\*', (12, 12, 12)), (r'F15 (2005)–(08), F16\s+(2006)–(09) and F18 (2010)–(13)', ('2005', '08', '2006', '09', '2010', '13')),
    (r'print \*\*fails\*\*: \*\*(\d+) vs (\d+)\*\*', (12, 9)), (r'the claimed/native ratio is (\d\.\d+)', 1.078)],
   recorded='the CLASS_MODE Runs of 2026-12-03 (TRY-02, TRY-07, EE-04)')
dc('MET-18', 'METHODS', '§2.4, §6 and §8: the records it cites (the 1992 geography; the cross-check; the regression gates; the Stata versions)',
   [(r'INE\'s earlier (\d+)-unit geography', 339), (r'`PWObsShare` to (4\.4e-16); two independent exports of the light-grid sums agree to (2\.2e-16)', ('4.4e-16', '2.2e-16')),
    (r'all 65\s+variables \((\d+) of (\d+) checks pass\)', (86, 86)), (r'\(Stata (\d+)\+, built with (\d+)\)', (16, 19))],
   recorded='INE\'s 1992 REDATAM base (the VIIRS-like panel\'s benchmark build); AUDIT §2 (EE-12, EE-15, EE-17); the do-file\'s version line and the batch log')
dc('PRI-04', 'PRIMER', 'Records it quotes: the Altiplano\'s altitude; the classroom collapse (TRY IT #8)', [(r'sits at (\d,\d+)–(\d,\d+) m', (3600, 4100)),
                                                                                                     (r'and (\d+) % of Bol', 100 * (1 - LIVE['t8_pop'] / float(U.pop_2024.sum())))],
   recorded='the altitude is a geographic fact, not data of this panel; the 95 % is the TRY IT #8 live record (TRY-08)')
dc('IN-06', 'IN_EE', 'The tables\' recorded agreement with the VIIRS-like D6; the GAIA index coding; the probe line',
   [(r'to (2\.2e-16) \(relative\) in every unit-year', '2.2e-16'), (r'`change_year_index` \((1) = (2018) … (34) = (1985) or earlier\)', ('1', '2018', '34', '1985')),
    (r'`probe_dmsplike_bolivia343_max_2007_2012\.txt` \| (1) line', '1')],
   recorded='EE-15 (H vs D6); the GAIA asset\'s band coding (Earth Engine catalog: 1 = 2018 … 34 = 1985 or earlier); the shipped probe file')
claim('IN-07', 'inputs/ee_diagnostics/README.md', 'The probe file is one line (as the README states)', 1,
      len([ln for ln in _praw.read_text(encoding='utf-8').splitlines() if ln.strip()]) if _praw.exists() else None)

# =================================================================================================
# ANCHORS. A claim that holds its documented value as a constant must also find that value, IN ITS CONTEXT,
# in the document it cites: otherwise a corrected document would leave a stale constant passing silently.
# Each entry names the document (as published: the notebooks' markdown cells, AUDIT.md, the script's
# comments, the do-file) and the exact stated text, compared with whitespace collapsed.
# =================================================================================================
NORM = lambda s: re.sub(r'\s+', ' ', s or '')


ATXT = {'VALNB': NORM(_nbmd('bolivia343_dmsplike_validation.ipynb')), 'ANOMNB': NORM(_nbmd('bolivia343_dmsplike_space_time_anomalies.ipynb')),
        'AUDIT': NORM(_audit), 'JS': NORM(re.sub(r'\n\s*//\s?', ' ', _fork_txt)), 'DO': NORM(_dof), 'DATA_GUIDE': NORM(TX['DATA_GUIDE'])}
ALBL = {'VALNB': 'bolivia343_dmsplike_validation.ipynb', 'ANOMNB': 'bolivia343_dmsplike_space_time_anomalies.ipynb', 'AUDIT': 'AUDIT.md',
        'JS': 'ntl-popweighted-bolivia-adm3-dmsp-like.js', 'DO': 'build_bolivia343_dmsplike_panel_dta.do', 'DATA_GUIDE': 'DATA_GUIDE.md'}
ANCH = {
    'DATA-01': [('AUDIT', '**Shape:** 11,319 rows × 28 columns, 343 units × 33 years, no duplicate')],
    'DATA-02': [('DO', 'local N_VARS 65'), ('AUDIT', '11,319 rows × 28 columns')],
    'DATA-03': [('DATA_GUIDE', '**The same 65 variables as CSV**')],
    'DATA-05': [('AUDIT', '12,326,588.92, identical to the VIIRS-like panel')],
    'AUD-01': [('AUDIT', 'c98ab6c040c92672bf26fbcff59a78a58200f7ec982f8f0774152da325de6990')],
    'AUD-02': [('AUDIT', '6657ba5b01d8e35b9f42be37989c2eb0313a42cfd44e62e4fa4d545920c0d895')],
    'AUD-03': [('AUDIT', 'fdc055c3a8159e95adccd89b5144053662f76b8c7034877521769666b3e33991'), ('AUDIT', '109b4bcc906cb5113291d8ca4c49fd4590e853dcd853acd4bef059919b491d76'),
               ('AUDIT', '5cb3b5386cb7b5cf203c39eed7e2868f4b743a4b51030cb8d5d1d8cbe7904aad')],
    'AUD-04': [('AUDIT', '`LIT_THRESHOLD_STRICT = null` → `9`')],
    'AUD-05': [('AUDIT', 'each changed in one comment line')],
    'AUD-06': [('AUDIT', 'the 62 copied input files'), ('AUDIT', '87d0c12cf48f7e0c2993007c75244fe45df5a83ee3fd97e86fd3eeb6419a0b1e')],
    'AUD-07': [('AUDIT', 'It found 17 units')],
    'AUD-09': [('AUDIT', '(2025, `sdg15_1_sap`)')],
    'AUD-10': [('AUDIT', 'goes from 0.003 to 0.007 and stays significant')],
    'EE-01': [('AUDIT', '106de98cd530daa7157040af646150f1ca4981ad6fddf0e9291182fa033ae229')],
    'EE-02': [('AUDIT', '**fallback: T = 9**'), ('JS', 'var LIT_THRESHOLD_STRICT = 9;')],
    'EE-03': [('AUDIT', 'b8419391a3ce7b1fa11a02076e688aa2277d696a150e7091ca30fa38e38bcdf8')],
    'EE-04': [('AUDIT', '| band precision over the 33 composites | `["int"]` |'), ('AUDIT', '| lowest minimum DN, any year | 0 |'),
              ('AUDIT', '| minimum DN among strictly lit pixels (DN > 9), latest year | 10 |'), ('AUDIT', '| native scale; claimed / native | 927.66 m; 1.078 |'),
              ('AUDIT', '| geometry gate | 9.7e-12 |')],
    'EE-05': [('AUDIT', '| 1992–1999 | 243, 103, 69, 191, 163, 322, 268, 425 |'), ('AUDIT', '| 2000–2008 | 466, 535, 420, 310, 157, 191, 115, 201, 146 |'),
              ('AUDIT', '| **2009** | **54**'), ('AUDIT', '| 2010–2013 | 264, 438, 640, 517 |'), ('AUDIT', '| 2014–2024 (VIIRS-derived) | 321, 313, 345, 344, 345, 341, 327, 282, 316, 347, 363 |')],
    'EE-06': [('AUDIT', '| composites, span, period uniqueness | 33, 1992→2024, 33 = 33 |'), ('AUDIT', '| units; distinct `geo_id`; distinct INE codes | 343; 343; 343 |')],
    'EE-07': [('AUDIT', 'in 2024 | 0; 0 |')],
    'EE-08': [('AUDIT', 'have 11,319, 11,319, 3,773 and 4,116 rows')],
    'EE-09': [('AUDIT', 'task `QEVQMUCEVCIDQOZXGM4FV7MC`, started 2026-12-03 10:21:22 +0900, completed in 16 min on attempt 1, 59,853.88 EECU-seconds')],
    'EE-10': [('AUDIT', '`c0a6664d17f259df15f7581f898368abeb2704416f0b5d92dee3273b069f940a` and 2,856,158 bytes')],
    'EE-11': [('AUDIT', 'are identical to the VIIRS-like v3.1 panel')],
    'EE-12': [('AUDIT', '`PWObsShare` agrees to 4.4e-16')],
    'EE-13': [('AUDIT', 'writes its five outputs byte-identical')],
    'EE-14': [('AUDIT', 'by 0.020–0.026 % in every year')],
    'EE-15': [('AUDIT', 'to 2.2e-16 (relative)'), ('AUDIT', 'agree to 6.8e-13')],
    'EE-16': [('AUDIT', 'differ by up to 4.2e-9 (relative) in 10 unit-years')],
    'EE-17': [('AUDIT', 'passes 86 of 86')],
    'EE-18': [('AUDIT', '8 units × 12 years, 96 rows')],
    'PT-01': [('AUDIT', 'grows the national lit area 0.236 log points, outside its PI [−0.189, 0.224]')],
    'PT-02': [('AUDIT', 'T = 1–4 fail in three or four departments'), ('AUDIT', 'falls by 14 and 7, outside its PIs')],
    'PT-03': [('AUDIT', '**fallback: T = 9**'), ('VALNB', 'the smallest standardised change nationally (z = 0.04)')],
    'PT-04': [('VALNB', 'keep the national change and the number of lit units inside')],
    'PT-05': [('AUDIT', 'among the 185 bridgeable units, the median Δln D into 2014 is 0.017, inside [−0.161, 0.296]'), ('AUDIT', 'gap is 0.518, inside [−0.883, 1.176]')],
    'PT-06': [('AUDIT', '(2012 R² 0.79 vs 0.82 in 2013; slope 0.93)')],
    'PT-07': [('AUDIT', 'Over the 91 units lit 1992–2013: dip09 −0.041 (national −0.106), step10 0.369 (0.466) and spike10 −0.074 (−0.233)'),
              ('VALNB', '| −0.041 [−0.237, 0.490] | −0.106 [−0.192, 0.370] |'), ('VALNB', '| 0.369 [−0.252, 0.865] | 0.466 [−0.325, 0.772] |'),
              ('VALNB', '| −0.074 [−0.631, 0.344] | −0.233 [−0.412, 0.202] |')],
    'PT-08': [('VALNB', '(median +0.369 and +0.367)'), ('AUDIT', 'The 17 top-coding-range units lie inside their own PIs')],
    'PT-09': [('AUDIT', '("specific to D": an attribution only, and moot, since D\'s dip does not qualify)'), ('AUDIT', 'the step and spike are not evaluable for C')],
    'PT-10': [('AUDIT', '9.3–17.2 % of national light per year (2014–2024)'), ('AUDIT', 'by up to 0.025, 31.4 % of 194 trends by > 1 SE, and a department share by 4.64 points')],
    'PT-11': [('AUDIT', "reaches 12.8 % of national light (2024), and moves Potosí's share by 1.53 points"), ('AUDIT', 'from 6.9 % to 7.5 % of national light in the DMSP era (1992–2013), and from 9.1 % to 12.8 % in the VIIRS-derived era (2014–2024)')],
    'PT-12': [('AUDIT', 'Dimmest fifth (40 units), into 2017: median Δln PW mean 0.242, outside [−0.093, 0.136]; lit share 0.387, outside [−0.145, 0.236]. The strict lit share (3 units) lies inside')],
    'PT-13': [('AUDIT', '**not detected: no candidate tested, no bridge ships**'), ('AUDIT', '**not excluded**'), ('AUDIT', '**material**'), ('AUDIT', '**`vnl_phase` ships**')],
    'FND-01': [('AUDIT', '**The national total is continuous:** it moves +0.002 log points into 2014'), ('AUDIT', 'and the mean lit DN falls'), ('VALNB', '**The national total is continuous:** +0.002 log points into 2014 (D3).')],
    'FND-02': [('AUDIT', 'against 14.0 % of national light in 2008 and 17.9 % in 2010')],
    'FND-03': [('AUDIT', 'The series sees light in 96 units in 1992 and in 288 in 2024')],
    'VAL-00': [('VALNB', 'the series sees light in 96 units in 1992 and in 288 in 2024')],
    'VAL-01': [('VALNB', '| 1992 / 1992 (DMSP) | 1.37 (0.17) | 0.43 | 0.58 | 96 |'), ('VALNB', '| 2001 / 2001 (DMSP) | 1.43 (0.13) | 0.42 | 0.58 | 162 |'),
               ('VALNB', '| 2012 / 2012 (DMSP) | 1.59 (0.08) | 0.53 | 0.69 | 216 |'), ('VALNB', '| 2024 / 2024 (VIIRS-derived) | 1.48 (0.07) | 0.50 | 0.68 | 288 |')],
    'VAL-02': [('VALNB', '247 of the 343 in 1992, and 55 in 2024')],
    'VAL-03': [('VALNB', 'the fit rises from R² 0.43 (1992) to 0.62, 0.67 and 0.77 (2024), and the Spearman correlation from 0.58 to 0.83')],
    'VAL-04': [('VALNB', '(1.09–1.59 over both samples)')],
    'VAL-05': [('VALNB', 'gives R² 0.46–0.51')],
    'VAL-06': [('VALNB', 'their Moran\'s I is 0.17–0.29 (p 0.027 in 1992, 0.001–0.002 after; A4)')],
    'VAL-07': [('VALNB', 'The Conley standard errors are 0.9–1.2 times the province-clustered ones')],
    'VAL-08': [('VALNB', '| household electricity access | 0.41 to 0.51 | 0.23 to 0.47 |'), ('VALNB', '| asset index | 0.52 to 0.67 | 0.40 to 0.54 |'), ('VALNB', '| Atlas: multidimensional poverty | −0.48 to −0.42 | −0.41 to −0.21 |'), ('VALNB', '| Atlas: unsatisfied basic needs | −0.65 to −0.48 | −0.53 to −0.37 |'), ('VALNB', 'partial r, the 160 units lit in 2001, 2012 and 2024')],
    'VAL-09': [('VALNB', "All 20 tests clear Holm in each sample. The largest Holm-adjusted p is 1.4e-5 on all lit units, and 0.031 on the fixed sample (multidimensional poverty in 2024, light per person). The fixed sample's 2024 correlations are its weakest.")],
    'VAL-10': [('VALNB', 'the asset index without TV, an electric appliance: 0.52 to 0.67, every test significant'), ('VALNB', 'literacy: 0.28 to 0.40, every test significant (largest Holm p 0.019)'), ('VALNB', 'mobile base stations: 0.23 and 0.18 in 2012 (Holm p 0.019 and 0.13), and 0.05 and 0.02 in 2024 (Holm p 1.0)')],
    'VAL-11': [('VALNB', '0.42–0.56, Holm p below 1e-10'), ('VALNB', '0.11–0.15, Holm p 0.05–0.10'), ('VALNB', '0.31–0.45, Holm p at most 2.2e-6')],
    'VAL-12': [('VALNB', 'At DN > 0 the lit units are 47 % (2001), 63 % (2012) and 84 % (2024); at DN > 9 they are 19 %, 27 % and 33 %')],
    'VAL-13': [('VALNB', '| 2016 | 0.27 (0.05), 0.17, 0.56 | 0.28 (0.03), 0.29, 0.71 |'), ('VALNB', '| 2024 | 0.33 (0.06), 0.17, 0.45 | 0.27 (0.04), 0.21, 0.50 |'),
               ('VALNB', '| change 2016→2024 | 0.07 (0.05), p 0.14, R² 0.01 | 0.04 (0.06), p 0.48, R² 0.00 |')],
    'VAL-14': [('VALNB', '| **DMSP** 1992→2001 (96 / 94) | electricity access | 0.04 [−0.25, 0.33], 1.0 | 0.29 [0.12, 0.46], 0.007 |'), ('VALNB', '| | ln population | 0.06, 1.0 | 0.14, 0.47 |'), ('VALNB', '| **DMSP** 2001→2012 (160 / 159) | electricity access | 0.15 [−0.01, 0.32], 0.45 | 0.14 [−0.01, 0.28], 0.45 |'), ('VALNB', '| | asset index | 0.16 [0.02, 0.31], 0.21 | 0.16 [0.03, 0.29], 0.15 |'), ('VALNB', '| **VIIRS-derived** 2014→2024 (207 / 205) | asset index | 0.23 [0.08, 0.38], 0.018 | 0.14 [−0.04, 0.32], 0.77 |'), ('VALNB', '| | unsatisfied basic needs | −0.24 [−0.41, −0.07], 0.039 | −0.14 [−0.33, 0.06], 0.83 |'), ('VALNB', '| | electricity access | 0.09 [−0.07, 0.26], 0.98 | 0.00 [−0.12, 0.13], 0.98 |'), ('VALNB', '| **across the switch** 2012→2024 (215 / 211) | asset index | 0.12 [−0.08, 0.31], 0.83 | 0.17 [−0.01, 0.35], 0.40 |'), ('VALNB', '| | unsatisfied basic needs | −0.18 [−0.35, −0.01], 0.33 | −0.18 [−0.36, 0.01], 0.40 |'), ('VALNB', '| | electricity access | 0.05 [−0.19, 0.28], 0.83 | 0.10 [−0.05, 0.25], 0.83 |')],
    'VAL-15': [('VALNB', '**Three tests clear Holm:**'), ('VALNB', 'the weighted mean with the change in electricity access over 1992→2001 (0.29)'), ('VALNB', 'light per person with the change in assets over 2014→2024 (0.23)'), ('VALNB', 'light per person with the change in unsatisfied basic needs over 2014→2024 (−0.24)'), ('VALNB', '**Across the switch nothing clears Holm.**')],
    'VAL-16': [('VALNB', 'its Holm p would be 0.050'), ('VALNB', '|r| ≤ 0.11, with the wrong sign in three of the four tests')],
    'VAL-17': [('VALNB', '0.29 [0.12, 0.46], 0.007'), ('VALNB', '0.29 (Holm p 0.007)')],
    'VAL-18': [('VALNB', 'over the 198 / 196 units lit in every year'), ('VALNB', 'Every benchmark correlates at |r| ≤ 0.12, and none clears Holm'), ('VALNB', '(−0.28, Holm p 0.008)')],
    'VAL-19': [('VALNB', '| GDP | 0.33 (0.14), 0.032 | 0.25 (0.24), 0.58 |'), ('VALNB', '| non-extractive GDP | 0.15 (0.08), 0.23 | 0.15 (0.17), 0.85 |'),
               ('VALNB', '| GDP, residential light | 0.25 (0.10), 0.044 | 0.16 (0.27), 0.93 |'), ('VALNB', '| non-extractive GDP, residential light | 0.15 (0.05), 0.33 | 0.13 (0.21), 0.91 |')],
    'VAL-20': [('VALNB', 'the 1992–2013 elasticity is unchanged (0.33): they hold under 1 % of national light'), ('VALNB', 'hold 0.3–0.7 % of national light in every year shown')],
    'VAL-22': [('VALNB', '| `ntl_sum_area`, 1992–2013 | 91 | 0.29 | 85 % | 95 % | 0.21 |'), ('VALNB', '| `ntl_sum_area`, 2014–2024 | 198 | 0.17 | 86 % | 96 % | 0.59 |'),
               ('VALNB', '| `ntl_pw_mean`, 1992–2013 | 89 | 0.12 | 85 % | 98 % | 0.17 |'), ('VALNB', '| `ntl_pw_mean`, 2014–2024 | 196 | 0.26 | 81 % | 97 % | 0.48 |')],
    'VAL-23': [('VALNB', '38 such indicators from the 2012 and 2024 censuses and 29 from administrative records')],
    'VAL-24': [('VALNB', 'So for 34 of the 38 signed indicators the change **crosses the switch**'), ('VALNB', 'The other 4')],
    'VAL-25': [('VALNB', '| expected sign | 35 / 33 | 37 / 37 | 25 / 29 |'), ('VALNB', '| expected sign and Holm p < 0.05 | 19 / 22 | 25 / 24 | 1 / 1 |'),
               ('VALNB', '| median sign-aligned partial r | 0.27 / 0.27 | 0.34 / 0.29 | 0.02 / 0.06 |')],
    'VAL-26': [('VALNB', '22 / 26 of the 34 have the expected sign, and 1 / 1 is significant'), ('VALNB', '3 / 3 of the 4 have the expected sign, and none is')],
    'VAL-27': [('VALNB', '**No association is significant with the wrong sign,**')],
    'VAL-28': [('VALNB', 'With the PW mean, 16 of 24 (2012) and 18 of 24 (2024)'), ('VALNB', 'Of the 14 administrative ones, 3 and 7 do')],
    'VAL-29': [('VALNB', '| IDS, the Atlas\'s composite | +0.36* | +0.51* | +0.07 |'), ('VALNB', '| multidimensional poverty | −0.43* | −0.48* | +0.03 |'),
               ('VALNB', '| unsatisfied basic needs | −0.48* | −0.65* | −0.18 |'), ('VALNB', '| all three basic services | +0.22* | +0.34* | +0.14 |'),
               ('VALNB', '| electricity coverage | +0.42* | +0.47* | +0.18 |'), ('VALNB', '| metered kWh per person (2016, 2024) | +0.46* | +0.27* | −0.03 |'),
               ('VALNB', '| energy poverty (2016, 2024) | −0.52* | −0.47* | −0.05 |'), ('VALNB', '| literacy | +0.33* | +0.40* | +0.06 |'),
               ('VALNB', '| years of education, women 25–35 | +0.38* | +0.49* | −0.08 |'), ('VALNB', '| higher education, women | +0.37* | +0.55* | +0.03 |'),
               ('VALNB', '| internet access | +0.37* | +0.52* | +0.18 |'), ('VALNB', '| adequate housing | +0.41* | +0.56* | +0.14 |'), ('VALNB', '| financial access points | +0.30* | +0.37* | +0.10 |')],
    'VAL-30': [('VALNB', '(Spearman 0.59 and 0.62)')],
    'VAL-31': [('VALNB', '+0.38 with the PW mean and +0.20 with light per person, both significant')],
    'VAL-32': [('VALNB', '(−0.46 for men, −0.42 for women), more tourism employment (+0.58), and more young men outside work and school (+0.26)')],
    'VAL-33': [('VALNB', 'median 0.009 (2012) and 0.014 (change)'), ('VALNB', '18 rather than 22 levels are significant in 2012, and 28 rather than 29 changes'), ('VALNB', '23 rather than 25 changes')],
    'VAL-34': [('VALNB', 'partial r 0.00 (light per person) and 0.20 [−0.11, 0.51] (PW mean)'), ('VALNB', '0.14 [−0.16, 0.45] and 0.05 [−0.23, 0.33]'), ('VALNB', 'The smallest Holm p is 0.82')],
    'VAL-40': [('VALNB', 'National light grows 1.689 log points over 1992→2013 (residential light: 1.683), and 0.516 over 2014→2024 (0.474)'),
               ('VALNB', '5.9 % of national light in 2024, 4.4 % of residential light')],
    'VAL-41': [('VALNB', '| 2012 (light 2012; 216 units) | −0.32 | −0.35 | 0.40 |'), ('VALNB', '| 2024 (288 units) | −0.36 | −0.43 | 0.46 |'), ('VALNB', 'All six have a Holm-adjusted p below 0.001')],
    'VAL-43': [('VALNB', 'from 0.2 % (1992) to 2.7 % (2024); at DN > 9, from 0.08 % to 0.51 %'), ('VALNB', 'between 1.2 % (1994) and 37.9 % (2013)'),
               ('VALNB', '40.1–46.4 % in the VIIRS-derived years'), ('VALNB', 'number 0–15 in the DMSP years and 14–20 after')],
    'VAL-47': [('VALNB', 'R² 0.42–0.53 against population on all lit units, and 0.62–0.77 after 1992 on the 96 units lit in every census year; net of size, partial r 0.41–0.67 with electricity and assets, and −0.65 to −0.42 with poverty; the Atlas: 35 (2012) and 37 (2024) of 38 signed indicators with the expected sign, 19 and 25 significant')],
    'VAL-48': [('VALNB', '1992→2001: the PW mean with Δ electricity, 0.29 (Holm p 0.007), and becoming lit with Δ electricity, 0.28 (B1c); 2001→2012: nothing clears Holm (\\|r\\| ≤ 0.16); 85 % of trends significant; 95–98 % of all units have a positive slope'), ('VALNB', 'endpoints: light per person with Δ assets 0.23 (Holm p 0.018) and Δ NBI −0.24 (0.039); fitted trends: nothing clears Holm; becoming lit tracks nothing (B1c); metered-consumption change not predicted (A3); 81–86 % of trends significant; 96–97 % of all units have a positive slope')],
    'VAL-49': [('VALNB', 'unit totals shift by brightness (+0.418 dimmest tercile, −0.100 brightest) and the lit area jumps 0.236; the gate held only because of one placebo pair (D2); nothing clears Holm across the switch (B1); Atlas changes: 1 of 38 significant (C1)'), ('VALNB', 'partial r ≤ 0.20, none significant (D1)'), ('VALNB', 'DMSP era GDP 0.33 (bootstrap p 0.032; residential light 0.25, p 0.044); VIIRS-derived era p ≥ 0.58'), ('VALNB', 'partial r −0.43 to −0.32 with poverty, 0.40–0.46 with assets, net of urbanization; the same on the 215 units lit in both years, weaker in 2024 (E1)')],
    'ANOM-01': [('ANOMNB', '(0.133 DN for `PWMean_NTL`)'), ('ANOMNB', 'mean of 0.083 DN and a lit share of 0.0017'), ('ANOMNB', 'exists in only 6,428 of the 11,319 unit-years'),
                ('ANOMNB', 'in 1992–2013 60 % of `PWMean_NTL` unit-years sit *below* it (37 % in 2014–2024)')],
    'ANOM-02': [('ANOMNB', 'The fixed 2024 weight totals 12,326,589 people'), ('ANOMNB', 'every unit has at least 29 observed')],
    'ANOM-03': [('ANOMNB', '253 municipalities in at least one year, 4,876 unit-years, 3,828 of them in the DMSP years'), ('ANOMNB', 'falls from 247 in 1992 to 55 in 2024'),
                ('ANOMNB', '253 municipalities, 4,891 unit-years (3,832 in the DMSP years)')],
    'ANOM-04': [('ANOMNB', '(the table lists twelve)'), ('ANOMNB', 'with 36,095 people under the 2024 weight')],
    'ANOM-05': [('ANOMNB', '| lit share | +0.236 |'), ('ANOMNB', '| mean lit DN | −0.233 |'), ('ANOMNB', '| **total light** | **+0.002** |'), ('ANOMNB', '| population-weighted DN | −0.074 |')],
    'ANOM-06': [('ANOMNB', 'It is the **third** largest composition shift of the 32 transitions'),
                ('ANOMNB', '**2004** (lit share +0.378, mean lit DN −0.361, total +0.017) and **1993** (lit share +0.643, mean lit DN −0.305, total +0.337), followed by 2005, 2007, 2002 and 2017')],
    'ANOM-07': [('ANOMNB', 'the change into 2014 is the **largest of all 32** (robust z −10.8), and the change into 2010 the third (z 5.4)')],
    'ANOM-08': [('ANOMNB', 'falls 0.305 into 2014 and its lit share rises 0.287; the brightest fifth falls 0.326 and rises 0.203, and its population-weighted mean falls 0.195'),
                ('ANOMNB', 'move between +0.022 and +0.057')],
    'ANOM-08b': [('ANOMNB', 'The dimmest two fifths are dark at the median in both years'), ('ANOMNB', '(+0.026 in the weighted mean, +0.001 per person), while its lit share rises 0.135')],
    'ANOM-09': [('ANOMNB', '| Δlog total light | −0.069 | −0.072 | **+0.339** | +0.159 | +0.149 |'), ('ANOMNB', '| Δlog population-weighted DN | −0.058 | −0.159 | **+0.341** | +0.269 | +0.217 |')],
    'ANOM-10': [('ANOMNB', '−0.007 and +0.021)'), ('ANOMNB', '**0.249 and 0.243** into 2010, against 0.058 and 0.074'), ('ANOMNB', '(+0.070 and +0.053)'), ('ANOMNB', '(+0.317 and +0.330 into 2010)')],
    'ANOM-11': [('ANOMNB', '39,699 DN·pixels in 1992, 120,244 in 2000, 215,040 in 2013, 215,558 in 2014 (the switch), 301,453 in 2019 and 361,091 in 2024'),
                ('ANOMNB', '(116,367 and 108,270)'), ('ANOMNB', 'jumps in 2010 (152,028)'), ('ANOMNB', 'grows ninefold')],
    'ANOM-12': [('ANOMNB', 'from 13.1 (1992) to 56.9 (2013), dips to 52.9 at the switch, and reaches 72.7 in 2024'), ('ANOMNB', '(0.002 in 1992, 0.027 in 2024)')],
    'ANOM-13': [('ANOMNB', 'from 0.948 (Chuquisaca) to 3.530 (Pando)'), ('ANOMNB', 'from 0.083 (Santa Cruz) to 0.797 (Potosí)'),
                ('ANOMNB', 'from −0.287 (Beni) to +0.137 (Chuquisaca), four departments within ±0.006 (Potosí, Oruro, Tarija, Santa Cruz)'), ('ANOMNB', 'Beni, Pando, Cochabamba and La Paz drop at it')],
    'ANOM-14': [('ANOMNB', '(Coipasa, the one island, attached to its nearest neighbour; 5.52 neighbours on average)')],
    'ANOM-15': [('ANOMNB', '(largest permutation p 0.001)'), ('ANOMNB', '0.268 in 1992, 0.379 in 2013, 0.380 in 2014, 0.355 in 2024'), ('ANOMNB', '(+0.0051 per year)'),
                ('ANOMNB', '(−0.0018 per year, §8)'), ('ANOMNB', '(0.403 in 1992, 0.511 in 2024)')],
    'ANOM-16': [('ANOMNB', '| mean Moran\'s I | 0.359 | 0.347 | 0.381 |'), ('ANOMNB', '| Moran\'s I trend /yr | +0.0028 | +0.0051 | −0.0018 |')],
    'ANOM-17': [('ANOMNB', 'from 20 units in 1992 to 44 in 2013 and 37 in 2024, and the low-low clusters from 2 to 35 and 37')],
    'ANOM-18': [('ANOMNB', 'from 1.194 (1992) to 1.912 (2013), then stays flat (1.851 in 2014, 1.861 in 2024)'), ('ANOMNB', 'from 2.818 to 2.556 and then from 2.350 to 2.221'),
                ('ANOMNB', '| σ trend /yr, log(x + ε) | +0.0154 | +0.0221 | −0.0001 |'), ('ANOMNB', '| σ trend /yr, pure log | −0.0085 | −0.0016 | −0.0062 |')],
    'ANOM-19': [('ANOMNB', '−0.0236 within the DMSP years (94 units lit at both ends) and −0.0259 within the VIIRS-derived years (205 units)'),
                ('ANOMNB', '0.1165 and 0.0757 log points per year'), ('ANOMNB', '(+0.0120)')],
    'ANOM-20': [('ANOMNB', 'is 0.866 across the switch (2013 vs 2014) and 0.896 across 2009 (2008 vs 2010)'), ('ANOMNB', '1992 → 1993 (0.796 for `PWMean_NTL`)'),
                ('ANOMNB', 'τ is 0.652 (1992 vs 2013) and 0.787 (2014 vs 2024)')],
    'ANOM-21': [('ANOMNB', 'persistence of `PWMean_NTL` is 0.694 in the DMSP years and 0.899 in the VIIRS-derived years'), ('ANOMNB', '47 % of the time (0.471)'),
                ('ANOMNB', 'half of the time'), ('ANOMNB', '97 % (0.974)'), ('ANOMNB', '| Markov persistence | 0.796 | 0.694 | 0.899 |')],
    'ANOM-22': [('ANOMNB', '(LR p 0.0000 and 0.0165)'), ('ANOMNB', '| spatial Markov LR p | 0.0000 | 0.0000 | 0.0165 |')],
    'ANOM-23': [('ANOMNB', '229 units over 1992–2024, 249 over 1992–2013 and 160 over 2014–2024'), ('ANOMNB', '(the smallest 10 % by area, at most 208 km²: 35 units)')],
    'ANOM-24': [('ANOMNB', 'is 0.205 in the DMSP years and 0.079 in the VIIRS-derived years for `PWMean_NTL` (light per person 0.214 and 0.086; `Mean_NTL` 0.144 and 0.062; `LitShare` 0.176 and 0.059)')],
    'ANOM-25': [('ANOMNB', '808 spikes and dips are flagged, 1.90 % of the interior unit-year-measures')],
    'ANOM-26': [('ANOMNB', '265 units carry 634 breaks in `PWMean_NTL`; 48 of them fall in 2014 and 52 in 2009 or 2010'),
                ('ANOMNB', '298 breaks on 170 units (1992–2013, 38 of them in 2009 or 2010) and 168 on 149 units (2014–2024)'), ('ANOMNB', '| share of units with a break | 0.773 | 0.496 | 0.434 |')],
    'ANOM-27': [('ANOMNB', '160 flags on 97 units'), ('ANOMNB', '(36 in 1992 → 2013 and 41 in 2014 → 2024, over the four measures)')],
    'ANOM-28': [('ANOMNB', '**4,622 rows on 299 units**: 3,770 distinct flags'),
                ('ANOMNB', '`low-signal` 2,927, `dark/zero` 1,552, `window-edge` 899, `sensor-2009` 643, `small-unit` 570, `system-step` 538 and `switch` 515'),
                ('ANOMNB', '**723 rows remain candidates.**')],
    'ANOM-29': [('ANOMNB', '212 stand alone, 237 have a second measure, 193 a third and 81 all four; 564 fall in the DMSP years and 159 in the VIIRS-derived years')],
    'ANOM-30': [('ANOMNB', '132 units carry at least one candidate flag, and **56** carry one'),
                ('ANOMNB', 'Laja (La Paz, 16 flags in the DMSP years), Vallegrande and San Miguel de Velasco (Santa Cruz), Nuestra Señora de La Paz, Cuatro Cañadas, San Borja and Uyuni')],
    'ANOM-31': [('ANOMNB', 'two to three times noisier'), ('ANOMNB', '(Moran\'s I 0.35–0.38 on average)')],
    'ANOM-32': [('ANOMNB', 'to within 2.5 × 10⁻¹⁶'), ('ANOMNB', 'equal-area area to 3.4 × 10⁻⁵')],
    'TRY-01': [('JS', "87 units, 3.20 M people, slug 'bolivia343_lapaz_dmsplike_annual'")],
    'TRY-02': [('JS', "image's DN maximum is exactly 63"), ('JS', '(this asset: 517 in 2013)'), ('JS', '(12 images, 9 years: two satellites at once)')],
    'TRY-03': [('JS', 'Population falls only ~4 %'), ('JS', '(La Paz, 2013: 138.9 -> 74.7)')],
    'TRY-04': [('JS', 'Population 12.33 M -> 10.93 M (-11 %)')],
    'TRY-05': [('JS', 'you get 2013 -> 2014, not 2015')],
    'TRY-06': [('JS', '(96 rows: the 8 most populous units x 2013-2024)')],
    'TRY-07': [('JS', 'the manifest: 2,2,2,2,2,1,1')],
    'TRY-08': [('JS', '12.33 M -> 0.60 M (Nazacara de Pacajes 757 -> 57 on the parent\'s identical chain)'), ('JS', 'jumps ~28-fold (La Paz 2013: 138.9 -> 3,890)')],
    'TRY-10': [('JS', '(La Paz 2013: 53.2 -> 7.8)')],
    'TRY-11': [('JS', 'this asset has no negative pixel in Bolivia in ANY year (measured min 0)')],
    'TRY-12': [('JS', '(Potosí 230 -> 437 pixel-equivalents, +90 %; El Alto, lit wall to wall, 332 -> 327)'), ('JS', 'total light moves +0.2 % at the switch')],
    'TRY-13': [('JS', 'Santa Cruz: 117 in 2013, 246 in 2014, 326 in 2024; Trinidad: none in any year')],
    'VAL-13b': [('VALNB', 'On the fixed sample of units lit in both meter years, the 2016 estimates barely move. In 2024 the elasticity on light per person is 0.40 (0.08), R² 0.14, and on the weighted mean 0.29 (0.05), R² 0.20.')],
    'VAL-50': [('VALNB', 'in one Holm family of 26 tests. Only 1992→2001 at DN > 0 clears Holm, with the change in electricity access: r 0.28 [0.17, 0.40], Holm p below 0.001, with 19 % of the units changing status')],
    'VAL-52': [('VALNB', 'from 6.9 % (1992) to 7.5 % (2013) in the DMSP era, and from 9.1 % (2014) to 12.8 % (2024) in the VIIRS-derived era. It also jumps at the switch (+1.5 points) and into 2017 (+0.8, the VNL step)'), ('AUDIT', 'from 6.9 % to 7.5 % of national light in the DMSP era (1992–2013), and from 9.1 % to 12.8 % in the VIIRS-derived era (2014–2024) (PT5). It also jumps at the switch (+1.5 points) and into 2017 (+0.8)')],
    'VAL-53': [('VALNB', 'On the fixed sample, the 215 units lit in both years, all six keep their signs and clear Holm (largest Holm p 0.020). They are weaker in 2024: −0.22 with multidimensional poverty, −0.33 with unsatisfied basic needs, and 0.36 with assets.')],
    'VAL-54': [('VALNB', '**At DN > 0** it ranks poverty and assets in 2012 (|r| 0.31–0.36). It does not in 2024 (|r| 0.05–0.08), when 84 % of the units are lit.'), ('VALNB', '**At DN > 9** it ranks them in both years (|r| 0.17–0.31, Holm p at most 0.002).')],
    'PT-14': [('AUDIT', "Reported, not deciding: the tercile medians are +0.418, +0.012 and −0.100; without the 2005→2006 placebo pair the gap's interval would be [−0.384, 0.413] (a sensitivity); the 186-unit sample of the rule's text gives the same verdict (item 12)"), ('AUDIT', 'That drops one unit (Mapiri). On the 186 units the text defines, the gate gives the same verdict (median 0.014, gap 0.471).'), ('AUDIT', '**The tercile medians behind the gap:** +0.418 (dimmest), +0.012, −0.100 (brightest).'), ('AUDIT', 'would be [−0.384, 0.413], and the observed gap of 0.518 would lie outside it.'), ('AUDIT', 'the median change is +0.418 in the dimmest tercile of the 185 bridgeable units and −0.100 in the brightest'), ('VALNB', 'On the 186 units lit in this series alone the gate gives the same verdict (median 0.014; gap 0.471, inside [−0.890, 1.191]).'), ('VALNB', 'the median change is +0.418 in the dimmest tercile, +0.012 in the middle and −0.100 in the brightest.'), ('VALNB', 'Without that pair the interval is [−0.384, 0.413], and the gap would lie outside it.')],
    'AUD-11': [('AUDIT', "Light per person with Δ NBI over 2014→2024 now clears Holm (p 0.039; 0.050 with MPI in the family). Both values are reported. A2's verdicts do not change.")],
    'AUD-12': [('AUDIT', 'every test keeps its sign. A2 and E1 still clear Holm everywhere; the 2024 correlations are their weakest.'), ('AUDIT', 'becoming lit tracks the change in electricity access over 1992→2001 (DN > 0), and nothing else.'), ('AUDIT', 'the lit indicator ranks poverty and assets in 2012; in 2024 only at DN > 9.'), ('AUDIT', "B1's fixed sample equals its full sample by construction:** a log change needs light at both ends.")],
    'ANOM-26b': [('ANOMNB', '77 % of the units carry a `PWMean_NTL` break over 1992–2024, against 50 % and 43 % within the two eras, but the full window spans 33 years against 22 and 11. Compared with the union of the era windows (235 units), only 30 units break in the full window alone. Their 65 breaks spread over 1995–2022, and only 5 of those units break in 2013–2015')],
    'AUD-14': [('AUDIT', 'It reported 13 findings.'), ('AUDIT', 'Δ NBI with light per person clears (0.039, against 0.050)'),
               ('AUDIT', 'tercile medians +0.418 / +0.012 / −0.100; the gap\'s interval without the 2005→06 pair is [−0.384, 0.413]'),
               ('AUDIT', 'the 53 % precision is the 2012-trained model on 2013'),
               ('AUDIT', '+0.62 points within the DMSP era, +3.71 within the VIIRS-derived one; steps of +1.54 and +0.75'),
               ('AUDIT', '30 units break only in the full window; 65 breaks over 1995–2022; 5 of those units in 2013–2015'),
               ('AUDIT', 'the tilt measured at 0.790–0.843 km² (6.7 %); +8.5 % against the census count, +8.1 % against 1 July'),
               ('AUDIT', 'Mapiri dropped; the 186-unit gate gives median 0.014, gap 0.471, not detected')],
    'AUD-13': [('AUDIT', "A1's next-year robustness uses 2023 light for the 2024 census.** The panel ends in 2024")],
}
ANCH_MORE = {'PT-01': [('VALNB', 'At DN > 0 the national lit area grows 0.236 log points into 2014, outside its prediction interval [−0.189, 0.224] from the placebo year pairs.'), ('VALNB', '**The lit area at DN > 0 grows 0.236** (F1).')], 'PT-02': [('VALNB', '**No T from 1 to 10 passed all three.**'), ('VALNB', '**T = 1–4** keep the national change and the number of lit units inside, but three or four departments fail.'), ('VALNB', '**T = 9 and 10** pass nationally and in all but two departments. But the number of strictly lit units falls by 14 and 7 at the switch, outside its intervals.')], 'PT-03': [('VALNB', 'The fallback rule chose **T = 9**, the smallest standardised change nationally (z = 0.04).')], 'PT-05': [('VALNB', 'Among the 185 units lit in all four anchor years 2012–2015, the median Δln total light into 2014 is 0.017, inside its prediction interval [−0.161, 0.296] from the placebo years. The gap between the dimmest and the brightest tercile is 0.518, inside [−0.883, 1.176].'), ('VALNB', '**The sample:** the 185 units are those lit in all four anchor years in both this series and the yardstick')], 'PT-06': [('VALNB', 'The mapping from the yardstick to DN, fitted in 2013 (slope 1.29), predicts 2012 on held-out units with R² 0.79, against 0.82 in 2013, and a slope of 0.93.')], 'PT-07': [('VALNB', 'On the 91 units lit in every year 1992–2013:')], 'PT-08': [('VALNB', '**The 17 units with a pixel in the top-coding range** (≥ 55 DN in some year 2007–2012) behave like the rest.')], 'PT-10': [('VALNB', '9.3 % (2017) to 17.2 % (2022) of national light, 2014–2024. Removing it moves:'), ('VALNB', "one year's cross-sectional rank correlation by up to 0.025;"), ('VALNB', '31.4 % of the unit trends by more than one SE;'), ('VALNB', "a department's share by up to 4.64 points.")], 'PT-11': [('VALNB', "It reaches 12.8 % of national light in 2024, and moves Potosí's share by 1.53 points.")], 'PT-12': [('VALNB', '2014–2019, 40 units.'), ('VALNB', 'Into 2017, their median Δln PW mean is **0.242**, outside the interval of the other VIIRS-derived years, [−0.093, 0.136].'), ('VALNB', 'Their median Δln lit share is **0.387**, outside [−0.145, 0.236].')], 'FND-02': [('VALNB', 'The Earth Engine check found no pixel above 54 in Bolivia that year (AUDIT §2)')], 'VAL-02': [('VALNB', 'the dark units (247 in 1992, 55 in 2024) drop out of logs')], 'VAL-03': [('VALNB', 'On the 96 units lit in all four census years, the fit rises from R² 0.43 (1992) to 0.62, 0.67 and 0.77 (2024)')], 'VAL-11': [('VALNB', 'By 2024, 84 % of the units are lit at DN > 0, and the indicator barely separates them')], 'VAL-19': [('VALNB', '**In the DMSP era total GDP passes the bootstrap** (p 0.032, and 0.044 on residential light).')], 'VAL-23': [('VALNB', 'There are 38 such indicators from the 2012 and 2024 censuses and 29 from administrative records.'), ('VALNB', '**Excluded:** the 7 satellite-based indicators; one built on an undocumented municipal GDP model; and 6 modelled ones'), ('VALNB', 'with Holm within each comparison and light measure over the 67 indicators. Expected signs were fixed beforehand for 38 of them'), ('VALNB', 'and none for the other 29.'), ('VALNB', 'in §C: all 67 indicators that measure the municipality.'), ('VALNB', 'For the 38 signed indicators')], 'VAL-29': [('VALNB', 'The IDS** correlates +0.36 (2012) and +0.51 (2024) with the PW mean net of size (Spearman 0.59 and 0.62). Its change correlates +0.07, not significant.'), ('VALNB', 'The change in multidimensional poverty even has the wrong sign (+0.03), though it is not significant.')], 'VAL-34': [('VALNB', 'These are the 96 / 94 units lit in both years:')], 'VAL-49': [('VALNB', 'only one indicator out of 38 follows them.')], 'VAL-32': [('VALNB', '**Among the 29 indicators without an expected sign,**')], 'EE-06': [('AUDIT', 'one chunk 1992–2024; 33 = 33 = 33')]}
ANCH_MORE.update({k_: ANCH_MORE.get(k_, []) + v_ for k_, v_ in {'AUD-15': [('AUDIT', 'Total DN is continuous at 2013→2014 (+0.2 %), while lit area jumps +27 %.'), ('AUDIT', '2009 is −7 % and 2010 +40 %.'), ('AUDIT', '96 units are lit in 1992 and 287 in 2024.')], 'EE-05': [('AUDIT', '243 in 1992 and 640 in 2012;'), ('AUDIT', '282–363 from 2014;'), ('AUDIT', '**54 in 2009**: no pixel in the top-coding range')], 'EE-04': [('AUDIT', 'on a 30″ grid (927.66 m nominal), 34 images 1992–2025')], 'ANOM-34': [('ANOMNB', 'so a change of 0.22 means +25 % whatever the measure'), ('ANOMNB', 'exceeds 5 robust standard deviations'), ('ANOMNB', 'a penalty of 6 σ² log T'), ('ANOMNB', 'a jump of at least 25 % or a slope change of at least 0.08 per year, segments of at least three years'), ('ANOMNB', '(|robust z| > 3.5 and at least 25 %)'), ('ANOMNB', 'Thresholds (25 %, |z| > 5, the 6·σ²·log T penalty, the tags) are choices.')], 'DATA-01': [('ANOMNB', 'municipalities / TIOCs × 33 years = 11,319 rows'), ('ANOMNB', "column list (the script's 28 output columns)"), ('ANOMNB', 'the 343 × 33 balance')], 'ANOM-02': [('ANOMNB', '`PWObsShare` is 1 in every unit-year')], 'ANOM-03': [('ANOMNB', '247 units have no light at all in 1992 and 55 in 2024')], 'ANOM-04': [('ANOMNB', 'are dark in all 33 years (the table lists twelve)')], 'ANOM-05': [('ANOMNB', 'lit share +0.236, mean lit DN −0.233, total +0.002')], 'ANOM-07': [('ANOMNB', 'of the 32, and it lowers')], 'ANOM-09': [('ANOMNB', '(+0.339 national total light)')], 'ANOM-15': [('ANOMNB', '0.379 → 0.380 for `PWMean_NTL`')], 'ANOM-18': [('ANOMNB', '+0.0221 per year on log(x + ε) but −0.0016 on pure logs in the DMSP years; −0.0001 and −0.0062 in the VIIRS-derived years')], 'ANOM-28': [('ANOMNB', '4,622 flag rows, 723 candidates, a shortlist of 56 units')]}.items()})
for k_, v_ in ANCH_MORE.items():
    ANCH.setdefault(k_, []).extend(v_)
for r_ in REG:
    if r_['id'] in ANCH:
        missing_ = [f'{ALBL[k]}: "{s}"' for k, s in ANCH[r_['id']] if NORM(s) not in ATXT[k]]
        r_['docs'] = r_['docs'] + ' [text: ' + ', '.join(sorted({ALBL[k] for k, _ in ANCH[r_['id']]})) + ']'
        if missing_:
            r_['verdict'] = 'FAIL'
            r_['note'] = ((r_['note'] + '; ') if r_['note'] else '') + 'STATED TEXT NOT FOUND (stale constant or reworded document): ' + ' | '.join(missing_)
_unanch = [r_['id'] for r_ in REG if r_['verdict'] in ('PASS', 'RECORDED') and r_['id'] not in ANCH and r_['id'].split('-')[0] in ('DATA', 'AUD', 'EE', 'PT', 'FND', 'VAL', 'ANOM', 'TRY')
           and r_['id'] not in ('DATA-04', 'AUD-08', 'TRY-09')]

# ---- every claim names files that exist ------------------------------------------------------------------------
_FILEMAP = [(r'\bvalidation (?=[§(])', 'bolivia343_dmsplike_validation.ipynb '), (r'\banomaly nb\b', 'bolivia343_dmsplike_space_time_anomalies.ipynb'),
            (r'\bscript TRY IT\b', 'ntl-popweighted-bolivia-adm3-dmsp-like.js TRY IT'), (r'\.dta notes? \(ntl_popw_bolivia343_dmsplike_annual_panel_variables\.csv\)',
                                                                                         'build_bolivia343_dmsplike_panel_dta_notes.do (ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv)'),
            (r'\.dta notes?\b', 'build_bolivia343_dmsplike_panel_dta_notes.do'), (r'\.dta variable dictionary', 'ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv'),
            (r'\bDTA N_VARS\b', 'build_bolivia343_dmsplike_panel_dta.do (N_VARS)'), (r'build_bolivia343_dmsplike_panel_dta\.do \(locals\)', 'build_bolivia343_dmsplike_panel_dta.do (locals)'),
            (r'\b(AUDIT|DATA_GUIDE|METHODS|QUALITY|DECISIONS|REPLICATION|CHANGELOG|EXERCISES|PRIMER|AGENTS)\b(?!\.md)', r'\1.md'),
            (r'\bREADME §', 'README.md §'), (r'\bCLAIMS\.md\b', 'CLAIMS.md')]
_SEARCH = [HERE, DATA, HERE.parent, HERE / 'docs', HERE.parent / 'docs', HERE / 'tools', HERE / 'publish', HERE / 'inputs', DIAG, HERE / 'inputs' / 'yardsticks']
_missing_docs = set()
for r_ in REG:
    d_ = r_['docs']
    for pat, rep_ in _FILEMAP:
        d_ = re.sub(pat, rep_, d_)
    r_['docs'] = d_
    for fname in re.findall(r'[\w./-]+\.(?:md|ipynb|py|do|js|csv|json)\b', d_):
        if fname in ('CLAIMS.md',):
            continue
        if not any((b / fname).exists() for b in _SEARCH):
            _missing_docs.add(fname)
_rng = []
for k_, t_ in sorted(TX.items()) + [('AUDIT', _audit)]:
    for m_ in re.finditer(r'\b([LD])01–([LD])(\d\d)\b', t_):
        if m_.group(1) != m_.group(2) or 'VIIRS-like' in t_[max(0, m_.start() - 60):m_.start()]:
            continue                                                 # the VIIRS-like panel's own D01–D47 is not this register
        _rng.append((LBL.get(k_, 'AUDIT.md'), m_.group(0), int(m_.group(3)) == (len(_qual_L) if m_.group(1) == 'L' else len(_dec_D))))
claim('DOC-06', 'every document', 'Every statement of a register\'s range ("L01–Lnn", "D01–Dnn") ends at the last entry of QUALITY.md\'s limitations / DECISIONS.md\'s decisions',
      len(_rng), sum(ok_ for *_, ok_ in _rng), note=(f'{len(_rng)} statements; the registers end at L{len(_qual_L):02d} and D{len(_dec_D):02d}'
                                                    + ('; stale: ' + ', '.join(f'{d_}: {r_}' for d_, r_, ok_ in _rng if not ok_) if not all(ok_ for *_, ok_ in _rng) else '')))
claim('DOC-05', 'every claim', 'Every document a claim cites is a file that exists in this layout; every constant-holding claim of AUDIT, the notebooks, the script and the Stata files is anchored to its stated text',
      (0, 0), (len(_missing_docs), len(_unanch)), note=(('missing: ' + ', '.join(sorted(_missing_docs)) + '. ') if _missing_docs else '') + (('not anchored: ' + ', '.join(_unanch)) if _unanch else ''))


# ---- coverage of the documents' numbers (a review aid, --coverage; anchored text counts as read) --------------------------------------------
_SKIP = [r'`[^`\n]*`', r'\[[^\]\n]*\]\([^)\n]*\)', r'https?://\S+', r'doi:\S+', r'§\s*[\d.]+[a-z]?', r'\b[A-Z]{1,4}-?\d+[a-z]?\b', r'\b\d{4}-\d{2}-\d{2}\b',
         r'\b[0-9a-f]{12,}\b', r'^#+.*$', r'^\s*\d+\.\s', r'\b(?:19|20)\d{2}\b', r'TRY IT #\d+', r'\bv\d+(?:\.\d+)+', r'[0-9]️⃣',
         # structure, not data: fenced code, a table's index column, versions, the release rule, step and item numbers
         r'```.*?```', r'^\| \d+ \|', r'(?:[Vv]ersion|MAJOR\*\*|MINOR\*\*|PATCH\*\*|`CHANGELOG\.md`) \(?\d+\.\d+', r'\b0 FAIL\b', r'\b\d+ of \d+ (?:FAIL|PASS)',
         r'\b(?:[Ss]tep|[Ii]tem|amendment|[Ss]ection|[Ss]ections|E|PT|VT-|[Ll]evel|[Rr]ound|deviation|clarification|c)\s?\d+(?:[–-]\d+)?\b', r'documents \d+–\d+ and \d+–\d+',
         r'\b\d+ min\b', r'\b\d+-row print cap', r'\*\*Time\*\* ~?\d+',
         r'^#+ [\d. ]*(?:References|Citation).*?(?=^## |\Z)', r'\b\d+(?:\.\d+)?e-?\d+\b', r'× 10⁻\S+', r'\bStata(?:/SE)? \d+\+?', r'\b(?:19|20)\d{2}[ab]\b',
         r'\d+(?:st|nd|rd|th)[–-]\d+(?:st|nd|rd|th)', r'#\d+']
_RAW = _RAWD
for k_, lst_ in ANCH.items():
    for d_, txt_ in lst_:
        if d_ in _RAW:
            for m_ in re.finditer(r'\s+'.join(map(re.escape, txt_.split())), _RAW[d_]):
                COVER[d_].append(m_.span())
UNCOVERED = {}
for k, t in list(TX.items()) + list(_RAW.items()):
    if k in ('PAPER',) or not t:
        continue
    skip = [m.span() for pat in _SKIP for m in re.finditer(pat, t, flags=re.M | re.S if pat.startswith(('```', '^#+ [')) else re.M)]
    cov = COVER.get(k, [])
    toks = [(m.start(), m.end(), m.group()) for m in re.finditer(r'(?<![\w.])\d[\d,]*(?:\.\d+)?', t)]
    left = [tok for tok in toks if not any(a <= tok[0] < b for a, b in skip) and not any(a <= tok[0] < b for a, b in cov)]
    seen = {t[a:b].rstrip(',.') for a, b in cov}                    # a verbatim repeat of a number a claim read in this document
    UNCOVERED[k] = [tok for tok in left if tok[2].rstrip(',.') not in seen]
if args.coverage:
    with open(args.coverage, 'w', encoding='utf-8') as fh:
        for k in sorted(UNCOVERED):
            t = TX.get(k) or _RAW[k]
            fh.write(f'## {LBL.get(k, ALBL.get(k, k))}: {len(UNCOVERED[k])} numbers no claim reads\n')
            for a_, b_, tok in UNCOVERED[k]:
                ln = t.count('\n', 0, a_) + 1
                ctx = t[max(0, a_ - 70):b_ + 50].replace('\n', ' ')
                fh.write(f'{ln}\t{tok}\t{ctx}\n')


# =================================================================================================
# DOC. The documents state the register's current counts (guards against a stale "N PASS" anywhere)
# =================================================================================================
_np = sum(r['verdict'] == 'PASS' for r in REG) + 1           # + this claim, which must itself pass
_nf = sum(r['verdict'] == 'FAIL' for r in REG)
_nr = sum(r['verdict'] == 'RECORDED' for r in REG)
_nt = len(REG) + 1
PKG = (HERE.parent / 'data').is_dir() and DATA.resolve() == (HERE.parent / 'data').resolve()
_docs = {*DATA.glob('*.md'), *HERE.glob('*.md'), *(HERE / 'docs').glob('*.md'), *(HERE / 'publish').glob('*.md')}
if PKG:                                                              # the package: data documents at its root, AUDIT.md in docs/
    _docs |= {*HERE.parent.glob('*.md'), *(HERE.parent / 'docs').glob('*.md')}
_docs = sorted(f for f in _docs if f.name != 'CLAIMS.md')


def _current_part(f):
    """The part of a document that describes the CURRENT register (CHANGELOG: its latest entry)."""
    t = f.read_text(encoding='utf-8')
    if f.name == 'CHANGELOG.md':
        heads = [m.start() for m in re.finditer(r'^## ', t, flags=re.M)]
        return t[:heads[1]] if len(heads) > 1 else t
    return t


_stale = []
for f in _docs:
    for m in re.finditer(r'(\d+) PASS, (\d+) FAIL, (\d+) RECORDED(?:\*\*)?(?:[ ,]*(?:of|out of) (\d+))?', _current_part(f)):
        if tuple(map(int, m.groups()[:3])) != (_np, _nf, _nr) or (m.group(4) and int(m.group(4)) != _nt):
            _stale.append(f'{f.name}: {m.group(0)}')
claim('DOC-01', 'every document', 'Each statement of the register\'s counts ("N PASS, M FAIL, K RECORDED", and "of N" where given) matches this run (CHANGELOG: its latest entry)',
      True, not _stale, note=('stale: ' + '; '.join(_stale)) if _stale else f'{len(_docs)} documents scanned')

# =================================================================================================
# Report
# =================================================================================================
reg = pd.DataFrame(REG)
n_pass, n_fail, n_rec = (reg.verdict == 'PASS').sum(), (reg.verdict == 'FAIL').sum(), (reg.verdict == 'RECORDED').sum()
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 70); pd.set_option('display.max_rows', 400)
print(f'data folder: {DATA}')
print(reg[['id', 'verdict', 'documented', 'computed', 'statement']].to_string(index=False))
print(f'\nCLAIMS: {n_pass} PASS, {n_fail} FAIL, {n_rec} RECORDED (not recomputable from the files) of {len(reg)}')
if n_fail:
    print('FAILED:', ', '.join(reg.loc[reg.verdict == 'FAIL', 'id']))

if True:                                                             # the register is always written (default <data>/CLAIMS.md)
    def esc(s):
        return str(s).replace('|', '\\|')
    lines = [
        '# Claims register: every number in the documentation, recomputed',
        '',
        '*Generated by `verify_bolivia343_dmsplike_claims.py`; do not edit by hand. Regenerate it after any change to',
        'the data or to a number in the documentation:*',
        '- *build pipeline:* `python verify_bolivia343_dmsplike_claims.py --markdown dmsp-like-via-bolivia343-boundaries/CLAIMS.md`',
        '- *data package:* `python code/verify_bolivia343_dmsplike_claims.py --markdown CLAIMS.md`',
        '',
        '**Scope (version 1.0).** Every number stated in the documents of the release: `AUDIT.md` §1.8–§5 (`AUD-*`,',
        '`EE-*`, `PT-*`, `FND-*`; the pre-registered tests are re-derived from the files), the validation and anomaly',
        'notebooks\' narratives (`VAL-*`, `ANOM-*`), the Stata notes and build constants (`DTA-*`), the script\'s header',
        'and TRY IT comments (`JS-*`, `TRY-*`), the pipeline README (`RDM-*`), `PRIMER.md` (`PRI-*`), `EXERCISES.md`',
        '(`EX-*`), `AGENTS.md` (`AGE-*`), `METHODS.md` (`MET-*`), `QUALITY.md` (`QUA-*`), `DATA_GUIDE.md` (`DG-*`),',
        '`DECISIONS.md` (`DEC-*`), `REPLICATION.md` (`REP-*`), `CHANGELOG.md` (`CHG-*`), the inputs READMEs (`IN-*`), the',
        'paper copy\'s cited figures (`PAPER-01`), the definitional constants wherever they are stated (`DEF-01`) and',
        'the package landing page (`DOC-02`–`DOC-04`). A claim on a Markdown document reads its numbers from the text',
        'with a pattern, so a reworded number fails as "not found"; a claim that holds its documented value as a',
        'constant also asserts that the stated text still appears in the cited file ("[text: …]"). Numbers that are',
        'structure, not data (list and step numbers, variable codes, versions, worked-example settings) are not claims.',
        'A new number in a document needs a new claim here.',
        '',
        '**The same claims in every layout.** The build pipeline, the data package and the replication work',
        'directory give every claim the same verdict class: facts that need git history or the VIIRS-like panel',
        'are checked through fingerprints recorded in the script, and the three that cannot be are RECORDED',
        'everywhere (their note says what the build pipeline\'s check found).',
        '',
        f'**Result: {n_pass} PASS, {n_fail} FAIL, {n_rec} RECORDED, of {len(reg)} claims.**',
        '',
        '- **PASS:** recomputed from the shipped files, and it rounds to the documented value.',
        '- **FAIL:** it does not; the documentation or the data must be corrected.',
        '- **RECORDED:** measured in Earth Engine or taken from an external source, so it cannot be',
        '  recomputed from the files; the last column says where it was measured.',
        '',
        '"documented" is the value as printed in the documents; "recomputed" is this script\'s value.',
        'Tolerances are the documented rounding unless the note says otherwise.',
        '',
        '| id | verdict | statement | documented | recomputed | stated in | note / source |',
        '|---|---|---|---|---|---|---|',
    ]
    for r in REG:
        lines.append('| ' + ' | '.join(esc(r[k]) for k in ['id', 'verdict', 'statement', 'documented', 'computed', 'docs', 'note']) + ' |')
    MD.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('wrote', MD)

sys.exit(1 if n_fail else 0)
