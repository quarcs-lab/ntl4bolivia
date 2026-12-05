"""The 1.0 columns in 2.0: every column NTL4Bolivia 1.0 published must reappear in 2.0 with the same text.

NTL4Bolivia 1.0 had eight datasets; 2.0 has four, each with many statistics (pipelines/registry.py). Every
1.0 column (of a panel, the links, the placebo tasks or the series auxiliaries) has one place in 2.0, listed by
`mapping()`. `freeze` hashes the text of each 1.0 column (its cells as written, in row order) from a 1.0 tree
(`git archive v1.0`) into v1_columns.sha256; `check` hashes the mapped 2.0 column and compares. The check needs
no 1.0 files, so it also runs in the replication kit. One column is compared as numbers rather than text: the
auxiliaries' pop_census, a copy of _shared/bolivia343_population_annual_census.csv (same rows) that 1.0
printed to 10 significant digits (%.10g) where the shared file keeps 4 decimals; both sides are compared at 10
significant digits. `freeze` fails if any column of a 1.0 file is not mapped.

Usage:  uv run python regression/v1_columns.py freeze <1.0 tree>
        uv run python regression/v1_columns.py check [--only original|reharmonized]
"""
import csv
import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from registry import REPO, SERIES  # noqa: E402

LOCK = HERE / 'v1_columns.sha256'


CENSUS = 'datasets/_shared/bolivia343_population_annual_census.csv'


def mapping(link_cols):
    """(1.0 file, 1.0 column, 2.0 file, 2.0 column, 2.0 row filter, kind, numeric); link_cols[(series, family)]
    are the columns of the 1.0 links.csv."""
    m = []
    for s, S in SERIES.items():
        o1m, o1p = f'datasets/{s}-original-mean/data/panel.csv', f'datasets/{s}-original-pw/data/panel.csv'
        aux, o2 = f'datasets/_shared/{s}_auxiliaries.csv', f'datasets/{s}-original/data/panel.csv'
        keys = ['geo_id', 'year', 'era', S.phase_name] + (['partial_year'] if S.partial_years else [])
        for c in keys + ['ntl_mean', 'n_px', 'n_px_all', 'flag_mask_change', 'ln_ntl_mean', 'ine_mun_id', 'mun_name', 'dept']:
            m.append((o1m, c, o2, c, None, 'original'))
        for c in keys + ['ntl_pw', 'ntl_pw_tv', 'pop_wp_2024', 'n_px_all', 'ln_ntl_pw', 'ine_mun_id', 'mun_name', 'dept']:
            m.append((o1p, c, o2, c, None, 'original'))
        for c in keys + ['ntl_sum'] + [f'{a}_{k}' for k in S.lit for a in ('n_px', 'ntl_sum', 'ntl_mean', 'share')] + ['ntl_pc_census', 'flag_light_pc10']:
            m.append((aux, c, o2, c, None, 'original'))
        m.append((aux, 'pop_census', CENSUS, 'pop_census', None, 'original', True))
        r2 = f'datasets/{s}-reharmonized'
        for w in ('mean', 'pw'):
            r1 = f'datasets/{s}-reharmonized-{w}'
            M = f'ntl_{w}_rh'
            for c in keys + [M, f'{M}_lo', f'{M}_hi', M + ('_rs' if s == 'viirs-like' else '_ds'), f'ln_{M}', 'ine_mun_id', 'mun_name', 'dept', 'fifth']:
                m.append((f'{r1}/data/panel.csv', c, f'{r2}/data/panel.csv', c, None, 'reharmonized'))
            for c in ('flag_rh_dark', 'link_ln', 'link_sd', 'link_common_sd', 'link_weight', 'link_identified') + (('adj_2017',) if s == 'dmsp-like' else ()):
                m.append((f'{r1}/data/panel.csv', c, f'{r2}/data/panel.csv', f'{c}_{w}', None, 'reharmonized'))
            for c in link_cols[(s, w)]:
                m.append((f'{r1}/data/links.csv', c, f'{r2}/data/links.csv', c, ('family', w), 'reharmonized'))
            for c in ('geo_id', 'task', 'target_year', 'fifth', 'err', 'err_persistence'):
                m.append((f'{r1}/validation/placebo_tasks.csv', c, f'{r2}/validation/placebo_tasks.csv', c, ('family', w), 'reharmonized'))
    return [t if len(t) == 7 else t + (False,) for t in m]


def column(path, col, filt=None):
    with open(path, newline='', encoding='utf-8') as f:
        r = csv.DictReader(f)
        if col not in r.fieldnames:
            raise KeyError(f'no column {col}')
        return [row[col] for row in r if not filt or row[filt[0]] == filt[1]]


def digest(vals, numeric=False):
    if numeric:
        vals = [repr(float(f'{float(v):.10g}')) if v != '' else '' for v in vals]
    return hashlib.sha256('\n'.join(vals).encode('utf-8')).hexdigest()


def freeze(tree):
    tree = Path(tree)
    link_cols = {}
    for s in SERIES:
        for w in ('mean', 'pw'):
            with open(tree / f'datasets/{s}-reharmonized-{w}/data/links.csv', newline='') as f:
                link_cols[(s, w)] = next(csv.reader(f))
    lines, m = [], mapping(link_cols)
    done = {(t[0], t[1]) for t in m}
    for v1f in sorted({t[0] for t in m}):
        with open(tree / v1f, newline='') as f:
            missing = [c for c in next(csv.reader(f)) if (v1f, c) not in done]
        if missing:
            raise SystemExit(f'{v1f}: columns of 1.0 with no place in 2.0: {missing}')
    for v1f, v1c, v2f, v2c, filt, kind, num in m:
        vals = column(tree / v1f, v1c)
        lines.append(f'{digest(vals, num)}  {len(vals)}  {kind}  {v1f}:{v1c}  ->  {v2f}:{v2c}'
                     + (f'  [{filt[0]}={filt[1]}]' if filt else '') + ('  numeric' if num else ''))
    LOCK.write_text('\n'.join(lines) + '\n')
    print(f'{len(lines)} columns of 1.0 frozen in {LOCK.relative_to(REPO)}')


def check(only=None):
    bad, n, skipped = [], 0, 0
    for line in LOCK.read_text().splitlines():
        h, cnt, kind, v1, _, v2, *f = line.split()
        if only and kind != only:
            skipped += 1
            continue
        v2f, v2c = v2.rsplit(':', 1)
        num = 'numeric' in f
        filt = next((tuple(t[1:-1].split('=')) for t in f if t.startswith('[')), None)
        try:
            vals = column(REPO / v2f, v2c, filt)
        except (KeyError, FileNotFoundError) as e:
            bad.append(f'{v1} -> {v2}: {e}')
            continue
        n += 1
        if digest(vals, num) != h:
            bad.append(f'{v1} -> {v2}: the text differs ({len(vals)} cells; 1.0 had {cnt})')
    print(f'{n} columns of 1.0 checked, {len(bad)} differ' + (f', {skipped} not in scope' if skipped else ''))
    for b in bad[:40]:
        print('  ', b)
    return not bad


if __name__ == '__main__':
    if sys.argv[1] == 'freeze':
        freeze(sys.argv[2])
    else:
        sys.exit(0 if check(sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None) else 1)
