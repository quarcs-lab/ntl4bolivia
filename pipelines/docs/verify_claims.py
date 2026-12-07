"""Re-derive every claim of the documents of the six datasets, independently of facts.py.

    uv run python docs/verify_claims.py [<dataset id> | findings ...]      (default: all six and the findings)

Reads datasets/<id>/validation/claims.json (written by render.py). For each claim:
  computed  re-derived here from the shipped CSV files with the standard library only (csv, math,
            statistics; no pandas, no numpy), on the claim's column, formatted, and compared with the printed text
  quoted    the value read from the named results file at the named path, formatted, and compared
and in both cases the printed text must occur in the document that states it. Exit status 1 on any
failure.
"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent)]
from fmt import fmtv  # noqa: E402
from registry import ALL_DS as DS  # noqa: E402

Z95 = 1.959963984540054
# keys that describe the dataset and take no column (as facts.NO_COLUMN; written out again here on purpose)
DATASET_KEYS = {'rows', 'units', 'fifth_size', 'n_px_min', 'n_px_min_unit', 'n_px_median', 'mask_flag_unit_years',
                'mask_flag_units', 'pop_wp_total', 'tv_mad', 'months', 'flag_count', 'flag_units'}
FULL_YEARS = {1: (1993, 2011), 2: (2013, 2024)}        # season:e:c (monthly), written out again here on purpose


def arg(x):
    """A key argument: a whole number (year, fifth, rank) or text (a month YYYY-MM, a flag's name)."""
    return int(x) if x.lstrip('-').isdigit() else x


def num(x):
    return float(x) if x not in ('', None) else math.nan


def pos(x):
    return not math.isnan(x) and x > 0


def avg_ranks(v):
    """Ranks 1..n, ties sharing their average rank."""
    order = sorted(range(len(v)), key=lambda i: v[i])
    r, i = [0.0] * len(v), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(pairs):
    a, b = avg_ranks([x for x, _ in pairs]), avg_ranks([y for _, y in pairs])
    ma, mb = math.fsum(a) / len(a), math.fsum(b) / len(b)
    num_ = math.fsum((x - ma) * (y - mb) for x, y in zip(a, b))
    return num_ / math.sqrt(math.fsum((x - ma) ** 2 for x in a) * math.fsum((y - mb) ** 2 for y in b))


def family_of(col):
    """'mean' for an area statistic (over land pixels), 'pw' for a people statistic (named ntl_pw..., pop_...,
    and, 2.2, ntl_lpp..., ntl_nldi, share_light_nopop)."""
    base = col[:-3] if col.endswith('_rh') else col
    return 'pw' if base.startswith(('ntl_pw', 'pop_', 'ntl_lpp', 'ntl_nldi', 'share_light_nopop')) else 'mean'


class Data:
    def __init__(self, d):
        self.d = d
        with open(d.folder / 'data' / 'panel.csv', newline='', encoding='utf-8') as f:
            self.rows = list(csv.DictReader(f))
        with open(REPO / 'datasets' / '_shared' / 'units.csv', newline='', encoding='utf-8') as f:
            self.fifth = {r['geo_id']: int(r['fifth']) for r in csv.DictReader(f)}
        self.links = []
        if (d.folder / 'data' / 'links.csv').exists():
            with open(d.folder / 'data' / 'links.csv', newline='', encoding='utf-8') as f:
                self.links = list(csv.DictReader(f))
        self._val = {}
        self.monthly = 'period' in self.rows[0]
        self.units = sorted({r['geo_id'] for r in self.rows})
        self.years = sorted({self.t(r) for r in self.rows})      # the years, or (monthly) the months
        self.by_t = {}                                         # the rows of each year (or month), in file order
        for r in self.rows:
            self.by_t.setdefault(self.t(r), []).append(r)
        self._agg = {}
        first = {}
        for r in self.rows:
            first.setdefault(r['geo_id'], r)
        self.unit_row = first                                  # unit-level columns (constant over years)

    def aggregate_value(self, zone, t, col):
        """The value of a column in aggregates.csv for a zone (BO or a department code) and a year or month."""
        if not hasattr(self, '_A'):
            with open(self.d.folder / 'data' / 'aggregates.csv', newline='', encoding='utf-8') as f:
                self._A = {(r['zone'], self.t(r)): r for r in csv.DictReader(f)}
        return num(self._A[(str(zone), t)][col])

    def t(self, r):
        """A row's time: its year, or (monthly) its month YYYY-MM."""
        return r['period'] if self.monthly else int(r['year'])

    def val(self, col):
        if col not in self._val:
            self._val[col] = {(r['geo_id'], self.t(r)): num(r[col]) for r in self.rows}
        return self._val[col]

    def agg(self, year, col, by=None):
        """Sum(m * w) / Sum(w) in one year, w = n_px (area statistics) or pop_wp_2024 (people statistics), by
        department or for the country."""
        if (year, col, by) in self._agg:
            return self._agg[(year, col, by)]
        wcol = 'n_px' if family_of(col) == 'mean' else 'pop_wp_2024'
        num_, den = {}, {}
        for r in self.by_t.get(year, []):
            if math.isnan(num(r[col])):
                continue
            k = r['dept'] if by else ''
            w = num(r[wcol])
            num_.setdefault(k, []).append(num(r[col]) * w)
            den.setdefault(k, []).append(w)
        out = {k: math.fsum(num_[k]) / math.fsum(den[k]) for k in num_}
        self._agg[(year, col, by)] = out if by else out['']
        return self._agg[(year, col, by)]

    @staticmethod
    def kth(pairs, k):
        order = sorted(pairs, key=lambda kv: (-kv[1], kv[0]))
        return order[k - 1] if k > 0 else order[k]

    def era_of(self, r):
        return int(r['era'])

    def compute(self, key, col=''):
        k = key.split(':')
        name, a = k[0], [arg(x) for x in k[1:]]
        R, m = self.rows, col
        if (name in DATASET_KEYS) == bool(col):
            raise KeyError(f'{key}: ' + ('takes no column' if col else 'needs a column'))
        if name == 'agg':                  # a column of aggregates.csv (the decompositions are only there)
            return self.aggregate_value(a[0], a[1], m)
        V = self.val(col) if col else {}
        if name == 'rows':
            return len(R)
        if name == 'units':
            return len(self.units)
        if name == 'always_lit':
            return sum(all(pos(V[(g, y)]) for y in self.years) for g in self.units)
        if name == 'zero_share':
            sub = [r for r in R if not a or self.era_of(r) == a[0]]
            return sum(not pos(num(r[m])) for r in sub) / len(sub)
        if name == 'zero_units':
            return sum(not pos(V[(g, a[0])]) for g in self.units)
        if name in ('median', 'max', 'max_unit'):
            sub = [r for r in R if self.t(r) == a[0] and (len(a) == 1 or self.fifth[r['geo_id']] == a[1])]
            vals = [num(r[m]) for r in sub]
            if name == 'median':
                return statistics.median(v for v in vals if not math.isnan(v))
            best = None
            for r, v in zip(sub, vals):
                if best is None or v > best[1]:
                    best = (r, v)
            return best[1] if name == 'max' else best[0]['mun_name']
        if name in ('dlog_median', 'dlog_n'):
            y0, y1 = a[0], a[1]
            d = []
            for g in self.units:
                if len(a) > 2 and self.fifth[g] != a[2]:
                    continue
                v0, v1 = V[(g, y0)], V[(g, y1)]
                if pos(v0) and pos(v1):
                    d.append(math.log(v1) - math.log(v0))
            if name == 'dlog_n':
                return len(d)
            return statistics.median(d) if d else math.nan
        if name == 'rho_head':
            h = ('ntl_pw' if family_of(m) == 'pw' else 'ntl_mean') + ('_rh' if m.endswith('_rh') else '')
            pairs = [(num(r[m]), num(r[h])) for r in R if self.t(r) == a[0]]
            return spearman([(x, y) for x, y in pairs if not math.isnan(x) and not math.isnan(y)])
        if name == 'n_px_min':
            return min(int(r['n_px']) for r in R)
        if name == 'n_px_min_unit':
            best = None
            for r in R:
                if best is None or int(r['n_px']) < int(best['n_px']):
                    best = r
            return best['mun_name']
        if name == 'n_px_median':
            return statistics.median(int(r['n_px']) for r in R if int(r['year']) == 2024)
        if name == 'mask_flag_unit_years':
            return sum(int(r['flag_mask_change']) for r in R)
        if name == 'mask_flag_units':
            return len({r['geo_id'] for r in R if r['flag_mask_change'] == '1'})
        if name == 'pop_wp_total':
            last = max(self.years)
            return math.fsum(num(r['pop_wp_2024']) for r in R if self.t(r) == last)
        if name == 'months':
            return len({r['period'] for r in R})
        if name == 'flag_count':
            return sum(int(r[a[0]]) for r in R if len(a) == 1 or int(r['month']) == a[1])
        if name == 'flag_units':
            return len({r['geo_id'] for r in R if r[a[0]] == '1'})
        if name == 'season':
            lo, hi = FULL_YEARS[a[0]]
            by_month = {c: [] for c in range(1, 13)}
            for p in self.years:
                if lo <= int(p[:4]) <= hi:
                    by_month[int(p[5:])].append(self.agg(p, m))
            avg = [math.fsum(by_month[c]) / len(by_month[c]) for c in range(1, 13)]
            return avg[a[1] - 1] / (math.fsum(avg) / 12)
        if name == 'tv_mad':
            d = [abs(math.log(num(r['ntl_pw_tv'])) - math.log(num(r['ntl_pw']))) for r in R
                 if int(r['year']) == a[0] and pos(num(r['ntl_pw'])) and pos(num(r['ntl_pw_tv']))]
            return statistics.median(d)
        if name in ('rank_unit', 'rank_value'):
            sub = [(r['geo_id'], num(r[m])) for r in R if self.t(r) == a[0] and not math.isnan(num(r[m]))]
            g, v = self.kth(sub, a[1])
            u = next(r for r in R if r['geo_id'] == g)
            return f"{u['mun_name']} ({u['dept']})" if name == 'rank_unit' else v
        if name == 'rho':
            o = self if a[1] in self.rows[0] else Data(DS[self.d.twin.id])
            x, y = self.val(m), o.val(a[1])
            pairs = [(x[(g, a[0])], y[(g, a[0])]) for g in self.units
                     if not math.isnan(x[(g, a[0])]) and not math.isnan(y[(g, a[0])])]
            return spearman(pairs)
        if name == 'national':
            return self.agg(a[0], m)
        if name == 'national_dlog':
            return math.log(self.agg(a[1], m)) - math.log(self.agg(a[0], m))
        if name in ('dept_rank', 'dept_value'):
            d, v = self.kth(self.agg(a[0], m, by=True).items(), a[1])
            return d if name == 'dept_rank' else v
        if name in ('dept_dlog_rank', 'dept_dlog_value'):
            A, B = self.agg(a[0], m, by=True), self.agg(a[1], m, by=True)
            d, v = self.kth([(k, math.log(B[k]) - math.log(A[k])) for k in A], a[2])
            return d if name == 'dept_dlog_rank' else v
        if name == 'top_share':
            if family_of(m) != 'mean':
                raise KeyError('top_share: area statistics only')
            t = [num(r[m]) * int(r['n_px']) if not math.isnan(num(r[m])) else 0.0 for r in R if self.t(r) == a[0]]
            return math.fsum(sorted(t, reverse=True)[:a[1]]) / math.fsum(t)
        U = self.unit_row
        inq = lambda g, q: self.fifth[g] == q
        if name == 'fifth_size':
            return sum(inq(g, a[0]) for g in self.units)
        w = family_of(m) if m else ''
        ident, sd, ln = f'link_identified_{w}', f'link_sd_{w}', f'link_ln_{w}'
        dark, adj = f'flag_rh_dark_{w}', f'adj_2017_{w}'
        if name == 'identified':
            return sum(U[g][ident] == '1' and (not a or inq(g, a[0])) for g in self.units)
        if name == 'unidentified':
            return sum(U[g][ident] == '0' and inq(g, a[0]) for g in self.units)
        if name == 'prior_only':
            return sum(U[g][ident] == '0' for g in self.units)
        if name == 'link_sd_median':
            return statistics.median(num(U[g][sd]) for g in self.units if inq(g, a[0]))
        if name == 'link_ratio_median':
            return statistics.median(math.exp(num(U[g][ln])) for g in self.units if inq(g, a[0]))
        if name == 'interval_factor_median':
            return statistics.median(math.exp(Z95 * num(U[g][sd])) for g in self.units if inq(g, a[0]))
        if name == 'dark_unit_years':
            return sum(r[dark] == '1' for r in R)
        if name == 'dark_units':
            return len({r['geo_id'] for r in R if r[dark] == '1'})
        if name == 'adj_median':
            return statistics.median(num(r[adj]) for r in R if int(r['year']) == a[0])
        if name == 'adj_one_unit_years':
            return sum(int(r['year']) >= 2017 and num(r[adj]) == 1.0 for r in R)
        if name == 'adj_floor_unit_years':
            return sum(int(r['year']) >= 2017 and num(r[adj]) == 0.5 for r in R)
        links = [r for r in self.links if r['family'] == w]
        if name == 'anchor_later':
            return sum(r['viirs_year_used'] in ('2014', '2015', '2016') for r in links)
        if name == 'anchor_none':
            return sum(r['viirs_year_used'] == '0' for r in links)
        raise KeyError(key)


def quoted(c):
    v = json.loads((REPO / c['source']).read_text())
    key = c['key']
    if key.startswith('max of '):
        rest = key[len('max of '):]
        path, field = (rest[:-2], '') if rest.endswith('/*') else rest.rsplit('/*/', 1)
        for p in path.split('/'):
            v = v[p]
        return max(x[field] if field else x for x in v.values())
    for p in key.split('/'):
        v = v[int(p)] if isinstance(v, list) else v[p]
    return v


def verify(d):
    C = json.loads((d.folder / 'validation' / 'claims.json').read_text())['claims']
    D = Data(d)
    docs = {}
    fails = []
    for c in C:
        try:
            v = D.compute(c['key'], c['column']) if c['kind'] == 'computed' else quoted(c)
            text = fmtv(v, c['spec'])
        except Exception as e:             # noqa: BLE001 - reported as a failure
            fails.append((c, f'error: {e!r}'))
            continue
        if text != c['text']:
            fails.append((c, f're-derived {text!r}'))
            continue
        doc = c['document']
        if doc not in docs:
            docs[doc] = (d.folder / doc).read_text(encoding='utf-8')
        if c['text'] not in docs[doc]:
            fails.append((c, 'text not found in the document'))
    return len(C), fails


def verify_findings():
    """The main findings (FINDINGS.md): each claim names its dataset (computed) or its results file (quoted)."""
    C = json.loads((HERE / 'results' / 'findings.json').read_text())['claims']
    data, fails = {}, []
    doc = (REPO / 'FINDINGS.md').read_text(encoding='utf-8')
    for c in C:
        try:
            if c['kind'] == 'computed':
                if c['dataset'] not in data:
                    data[c['dataset']] = Data(DS[c['dataset']])
                v = data[c['dataset']].compute(c['key'], c['column'])
            else:
                v = quoted(c)
            text = fmtv(v, c['spec'])
        except Exception as e:             # noqa: BLE001 - reported as a failure
            fails.append((dict(c, document='FINDINGS.md'), f'error: {e!r}'))
            continue
        if text != c['text']:
            fails.append((dict(c, document='FINDINGS.md'), f're-derived {text!r}'))
        elif c['text'] not in doc:
            fails.append((dict(c, document='FINDINGS.md'), 'text not found in the document'))
    return len(C), fails


def main():
    ids = [a for a in sys.argv[1:] if not a.startswith('-')] or [*DS, 'findings']
    bad = 0
    for i in ids:
        n, fails = verify_findings() if i == 'findings' else verify(DS[i])
        bad += bool(fails)
        print(f'{i}: {n - len(fails)} of {n} claims verified' + ('' if not fails else ' FAIL'), flush=True)
        for c, why in fails[:20]:
            print(f'   {c["document"]} {c["kind"]} {c["key"]!r} printed {c["text"]!r}: {why}')
    print('ALL CLAIMS VERIFIED' if not bad else f'{bad} dataset(s) with failures')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
