"""A-6: is the brightness-graded seam partly an artefact of how the fifths are formed?

The packages rank units by their 2011 ntl_pw_mean (VIIRS-like published panel). 2011 is also the start
of the VIIRS-like seam window 2011->2013, so units that are dim in 2011 partly because of transient
error are expected to rise afterwards (regression to the mean), and units are selected on S > 0 at both
ends. Checks:
 1. VIIRS-like seam statistic (median dln ntl_sum by fifth, 2011->2013; gradient Q1-Q4) with fifths
    from 2011 (as shipped), 2010, the 2005-2009 mean, 2001 census electricity coverage, ln population
    density, and VIIRS 2014-2016 mean (outside the window).
 2. Within-era placebo: for each two-year window (a, a+2) inside an era, the Q1 change when fifths are
    formed at the window start a, against when they are formed at a year >= 3 years away. The
    difference is the classification (RTM) effect inside an instrument.
 3. DMSP-like switch 2013->2014: the same with fifths from other years/variables.
"""
import numpy as np
import pandas as pd

from lib import OVL, orig_panel, save

res = {}
V = orig_panel('viirs')
D = orig_panel('dmsp')
cen = pd.read_csv(OVL / 'bolivia343_census_benchmarks.csv', dtype={'geo_id': str})


def wide(p, var):
    return p.pivot(index='geo_id', columns='year', values=var).sort_index()


Sv, PWv = wide(V, 'ntl_sum'), wide(V, 'ntl_pw_mean')
Sd = wide(D, 'ntl_sum')
area = V[V.year == 2011].set_index('geo_id').area_ea_km2.sort_index()
pop12 = V[V.year == 2012].set_index('geo_id').pop_census.sort_index()
elec01 = cen[cen.census_year == 2001].set_index('geo_id').elec_rate.reindex(Sv.index)


def fifths(score):
    r = score.reindex(Sv.index).rank(method='first')
    return pd.qcut(r, 5, labels=[1, 2, 3, 4, 5]).astype(int)


def change_by_fifth(S, a, b, F):
    with np.errstate(divide='ignore', invalid='ignore'):
        L = np.log(S.where(S > 0))
    d = (L[b] - L[a])
    g = d.groupby(F).median()
    n = d.groupby(F).count()
    return {int(q): {'median': float(g.get(q, np.nan)), 'n': int(n.get(q, 0))} for q in range(1, 6)}


schemes = {
    'pw_2011 (shipped)': PWv[2011],
    'pw_2010': PWv[2010],
    'pw_mean_2005_2009': PWv[[2005, 2006, 2007, 2008, 2009]].mean(axis=1),
    'pw_mean_2014_2016': PWv[[2014, 2015, 2016]].mean(axis=1),
    'census_2001_electricity': elec01,
    'ln_pop_density_2012': np.log(pop12 / area),
}
seam = {}
for name, sc in schemes.items():
    F = fifths(sc)
    c = change_by_fifth(Sv, 2011, 2013, F)
    seam[name] = {'by_fifth': c, 'gradient_Q1_Q4': c[1]['median'] - c[4]['median'],
                  'agreement_with_shipped': float((F == fifths(PWv[2011])).mean())}
res['viirs_seam_2011_2013_by_scheme'] = seam

# within-era placebo: classify at the window start vs at a distant year (same era)
rows = []
for era_years, far in ((range(1993, 2010), None), (range(2013, 2023), None)):
    for a in era_years:
        b = a + 2
        era = [y for y in (range(1992, 2012) if a < 2012 else range(2013, 2025))]
        dist = [y for y in era if abs(y - a) >= 3 and abs(y - b) >= 3 and y not in (1992, 2012)]
        Fs = fifths(PWv[a])
        cs = change_by_fifth(Sv, a, b, Fs)
        cd = [change_by_fifth(Sv, a, b, fifths(PWv[y]))[1]['median'] for y in dist]
        cd4 = [change_by_fifth(Sv, a, b, fifths(PWv[y]))[4]['median'] for y in dist]
        rows.append({'window': f'{a}-{b}', 'Q1_start_class': cs[1]['median'], 'Q1_far_class_median': float(np.median(cd)),
                     'grad_start_class': cs[1]['median'] - cs[4]['median'],
                     'grad_far_class_median': float(np.median(np.array(cd) - np.array(cd4)))})
W = pd.DataFrame(rows)
W['Q1_rtm_effect'] = W.Q1_start_class - W.Q1_far_class_median
W['grad_rtm_effect'] = W.grad_start_class - W.grad_far_class_median
res['within_era_placebo'] = {'windows': W.to_dict(orient='records'),
                             'Q1_rtm_effect_median': float(W.Q1_rtm_effect.median()),
                             'Q1_rtm_effect_range': [float(W.Q1_rtm_effect.min()), float(W.Q1_rtm_effect.max())],
                             'grad_rtm_effect_median': float(W.grad_rtm_effect.median()),
                             'era1_Q1_rtm_effect_median': float(W[W.window.str[:4].astype(int) < 2012].Q1_rtm_effect.median()),
                             'era2_Q1_rtm_effect_median': float(W[W.window.str[:4].astype(int) > 2012].Q1_rtm_effect.median())}

# shipped null: the within-era range of the shipped fifth (2011) for Q1, and what the window 2009-2011 does
F11 = fifths(PWv[2011])
null = {f'{a}-{a+2}': change_by_fifth(Sv, a, a + 2, F11)[1]['median'] for a in list(range(1993, 2010)) + list(range(2013, 2023))}
res['viirs_shipped_null_Q1'] = {'min': min(null.values()), 'max': max(null.values()), 'window_2009_2011': null['2009-2011'],
                                'min_without_2009_2011': min(v for k, v in null.items() if k != '2009-2011')}

# DMSP-like switch 2013 -> 2014 with other classifications
dm = {}
for name, sc in schemes.items():
    F = fifths(sc)
    c = change_by_fifth(Sd, 2013, 2014, F)
    dm[name] = {'by_fifth': c, 'gradient_Q2_Q5': c[2]['median'] - c[5]['median']}
res['dmsp_switch_2013_2014_by_scheme'] = dm
# selection: in DMSP-like, how many units per fifth are lit (S > 0) in 2013 and in 2014
res['dmsp_lit_counts'] = {'2013': (Sd[2013] > 0).groupby(F11).sum().to_dict(), '2014': (Sd[2014] > 0).groupby(F11).sum().to_dict(),
                          'both': ((Sd[2013] > 0) & (Sd[2014] > 0)).groupby(F11).sum().to_dict()}

save('a6_fifths_rtm', res)
for k, v in seam.items():
    print(f"{k:28s} Q1..Q5 {[round(v['by_fifth'][q]['median'], 2) for q in range(1, 6)]} grad {v['gradient_Q1_Q4']:+.2f} agree {v['agreement_with_shipped']:.2f}")
print('within-era RTM effect on Q1 (start-class minus far-class):', res['within_era_placebo']['Q1_rtm_effect_median'],
      res['within_era_placebo']['Q1_rtm_effect_range'], 'era1', res['within_era_placebo']['era1_Q1_rtm_effect_median'],
      'era2', res['within_era_placebo']['era2_Q1_rtm_effect_median'], 'grad', res['within_era_placebo']['grad_rtm_effect_median'])
print('shipped null Q1', res['viirs_shipped_null_Q1'])
for k, v in dm.items():
    print(f"DMSP {k:28s} Q1..Q5 {[round(v['by_fifth'][q]['median'], 2) for q in range(1, 6)]} n {[v['by_fifth'][q]['n'] for q in range(1, 6)]} grad {v['gradient_Q2_Q5']:+.2f}")
print(res['dmsp_lit_counts'])
