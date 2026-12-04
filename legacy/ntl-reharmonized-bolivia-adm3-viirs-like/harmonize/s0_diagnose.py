"""Step 0: diagnose the seam (read-only; no product is written).

The numbers of METHODS.md section 2. They were first computed in exploratory scripts before the
method was designed and before PREREGISTRATION.md was written; this script recomputes them in one
place, with the step-1 national mask and the step-1 zonal weights, so that each figure quoted in
the methods text has a recorded source. Requires step 1 (work/zonal_weights_15s.npz).

  (a) pixel statistics inside Bolivia: lit shares (> 0.4 nW), totals, lit-pixel quantiles;
  (b) pixel agreement between years: r of ln(x + 0.1) and the Jaccard overlap of lit pixels,
      for pairs inside each era and across the 2011 -> 2012/2013 seam;
  (c) the reconstruction (2011) against VIIRS (2013) blurred by a Gaussian: how much of the
      disagreement is spatial blur;
  (d) calibration curves: pixels binned by VIIRS 2013, median reconstruction 2011, and the reverse;
  (e) what DMSP sees: DMSP-like 2013 (resampled to the 15" grid by area average) by VIIRS 2013 bin;
  (f) the municipal seam by brightness fifth, 2011 -> 2012 and 2011 -> 2013 (published panel
      weights; fifths as in claims SEAM-02/04).

Output: outputs/validation/s0_diagnose.json.
"""
import numpy as np
import pandas as pd

from common import LIT, WORK, Zonal, blur, dmsp_on_viirs_grid, dmsp_path, fifths, panel, read, record, viirs_path

Z = Zonal()
M = Z.mask
pan = panel()
Q = fifths(pan, Z.geo_id)
YRS = (2009, 2010, 2011, 2012, 2013, 2014, 2015, 2016, 2017)
V = {y: read(viirs_path(y)) for y in YRS}
inside = lambda a: a.ravel()[M]
lg = lambda a: np.log(a + 0.1)

# (a) pixel statistics
pix = {}
for y in YRS:
    a = inside(V[y]); lit = a[a > LIT]
    pix[y] = dict(lit_share=float((a > LIT).mean()), above_005_share=float((a > 0.05).mean()), total=float(a.sum()),
                  lit_median=float(np.median(lit)), lit_p99=float(np.percentile(lit, 99)),
                  min_positive=float(a[a > 0].min()))

# (b) agreement between years
def agree(a, b):
    x, z = inside(V[a]), inside(V[b])
    return dict(r_log=float(np.corrcoef(lg(x), lg(z))[0, 1]),
                jaccard_lit=float(((x > LIT) & (z > LIT)).sum() / ((x > LIT) | (z > LIT)).sum()))


pairs = {f'{a}-{b}': agree(a, b) for a, b in ((2009, 2011), (2010, 2011), (2011, 2013), (2011, 2012), (2013, 2014),
                                              (2013, 2015), (2014, 2016), (2016, 2017))}

# (c) blur
x11 = lg(inside(V[2011]))
blur_r = {s: float(np.corrcoef(x11, lg(inside(blur(V[2013], [s], [1.0]) if s else V[2013])))[0, 1]) for s in (0, 1, 2, 3, 4)}

# (d) calibration curves
x13, r11 = inside(V[2013]), inside(V[2011])
cal_v = []
for lo, hi in ((0, .05), (.05, .4), (.4, 1), (1, 3), (3, 10), (10, 30), (30, np.inf)):
    k = (x13 >= lo) & (x13 < hi)
    cal_v.append(dict(lo=lo, hi=None if hi == np.inf else hi, n=int(k.sum()), median_viirs_2013=float(np.median(x13[k])),
                      median_recon_2011=float(np.median(r11[k])), recon_2011_lit_share=float((r11[k] > LIT).mean()),
                      share_of_viirs_2013_light=float(x13[k].sum() / x13.sum())))
cal_r = []
for lo, hi in ((0, .05), (.05, .4), (.4, 1), (1, 3), (3, 10), (10, np.inf)):
    k = (r11 >= lo) & (r11 < hi)
    cal_r.append(dict(lo=lo, hi=None if hi == np.inf else hi, n=int(k.sum()), median_recon_2011=float(np.median(r11[k])),
                      median_viirs_2013=float(np.median(x13[k])), viirs_2013_lit_share=float((x13[k] > LIT).mean()),
                      share_of_recon_2011_light=float(r11[k].sum() / r11.sum())))

# (e) DMSP 2013 by VIIRS 2013 bin
d13 = inside(dmsp_on_viirs_grid(2013))
dm = []
for lo, hi in ((0, LIT), (LIT, 1), (1, 3), (3, 10), (10, np.inf)):
    k = (x13 >= lo) & (x13 < hi)
    dm.append(dict(viirs_lo=lo, viirs_hi=None if hi == np.inf else hi, n=int(k.sum()), dmsp_zero_share=float((d13[k] == 0).mean()),
                   dmsp_median=float(np.median(d13[k]))))
dmsp_lit_viirs_dark = float((x13[d13 > 0] < LIT).mean())

# (f) municipal seam by fifth (published panel's ntl_sum)
S = pan.pivot(index='geo_id', columns='year', values='ntl_sum').reindex(Z.geo_id)
L = np.log(S.where(S > 0))
seam = {f'{a}-{b}': {int(q): float(v) for q, v in (L[b] - L[a]).groupby(Q).median().items()} for a, b in ((2011, 2012), (2011, 2013), (2009, 2011))}

res = dict(pixels=pix, agreement=pairs, recon2011_vs_blurred_viirs2013_r=blur_r, calibration_by_viirs2013=cal_v,
           calibration_by_recon2011=cal_r, dmsp2013_by_viirs2013=dm, dmsp_lit_where_viirs_dark_share=dmsp_lit_viirs_dark,
           municipal_seam_by_fifth=seam)
record('s0_diagnose', res, inputs=[viirs_path(y) for y in YRS] + [dmsp_path(2013), WORK / 'zonal_weights_15s.npz'])

print('lit share / total:', {y: (round(100 * v['lit_share'], 2), round(v['total'])) for y, v in pix.items()})
print('min positive:', {y: round(v['min_positive'], 4) for y, v in pix.items()})
print('agreement r / Jaccard:', {k: (round(v['r_log'], 3), round(v['jaccard_lit'], 3)) for k, v in pairs.items()})
print('2011 vs blurred 2013:', {s: round(v, 3) for s, v in blur_r.items()})
print('by VIIRS 2013 bin:', [(c['lo'], c['n'], round(c['median_recon_2011'], 2), round(100 * c['recon_2011_lit_share'], 1), round(100 * c['share_of_viirs_2013_light'], 1)) for c in cal_v])
print('by recon 2011 bin:', [(c['lo'], c['n'], round(c['median_viirs_2013'], 2), round(100 * c['viirs_2013_lit_share'], 1), round(100 * c['share_of_recon_2011_light'], 1)) for c in cal_r])
print('DMSP 2013 by VIIRS bin:', [(d['viirs_lo'], round(100 * d['dmsp_zero_share'], 1), round(d['dmsp_median'], 1)) for d in dm], '| DMSP-lit where VIIRS dark', round(dmsp_lit_viirs_dark, 3))
print('seam by fifth:', {k: {q: round(v, 2) for q, v in d.items()} for k, d in seam.items()})
