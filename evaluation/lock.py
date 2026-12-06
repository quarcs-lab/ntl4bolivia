"""The freeze of the common evaluation, read in one place (evaluation/run.py, site/scripts/build_data.py).

criteria.lock: one line per frozen file, `<sha256>  <path from the repository root>[  prefix=<bytes>]`. With
`prefix`, the hash is of the file's first <bytes> bytes: CRITERIA.md as it was frozen on 2026-12-04, before the
amendments appended to it. A line starting with # is a comment.

amendments/<date>.yaml: the amendments in force. Amendment 1 (NTL4Bolivia 2.0) relabels the eight frozen labels
of criteria.yaml as statistics of the four 2.0 datasets; criteria.yaml keeps the frozen labels and their order.
Amendment 2 (NTL4Bolivia 2.1, amendments/2026-12-06-monthly.yaml) is the monthly dataset's seam check
(evaluation/monthly.py); it leaves the annual evaluation unchanged.
"""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
LOCK = HERE / 'criteria.lock'
AMENDMENT = HERE / 'amendments' / '2026-12-05.yaml'
MONTHLY = HERE / 'amendments' / '2026-12-06-monthly.yaml'


def entries(lock=LOCK):
    """[(sha256, path, prefix bytes or None)]"""
    out = []
    for line in Path(lock).read_text().splitlines():
        if line.strip() and not line.startswith('#'):
            h, f, *opt = line.split()
            out.append((h, f, int(opt[0].removeprefix('prefix=')) if opt else None))
    return out


def digest(path, prefix=None):
    b = (REPO / path).read_bytes()
    return hashlib.sha256(b if prefix is None else b[:prefix]).hexdigest()


def problems(lock=LOCK):
    """The frozen files that differ from the lock (empty: all match)."""
    return [f + (f' (its first {n} bytes)' if n else '') for h, f, n in entries(lock) if digest(f, n) != h]


def check(lock=LOCK):
    bad = problems(lock)
    if bad:
        raise SystemExit('differs from evaluation/criteria.lock: ' + '; '.join(bad)
                         + ' (the criteria are frozen: amend CRITERIA.md instead)')


def relabel():
    """{frozen label: {'dataset', 'statistic', 'column', 'family', 'label'}}, in criteria.yaml's order."""
    import yaml
    A = yaml.safe_load(AMENDMENT.read_text())
    return {k: dict(v, label=A['label_format'].format(**v)) for k, v in A['relabel'].items()}
