"""Build datasets/<id>/data/panel.dta and codebook.pdf of the datasets with build_panel_dta.do.

    uv run python stata/build_dta.py [<dataset id> ...] [--if-available]      (default: all six)
    (then runs check_panel_dta.py; --if-available: skip quietly when Stata is not installed)

Stata runs in batch mode in a scratch folder (pipelines/work/stata/<id>/). Its batch log carries the
licence's serial number: it is deleted as soon as Stata exits, before anything else happens, and never
copied or printed (on failure only the lines after the error marker are shown). The codebook text is
checked for absolute paths before the PDF is moved. Stata: $STATA, else the first of CANDIDATES found.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'docs')]
from registry import ALL_DS  # noqa: E402
from variables import stata_labels, stata_text  # noqa: E402

WORK = HERE.parent / 'work' / 'stata'
CANDIDATES = ['/Applications/Stata/StataSE.app/Contents/MacOS/stata-se',
              '/Applications/StataNow/StataSE.app/Contents/MacOS/stata-se',
              '/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp',
              '/Applications/Stata 18.5/StataMP.app/Contents/MacOS/stata-mp',
              'stata-se', 'stata-mp', 'stata']
FORBIDDEN = [re.compile(r'/Users/'), re.compile(r'/home/'), re.compile(r'[A-Za-z]:\\\\'), re.compile(r'[Ss]erial'),
             re.compile(r'@[A-Za-z0-9-]+\.[a-z]{2,}')]


def stata_binary():
    for c in [os.environ.get('STATA')] + CANDIDATES:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit('Stata not found: set STATA to the stata-se / stata-mp binary')


def meta(d):
    VERSION = d.version
    title = f'NTL4Bolivia {VERSION}: {d.title}'
    n = len(d.stats())
    head = 'ntl_mean_rh and ntl_pw_rh' if d.rh else 'ntl_mean and ntl_pw'
    if d.monthly:
        when = (f'monthly 1992-04 to 2024-12: {n} zonal statistics of each unit and month (DATA_GUIDE.md lists them; '
                f'xtset mun_id ym)')
        judged = ('The monthly seam check (evaluation/CRITERIA.md, amendment 2) judged the original dataset\'s ntl_mean and '
                  'ntl_pw; no statistic is evaluated against the annual benchmarks (C3-C10).')
    else:
        when = f'annual 1992-2024: {n} zonal statistics of each unit and year (DATA_GUIDE.md lists them)'
        judged = (f'The common evaluation judged {head} only; the other statistics are not evaluated '
                  f'(evaluation/CRITERIA.md, amendment 1).')
    lines = [
        f'label data `"{stata_text(title)}"\'',
        f'notes _dta: Dataset {d.id}, version {VERSION}: {stata_text(d.title)} night light ({d.series.label}, '
        f'{stata_text(d.series.unit)}, {d.series.source}) for the 343 municipalities and TIOC of Bolivia (SDSN 2025 '
        f'limits), {when}.',
        f'notes _dta: Area statistics (ntl_mean ... ntl_sd) are taken over the unit\'s land pixels; population statistics '
        f'(ntl_pw ...) over all its pixels, weighted by WorldPop 2024. {judged}',
        'notes _dta: Cite: Mendez, C. (2026). NTL4Bolivia: night lights for Bolivia\'s 343 municipalities, 1992-2024 '
        f'[data set {d.id}, version {VERSION}]. Nagoya University. License CC BY 4.0. Sources and their terms: README.md of the dataset.',
        ('notes _dta: Read DATA_GUIDE.md and QUALITY.md (the seam, cloudy months, fires, the low months of 2012) before '
         'comparing months.' if d.monthly else
         'notes _dta: Read DATA_GUIDE.md (caveats) and the common evaluation (evaluation/RECOMMENDATION.md) before choosing a statistic.'),
        f'char _dta[dataset] "{d.id}"',
        f'char _dta[version] "{VERSION}"',
    ]
    if d.rh and d.monthly:
        lines.insert(3, 'notes _dta: Reharmonized: the reconstructed months (to 2012-03) are linked to the VIIRS months by a per-unit '
                        'factor; area statistics use the mean link (link_ln_mean), population statistics the PW link (link_ln_pw); '
                        '95 % intervals ntl_mean_rh_lo/_hi and ntl_pw_rh_lo/_hi. Not seamless: QUALITY.md. See METHODS.md.')
    elif d.rh:
        lines.insert(3, 'notes _dta: Reharmonized: era 1 is linked to era 2 by a per-unit factor; area statistics use the mean link '
                        '(link_ln_mean), population statistics the PW link (link_ln_pw); 95 % intervals ntl_mean_rh_lo/_hi and '
                        'ntl_pw_rh_lo/_hi. Counts, lit shares, CV and Gini are in the original dataset only. See METHODS.md.')
    return '\n'.join(lines) + '\n'


def tail_after_error(log_text):
    """The lines from the first error marker on, without the header (which carries the serial)."""
    lines = log_text.splitlines()
    for i, l in enumerate(lines):
        if re.match(r'^r\(\d+\);', l.strip()):
            return '\n'.join(x for x in lines[max(0, i - 15):i + 2] if not FORBIDDEN[3].search(x))
    return None


def build(d, stata):
    work = WORK / d.id
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    shutil.copy(d.folder / 'data' / 'panel.csv', work / 'panel.csv')
    (work / 'labels.do').write_text(stata_labels(d), encoding='utf-8')
    (work / 'meta.do').write_text(meta(d), encoding='utf-8')
    shutil.copy(HERE / 'build_panel_dta.do', work / 'build_panel_dta.do')
    batch_log = work / 'build_panel_dta.log'
    try:
        r = subprocess.run([stata, '-b', 'do', 'build_panel_dta.do'], cwd=work, capture_output=True, text=True)
        text = batch_log.read_text(errors='replace') if batch_log.exists() else ''
    finally:
        if batch_log.exists():
            batch_log.unlink()                 # the serial number never outlives the run
    err = tail_after_error(text)
    if r.returncode != 0 or err is not None or not (work / 'panel.dta').exists():
        sys.exit(f'{d.id}: Stata failed (exit {r.returncode})\n{err or "no error marker; see the do-file"}')
    cb = (work / 'codebook_text.log').read_text(errors='replace')
    bad = [p.pattern for p in FORBIDDEN if p.search(cb)]
    if bad:
        sys.exit(f'{d.id}: the codebook text matches {bad}; not shipped')
    out = d.folder / 'data'
    shutil.move(work / 'panel.dta', out / 'panel.dta')
    shutil.move(work / 'codebook.pdf', out / 'codebook.pdf')
    shutil.rmtree(work)
    print(d.id, 'panel.dta', (out / 'panel.dta').stat().st_size, 'bytes; codebook.pdf', (out / 'codebook.pdf').stat().st_size, 'bytes', flush=True)


def main():
    ids = [a for a in sys.argv[1:] if not a.startswith('-')] or list(ALL_DS)
    if '--if-available' in sys.argv and not any(c and (Path(c).exists() or shutil.which(c))
                                               for c in [os.environ.get('STATA')] + CANDIDATES):
        print('Stata not found: panel.dta and codebook.pdf not rebuilt (set STATA to rebuild them)')
        return
    stata = stata_binary()
    for i in ids:
        build(ALL_DS[i], stata)
    from check_panel_dta import main as check
    if check():
        sys.exit('check_panel_dta failed')


if __name__ == '__main__':
    main()
