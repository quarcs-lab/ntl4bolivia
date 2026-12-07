"""An independent implementation of lib/inequality.py, zone by zone, for the checks.

It shares only the inputs (the member pixels, the land mask, the people, the images) and the definitions. Each
zone's observations are taken on their own. Ties are merged with pandas; the Gini and the NLDI are one minus twice
the area under the Lorenz curve by trapezoids; the top shares interpolate the curve with np.interp; the Theil, MLD,
Atkinson, Hoover and CV are summed term by term over the observations (math.fsum); small zones also get the Gini
as the mean absolute difference over all pairs; the clusters are found by a breadth-first search over the zone's lit
land pixels; Moran's I counts each pixel's neighbours by convolving the zone's deviations with a 3x3 kernel; the
decompositions are rebuilt from this module's own unit and zone values. Between settlements: the Gini of the
settlements' light as the mean absolute difference over all pairs, the Theil indices term by term, the people-weighted
Gini by trapezoids over pandas-merged steps, the Zipf exponent by numpy.polyfit. The yearly-people statistics run
the same functions with the year's people.

    ref(I, x_mean, x_pw, x_lit, land2d, level[, pop_tv])
                                               -> (DataFrame of the 37 statistics [and TV], brute pairs, totals)
    decomposition(Ru, Tu, Rz, Tz, zmap)        -> the within/between parts, rebuilt from ref()'s values
    check(I, res, x_mean, x_pw, x_lit, land2d) -> the worst differences of an engine result `res` (Zonal.year's
                                                  {level: DataFrame}) from this module, and the failures
"""
import math
from collections import deque

import numpy as np
import pandas as pd
from scipy import ndimage

import inequality as E

BRUTE_MAX = 1500


def _curve(w, a, k):
    d = pd.DataFrame({'k': k, 'w': w, 'a': a}).groupby('k', sort=True)[['w', 'a']].sum()
    W, A = float(d.w.sum()), float(d.a.sum())
    if not (W > 0 and A > 0):
        return None
    X = np.concatenate([[0.0], d.w.cumsum().to_numpy() / W])
    Y = np.concatenate([[0.0], d.a.cumsum().to_numpy() / A])
    return X, Y


def _gini_curve(c):
    X, Y = c
    return 1 - float(np.sum((X[1:] - X[:-1]) * (Y[1:] + Y[:-1])))


def indices(w, k, lit, want):
    r = {i: math.nan for i in want}
    a = w * k
    W, A = math.fsum(w), math.fsum(a)
    if W > 0 and A > 0:
        mu = A / W
        c = _curve(w, a, k)
        r.update({i: v for i, v in (
            ('gini', _gini_curve(c)),
            ('cv', math.sqrt(math.fsum(w * (k - mu) ** 2) / W) / mu),
            ('theil', math.fsum(ai / A * math.log(ki / mu) for ai, ki in zip(a, k) if ai > 0)),
            ('atk05', 1 - (math.fsum(w * np.sqrt(k)) / W) ** 2 / mu),
            ('hoover', math.fsum(w * np.abs(k - mu)) / (2 * A)),
            ('top10', 1 - float(np.interp(0.9, *c))),
            ('top1', 1 - float(np.interp(0.99, *c))),
        ) if i in want})
    m = lit & (k > 0)
    wl, kl = w[m], k[m]
    if len(kl):
        al = wl * kl
        Wl, Al = math.fsum(wl), math.fsum(al)
        mul = Al / Wl
        r.update({i: v for i, v in (
            ('mld_lit', math.fsum(wi / Wl * math.log(mul / ki) for wi, ki in zip(wl, kl))),
            ('theil_lit', math.fsum(ai / Al * math.log(ki / mul) for ai, ki in zip(al, kl))),
            ('gini_lit', _gini_curve(_curve(wl, al, kl))),
        ) if i in want})
    return r


def pair_gini(w, k):
    A = np.sum(w * k)
    if not A > 0:
        return math.nan
    return float(np.sum(w[:, None] * w[None, :] * np.abs(k[:, None] - k[None, :])) / (2 * np.sum(w) * A))


def settle(comps, xm, xw, pops):
    """The between-settlement statistics from the clusters (lists of pixels): pairs, term by term, polyfit."""
    r = {c: math.nan for c in ('sett_gini', 'sett_theil', 'sett_zipf')}
    r.update({f'{c}{s}': math.nan for s in pops for c in ('sett_pw_gini', 'sett_pw_theil')})
    s = np.array([math.fsum(float(xm[rc]) for rc in comp) for comp in comps])
    sw = np.array([math.fsum(float(xw[rc]) for rc in comp) for comp in comps])
    n = len(s)
    S = math.fsum(s)
    if n >= 2 and S > 0:
        r['sett_gini'] = math.fsum(abs(a - b) for a in s for b in s) / (2 * n * S)
        mu = S / n
        r['sett_theil'] = math.fsum(a / S * math.log(a / mu) for a in s if a > 0)
        pos = np.sort(s[s > 0])[::-1]
        if len(pos) >= E.ZIPF_MIN and np.ptp(pos) > 0:
            r['sett_zipf'] = -float(np.polyfit(np.log(pos), np.log(np.arange(1, len(pos) + 1) - 0.5), 1)[0])
    for sfx, pop in pops.items():
        pc = np.array([math.fsum(float(pop[rc]) for rc in comp) for comp in comps])
        hp = pc > 0
        if hp.sum() >= 2 and math.fsum(sw[hp]) > 0:
            w, a = pc[hp], sw[hp]
            r[f'sett_pw_gini{sfx}'] = _gini_curve(_curve(w, a, a / w))
            A, W = math.fsum(a), math.fsum(w)
            r[f'sett_pw_theil{sfx}'] = math.fsum(ai / A * math.log((ai / wi) / (A / W)) for ai, wi in zip(a, w) if ai > 0)
    return r


def components(zone_lit):
    """Breadth-first search over the lit pixels (8 neighbours): the clusters, each a list of (row, col)."""
    rows, cols = np.nonzero(zone_lit)
    todo = set(zip(rows.tolist(), cols.tolist()))
    out = []
    while todo:
        start = todo.pop()
        q, comp = deque([start]), [start]
        while q:
            r, c = q.popleft()
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nb = (r + dr, c + dc)
                    if nb in todo:
                        todo.remove(nb)
                        q.append(nb)
                        comp.append(nb)
        out.append(comp)
    return out


def clusters(zone_lit, xm, pop, zone_mask):
    """Breadth-first search over the lit pixels (8 neighbours): their number, the brightest's light share and people."""
    rows, cols = np.nonzero(zone_lit)
    todo = set(zip(rows.tolist(), cols.tolist()))
    sums, members = [], []
    while todo:
        start = todo.pop()
        q, comp = deque([start]), [start]
        while q:
            r, c = q.popleft()
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nb = (r + dr, c + dc)
                    if nb in todo:
                        todo.remove(nb)
                        q.append(nb)
                        comp.append(nb)
        sums.append(math.fsum(float(xm[rc]) for rc in comp))
        members.append(comp)
    P = math.fsum(pop[zone_mask])
    if not sums:
        return 0, math.nan, (0.0 if P > 0 else math.nan)
    best = max(sums)
    tied = [k for k, v in enumerate(sums) if v >= best * (1 - 1e-12)]     # tied for brightest: the most people
    tot = math.fsum(sums)
    return (len(sums), best / tot if tot > 0 else math.nan,
            max(math.fsum(float(pop[rc]) for rc in members[k]) for k in tied) / P if P > 0 else math.nan)


def moran(xm, ok):
    """Moran's I over the pixels `ok` of a zone crop: neighbour sums by convolution (queen, inside the zone)."""
    n = int(ok.sum())
    if n == 0:
        return math.nan
    mean = math.fsum(xm[ok]) / n
    dev = np.where(ok, xm - mean, 0.0)
    ss = math.fsum(dev[ok] ** 2)
    k = np.ones((3, 3))
    k[1, 1] = 0
    nb_dev = ndimage.convolve(dev, k, mode='constant', cval=0.0)
    nb_cnt = ndimage.convolve(ok.astype(float), k, mode='constant', cval=0.0)
    S0 = float(np.sum(nb_cnt[ok]))
    if not (S0 > 0 and ss > 0):
        return math.nan
    return (n / S0) * math.fsum(dev[ok] * nb_dev[ok]) / ss


def ref(I, x_mean, x_pw, x_lit, land2d, level, pop_tv=None, tv=False):
    """tv: also the yearly-people statistics, from pop_tv (None: all missing)."""
    Z = I.Z
    f, p = Z.f, Z.p
    keep = land2d.ravel()[f]
    vm, vw, vl = x_mean.ravel()[f], x_pw.ravel()[f], x_lit.ravel()[f]
    zr = I.zone_raster(level)
    lit2d = (x_lit > I.thr) & land2d
    zu = Z.zmap[level][Z.u]
    rows, brute, totals = [], [], []
    for j in range(len(Z.labels[level])):
        m = zu == j
        r = {}
        for v, (w, k, lit) in {
            'ntl': (np.ones(int((m & keep).sum())), vm[m & keep], vl[m & keep] > I.thr),
            'ntl_pw': (p[m & (p > 0)], vw[m & (p > 0)], vl[m & (p > 0)] > I.thr),
            'ntl_lpp': (p[m & (p > 0)], vw[m & (p > 0)] / p[m & (p > 0)], vl[m & (p > 0)] > I.thr),
        }.items():
            r.update({f'{v}_{i}': val for i, val in indices(w, k, lit, E.INDICES[v] + ('theil', 'mld_lit')).items()})
            if len(k) <= BRUTE_MAX:
                brute.append((f'{level}:{j}:{v}', pair_gini(w, k), indices(w, k, lit, ('gini',))['gini']))
            lm = lit & (k > 0)
            totals.append((j, v, math.fsum(w), math.fsum(w * k), math.fsum(w[lm]), math.fsum(w[lm] * k[lm])))
        hn = m & ((p > 0) | (vw > 0))
        c = _curve(p[hn], vw[hn], vw[hn])
        r['ntl_nldi'] = _gini_curve(c) if c is not None else math.nan
        tot = math.fsum(vw[m])
        r['share_light_nopop'] = 1 - math.fsum(vw[m & (p > 0)]) / tot if tot > 0 else math.nan
        sl = ndimage.find_objects((zr == j).astype(int))[0] if (zr == j).any() else None
        pops = {'': I.pop2d, '_tv': pop_tv} if (tv and pop_tv is not None) else {'': I.pop2d}
        if sl is None:
            r.update(n_clusters_lit=math.nan, primacy_light=math.nan, primacy_pop=math.nan, moran_i=math.nan)
            r.update(settle([], x_mean, x_pw, {}))
        else:
            inz = zr[sl] == j
            n, pl, pp = clusters(lit2d[sl] & inz, x_mean[sl], I.pop2d[sl], inz)
            r.update(n_clusters_lit=n, primacy_light=pl, primacy_pop=pp, moran_i=moran(x_mean[sl], land2d[sl] & inz))
            comps = components(lit2d[sl] & inz)
            r.update(settle(comps, x_mean[sl], x_pw[sl], {k: v[sl] for k, v in pops.items()}))
            if '_tv' in pops:
                _, _, r['primacy_pop_tv'] = clusters(lit2d[sl] & inz, x_mean[sl], pop_tv[sl], inz)
        if tv:
            r.update(yearly(m, vw, vl > I.thr, pop_tv.ravel()[f] if pop_tv is not None else None))
        rows.append(r)
    R = pd.DataFrame(rows)
    return R, brute, pd.DataFrame(totals, columns=['zone', 'view', 'W', 'A', 'Wl', 'Al'])


def yearly(m, vw, lit, q):
    """The yearly-people statistics of one zone (members m), with the year's people q per member (None: missing)."""
    r = {c: math.nan for c in E.TV}
    if q is None:
        return r
    h = m & (q > 0)
    for v, k in (('ntl_pw', vw[h]), ('ntl_lpp', vw[h] / q[h])):
        r.update({f'{v}_{i}_tv': val for i, val in indices(q[h], k, lit[h], E.INDICES[v]).items()})
    hn = m & ((q > 0) | (vw > 0))
    c = _curve(q[hn], vw[hn], vw[hn])
    r['ntl_nldi_tv'] = _gini_curve(c) if c is not None else math.nan
    tot = math.fsum(vw[m])
    r['share_light_nopop_tv'] = 1 - math.fsum(vw[h]) / tot if tot > 0 else math.nan
    Q = math.fsum(q[m])
    r['pop_share_lit_tv'] = math.fsum(q[m & lit]) / Q if Q > 0 else math.nan
    r.pop('primacy_pop_tv'), r.pop('sett_pw_gini_tv'), r.pop('sett_pw_theil_tv')    # spatial: set by ref()
    return r


def decomposition(Ru, Tu, Rz, Tz, zmap):
    """Within + between, from the unit and zone values and totals of ref() (term by term)."""
    out = {}
    for v in E.VIEWS:
        tu, tz = Tu[Tu.view == v].set_index('zone'), Tz[Tz.view == v].set_index('zone')
        for idx, Wc, Ac in (('theil', 'W', 'A'), ('mld_lit', 'Wl', 'Al')):
            wi, bt = [], []
            for j in range(len(tz)):
                us = np.flatnonzero(zmap == j)
                Wz, Az = tz.loc[j, Wc], tz.loc[j, Ac]
                if not (Wz > 0 and Az > 0):
                    wi.append(math.nan), bt.append(math.nan)
                    continue
                mu = Az / Wz
                a, b = [], []
                for u in us:
                    Wu, Au = tu.loc[u, Wc], tu.loc[u, Ac]
                    if not (Wu > 0 and Au > 0):
                        continue
                    s = Au / Az if idx == 'theil' else Wu / Wz
                    a.append(s * Ru.loc[u, f'{v}_{idx}'])
                    b.append(s * (math.log((Au / Wu) / mu) if idx == 'theil' else math.log(mu / (Au / Wu))))
                wi.append(math.fsum(a)), bt.append(math.fsum(b))
            out[f'{v}_{idx}_within'], out[f'{v}_{idx}_between'] = wi, bt
    return pd.DataFrame(out)


TOL = 1e-10          # relative, against max(|reference|, 1); Moran's I of Bolivia needs the engine's sums in blocks
                     # (inequality.gsum): one pass in pixel order drifted by up to 1.6e-10 in the dim months
TOL_IDENTITY = 1e-12


def _worst(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    miss = int((np.isnan(a) != np.isnan(b)).sum())
    ok = ~np.isnan(a) & ~np.isnan(b)
    return (float(np.max(np.abs(a[ok] - b[ok]) / np.maximum(np.abs(b[ok]), 1.0))) if ok.any() else 0.0), miss


def check(I, res, x_mean, x_pw, x_lit, land2d, levels=('unit', 'dept', 'nation'), pop_tv=None, tv=False):
    """Every inequality statistic of every zone against this module (TOL), the Gini of the small zones against
    all their pairs (TOL), the within/between parts rebuilt from this module's unit and zone values (TOL) and
    their sum against the total (TOL_IDENTITY). Returns ({key: worst}, [failures])."""
    worst, bad, refs = {}, [], {}
    for lev in levels:
        R, brute, T = ref(I, x_mean, x_pw, x_lit, land2d, lev, pop_tv=pop_tv, tv=tv)
        refs[lev] = (R, T)
        got = res[lev]
        for c in E.COLUMNS + (E.TV if tv else ()):
            w, miss = _worst(got[c], R[c])
            worst[f'{lev}:{c}'] = w
            if miss or not w <= TOL:
                bad.append(f'{lev} {c}: {w:.2e} (missing differs {miss})')
        bw = max((abs(b - e) for _, b, e in brute if not (np.isnan(b) and np.isnan(e))), default=0.0)
        worst[f'{lev}:gini_pairs'] = float(bw)
        if not bw <= TOL:
            bad.append(f'{lev} gini against all pairs: {bw:.2e}')
    for lev in [x for x in ('dept', 'nation') if x in levels]:
        if 'unit' not in refs:
            break
        D = decomposition(refs['unit'][0], refs['unit'][1], refs[lev][0], refs[lev][1], I.Z.zmap[lev])
        got = res[lev]
        for c in E.DECOMP:
            w, miss = _worst(got[c], D[c])
            worst[f'{lev}:{c}'] = w
            if miss or not w <= TOL:
                bad.append(f'{lev} {c} rebuilt: {w:.2e} (missing differs {miss})')
        for v in E.VIEWS:
            for idx in ('theil', 'mld_lit'):
                tot = got[f'{v}_{idx}'].to_numpy(float)
                e = np.abs(tot - got[f'{v}_{idx}_within'].to_numpy(float) - got[f'{v}_{idx}_between'].to_numpy(float))
                e = float(np.nanmax(e)) if (~np.isnan(e)).any() else 0.0
                worst[f'{lev}:{v}_{idx} within+between-total'] = e
                if not e <= TOL_IDENTITY:
                    bad.append(f'{lev} {v}_{idx}: within + between differs from the total by {e:.2e}')
    return worst, bad
