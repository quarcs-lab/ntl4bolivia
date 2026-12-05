"""The notebooks of the eight evaluated series give NTL4Bolivia 1.0's numbers.

    uv run python notebooks/check_v1.py freeze     hash 1.0's summaries and flags (from the v1.0 tag) into v1_notebooks.sha256
    uv run python notebooks/check_v1.py check      compare the 2.0 notebooks' outputs with the hashes (no git needed)

1.0 had one validation and one anomaly notebook per dataset; 2.0 has them per (dataset, statistic), and the
eight pairs are the 1.0 datasets (evaluation/amendments/2026-12-05.yaml). For each pair the check compares:
  - each section of 1.0's validation/notebook_summary.json ('validation', 'anomalies') with the 2.0 summary's
    statistics/<statistic>/<section>, as canonical JSON (keys sorted): every number the text quotes;
  - 1.0's validation/anomalies.csv with the 2.0 file's rows of the statistic, as text, the 1.0 column
    `measure` (the panel column) and the 2.0 column `statistic` (the statistic) left out.
Exits 1 on any difference.
"""
import csv
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / 'evaluation')]
from registry import DS, REPO  # noqa: E402
import lock  # noqa: E402  (evaluation/lock.py)

LOCK = HERE / 'v1_notebooks.sha256'
SECTIONS = ('validation', 'anomalies')


def h(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def canon(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':'))


def rows(text, drop):
    r = list(csv.reader(io.StringIO(text)))
    k = r[0].index(drop)
    return '\n'.join(','.join(x[:k] + x[k + 1:]) for x in r) + '\n'


def v1_parts():
    out = {}
    for v1, m in lock.relabel().items():
        show = lambda rel: subprocess.run(['git', 'show', f'v1.0:datasets/{v1}/{rel}'], cwd=REPO, check=True,
                                          capture_output=True, text=True).stdout
        J = json.loads(show('validation/notebook_summary.json'))
        for sec in SECTIONS:
            out[f"{m['dataset']}/{m['statistic']}/{sec}"] = h(canon(J[sec]))
        out[f"{m['dataset']}/{m['statistic']}/anomalies.csv"] = h(rows(show('validation/anomalies.csv'), 'measure'))
    return out


def v2_parts():
    out = {}
    for v1, m in lock.relabel().items():
        d = DS[m['dataset']]
        J = json.loads((d.folder / 'validation' / 'notebook_summary.json').read_text(encoding='utf-8'))
        for sec in SECTIONS:
            part = J.get('statistics', {}).get(m['statistic'], {}).get(sec)
            out[f"{d.id}/{m['statistic']}/{sec}"] = h(canon(part)) if part is not None else 'missing'
        text = (d.folder / 'validation' / 'anomalies.csv').read_text(encoding='utf-8')
        r = list(csv.reader(io.StringIO(text)))
        k = r[0].index('statistic')
        own = [r[0]] + [x for x in r[1:] if x[k] == m['statistic']]
        buf = io.StringIO()
        csv.writer(buf, lineterminator='\n').writerows(own)
        out[f"{d.id}/{m['statistic']}/anomalies.csv"] = h(rows(buf.getvalue(), 'statistic'))
    return out


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd == 'freeze':
        P = v1_parts()
        LOCK.write_text(''.join(f'{v}  {k}\n' for k, v in P.items()))
        print(f'froze {len(P)} parts of the 1.0 notebooks into {LOCK.relative_to(REPO)}')
        return 0
    want = dict(reversed(line.split('  ', 1)) for line in LOCK.read_text().splitlines())
    got = v2_parts()
    bad = [k for k in want if got.get(k) != want[k]]
    for k in want:
        print(('same  ' if k not in bad else 'DIFF  ') + k)
    print(f'{len(want) - len(bad)} of {len(want)} parts equal 1.0' + ('' if not bad else f'; {len(bad)} differ'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
