"""Step 6: the pre-registered tests (PREREGISTRATION.md) and the figures.

Series tested (municipal total light):
  raw     the source rasters aggregated with the step-1 weights (= the published ntl_sum)
  A       pre-registered: reconstruction 1992-2011, H(V*) 2012-2024
  B       pre-registered: V* 2012-2024, reconstruction x H-link before
  B'      amended (Amendment 2), the published reharmonized series: V* 2012-2024, reconstruction x
          the link through the emulated 2013 before

v1.1 (Amendment 3): the same seam tests for the population-weighted mean (B-1pw, B-2pw), its link
calibration (LC-1pw), V-1pw and the external benchmark with PW.

Outputs: outputs/validation/s6_validate.json, outputs/figures/fig{1..6}_*.png
"""
import json

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from common import (ASSETS, CENSUS, FIG, OUT, ROOT, SEED, VAL, WORK, Zonal, design, load, panel, read, record,  # noqa: E402
                    sha256, shrink, viirs_path)

PRE = ROOT / 'PREREGISTRATION.md'
P = pd.read_csv(OUT / 'panel' / 'ntl_reharmonized_bolivia343_panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
PR = pd.read_csv(VAL / 'preregistered_products.csv', dtype={'geo_id': str})
pan = panel()
piv = lambda df, col: df.pivot(index='geo_id', columns='year', values=col)
S = {'raw': piv(P, 'ntl_sum_raw'), 'A': piv(PR, 'ntl_sum_A'), 'B': piv(PR, 'ntl_sum_B'), "B'": piv(P, 'ntl_sum_rh')}
ids = S['raw'].index
Q = P[P.year == 2011].set_index('geo_id').fifth_2011.reindex(ids)
dept = P[P.year == 2011].set_index('geo_id').dept.reindex(ids)
WIN2 = [(a, a + 2) for a in range(1993, 2010)] + [(a, a + 2) for a in range(2013, 2023)]
WIN1 = [(a, a + 1) for a in range(2013, 2024)]


def lg(df):
    return np.log(df.where(df > 0))


def fifth_change(s, a, b):
    L = lg(s)
    return (L[b] - L[a]).groupby(Q).median().to_dict()


def national_change(s, a, b):
    m = (s[a] > 0) & (s[b] > 0)
    return float(np.log(s.loc[m, b].sum() / s.loc[m, a].sum()))


def seam_tests(s):
    ch = {w: fifth_change(s, *w) for w in WIN2}
    seam = fifth_change(s, 2011, 2013)
    per = {int(q): dict(change=seam[q], lo=min(ch[w][q] for w in WIN2), hi=max(ch[w][q] for w in WIN2)) for q in range(1, 6)}
    for v in per.values():
        v['passed'] = bool(v['lo'] <= v['change'] <= v['hi'])
    grads = [ch[w][1] - ch[w][4] for w in WIN2]
    g = seam[1] - seam[4]
    nats = [national_change(s, *w) for w in WIN2]
    n = national_change(s, 2011, 2013)
    return dict(fifths=per, all_fifths_passed=all(v['passed'] for v in per.values()),
                gradient=dict(value=g, lo=min(grads), hi=max(grads), passed=bool(min(grads) <= g <= max(grads))),
                national=dict(value=n, lo=min(nats), hi=max(nats), passed=bool(min(nats) <= n <= max(nats))))


def step_test(s):
    ch = {w: fifth_change(s, *w) for w in WIN1}
    out = {}
    for q in range(1, 6):
        typ = [ch[w][q] for w in WIN1 if w != (2016, 2017)]
        v = ch[(2016, 2017)][q]
        out[int(q)] = dict(change=v, lo=min(typ), hi=max(typ), passed=bool(min(typ) <= v <= max(typ)))
    return dict(fifths=out, passed=all(v['passed'] for v in out.values()))


seam = {k: seam_tests(v) for k, v in S.items()}
step = {'A': step_test(S['A']), 'V*': step_test(S["B'"])}
tests = {
    'A-1': seam['A']['all_fifths_passed'], 'A-2': seam['A']['gradient']['passed'], 'A-3': seam['A']['national']['passed'],
    'A-4': step['A']['passed'],
    'B-1': seam['B']['all_fifths_passed'], 'B-2': seam['B']['gradient']['passed'],
    "B'-1": seam["B'"]['all_fifths_passed'], "B'-2": seam["B'"]['gradient']['passed'],
    'V-1 (reported)': step['V*']['passed'],
}

# ---- v1.1 (Amendment 3): the population-weighted mean --------------------------------------------------
SPW = {'raw': piv(P, 'ntl_pw_raw'), "B'": piv(P, 'ntl_pw_rh')}
seam_pw = {k: seam_tests(v) for k, v in SPW.items()}
step_pw = step_test(SPW["B'"])
tests['B-1pw'] = seam_pw["B'"]['all_fifths_passed']
tests['B-2pw'] = seam_pw["B'"]['gradient']['passed']
tests['V-1pw (reported)'] = step_pw['passed']

# ---- SB: synthetic back-cast inside the VIIRS era (pre-registered B's H-link) ----------------------------
H = S['A'][list(range(2013, 2025))]
Vs = S['B'][list(range(2013, 2025))]
Wp = [2021, 2022, 2023, 2024]
okW = np.all([(Vs[t] > 0) & (H[t] > 0) for t in Wp], axis=0)
lr = np.stack([np.log(Vs[t].where(Vs[t] > 0)) - np.log(H[t].where(H[t] > 0)) for t in Wp], axis=1)
lnL = np.where(okW, np.log(sum(Vs[t] for t in Wp)) - np.log(sum(H[t] for t in Wp)), np.nan)
s2 = np.where(okW, np.maximum(np.nanvar(lr, axis=1, ddof=1) / len(Wp), 1e-4), 1.0)
X, _ = design(Q.values, dept.values)
shp = shrink(lnL, s2, X)
sb = {}
cover = []
for t in range(2013, 2021):
    pred = np.log(H[t].where(H[t] > 0)) + shp['post']
    e = pred - np.log(Vs[t].where(Vs[t] > 0))
    m = e.notna() & okW
    sb[2021 - t] = dict(year=t, median_abs_err=float(np.median(np.abs(e[m]))), n=int(m.sum()))
    cover += list((np.abs(e[m]) <= 1.96 * shp['sd'][m.values]).values)
sb_res = dict(by_horizon=sb, coverage_95=float(np.mean(cover)), tau2=shp['tau2'],
              SB1=all(v['median_abs_err'] <= 0.15 for v in sb.values()), SB2=float(np.mean(cover)) >= 0.85)
tests['SB-1'], tests['SB-2'] = sb_res['SB1'], sb_res['SB2']

# ---- LC-1: calibration of the emulator-error variance on held-out tasks ---------------------------------
s5 = load('s5_products')
sig = {int(q): np.sqrt(v) for q, v in s5['link']['sigma2_by_fifth'].items()}
err = pd.read_csv(WORK / 'emulator_unit_errors.csv', dtype={'geo_id': str}).dropna(subset=['err'])
held = err[((err.task == 'test') & (err.target == 2011)) | (err.task == 'amendment1')].copy()
held['z'] = held.err / held.fifth.map(sig)
lc = dict(pooled=float((held.z.abs() <= 1.96).mean()), n=int(len(held)),
          by_task={t: float((g.z.abs() <= 1.96).mean()) for t, g in held.groupby('task')},
          by_fifth={int(q): float((g.z.abs() <= 1.96).mean()) for q, g in held.groupby('fifth')})
lc['LC1'] = lc['pooled'] >= 0.85
tests['LC-1'] = lc['LC1']
sig_pw = {int(q): np.sqrt(v) for q, v in s5['link_pw']['sigma2_by_fifth'].items()}
held_pw = err[((err.task == 'test') & (err.target == 2011)) | (err.task == 'amendment1')].dropna(subset=['err_pw']).copy()
held_pw['z'] = held_pw.err_pw / held_pw.fifth.map(sig_pw)
lc_pw = dict(pooled=float((held_pw.z.abs() <= 1.96).mean()), n=int(len(held_pw)),
             by_task={t: float((g.z.abs() <= 1.96).mean()) for t, g in held_pw.groupby('task')},
             by_fifth={int(q): float((g.z.abs() <= 1.96).mean()) for q, g in held_pw.groupby('fifth')})
tests['LC-1pw'] = lc_pw['pooled'] >= 0.85

# ---- external benchmark (reported): census changes 2001 -> 2012 ------------------------------------------
cb = pd.read_csv(CENSUS, dtype={'geo_id': str}); ab = pd.read_csv(ASSETS, dtype={'geo_id': str})
c01, c12 = cb[cb.census_year == 2001].set_index('geo_id'), cb[cb.census_year == 2012].set_index('geo_id')
a01, a12 = ab[ab.census_year == 2001].set_index('geo_id'), ab[ab.census_year == 2012].set_index('geo_id')
area = pan[pan.year == 2011].set_index('geo_id').area_ea_km2
C = pd.DataFrame({'d_elec': c12.elec_rate - c01.elec_rate, 'd_asset': a12.asset_index - a01.asset_index,
                  'elec01': c01.elec_rate, 'l01': lg(S['raw'])[2001], 'lpop': np.log(c12.pop_census),
                  'larea': np.log(area)}).reindex(ids)
D = pd.DataFrame({k: lg(v)[2013] - lg(v)[2001] for k, v in S.items()})
m = C.notna().all(axis=1) & D.notna().all(axis=1)


def partial_r(y, x, Cm):
    Cm = np.c_[np.ones(len(Cm)), Cm]
    ry = y - Cm @ np.linalg.lstsq(Cm, y, rcond=None)[0]
    rx = x - Cm @ np.linalg.lstsq(Cm, x, rcond=None)[0]
    return float(np.corrcoef(ry, rx)[0, 1])


ext = {'n': int(m.sum())}
Cm = C.loc[m, ['elec01', 'l01', 'lpop', 'larea']].values
rng = np.random.default_rng(SEED)
draws = [rng.integers(0, m.sum(), m.sum()) for _ in range(2000)]
for b in ('d_elec', 'd_asset'):
    y = C.loc[m, b].values
    ext[b] = {k: partial_r(y, D.loc[m, k].values, Cm) for k in S}
    for k in ('A', 'B', "B'"):
        diffs = [partial_r(y[i], D.loc[m, k].values[i], Cm[i]) - partial_r(y[i], D.loc[m, 'raw'].values[i], Cm[i]) for i in draws]
        ext[b][f'{k}_minus_raw_ci'] = [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]

# external benchmark with the population-weighted mean (v1.1)
Cpw = C.copy(); Cpw['l01'] = lg(SPW['raw'])[2001].reindex(ids)
Dpw = pd.DataFrame({k: lg(v)[2013] - lg(v)[2001] for k, v in SPW.items()})
mp = Cpw.notna().all(axis=1) & Dpw.notna().all(axis=1)
Cmp = Cpw.loc[mp, ['elec01', 'l01', 'lpop', 'larea']].values
rng_pw = np.random.default_rng(SEED)
draws_pw = [rng_pw.integers(0, mp.sum(), mp.sum()) for _ in range(2000)]
ext_pw = {'n': int(mp.sum())}
for b in ('d_elec', 'd_asset'):
    y = Cpw.loc[mp, b].values
    ext_pw[b] = {k: partial_r(y, Dpw.loc[mp, k].values, Cmp) for k in SPW}
    diffs = [partial_r(y[i], Dpw.loc[mp, "B'"].values[i], Cmp[i]) - partial_r(y[i], Dpw.loc[mp, 'raw'].values[i], Cmp[i]) for i in draws_pw]
    ext_pw[b]["B'_minus_raw_ci"] = [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]

# ---- descriptive: what each era says about the dim units ------------------------------------------------------
desc = {}
for q in range(1, 6):
    u = Q == q
    desc[q] = dict(census_d_elec_2001_2012=float(C.d_elec[u].median()),
                   recon_change_2001_2011=float((lg(S['raw'])[2011] - lg(S['raw'])[2001])[u].median()),
                   rh_change_2011_2013=float((lg(S["B'"])[2013] - lg(S["B'"])[2011])[u].median()),
                   raw_change_2011_2013=float((lg(S['raw'])[2013] - lg(S['raw'])[2011])[u].median()),
                   vstar_change_2013_2024=float((lg(S["B'"])[2024] - lg(S["B'"])[2013])[u].median()),
                   A_change_2013_2024=float((lg(S['A'])[2024] - lg(S['A'])[2013])[u].median()))

# ---- pixel overlap across the seam (reported) ----------------------------------------------------------------
Z = Zonal(); M = Z.mask


def jac(a, b):
    a, b = a.ravel()[M] > 0.4, b.ravel()[M] > 0.4
    return float((a & b).sum() / (a | b).sum())


R09, R11 = read(viirs_path(2009)), read(viirs_path(2011))
A13, A15 = read(WORK / 'a' / 'a_2013.tif'), read(WORK / 'a' / 'a_2015.tif')
V13 = read(viirs_path(2013))
jacc = dict(raw_2011_2013=jac(R11, V13), A_2011_2013=jac(R11, A13), recon_2009_2011=jac(R09, R11), A_2013_2015=jac(A13, A15))
prior_share = float(((P.link_source == 'prior') & (P.era == 1) & P.ntl_sum_rh.notna()).sum() / ((P.era == 1) & P.ntl_sum_rh.notna()).sum())

res = dict(preregistration_sha256=sha256(PRE), tests=tests, seam=seam, step_2016_2017=step, synthetic_backcast=sb_res,
           link_calibration=lc, external=ext, by_fifth=desc, jaccard=jacc, rh_era1_share_prior_link=prior_share,
           emulator=dict(passed=load('s3_emulator')['passed'], bars=load('s3_emulator')['bars']),
           operator=dict(passed=load('s4_operator')['passed'], bars=load('s4_operator')['bars']),
           step2017=dict(c0=load('s2_step2017')['c0'], floor=load('s2_step2017')['common_floor']),
           pw=dict(seam=seam_pw, step_2016_2017=step_pw, link_calibration=lc_pw, external=ext_pw,
                   prior_share_era1=float(((P.link_pw_source == 'prior') & (P.era == 1) & P.ntl_pw_rh.notna()).sum()
                                          / ((P.era == 1) & P.ntl_pw_rh.notna()).sum())))
record('s6_validate', res, inputs=[PRE, OUT / 'panel' / 'ntl_reharmonized_bolivia343_panel.csv', VAL / 'preregistered_products.csv'])

print('TESTS:', {k: ('PASS' if v else 'FAIL') for k, v in tests.items()})
for k in S:
    t = seam[k]
    print(f"seam {k:>4}: fifths " + ' '.join(f"{q}:{v['change']:+.2f}[{v['lo']:+.2f},{v['hi']:+.2f}]{'' if v['passed'] else 'x'}" for q, v in t['fifths'].items()) +
          f" | gradient {t['gradient']['value']:+.2f} [{t['gradient']['lo']:+.2f},{t['gradient']['hi']:+.2f}] | national {t['national']['value']:+.3f} [{t['national']['lo']:+.3f},{t['national']['hi']:+.3f}]")
print('step 2016-17:', {k: ' '.join(f"{q}:{v['change']:+.2f}{'' if v['passed'] else 'x'}" for q, v in t['fifths'].items()) for k, t in step.items()})
print('synthetic:', {h: round(v['median_abs_err'], 3) for h, v in sb.items()}, 'coverage', round(sb_res['coverage_95'], 3))
print('link calibration:', round(lc['pooled'], 3), lc['by_task'], {q: round(v, 2) for q, v in lc['by_fifth'].items()})
print('external partial r:', {b: {k: (round(v, 3) if not isinstance(v, list) else [round(x, 3) for x in v]) for k, v in ext[b].items()} for b in ('d_elec', 'd_asset')}, 'n', ext['n'])
print('by fifth:', json.dumps({q: {k: round(v, 3) for k, v in d.items()} for q, d in desc.items()}))
print('jaccard:', {k: round(v, 3) for k, v in jacc.items()}, '| prior-only share of era-1 values', round(prior_share, 3))
for k in SPW:
    t = seam_pw[k]
    print(f"PW seam {k:>4}: fifths " + ' '.join(f"{q}:{v['change']:+.2f}[{v['lo']:+.2f},{v['hi']:+.2f}]{'' if v['passed'] else 'x'}" for q, v in t['fifths'].items()) +
          f" | gradient {t['gradient']['value']:+.2f} [{t['gradient']['lo']:+.2f},{t['gradient']['hi']:+.2f}]")
print('PW step 2016-17:', ' '.join(f"{q}:{v['change']:+.2f}{'' if v['passed'] else 'x'}" for q, v in step_pw['fifths'].items()))
print('PW link calibration:', round(lc_pw['pooled'], 3), lc_pw['by_task'], {q: round(v, 2) for q, v in lc_pw['by_fifth'].items()})
print('PW external partial r:', {b: {k: (round(v, 3) if not isinstance(v, list) else [round(x, 3) for x in v]) for k, v in ext_pw[b].items()} for b in ('d_elec', 'd_asset')}, 'n', ext_pw['n'])

# =================================== figures ====================================================================
FIG.mkdir(parents=True, exist_ok=True)
C1, C2, C3 = '#257de0', '#f47230', '#00b894'                    # validated categorical slots 1-3
RAMP = ['#84b9f3', '#519ced', '#257de0', '#1b64be', '#0f4a96']  # validated ordinal ramp, Q1 -> Q5
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150})


def grid(ax):
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)


# fig 1: the seam by fifth
fig, ax = plt.subplots(figsize=(7.2, 4.2))
for q in range(1, 6):
    f = seam["B'"]['fifths'][q]
    ax.add_patch(plt.Rectangle((q - 0.32, f['lo']), 0.64, f['hi'] - f['lo'], color='#efefef', lw=0, zorder=0))
for k, c, dx in (('raw', C1, -0.18), ('A', C2, 0.0), ("B'", C3, 0.18)):
    ys = [seam[k]['fifths'][q]['change'] for q in range(1, 6)]
    ax.plot(np.arange(1, 6) + dx, ys, 'o', color=c, ms=8, mec='white', mew=2, zorder=3,
            label={'raw': 'Published series (raw)', 'A': 'Forward operator (A, pre-registered)', "B'": 'Reharmonized (B′)'}[k])
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(range(1, 6), ['Q1\ndimmest', 'Q2', 'Q3', 'Q4', 'Q5\nbrightest'])
ax.set_ylabel('Median change in ln total light, 2011→2013')
ax.set_title('The 2011→2012 seam by brightness fifth\n(grey: range of ordinary two-year changes, reharmonized series)', fontsize=10, loc='left')
grid(ax); ax.legend(frameon=False, fontsize=8, loc='upper right')
fig.tight_layout(); fig.savefig(FIG / 'fig1_seam_by_fifth.png'); plt.close(fig)

# fig 2: national total
yrs = sorted(P.year.unique())
nat_raw = P.groupby('year').ntl_sum_raw.sum()
nat_rh = P.groupby('year').ntl_sum_rh.sum(min_count=1)
lo = P.groupby('year').ntl_sum_rh_lo.sum(min_count=1); hi = P.groupby('year').ntl_sum_rh_hi.sum(min_count=1)
fig, ax = plt.subplots(figsize=(7.2, 4.0))
e1 = [y for y in yrs if y <= 2011]
ax.fill_between(e1, lo[e1] / 1e3, hi[e1] / 1e3, color=C3, alpha=0.18, lw=0, label='Reharmonized, sum of unit 95 % bounds (conservative)')
ax.plot(yrs, nat_raw / 1e3, color=C1, lw=2, label='Published series (raw)')
ax.plot(yrs, nat_rh / 1e3, color=C3, lw=2, label='Reharmonized (B′, VIIRS scale)')
top = ax.get_ylim()[1]
for x, txt, yy in ((2011.5, 'source changes\n(DMSP → VIIRS)', 0.97), (2016.5, 'VIIRS input\nchanges', 0.55)):
    ax.axvline(x, color=INK2, lw=0.8, ls=':'); ax.text(x + 0.3, top * yy, txt, fontsize=7.5, color=INK2, va='top')
ax.set_ylabel('National total light (thousand nW/cm²/sr × pixels)')
ax.set_title('National total light, 1992–2024', fontsize=10, loc='left')
grid(ax); ax.legend(frameon=False, fontsize=8, loc='lower right')
fig.tight_layout(); fig.savefig(FIG / 'fig2_national.png'); plt.close(fig)

# fig 3: the 2017 offset
s2j = load('s2_step2017')
bins = s2j['bins']
labs = [f"{b['lo']:g}–{b['hi']:g}" if b['hi'] != float('inf') and b['hi'] is not None else f"≥{b['lo']:g}" for b in bins['split_year']][1:]
xs = np.arange(len(labs))
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for key, c, lab in (('split_year', C1, 'Step at January 2017'), ('placebo_2015', C2, 'Placebo step at 2015'),
                    ('placebo_2020', C3, 'Placebo step at 2020')):
    ys = [b['c_median'] for b in bins[key]][1:]
    ax.plot(xs, ys, 'o-', color=c, lw=2, ms=7, mec='white', mew=1.5, label=lab)
ax.axhline(s2j['c0'], color=INK2, lw=0.8, ls='--')
ax.text(len(labs) - 0.5, s2j['c0'], f"offset removed: {s2j['c0']:.3f} nW", fontsize=8, color=INK2, va='bottom', ha='right')
ax.axvspan(-0.4, 3.4, color='#f4f4f4', zorder=0)
ax.set_xticks(xs, labs, rotation=0, fontsize=8)
ax.set_xlabel('Pixel brightness before the step, nW/cm²/sr')
ax.set_ylabel('Median per-pixel step (nW/cm²/sr)')
ax.set_ylim(-0.3, 0.4)
ax.text(1.5, -0.27, 'identification bins (placebos within ±0.05 nW)', ha='center', fontsize=8, color=INK2)
ax.set_title('The January 2017 step is an additive offset on dim lit pixels\n(bright bins: steps not identified, placebos large; axis clipped)', fontsize=10, loc='left')
grid(ax); ax.legend(frameon=False, fontsize=8, loc='upper left')
fig.tight_layout(); fig.savefig(FIG / 'fig3_step2017.png'); plt.close(fig)

# fig 4: median paths by fifth, raw vs reharmonized
fig, axs = plt.subplots(1, 2, figsize=(9, 4.0), sharey=True)
for ax, k, ttl in ((axs[0], 'raw', 'Published series (raw)'), (axs[1], "B'", 'Reharmonized (B′, VIIRS scale)')):
    L = lg(S[k])
    for q in range(1, 6):
        med = L[Q == q].median()
        for era in ([y for y in yrs if y <= 2011], [y for y in yrs if y >= 2012]):
            ax.plot(era, med[era], color=RAMP[q - 1], lw=2, label=f'Q{q}' if era[0] == 1992 else None)
    ax.axvline(2011.5, color=INK2, lw=0.8, ls=':')
    ax.set_title(ttl, fontsize=10, loc='left'); grid(ax)
axs[0].set_ylabel('Median ln total light')
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, [f'{x} (dimmest)' if x == 'Q1' else (f'{x} (brightest)' if x == 'Q5' else x) for x in l],
           title='Brightness fifth (2011)', frameon=False, fontsize=8, title_fontsize=8, loc='lower center', ncol=5)
fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(FIG / 'fig4_fifth_paths.png'); plt.close(fig)

# fig 5: why a forward operator cannot do it - H vs the emulated reconstruction, by fifth (2013, in sample)
s4j = load('s4_operator')
fig, ax = plt.subplots(figsize=(7.2, 3.8))
ins = [s4j['in_sample_2013']['fifth_median_err'][str(q)] for q in range(1, 6)]
oos = [s4j['out_of_sample_2012']['fifth_median_err'][str(q)] for q in range(1, 6)]
rawseam = [seam['raw']['fifths'][q]['change'] for q in range(1, 6)]
for ys, c, lab, dx in ((rawseam, C1, 'Raw seam, 2011→2013 change', -0.18), (ins, C2, 'Operator vs emulated reconstruction, 2013 (in sample)', 0.0),
                       (oos, C3, 'Operator vs emulated reconstruction, 2012 (out of sample)', 0.18)):
    ax.plot(np.arange(1, 6) + dx, ys, 'o', color=c, ms=8, mec='white', mew=2, label=lab)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(range(1, 6), ['Q1\ndimmest', 'Q2', 'Q3', 'Q4', 'Q5\nbrightest'])
ax.set_ylabel('Median log difference')
ax.set_title('A pixel operator reproduces the seam’s own pattern:\nthe reconstruction’s allocation is not a function of VIIRS', fontsize=10, loc='left')
grid(ax); ax.legend(frameon=False, fontsize=8, loc='upper right')
fig.tight_layout(); fig.savefig(FIG / 'fig5_operator_by_fifth.png'); plt.close(fig)
# fig 6 (v1.1): the seam by fifth for the population-weighted mean
fig, ax = plt.subplots(figsize=(7.2, 4.2))
for q in range(1, 6):
    f = seam_pw["B'"]['fifths'][q]
    ax.add_patch(plt.Rectangle((q - 0.32, f['lo']), 0.64, f['hi'] - f['lo'], color='#efefef', lw=0, zorder=0))
for k, c, dx in (('raw', C1, -0.12), ("B'", C3, 0.12)):
    ys = [seam_pw[k]['fifths'][q]['change'] for q in range(1, 6)]
    ax.plot(np.arange(1, 6) + dx, ys, 'o', color=c, ms=8, mec='white', mew=2, zorder=3,
            label={'raw': 'Published series (raw)', "B'": 'Reharmonized (B′)'}[k])
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(range(1, 6), ['Q1\ndimmest', 'Q2', 'Q3', 'Q4', 'Q5\nbrightest'])
ax.set_ylabel('Median change in ln PW mean, 2011→2013')
ax.set_title('Population-weighted mean: the seam (2011→2013) by brightness fifth\n(grey: range of ordinary two-year changes, reharmonized series)', fontsize=10, loc='left')
grid(ax); ax.legend(frameon=False, fontsize=8, loc='upper right')
fig.tight_layout(); fig.savefig(FIG / 'fig6_pw_seam_by_fifth.png'); plt.close(fig)
print('figures written:', sorted(p.name for p in FIG.glob('*.png')))
