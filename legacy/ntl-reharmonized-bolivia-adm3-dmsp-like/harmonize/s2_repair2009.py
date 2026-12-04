"""Step 2: the 2009 top-coding repair, and its pre-registered check TC-1 (PREREGISTRATION step 2).

The source corrects top coding (DN >= 55) with radiance-calibrated DMSP, which does not exist for
2009 (its QUALITY L04): no 2009 pixel reaches DN 55. The rule, for pixels p with D2009[p] >= 45
and max(D2008[p], D2010[p]) >= 55:

    D*2009[p] = max(D2009[p], sqrt(D2008[p] * D2010[p]));

every other pixel and year is unchanged.

TC-1 mimics 2009 in 2006, 2011 and 2012: that year's pixels >= 55 are capped at 54, the rule is
applied with the year's own neighbours, and the municipal totals are compared with the true year.
Bars: national error within +-10 % and median |error| <= 0.05 over municipalities that contain a
capped pixel, on each year.

Outputs: work/dmsp_2009_repaired.tif; outputs/validation/s2_repair2009.json
"""
import numpy as np

from common import PW, WORK, Zonal, dmsp_path, read, record, write_cog

LO, TOP, CAP = 45, 55, 54
Z = Zonal(); P = PW()


def repair(cur, prev, nxt):
    m = (cur >= LO) & (np.maximum(prev, nxt) >= TOP)
    out = cur.copy()
    out[m] = np.maximum(cur[m], np.sqrt(prev[m] * nxt[m]))
    return out, m


D = {y: read(dmsp_path(y)) for y in (2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013)}
r9, m9 = repair(D[2009], D[2008], D[2010])
write_cog(WORK / 'dmsp_2009_repaired.tif', r9, dict(
    year=2009, units='DN', series='DMSP-like 2009 with the top-coding repair',
    method=f'pixels with D2009 >= {LO} and max(D2008, D2010) >= {TOP}: max(D2009, sqrt(D2008 * D2010))', source=dmsp_path(2009).name))
s_raw, s_rep = Z.sum(D[2009]), Z.sum(r9)
pw_raw, pw_rep = P.mean(D[2009]), P.mean(r9)
ch = s_rep > s_raw * (1 + 1e-12)
effect = dict(pixels_repaired=int(m9.sum()), pixels_raised=int((r9 > D[2009]).sum()),
              national_raw=float(s_raw.sum()), national_repaired=float(s_rep.sum()),
              national_rel=float(s_rep.sum() / s_raw.sum() - 1),
              geometric_mean_2008_2010_national=float(np.sqrt(Z.sum(D[2008]).sum() * Z.sum(D[2010]).sum())),
              units_changed=int(ch.sum()), unit_log_change=dict(median=float(np.median(np.log(s_rep[ch] / s_raw[ch]))),
                                                                max=float(np.max(np.log(s_rep[ch] / s_raw[ch])))),
              pw_units_changed=int((pw_rep > pw_raw * (1 + 1e-12)).sum()))

tc = {}
for t in (2006, 2011, 2012):
    true = D[t]; capped = np.where(true >= TOP, CAP, true)
    rep, m = repair(capped, D[t - 1], D[t + 1])
    st, sc, sr = Z.sum(true), Z.sum(capped), Z.sum(rep)
    has = Z.count(true >= TOP) > 0
    e = np.log(sr[has] / st[has]); ec = np.log(sc[has] / st[has])
    tc[t] = dict(units_with_capped_pixel=int(has.sum()), national_error_capped=float(sc.sum() / st.sum() - 1),
                 national_error_repaired=float(sr.sum() / st.sum() - 1), median_abs_error_capped=float(np.median(np.abs(ec))),
                 median_abs_error_repaired=float(np.median(np.abs(e))), max_abs_error_repaired=float(np.max(np.abs(e))),
                 median_error_repaired=float(np.median(e)), pixels_repaired=int(m.sum()))
    tc[t]['passed'] = bool(abs(tc[t]['national_error_repaired']) <= 0.10 and tc[t]['median_abs_error_repaired'] <= 0.05)
res = dict(rule=dict(lo=LO, top=TOP, cap_in_mimic=CAP), effect_2009=effect, TC1=tc, TC1_passed=all(v['passed'] for v in tc.values()))
record('s2_repair2009', res, inputs=[dmsp_path(y) for y in (2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013)])
print(f"2009: {effect['pixels_repaired']} pixels repaired, national {100 * effect['national_rel']:+.1f} % "
      f"({effect['national_raw']:,.0f} -> {effect['national_repaired']:,.0f}; geometric mean of 2008 and 2010: {effect['geometric_mean_2008_2010_national']:,.0f})")
for t, v in tc.items():
    print(f"TC-1 {t}: national {100 * v['national_error_capped']:+.1f} % capped -> {100 * v['national_error_repaired']:+.1f} % repaired; "
          f"median |e| {v['median_abs_error_capped']:.3f} -> {v['median_abs_error_repaired']:.3f} (n {v['units_with_capped_pixel']}); passed {v['passed']}")
