"""How a fact is printed (shared by facts.py and verify_claims.py: the formatting is not the claim)."""


def fmtv(v, spec=''):
    if v is None:
        return 'n/a'
    if isinstance(v, float) and v != v:
        return '–'
    if spec == 'yn':
        return 'yes' if v else 'no'
    if spec == 'pass':
        return 'passes' if v else 'fails'
    if spec == 'pct0':
        return f'{100 * v:.0f} %'
    if spec == 'pct1':
        return f'{100 * v:.1f} %'
    if spec.startswith('signed'):              # signed3: +0.123 / −0.123
        d = int(spec[6:] or 3)
        if abs(v) < 0.5 * 10 ** -d:
            return f'{0:.{d}f}'
        s = f'{v:+.{d}f}'
        return s.replace('-', '−')
    if spec == 'int':
        return f'{int(v):,}'
    if spec == 'list':
        return ', '.join(str(x) for x in v)
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if spec:
        s = format(v, spec)
        return s.replace('-', '−') if isinstance(v, (int, float)) and v < 0 else s
    return str(v)
