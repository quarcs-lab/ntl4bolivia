"""An independent implementation of the zonal statistics of lib/zonal.py, zone by zone, for the checks.

It shares only the inputs (the member pixels, the land mask, the people per pixel). Each zone's pixels are
sorted on their own; the quantiles index the sorted values; the SD is numpy's (ddof 0) and the PW SD a
weighted average of squared deviations; the Gini is one minus twice the area under the Lorenz curve
(trapezoids); the weighted quantiles accumulate the people pixel by pixel in Python.

    ref(series, year, x_mean, x_pw, level) -> DataFrame with the same columns as zonal.Zonal.year()
"""
import itertools
import math

import numpy as np
import pandas as pd

import zonal


def _qtype1(sorted_vals, q):
    n = len(sorted_vals)
    k = max(-(-q * n // 100), 1)               # ceil(q n / 100) in integers
    return float(sorted_vals[k - 1])


def _gini_lorenz(sorted_vals):
    n, tot = len(sorted_vals), float(np.sum(sorted_vals))
    if not tot > 0:
        return math.nan
    L = np.concatenate([[0.0], np.cumsum(sorted_vals) / tot])
    area = np.sum((L[1:] + L[:-1]) / 2) / n
    return 1 - 2 * area


def _wq(vals, wts, flats, q):
    order = sorted(range(len(vals)), key=lambda i: (vals[i], flats[i]))
    cw = list(itertools.accumulate(float(wts[i]) for i in order))
    tot = cw[-1]
    if not tot > 0:
        return math.nan
    t = tot * q / 100
    for j, c in enumerate(cw):
        if c >= t:
            return float(vals[order[j]])
    return math.nan


def ref(series, year, x_mean, x_pw, level='unit', lit=None):
    Z = zonal.Zonal(series)
    lit = lit or Z.lit
    keep = zonal.land(series, year).ravel()[Z.f]
    zu = Z.zmap[level][Z.u]
    rows = []
    for j in range(len(Z.labels[level])):
        m = zu == j
        a = x_mean.ravel()[Z.f[m & keep]]
        w = x_pw.ravel()[Z.f[m]]
        p = Z.p[m]
        fl = Z.f[m]
        r = {}
        sa = np.sort(a, kind='mergesort')
        n = len(a)
        r['n_px'] = n
        r['ntl_sum'] = float(np.sum(a)) if n else 0.0
        r['ntl_mean'] = float(np.mean(a)) if n else math.nan
        r['ntl_sd'] = float(np.std(a)) if n else math.nan
        r['ntl_cv'] = r['ntl_sd'] / r['ntl_mean'] if n and r['ntl_mean'] > 0 else math.nan
        for q in zonal.AREA_Q:
            r[zonal.QNAME.get(q, f'ntl_p{q}')] = _qtype1(sa, q) if n else math.nan
        r['ntl_gini'] = _gini_lorenz(sa) if n else math.nan
        for k, thr in lit.items():
            h = a[a > thr]
            r[f'n_px_{k}'] = len(h)
            r[f'ntl_sum_{k}'] = float(np.sum(h))
            r[f'ntl_mean_{k}'] = float(np.mean(h)) if len(h) else math.nan
            r[f'share_{k}'] = len(h) / n if n else math.nan
        P = float(np.sum(p))
        r['pop_wp_2024'] = P
        r['n_px_all'] = len(w)
        r['ntl_pw'] = float(np.average(w, weights=p)) if P > 0 else math.nan
        r['ntl_pw_sd'] = math.sqrt(float(np.average((w - r['ntl_pw']) ** 2, weights=p))) if P > 0 else math.nan
        r['pop_lit'] = float(np.sum(p[w > lit['lit']]))
        r['pop_share_lit'] = r['pop_lit'] / P if P > 0 else math.nan
        for q in zonal.PW_Q:
            r[f'ntl_pw_p{q}'] = _wq(w, p, fl, q)
        rows.append(r)
    df = pd.DataFrame(rows)
    df.insert(0, 'year', year)
    df.insert(0, 'zone', Z.labels[level].zone.to_numpy())
    return df
