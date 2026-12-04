"""Re-verification of reviewer R1's F5: the emulator's dark bin depends on the FFT zero threshold.

The package blurs DMSP in the Fourier domain without truncating the Gaussian and sets values below
1e-9 to 0 ('FFT round-off', common.py). Gaussian tails above 1e-9 are not round-off: they mark pixels
several sigma from light as 'positive', and the 100 quantile bins of D > 0 then start in the tails.
Compared here, with emu_viirs.py (selected E2, sigma = 1): the 1e-9 rule, a 1e-3 DN threshold, and a
kernel truncated at 4 sigma. Reported: share of Bolivia pixels with D > 0 (2013), the tuning score,
the test-task and Amendment-1 national errors (EM-4), the emulated 2013 national total, and the
fifth medians of ln L^ = ln S*2013 - ln S^2013.
"""
import numpy as np

from emu_viirs import Emu
from lib import VL, links, save

Lk = links(VL).set_index('geo_id')
res = {}
for name, kw in (('package_1e-9', dict(blur='fft', clip=1e-9)), ('fft_1e-3', dict(blur='fft', clip=1e-3)),
                 ('ndimage_4sigma', dict(blur='ndimage'))):
    m = Emu(**kw)
    Q = Lk.reindex(m.geo).fifth_2011.values
    r = {'share_pixels_positive_2013': float((m.D(2013, 1).ravel()[m.M] > 0).mean())}
    h = m.fit_h(list(range(1993, 2008)), 1)
    r['tuning_score'] = float(np.mean([np.nanmedian(np.abs(m.unit_err(m.predict('E2', 2007, t, 0, 1, h), t)[0])) for t in (2008, 2009)]))
    for task, b, t, yrs in (('test_2011', 2009, 2011, range(1993, 2010)), ('amendment1', 2010, 2011, range(1993, 2011))):
        hh = m.fit_h(list(yrs), 1)
        e, sp, st = m.unit_err(m.predict('E2', b, t, 0, 1, hh), t)
        ok = np.isfinite(e)
        r[task] = {'median_abs_err': float(np.median(np.abs(e[ok]))), 'national_rel_err_positive_units': float(sp[ok].sum() / st[ok].sum() - 1)}
    h11 = m.fit_h(list(range(1993, 2012)), 1)
    s13 = m.usum(m.predict('E2', 2011, 2013, 0, 1, h11))
    r['national_hat_2013'] = float(s13.sum())
    vs = Lk.reindex(m.geo).S_vstar_2013.values
    ok = (vs > 0) & (s13 > 0)
    lnl = np.log(vs[ok]) - np.log(s13[ok])
    r['median_lnLhat_by_fifth'] = {int(q): float(np.median(lnl[Q[ok] == q])) for q in range(1, 6)}
    r['n_identified'] = int(ok.sum())
    res[name] = r
    print(name, r)
save('v_r1_blur', res)
