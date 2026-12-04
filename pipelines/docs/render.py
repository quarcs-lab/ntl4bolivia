"""Render the documents of the eight datasets from pipelines/docs/templates/.

    uv run python docs/render.py            write datasets/<id>/{README,DATA_GUIDE,...}.md, CLAIMS.md,
                                            validation/claims.json, CITATION.cff, references.bib, LICENSE.md;
                                            and the main findings: FINDINGS.md (repository root) and
                                            docs/results/findings.json, from docs/findings.yaml
    uv run python docs/render.py --check    fail if any rendered file differs from the one on disk

Every number in a document comes from facts.py (`f`, `q`, `ev` in the templates); each one used is a
claim, listed in CLAIMS.md and in validation/claims.json for verify_claims.py.
"""
import json
import sys
from pathlib import Path

import jinja2

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from facts import REPO, Facts  # noqa: E402
from registry import DS, SERIES, VERSION  # noqa: E402
from variables import entries, rows, value_label  # noqa: E402

DOCS = ['README', 'DATA_GUIDE', 'METHODS', 'QUALITY', 'DECISIONS', 'CHANGELOG', 'REPLICATION', 'PRIMER',
        'EXERCISES', 'AUDIT']
EXTRA = {'CITATION.cff': 'CITATION.cff.j2', 'LICENSE.md': 'LICENSE.md.j2'}
BIB = HERE / 'references.bib'           # shipped verbatim in every dataset
RELEASE_DATE = '2026-12-04'

ENV = jinja2.Environment(loader=jinja2.FileSystemLoader(HERE / 'templates'), undefined=jinja2.StrictUndefined,
                         trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)


def context(d, F):
    s = d.series
    other = [x for x in DS.values() if x.id != d.id]
    rec = json.loads((REPO / 'evaluation' / 'results' / 'recommendation.json').read_text())
    return dict(d=d, s=s, rh=d.kind == 'reharmonized', pw=d.weight == 'pw', viirs=s.key == 'viirs-like',
                dmsp=s.key == 'dmsp-like', f=F.f, q=F.q, qmax=F.qmax, ev=F.ev, raw=F.raw, rawq=F.rawq, VERSION=VERSION,
                DATE=RELEASE_DATE, DS=DS, SERIES=SERIES, other=other, rec=rec,
                twin=DS[f"{s.key}-{'reharmonized' if d.kind == 'original' else 'original'}-{d.weight}"],
                sibling=DS[f"{s.key}-{d.kind}-{'pw' if d.weight == 'mean' else 'mean'}"],
                counterpart=DS[f"{'dmsp-like' if s.key == 'viirs-like' else 'viirs-like'}-{d.kind}-{d.weight}"],
                panel_vars=entries(d, 'panel'), dict_rows=rows(d), value_label=value_label,
                a1=s.era1[0] + (1 if 1992 in s.partial_years else 0),
                b2=s.era2[0] + (1 if s.era2[0] in s.partial_years else 0))


def render_dataset(d):
    F = Facts(d)
    ctx = context(d, F)
    out = {}
    for name in DOCS:
        F.doc = f'{name}.md'
        out[f'{name}.md'] = ENV.get_template(f'{name}.md.j2').render(**ctx)
    for fname, tpl in EXTRA.items():
        F.doc = fname
        out[fname] = ENV.get_template(tpl).render(**ctx)
    out['references.bib'] = BIB.read_text(encoding='utf-8')
    claims = F.claims()
    F.doc = 'CLAIMS.md'
    out['CLAIMS.md'] = ENV.get_template('CLAIMS.md.j2').render(claims=claims, **ctx)
    out['validation/claims.json'] = json.dumps(dict(dataset=d.id, version=VERSION, claims=claims), indent=1,
                                               ensure_ascii=False) + '\n'
    return out


ALIAS = dict(VO='viirs-like-original-mean', VP='viirs-like-original-pw', VRM='viirs-like-reharmonized-mean',
             VRP='viirs-like-reharmonized-pw', DO='dmsp-like-original-mean', DP='dmsp-like-original-pw',
             DRM='dmsp-like-reharmonized-mean', DRP='dmsp-like-reharmonized-pw')
FINDINGS_JSON = HERE / 'results' / 'findings.json'


def render_findings():
    """FINDINGS.md and findings.json: each finding's statement and caveats rendered with the facts of the datasets it
    names; every number is a claim with its dataset, re-derived by verify_claims.py findings."""
    import yaml
    spec = yaml.safe_load((HERE / 'findings.yaml').read_text(encoding='utf-8'))
    F = {i: Facts(d) for i, d in DS.items()}
    log, cur = [], {}

    def add(c, dataset):
        log.append(dict(finding=cur['id'], dataset=dataset, **{k: c[k] for k in ('key', 'kind', 'spec', 'text', 'source')}))
        return c['text']

    def f(ds, key, spec=''):
        F[ds].doc = 'FINDINGS.md'
        F[ds].f(key, spec)
        return add(F[ds].log[-1], ds)

    def ev(ds, path, spec=''):
        F[ds].doc = 'FINDINGS.md'
        F[ds].ev(path, spec)
        return add(F[ds].log[-1], '')

    def q(file, path, spec=''):
        F['viirs-like-original-mean'].q(file, path, spec)
        return add(F['viirs-like-original-mean'].log[-1], '')

    ctx = dict(f=f, ev=ev, q=q, **ALIAS)
    out = []
    for x in spec['findings']:
        cur['id'] = x['id']
        n0 = len(log)
        statement = ' '.join(ENV.from_string(x['statement']).render(**ctx).split())
        caveats = [' '.join(ENV.from_string(c).render(**ctx).split()) for c in x.get('caveats') or []]
        for ds in x['datasets']:
            assert ds in DS, f"{x['id']}: unknown dataset {ds}"
        for s_ in x['sources']:
            assert (REPO / s_.split('#')[0]).exists(), f"{x['id']}: source {s_} does not exist"
        numbers = [dict(key=c['key'], dataset=c['dataset'] or None, source=c['source'] or None, text=c['text'])
                   for c in log[n0:]]
        out.append(dict(id=x['id'], topic=x['topic'], title=x['title'], statement=statement, numbers=numbers,
                        datasets=x['datasets'], sources=x['sources'], caveats=caveats))
    seen, claims = set(), []
    for c in log:
        k = (c['finding'], c['dataset'], c['source'], c['key'], c['spec'])
        if k not in seen:
            seen.add(k)
            claims.append(c)
    topics = [dict(id=t['id'], title=t['title'], lead=' '.join(t['lead'].split())) for t in spec['topics']]
    md = ENV.get_template('FINDINGS.md.j2').render(VERSION=VERSION, DATE=RELEASE_DATE, topics=topics, findings=out,
                                                    claims=claims)
    js = dict(project='NTL4Bolivia', version=VERSION, date=RELEASE_DATE, license='CC BY 4.0',
              note='statement and caveats are Markdown; every number is re-derived by pipelines/docs/verify_claims.py',
              topics=topics, findings=out, claims=claims)
    return {REPO / 'FINDINGS.md': md, FINDINGS_JSON: json.dumps(js, indent=1, ensure_ascii=False) + '\n'}


def render_shared():
    from registry import SHARED
    text = ENV.get_template('SHARED_README.md.j2').render(VERSION=VERSION, rows_=rows())
    return {SHARED / 'README.md': text}


def main(check=False):
    changed = []
    targets = {}
    for d in DS.values():
        for rel, text in render_dataset(d).items():
            targets[d.folder / rel] = text
    targets.update(render_shared())
    targets.update(render_findings())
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
