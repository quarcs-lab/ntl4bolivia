"""Every number NTL4Bolivia 1.0's documents stated is reproduced by the 2.0 files and facts engine.

    uv run python docs/check_v1_claims.py freeze    collect 1.0's claims (from the v1.0 tag) into v1_claims.json
    uv run python docs/check_v1_claims.py check     recompute each with facts.py on the 2.0 files (no git needed)

1.0's claims are those of datasets/<1.0 id>/validation/claims.json and of the main findings
(pipelines/docs/results/findings.json). Each 1.0 dataset is a statistic of a 2.0 dataset
(evaluation/amendments/2026-12-05.yaml): a computed claim is recomputed with the same key on that dataset and the
statistic's column; a quoted claim is read at the same path of the same results file, renamed where 2.0 renamed it
(evaluation/results/<1.0 id>.json -> evaluation/results/<dataset>/<statistic>.json; results keyed by a 1.0 id ->
keyed by the 2.0 dataset, and by its family for the rasters' check, where 1.0's maximum difference is now the
headline's own entry among the family's statistics; 1.0's check of the local twin against Earth Engine,
pipelines/originals/results/check_local.json -> check_ee.json, which assemble.py writes). The formatted text must
equal 1.0's. Exits 1 on any difference.
Output: pipelines/docs/results/check_v1_claims.json
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1] / 'evaluation')]
from facts import NO_COLUMN, REPO, Facts  # noqa: E402
from fmt import fmtv  # noqa: E402
from registry import DS  # noqa: E402
import lock  # noqa: E402

FROZEN = HERE / 'v1_claims.json'
OUT = HERE / 'results' / 'check_v1_claims.json'
MAP = lock.relabel()


def show(rel):
    return subprocess.run(['git', 'show', f'v1.0:{rel}'], cwd=REPO, check=True, capture_output=True, text=True).stdout


def freeze():
    seen, out = set(), []

    def add(c, v1, where):
        k = (v1, c['kind'], c['source'], c['key'], c['spec'], c['text'])
        if k not in seen:
            seen.add(k)
            out.append(dict(v1=v1, where=where, kind=c['kind'], key=c['key'], spec=c['spec'], text=c['text'],
                            source=c['source']))
    for v1 in MAP:
        for c in json.loads(show(f'datasets/{v1}/validation/claims.json'))['claims']:
            add(c, v1, 'documents')
    for c in json.loads(show('pipelines/docs/results/findings.json'))['claims']:
        add(c, c['dataset'] or '', 'findings')
    FROZEN.write_text(json.dumps({'note': "NTL4Bolivia 1.0's claims (v1.0 tag), for check_v1_claims.py",
                                  'claims': out}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'froze {len(out)} claims of 1.0 into {FROZEN.relative_to(REPO)}')


def source_path(c):
    """The 2.0 results file and JSON path of a quoted 1.0 claim."""
    src, path = c['source'], c['key']
    if src == 'pipelines/originals/results/check_local.json':
        # 1.0's check of the local twin against Earth Engine is 2.0's check of the engine (assemble.py)
        return 'pipelines/originals/results/check_ee.json', path
    for v1, m in MAP.items():
        if src == f'evaluation/results/{v1}.json':
            return f"evaluation/results/{m['dataset']}/{m['statistic']}.json", path
    for v1, m in MAP.items():
        if not path.startswith(f'results/{v1}/'):
            continue
        if src == 'pipelines/reharmonize/results/rasters.json':
            # 2.0 checks every statistic of the family's image; 1.0's number was its headline's
            field = path.split('/')[-1]
            if field == 'max_rel_diff_vs_panel':
                return src, f"results/{m['dataset']}/{m['family']}/by_statistic/{m['column']}"
            return src, f"results/{m['dataset']}/{m['family']}/{field}"
        if src == 'pipelines/stata/results/check_panel_dta.json':
            return src, path.replace(f'results/{v1}/', f"results/{m['dataset']}/", 1)
    return src, path


def read(src, path):
    v = json.loads((REPO / src).read_text())
    if path.startswith('max of '):
        p, field = path[len('max of '):].rsplit('/*/', 1)
        for x in p.split('/'):
            v = v[x]
        return max(x[field] for x in v.values())
    for x in path.split('/'):
        v = v[int(x)] if isinstance(v, list) else v[x]
    return v


def check():
    C = json.loads(FROZEN.read_text(encoding='utf-8'))['claims']
    F = {i: Facts(d) for i, d in DS.items()}
    res, bad = [], []
    for c in C:
        try:
            if c['kind'] == 'computed':
                m = MAP[c['v1']]
                name = c['key'].split(':')[0]
                v = F[m['dataset']].compute(c['key'], None if name in NO_COLUMN else m['column'])
                where = f"{m['dataset']} {m['column']}"
            else:
                src, path = source_path(c)
                v = read(src, path)
                where = f'{src} {path}'
            text = fmtv(v, c['spec'])
        except Exception as e:             # noqa: BLE001 - reported
            text, where = f'error: {e!r}', ''
        ok = text == c['text']
        res.append(dict(c, now=text, at=where, ok=ok))
        if not ok:
            bad.append(res[-1])
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({'claims': len(C), 'same': len(C) - len(bad), 'differ': bad}, indent=1,
                              ensure_ascii=False) + '\n', encoding='utf-8')
    for b in bad[:30]:
        print(f"DIFF {b['v1'] or '-'} {b['kind']} {b['key']!r} [{b['source']}] 1.0 {b['text']!r} now {b['now']!r}")
    print(f'{len(C) - len(bad)} of {len(C)} claims of 1.0 reproduced' + ('' if not bad else f'; {len(bad)} differ'))
    return 1 if bad else 0


if __name__ == '__main__':
    if (sys.argv[1:] or ['check'])[0] == 'freeze':
        freeze()
    else:
        sys.exit(check())
