"""Every number the documents of a dataset state, computed from the shipped files.

Two kinds of fact:
  computed   from the dataset's own files (panel.csv, links.csv) and datasets/_shared, by a small key
             grammar (below); verify_claims.py re-derives each with separate code (the csv module, no pandas)
  quoted     a value read from a results file of the pipeline or the evaluation (a JSON path);
             verify_claims.py checks the printed text against that file

Key grammar of computed facts (Y a year, q a fifth 1-5, a b years):
  rows  units  always_lit  zero_share  zero_share:e1  zero_share:e2  zero_units:Y
  median:Y  median:Y:q  max:Y  max_unit:Y  dlog_median:a:b  dlog_median:a:b:q  dlog_n:a:b
  mean datasets   n_px_min  n_px_min_unit  n_px_median  mask_flag_unit_years  mask_flag_units
  PW datasets     pop_wp_total  tv_mad:Y
  reharmonized    identified  identified:q  unidentified:q  fifth_size:q  link_sd_median:q  link_ratio_median:q  dark_unit_years
                  dark_units  interval_factor_median:q  prior_only
  DMSP-like RH    adj_median:Y  adj_one_unit_years  adj_floor_unit_years
  VIIRS-like RH   anchor_later  anchor_none
  original datasets (aggregates weight each unit by n_px, plain mean, or by pop_wp_2024, PW mean;
  a ranking breaks ties by geo_id; k = 1 is the largest)
                  rank_unit:Y:k  rank_value:Y:k  national:Y  national_dlog:a:b  dept_rank:Y:k  dept_value:Y:k
                  dept_dlog_rank:a:b:k  dept_dlog_value:a:b:k  top_share:Y:n (plain mean: share of n_px-weighted light
                  in the n units with the most of it)
"""
import json
import math
from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd

from fmt import fmtv

REPO = Path(__file__).resolve().parents[2]


class Facts:
    def __init__(self, d):
        self.d = d
        self.log = []                  # (document, key, kind, spec, text, source)
        self.doc = None

    # ------------------------------------------------------------------------------------ data
    @cached_property
    def P(self):
        P = pd.read_csv(self.d.folder / 'data' / 'panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
        U = pd.read_csv(REPO / 'datasets' / '_shared' / 'units.csv', dtype={'geo_id': str})
        if 'fifth' not in P:
            P = P.merge(U[['geo_id', 'fifth']], on='geo_id')
        return P

    @cached_property
    def K(self):
        return pd.read_csv(self.d.folder / 'data' / 'links.csv', dtype={'geo_id': str})

    def wide(self, col=None):
        return self.P.pivot(index='geo_id', columns='year', values=col or self.d.measure)

    def era_years(self, e):
        s = self.d.series
        a, b = s.era1 if e == 1 else s.era2
        return list(range(a, b + 1))

    def weights(self):
        """The aggregation weight of each unit-year: n_px (plain mean) or pop_wp_2024 (PW mean); original datasets only."""
        if self.d.kind != 'original':
            raise KeyError('aggregates are defined for the original datasets only')
        return self.P.n_px if self.d.weight == 'mean' else self.P.pop_wp_2024

    def aggregate(self, by, year):
        """Sum(m * w) / Sum(w) by `by` (None: the country) in one year, over unit-years with a value."""
        P = self.P.assign(w=self.weights())
        x = P[(P.year == year) & P[self.d.measure].notna()]
        x = x.assign(mw=x[self.d.measure] * x.w)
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
    def compute(self, key):
        P, m = self.P, self.d.measure
        k = key.split(':')
        name, args = k[0], [int(x) for x in k[1:]]
        W = self.wide()
        if name == 'rows':
            return len(P)
        if name == 'units':
            return int(P.geo_id.nunique())
        if name == 'always_lit':
            return int((W > 0).all(axis=1).sum())
        if name == 'zero_share':
            sub = P if not args else P[P.era == args[0]]
            return float((~(sub[m] > 0)).mean())
        if name == 'zero_units':
            return int((~(W[args[0]] > 0)).sum())
        if name in ('median', 'max', 'max_unit'):
            x = P[P.year == args[0]]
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
            return float(P[P.year == 2024].pop_wp_2024.sum())
        if name == 'tv_mad':
            x = P[(P.year == args[0]) & (P.ntl_pw > 0) & (P.ntl_pw_tv > 0)]
            return float(np.median(np.abs(np.log(x.ntl_pw_tv) - np.log(x.ntl_pw))))
        if name in ('rank_unit', 'rank_value'):
            x = P[(P.year == args[0]) & P[m].notna()].set_index('geo_id')
            g, v = self.ranked(x[m], args[1])
            return f'{x.at[g, "mun_name"]} ({x.at[g, "dept"]})' if name == 'rank_unit' else float(v)
        if name == 'national':
            return self.aggregate(None, args[0])
        if name == 'national_dlog':
            return float(np.log(self.aggregate(None, args[1])) - np.log(self.aggregate(None, args[0])))
        if name in ('dept_rank', 'dept_value'):
            d, v = self.ranked(self.aggregate('dept', args[0]), args[1])
            return d if name == 'dept_rank' else float(v)
        if name in ('dept_dlog_rank', 'dept_dlog_value'):
            dl = np.log(self.aggregate('dept', args[1])) - np.log(self.aggregate('dept', args[0]))
            d, v = self.ranked(dl, args[2])
            return d if name == 'dept_dlog_rank' else float(v)
        if name == 'top_share':
            if self.d.weight != 'mean':
                raise KeyError('top_share is defined for the plain-mean datasets only')
            x = P[P.year == args[0]]
            tot = (x[m] * x.n_px).fillna(0)
            return float(tot.sort_values(ascending=False).head(args[1]).sum() / tot.sum())
        L = P.drop_duplicates('geo_id').set_index('geo_id')
        if name == 'identified':
            return int((L.link_identified == 1).sum()) if not args else int(((L.link_identified == 1) & (L.fifth == args[0])).sum())
        if name == 'fifth_size':
            return int((L.fifth == args[0]).sum())
        if name == 'unidentified':
            return int(((L.link_identified == 0) & (L.fifth == args[0])).sum())
        if name == 'prior_only':
            return int((L.link_identified == 0).sum())
        if name == 'link_sd_median':
            return float(L[L.fifth == args[0]].link_sd.median())
        if name == 'link_ratio_median':
            return float(np.exp(L[L.fifth == args[0]].link_ln).median())
        if name == 'interval_factor_median':
            return float(np.exp(1.959963984540054 * L[L.fifth == args[0]].link_sd).median())
        if name == 'dark_unit_years':
            return int(P.flag_rh_dark.sum())
        if name == 'dark_units':
            return int(P[P.flag_rh_dark == 1].geo_id.nunique())
        if name == 'adj_median':
            return float(P[P.year == args[0]].adj_2017.median())
        if name == 'adj_one_unit_years':
            return int(((P.year >= 2017) & (P.adj_2017 == 1)).sum())
        if name == 'adj_floor_unit_years':
            return int(((P.year >= 2017) & (P.adj_2017 == 0.5)).sum())
        if name == 'anchor_later':
            return int(self.K.viirs_year_used.isin([2014, 2015, 2016]).sum())
        if name == 'anchor_none':
            return int((self.K.viirs_year_used == 0).sum())
        raise KeyError(key)

    # ------------------------------------------------------------------------------------ the template API
    def f(self, key, spec=''):
        """A computed fact, formatted, and logged as a claim."""
        text = fmtv(self.compute(key), spec)
        self.log.append(dict(document=self.doc, key=key, kind='computed', spec=spec, text=text, source=''))
        return text

    def q(self, file, path, spec=''):
        """A quoted fact: the value at a JSON path in a results file (path parts separated by '/')."""
        v = json.loads((REPO / file).read_text())
        for p in path.split('/'):
            v = v[int(p)] if isinstance(v, list) else v[p]
        text = fmtv(v, spec)
        self.log.append(dict(document=self.doc, key=path, kind='quoted', spec=spec, text=text, source=file))
        return text

    def qmax(self, file, path, field, spec=''):
        """A quoted fact: the largest `field` over the entries of the JSON object at `path`."""
        v = self.rawq(file, path)
        text = fmtv(max(x[field] for x in v.values()), spec)
        self.log.append(dict(document=self.doc, key=f'max of {path}/*/{field}', kind='quoted', spec=spec, text=text,
                             source=file))
        return text

    def ev(self, path, spec='', dataset=None):
        """A quoted fact of the common evaluation: evaluation/results/<dataset>.json."""
        return self.q(f'evaluation/results/{dataset or self.d.id}.json', path, spec)

    def raw(self, key):
        """A computed value for the template's own logic (not printed, so not a claim)."""
        return self.compute(key)

    def rawq(self, file, path):
        v = json.loads((REPO / file).read_text())
        for p in path.split('/'):
            v = v[int(p)] if isinstance(v, list) else v[p]
        return v

    def claims(self):
        seen, out = set(), []
        for c in self.log:
            k = (c['document'], c['kind'], c['source'], c['key'], c['spec'])
            if k not in seen:
                seen.add(k)
                out.append(c)
        return out


def isnan(x):
    return isinstance(x, float) and math.isnan(x)
