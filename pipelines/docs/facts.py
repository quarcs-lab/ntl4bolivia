"""Every number the documents of a dataset state, computed from the shipped files.

Two kinds of fact:
  computed   from the dataset's own files (panel.csv, links.csv) and datasets/_shared, by a small key
             grammar (below) and a column of the panel; verify_claims.py re-derives each with separate code
             (the csv module, no pandas)
  quoted     a value read from a results file of the pipeline or the evaluation (a JSON path);
             verify_claims.py checks the printed text against that file

A computed fact about a statistic names its column (`col`: ntl_mean, ntl_pw_p90, ntl_mean_rh, ...); the
column's family (mean: area, land pixels; pw: people, WorldPop 2024) chooses the aggregation weight (n_px or
pop_wp_2024) and, in a reharmonized dataset, the link columns (link_ln_<family>, flag_rh_dark_<family>,
adj_2017_<family>; links.csv rows with family = <family>). Keys that describe the dataset (rows, n_px_min,
...) take no column.

Key grammar of computed facts (Y a year, q a fifth 1-5, a b years):
  rows  units  always_lit  zero_share  zero_share:e1  zero_share:e2  zero_units:Y
  median:Y  median:Y:q  max:Y  max_unit:Y  dlog_median:a:b  dlog_median:a:b:q  dlog_n:a:b
  no column       rows  units  fifth_size:q  n_px_min  n_px_min_unit  n_px_median  mask_flag_unit_years  mask_flag_units
                  pop_wp_total  tv_mad:Y (ntl_pw_tv against ntl_pw: original datasets)
  reharmonized    identified  identified:q  unidentified:q  link_sd_median:q  link_ratio_median:q  dark_unit_years
                  dark_units  interval_factor_median:q  prior_only
  DMSP-like RH    adj_median:Y  adj_one_unit_years  adj_floor_unit_years
  VIIRS-like RH   anchor_later  anchor_none
  aggregates (each unit weighted by n_px, area statistics, or by pop_wp_2024, people statistics; for the
  plain mean and the PW mean this is the exact department or national statistic of data/aggregates.csv;
  a ranking breaks ties by geo_id; k = 1 is the largest)
                  rank_unit:Y:k  rank_value:Y:k  national:Y  national_dlog:a:b  dept_rank:Y:k  dept_value:Y:k
                  dept_dlog_rank:a:b:k  dept_dlog_value:a:b:k  top_share:Y:n (area statistics: share of n_px-weighted
                  light in the n units with the most of it)
  monthly (2.1)   in a monthly dataset every Y, a, b above is a month YYYY-MM (the column `period`); and
                  months  flag_count:<flag>  flag_count:<flag>:c  flag_units:<flag>  (no column: the months; the
                  unit-months, in calendar month c only, and the units with a 0/1 flag at 1)  season:e:c  (the national value of calendar month c, averaged over era e's
                  full years (1: 1993-2011, 2: 2013-2024), over the mean of the 12 calendar months' averages)
"""
import json
import math
from functools import cached_property
from pathlib import Path

import sys

import numpy as np
import pandas as pd

from fmt import fmtv

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'pipelines'))
from registry import HEADLINE, STATS  # noqa: E402

NO_COLUMN = ('rows', 'units', 'n_px_min', 'n_px_min_unit', 'n_px_median', 'mask_flag_unit_years', 'mask_flag_units',
             'pop_wp_total', 'tv_mad', 'fifth_size', 'months', 'flag_count', 'flag_units')
SEASON_YEARS = {1: range(1993, 2012), 2: range(2013, 2025)}      # season:e:c, the eras' full years (monthly)


def tok(x):
    """A key argument: an integer (a year, a fifth, a rank), or text (a month YYYY-MM, a flag's name)."""
    try:
        return int(x)
    except ValueError:
        return x


def family(col):
    """The family of a panel column of a statistic: 'mean' (area) or 'pw' (people)."""
    return STATS[col[:-3] if col.endswith('_rh') else col].family


class Facts:
    def __init__(self, d):
        self.d = d
        self.T = 'period' if d.monthly else 'year'          # the time column
        self.log = []                  # (document, key, kind, spec, text, source)
        self.doc = None

    # ------------------------------------------------------------------------------------ data
    @cached_property
    def P(self):
        P = pd.read_csv(self.d.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
        U = pd.read_csv(REPO / 'datasets' / '_shared' / 'units.csv', dtype={'geo_id': str})
        if 'fifth' not in P:
            P = P.merge(U[['geo_id', 'fifth']], on='geo_id')
        return P.copy()                        # one block per dtype: the 2.2 panels have ~200 columns

    @cached_property
    def K(self):
        return pd.read_csv(self.d.folder / 'data' / 'links.csv', dtype={'geo_id': str})

    @cached_property
    def A(self):
        return pd.read_csv(self.d.folder / 'data' / 'aggregates.csv', dtype={'zone': str})

    @cached_property
    def twinP(self):
        """The original dataset's panel (a reharmonized panel lacks the statistics a link cannot rescale)."""
        o = self.d.twin if self.d.rh else self.d
        return pd.read_csv(o.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})

    def wide(self, col):
        return self.P.pivot(index='geo_id', columns=self.T, values=col)

    def era_years(self, e):
        s = self.d.series
        a, b = s.era1 if e == 1 else s.era2
        return list(range(a, b + 1))

    def weights(self, col):
        """The aggregation weight of each unit-year: n_px (area statistics) or pop_wp_2024 (people statistics)."""
        return self.P.n_px if family(col) == 'mean' else self.P.pop_wp_2024

    def aggregate(self, by, year, col):
        """Sum(m * w) / Sum(w) by `by` (None: the country) in one year, over unit-years with a value."""
        P = self.P.assign(w=self.weights(col))
        x = P[(P[self.T] == year) & P[col].notna()]
        x = x.assign(mw=x[col] * x.w)
        if by is None:
            return float(x.mw.sum() / x.w.sum())
        g = x.groupby(by)[['mw', 'w']].sum()
        return (g.mw / g.w).astype(float)

    @staticmethod
    def ranked(series, k):
        """The k-th largest entry (k = 1 is the largest; k = -1 the smallest) of a Series, ties broken by index."""
        order = sorted(series.items(), key=lambda kv: (-kv[1], kv[0]))
        return order[k - 1] if k > 0 else order[k]

    # ------------------------------------------------------------------------------------ computed facts
    def compute(self, key, col=None):
        P, m = self.P, col
        k = key.split(':')
        name, args = k[0], [tok(x) for x in k[1:]]
        if (name in NO_COLUMN) != (col is None):
            raise KeyError(f'{key}: ' + ('takes no column' if col else 'needs a column'))
        if name in NO_COLUMN:
            return self._dataset_fact(name, args)
        if name == 'agg':                      # agg:<zone>:<period>: the zone's own value (aggregates.csv)
            x = self.A[(self.A.zone == str(args[0])) & (self.A[self.T] == args[1])]
            if len(x) != 1:
                raise KeyError(f'{key}: {len(x)} rows')
            return float(x[col].iloc[0])
        if name == 'rho':                      # rho:<period>:<other>: Spearman across units with another column
            t, other = args
            O = P if other in P else self.twinP
            x = P[P[self.T] == t].set_index('geo_id')[col]
            y = O[O[self.T] == t].set_index('geo_id')[other].reindex(x.index)
            ok = x.notna() & y.notna()
            return float(x[ok].rank().corr(y[ok].rank()))
        if name in ('national', 'national_dlog', 'dept_rank', 'dept_value', 'dept_dlog_rank', 'dept_dlog_value',
                    'top_share') and STATS[col[:-3] if col.endswith('_rh') else col].shape:
            raise KeyError(f'{key}: an inequality statistic of a zone is not the average of its units (use agg:)')
        w = family(col)
        W = self.wide(col)
        if name == 'always_lit':
            return int((W > 0).all(axis=1).sum())
        if name == 'zero_share':
            sub = P if not args else P[P.era == args[0]]
            return float((~(sub[m] > 0)).mean())
        if name == 'zero_units':
            return int((~(W[args[0]] > 0)).sum())
        if name in ('median', 'max', 'max_unit'):
            x = P[P[self.T] == args[0]]
            if len(args) > 1:
                x = x[x.fifth == args[1]]
            if name == 'median':
                return float(x[m].median())
            if name == 'max':
                return float(x[m].max())
            return str(x.loc[x[m].idxmax(), 'mun_name'])
        if name in ('dlog_median', 'dlog_n'):
            a, b = args[:2]
            ok = (W[a] > 0) & (W[b] > 0)
            if len(args) > 2:
                f = P.drop_duplicates('geo_id').set_index('geo_id').fifth.reindex(W.index)
                ok &= f == args[2]
            dl = np.log(W[b][ok]) - np.log(W[a][ok])
            return float(dl.median()) if name == 'dlog_median' else int(ok.sum())
        if name in ('rank_unit', 'rank_value'):
            x = P[(P[self.T] == args[0]) & P[m].notna()].set_index('geo_id')
            g, v = self.ranked(x[m], args[1])
            return f'{x.at[g, "mun_name"]} ({x.at[g, "dept"]})' if name == 'rank_unit' else float(v)
        if name == 'national':
            return self.aggregate(None, args[0], col)
        if name == 'national_dlog':
            return float(np.log(self.aggregate(None, args[1], col)) - np.log(self.aggregate(None, args[0], col)))
        if name in ('dept_rank', 'dept_value'):
            d, v = self.ranked(self.aggregate('dept', args[0], col), args[1])
            return d if name == 'dept_rank' else float(v)
        if name in ('dept_dlog_rank', 'dept_dlog_value'):
            dl = np.log(self.aggregate('dept', args[1], col)) - np.log(self.aggregate('dept', args[0], col))
            d, v = self.ranked(dl, args[2])
            return d if name == 'dept_dlog_rank' else float(v)
        if name == 'rho_head':                 # Spearman, across units in a year, with the family's headline
            x = P[P[self.T] == args[0]]
            h = self.d.col(HEADLINE[w])
            ok = x[m].notna() & x[h].notna()
            return float(x.loc[ok, m].rank().corr(x.loc[ok, h].rank()))
        if name == 'season':
            e, c = args
            per = sorted(t for t in P[self.T].unique() if int(t[:4]) in SEASON_YEARS[e])
            nat = {t: self.aggregate(None, t, col) for t in per}
            cal = [np.mean([v for t, v in nat.items() if int(t[5:]) == cc]) for cc in range(1, 13)]
            return float(cal[c - 1] / np.mean(cal))
        if name == 'top_share':
            if w != 'mean':
                raise KeyError('top_share is defined for the area statistics only')
            x = P[P[self.T] == args[0]]
            tot = (x[m] * x.n_px).fillna(0)
            return float(tot.sort_values(ascending=False).head(args[1]).sum() / tot.sum())
        if not self.d.rh:
            raise KeyError(f'{key}: a fact of the reharmonized datasets')
        L = P.drop_duplicates('geo_id').set_index('geo_id')
        ident, sd, ln = L[f'link_identified_{w}'], L[f'link_sd_{w}'], L[f'link_ln_{w}']
        if name == 'identified':
            return int((ident == 1).sum()) if not args else int(((ident == 1) & (L.fifth == args[0])).sum())
        if name == 'unidentified':
            return int(((ident == 0) & (L.fifth == args[0])).sum())
        if name == 'prior_only':
            return int((ident == 0).sum())
        if name == 'link_sd_median':
            return float(sd[L.fifth == args[0]].median())
        if name == 'link_ratio_median':
            return float(np.exp(ln[L.fifth == args[0]]).median())
        if name == 'interval_factor_median':
            return float(np.exp(1.959963984540054 * sd[L.fifth == args[0]]).median())
        if name == 'dark_unit_years':
            return int(P[f'flag_rh_dark_{w}'].sum())
        if name == 'dark_units':
            return int(P[P[f'flag_rh_dark_{w}'] == 1].geo_id.nunique())
        if name == 'adj_median':
            return float(P[P.year == args[0]][f'adj_2017_{w}'].median())
        if name == 'adj_one_unit_years':
            return int(((P.year >= 2017) & (P[f'adj_2017_{w}'] == 1)).sum())
        if name == 'adj_floor_unit_years':
            return int(((P.year >= 2017) & (P[f'adj_2017_{w}'] == 0.5)).sum())
        K = self.K[self.K.family == w]
        if name == 'anchor_later':
            return int(K.viirs_year_used.isin([2014, 2015, 2016]).sum())
        if name == 'anchor_none':
            return int((K.viirs_year_used == 0).sum())
        raise KeyError(key)

    def _dataset_fact(self, name, args):
        P = self.P
        if name == 'rows':
            return len(P)
        if name == 'units':
            return int(P.geo_id.nunique())
        if name == 'n_px_min':
            return int(P.n_px.min())
        if name == 'n_px_min_unit':
            return str(P.loc[P.n_px.idxmin(), 'mun_name'])
        if name == 'n_px_median':
            return float(P[P.year == 2024].n_px.median())
        if name == 'mask_flag_unit_years':
            return int(P.flag_mask_change.sum())
        if name == 'mask_flag_units':
            return int(P[P.flag_mask_change == 1].geo_id.nunique())
        if name == 'pop_wp_total':
            return float(P[P[self.T] == P[self.T].max()].pop_wp_2024.sum())
        if name == 'months':
            return int(P.period.nunique())
        if name == 'flag_count':                # flag_count:<flag> or flag_count:<flag>:c (calendar month c only)
            return int(P[args[0]].sum() if len(args) == 1 else P.loc[P.month == args[1], args[0]].sum())
        if name == 'flag_units':
            return int(P[P[args[0]] == 1].geo_id.nunique())
        if name == 'tv_mad':
            x = P[(P.year == args[0]) & (P.ntl_pw > 0) & (P.ntl_pw_tv > 0)]
            return float(np.median(np.abs(np.log(x.ntl_pw_tv) - np.log(x.ntl_pw))))
        if name == 'fifth_size':
            return int((P.drop_duplicates('geo_id').fifth == args[0]).sum())
        raise KeyError(name)

    # ------------------------------------------------------------------------------------ the template API
    def f(self, key, spec='', col=None):
        """A computed fact (of the column `col`, if the key is about a statistic), formatted, and logged as a claim."""
        text = fmtv(self.compute(key, col), spec)
        self.log.append(dict(document=self.doc, key=key, column=col or '', kind='computed', spec=spec, text=text,
                             source=''))
        return text

    def q(self, file, path, spec=''):
        """A quoted fact: the value at a JSON path in a results file (path parts separated by '/')."""
        v = json.loads((REPO / file).read_text())
        for p in path.split('/'):
            v = v[int(p)] if isinstance(v, list) else v[p]
        text = fmtv(v, spec)
        self.log.append(dict(document=self.doc, key=path, column='', kind='quoted', spec=spec, text=text, source=file))
        return text

    def qmax(self, file, path, field, spec=''):
        """A quoted fact: the largest `field` over the entries of the JSON object at `path` (field '': the largest
        entry, for an object of numbers)."""
        v = self.rawq(file, path)
        text = fmtv(max(x[field] if field else x for x in v.values()), spec)
        self.log.append(dict(document=self.doc, key=f'max of {path}/*' + (f'/{field}' if field else ''), column='',
                             kind='quoted', spec=spec, text=text, source=file))
        return text

    def ev(self, stat, path, spec='', dataset=None):
        """A quoted fact of the common evaluation of a statistic (ntl_mean or ntl_pw) of a dataset:
        evaluation/results/<dataset>/<statistic>.json."""
        return self.q(f'evaluation/results/{dataset or self.d.id}/{stat}.json', path, spec)

    def raw(self, key, col=None):
        """A computed value for the template's own logic (not printed, so not a claim)."""
        return self.compute(key, col)

    def rawq(self, file, path):
        v = json.loads((REPO / file).read_text())
        for p in path.split('/'):
            v = v[int(p)] if isinstance(v, list) else v[p]
        return v

    def claims(self):
        seen, out = set(), []
        for c in self.log:
            k = (c['document'], c['kind'], c['source'], c['key'], c['column'], c['spec'])
            if k not in seen:
                seen.add(k)
                out.append(c)
        return out


def isnan(x):
    return isinstance(x, float) and math.isnan(x)
