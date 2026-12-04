"""One result file per audit recommendation (AUDIT_2026-12.md, R1-R7), from the runs' outputs:
results/r1_error_scales.json ... results/r7_offset_transfer.json. Run after run_viirs.py, run_dmsp.py
and their --fft-1e-3 sensitivities.

R1  error scales by fifth: empirical 95 % idiosyncratic s.d., common error, and how often the backtest
    errors fall inside +-1.96 x sqrt(sd^2 + common^2) (VIIRS-like: 13 origins; DMSP-like: 9 tasks)
R2  shrinkage: tau2 by fifth group under the adjusted t model (primary), the plain t likelihood and the
    legacy normal method of moments (one tau2), on the same raw links and error variances
R3  identification: units identified under the 2.0 bar against the legacy rule (both anchors > 0);
    VIIRS-like units dark in 2013 linked through 2014-2016; DMSP-like fire- and flare-masked sensitivity
R4  anchor: the 2013 anchor with year noise (primary) against multi-year line anchors (sensitivity)
R5  moved to the common evaluation (evaluation/CRITERIA.md)
R6  blur: the kernel cut at 4 sigma (primary) against the Fourier blur zeroed below 1e-3
R7  the DMSP-like 2017 factor: set to 1 below 1 DN.px, floored at 0.5 elsewhere
"""
import pickle            # only the stage caches this pipeline writes to its own work/ (never shipped or downloaded)

import numpy as np
import pandas as pd

from common import WORK, design, load, record, shrink_legacy
from link import shrink_t

FIFTHS = range(1, 6)
SER = {'viirs-like': 'viirs_like', 'dmsp-like': 'dmsp_like'}


def links(tag):
    return pd.read_csv(WORK / f'{tag}_links.csv', dtype={'geo_id': str})


def r1():
    out = {}
    for s, tag in SER.items():
        res = load(tag)
        E = pd.read_csv(WORK / (f'{tag}_backtest_errors.csv' if s == 'viirs-like' else f'{tag}_task_errors.csv'))
        if s == 'viirs-like':
            E = E.rename(columns={'err': 'err_multi_year', 'err_single_h2': 'err'})   # primary: one-year (2013 anchor)
        scales = 'backtest' if s == 'viirs-like' else 'task_errors'
        out[s] = {}
        for k, m in res['measures'].items():
            sc = {int(q): v for q, v in m[scales].items()}
            e = E[E.measure == k].dropna(subset=['err'])
            cov = {}
            for q, g in e.groupby('fifth'):
                half = 1.959963984540054 * np.hypot(sc[q]['sd'], sc[q]['common_sd'])
                cov[int(q)] = dict(n=int(len(g)), inside=float((g.err.abs() <= half).mean()), halfwidth=float(half))
            out[s][k] = dict(
                errors='one-year horizon-2 backtest, origins 1996-2008' if s == 'viirs-like' else 'train t+1, emulate t; t = 2014, 2015, 2017-2023',
                scale='empirical 95th percentile of |idiosyncratic error| / 1.96',
                sd_idiosyncratic={q: v['sd'] for q, v in sc.items()}, sd_t_matched={q: v['sd_t_matched'] for q, v in sc.items()},
                t_df={q: v['nu'] for q, v in sc.items()},
                mad_sd={q: v['mad_sd'] for q, v in sc.items()}, common_sd={q: v['common_sd'] for q, v in sc.items()},
                bias_median={q: v['bias_median'] for q, v in sc.items()}, pooled_group={q: v['group'] for q, v in sc.items()},
                coverage_of_errors=cov)
            for q, c in cov.items():
                g = e[e.fifth == q]
                c['inside_t_matched'] = float((g.err.abs() <= 1.959963984540054 * np.hypot(sc[q]['sd_t_matched'], sc[q]['common_sd'])).mean())
    record('r1_error_scales', out)


def r2():
    out = {}
    for s, tag in SER.items():
        out[s] = {}
        L = links(tag)
        for k, d in L.groupby('measure'):
            d = d.reset_index(drop=True)
            y = d.ln_L_hat.to_numpy(); s2 = d.sigma2.to_numpy(); grp = d.group.to_numpy(); Q = d.fifth.to_numpy()
            X, _ = design(grp, d.dept.to_numpy())
            plain = shrink_t(np.where(d.identified == 1, y, np.nan), s2, X, grp, adjusted=False)
            leg = shrink_legacy(np.where(d.identified == 1, y, np.nan), s2, X)
            com = d.common_sd.to_numpy()
            med = lambda sd: {int(q): float(np.median(np.hypot(sd, com)[Q == q])) for q in FIFTHS}
            m = load(tag)['measures'][k]
            out[s][k] = dict(
                tau2_primary=m['tau2'], tau2_plain_t={int(g): v for g, v in plain['tau2'].items()}, tau2_legacy_one=leg['tau2'],
                df_correction=m['df_correction'], em_iterations=m['em_iterations'], beta=m['beta'], beta_se=m['beta_se'],
                median_weight_by_fifth=m['median_weight_by_fifth'],
                median_sd_by_fifth=dict(primary=med(d.sd_posterior.to_numpy()), plain_t=med(plain['sd']), legacy=med(leg['sd'])),
                groups=m['groups'])
    record('r2_shrinkage', out)


def r3():
    out = {}
    c0, off, F, floors, BT, rS, s13, vS = pickle.loads((WORK / 'viirs_like_stage.pkl').read_bytes())
    TE, X, D, H13, AJ = pickle.loads((WORK / 'dmsp_like_stage.pkl').read_bytes())
    for s, tag in SER.items():
        out[s] = {}
        L = links(tag)
        for k, d in L.groupby('measure'):
            if s == 'viirs-like':
                legacy = (vS[2013][k][0] > 0) & (s13[k][0] > 0)
            else:
                legacy = (H13[k][0] > 0) & (D[2013][k][0] > 0)
            Q = d.fifth.to_numpy()
            new = d.identified.to_numpy() == 1
            m = load(tag)['measures'][k]
            out[s][k] = dict(identified=int(new.sum()), identified_legacy_rule=int(legacy.sum()),
                             by_fifth={int(q): dict(new=int(new[Q == q].sum()), legacy_rule=int(legacy[Q == q].sum())) for q in FIFTHS},
                             identified_only_under_legacy_rule=int((legacy & ~new).sum()),
                             identified_only_under_new_bar=int((new & ~legacy).sum()))
            if s == 'viirs-like':
                out[s][k]['dark_2013_linked_through_2014_2016'] = m['viirs_dark_2013_linked_later']
                out[s][k]['viirs_year_used'] = m['viirs_year_used']
            else:
                out[s][k]['fire_sensitivity'] = m['fire_sensitivity']
    out['bar'] = 'm x N >= 1 unit.px and >= 2 lit pixels on both sides in 2013 (VIIRS-like side: or its first such year of 2014-2016)'
    record('r3_identification', out)


def r4():
    out = {}
    for s, tag in SER.items():
        out[s] = {}
        L = links(tag)
        for k, d in L.groupby('measure'):
            one, multi, Q = d.ln_L_hat.to_numpy(), d.ln_L_hat_multi.to_numpy(), d.fifth.to_numpy()
            m = load(tag)['measures'][k]
            noise = (dict(viirs=m['s2_viirs_by_fifth'], reconstruction=m['s2_recon_by_fifth']) if s == 'viirs-like'
                     else dict(derived=m['s2_derived_by_fifth'], dmsp=m['s2_dmsp_by_fifth']))
            both = np.isfinite(one) & np.isfinite(multi)
            rob = lambda x: float((1.4826 * np.median(np.abs(x - np.median(x)))) ** 2) if len(x) > 2 else None
            out[s][k] = dict(
                robust_var_raw_link_by_fifth={int(q): dict(one_year=rob(one[both & (Q == q)]), multi_year=rob(multi[both & (Q == q)]),
                                                           n=int((both & (Q == q)).sum())) for q in FIFTHS},
                corr_one_vs_multi=float(np.corrcoef(one[both], multi[both])[0, 1]),
                median_abs_diff=float(np.median(np.abs(one[both] - multi[both]))),
                year_noise_added=noise)
            if s == 'viirs-like':
                out[s][k]['backtest_sd_by_fifth'] = dict(one_year={int(q): v['sd'] for q, v in m['backtest'].items()},
                                                          multi_year={int(q): v['sd'] for q, v in m['backtest_multi_year'].items()})
    out['decision'] = ('owner, checkpoint 2 (2026-12-04): both sides anchored in 2013, with each side\'s year noise added to the '
                       'error variance; the multi-year line anchors (first run) are this sensitivity')
    out['anchors_sensitivity'] = dict(viirs_like='VIIRS side: line through ln m(V*) 2013-2016 at 2013; reconstruction side: ln m(R^2013) '
                                                 'minus the 2011 deviation from the line through ln m(R) 2008-2011',
                                      dmsp_like='derived side: line through ln m over [g(V2013), X2014, X2015, X2016] at 2013; '
                                                'DMSP side: line through ln m(D) 2010-2013 at 2013')
    record('r4_anchor', out)


def r6():
    out = {}
    for s, tag in SER.items():
        out[s] = {}
        A, B = links(tag), links(f'{tag}_fft_1e-3')
        for k in ('mean', 'pw'):
            a = A[A.measure == k].set_index('geo_id'); b = B[B.measure == k].set_index('geo_id').reindex(a.index)
            dl = (a.ln_L - b.ln_L).abs()
            dh = (a.ln_L_hat - b.ln_L_hat).abs()
            out[s][k] = dict(median_abs_diff_ln_L_by_fifth={int(q): float(dl[a.fifth == q].median()) for q in FIFTHS},
                             max_abs_diff_ln_L=float(dl.max()), median_abs_diff_raw=float(dh.median()),
                             identified=dict(primary=int(a.identified.sum()), fft_1e_3=int(b.identified.sum())),
                             median_sd_by_fifth=dict(primary={int(q): float(a.sd[a.fifth == q].median()) for q in FIFTHS},
                                                     fft_1e_3={int(q): float(b.sd[a.fifth == q].median()) for q in FIFTHS}))
            if s == 'viirs-like':
                ma, mb = load(tag)['measures'][k], load(f'{tag}_fft_1e-3')['measures'][k]
                out[s][k]['backtest_sd_by_fifth'] = dict(primary={int(q): v['sd'] for q, v in ma['backtest'].items()},
                                                          fft_1e_3={int(q): v['sd'] for q, v in mb['backtest'].items()})
    out['choice'] = 'primary: Gaussian kernel cut at 4 sigma (scipy gaussian_filter, truncate=4); sensitivity: Fourier blur zeroed below 1e-3'
    record('r6_blur', out)


def r7():
    res = load('dmsp_like')
    AJ = pd.read_csv(WORK / 'dmsp_like_adj2017.csv', dtype={'geo_id': str})
    out = {}
    for k, d in AJ.groupby('measure'):
        one = d.emulated_total < 1
        floored = (~one) & (d.adj_raw < 0.5)
        out[k] = dict(res['offset_transfer'][k], unit_years=int(len(d)),
                      raw_factor_where_set_to_one=dict(min=float(d.adj_raw[one].min()) if one.any() else None,
                                                       median=float(d.adj_raw[one].median()) if one.any() else None),
                      raw_factor_where_floored=dict(min=float(d.adj_raw[floored].min()) if floored.any() else None,
                                                    n=int(floored.sum())),
                      units_with_any_change=int(d[one | floored].geo_id.nunique()))
    out['rule'] = 'adj = 1 where the emulated total m_g(V_t) x N < 1 DN.px; elsewhere max(m_g(V_t - c0) / m_g(V_t), 0.5)'
    record('r7_offset_transfer', out)


def r5():
    record('r5_seam_tests', dict(moved_to='evaluation/CRITERIA.md',
                                 note='Seam tests that persistence must fail, their power against an injected seam, and windows '
                                      'that do not cross January 2017 are criteria of the common evaluation (phase 3), '
                                      'applied to all eight datasets alike.'))


if __name__ == '__main__':
    import sys
    only = sys.argv[1:]
    for f in (r1, r2, r3, r4, r5, r6, r7):
        if only and f.__name__ not in only:
            continue
        f()
        print(f.__name__, 'written', flush=True)
