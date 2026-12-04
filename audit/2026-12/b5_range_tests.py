"""B-5: false-alarm rate and power of the VIIRS-like seam tests (s6 seam_tests).

A test passes when the seam window's statistic (fifth median of dln S, 2011 -> 2013; gradient Q1 - Q4)
lies inside [min, max] of the same statistic over the 27 within-era two-year windows.
 1. False alarms: each within-era window in turn plays the seam, against the other 26 windows.
    Under exchangeability one fifth fails with probability 2/27 = 0.074; 'all five fifths pass'
    fails more often.
 2. Power: the B' series with a graded seam injected at 2011 -> 2013, k x (the raw seam's fifth
    pattern minus the median within-era change of each fifth), k = 0.1 ... 1.
 3. Margins of the shipped B' result (distance to the nearer bound, in units of the range).
"""
import numpy as np
import pandas as pd

from lib import VL, rh_panel, save

P = rh_panel(VL)
piv = lambda c: P.pivot(index='geo_id', columns='year', values=c)
Q = P[P.year == 2011].set_index('geo_id').fifth_2011
WIN2 = [(a, a + 2) for a in range(1993, 2010)] + [(a, a + 2) for a in range(2013, 2023)]


def fch(s, a, b):
    L = np.log(s.where(s > 0))
    return (L[b] - L[a]).groupby(Q.reindex(s.index)).median()


res = {}
for name, col in (('raw', 'ntl_sum_raw'), ("B'", 'ntl_sum_rh')):
    s = piv(col)
    ch = pd.DataFrame({w: fch(s, *w) for w in WIN2}).T            # rows: windows, cols: fifths
    grad = ch[1] - ch[4]
    fa_fifth, fa_all, fa_grad = [], [], []
    for w in WIN2:
        o = ch.drop(index=[w])
        out = (ch.loc[[w]].values[0] < o.min().values) | (ch.loc[[w]].values[0] > o.max().values)
        fa_fifth.append(out.mean()); fa_all.append(out.any())
        og = grad.drop(index=[w])
        fa_grad.append(not (og.min() <= grad[w] <= og.max()))
    res[name] = {'false_alarm_per_fifth': float(np.mean(fa_fifth)), 'false_alarm_all_fifths': float(np.mean(fa_all)),
                 'false_alarm_gradient': float(np.mean(fa_grad)), 'n_windows': len(WIN2)}

# power: inject into B'
s = piv('ntl_sum_rh')
ch = pd.DataFrame({w: fch(s, *w) for w in WIN2}).T
seam_raw = fch(piv('ntl_sum_raw'), 2011, 2013)
pattern = seam_raw - ch.median()
seam_b = fch(s, 2011, 2013)
pw = {}
for k in (0.1, 0.2, 0.3, 0.5, 0.75, 1.0):
    inj = seam_b + k * pattern
    out = (inj < ch.min()) | (inj > ch.max())
    g = inj[1] - inj[4]
    gr = ch[1] - ch[4]
    pw[k] = {'fifths_failing': [int(q) for q in out.index[out]], 'all_fifths_test_fails': bool(out.any()),
             'gradient_test_fails': bool(not (gr.min() <= g <= gr.max())), 'injected_gradient': float(g)}
res['power_injected_into_Bprime'] = pw
res['pattern'] = pattern.to_dict()
# margins of the shipped B' result
mg = {}
for q in range(1, 6):
    lo, hi, v = ch[q].min(), ch[q].max(), seam_b[q]
    mg[q] = {'value': float(v), 'lo': float(lo), 'hi': float(hi), 'margin_share_of_range': float(min(v - lo, hi - v) / (hi - lo))}
g, gr = seam_b[1] - seam_b[4], ch[1] - ch[4]
mg['gradient'] = {'value': float(g), 'lo': float(gr.min()), 'hi': float(gr.max()),
                  'margin_share_of_range': float(min(g - gr.min(), gr.max() - g) / (gr.max() - gr.min()))}
res['Bprime_margins'] = mg
save('b5_range_tests', res)
print({k: v for k, v in res.items() if k in ('raw', "B'")})
print('pattern', {int(q): round(v, 3) for q, v in pattern.items()})
for k, v in pw.items():
    print(k, v)
print({q: (round(v['value'], 3), round(v['margin_share_of_range'], 3)) for q, v in mg.items()})
