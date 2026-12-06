"""Reharmonized VIIRS-like 2.0: viirs-like-reharmonized-mean and viirs-like-reharmonized-pw.

1. Pixel corrections of the VIIRS era (ported): the January 2017 offset c0 and the common floor F,
   estimated on the pixels whose centre is in a unit; V* = floor(max(V - c0, 0) for t >= 2017).
2. The emulator (ported E2, sigma 1) with the blur cut at 4 sigma (R6) and DMSP 2009 repaired.
3. The backtest (R1): origins b = 1996..2008, h fitted on 1993..b, the reconstruction emulated from b
   to b + 2 and compared with R_(b+2) (one-year error, the primary); also the multi-year anchor's error
   (sensitivity). Errors by fifth: empirical 95 % idiosyncratic scale and common error (link.error_scales).
4. The link, for each dataset's measure m (plain mean over land; PW mean), anchored in 2013 (R4, owner):
     VIIRS side       a_V = ln m(V*_2013); a unit not usable in 2013 takes its first usable year t of
                      2014-2016, less its fifth's median change from 2013 to t, plus that change's spread
                      in its variance (R3)
     reconstruction   a_R = ln m(R^_2013), R^ emulated from base 2011
     ln L^ = a_V - a_R; usable = m x N >= 1 nW.px and >= 2 lit pixels (R3); error variance
     sigma2_i = sigma2_bt,Q + s2_V,Q + s2_R,Q (+ the shift's spread): the one-year backtest and both sides'
     year noise; t shrinkage with tau2 by fifth group (R2). Multi-year line anchors: a sensitivity column.
5. The products: 2012-2024 m(V*_t); 1992-2011 m(R_t) x exp(ln L), interval with the unit's total s.d.
   (posterior and common error); where m(R_t) = 0 the value is 0, flagged flag_rh_dark.

Outputs: results/viirs_like.json, work/reharmonize/viirs_like_links.csv, and each link family's core files
(work/reharmonize/products/viirs-like/{mean,pw}/: the 1.0 datasets' panel, links and placebo tasks, which
assemble_rh.py merges into datasets/viirs-like-reharmonized). Sensitivities (no products): `--fft-1e-3`
(R6: the Fourier blur zeroed below 1e-3), `--legacy-blur` (the legacy blur, zeroed below 1e-9).

`--monthly` (2.1): the monthly dataset's reharmonization (the owner's choice, 2026-12-06). Every step above,
unchanged, on each year's mean of the monthly images (monthly_rh.yearly): c0 on those means; the floor F on the
monthly images (monthly_rh.floor_F); the VIIRS side's year t, the mean of its monthly V*. The products are
monthly: a reconstructed month (to 2012-03) is m(R_t) x exp(ln L), a VIIRS month m(V*_t). Outputs
results/viirs_like_monthly.json, work/reharmonize/viirs_like_monthly_links.csv and
work/reharmonize/products/viirs-like-monthly/{mean,pw}/ (assemble_rh_monthly.py merges them).
"""
import pickle            # the stage cache: written and read only by this script, in work/
import sys

import numpy as np
import pandas as pd

from common import WORK, Stat, design, fifths, members_domain, record, src, write_cog
from link import anchor, error_scales, groups, noise_by_fifth, shift_by_fifth, shrink_t
from viirs_like import STEP_YEAR, VIIRS_YEARS, Emulator, floor_F, offset_c0, vstar

SERIES = 'viirs-like'
LIT = 0.0          # a lit pixel: above its side's floor (V* >= F = 0.18 nW; R >= 0.05 nW) (R3)
RECON = list(range(1992, 2012))
ORIGINS = list(range(1996, 2009))
VS_ANCHOR = [2013, 2014, 2015, 2016]
TRUNC = None if '--legacy-blur' in sys.argv else ('fft:1e-3' if '--fft-1e-3' in sys.argv else 4.0)
MONTHLY = '--monthly' in sys.argv
assert not (MONTHLY and TRUNC != 4.0), '--monthly runs the primary blur only'
TAG = 'viirs_like' + ('_monthly' if MONTHLY else {None: '_legacy_blur', 'fft:1e-3': '_fft_1e-3', 4.0: ''}[TRUNC])


def source(year):
    """The image of a year the fit uses: the annual source, or (--monthly) the mean of the year's monthly images."""
    if MONTHLY:
        from monthly_rh import yearly
        return yearly(year)
    return src(SERIES, year)


def main():
    from aggregate import Mean
    from dmsp_like import repair
    from members import pairs
    WORK.mkdir(parents=True, exist_ok=True)
    stats = {k: Stat(SERIES, k) for k in ('mean', 'pw')}
    gids = stats['mean'].geo_id
    Q, dept = fifths(gids)
    dom = members_domain(SERIES)
    u, f = pairs(SERIES)
    uop = np.full(dom.size, -1); uop[f] = u

    _mm = {}

    def summary(img, year):
        """Per measure: (m, m x N, lit pixel count) over the measure's pixel set."""
        out = {}
        for k, op in stats.items():
            key = (year, k == 'mean')
            if key not in _mm:
                _mm[key] = Mean(SERIES, year, mask=(k == 'mean'))
            mm = _mm[key]
            _, _, nlit = mm.of(img, where=img > LIT)
            out[k] = (op(img, year), op.total(img, year), nlit)
        return out

    def usable(s):
        m, tot, nlit = s
        return (m > 0) & (tot >= 1.0) & (nlit >= 2)

    stage = WORK / f'{TAG}_stage.pkl'
    if '--links-only' in sys.argv:
        c0, off, F, floors, BT, rS, s13, vS = pickle.loads(stage.read_bytes())
    else:
        c0, off, F, floors, BT, rS, s13, vS = pixel_stage(stats, gids, Q, dept, dom, uop, summary, usable)
        stage.write_bytes(pickle.dumps((c0, off, F, floors, BT, rS, s13, vS)))
    rsum = rS.__getitem__

    # 4. the links -------------------------------------------------------------------------------------------
    res = dict(c0=c0, c0_legacy=0.08524880930781359, offset=off, floor=F, floors=floors, blur_truncate=TRUNC,
               emulator=dict(kind='E2', sigma_s=1, dmsp_2009='repaired'), origins=ORIGINS, measures={})
    links = []
    n = len(gids)

    def lnu(sm):
        return np.log(np.where(usable(sm), sm[0], np.nan))

    def year_noise(L, starts):
        """residual variance of lines through 4-year windows of ln m (s2 = RSS / 2), by fifth"""
        out = []
        for w0 in starts:
            yrs = list(range(w0, w0 + 4))
            Lw = np.stack([L[t] for t in yrs], axis=1)
            okw = np.isfinite(Lw).all(axis=1)
            tt = np.array(yrs, float)
            Xw = np.stack([np.ones(4), tt - tt.mean()], axis=1)
            r = Lw[okw] - Lw[okw] @ np.linalg.pinv(Xw).T @ Xw.T
            out.append(pd.DataFrame(dict(q=Q[okw], s2=(r ** 2).sum(axis=1) / 2)))
        R_ = pd.concat(out)
        return noise_by_fifth(R_.q.to_numpy(), R_.s2.to_numpy())

    for k in stats:
        lnV = {t: lnu(vS[t][k]) for t in VIIRS_YEARS}
        lnR = {t: lnu(rsum(t)[k]) for t in RECON}
        # each side's year noise (R4): VIIRS windows that do not cross January 2017; reconstruction 1993-2011
        s2V = year_noise(lnV, (2013, 2017, 2018, 2019, 2020, 2021))
        s2R = year_noise(lnR, range(1993, 2009))
        # VIIRS side: 2013. A unit not usable in 2013 takes its first usable year t of 2014-2016, less its fifth's
        # median change of ln m from 2013 to t; the spread of that change (MAD^2) is added to its variance (R3).
        aV = lnV[2013].copy()
        year_used = np.where(np.isfinite(aV), 2013, 0)
        shift_var = np.zeros(n)
        for t in (2014, 2015, 2016):
            sh_t = shift_by_fifth(Q, lnV[t] - lnV[2013])
            take = (year_used == 0) & np.isfinite(lnV[t])
            aV[take] = lnV[t][take] - np.array([sh_t[q][0] for q in Q[take]])
            shift_var[take] = np.array([sh_t[q][1] for q in Q[take]])
            year_used[take] = t
        # reconstruction side: R^2013, emulated from base 2011
        aR = lnu(s13[k])
        lnL = aV - aR
        # error variance: the one-year backtest (horizon 2) + both sides' year noise + the shift's spread
        B = BT[BT.measure == k]
        sc = error_scales(B.err_single_h2.to_numpy(), B.fifth.to_numpy(), B.origin.to_numpy())
        sc_multi = error_scales(B.err.to_numpy(), B.fifth.to_numpy(), B.origin.to_numpy())
        s2 = (np.array([sc[q]['sd'] ** 2 for q in Q]) + np.array([s2V[q] for q in Q]) + np.array([s2R[q] for q in Q])
              + shift_var)
        has = np.isfinite(lnL)
        grp, gmap = groups(Q, has)
        X, names = design(grp, dept)
        sh = shrink_t(lnL, s2, X, grp)
        common = np.array([sc[q]['common_sd'] for q in Q])
        total_sd = np.sqrt(sh['sd'] ** 2 + common ** 2)
        # sensitivity (R4 as first run): lines through 2013-2016 (VIIRS) and the 2011 base on 2008-2011's line
        LV = np.stack([lnV[t] for t in VS_ANCHOR], axis=1)
        okV = np.isfinite(LV)
        aV_m, _, _ = anchor(np.nan_to_num(LV), VS_ANCHOR, 2013, okV)
        LR = np.stack([lnR[t] for t in (2008, 2009, 2010, 2011)], axis=1)
        okR = np.isfinite(LR)
        levR, _, _ = anchor(np.nan_to_num(LR), [2008, 2009, 2010, 2011], 2011, okR)
        d11 = np.where(np.isfinite(levR) & okR[:, -1], LR[:, -1] - levR, 0.0)
        lnL_multi = aV_m - (aR - d11)
        links.append(pd.DataFrame({'geo_id': gids, 'measure': k, 'fifth': Q, 'dept': dept, 'a_viirs': aV, 'a_recon': aR,
                                   'viirs_year_used': year_used, 'shift_var': shift_var, 'ln_L_hat': lnL, 'sigma2': s2,
                                   'ln_L': sh['post'], 'sd_posterior': sh['sd'], 'common_sd': common, 'sd': total_sd,
                                   'weight': sh['weight'], 'lam': sh['lam'], 'prior': sh['prior'],
                                   'identified': has.astype(int), 'group': grp, 'ln_L_hat_multi': lnL_multi}))
        res['measures'][k] = dict(
            identified=int(has.sum()), identified_by_fifth={int(q): int((has & (Q == q)).sum()) for q in range(1, 6)},
            viirs_dark_2013_linked_later=int((has & (year_used > 2013)).sum()),
            viirs_year_used={int(t): int((has & (year_used == t)).sum()) for t in (2013, 2014, 2015, 2016)}, groups=gmap,
            backtest=sc, backtest_multi_year=sc_multi, s2_viirs_by_fifth=s2V, s2_recon_by_fifth=s2R,
            tau2=sh['tau2'], beta=dict(zip(names, sh['beta'])), beta_se=dict(zip(names, sh['beta_se'])),
            df_correction=sh['df_correction'], em_iterations=sh['iterations'],
            median_ln_L_by_fifth={int(q): float(np.median(sh['post'][Q == q])) for q in range(1, 6)},
            median_sd_by_fifth={int(q): float(np.median(total_sd[Q == q])) for q in range(1, 6)},
            median_weight_by_fifth={int(q): float(np.median(sh['weight'][(Q == q) & has])) if (has & (Q == q)).any() else None
                                    for q in range(1, 6)},
            raw_ln_L_by_fifth={int(q): dict(median=float(np.median(lnL[has & (Q == q)])), n=int((has & (Q == q)).sum()))
                               for q in range(1, 6) if (has & (Q == q)).sum() >= 3})
        print(k, 'identified', int(has.sum()), 'tau2', {g: round(v, 3) for g, v in sh['tau2'].items()},
              'sd by fifth', {q: round(v, 3) for q, v in res['measures'][k]['median_sd_by_fifth'].items()}, flush=True)
    LK = pd.concat(links)
    LK.to_csv(WORK / f'{TAG}_links.csv', index=False, float_format='%.10g')

    # 5. products (core columns; phase 4 adds the documentation columns) ---------------------------------
    if MONTHLY:
        res['monthly'] = MONTHLY_RES
        products_monthly(LK, stats, BT, rsum, c0, F)
    elif TRUNC == 4.0:
        products(LK, vS, rsum, stats, BT)
    record(TAG, res)


def pixel_stage(stats, gids, Q, dept, dom, uop, summary, usable):
    """Stages 1-3 and the summaries the links need (slow: cached in work/ for --links-only)."""
    from dmsp_like import repair
    # 1. pixel corrections ------------------------------------------------------------------------------
    V = {y: source(y) for y in VIIRS_YEARS}
    off = offset_c0(V, dom, uop, dept)
    c0 = off['c0']
    if MONTHLY:
        import monthly_rh
        F, mfloors = monthly_rh.floor_F(c0, dom)
        top = max(mfloors, key=lambda p: mfloors[p]['q001'])
        floors = dict(by='month', binding_month=top, binding=mfloors[top],
                      q001_by_year={y: max(v['q001'] for p, v in mfloors.items() if p.startswith(f'{y}-')) for y in VIIRS_YEARS})
        VS = {y: monthly_rh.vstar_yearly(y, c0, F) for y in VIIRS_YEARS}
        # the January 2017 offset left in the yearly means once each month is corrected (a diagnostic: months
        # the source records as 0 are not corrected, so the means move by less than c0)
        Vc = {y: np.mean([monthly_rh.vstar(monthly_rh.month(p), p, c0, 0.0) for p in monthly_rh.months_of(y, 'viirs')], axis=0)
              for y in VIIRS_YEARS}
        MONTHLY_RES['c0_left_in_yearly_means'] = offset_c0(Vc, dom)['c0']
        del Vc
    else:
        F, floors = floor_F(V, c0, dom)
        VS = {y: vstar(V[y], y, c0, F) for y in VIIRS_YEARS}
    del V
    print(f'c0 {c0:.6f} nW (legacy 0.085249), F {F}', flush=True)

    # 2. emulator (DMSP 2009 repaired) -------------------------------------------------------------------
    rep = WORK / 'dmsp_2009_repaired.tif'
    if not rep.exists():
        write_cog(rep, repair(src('dmsp-like', 2009), src('dmsp-like', 2008), src('dmsp-like', 2010))[0], 'dmsp-like',
                  dict(meaning='DMSP-like 2009 with the top-coding repair'), dtype='float64')
    emu = Emulator(dom, TRUNC, dmsp_override={2009: rep}, source=source if MONTHLY else None)

    # 3. backtest -------------------------------------------------------------------------------------------
    rS = {}

    def rsum(y):
        if y not in rS:
            rS[y] = summary(emu.r(y), y)
        return rS[y]

    rows = []
    for b in ORIGINS:
        h = emu.fit_h(list(range(1993, b + 1)))
        hat = emu.predict(b, b + 2, h)
        sh = summary(hat, b + 2)
        for k in stats:
            L = np.stack([np.log(np.where(usable(rsum(t)[k]), rsum(t)[k][0], np.nan)) for t in range(b - 3, b + 1)], axis=1)
            okb = np.isfinite(L)
            lev, _, _ = anchor(np.nan_to_num(L), list(range(b - 3, b + 1)), b, okb)
            d = np.where(np.isfinite(lev) & okb[:, -1], L[:, -1] - lev, 0.0)
            aR = np.where(usable(sh[k]), np.log(np.where(sh[k][0] > 0, sh[k][0], 1)) - d, np.nan)
            T = np.stack([np.log(np.where(usable(rsum(t)[k]), rsum(t)[k][0], np.nan)) for t in (b + 1, b + 2, b + 3)], axis=1)
            truth = T.mean(axis=1)
            single = np.where(usable(sh[k]) & usable(rsum(b + 2)[k]),
                              np.log(np.where(sh[k][0] > 0, sh[k][0], 1)) - np.log(np.where(rsum(b + 2)[k][0] > 0, rsum(b + 2)[k][0], 1)), np.nan)
            rows.append(pd.DataFrame(dict(geo_id=gids, measure=k, origin=b, fifth=Q, err=aR - truth, err_single_h2=single)))
        print(f'backtest origin {b} done', flush=True)
    BT = pd.concat(rows)
    BT.to_csv(WORK / f'{TAG}_backtest_errors.csv', index=False, float_format='%.10g')

    # the 2013 prediction from base 2011 and the VIIRS-side summaries
    h11 = emu.fit_h(list(range(1993, 2012)))
    hat13 = emu.predict(2011, 2013, h11)
    s13 = summary(hat13, 2013)
    vS = {y: summary(VS[y], y) for y in VIIRS_YEARS}
    for y in RECON:
        rsum(y)
    return c0, off, F, floors, BT, rS, s13, vS


MONTHLY_RES = {}


def placebo_tasks(lk, k, BT, rsum):
    """The family's placebo tasks (the backtest) with persistence as the baseline."""
    B = BT[BT.measure == k][['geo_id', 'origin', 'fifth', 'err_single_h2']].rename(columns={'origin': 'task', 'err_single_h2': 'err'})
    pers = []
    for b in sorted(B.task.unique()):
        mb, mt = rsum(b)[k], rsum(b + 2)[k]
        use = lambda sm: (sm[0] > 0) & (sm[1] >= 1.0) & (sm[2] >= 2)
        ok = use(mb) & use(mt)
        e = np.where(ok, np.log(np.where(ok, mb[0], 1)) - np.log(np.where(ok, mt[0], 1)), np.nan)
        pers.append(pd.DataFrame(dict(geo_id=lk.index, task=b, err_persistence=e)))
    B = B.merge(pd.concat(pers), on=['geo_id', 'task'])
    B.insert(2, 'target_year', B.task + 2)
    return B.sort_values(['task', 'geo_id'])


def products_monthly(LK, stats, BT, rsum, c0, F):
    """The monthly products of each family: the 1.0 columns of products(), by month."""
    import monthly_rh
    from common import product_dir
    from registry import MONTHS, SHARED, MSERIES, era_of, phase_of
    S = MSERIES['viirs-like-monthly']
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    rows = {k: [] for k in stats}
    lks = {k: LK[LK.measure == k].set_index('geo_id') for k in stats}
    for t in MONTHS:
        y, era = int(t[:4]), era_of(S, t)
        x = monthly_rh.month(t)
        img = x if era == 1 else monthly_rh.vstar(x, t, c0, F)
        for k, op in stats.items():
            lk = lks[k]
            m = op(img, y)
            if era == 1:
                miss = ~(m > 0)
                v = m * np.exp(lk.ln_L.to_numpy())
                lo = m * np.exp(lk.ln_L.to_numpy() - 1.96 * lk.sd.to_numpy())
                hi = m * np.exp(lk.ln_L.to_numpy() + 1.96 * lk.sd.to_numpy())
                rs = m
            else:
                miss = np.zeros(len(m), bool)
                v = lo = hi = m
                rs = m / np.exp(lk.ln_L.to_numpy())
            rows[k].append(pd.DataFrame(dict(geo_id=lk.index, year=y, month=int(t[5:]), period=t, era=era,
                                             viirs_phase=phase_of(S, t), value=v, lo=lo, hi=hi, rs=rs,
                                             flag_missing=miss.astype(int))))
        if t.endswith('-12'):
            print('products', t, flush=True)
    for k in stats:
        lk = lks[k]
        P = pd.concat(rows[k])
        name = 'ntl_mean_rh' if k == 'mean' else 'ntl_pw_rh'
        P = P.rename(columns={'value': name, 'lo': f'{name}_lo', 'hi': f'{name}_hi', 'rs': f'{name}_rs',
                              'flag_missing': 'flag_rh_dark'})
        P[f'ln_{name}'] = np.log(P[name].where(P[name] > 0))
        for c in ('ln_L', 'sd', 'common_sd', 'weight', 'identified'):
            P['link_' + c.replace('ln_L', 'ln')] = P.geo_id.map(lk[c])
        P = P.merge(U[['geo_id', 'ine_mun_id', 'mun_name', 'dept', 'fifth']], on='geo_id').sort_values(['geo_id', 'period'])
        out = product_dir('viirs-like-monthly', k)
        (out / 'data').mkdir(parents=True, exist_ok=True)
        P.to_csv(out / 'data' / 'panel.csv', index=False, float_format='%.15g')
        print('wrote', out / 'data' / 'panel.csv', len(P), 'rows', flush=True)
        lk.drop(columns=['measure']).reset_index().to_csv(out / 'data' / 'links.csv', index=False, float_format='%.15g')
        (out / 'validation').mkdir(parents=True, exist_ok=True)
        placebo_tasks(lk, k, BT, rsum).to_csv(out / 'validation' / 'placebo_tasks.csv', index=False, float_format='%.15g')


def products(LK, vS, rsum, stats, BT):
    from common import product_dir
    from registry import SHARED
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str, 'ine_mun_id': str})
    for k in stats:
        lk = LK[LK.measure == k].set_index('geo_id')
        rows = []
        for y in RECON + VIIRS_YEARS:
            if y <= 2011:
                m = rsum(y)[k][0]
                miss = ~(m > 0)                                # dark: the value is 0 x L = 0, flagged
                v = m * np.exp(lk.ln_L.to_numpy())
                lo = m * np.exp(lk.ln_L.to_numpy() - 1.96 * lk.sd.to_numpy())
                hi = m * np.exp(lk.ln_L.to_numpy() + 1.96 * lk.sd.to_numpy())
                rs = m
                era, phase = 1, 0
            else:
                m = vS[y][k][0]
                miss = np.zeros(len(m), bool)
                v = lo = hi = m
                rs = m / np.exp(lk.ln_L.to_numpy())
                era, phase = 2, (1 if y < STEP_YEAR else 2)
            rows.append(pd.DataFrame(dict(geo_id=lk.index, year=y, era=era, viirs_phase=phase, partial_year=int(y in (1992, 2012)),
                                          value=v, lo=lo, hi=hi, rs=rs, flag_missing=miss.astype(int))))
        P = pd.concat(rows)
        name = 'ntl_mean_rh' if k == 'mean' else 'ntl_pw_rh'
        P = P.rename(columns={'value': name, 'lo': f'{name}_lo', 'hi': f'{name}_hi', 'rs': f'{name}_rs',
                              'flag_missing': 'flag_rh_dark'})
        P[f'ln_{name}'] = np.log(P[name].where(P[name] > 0))
        for c in ('ln_L', 'sd', 'common_sd', 'weight', 'identified'):
            P['link_' + c.replace('ln_L', 'ln')] = P.geo_id.map(lk[c])
        P = P.merge(U[['geo_id', 'ine_mun_id', 'mun_name', 'dept', 'fifth']], on='geo_id').sort_values(['geo_id', 'year'])
        out = product_dir(SERIES, k)
        (out / 'data').mkdir(parents=True, exist_ok=True)
        P.to_csv(out / 'data' / 'panel.csv', index=False, float_format='%.15g')   # 15 digits: the EE check paints link_ln
        print('wrote', out / 'data' / 'panel.csv', len(P), 'rows', flush=True)
        # the per-unit link table, and the placebo tasks (the backtest) with persistence as the baseline
        lk.drop(columns=['measure']).reset_index().to_csv(out / 'data' / 'links.csv', index=False, float_format='%.15g')
        B = BT[BT.measure == k][['geo_id', 'origin', 'fifth', 'err_single_h2']].rename(columns={'origin': 'task', 'err_single_h2': 'err'})
        pers = []
        for b in sorted(B.task.unique()):
            mb, mt = rsum(b)[k], rsum(b + 2)[k]
            use = lambda sm: (sm[0] > 0) & (sm[1] >= 1.0) & (sm[2] >= 2)
            ok = use(mb) & use(mt)
            e = np.where(ok, np.log(np.where(ok, mb[0], 1)) - np.log(np.where(ok, mt[0], 1)), np.nan)
            pers.append(pd.DataFrame(dict(geo_id=lk.index, task=b, err_persistence=e)))
        B = B.merge(pd.concat(pers), on=['geo_id', 'task'])
        B.insert(2, 'target_year', B.task + 2)
        (out / 'validation').mkdir(parents=True, exist_ok=True)
        B.sort_values(['task', 'geo_id']).to_csv(out / 'validation' / 'placebo_tasks.csv', index=False, float_format='%.15g')


if __name__ == '__main__':
    main()
