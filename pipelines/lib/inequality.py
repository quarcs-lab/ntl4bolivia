"""Inequality of light inside each zone (the 343 units, the 9 departments, Bolivia): the engine of the 2.2 statistics.

Three distributions of a zone's light. Each is a variable k over observations i with weights w_i; the amount of
an observation is a_i = w_i k_i, and A, W are the zone's totals (mean mu = A / W). x is a pixel's light, p its
WorldPop 2024 people.

    area     ntl_<i>       the zone's land pixels (not water, not salt), w = 1, k = x: how unevenly light covers
                           the land; a dark pixel counts as 0
    people   ntl_pw_<i>    the member pixels with people (p > 0), w = p, k = x: the light the zone's people live
                           under (each person gets the light of the pixel they live in)
    LPP      ntl_lpp_<i>   the member pixels with people, w = p, k = x / p: light per person, each pixel's light
                           shared among its residents (Mirza et al. 2021; Weidmann and Theunissen 2021). The
                           light of pixels with no people is left out (share_light_nopop says how much)

Indices <i> of each distribution (ties merged: equal values form one step of the Lorenz curve, so nothing depends
on the order of equal values):
    gini      1 - sum_g (w_g / W) (A_(g-1) + A_g) / A over the steps g in ascending k (A_g cumulative amount)
    cv        sqrt(sum w (k - mu)^2 / W) / mu                                 (area: ntl_cv of lib/zonal.py)
    theil     Theil T, GE(1): sum (a / A) ln(k / mu), 0 ln 0 = 0
    atk05     Atkinson, e = 0.5: 1 - (sum w sqrt(k) / W)^2 / mu
    hoover    Hoover (Robin Hood): sum w |k - mu| / (2 A), the share of the amount to move for equality
    top10     1 - L(0.90): the share of the amount held by the top tenth of the weight (L linear in a step)
    top1      1 - L(0.99)
    gini_lit, theil_lit, mld_lit
              the Gini, Theil T and mean log deviation (GE(0): ln mu - sum w ln k / W) over the LIT observations
              only: the pixels whose light in the source image is above the series' lit threshold (the intensive
              margin: inequality among the lit, whatever the share of dark)
The area view has no top10 (equal to 1 in most units: the brightest tenth of the land holds all its light) and its
gini and cv are lib/zonal.py's ntl_gini and ntl_cv; the LPP view has no cv (dominated by pixels with a fraction of
a person). Other statistics of a zone:
    ntl_nldi           Night Light Development Index (Elvidge et al. 2012): the member pixels with people or light,
                       from dimmest to brightest; one minus twice the area under the curve of cumulative people
                       (x axis) against cumulative light (ties merged). A concentration index of light against
                       people, not the Gini of one variable
    n_clusters_lit     clusters of lit land pixels, 8-connected inside the zone (settlements as the sensor sees them)
    primacy_light      the share of the zone's lit light in its brightest cluster (by summed light)
    primacy_pop        the share of the zone's people living in the pixels of that cluster; where clusters tie for
                       brightest (within 1e-12: light comes in steps, whole numbers in DMSP-like and hundredths in
                       the monthly images, so small clusters tie), the one of them with the most people
    moran_i            Moran's I of light over the zone's land pixels, queen contiguity (8 neighbours) inside the zone
    share_light_nopop  the share of the zone's light (all member pixels) in pixels with no people
Between settlements (the zone's lit clusters as its regions; missing with fewer than two, sett_zipf fewer than five):
    sett_gini          Gini of the settlements' light (each settlement once, its summed light): how unequal in size
    sett_theil         Theil T of the same
    sett_pw_gini       Gini of light per person across the settlements with people, each weighted by its people
                       (a settlement's light over its people): how unequal the settlements are per resident. The
                       people outside every lit settlement are not in it
    sett_pw_theil      Theil T of the same: sum_c (L_c / L) ln((L_c / P_c) / (L / P))
    sett_zipf          the Pareto exponent of the settlements' light: minus the slope of the least-squares line of
                       ln(rank - 1/2) on ln(light) (Gabaix and Ibragimov 2011), over five or more settlements;
                       1 is Zipf's law, below 1 the largest settlements hold more than Zipf's law says
Yearly people (annual datasets, 2015-2024; missing in other years): every statistic that weights by people again,
with each year's WorldPop instead of 2024's, suffix _tv (ntl_pw_<i>_tv, ntl_lpp_<i>_tv, ntl_nldi_tv,
share_light_nopop_tv, primacy_pop_tv, sett_pw_gini_tv, sett_pw_theil_tv), and pop_share_lit_tv, the share of the
people in lit pixels with that year's people. In 2024 each equals its fixed-weight statistic.
Departments and Bolivia also carry, for each view v, the Theil T and the MLD of the lit split into within + between
units (Shorrocks 1980):
    <v>_theil_within    = sum_u (A_u / A) T_u            <v>_theil_between   = sum_u (A_u / A) ln(mu_u / mu)
    <v>_mld_lit_within  = sum_u (W_u / W) MLD_u          <v>_mld_lit_between = sum_u (W_u / W) ln(mu / mu_u)
A zone with no light (or no weight) in a distribution has none of its indices (missing).

Reharmonized datasets: the area view and the spatial statistics read the image made with the link fitted on the
plain mean (x_mean), the people and LPP views and the NLDI the image made with the PW link (x_pw); which pixels are
lit is read from the source image (x_lit): a link rescales light, it does not change what the sensor detected.
Every index is unchanged when all of a unit's pixels are multiplied by one factor, so wherever a reharmonized image
is the source times one factor per unit, the reharmonized unit's statistics equal the original's.
"""
import numpy as np
from scipy import ndimage

VIEWS = ('ntl', 'ntl_pw', 'ntl_lpp')
INDICES = {
    'ntl': ('theil', 'atk05', 'hoover', 'top1', 'gini_lit', 'theil_lit', 'mld_lit'),
    'ntl_pw': ('gini', 'cv', 'theil', 'atk05', 'hoover', 'top10', 'top1', 'gini_lit', 'theil_lit', 'mld_lit'),
    'ntl_lpp': ('gini', 'theil', 'atk05', 'hoover', 'top10', 'top1', 'gini_lit', 'theil_lit', 'mld_lit'),
}
SETTLE = ('sett_gini', 'sett_theil', 'sett_pw_gini', 'sett_pw_theil', 'sett_zipf')
OTHER = ('ntl_nldi', 'n_clusters_lit', 'primacy_light', 'primacy_pop', 'moran_i', 'share_light_nopop') + SETTLE
COLUMNS = tuple(f'{v}_{i}' for v in VIEWS for i in INDICES[v]) + OTHER          # the 37 statistics of every year
TV_OF = tuple(f'ntl_pw_{i}' for i in INDICES['ntl_pw']) + tuple(f'ntl_lpp_{i}' for i in INDICES['ntl_lpp']) + (
    'ntl_nldi', 'share_light_nopop', 'primacy_pop', 'sett_pw_gini', 'sett_pw_theil')
TV = tuple(c + '_tv' for c in TV_OF) + ('pop_share_lit_tv',)                    # yearly people, 2015-2024
TV_YEARS = (2015, 2024)
ZIPF_MIN = 5
DECOMP = tuple(f'{v}_{i}_{p}' for v in VIEWS for i in ('theil', 'mld_lit') for p in ('within', 'between'))


def six_digits(df, cols):
    """A copy of `df` whose columns `cols` are text with 6 significant digits, empty where missing (the monthly
    columns new in 2.2, DECISIONS D39: the monthly panels stay under GitHub's 100 MB limit)."""
    out = df.copy()
    for c in cols:
        out[c] = ['' if np.isnan(x) else f'{x:.6g}' for x in out[c].to_numpy(float)]
    return out


def decomp_cols(stat_ids):
    """The within/between columns whose total is among `stat_ids` (a dataset's statistics, any iterable), in DECOMP's
    order."""
    ids = set(stat_ids)
    return [c for c in DECOMP if c.rsplit('_', 1)[0] in ids]
EIGHT = np.ones((3, 3), int)
TIE = 1e-12          # clusters within this of the brightest (relative) tie for brightest: primacy_pop takes the one
                     # with the most people (lib/inequality_ref.py rebuilds the sums in another order)


def _steps(z, k, *vals):
    """Sort by (zone, k) and merge ties: per step its zone, its key and the sum of each of `vals` over its pixels."""
    o = np.lexsort((k, z))
    zs, ks = z[o], k[o]
    new = np.ones(len(zs), bool)
    new[1:] = (zs[1:] != zs[:-1]) | (ks[1:] != ks[:-1])
    gid = np.cumsum(new) - 1
    return (zs[new], ks[new]) + tuple(np.bincount(gid, weights=v[o], minlength=int(new.sum())) for v in vals)


def _lorenz_at(cW, cA, W_, A_, Wt, At, t):
    i = min(int(np.searchsorted(cW, t * Wt, 'left')), len(cW) - 1)
    return (cA[i] - A_[i] + A_[i] * (t * Wt - (cW[i] - W_[i])) / W_[i]) / At


def distribution(z, nz, w, k, lit, want):
    """The indices `want` of the distribution of k (weights w > 0, k >= 0) in each zone; lit: the lit observations.
    Also returns the Theil T and lit MLD of each zone with its (W, A), for the decompositions."""
    if len(k) and not (k.min() >= 0):
        raise ValueError('negative light')
    out = {i: np.full(nz, np.nan) for i in want}
    parts = {'theil': np.full((nz, 3), np.nan), 'mld_lit': np.full((nz, 3), np.nan)}
    gz, gk, gw = _steps(z, k, w)
    start, end = np.searchsorted(gz, np.arange(nz), 'left'), np.searchsorted(gz, np.arange(nz), 'right')
    for j in range(nz):
        s, e = start[j], end[j]
        if e <= s:
            continue
        W_, K_ = gw[s:e], gk[s:e]
        A_ = W_ * K_
        Wt, At = W_.sum(), A_.sum()
        if not (Wt > 0 and At > 0):
            continue
        mu = At / Wt
        cA, cW = np.cumsum(A_), np.cumsum(W_)
        pos = A_ > 0
        T = np.sum(A_[pos] * np.log(K_[pos])) / At - np.log(mu)
        parts['theil'][j] = (T, Wt, At)
        if 'gini' in out:
            out['gini'][j] = 1 - np.sum(W_ * (2 * cA - A_)) / (Wt * At)
        if 'cv' in out:
            out['cv'][j] = np.sqrt(np.sum(W_ * (K_ - mu) ** 2) / Wt) / mu
        if 'theil' in out:
            out['theil'][j] = T
        if 'atk05' in out:
            out['atk05'][j] = 1 - (np.sum(W_ * np.sqrt(K_)) / Wt) ** 2 / mu
        if 'hoover' in out:
            out['hoover'][j] = np.sum(W_ * np.abs(K_ - mu)) / (2 * At)
        for name, t in (('top10', 0.9), ('top1', 0.99)):
            if name in out:
                out[name][j] = 1 - _lorenz_at(cW, cA, W_, A_, Wt, At, t)
    # the lit observations (k > 0 among them, so that logs exist)
    m = lit & (k > 0)
    gz, gk, gw = _steps(z[m], k[m], w[m])
    start, end = np.searchsorted(gz, np.arange(nz), 'left'), np.searchsorted(gz, np.arange(nz), 'right')
    for j in range(nz):
        s, e = start[j], end[j]
        if e <= s:
            continue
        W_, K_ = gw[s:e], gk[s:e]
        A_ = W_ * K_
        Wt, At = W_.sum(), A_.sum()
        mu = At / Wt
        lk = np.log(K_)
        mld = np.log(mu) - np.sum(W_ * lk) / Wt
        parts['mld_lit'][j] = (mld, Wt, At)
        if 'mld_lit' in out:
            out['mld_lit'][j] = mld
        if 'theil_lit' in out:
            out['theil_lit'][j] = np.sum(A_ * lk) / At - np.log(mu)
        if 'gini_lit' in out:
            out['gini_lit'][j] = 1 - np.sum(W_ * (2 * np.cumsum(A_) - A_)) / (Wt * At)
    return out, parts


def nldi(z, nz, p, x):
    gz, _, gp, gx = _steps(z, x, p, x)          # steps in ascending light: their people and their light
    start, end = np.searchsorted(gz, np.arange(nz), 'left'), np.searchsorted(gz, np.arange(nz), 'right')
    g = np.full(nz, np.nan)
    for j in range(nz):
        W_, A_ = gp[start[j]:end[j]], gx[start[j]:end[j]]
        Wt, At = W_.sum(), A_.sum()
        if Wt > 0 and At > 0:
            g[j] = 1 - np.sum(W_ * (2 * np.cumsum(A_) - A_)) / (Wt * At)
    return g


def _gini_sorted(w, a):
    """Gini of observations sorted by value (a / w), weights w, amounts a (ties need no merging: within a tie the
    Lorenz curve is one straight line)."""
    return 1 - np.sum(w * (2 * np.cumsum(a) - a)) / (w.sum() * a.sum())


def settlements(s, sw, pcs):
    """The between-settlement statistics of one zone: s the settlements' light (area image), sw their light in the
    people image, pcs {suffix: their people}."""
    out = {}
    n = len(s)
    if n >= 2 and s.sum() > 0:
        o = np.argsort(s, kind='stable')
        out['sett_gini'] = _gini_sorted(np.ones(n), s[o])
        pos = s > 0
        out['sett_theil'] = np.sum(s[pos] * np.log(s[pos] / s.mean())) / s.sum()
        if pos.sum() >= ZIPF_MIN:
            v = np.log(np.sort(s[pos])[::-1])
            r = np.log(np.arange(1, int(pos.sum()) + 1) - 0.5)
            vc = v - v.mean()
            out['sett_zipf'] = -np.sum(vc * (r - r.mean())) / np.sum(vc * vc) if np.sum(vc * vc) > 0 else np.nan
    for sfx, pc in pcs.items():
        hp = pc > 0
        if hp.sum() >= 2 and sw[hp].sum() > 0:
            w, a = pc[hp], sw[hp]
            o = np.argsort(a / w, kind='stable')
            out[f'sett_pw_gini{sfx}'] = _gini_sorted(w[o], a[o])
            ybar = a.sum() / w.sum()
            pa = a > 0
            out[f'sett_pw_theil{sfx}'] = np.sum(a[pa] * np.log((a[pa] / w[pa]) / ybar)) / a.sum()
    return out


def gsum(z, w, nz, block=4096):
    """Per-zone sums of the weights w of observations in zones z, added block by block (4,096 observations), then the
    blocks' sums: one np.bincount adds in pixel order, and over Bolivia's 20 million neighbour pairs, most of them the
    same small product of two dark pixels, its rounding drifts by up to 2e-10 (Moran's I of the dim months); in blocks
    every zone's Moran's I stays within 2e-13 of an exact sum (math.fsum)."""
    n = len(z)
    if n <= block:
        return np.bincount(z, weights=w, minlength=nz)
    nb = -(-n // block)
    key = (np.arange(n, dtype=np.int64) // block) * nz + z
    return np.bincount(key, weights=w, minlength=nb * nz).reshape(nb, nz).sum(axis=0)


def spatial(zr, nz, xm, xw, lit, land, pops):
    """Clusters (settlements), primacy, the between-settlement statistics and Moran's I. zr: the zone of each pixel
    (-1 outside); xm the area image, xw the people image; lit the lit land pixels (2-D booleans); land the land
    pixels; pops {suffix: people per pixel} ('' = WorldPop 2024; '_tv' = the year's)."""
    cols = ['n_clusters_lit', 'primacy_light', 'moran_i', 'sett_gini', 'sett_theil', 'sett_zipf'] + [
        f'{c}{s}' for s in pops for c in ('primacy_pop', 'sett_pw_gini', 'sett_pw_theil')]
    out = {c: np.full(nz, np.nan) for c in cols}
    objs = ndimage.find_objects(zr + 1, max_label=nz)
    for j, sl in enumerate(objs):
        if sl is None:
            continue
        inz = zr[sl] == j
        lab, n = ndimage.label(lit[sl] & land[sl] & inz, structure=EIGHT)
        out['n_clusters_lit'][j] = n
        P = {sfx: pop[sl][inz].sum() for sfx, pop in pops.items()}
        if n:
            idx = np.arange(1, n + 1)
            s = ndimage.sum_labels(xm[sl], lab, idx)
            top = int(np.argmax(s))
            tied = np.flatnonzero(s >= s[top] * (1 - TIE))          # the brightest, and any cluster tied with it
            out['primacy_light'][j] = s[top] / s.sum() if s.sum() > 0 else np.nan
            for sfx, pop in pops.items():
                out[f'primacy_pop{sfx}'][j] = max(pop[sl][lab == k + 1].sum() for k in tied) / P[sfx] if P[sfx] > 0 else np.nan
            sw = s if xw is xm else ndimage.sum_labels(xw[sl], lab, idx)
            pcs = {sfx: ndimage.sum_labels(pop[sl], lab, idx) for sfx, pop in pops.items()}
            for c, v in settlements(s, sw, pcs).items():
                out[c][j] = v
        else:
            for sfx in pops:
                if P[sfx] > 0:
                    out[f'primacy_pop{sfx}'][j] = 0.0
    ok = land & (zr >= 0)
    zf, okf = zr.ravel(), ok.ravel()
    n = np.bincount(zf[okf], minlength=nz)
    s = gsum(zf[okf], xm.ravel()[okf], nz)
    with np.errstate(invalid='ignore', divide='ignore'):
        mean = s / n
    dev = np.zeros(xm.shape)
    dev[ok] = xm[ok] - mean[zr[ok]]
    ss = gsum(zf[okf], dev.ravel()[okf] ** 2, nz)
    cross, S0 = np.zeros(nz), np.zeros(nz)
    H, Wd = xm.shape
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):       # each unordered neighbour pair once
        a = (slice(0, H - dr), slice(max(0, -dc), Wd - max(0, dc)))
        b = (slice(dr, H), slice(max(0, dc), Wd + min(0, dc)))
        both = ok[a] & ok[b] & (zr[a] == zr[b])
        zz = zr[a][both]
        cross += 2 * gsum(zz, dev[a][both] * dev[b][both], nz)
        S0 += 2 * np.bincount(zz, minlength=nz)
    with np.errstate(invalid='ignore', divide='ignore'):
        out['moran_i'] = np.where((S0 > 0) & (ss > 0), (n / S0) * cross / ss, np.nan)
    return out


class Inequality:
    """The inequality statistics of one series' images, per zone level, on lib/zonal.py's members and zones."""

    def __init__(self, Z, shape, pop2d):
        self.Z, self.shape, self.pop2d = Z, shape, pop2d
        self.thr = Z.lit['lit']
        self._zr = {}

    def zone_raster(self, lev):
        if lev not in self._zr:
            zr = np.full(self.shape[0] * self.shape[1], -1, np.int64)
            zr[self.Z.f] = self.Z.zmap[lev][self.Z.u]
            self._zr[lev] = zr.reshape(self.shape)
        return self._zr[lev]

    def year(self, land2d, x_mean, x_pw, x_lit, levels, tv=False, pop_tv=None):
        """{level: {column: array}}: the 37 statistics, the decompositions at department and Bolivia level and, with
        tv, the yearly-people statistics (TV): computed from pop_tv (the year's people per pixel, 2015-2024) or, when
        pop_tv is None (another year), missing."""
        Z = self.Z
        f, p = Z.f, Z.p
        keep = land2d.ravel()[f]
        vm, vw, vl = x_mean.ravel()[f], x_pw.ravel()[f], x_lit.ravel()[f]
        hp = p > 0
        lit_all = vl > self.thr
        lit2d = x_lit > self.thr
        order = ['unit'] + [l for l in ('dept', 'nation') if l in levels]     # units first: the decompositions use them
        res, parts_of = {}, {}
        for lev in order:
            zu = Z.zmap[lev][Z.u]
            nz = len(Z.labels[lev])
            out, parts = {}, {}
            for v, (zz, w, k, lit) in {
                'ntl': (zu[keep], np.ones(int(keep.sum())), vm[keep], lit_all[keep]),
                'ntl_pw': (zu[hp], p[hp], vw[hp], lit_all[hp]),
                'ntl_lpp': (zu[hp], p[hp], vw[hp] / p[hp], lit_all[hp]),
            }.items():
                o, parts[v] = distribution(zz, nz, w, k, lit, INDICES[v])
                out.update({f'{v}_{i}': o[i] for i in INDICES[v]})
            hn = hp | (vw > 0)
            out['ntl_nldi'] = nldi(zu[hn], nz, p[hn], vw[hn])
            pops = {'': self.pop2d, '_tv': pop_tv} if (tv and pop_tv is not None) else {'': self.pop2d}
            out.update(spatial(self.zone_raster(lev), nz, x_mean, x_pw, lit2d, land2d, pops))
            tot = np.bincount(zu, weights=vw, minlength=nz)
            with np.errstate(invalid='ignore', divide='ignore'):
                out['share_light_nopop'] = np.where(tot > 0, 1 - np.bincount(zu[hp], weights=vw[hp], minlength=nz) / tot, np.nan)
            if tv:
                out.update(self.yearly_people(zu, nz, vw, lit_all, tot, pop_tv))
            parts_of[lev] = parts
            if lev != 'unit':
                out.update(self.decompose(lev, parts, parts_of['unit'], nz))
            if lev in levels:
                res[lev] = out
        return res

    def yearly_people(self, zu, nz, vw, lit_all, tot, pop_tv):
        """The statistics that weight by people, with the year's people (pop_tv: per pixel; None: all missing), except
        the spatial ones (spatial() adds them)."""
        out = {c: np.full(nz, np.nan) for c in TV if c not in ('primacy_pop_tv', 'sett_pw_gini_tv', 'sett_pw_theil_tv')}
        if pop_tv is None:
            return {**out, **{c: np.full(nz, np.nan) for c in ('primacy_pop_tv', 'sett_pw_gini_tv', 'sett_pw_theil_tv')}}
        q = pop_tv.ravel()[self.Z.f]
        hq = q > 0
        for v, k in (('ntl_pw', vw[hq]), ('ntl_lpp', vw[hq] / q[hq])):
            o, _ = distribution(zu[hq], nz, q[hq], k, lit_all[hq], INDICES[v])
            out.update({f'{v}_{i}_tv': o[i] for i in INDICES[v]})
        hn = hq | (vw > 0)
        out['ntl_nldi_tv'] = nldi(zu[hn], nz, q[hn], vw[hn])
        Q = np.bincount(zu, weights=q, minlength=nz)
        with np.errstate(invalid='ignore', divide='ignore'):
            out['share_light_nopop_tv'] = np.where(tot > 0, 1 - np.bincount(zu[hq], weights=vw[hq], minlength=nz) / tot, np.nan)
            out['pop_share_lit_tv'] = np.where(Q > 0, np.bincount(zu, weights=q * lit_all, minlength=nz) / Q, np.nan)
        return out

    def decompose(self, lev, parts, unit_parts, nz):
        zmap = self.Z.zmap[lev]
        out = {}
        for v in VIEWS:
            for idx in ('theil', 'mld_lit'):
                tu, Wu, Au = unit_parts[v][idx].T
                tz, Wz, Az = parts[v][idx].T
                ok = ~np.isnan(tu)
                with np.errstate(invalid='ignore', divide='ignore'):
                    s = np.where(ok, (Au / Az[zmap]) if idx == 'theil' else (Wu / Wz[zmap]), 0)
                    lr = np.where(ok, np.log((Au / Wu) / (Az[zmap] / Wz[zmap])), 0)
                    wi = np.bincount(zmap, weights=np.where(ok, s * tu, 0), minlength=nz)
                    bt = np.bincount(zmap, weights=np.where(ok, s * (lr if idx == 'theil' else -lr), 0), minlength=nz)
                out[f'{v}_{idx}_within'] = np.where(np.isnan(tz), np.nan, wi)
                out[f'{v}_{idx}_between'] = np.where(np.isnan(tz), np.nan, bt)
        return out
