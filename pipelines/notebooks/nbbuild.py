"""Plumbing shared by build_validation.py and build_anomaly.py.

A builder lays out the notebook's cells: code cells, and markdown cells that are placeholders keyed by
name. The notebook is executed in its own folder (datasets/<id>/notebooks/); its last code cell writes the
numbers the text quotes to datasets/<id>/validation/notebook_summary.json. The builder then reads that
file, renders each placeholder from it (so no number in the text is typed by hand), writes the .ipynb and
exports the HTML with nbconvert.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import nbformat as nbf

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent
sys.path[:0] = [str(PIPE), str(HERE)]
from registry import DS, EVALUATED, REPO  # noqa: E402

MINUS = '−'


# ------------------------------------------------------------------------------------------ cells
class Book:
    def __init__(self):
        self.cells = []

    def md(self, key):
        c = nbf.v4.new_markdown_cell(f'*(text pending: {key})*')
        c.metadata['narrative'] = key
        self.cells.append(c)

    def code(self, src, **fmt):
        src = src.strip('\n')
        for k, v in fmt.items():
            src = src.replace('{{' + k + '}}', str(v))
        self.cells.append(nbf.v4.new_code_cell(src))

    def notebook(self):
        nb = nbf.v4.new_notebook()
        nb.cells = self.cells
        for k, c in enumerate(nb.cells):   # numbered, not nbformat's random ids: the same bytes on every build
            c.id = f'cell-{k:03d}'
        nb.metadata = {'kernelspec': {'name': 'python3', 'display_name': 'Python 3 (ipykernel)', 'language': 'python'},
                       'language_info': {'name': 'python'}}
        return nb


def execute(nb, cwd: Path, timeout=900):
    from nbclient import NotebookClient
    NotebookClient(nb, timeout=timeout, kernel_name='python3', record_timing=False,
                   resources={'metadata': {'path': str(cwd)}}).execute()
    from nbconvert.preprocessors import CoalesceStreamsPreprocessor
    for c in nb.cells:                     # keep the files free of run-specific metadata
        c.metadata.pop('execution', None)
    # printed output reaches the client in chunks that depend on timing; one output per stream and cell
    CoalesceStreamsPreprocessor().preprocess(nb, {})


def fill(nb, texts: dict):
    missing = [c.metadata['narrative'] for c in nb.cells if 'narrative' in c.metadata and c.metadata['narrative'] not in texts]
    if missing:
        raise KeyError(f'no text for {missing}')
    for c in nb.cells:
        k = c.metadata.pop('narrative', None)
        if k is not None:
            c.source = texts[k].strip('\n')


def export_html(nb, path: Path):
    from nbconvert import HTMLExporter
    body, _ = HTMLExporter().from_notebook_node(nb)
    path.write_text(body, encoding='utf-8')


def assert_clean(*paths):
    """No absolute path of this machine, no home folder and no e-mail address in any output."""
    bad = [str(REPO), str(Path.home()), '/Users/', '/home/']
    mail = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b')
    for p in paths:
        t = Path(p).read_text(encoding='utf-8', errors='replace')
        hits = [b for b in bad if b in t]
        if hits:
            raise RuntimeError(f'{Path(p).name}: absolute path in the output ({hits[0][:12]}...)')
        m = mail.findall(t)
        if m:
            raise RuntimeError(f'{Path(p).name}: something that looks like an e-mail address: {m[0]}')


def summary(d) -> dict:
    return json.loads((d.folder / 'validation' / 'notebook_summary.json').read_text(encoding='utf-8'))


# ------------------------------------------------------------------------------------------ formatting
def num(x, nd=2, signed=False):
    """A number for prose: fixed decimals, a true minus sign, optional explicit plus."""
    if x is None:
        return 'n/a'
    s = f'{x:+.{nd}f}' if signed else f'{x:.{nd}f}'
    if s.lstrip('+-') == f'{0:.{nd}f}':
        s = s.lstrip('+-') if not signed else ('+' + s.lstrip('+-') if not s.startswith('-') else s)
    return s.replace('-', MINUS)


def pct(x, nd=0):
    return 'n/a' if x is None else f'{100 * x:.{nd}f} %'.replace('-', MINUS)


def pval(p):
    if p is None:
        return 'n/a'
    if p < 0.001:
        return '< 0.001'
    return f'{p:.3f}' if p < 0.1 else f'{p:.2f}'


def rng(vals, nd=2, signed=False, sep=' to '):
    v = [x for x in vals if x is not None]
    if not v:
        return 'n/a'
    lo, hi = min(v), max(v)
    if num(lo, nd, signed) == num(hi, nd, signed):
        return num(lo, nd, signed)
    return f'{num(lo, nd, signed)}{sep}{num(hi, nd, signed)}'


def ci(lo, hi, nd=2):
    return f'[{num(lo, nd)}, {num(hi, nd)}]'


def ival(x):
    return f'{int(x):,}'


def plural(n, one, many=None):
    return one if n == 1 else (many or one + 's')


def link(path_from_repo: str, text=None):
    """A link from a notebook (datasets/<id>/notebooks/) to a file of the repository. A dataset's file is linked as
    ../../<id>/<file>, which resolves both in the repository and on the website (which serves datasets/<id>/ at
    data/<id>/); any other file by its repository path (the website serves evaluation/ at its root for these links)."""
    if path_from_repo.startswith('datasets/'):
        return f'[{text or "`" + path_from_repo + "`"}](../../{path_from_repo[len("datasets/"):]})'
    return f'[{text or "`" + path_from_repo + "`"}](../../../{path_from_repo})'


# ------------------------------------------------------------------------------------------ driver
def main(build, render, name, outputs, extra=(), per_statistic=True):
    """build(dataset, statistic) -> Book; render(dataset, statistic, summary) -> {key: markdown}; outputs: the
    notebook's stem (with per_statistic, one notebook per evaluated statistic: <outputs>_<statistic>.ipynb;
    without, one per dataset and statistic None); extra: other files the notebook writes (relative to
    datasets/<id>/), checked like the notebook."""
    ap = argparse.ArgumentParser(description=f'Build, execute and export the {name} notebook(s).')
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--dataset', choices=sorted(DS))
    g.add_argument('--all', action='store_true')
    if per_statistic:
        ap.add_argument('--statistic', choices=EVALUATED, help='one statistic (default: both)')
    a = ap.parse_args()
    ids = sorted(DS, key=lambda k: DS[k].order) if a.all else [a.dataset]
    stats = ([a.statistic] if a.statistic else list(EVALUATED)) if per_statistic else [None]
    for i in ids:
        d = DS[i]
        out = d.folder / 'notebooks'
        out.mkdir(parents=True, exist_ok=True)
        for st in stats:
            t0 = time.time()
            nb = build(d, st).notebook()
            execute(nb, out)
            t1 = time.time()
            fill(nb, render(d, st, summary(d)))
            stem = f'{outputs}_{st}' if st else outputs
            ipynb, html = out / f'{stem}.ipynb', out / f'{stem}.html'
            nbf.write(nb, str(ipynb))
            export_html(nb, html)
            assert_clean(ipynb, html, d.folder / 'validation' / 'notebook_summary.json', *[d.folder / e for e in extra])
            print(f'{i}: {stem}.ipynb executed in {t1 - t0:.0f} s; text and HTML in {time.time() - t1:.0f} s '
                  f'-> {ipynb.relative_to(REPO)}', flush=True)
