"""Render the documents of the six datasets from pipelines/docs/templates/ (the two monthly ones, from 2.1, from
pipelines/docs/templates/monthly/).

    uv run python docs/render.py            write datasets/<id>/{README,DATA_GUIDE,...}.md, CLAIMS.md,
                                            validation/claims.json, CITATION.cff, references.bib, LICENSE.md;
                                            and the main findings: FINDINGS.md (repository root) and
                                            docs/results/findings.json, from docs/findings.yaml
    uv run python docs/render.py --check    fail if any rendered file differs from the one on disk

Every number in a document comes from facts.py (`f`, `q`, `ev` in the templates); each one used is a
claim, listed in CLAIMS.md and in validation/claims.json for verify_claims.py. A computed fact about a statistic
names its column: f(key, spec, col). The templates speak of the two evaluated statistics through `heads` (the
plain mean and the PW mean: their column here, family and name) and of all statistics through `cat`.
"""
import json
import sys
from pathlib import Path

import jinja2

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from facts import NO_COLUMN, REPO, Facts  # noqa: E402
from registry import (ALL_DS, DS, EVALUATED, MDS, MENU_DESIGN, MENU_RULE, RELEASE, RELEASED, SERIES,  # noqa: E402
                      STATS, V1, V20, V20_DATE, V21, V21_DATE, VERSION, NEW22, DOI)
from variables import entries, rows, value_label  # noqa: E402

DOCS = ['README', 'DATA_GUIDE', 'METHODS', 'INEQUALITY', 'QUALITY', 'DECISIONS', 'CHANGELOG', 'REPLICATION', 'PRIMER',
        'EXERCISES', 'AUDIT']
EXTRA = {'CITATION.cff': 'CITATION.cff.j2', 'LICENSE.md': 'LICENSE.md.j2'}
BIB = HERE / 'references.bib'           # shipped verbatim in every dataset
MBIB = HERE / 'references_monthly.bib'  # appended in the monthly datasets (the fire flags' source)
RELEASE_DATE = RELEASED
NAME = {'ntl_mean': ('the plain mean', 'The plain mean'), 'ntl_pw': ('the PW mean', 'The PW mean')}
SEAM = 'pipelines/reharmonize/results/seam_stats.json'

ENV = jinja2.Environment(loader=jinja2.FileSystemLoader(HERE / 'templates'), undefined=jinja2.StrictUndefined,
                         trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)


def codes(ids):
    """A list of names as Markdown code, joined: `a`, `b` and `c`."""
    ids = [f'`{k}`' for k in ids]
    return '' if not ids else ids[0] if len(ids) == 1 else ', '.join(ids[:-1]) + ' and ' + ids[-1]


ENV.filters['codes'] = codes


def heads(d):
    """The two evaluated statistics of a dataset, as the templates use them."""
    return [dict(stat=k, col=d.col(k), w=STATS[k].family, lk='PW' if STATS[k].family == 'pw' else 'mean',
                 name=NAME[k][0], Name=NAME[k][1]) for k in EVALUATED]


def catalogue(d):
    """Every statistic of a dataset with its column and its dictionary entry."""
    lab = {v['name']: v for v in entries(d, 'panel')}
    return [dict(id=st.id, col=d.col(st), family='area' if st.family == 'mean' else 'people', kind=st.kind,
                 unit=st.unit, menu=st.menu, evaluated=st.evaluated, source=st.source, rh=st.rh,
                 label=lab[d.col(st)]['label'], units=lab[d.col(st)].get('units', ''),
                 definition=lab[d.col(st)]['definition']) for st in d.stats()]


def counts(d, cat):
    """How the documents count a dataset's statistics: area and people (the statistics of 2.0 and 2.1, with
    `ntl_cv`/`ntl_gini`, which are area statistics) and inequality (kind 'inequality', 2.2; `ineq_tv` of them in
    2015-2024 only); and, for the history of 2.0 and 2.1 (CHANGELOG), the statistics the dataset carried then: none
    of NEW22, nor `ntl_cv`/`ntl_gini` in a reharmonized dataset."""
    old = [c for c in cat if c['id'] not in NEW22 and not (d.rh and c['id'] in ('ntl_cv', 'ntl_gini'))]
    return dict(n_area=sum(c['family'] == 'area' and c['kind'] != 'inequality' for c in cat),
                n_people=sum(c['family'] == 'people' and c['kind'] != 'inequality' for c in cat),
                n_ineq=sum(c['kind'] == 'inequality' for c in cat),
                ineq_tv=sum(c['kind'] == 'inequality' and STATS[c['id']].years == (2015, 2024) for c in cat),
                cat_old=old, n_area_old=sum(c['family'] == 'area' for c in old),
                n_people_old=sum(c['family'] == 'people' for c in old))


def seam_info(d):
    """The descriptive seam check of the dataset's statistics (reharmonize/seam_stats.py): per statistic its z, its
    rank p, and whether the seam lies beyond every ordinary window (p = 1 / (windows + 1)) or within the ordinary
    range (|z| < 2)."""
    J = json.loads((REPO / SEAM).read_text())['results'][d.series.key]
    W = J['ordinary_windows']
    out = {}
    for k, v in J['by_statistic'].items():
        r = dict(v[d.kind])
        r['beyond'] = r['rank_p'] <= 1 / (W + 1) + 1e-12
        r['within'] = r['z'] is not None and abs(r['z']) < 2 and not r['beyond']
        r['original'] = v['original']
        out[k] = r
    return dict(windows=W, rows=out, beyond=[k for k, r in out.items() if r['beyond']],
                within=[k for k, r in out.items() if r['within']],
                between=[k for k, r in out.items() if not r['beyond'] and not r['within']],
                path=lambda k, f: f'results/{d.series.key}/by_statistic/{k}/{d.kind}/{f}', file=SEAM)


V1_COLUMNS = REPO / 'pipelines' / 'regression' / 'v1_columns.sha256'


def v1_map(d):
    """Where each column of 1.0's files is in this dataset (CHANGELOG), from the lock of regression/v1_columns.py,
    which checks that each has the same text: one entry per (1.0 file, 2.0 file, rows), with the columns that kept
    their name and those renamed."""
    groups = {}
    for line in V1_COLUMNS.read_text().splitlines():
        _, _, _, v1, _, v2, *f = line.split()
        (v1f, v1c), (v2f, v2c) = v1.rsplit(':', 1), v2.rsplit(':', 1)
        aux = v1f == f'datasets/_shared/{d.series.key}_auxiliaries.csv' and not d.rh
        if not (v2f.startswith(f'datasets/{d.id}/') or aux):
            continue
        rows_ = next((t[1:-1] for t in f if t.startswith('[')), '')
        g = groups.setdefault((v1f, v2f, rows_), dict(old=v1f.removeprefix('datasets/'),
                                                      new=v2f.removeprefix(f'datasets/{d.id}/'), rows=rows_,
                                                      same=[], renamed=[]))
        if v1c == v2c:
            if v1c not in g['same']:
                g['same'].append(v1c)
        else:
            g['renamed'].append((v1c, v2c))
    return list(groups.values())


def context(d, F):
    s = d.series
    other = [x for x in DS.values() if x.id != d.id]
    rec = json.loads((REPO / 'evaluation' / 'results' / 'recommendation.json').read_text())
    cat = catalogue(d)
    mine = {st.id for st in d.stats()}
    return dict(d=d, s=s, rh=d.rh, viirs=s.key == 'viirs-like', dmsp=s.key == 'dmsp-like',
                f=F.f, q=F.q, qmax=F.qmax, ev=F.ev, raw=F.raw, rawq=F.rawq, VERSION=VERSION, V20=V20, V21=V21, DOI=DOI,
                RELEASE=RELEASE, DATE20=V20_DATE, DATE21=V21_DATE, MDS=MDS, ALL_DS=ALL_DS,
                DATE=RELEASE_DATE, DS=DS, SERIES=SERIES, STATS=STATS, other=other, rec=rec, twin=d.twin,
                counterpart=DS[f"{'dmsp-like' if s.key == 'viirs-like' else 'viirs-like'}-{d.kind}"],
                heads=heads(d), cat=cat, **counts(d, cat),
                nonscaling=[st.id for st in d.twin.stats() if st.id not in mine and st.source != 'ee'] if d.rh else [],
                nonscaling_old=[st.id for st in d.twin.stats() if (st.id not in mine or st.id in ('ntl_cv', 'ntl_gini'))
                                and st.id not in NEW22 and st.source != 'ee'] if d.rh else [],
                evfile=lambda h: f"evaluation/results/{d.id}/{h['stat']}.json", seam=seam_info(d),
                MENU_RULE=MENU_RULE, MENU_DESIGN=MENU_DESIGN, V1=V1, v1map=v1_map(d), v1ids=[k for k, m in V1.items() if m['dataset'] == d.id],
                v1new=[c['id'] for c in counts(d, cat)['cat_old'] if c['col'] not in {x for g in v1_map(d) for x in g['same'] + [o for o, _ in g['renamed']]}],
                panel_vars=entries(d, 'panel'), agg_vars=entries(d, 'aggregates'), dict_rows=rows(d),
                value_label=value_label,
                a1=s.era1[0] + (1 if 1992 in s.partial_years else 0),
                b2=s.era2[0] + (1 if s.era2[0] in s.partial_years else 0))


# The results files the monthly documents quote (2.1)
MFILES = dict(
    EV='evaluation/results/monthly/viirs-like-monthly-original/{}.json', DEC='evaluation/results/monthly/decision.json',
    AMEND='evaluation/amendments/2026-12-06-monthly.yaml',
    SEAM='pipelines/reharmonize/results/seam_stats_monthly.json', FIT='pipelines/reharmonize/results/viirs_like_monthly.json',
    ASM='pipelines/reharmonize/results/assemble_rh_monthly.json', PROV='pipelines/originals/results/provenance_monthly.json',
    CEE='pipelines/originals/results/check_ee_monthly.json', CZ='pipelines/originals/results/check_zonal_monthly.json',
    MVA='pipelines/originals/results/monthly_vs_annual.json', P7='pipelines/ee/probes/results/p7_monthly_sources.json',
    JSP='pipelines/ee/probes/results/js_parity_monthly.json', EERH='pipelines/ee/probes/results/ee_rh_check.json',
    MENU='pipelines/originals/results/stats_menu_monthly.json', DTA='pipelines/stata/results/check_panel_dta.json')


def context_monthly(d, F):
    """The monthly datasets' documents (templates/monthly/): no common evaluation (C3-C10 are annual), the monthly
    seam check of amendment 2 instead; the annual VIIRS-like dataset of the same kind holds the shared machinery."""
    s = d.series
    cat = catalogue(d)
    mine = {st.id for st in d.stats()}
    orig, rhd = MDS['viirs-like-monthly-original'], MDS['viirs-like-monthly-reharmonized']
    return dict(d=d, s=s, rh=d.rh, f=F.f, q=F.q, qmax=F.qmax, raw=F.raw, rawq=F.rawq, VERSION=d.version, V20=V20, DOI=DOI,
                V21=V21, RELEASE=RELEASE, DATE=RELEASE_DATE, DATE21=V21_DATE, DS=DS, ALL_DS=ALL_DS, MDS=MDS, STATS=STATS, twin=d.twin,
                orig=orig, rhd=rhd, annual=DS[f'{s.stats_key}-{d.kind}'], A_ORIG=DS[f'{s.stats_key}-original'],
                A_RH=DS[f'{s.stats_key}-reharmonized'], heads=heads(d), cat=cat, **counts(d, cat),
                nonscaling=[st.id for st in orig.stats() if st.id not in mine and st.source != 'ee'] if d.rh else [],
                MF=MFILES, evm=lambda st, path, spec='': F.q(MFILES['EV'].format(st), path, spec),
                sm=lambda run, path, spec='': F.q(MFILES['SEAM'], f'results/runs/{run}/{path}', spec),
                run_o=lambda h: f'{orig.id}:{h["stat"]}', run_r=lambda h: f'{rhd.id}:{h["stat"]}_rh',
                run_a=lambda h, kind: f'viirs-like-{kind}:{h["stat"]}' + ('_rh' if kind == 'reharmonized' else ''),
                MENU_RULE=MENU_RULE, MENU_DESIGN=MENU_DESIGN, panel_vars=entries(d, 'panel'),
                agg_vars=entries(d, 'aggregates'), dict_rows=rows(d), value_label=value_label,
                MONTHS_ABBR=['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])


def render_dataset(d):
    F = Facts(d)
    ctx = context_monthly(d, F) if d.monthly else context(d, F)
    tdir = 'monthly/' if d.monthly else ''
    out = {}
    for name in DOCS:
        F.doc = f'{name}.md'
        out[f'{name}.md'] = ENV.get_template(f'{tdir}{name}.md.j2').render(**ctx)
    for fname, tpl in EXTRA.items():
        F.doc = fname
        out[fname] = ENV.get_template(tdir + tpl).render(**ctx)
    if d.rh and not d.monthly:
        F.doc = 'rasters/README.md'
        out['rasters/README.md'] = ENV.get_template('RASTERS_README.md.j2').render(**ctx)
    out['references.bib'] = BIB.read_text(encoding='utf-8') + (MBIB.read_text(encoding='utf-8') if d.monthly else '')
    claims = F.claims()
    F.doc = 'CLAIMS.md'
    out['CLAIMS.md'] = ENV.get_template(f'{tdir}CLAIMS.md.j2').render(claims=claims, **ctx)
    out['validation/claims.json'] = json.dumps(dict(dataset=d.id, version=d.version, claims=claims), indent=1,
                                               ensure_ascii=False) + '\n'
    return out


# The series of findings.yaml (the eight evaluated series, 1.0's aliases, and the monthly headlines): (dataset,
# statistic) and the statistic's column
_PAIRS = dict(VO=('viirs-like-original', 'ntl_mean'), VP=('viirs-like-original', 'ntl_pw'),
              VRM=('viirs-like-reharmonized', 'ntl_mean'), VRP=('viirs-like-reharmonized', 'ntl_pw'),
              DO=('dmsp-like-original', 'ntl_mean'), DP=('dmsp-like-original', 'ntl_pw'),
              DRM=('dmsp-like-reharmonized', 'ntl_mean'), DRP=('dmsp-like-reharmonized', 'ntl_pw'),
              # the monthly datasets' headline statistics (2.1; judged at the seam only, by amendment 2)
              MO=('viirs-like-monthly-original', 'ntl_mean'), MP=('viirs-like-monthly-original', 'ntl_pw'),
              MRM=('viirs-like-monthly-reharmonized', 'ntl_mean'), MRP=('viirs-like-monthly-reharmonized', 'ntl_pw'))
ALIAS = {k: dict(ds=ds, stat=st, col=ALL_DS[ds].col(st), label=f'{ds}/{st}') for k, (ds, st) in _PAIRS.items()}
FINDINGS_JSON = HERE / 'results' / 'findings.json'


def render_findings(planned=()):
    """FINDINGS.md and findings.json: each finding's statement and caveats rendered with the facts of the datasets it
    names; every number is a claim with its dataset, re-derived by verify_claims.py findings. A source must exist, or
    be among the files rendered with it (`planned`)."""
    import yaml
    spec = yaml.safe_load((HERE / 'findings.yaml').read_text(encoding='utf-8'))
    F = {i: Facts(d) for i, d in ALL_DS.items()}
    log, cur = [], {}

    def add(c, dataset):
        log.append(dict(finding=cur['id'], dataset=dataset,
                        **{k: c[k] for k in ('key', 'column', 'kind', 'spec', 'text', 'source')}))
        return c['text']

    def f(a, key, spec='', col=None):
        """A computed fact of an evaluated series `a` (an alias), on its column or on `col` of its dataset."""
        F[a['ds']].doc = 'FINDINGS.md'
        F[a['ds']].f(key, spec, None if key.split(':')[0] in NO_COLUMN else (col or a['col']))
        return add(F[a['ds']].log[-1], a['ds'])

    def ev(a, path, spec=''):
        F[a['ds']].doc = 'FINDINGS.md'
        F[a['ds']].ev(a['stat'], path, spec)
        return add(F[a['ds']].log[-1], '')

    def q(file, path, spec=''):
        F['viirs-like-original'].q(file, path, spec)
        return add(F['viirs-like-original'].log[-1], '')

    ctx = dict(f=f, ev=ev, q=q, **ALIAS)
    out = []
    for x in spec['findings']:
        cur['id'] = x['id']
        n0 = len(log)
        statement = ' '.join(ENV.from_string(x['statement']).render(**ctx).split())
        caveats = [' '.join(ENV.from_string(c).render(**ctx).split()) for c in x.get('caveats') or []]
        for ds in x['datasets']:
            dset, _, st = ds.partition('/')
            assert dset in ALL_DS and (not st or st in STATS), f"{x['id']}: unknown dataset or series {ds}"
        for s_ in x['sources']:
            src = REPO / s_.split('#')[0]
            assert src.exists() or src in planned, f"{x['id']}: source {s_} does not exist"
        numbers = [dict(key=c['key'], dataset=c['dataset'] or None, column=c['column'] or None,
                        source=c['source'] or None, text=c['text']) for c in log[n0:]]
        out.append(dict(id=x['id'], topic=x['topic'], title=x['title'], statement=statement, numbers=numbers,
                        datasets=x['datasets'], sources=x['sources'], caveats=caveats))
    seen, claims = set(), []
    for c in log:
        k = (c['finding'], c['dataset'], c['column'], c['source'], c['key'], c['spec'])
        if k not in seen:
            seen.add(k)
            claims.append(c)
    topics = [dict(id=t['id'], title=t['title'], lead=' '.join(t['lead'].split())) for t in spec['topics']]
    md = ENV.get_template('FINDINGS.md.j2').render(VERSION=RELEASE, DATE=RELEASE_DATE, topics=topics, findings=out,
                                                    claims=claims)
    js = dict(project='NTL4Bolivia', version=RELEASE, date=RELEASE_DATE, license='CC BY 4.0',
              note='statement and caveats are Markdown; every number is re-derived by pipelines/docs/verify_claims.py',
              topics=topics, findings=out, claims=claims)
    return {REPO / 'FINDINGS.md': md, FINDINGS_JSON: json.dumps(js, indent=1, ensure_ascii=False) + '\n'}


def render_shared():
    from registry import SHARED
    text = ENV.get_template('SHARED_README.md.j2').render(VERSION=VERSION, RELEASE=RELEASE, MDS=MDS, rows_=rows())
    return {SHARED / 'README.md': text}


def main(check=False):
    changed = []
    targets = {}
    for d in ALL_DS.values():
        for rel, text in render_dataset(d).items():
            targets[d.folder / rel] = text
    targets.update(render_shared())
    targets.update(render_findings(planned=set(targets)))
    for p, text in targets.items():
        if not p.exists() or p.read_text(encoding='utf-8') != text:
            changed.append(str(p.relative_to(REPO)))
            if not check:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding='utf-8')
    if check:
        print('render: up to date' if not changed else f'render: {len(changed)} file(s) would change: {changed[:8]}')
        return 1 if changed else 0
    print(f'render: {len(changed)} file(s) written')
    return 0


if __name__ == '__main__':
    sys.exit(main(check='--check' in sys.argv))
