"""Step 2: the January 2017 step inside the VIIRS era.

In January 2017 the VIIRS input of the VIIRS-like series changes upstream (QUALITY L25). The data
show an additive offset and a rising floor, which are corrected here, and possibly a mask change,
which is tested for at the municipal level:

(a) an ADDITIVE OFFSET on pixels that were already lit. Pixel model, full VIIRS years:
        V[p,t] = a[p] + b[p] (t - tbar) + c[p] 1[t >= 2017] + e[p,t]
    To avoid regression to the mean, pixels are classed by brightness B = mean(V 2013, V 2015)
    and c[p] is fitted on the even years 2014..2024 only (split-year estimation). A placebo fit
    (class by 2013, fit 2014..2024 with dummies at 2015, 2017 and 2020) shows in which brightness
    bins the trend model identifies a step: those whose placebo shifts at 2015 and 2020 are both
    within +-0.05 nW ("identification bins"). The offset c0 is the median of c[p] over the
    identification bins. It is checked out of sample on department-stratified halves of units.
    Correction: V'[p,t] = max(V[p,t] - c0, 0) for t >= 2017 where V > 0.

(b) a COMMON FLOOR. Even after (a) the smallest values that VIIRS reports rise through the era
    (EOG's background masking). F is the smallest 0.01-nW value at or above every year's 0.1 %
    quantile of positive V'. V* = V' with values below F set to 0, in every VIIRS year.

(c) a MUNICIPAL CHECK for a remaining step (diagnostic; not applied). From 2017 more faint pixels
    pass the upstream background mask, and which ones are artefacts cannot be told pixel by pixel.
    The residual step is therefore looked for on municipal totals S*[i,t] = sum_p f[i,p] V*[p,t]:
        ln S*[i,t] = a[i] + b[i] (t - tbar) + k[i] 1[t >= 2017] + e[i,t],   t = 2013..2024
    by brightness fifth Q (fifths of the unit's 2011 ntl_pw_mean, as the published panel's SEAM
    claims; a pre-VIIRS measure, so its noise is independent of these years). kappa_Q = median
    k[i] in the fifth, with placebo dummies at 2015 and 2020. Rule (DECISIONS H07): a municipal
    correction is applied only if some |kappa_Q| exceeds the placebo band, the largest absolute
    placebo median over all fifths. It did not (kappa_Q within +-0.05, band 0.127), so none is applied.

Outputs: work/vstar/vstar_{year}.tif (2012-2024); outputs/validation/s2_step2017.json.
"""
import numpy as np
import pandas as pd

from common import (FLOOR, LIT, SEED, STEP_YEAR, VIIRS, WORK, Zonal, panel, read, record, viirs_path,
                    write_cog)

Z = Zonal()
FULL = [y for y in VIIRS if y != 2012]                     # 2013..2024 (2012 is a partial year)
EVEN = [y for y in FULL if y % 2 == 0]
ODD_PRE = [2013, 2015]
EDGES = [0.05, 0.1, 0.2, 0.4, 1, 2, 5, 10, 30, np.inf]
PLACEBO_TOL = 0.05                                          # nW

# ---- pixels inside Bolivia that are positive in some VIIRS year --------------------------------
V = {y: read(viirs_path(y)) for y in VIIRS}
shape = V[2013].shape
dom = Z.mask.reshape(shape) & np.any([V[y] > 0 for y in VIIRS], axis=0)
idx = np.flatnonzero(dom)
Y = np.stack([V[y].ravel()[idx] for y in FULL], axis=1)
B = np.mean([V[y].ravel()[idx] for y in ODD_PRE], axis=0)
print(f'domain: {idx.size:,} pixels positive in some VIIRS year')

uid_of = np.full(Z.mask.size, -1, int)
order = np.argsort(Z.frac)
uid_of[Z.pix[order]] = Z.uid[order]                         # each pixel's main unit
pan = panel()
dept = pan[pan.year == 2013].set_index('geo_id').dept.reindex(Z.geo_id).values
rng = np.random.default_rng(SEED)
half = np.zeros(Z.n, int)
for d in np.unique(dept):
    ids = np.flatnonzero(dept == d); rng.shuffle(ids); half[ids[len(ids) // 2:]] = 1
px_half = half[uid_of[idx]]


def coefs(Ysub, years, breaks):
    """Per-row OLS on [1, t - tbar, 1[t >= b] for b in breaks]; returns the break coefficients."""
    t = np.array(years, float)
    X = np.stack([np.ones_like(t), t - t.mean()] + [(t >= b).astype(float) for b in breaks], axis=1)
    return (Ysub @ np.linalg.pinv(X).T)[:, 2:]


def bins(c, Bv, sel):
    out, lo = [], 0.0
    for hi in EDGES:
        k = sel & (Bv < hi) & ((Bv >= lo) if lo > 0 else True)
        out.append(dict(lo=lo, hi=hi, n=int(k.sum()), c_median=float(np.median(c[k])) if k.any() else None))
        lo = hi
    return out


# ---- (a) the additive offset ----------------------------------------------------------------------
c_even = coefs(Y[:, [FULL.index(y) for y in EVEN]], EVEN, [STEP_YEAR])[:, 0]
c_naive = coefs(Y, FULL, [STEP_YEAR])[:, 0]
B_all = Y[:, :4].mean(axis=1)                               # mean 2013-2016, for the naive table
PL = FULL[1:]
cp = coefs(Y[:, 1:], PL, [2015, STEP_YEAR, 2020])
allp = np.ones(idx.size, bool)
tab = dict(split_year=bins(c_even, B, allp), naive=bins(c_naive, B_all, allp),
           placebo_2015=bins(cp[:, 0], Y[:, 0], allp), placebo_2017=bins(cp[:, 1], Y[:, 0], allp),
           placebo_2020=bins(cp[:, 2], Y[:, 0], allp))
ident = [i for i in range(1, len(EDGES))                     # lit bins only (B >= 0.05)
         if abs(tab['placebo_2015'][i]['c_median']) <= PLACEBO_TOL and abs(tab['placebo_2020'][i]['c_median']) <= PLACEBO_TOL]
lo_id, hi_id = tab['split_year'][ident[0]]['lo'], tab['split_year'][ident[-1]]['hi']
in_id = (B >= lo_id) & (B < hi_id)
c0 = float(np.median(c_even[in_id]))
cross = {}
for est, ho in ((0, 1), (1, 0)):
    ce = float(np.median(c_even[in_id & (px_half == est)]))
    Yc = Y.copy(); post = np.array(FULL) >= STEP_YEAR
    Yc[:, post] = np.where(Y[:, post] > 0, np.maximum(Y[:, post] - ce, 0), 0)
    r = coefs(Yc[:, [FULL.index(y) for y in EVEN]], EVEN, [STEP_YEAR])[:, 0]
    cross[f'half{est}_to_half{ho}'] = dict(c0=ce, residual_median_identification_bins=float(np.median(r[in_id & (px_half == ho)])))
dim = in_id
region = {d: float(np.median(c_even[dim & (dept[uid_of[idx]] == d)])) for d in np.unique(dept)}
print(f'offset c0 = {c0:+.4f} nW from {in_id.sum():,} pixels with B in [{lo_id}, {hi_id}) (bins {ident})')
for k, v in cross.items():
    print(f"  cross-fit {k}: c0 {v['c0']:+.4f}, residual {v['residual_median_identification_bins']:+.4f}")

# ---- (b) the common floor -------------------------------------------------------------------------
Vp, floors = {}, {}
for y in VIIRS:
    x = V[y]
    if y >= STEP_YEAR:
        x = np.where(x > 0, np.maximum(x - c0, 0), 0.0)
    Vp[y] = x
    pos = x[(x > 0) & Z.mask.reshape(shape)]
    floors[y] = dict(min_positive=float(pos.min()), q001=float(np.quantile(pos, 0.001)), q01=float(np.quantile(pos, 0.01)))
F = max(FLOOR, float(np.ceil(max(v['q001'] for v in floors.values()) * 100 - 1e-9) / 100))
VS, lost = {}, {}
for y in VIIRS:
    x = np.where(Vp[y] < F, 0.0, Vp[y])
    lost[y] = float(1 - Z.sum(x).sum() / Z.sum(Vp[y]).sum())
    VS[y] = x
    write_cog(WORK / 'vstar' / f'vstar_{y}.tif', x, dict(
        year=y, units='nW/cm2/sr', series='VIIRS era of the VIIRS-like series, January-2017 offset removed, common floor',
        method=f'V - {c0:.4f} for t >= {STEP_YEAR} where V > 0; then values < {F} set to 0', source=viirs_path(y).name))
print(f'common floor F = {F} nW; light below it, share of each year\'s total:', {y: round(v, 4) for y, v in lost.items()})

# ---- (c) the mask change, municipal --------------------------------------------------------------------
q11 = pan[pan.year == 2011].set_index('geo_id').ntl_pw_mean.reindex(Z.geo_id)
Q = pd.qcut(q11.rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int).values
S = pd.DataFrame({y: Z.sum(VS[y]) for y in FULL}, index=Z.geo_id)
Sraw = pd.DataFrame({y: Z.sum(V[y]) for y in FULL}, index=Z.geo_id)
ok = (S > 0).all(axis=1).values
L = np.log(S.where(S > 0)).values
k_unit = np.full(Z.n, np.nan); k_unit[ok] = coefs(L[ok], FULL, [STEP_YEAR])[:, 0]
pk = np.full((Z.n, 3), np.nan); pk[ok] = coefs(L[ok], FULL, [2015, STEP_YEAR, 2020])
kappa = {q: float(np.nanmedian(k_unit[Q == q])) for q in range(1, 6)}
placebo_units = {q: dict(d2015=float(np.nanmedian(pk[Q == q, 0])), d2017=float(np.nanmedian(pk[Q == q, 1])),
                         d2020=float(np.nanmedian(pk[Q == q, 2])), n=int((ok & (Q == q)).sum())) for q in range(1, 6)}


def fifth_changes(Sdf):
    Lg = np.log(Sdf.where(Sdf > 0))
    return {f'{a}-{b}': {int(k): float(v) for k, v in (Lg[b] - Lg[a]).groupby(Q).median().items()}
            for a, b in zip(FULL[:-1], FULL[1:])}


def fifth_test(ch):
    out = {}
    for q in range(1, 6):
        typ = [v[q] for k, v in ch.items() if k != '2016-2017']
        out[q] = dict(change_2016_2017=ch['2016-2017'][q], typical_min=min(typ), typical_max=max(typ),
                      typical_median=float(np.median(typ)), passed=bool(min(typ) <= ch['2016-2017'][q] <= max(typ)))
    return out


placebo_band = max(max(abs(v['d2015']), abs(v['d2020'])) for v in placebo_units.values())   # noise band, all fifths
identified = any(abs(kappa[q]) > placebo_band for q in range(1, 6))
tests = dict(raw=fifth_test(fifth_changes(Sraw)), corrected=fifth_test(fifth_changes(S)))

lit = {}
for name, src in (('raw', V), ('corrected', VS)):
    n = pd.Series({y: Z.count(src[y] > LIT).sum() for y in FULL})
    lit[name] = dict(change_2016_2017=float(np.log(n[2017] / n[2016])),
                     typical=[float(np.log(n[b] / n[a])) for a, b in zip(FULL[:-1], FULL[1:]) if a != 2016])

res = dict(domain_pixels=int(idx.size), years_fit_offset=EVEN, years_class=ODD_PRE, placebo_tolerance_nw=PLACEBO_TOL,
           bins=tab, identification_bins=dict(index=ident, lo=lo_id, hi=hi_id, n_pixels=int(in_id.sum())),
           c0=c0, c0_cross_fitted=cross, c_dim_by_department=region,
           floors_after_offset=floors, common_floor=F, light_below_floor_share=lost,
           kappa=kappa, kappa_unit_n=int(ok.sum()), kappa_placebo=placebo_units, kappa_placebo_band=placebo_band, kappa_identified=identified,
           fifth_tests=tests, national_lit_pixels=lit,
           national_total=dict(raw={y: float(Sraw[y].sum()) for y in FULL}, corrected={y: float(S[y].sum()) for y in FULL}))
record('s2_step2017', res, inputs=[viirs_path(y) for y in VIIRS])

print('kappa by fifth:', {q: round(v, 3) for q, v in kappa.items()})
print('unit placebo (2015 / 2017 / 2020):', {q: (round(v['d2015'], 3), round(v['d2017'], 3), round(v['d2020'], 3)) for q, v in placebo_units.items()})
for name, t in tests.items():
    print(f'{name:>17}:', ' '.join(f"Q{q} {v['change_2016_2017']:+.2f}[{v['typical_min']:+.2f},{v['typical_max']:+.2f}]{'' if v['passed'] else 'x'}" for q, v in t.items()))
print(f'municipal step identified (H07): {identified} (band {placebo_band:.3f})')
print('national lit pixels 2016-17:', {k: round(v['change_2016_2017'], 3) for k, v in lit.items()},
      'typical', [round(min(lit['corrected']['typical']), 3), round(max(lit['corrected']['typical']), 3)])
