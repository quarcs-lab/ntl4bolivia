"""Step 0: diagnosis of the DMSP-like series (METHODS section 2). Needs step 1's weights.

(a) pixels: lit share, total and the light above DN 63 by year, 2008-2016;
(b) agreement of lit pixels (Jaccard) and of log DN (r) for pairs of years across and inside the
    eras, and DMSP-like against the VIIRS-like series' VIIRS era (averaged to 30");
(c) the municipal change by brightness fifth, for total light S and the population-weighted mean PW,
    one-year windows 2010->2011 ... 2016->2017;
(d) the 2009 gap: light at DN >= 55 by year, and the fifth changes around 2009;
(e) the derived era's January 2017 change: fifth one-year changes 2014-2024, the per-unit step
    statistic kappa with placebo steps (the VIIRS-like product's rule, DECISIONS M04) and the
    national count of lit pixels;
(f) DMSP's year-to-year noise by fifth (exploratory: centres 2005-2012; the pre-registered
    estimate is made in step 4).

Output: outputs/validation/s0_diagnose.json
"""
import numpy as np
import pandas as pd

from common import PW, YEARS, Zonal, dmsp_path, fifths, on_dmsp_grid, read, record, viirs_path

Z = Zonal(); P = PW(); M = Z.mask
Q = pd.Series(fifths(Z.geo_id), index=Z.geo_id)
D = {y: read(dmsp_path(y)) for y in YEARS}
ins = lambda a: a.ravel()[M]

# (a) pixels -----------------------------------------------------------------------------------------
pixels = {}
for y in range(2005, 2017):
    a = ins(D[y])
    pixels[y] = dict(lit_share=float((a > 0).mean()), total=float(a.sum()), share_above_63=float(a[a > 63].sum() / a.sum()),
                     n_ge_55=int((a >= 55).sum()), share_ge_55=float(a[a >= 55].sum() / a.sum()), max_dn=float(a.max()),
                     median_lit=float(np.median(a[a > 0])))


# (b) agreement ----------------------------------------------------------------------------------------
def agree(a, b):
    x, z = ins(a), ins(b)
    return dict(r_log=float(np.corrcoef(np.log(x + 1), np.log(z + 1))[0, 1]),
                jaccard=float(((x > 0) & (z > 0)).sum() / ((x > 0) | (z > 0)).sum()))


agreement = {f'{a}-{b}': agree(D[a], D[b]) for a, b in ((2011, 2013), (2012, 2013), (2013, 2014), (2014, 2015), (2014, 2016))}
vs_viirs = {}
for y in (2012, 2013, 2014, 2015):
    v = ins(on_dmsp_grid(viirs_path(y)))
    vs_viirs[y] = float(np.corrcoef(np.log(ins(D[y]) + 1), np.log(v + 0.05))[0, 1])

# (c) municipal changes by fifth --------------------------------------------------------------------------
S = pd.DataFrame({y: Z.sum(D[y]) for y in YEARS}, index=Z.geo_id)
PWm = pd.DataFrame({y: P.mean(D[y]) for y in YEARS}, index=Z.geo_id)
lg = lambda df: np.log(df.where(df > 0))


def fifth_changes(X, a, b):
    L = lg(X); d = L[b] - L[a]
    return {int(q): dict(median=float(g.median()) if g.notna().sum() else None, n=int(g.notna().sum()))
            for q, g in d.groupby(Q)}


windows = [(a, a + 1) for a in range(2010, 2017)]
municipal = {name: {f'{a}-{b}': fifth_changes(X, a, b) for a, b in windows} for name, X in (('S', S), ('PW', PWm))}
dark = {y: {int(q): int(v) for q, v in (S[y] == 0).groupby(Q).sum().items()} for y in (2013, 2014)}

# (d) 2009 ------------------------------------------------------------------------------------------------
gap2009 = dict(fifth_changes={f'{a}-{b}': fifth_changes(S, a, b) for a, b in ((2007, 2008), (2008, 2009), (2009, 2010), (2008, 2010))},
               national_log_change={f'{y}-{y + 1}': float(np.log(S[y + 1].sum() / S[y].sum())) for y in range(2005, 2013)})

# (e) the derived era's 2017 change ---------------------------------------------------------------------
FULL = list(range(2014, 2025))


def coefs(Ys, years, breaks):
    t = np.array(years, float)
    X = np.stack([np.ones_like(t), t - t.mean()] + [(t >= b).astype(float) for b in breaks], axis=1)
    return (Ys @ np.linalg.pinv(X).T)[:, 2:]


def kappa(X):
    Xs = X[FULL]
    ok = (Xs > 0).all(axis=1).values
    L = np.log(Xs.where(Xs > 0)).values
    k = np.full(len(Xs), np.nan); k[ok] = coefs(L[ok], FULL, [2017])[:, 0]
    pk = np.full((len(Xs), 3), np.nan); pk[ok] = coefs(L[ok], FULL, [2015, 2017, 2020])
    out = {}
    for q in range(1, 6):
        m = (Q.values == q) & ok
        out[q] = dict(n=int(m.sum()), kappa=float(np.median(k[m])) if m.any() else None,
                      placebo_2015=float(np.median(pk[m, 0])) if m.any() else None,
                      placebo_2020=float(np.median(pk[m, 2])) if m.any() else None)
    big = [q for q in out if out[q]['n'] >= 10]
    band = max(max(abs(out[q]['placebo_2015']), abs(out[q]['placebo_2020'])) for q in big)
    return dict(by_fifth=out, band_fifths_n_ge_10=band,
                identified=any(abs(out[q]['kappa']) > band for q in big))


step2017 = {}
for name, X in (('S', S), ('PW', PWm)):
    L = lg(X)
    step2017[name] = dict(one_year={f'{a}-{a + 1}': {int(q): float(v) for q, v in (L[a + 1] - L[a]).groupby(Q).median().items()}
                                    for a in range(2014, 2024)}, kappa=kappa(X))
lit = {y: int((ins(D[y]) > 0).sum()) for y in FULL}
step2017['national_lit_pixels_log_change'] = {f'{a}-{a + 1}': float(np.log(lit[a + 1] / lit[a])) for a in range(2014, 2024)}


# (f) DMSP noise by fifth (exploratory window) ------------------------------------------------------------
def noise(X, centres):
    L = lg(X)
    e = pd.concat([L[t] - (L[t - 1] + L[t + 1]) / 2 for t in centres], axis=1)
    out = {}
    for q in range(1, 6):
        v = e[Q == q].stack().dropna()
        out[q] = dict(n=int(len(v)), sigma=float(1.4826 * (v - v.median()).abs().median() / np.sqrt(1.5)) if len(v) >= 10 else None)
    return out


noise_expl = {name: noise(X, range(2005, 2013)) for name, X in (('S', S), ('PW', PWm))}

res = dict(pixels=pixels, agreement=agreement, dmsp_vs_viirs_r_log=vs_viirs, municipal_by_fifth=municipal,
           dark_units_by_fifth=dark, gap_2009=gap2009, derived_2017=step2017, dmsp_noise_exploratory=noise_expl)
record('s0_diagnose', res)
print('Jaccard:', {k: round(v['jaccard'], 3) for k, v in agreement.items()})
print('seam 2013->2014, S by fifth:', {q: (None if v['median'] is None else round(v['median'], 2), v['n']) for q, v in municipal['S']['2013-2014'].items()})
print('seam 2013->2014, PW by fifth:', {q: (None if v['median'] is None else round(v['median'], 2), v['n']) for q, v in municipal['PW']['2013-2014'].items()})
print('kappa S:', {q: (v['n'], None if v['kappa'] is None else round(v['kappa'], 3)) for q, v in step2017['S']['kappa']['by_fifth'].items()},
      'band', round(step2017['S']['kappa']['band_fifths_n_ge_10'], 3))
print('kappa PW:', {q: (v['n'], None if v['kappa'] is None else round(v['kappa'], 3)) for q, v in step2017['PW']['kappa']['by_fifth'].items()},
      'band', round(step2017['PW']['kappa']['band_fifths_n_ge_10'], 3))
