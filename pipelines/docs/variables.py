"""The variable dictionary (variables.yaml and registry.STATS), rendered for each dataset (the four annual and the two
monthly) and for datasets/_shared.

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
from registry import ALL_DS, FAMILIES, FROM_EE, HEADLINE, MSERIES, SERIES, SHARED, STATS  # noqa: E402

ALL_SERIES = {**SERIES, **MSERIES}

Y = yaml.safe_load((HERE / 'variables.yaml').read_text())
RH = HERE.parent / 'reharmonize' / 'results'
FILES = {'panel': 'data/panel.csv', 'aggregates': 'data/aggregates.csv', 'links': 'data/links.csv',
         'placebo': 'validation/placebo_tasks.csv', 'anomalies': 'validation/anomalies.csv'}
SHARED_FILES = {'units': 'units.csv'}
STAT_FILES = ('panel', 'aggregates')
COLUMNS = ['file', 'position', 'variable', 'type', 'format', 'label', 'value_label', 'units', 'definition']
UNITS = {'bright': '{U}', 'sum': '{U} x pixel', 'pc': '{U} x pixel per person', 'count': 'pixels',
         'clusters': 'clusters', 'persons': 'persons', 'share': 'share (0-1)', 'ratio': ''}
FAMILY = {'mean': dict(fam='mean link', head='ntl_mean_rh', headdesc='plain mean over land', orig='ntl_mean'),
          'pw': dict(fam='PW link', head='ntl_pw_rh', headdesc='population-weighted mean', orig='ntl_pw')}


def context(series, w=None):
    s = ALL_SERIES[series]
    vl = json.loads((RH / ('viirs_like_monthly.json' if s.monthly else 'viirs_like.json')).read_text())['results']
    c0, F = f"{vl['c0']:.6f}", f"{vl['floor']:g}"
    sep = ' to ' if s.monthly else '-'
    ctx = dict(S=s.label, sid=s.key, U=s.unit, px=s.pixel, src=s.source,
               e1=f'{s.era1[0]}{sep}{s.era1[1]}', e2=f'{s.era2[0]}{sep}{s.era2[1]}',
               e1n=s.era_names[0], e2n=s.era_names[1], seam=f'{s.seam[0]} to {s.seam[1]}',
               c0=c0, F=F, partial=' and '.join(map(str, s.partial_years)) or 'none', q='', thr='',
               mimg=" (here each year's image is the mean of its monthly images)" if s.monthly else '',
               alld='every dataset of NTL4Bolivia, annual and monthly' if s.monthly else 'all four datasets')
    if w:
        ctx.update(FAMILY[w], w=w)
        if s.stats_key == 'viirs-like':
            ctx.update(e1rh='', e2rh=f'the VIIRS value with the January 2017 offset c0 = {c0} nW removed from 2017 '
                                     f'(max(V - c0, 0)) and every value below the floor F = {F} nW set to 0, the same '
                                     f'pixels in both families (the original dataset has neither correction)')
        else:
            ctx.update(e1rh=' (2009 repaired)', e2rh=f"the derived value, times the unit's `adj_2017_{w}` from 2017 "
                                                    f"(1 before)")
    return ctx


def threshold(series, k):
    s = ALL_SERIES[series]
    return f'above {s.lit[k]:g} {s.unit_short}'


def applies(v, series, kind=None):
    a = v.get('applies', {})
    return (series in a.get('series', [series])) and (kind is None or kind in a.get('kind', [kind]))


def fill(v, ctx):
    out = dict(v)
    for k in ('name', 'label', 'definition', 'units'):
        if out.get(k):
            out[k] = ' '.join(str(out[k]).format(**ctx).split())
    if len(out['label']) > 80:
        raise SystemExit(f"label of {out['name']} is {len(out['label'])} characters (Stata allows 80): {out['label']}")
    return out


def stat_entry(st, series, kind):
    """The dictionary entry of a statistic in a dataset of `series` and `kind` (its column: registry's col)."""
    y = Y['statistics'][st.id]
    rh = kind == 'reharmonized' and st.kind != 'size'
    monthly = ALL_SERIES[series].monthly
    ctx = context(series, st.family if rh else None)
    ctx.update(q=st.q, thr=threshold(series, st.threshold) if st.threshold else '')
    definition = y['definition']
    if st.kind == 'inequality' and not rh:
        definition += ' ' + Y['ineq_note_monthly' if monthly else 'ineq_note']
    elif not rh and st.kind != 'size':
        if monthly:                     # the local engine, every month (ntl_pw_tv: Earth Engine's only, as annual)
            definition += ' ' + (y['note_original'] if st.id == 'ntl_pw_tv' else Y['engine_note_monthly'])
        else:
            definition += ' ' + y.get('note_original', Y['ee_note'] if st.id in FROM_EE else Y['engine_note'])
    if rh and st.shape:
        definition += ' ' + Y['rh_note_shape_monthly' if monthly else 'rh_note_shape']
    elif rh:
        definition += ' ' + Y['rh_note_monthly' if monthly else 'rh_note'] + ' ' + \
            (Y['rh_headline_monthly' if monthly else 'rh_headline'] if st.id == HEADLINE[st.family] else Y['rh_other'])
    v = dict(name=st.id + ('_rh' if rh else ''), type='integer' if st.unit in ('count', 'clusters') else 'float',
             format=y.get('format', st.stata_format), units=UNITS[st.unit], definition=definition,
             label=y['label_rh'] if rh else y['label'])
    return fill(v, ctx)


def catalogue(file, series, kind):
    """{column: entry} of the columns that may appear in `file` of a dataset of `series` and `kind`."""
    by = {}
    for v in Y['variables']:
        if file not in v['files'] or not applies(v, series, kind):
            continue
        if v.get('family'):
            for w in FAMILIES:
                e = fill(v, context(series, w))
                by[e['name']] = e
        else:
            e = fill(v, context(series))
            by[e['name']] = e
    if file in STAT_FILES and kind:
        S = ALL_SERIES[series]
        mine = [st for st in STATS.values() if S.stats_key in st.series and (kind == 'original' or st.rh or st.shape)
                and S.freq_key in st.freqs]
        for st in mine:
            e = stat_entry(st, series, kind)
            by[e['name']] = e
        if file == 'aggregates':
            rh = '_rh' if kind == 'reharmonized' else ''
            ids = {st.id for st in mine}
            for c in [c for c in Y['decompositions'] if c.rsplit('_', 1)[0] in ids]:     # lib/inequality.decomp_cols
                y = Y['decompositions'][c]
                e = fill(dict(name=c + rh, type='float', format=y['format'], units='', label=y['label'],
                              definition=y['definition']), {**context(series), 'rh': rh})
                by[e['name']] = e
    return by


def header(path):
    with open(path, newline='', encoding='utf-8') as f:
        return next(csv.reader(f))


def _entries(cols, file, series, kind, where):
    by = catalogue(file, series, kind)
    missing = [c for c in cols if c not in by]
    if missing:
        raise SystemExit(f'{where}: no dictionary entry for {missing}')
    return [by[c] for c in cols]


def entries(d, file):
    """The variables of one of a dataset's files, in the file's column order."""
    return _entries(header(d.folder / FILES[file]), file, d.series.key, d.kind, f'{d.id}/{FILES[file]}')


def dta_entries(d):
    """The .dta's variables: mun_id first (and, monthly, the Stata date ym), then the panel's columns."""
    first = [fill(v, context(d.series.key)) for v in Y['variables']
             if 'dta' in v['files'] and v['files'] == ['dta'] and applies(v, d.series.key)]
    return first + entries(d, 'panel')


def value_label(v, series):
    name = v.get('value_label')
    if not name:
        return None, None
    vl = Y['value_labels'][name]
    if series in vl:
        vl = vl[series]
    return name, {int(k): str(t) for k, t in vl.items()}


def rows(d=None):
    out = []
    if d is not None:
        for file, rel in FILES.items():
            if (d.folder / rel).exists():
                for i, v in enumerate(entries(d, file), 1):
                    out.append(_row(rel, i, v, d.series.key))
    else:
        for file, rel in SHARED_FILES.items():
            for i, v in enumerate(_entries(header(SHARED / rel), file, 'viirs-like', None, rel), 1):
                out.append(_row(rel, i, v, 'viirs-like'))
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


def check_catalogue():
    """Every statistic has an entry; every label fits Stata (80 characters) and every name (32)."""
    missing = [s for s in STATS if s not in Y['statistics']]
    extra = [s for s in Y['statistics'] if s not in STATS]
    if missing or extra:
        raise SystemExit(f'variables.yaml statistics: missing {missing}, not in the registry {extra}')
    for d in ALL_DS.values():
        for file in FILES:
            for name in catalogue(file, d.series.key, d.kind):
                if len(name) > 32:
                    raise SystemExit(f'{d.id}: {name} is longer than 32 characters (Stata)')


def check_complete():
    """Every statistic of a dataset is a column of its panel and its aggregates, and every within/between part of its
    statistics a column of its aggregates (the other direction of entries(): a writer once kept only the first part)."""
    for d in ALL_DS.values():
        rh = '_rh' if d.kind == 'reharmonized' else ''
        ids = {st.id for st in d.stats()}
        stats = [d.col(st) for st in d.stats()]
        parts = [c + rh for c in Y['decompositions'] if c.rsplit('_', 1)[0] in ids]
        for file, cols in (('panel', stats), ('aggregates', stats + parts)):
            have = set(header(d.folder / FILES[file]))
            missing = [c for c in cols if c not in have]
            if missing:
                raise SystemExit(f'{d.id}/{FILES[file]}: no column {missing}')


def main(check=False):
    check_catalogue()
    check_complete()
    targets = {d.folder / 'data' / 'variables.csv': rows(d) for d in ALL_DS.values()}
    targets[SHARED / 'variables.csv'] = rows()
    changed = []
    for path, rs in targets.items():
        text = to_csv(rs)
        if not path.exists() or path.read_text(encoding='utf-8') != text:
            changed.append(path)
            if not check:
                path.write_text(text, encoding='utf-8')
    for d in ALL_DS.values():                  # the Stata commands build (labels <= 80 characters)
        stata_labels(d)
    rel = [str(p.relative_to(HERE.parents[1])) for p in changed]
    if check:
        print('variables: up to date' if not changed else f'variables: would change {rel}')
        return 1 if changed else 0
    print('variables: wrote', len(targets), 'dictionaries;', len(changed), 'changed')
    return 0


if __name__ == '__main__':
    sys.exit(main(check='--check' in sys.argv))
