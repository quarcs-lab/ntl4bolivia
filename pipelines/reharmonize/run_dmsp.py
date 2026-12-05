"""Reharmonized DMSP-like 2.0: dmsp-like-reharmonized-mean and dmsp-like-reharmonized-pw.

1. Pixel correction of the DMSP era (ported): the 2009 top-coding repair.
2. The emulator g (ported: extremely randomized trees on 13 VIIRS features; features blurred with the
   kernel cut at 4 sigma, R6). Tasks (R1): train t + 1, emulate t, for t = 2014, 2015, 2017..2023
   (2016 is left out: training on 2017 crosses the January 2017 input step). Errors by fifth:
   empirical 95 % idiosyncratic scale and common error.
3. The link, for each dataset's measure m (plain mean over land; PW mean), anchored in 2013 (R4, owner):
     ln L^ = ln m(g(V_2013)) - ln m(D_2013), g trained on 2014; usable: m x N >= 1 DN.px and >= 2 lit
     pixels on both sides (R3); error variance sigma2_i = sigma2_emu,Q + s2_der,Q + s2_dmsp,Q (the
     emulator's task errors and both sides' year noise); t shrinkage with tau2 by fifth group (R2).
     Multi-year line anchors: a sensitivity column.
4. The January 2017 offset transfer: adj_t = m_g(V_t - c0) / m_g(V_t), g trained on 2014, t >= 2017;
   adj = 1 where the emulated total m_g(V_t) x N < 1 DN.px, and adj >= 0.5 elsewhere (R7).
5. The products: 2014-2024 m(X_t) x adj_t; 1992-2013 m(D*_t) x exp(ln L), D*_2009 repaired.
6. A fire- and flare-masked sensitivity (R3): the links again with the units whose legacy fire-excess
   share (VIIRS-like v3.1.1, mean 2014-2016) is in the top tenth treated as unidentified.

c0 comes from the VIIRS-like 2.0 run (results/viirs_like.json).
Outputs: results/dmsp_like.json, work/reharmonize/dmsp_like_{links,task_errors,adj2017}.csv and each link
family's core files (work/reharmonize/products/dmsp-like/{mean,pw}/: the 1.0 datasets' panel, links and placebo
tasks, which assemble_rh.py merges into datasets/dmsp-like-reharmonized).
"""
import pickle            # the stage cache: written and read only by this script, in work/
import sys

import numpy as np
import pandas as pd

from common import REPO, WORK, Stat, design, fifths, load, members_domain, record, src
from dmsp_like import DERIVED_YEARS, DMSP_YEARS, STEP_YEAR, Emulator, dmsp
from link import anchor, error_scales, groups, noise_by_fifth, shrink_t

SERIES = 'dmsp-like'
LIT = 0.0
TASKS = [2014, 2015] + list(range(2017, 2024))
TRUNC = 'fft:1e-3' if '--fft-1e-3' in sys.argv else 4.0      # the sensitivity writes no products
TAG = 'dmsp_like' + ('_fft_1e-3' if TRUNC != 4.0 else '')


def main():
    from aggregate import Mean
    WORK.mkdir(parents=True, exist_ok=True)
    c0 = load('viirs_like')['c0']
    stats = {k: Stat(SERIES, k) for k in ('mean', 'pw')}
    gids = stats['mean'].geo_id
    Q, dept = fifths(gids)
    dom = members_domain(SERIES)
    emu = Emulator(dom, TRUNC)
    _mm = {}

    def summary(img, year):
        out = {}
        for k, op in stats.items():
            key = (year, k == 'mean')
            if key not in _mm:
                _mm[key] = Mean(SERIES, year, mask=(k == 'mean'))
            _, _, nlit = _mm[key].of(img, where=img > LIT)
            out[k] = (op(img, year), op.total(img, year), nlit)
        return out

    def usable(s):
        m, tot, nlit = s
        return (m > 0) & (tot >= 1.0) & (nlit >= 2)

    def lnu(s):
        return np.log(np.where(usable(s), s[0], np.nan))

    stage = WORK / f'{TAG}_stage.pkl'
    if '--links-only' in sys.argv:
        TE, X, D, H13, AJ = pickle.loads(stage.read_bytes())
    else:
        TE, X, D, H13, AJ = pixel_stage(stats, gids, Q, emu, c0, summary, lnu)
        stage.write_bytes(pickle.dumps((TE, X, D, H13, AJ)))

    # 3. the links -------------------------------------------------------------------------------------
    res = dict(c0=c0, blur_truncate=TRUNC, tasks=TASKS, measures={})
    links = []
    for k in stats:
        def noise(series_sum, starts):
            out = []
            for w0 in starts:
                yrs = list(range(w0, w0 + 4))
                Lw = np.stack([lnu(series_sum[t][k]) for t in yrs], axis=1)
                okw = np.isfinite(Lw).all(axis=1)
                tt = np.array(yrs, float)
                Xw = np.stack([np.ones(4), tt - tt.mean()], axis=1)
                r = Lw[okw] - Lw[okw] @ np.linalg.pinv(Xw).T @ Xw.T
                out.append(pd.DataFrame(dict(q=Q[okw], s2=(r ** 2).sum(axis=1) / 2)))
            R_ = pd.concat(out)
            return noise_by_fifth(R_.q.to_numpy(), R_.s2.to_numpy())
        s2O = noise(D, range(1993, 2011))
        s2D = noise(X, range(2017, 2022))
        # the link in 2013 (R4, owner): emulated g(V_2013) against DMSP 2013
        aD, aO = lnu(H13[k]), lnu(D[2013][k])
        lnL = aD - aO
        # error variance: the emulator's one-year task errors + both sides' year noise
        T_ = TE[TE.measure == k]
        sc = error_scales(T_.err.to_numpy(), T_.fifth.to_numpy(), T_.task.to_numpy())
        s2 = np.array([sc[q]['sd'] ** 2 for q in Q]) + np.array([s2D[q] for q in Q]) + np.array([s2O[q] for q in Q])
        has = np.isfinite(lnL)
        grp, gmap = groups(Q, has)
        Xd, names = design(grp, dept)
        sh = shrink_t(lnL, s2, Xd, grp)
        common = np.array([sc[q]['common_sd'] for q in Q])
        total_sd = np.sqrt(sh['sd'] ** 2 + common ** 2)
        # sensitivity (R4 as first run): lines through [g(V_2013), X_2014..2016] and D_2010..2013 at 2013
        LD = np.stack([aD] + [lnu(X[t][k]) for t in (2014, 2015, 2016)], axis=1)
        okD = np.isfinite(LD)
        aD_m, _, _ = anchor(np.nan_to_num(LD), [2013, 2014, 2015, 2016], 2013, okD)
        LO = np.stack([lnu(D[t][k]) for t in (2010, 2011, 2012, 2013)], axis=1)
        okO = np.isfinite(LO)
        aO_m, _, _ = anchor(np.nan_to_num(LO), [2010, 2011, 2012, 2013], 2013, okO)
        links.append(pd.DataFrame({'geo_id': gids, 'measure': k, 'fifth': Q, 'dept': dept, 'a_derived': aD, 'a_dmsp': aO,
                                   'ln_L_hat': lnL, 'sigma2': s2, 'ln_L': sh['post'], 'sd_posterior': sh['sd'],
                                   'common_sd': common, 'sd': total_sd, 'weight': sh['weight'], 'lam': sh['lam'],
                                   'prior': sh['prior'], 'identified': has.astype(int), 'group': grp,
                                   'ln_L_hat_multi': aD_m - aO_m}))
        # 6. fire- and flare-masked sensitivity
        leg = pd.read_csv(REPO / 'legacy' / 'ntl-popweighted-bolivia-adm3-viirs-like' / 'viirs-like-via-bolivia343-boundaries' /
                          'ntl_popw_bolivia343_annual_panel_full.csv', usecols=['geo_id', 'year', 'fire_excess_share'],
                          dtype={'geo_id': str})
        fire = leg[leg.year.between(2014, 2016)].groupby('geo_id').fire_excess_share.mean().reindex(gids).to_numpy()
        top = np.nan_to_num(fire) >= np.nanquantile(fire, 0.9)
        lnL_f = np.where(top, np.nan, lnL)
        grp_f, _ = groups(Q, np.isfinite(lnL_f))
        sh_f = shrink_t(lnL_f, s2, design(grp_f, dept)[0], grp_f)
        extreme = np.argsort(-np.nan_to_num(np.abs(lnL)))[:10]
        res['measures'][k] = dict(
            identified=int(has.sum()), identified_by_fifth={int(q): int((has & (Q == q)).sum()) for q in range(1, 6)},
            groups=gmap,
            task_errors=sc, s2_derived_by_fifth=s2D, s2_dmsp_by_fifth=s2O,
            tau2=sh['tau2'], beta=dict(zip(names, sh['beta'])), beta_se=dict(zip(names, sh['beta_se'])),
            df_correction=sh['df_correction'], em_iterations=sh['iterations'],
            median_ln_L_by_fifth={int(q): float(np.median(sh['post'][Q == q])) for q in range(1, 6)},
            median_sd_by_fifth={int(q): float(np.median(total_sd[Q == q])) for q in range(1, 6)},
            median_weight_by_fifth={int(q): float(np.median(sh['weight'][(Q == q) & has])) if (has & (Q == q)).any() else None
                                    for q in range(1, 6)},
            fire_sensitivity=dict(units_masked=int(top.sum()), threshold=float(np.nanquantile(fire, 0.9)),
                                  tau2=sh_f['tau2'],
                                  median_abs_change_ln_L_other_units=float(np.median(np.abs(sh_f['post'] - sh['post'])[~top])),
                                  max_abs_change_ln_L_other_units=float(np.max(np.abs(sh_f['post'] - sh['post'])[~top])),
                                  extreme_links_in_fire_top_tenth=int(top[extreme].sum())))
        print(k, 'identified', int(has.sum()), 'tau2', {g_: round(v, 3) for g_, v in sh['tau2'].items()},
              'sd by fifth', {q: round(v, 3) for q, v in res['measures'][k]['median_sd_by_fifth'].items()}, flush=True)
    LK = pd.concat(links)
    LK.to_csv(WORK / f'{TAG}_links.csv', index=False, float_format='%.10g')

    res['offset_transfer'] = {k: dict(floored_unit_years=int(((AJ.measure == k) & (AJ.adj_raw < 0.5) & (AJ.emulated_total >= 1)).sum()),
                                      set_to_one_unit_years=int(((AJ.measure == k) & (AJ.emulated_total < 1)).sum()),
                                      median_adj_by_year={int(y): float(g_.adj.median()) for y, g_ in AJ[AJ.measure == k].groupby('year')})
                              for k in stats}

    if TRUNC == 4.0:
        products(LK, AJ, X, D, TE)
    record(TAG, res)


def pixel_stage(stats, gids, Q, emu, c0, summary, lnu):
    """The source summaries, the emulator tasks (R1), the 2013 emulation and the offset transfer
    (R7): slow, cached in work/ for --links-only."""
    X = {y: summary(src(SERIES, y), y) for y in DERIVED_YEARS}
    D = {y: summary(dmsp(y), y) for y in DMSP_YEARS}

    # 2. emulator tasks --------------------------------------------------------------------------------
    rows = []
    for t in TASKS:
        g = emu.fit(t + 1)
        p = summary(emu.predict(g, t), t)
        for k in stats:
            e = lnu(p[k]) - lnu(X[t][k])
            rows.append(pd.DataFrame(dict(geo_id=gids, measure=k, task=t, fifth=Q, err=e)))
        print(f'task train {t + 1} -> {t} done', flush=True)
        del g
    TE = pd.concat(rows)
    TE.to_csv(WORK / f'{TAG}_task_errors.csv', index=False, float_format='%.10g')

    g14 = emu.fit(2014)
    H13 = summary(emu.predict(g14, 2013), 2013)
    # 4. offset transfer (R7) -----------------------------------------------------------------------------
    adj_rows = []
    for t in range(STEP_YEAR, 2025):
        a = summary(emu.predict(g14, t), t)
        b = summary(emu.predict(g14, t, offset=c0), t)
        for k in stats:
            raw = np.where(a[k][0] > 0, b[k][0] / np.where(a[k][0] > 0, a[k][0], 1), 1.0)
            adj = np.where(a[k][1] < 1.0, 1.0, np.maximum(raw, 0.5))
            adj_rows.append(pd.DataFrame(dict(geo_id=gids, measure=k, year=t, adj_raw=raw, adj=adj,
                                              emulated_total=a[k][1])))
        print(f'offset transfer {t} done', flush=True)
    AJ = pd.concat(adj_rows)
    AJ.to_csv(WORK / f'{TAG}_adj2017.csv', index=False, float_format='%.10g')
    return TE, X, D, H13, AJ


def products(LK, AJ, X, D, TE):
    from common import product_dir
    from registry import SHARED
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    for k in ('mean', 'pw'):
        lk = LK[LK.measure == k].set_index('geo_id')
        aj = AJ[AJ.measure == k].set_index(['year', 'geo_id']).adj
        rows = []
        for y in DMSP_YEARS + DERIVED_YEARS:
            if y <= 2013:
                m = D[y][k][0]
                miss = ~(m > 0)                                # dark: the value is 0 x L = 0, flagged
                v = m * np.exp(lk.ln_L.to_numpy())
                lo = m * np.exp(lk.ln_L.to_numpy() - 1.96 * lk.sd.to_numpy())
                hi = m * np.exp(lk.ln_L.to_numpy() + 1.96 * lk.sd.to_numpy())
                ds = m
                adj = np.ones(len(m))
                era, phase = 1, 0
            else:
                adj = aj.xs(y).reindex(lk.index).to_numpy() if y >= STEP_YEAR else np.ones(len(lk))
                m = X[y][k][0]
                miss = np.zeros(len(m), bool)
                v = lo = hi = m * adj
                ds = v / np.exp(lk.ln_L.to_numpy())
                era, phase = 2, (1 if y < STEP_YEAR else 2)
            rows.append(pd.DataFrame(dict(geo_id=lk.index, year=y, era=era, vnl_phase=phase, value=v, lo=lo, hi=hi, ds=ds,
                                          adj_2017=adj, flag_missing=miss.astype(int))))
        P = pd.concat(rows)
        name = 'ntl_mean_rh' if k == 'mean' else 'ntl_pw_rh'
        P = P.rename(columns={'value': name, 'lo': f'{name}_lo', 'hi': f'{name}_hi', 'ds': f'{name}_ds',
                              'flag_missing': 'flag_rh_dark'})
        P[f'ln_{name}'] = np.log(P[name].where(P[name] > 0))
        for c in ('ln_L', 'sd', 'common_sd', 'weight', 'identified'):
            P['link_' + c.replace('ln_L', 'ln')] = P.geo_id.map(lk[c])
        P = P.merge(U[['geo_id', 'ine_mun_id', 'mun_name', 'dept', 'fifth']], on='geo_id').sort_values(['geo_id', 'year'])
        out = product_dir(SERIES, k)
        (out / 'data').mkdir(parents=True, exist_ok=True)
        P.to_csv(out / 'data' / 'panel.csv', index=False, float_format='%.15g')   # 15 digits: the EE check paints link_ln
        print('wrote', out / 'data' / 'panel.csv', len(P), 'rows', flush=True)
        # the per-unit link table, and the placebo tasks (the emulator tasks) with persistence as the baseline
        lk.drop(columns=['measure']).reset_index().to_csv(out / 'data' / 'links.csv', index=False, float_format='%.15g')
        T_ = TE[TE.measure == k][['geo_id', 'task', 'fifth', 'err']]
        pers = []
        for t in sorted(T_.task.unique()):
            a, b = X[t + 1][k], X[t][k]
            use = lambda sm: (sm[0] > 0) & (sm[1] >= 1.0) & (sm[2] >= 2)
            ok = use(a) & use(b)
            e = np.where(ok, np.log(np.where(ok, a[0], 1)) - np.log(np.where(ok, b[0], 1)), np.nan)
            pers.append(pd.DataFrame(dict(geo_id=lk.index, task=t, err_persistence=e)))
        T_ = T_.merge(pd.concat(pers), on=['geo_id', 'task'])
        T_.insert(2, 'target_year', T_.task)
        (out / 'validation').mkdir(parents=True, exist_ok=True)
        T_.sort_values(['task', 'geo_id']).to_csv(out / 'validation' / 'placebo_tasks.csv', index=False, float_format='%.15g')


if __name__ == '__main__':
    main()
