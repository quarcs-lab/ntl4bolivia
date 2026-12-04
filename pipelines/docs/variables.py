"""The variable dictionary (variables.yaml), rendered for each dataset and for datasets/_shared.

    uv run python docs/variables.py            write datasets/<id>/data/variables.csv and datasets/_shared/variables.csv
    uv run python docs/variables.py --check    fail if a shipped column has no entry, or a file would change

Other builders import it: `entries(d, 'panel')` gives the panel's variables in the file's column order, with
the placeholders filled; `stata_labels(d)` gives the Stata commands that label the .dta.
"""
import csv
import io
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from registry import DS, SERIES, SHARED  # noqa: E402

Y = yaml.safe_load((HERE / 'variables.yaml').read_text())
RH = HERE.parent / 'reharmonize' / 'results'
FILES = {'panel': 'data/panel.csv', 'links': 'data/links.csv', 'placebo': 'validation/placebo_tasks.csv',
         'anomalies': 'validation/anomalies.csv'}
SHARED_FILES = {'units': 'units.csv', 'auxiliaries': '{series}_auxiliaries.csv'}
COLUMNS = ['file', 'position', 'variable', 'type', 'format', 'label', 'value_label', 'units', 'definition']


def context(series):
    s = SERIES[series]
    vl = json.loads((RH / 'viirs_like.json').read_text())['results']
    return dict(S=s.label, sid=s.key, U=s.unit, px=s.pixel, src=s.source,
                e1=f'{s.era1[0]}-{s.era1[1]}', e2=f'{s.era2[0]}-{s.era2[1]}',
                e1n=s.era_names[0], e2n=s.era_names[1], seam=f'{s.seam[0]} to {s.seam[1]}',
                c0=f"{vl['c0']:.6f}", F=f"{vl['floor']:g}",
                partial=' and '.join(map(str, s.partial_years)) or 'none')


def applies(v, series, kind=None, weight=None):
    a = v.get('applies', {})
    return ((series in a.get('series', [series])) and (kind is None or kind in a.get('kind', [kind]))
            and (weight is None or weight in a.get('weight', [weight])))


def fill(v, ctx):
    out = dict(v)
    for k in ('label', 'definition', 'units'):
        if out.get(k):
            out[k] = ' '.join(str(out[k]).format(**ctx).split())
    if len(out['label']) > 80:
        raise SystemExit(f"label of {v['name']} is {len(out['label'])} characters (Stata allows 80): {out['label']}")
    return out


def header(path):
    with open(path, newline='', encoding='utf-8') as f:
        return next(csv.reader(f))


def _entries(cols, file, series, kind, weight, where):
    by = {v['name']: v for v in Y['variables'] if file in v['files'] and applies(v, series, kind, weight)}
    missing = [c for c in cols if c not in by]
    if missing:
        raise SystemExit(f'{where}: no dictionary entry for {missing}')
    ctx = context(series)
    return [fill(by[c], ctx) for c in cols]


def entries(d, file):
    """The variables of one of a dataset's files, in the file's column order."""
    path = d.folder / FILES[file]
    return _entries(header(path), file, d.series.key, d.kind, d.weight, f'{d.id}/{FILES[file]}')


def dta_entries(d):
    """The .dta's variables: mun_id first, then the panel's columns."""
    ctx = context(d.series.key)
    mun = fill(next(v for v in Y['variables'] if v['name'] == 'mun_id'), ctx)
    return [mun] + entries(d, 'panel')


def value_label(v, series):
    name = v.get('value_label')
    if not name:
        return None, None
    vl = Y['value_labels'][name]
    if series in vl:
        vl = vl[series]
    return name, {int(k): str(t) for k, t in vl.items()}


def rows(d=None, series=None):
    out = []
    if d is not None:
        for file, rel in FILES.items():
            if (d.folder / rel).exists():
                for i, v in enumerate(entries(d, file), 1):
                    out.append(_row(rel, i, v, d.series.key))
    else:
        for file, rel in SHARED_FILES.items():
            for s in ([None] if '{series}' not in rel else list(SERIES)):
                r = rel.format(series=s)
                cols = header(SHARED / r)
                for i, v in enumerate(_entries(cols, file, s or 'viirs-like', None, None, r), 1):
                    out.append(_row(r, i, v, s or 'viirs-like'))
    return out


def _row(rel, i, v, series):
    name, vl = value_label(v, series)
    return dict(file=rel, position=i, variable=v['name'], type=v.get('type', ''), format=v.get('format', ''),
                label=v['label'], value_label='; '.join(f'{k} = {t}' for k, t in vl.items()) if vl else '',
                units=v.get('units', ''), definition=v['definition'])


def to_csv(rs):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator='\n')
    w.writeheader()
    w.writerows(rs)
    return buf.getvalue()


def stata_text(s):
    """Text safe inside Stata compound quotes and notes: no macro quotes or dollar signs."""
    return s.replace('`', '').replace('$', 'USD ').replace('"', "'")


def stata_labels(d):
    """Stata commands: variable labels, display formats, value labels and notes (one note per variable)."""
    out = []
    defined = set()
    for v in dta_entries(d):
        n = v['name']
        out.append(f'label variable {n} `"{stata_text(v["label"])}"\'')
        if v.get('format'):
            out.append(f'format {n} {v["format"]}')
        name, vl = value_label(v, d.series.key)
        if vl:
            if name not in defined:
                out.append(f'label define {name} ' + ' '.join(f'{k} `"{stata_text(t)}"\'' for k, t in vl.items()) + ', replace')
                defined.add(name)
            out.append(f'label values {n} {name}')
        out.append(f'notes {n}: {stata_text(v["definition"])}')
    return '\n'.join(out) + '\n'


def main(check=False):
    targets = {d.folder / 'data' / 'variables.csv': rows(d) for d in DS.values()}
    targets[SHARED / 'variables.csv'] = rows()
    changed = []
    for path, rs in targets.items():
        text = to_csv(rs)
        if not path.exists() or path.read_text(encoding='utf-8') != text:
            changed.append(path)
            if not check:
                path.write_text(text, encoding='utf-8')
    for d in DS.values():                      # the Stata commands build (labels <= 80 characters)
        stata_labels(d)
    rel = [str(p.relative_to(HERE.parents[1])) for p in changed]
    if check:
        print('variables: up to date' if not changed else f'variables: would change {rel}')
        return 1 if changed else 0
    print('variables: wrote', len(targets), 'dictionaries;', len(changed), 'changed')
    return 0


if __name__ == '__main__':
    sys.exit(main(check='--check' in sys.argv))
