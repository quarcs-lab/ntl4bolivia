"""Step 6: the pre-registered tests (PREREGISTRATION.md, steps 5-6) and the figures.

Series tested, for total light S and the population-weighted mean PW:
  raw  the source rasters with the step-1 weights (= the published ntl_sum / ntl_pw_mean)
  rh   the reharmonized series (derived scale)

Outputs: outputs/validation/s6_validate.json, outputs/figures/fig{1..4}_*.png
"""
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from common import (ASSETS, CENSUS, FIG, OUT, ROOT, SEED, STEP_YEAR, VAL, WORK, load, panel, record, sha256)  # noqa: E402

PRE = ROOT / 'PREREGISTRATION.md'
P = pd.read_csv(OUT / 'panel' / 'ntl_reharmonized_dmsplike_bolivia343_panel.csv', dtype={'geo_id': str, 'ine_mun_id': str})
piv = lambda col: P.pivot(index='geo_id', columns='year', values=col)
SER = {'S': {'raw': piv('ntl_sum_raw'), 'rh': piv('ntl_sum_rh')}, 'PW': {'raw': piv('ntl_pw_raw'), 'rh': piv('ntl_pw_rh')}}
ids = SER['S']['raw'].index
Q = P[P.year == 2013].set_index('geo_id').fifth_2011.reindex(ids)
WIN = [(a, a + 1) for a in range(1992, 2013) if 2009 not in (a, a + 1)] + [(a, a + 1) for a in range(2014, 2024)]
WIN_D = [(a, a + 1) for a in range(2014, 2024)]
MIN_N = 10


def lg(df):
    return np.log(df.where(df > 0))


def fifth_change(s, a, b):
    d = lg(s)[b] - lg(s)[a]
    return {int(q): (float(g.median()) if g.notna().sum() >= MIN_N else None, int(g.notna().sum())) for q, g in d.groupby(Q)}


def national_change(s, a, b):
    m = (s[a] > 0) & (s[b] > 0)
    return float(np.log(s.loc[m, b].sum() / s.loc[m, a].sum()))


def seam_tests(s, national=True):
    ch = {w: fifth_change(s, *w) for w in WIN}
    seam = fifth_change(s, 2013, 2014)
    per = {}
    for q in range(1, 6):
        c, n = seam[q]
        if c is None:
            per[q] = dict(change=None, n=n, tested=False)
            continue
        allw = [ch[w][q][0] for w in WIN if ch[w][q][0] is not None]
        der = [ch[w][q][0] for w in WIN_D if ch[w][q][0] is not None]
        per[q] = dict(change=c, n=n, tested=True, lo=min(allw), hi=max(allw), n_windows=len(allw), lo_derived=min(der), hi_derived=max(der),
                      passed=bool(min(allw) <= c <= max(allw)), passed_strict=bool(min(der) <= c <= max(der)))
    grads = [ch[w][2][0] - ch[w][5][0] for w in WIN if ch[w][2][0] is not None and ch[w][5][0] is not None]
    g = seam[2][0] - seam[5][0] if seam[2][0] is not None else None
    out = dict(fifths=per, B1=all(v['passed'] for v in per.values() if v['tested']),
               B1s=all(v['passed_strict'] for v in per.values() if v['tested']),
               gradient=dict(value=g, lo=min(grads), hi=max(grads), n_windows=len(grads),
                             passed=bool(g is not None and min(grads) <= g <= max(grads))))
    if national:
        nats = [national_change(s, *w) for w in WIN]
        n = national_change(s, 2013, 2014)
        out['national'] = dict(value=n, lo=min(nats), hi=max(nats), passed=bool(min(nats) <= n <= max(nats)))
    return out


def step_test(s):
    ch = {w: fifth_change(s, *w) for w in WIN_D}
    out = {}
    for q in range(1, 6):
        v, n = ch[(2016, 2017)][q]
        if v is None:
            continue
        typ = [ch[w][q][0] for w in WIN_D if w != (2016, 2017) and ch[w][q][0] is not None]
        out[q] = dict(change=v, n=n, lo=min(typ), hi=max(typ), passed=bool(min(typ) <= v <= max(typ)))
    return dict(fifths=out, passed=all(v['passed'] for v in out.values()))


FULL = list(range(2014, 2025))


def kappa(s):
    def coefs(Ys, years, breaks):
        t = np.array(years, float)
        X = np.stack([np.ones_like(t), t - t.mean()] + [(t >= b).astype(float) for b in breaks], axis=1)
        return (Ys @ np.linalg.pinv(X).T)[:, 2:]
    Xs = s[FULL]; ok = (Xs > 0).all(axis=1).values; L = np.log(Xs.where(Xs > 0)).values
    k = np.full(len(Xs), np.nan); k[ok] = coefs(L[ok], FULL, [STEP_YEAR])[:, 0]
    pk = np.full((len(Xs), 3), np.nan); pk[ok] = coefs(L[ok], FULL, [2015, STEP_YEAR, 2020])
    out = {}
    for q in range(1, 6):
        m = (Q.values == q) & ok
        if m.sum() >= MIN_N:
            out[q] = dict(n=int(m.sum()), kappa=float(np.median(k[m])), placebo_2015=float(np.median(pk[m, 0])), placebo_2020=float(np.median(pk[m, 2])))
    band = max(max(abs(v['placebo_2015']), abs(v['placebo_2020'])) for v in out.values())
    return dict(by_fifth=out, band=band, identified=any(abs(v['kappa']) > band for v in out.values()))


tests, seam, step, kap = {}, {}, {}, {}
for k in ('S', 'PW'):
    seam[k] = {n: seam_tests(s, national=(k == 'S')) for n, s in SER[k].items()}
    step[k] = {n: step_test(s) for n, s in SER[k].items()}
    kap[k] = {n: kappa(s) for n, s in SER[k].items()}
    sfx = '' if k == 'S' else 'pw'
    tests[f'B-1{sfx}'] = seam[k]['rh']['B1']
    tests[f'B-1s{sfx}'] = seam[k]['rh']['B1s']
    tests[f'B-2{sfx}'] = seam[k]['rh']['gradient']['passed']
    if k == 'S':
        tests['B-3'] = seam[k]['rh']['national']['passed']
    tests[f'V-1d{sfx} (reported)'] = step[k]['rh']['passed']

# ---- LC-1 and NC-1 ----------------------------------------------------------------------------------------
s3 = load('s3_emulator')
E = pd.read_csv(WORK / 'emulator_unit_errors.csv', dtype={'geo_id': str})
lc, nc = {}, {}
for k in ('S', 'PW'):
    sig = {int(q): np.sqrt(v) for q, v in s3['sigma2_emu'][k]['by_fifth'].items()}
    h = E[(E.task == 'test') & (E.stat == k)].dropna(subset=['err']).copy()
    h['z'] = h.err / h.fifth.map(sig)
    lc[k] = dict(pooled=float((h.z.abs() <= 1.96).mean()), n=int(len(h)),
                 by_task={f'{a}->{b}': float((g.z.abs() <= 1.96).mean()) for (a, b), g in h.groupby(['train', 'target'])},
                 by_fifth={int(q): float((g.z.abs() <= 1.96).mean()) for q, g in h.groupby('fifth')})
    R = pd.read_csv(WORK / 'noise_residuals.csv', dtype={'geo_id': str})
    r = R[(R.stat == k)].dropna(subset=['e'])
    cov = (r.e.abs() <= 1.96 * r.sigma_eps_nc * np.sqrt(1.5))
    nc[k] = dict(pooled=float(cov.mean()), n=int(len(r)), by_centre={int(t): float(cov[r.centre == t].mean()) for t in (2011, 2012)},
                 by_fifth={int(q): float(cov[r.fifth == q].mean()) for q in sorted(r.fifth.unique())})
    sfx = '' if k == 'S' else 'pw'
    tests[f'LC-1{sfx}'] = lc[k]['pooled'] >= 0.85
    tests[f'NC-1{sfx}'] = nc[k]['pooled'] >= 0.85

# ---- external benchmark (reported): census changes 2012 -> 2024 ------------------------------------------------
pan = panel()
cb = pd.read_csv(CENSUS, dtype={'geo_id': str}); ab = pd.read_csv(ASSETS, dtype={'geo_id': str})
c12, c24 = cb[cb.census_year == 2012].set_index('geo_id'), cb[cb.census_year == 2024].set_index('geo_id')
a12, a24 = ab[ab.census_year == 2012].set_index('geo_id'), ab[ab.census_year == 2024].set_index('geo_id')
area = pan[pan.year == 2013].set_index('geo_id').area_ea_km2


def partial_r(y, x, Cm):
    Cm = np.c_[np.ones(len(Cm)), Cm]
    ry = y - Cm @ np.linalg.lstsq(Cm, y, rcond=None)[0]
    rx = x - Cm @ np.linalg.lstsq(Cm, x, rcond=None)[0]
    return float(np.corrcoef(ry, rx)[0, 1])


ext = {}
rng = np.random.default_rng(SEED)
for k in ('S', 'PW'):
    C = pd.DataFrame({'d_elec': c24.elec_rate - c12.elec_rate, 'd_asset': a24.asset_index - a12.asset_index,
                      'elec12': c12.elec_rate, 'l12': lg(SER[k]['raw'])[2012], 'lpop': np.log(c24.pop_census),
                      'larea': np.log(area)}).reindex(ids)
    Dd = pd.DataFrame({n: lg(s)[2024] - lg(s)[2012] for n, s in SER[k].items()})
    m = C.notna().all(axis=1) & Dd.notna().all(axis=1)
    Cm = C.loc[m, ['elec12', 'l12', 'lpop', 'larea']].values
    draws = [rng.integers(0, m.sum(), m.sum()) for _ in range(2000)]
    ext[k] = {'n': int(m.sum())}
    for b in ('d_elec', 'd_asset'):
        y = C.loc[m, b].values
        ext[k][b] = {n: partial_r(y, Dd.loc[m, n].values, Cm) for n in SER[k]}
        diffs = [partial_r(y[i], Dd.loc[m, 'rh'].values[i], Cm[i]) - partial_r(y[i], Dd.loc[m, 'raw'].values[i], Cm[i]) for i in draws]
        ext[k][b]['rh_minus_raw_ci'] = [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))]

# ---- reported without bars ---------------------------------------------------------------------------------------
era1 = P[P.era == 1]
reported = dict(
    prior_share_era1=dict(sum=float(((era1.link_source == 'prior') & era1.ntl_sum_rh.notna()).sum() / era1.ntl_sum_rh.notna().sum()),
                          pw=float(((era1.link_pw_source == 'prior') & era1.ntl_pw_rh.notna()).sum() / era1.ntl_pw_rh.notna().sum())),
    missing_unit_years=dict(sum=int(P.flag_rh_missing.sum()), pw=int(P.flag_pw_rh_missing.sum())),
    repair_2009=load('s2_repair2009')['effect_2009'], TC1_passed=load('s2_repair2009')['TC1_passed'],
    offset_transfer_national=load('s5_products')['adj_2017_national_sum'],
    pw_reproduction=load('s1_inputs_and_weights')['ntl_pw_mean_all'],
    emulator_bars_S=s3['bars_S'], emulator_bars_PW=s3['bars_PW_reported'])
res = dict(preregistration_sha256=sha256(PRE), tests=tests, seam=seam, step_2016_2017=step, kappa=kap, link_calibration=lc,
           noise_calibration=nc, external=ext, reported=reported)
record('s6_validate', res, inputs=[PRE, OUT / 'panel' / 'ntl_reharmonized_dmsplike_bolivia343_panel.csv', WORK / 'emulator_unit_errors.csv',
                                   WORK / 'noise_residuals.csv', CENSUS, ASSETS])

print('TESTS:', {k: ('PASS' if v else 'FAIL') for k, v in tests.items()})
for k in ('S', 'PW'):
    for n in ('raw', 'rh'):
        t = seam[k][n]
        print(f"seam {k} {n:>3}: " + ' '.join(f"{q}:{v['change']:+.2f}[{v['lo']:+.2f},{v['hi']:+.2f}|{v['lo_derived']:+.2f},{v['hi_derived']:+.2f}]"
                                            f"{'' if v['passed'] else 'x'}{'' if v['passed_strict'] else 's'}" for q, v in t['fifths'].items() if v['tested'])
              + f" | grad {t['gradient']['value']:+.2f} [{t['gradient']['lo']:+.2f},{t['gradient']['hi']:+.2f}]"
              + (f" | nat {t['national']['value']:+.3f} [{t['national']['lo']:+.3f},{t['national']['hi']:+.3f}]" if 'national' in t else ''))
    print(f'2016-17 {k}:', {n: ' '.join(f"{q}:{v['change']:+.2f}[{v['lo']:+.2f},{v['hi']:+.2f}]{'' if v['passed'] else 'x'}" for q, v in t['fifths'].items())
                            for n, t in step[k].items()})
    print(f'kappa {k}:', {n: ({q: round(v['kappa'], 3) for q, v in t['by_fifth'].items()}, round(t['band'], 3), t['identified']) for n, t in kap[k].items()})
    print(f"LC-1 {k}: {lc[k]['pooled']:.3f} {({t: round(v, 2) for t, v in lc[k]['by_task'].items()})}; NC-1 {k}: {nc[k]['pooled']:.3f} {nc[k]['by_centre']}")
    print(f"external {k} (n {ext[k]['n']}):", {b: {n: (round(v, 3) if not isinstance(v, list) else [round(x, 3) for x in v]) for n, v in ext[k][b].items()} for b in ('d_elec', 'd_asset')})
print('reported:', {k: v for k, v in reported.items() if k in ('prior_share_era1', 'missing_unit_years', 'TC1_passed')})

# =================================== figures ====================================================================
FIG.mkdir(parents=True, exist_ok=True)
C1, C2, C3 = '#257de0', '#f47230', '#00b894'                    # validated categorical slots 1-3
RAMP = ['#84b9f3', '#519ced', '#257de0', '#1b64be', '#0f4a96']  # validated ordinal ramp, Q1 -> Q5
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 150})


def grid(ax):
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)


# fig 1: the switch by fifth, S and PW
fig, axs = plt.subplots(1, 2, figsize=(9, 4.0), sharey=True)
for ax, k, ttl in ((axs[0], 'S', 'Total light'), (axs[1], 'PW', 'Population-weighted mean')):
    tq = [q for q, v in seam[k]['rh']['fifths'].items() if v['tested']]
    for q in tq:
        f = seam[k]['rh']['fifths'][q]
        ax.add_patch(plt.Rectangle((q - 0.32, f['lo_derived']), 0.64, f['hi_derived'] - f['lo_derived'], color='#efefef', lw=0, zorder=0))
    for n, c, dx, lab in (('raw', C1, -0.12, 'Published series (raw)'), ('rh', C3, 0.12, 'Reharmonized (rh)')):
        ys = [seam[k][n]['fifths'][q]['change'] for q in tq]
        ax.plot(np.array(tq) + dx, ys, 'o', color=c, ms=8, mec='white', mew=2, zorder=3, label=lab)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(range(2, 6), ['Q2', 'Q3', 'Q4', 'Q5\nbrightest'])
    ax.set_xlim(1.5, 5.5)
    ax.set_title(ttl, fontsize=10, loc='left'); grid(ax)
axs[0].set_ylabel('Median change in ln, 2013→2014')
axs[0].legend(frameon=False, fontsize=8, loc='upper right')
fig.suptitle('The 2013→2014 switch by brightness fifth (grey: range of one-year changes in the derived era, rh).\n'
             'Q1 has no municipality lit by DMSP in 2013.', fontsize=9, x=0.01, ha='left')
fig.tight_layout(rect=(0, 0, 1, 0.9)); fig.savefig(FIG / 'fig1_switch_by_fifth.png'); plt.close(fig)

# fig 2: national total
yrs = sorted(P.year.unique())
nat_raw = P.groupby('year').ntl_sum_raw.sum()
nat_rh = P.groupby('year').ntl_sum_rh.sum(min_count=1)
lo = P.groupby('year').ntl_sum_rh_lo.sum(min_count=1); hi = P.groupby('year').ntl_sum_rh_hi.sum(min_count=1)
fig, ax = plt.subplots(figsize=(7.2, 4.0))
e1 = [y for y in yrs if y <= 2013]
ax.fill_between(e1, lo[e1] / 1e3, hi[e1] / 1e3, color=C3, alpha=0.18, lw=0, label='Reharmonized, sum of unit 95 % bounds (conservative)')
ax.plot(yrs, nat_raw / 1e3, color=C1, lw=2, label='Published series (raw)')
ax.plot(yrs, nat_rh / 1e3, color=C3, lw=2, label='Reharmonized (rh, derived scale)')
top = ax.get_ylim()[1]
for x, txt, yy, ha in ((2009, '2009: no top-coding\ncorrection (repaired)', 0.98, 'right'), (2013.5, 'DMSP →\nVIIRS-derived', 0.98, 'right'),
                       (2016.5, 'VIIRS input\nchanges', 0.45, 'left')):
    ax.axvline(x, color=INK2, lw=0.8, ls=':')
    ax.text(x + (0.3 if ha == 'left' else -0.3), top * yy, txt, fontsize=7.5, color=INK2, va='top', ha=ha)
ax.set_ylabel('National total light (thousand DN × pixels)')
ax.set_title('National total light, 1992–2024', fontsize=10, loc='left')
grid(ax); ax.legend(frameon=False, fontsize=8, loc='upper left', bbox_to_anchor=(0, 0.80))
fig.tight_layout(); fig.savefig(FIG / 'fig2_national.png'); plt.close(fig)

# fig 3: the derived era's 2016->2017 change, raw vs offset-transferred
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for n, c, dx, lab in (('raw', C1, -0.12, 'Published series (raw)'), ('rh', C3, 0.12, 'Offset transferred (rh)')):
    t = step['S'][n]['fifths']
    qs = sorted(t)
    for q in qs:
        ax.plot([q + dx, q + dx], [t[q]['lo'], t[q]['hi']], color=c, lw=6, alpha=0.25, solid_capstyle='butt')
    ax.plot(np.array(qs) + dx, [t[q]['change'] for q in qs], 'o', color=c, ms=8, mec='white', mew=2, label=lab)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(range(2, 6), ['Q2', 'Q3', 'Q4', 'Q5\nbrightest']); ax.set_xlim(1.5, 5.5)
ax.set_ylabel('Median change in ln total light')
ax.set_title('The derived era’s 2016→2017 change (dots) against the fifth’s other\none-year changes, 2014–2024 (bars)', fontsize=10, loc='left')
grid(ax); ax.legend(frameon=False, fontsize=8, loc='upper right')
fig.tight_layout(); fig.savefig(FIG / 'fig3_step2017.png'); plt.close(fig)

# fig 4: median paths by fifth, raw vs reharmonized
fig, axs = plt.subplots(1, 2, figsize=(9, 4.0), sharey=True)
for ax, n, ttl in ((axs[0], 'raw', 'Published series (raw)'), (axs[1], 'rh', 'Reharmonized (rh, derived scale)')):
    L = lg(SER['S'][n])
    for q in range(2, 6):
        med = L[Q == q].median()
        for era in ([y for y in yrs if y <= 2013], [y for y in yrs if y >= 2014]):
            ax.plot(era, med[era], color=RAMP[q - 1], lw=2, label=f'Q{q}' if era[0] == 1992 else None)
    ax.axvline(2013.5, color=INK2, lw=0.8, ls=':')
    ax.set_title(ttl, fontsize=10, loc='left'); grid(ax)
axs[0].set_ylabel('Median ln total light (units lit that year)')
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, [f'{x} (brightest)' if x == 'Q5' else x for x in l], title='Brightness fifth (2011)', frameon=False, fontsize=8,
           title_fontsize=8, loc='lower center', ncol=4)
fig.tight_layout(rect=(0, 0.1, 1, 1)); fig.savefig(FIG / 'fig4_fifth_paths.png'); plt.close(fig)
print('figures written:', sorted(p.name for p in FIG.glob('*.png')))
