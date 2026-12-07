"""The 2.1 columns in 2.2: every column of the six datasets' data files in NTL4Bolivia 2.1 must reappear in 2.2 with
the same text.

2.2 adds the inequality statistics as new columns of `data/panel.csv` and `data/aggregates.csv` (DECISIONS D39); it
changes no column that 2.1 published. `freeze` hashes the text of each 2.1 column (its cells as written, in row
order) from the release tag (`git show v2.1:<file>`) into v21_columns.sha256; `check` hashes the same column of the
working tree and compares, and fails if a 2.1 column is missing or its text differs. The check needs no 2.1 files,
so it also runs in the replication kit (as regression/v1_columns.py does for 1.0).

Usage:  uv run python regression/v21_columns.py freeze [<tag>]      (default v2.1)
        uv run python regression/v21_columns.py check
"""
import csv
import hashlib
import io
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from registry import ALL_DS, REPO  # noqa: E402

LOCK = HERE / 'v21_columns.sha256'
FILES = ('data/panel.csv', 'data/aggregates.csv')
csv.field_size_limit(1 << 30)


def columns(text):
    """{column: [cells as written]} of a CSV text, in the file's column order."""
    r = csv.reader(io.StringIO(text, newline=''))
    head = next(r)
    cols = {c: [] for c in head}
    for row in r:
        for c, v in zip(head, row):
            cols[c].append(v)
    return cols


def digest(vals):
    return hashlib.sha256('\n'.join(vals).encode('utf-8')).hexdigest()


def freeze(tag='v2.1'):
    lines = []
    for d in ALL_DS.values():
        for f in FILES:
            rel = f'datasets/{d.id}/{f}'
            text = subprocess.run(['git', 'show', f'{tag}:{rel}'], cwd=REPO, capture_output=True, check=True).stdout
            for c, vals in columns(text.decode('utf-8')).items():
                lines.append(f'{digest(vals)}  {len(vals)}  {rel}:{c}')
    LOCK.write_text(f'# the columns of NTL4Bolivia {tag[1:]}: sha256 of the cells, cells, file:column\n' + '\n'.join(lines) + '\n')
    print(f'{len(lines)} columns of {tag[1:]} frozen in {LOCK.relative_to(REPO)}')


def check():
    want = {}
    for line in LOCK.read_text().splitlines():
        if line.startswith('#'):
            continue
        h, cnt, fc = line.split()
        rel, c = fc.rsplit(':', 1)
        want.setdefault(rel, []).append((c, h, int(cnt)))
    bad, n = [], 0
    for rel, cols in want.items():
        have = columns((REPO / rel).read_text(encoding='utf-8'))
        for c, h, cnt in cols:
            n += 1
            if c not in have:
                bad.append(f'{rel}:{c}: missing')
            elif digest(have[c]) != h:
                bad.append(f'{rel}:{c}: the text differs ({len(have[c])} cells; 2.1 had {cnt})')
    print(f'{n} columns of 2.1 checked, {len(bad)} differ')
    for b in bad[:40]:
        print('  ', b)
    return not bad


if __name__ == '__main__':
    if sys.argv[1] == 'freeze':
        freeze(*sys.argv[2:3])
    else:
        sys.exit(0 if check() else 1)
