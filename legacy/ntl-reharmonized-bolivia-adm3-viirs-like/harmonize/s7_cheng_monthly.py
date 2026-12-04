"""Step 7 (v1.1, PREREGISTRATION Amendment 3, check CM): the emulator against Cheng et al.'s own
January-March 2012 reconstruction.

Cheng et al. publish no reconstructed 2012 or 2013 year. Their monthly reconstruction ends in March
2012, so January-March 2012 is the only reconstructed period after 2011. The check asks whether the
emulator's 2011 -> 2012 prediction points the way the reconstruction itself moved:

  actual     a[i] = ln S(R_Q1_2012)[i] - ln S(R_Q1_2011)[i]   (R_Q1_y: mean of January-March of y)
  emulator   p[i] = ln S_hat_2012[i] - ln S(R_2011)[i]          (step 3's application, annual)
  persistence 0
  CM-1: median |p - a| < median |a|.

Inputs: inputs/cheng_monthly/cheng_simulated_bolivia_{201101..03,201201..03}.tif (fetched and
cropped by inputs/cheng_monthly/fetch_cheng_monthly.py; checked against its SHA256SUMS),
work/emulated/recon_hat_2012.tif, the 2011 reconstruction.
Output: outputs/validation/s7_cheng_monthly.json, outputs/figures/fig7_cheng_monthly_check.png
"""
import sys

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

from common import CHENG_MONTHLY, FIG, WORK, Zonal, fifths, panel, read, record, sha256, viirs_path  # noqa: E402

want = {ln.split()[1]: ln.split()[0] for ln in (CHENG_MONTHLY / 'SHA256SUMS').read_text().splitlines() if ln.strip()}
months = {y: [CHENG_MONTHLY / f'cheng_simulated_bolivia_{y}{m:02d}.tif' for m in (1, 2, 3)] for y in (2011, 2012)}
files = months[2011] + months[2012]
bad = [p.name for p in files if sha256(p) != want[p.name]]
if bad:
    sys.exit(f'checksum mismatch: {bad}')

Z = Zonal()
Q = fifths(panel(), Z.geo_id)


def q1_mean(paths):
    arrs = [read(p) for p in paths]
    for a in arrs:
        a[~np.isfinite(a)] = 0.0
    return np.mean(arrs, axis=0)


R_q1 = {y: q1_mean(months[y]) for y in (2011, 2012)}
S_q1 = {y: Z.sum(R_q1[y]) for y in (2011, 2012)}
S11 = Z.sum(read(viirs_path(2011)))
S12_hat = Z.sum(read(WORK / 'emulated' / 'recon_hat_2012.tif'))
ok = (S_q1[2011] > 0) & (S_q1[2012] > 0) & (S11 > 0) & (S12_hat > 0)
a = np.log(S_q1[2012][ok]) - np.log(S_q1[2011][ok])
p = np.log(S12_hat[ok]) - np.log(S11[ok])
e = p - a
Qo = Q[ok]
res = dict(
    n=int(ok.sum()),
    median_abs_error_emulator=float(np.median(np.abs(e))), median_abs_error_persistence=float(np.median(np.abs(a))),
    CM1=bool(np.median(np.abs(e)) < np.median(np.abs(a))),
    corr_p_a=float(np.corrcoef(p, a)[0, 1]),
    by_fifth={int(q): dict(n=int((Qo == q).sum()), median_actual=float(np.median(a[Qo == q])), median_predicted=float(np.median(p[Qo == q])),
                           median_error=float(np.median(e[Qo == q])), median_abs_error=float(np.median(np.abs(e[Qo == q]))),
                           median_abs_error_persistence=float(np.median(np.abs(a[Qo == q])))) for q in range(1, 6) if (Qo == q).any()},
    national=dict(actual_q1_change=float(np.log(S_q1[2012].sum() / S_q1[2011].sum())),
                  emulator_annual_change=float(np.log(S12_hat.sum() / S11.sum()))),
    sanity=dict(corr_ln_q1_2011_vs_annual_2011=float(np.corrcoef(np.log(S_q1[2011][ok]), np.log(S11[ok]))[0, 1]),
                national_q1_2011_over_annual_2011=float(S_q1[2011].sum() / S11.sum())),
    excluded_units=int((~ok).sum()))
record('s7_cheng_monthly', res, inputs=files + [WORK / 'emulated' / 'recon_hat_2012.tif', viirs_path(2011)])
print(f"CM-1: emulator median |p - a| {res['median_abs_error_emulator']:.3f} vs persistence {res['median_abs_error_persistence']:.3f} -> "
      f"{'PASS' if res['CM1'] else 'FAIL'} (n {res['n']}); corr(p, a) {res['corr_p_a']:.3f}")
print('by fifth (actual, predicted, error):', {q: (round(v['median_actual'], 3), round(v['median_predicted'], 3), round(v['median_error'], 3)) for q, v in res['by_fifth'].items()})
print('national:', {k: round(v, 4) for k, v in res['national'].items()}, '| sanity:', {k: round(v, 3) for k, v in res['sanity'].items()})

FIG.mkdir(parents=True, exist_ok=True)
RAMP = ['#84b9f3', '#519ced', '#257de0', '#1b64be', '#0f4a96']
INK2, GRID = '#666666', '#e6e6e6'
fig, ax = plt.subplots(figsize=(6.2, 5.0))
for q in range(1, 6):
    m = Qo == q
    ax.scatter(a[m], p[m], s=16, color=RAMP[q - 1], edgecolor='white', linewidth=0.5, label=f'Q{q}', zorder=3)
lim = [min(a.min(), p.min()) - 0.1, max(a.max(), p.max()) + 0.1]
ax.plot(lim, lim, color=INK2, lw=0.8, ls='--'); ax.axhline(0, color=GRID, lw=0.8); ax.axvline(0, color=GRID, lw=0.8)
ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel('Reconstruction’s own change, Jan–Mar 2011 → Jan–Mar 2012 (ln)')
ax.set_ylabel('Emulator’s predicted change, 2011 → 2012 (ln)')
ax.set_title(f"Check CM: emulator vs Cheng et al.'s January–March 2012\n(dashed: perfect agreement; r = {res['corr_p_a']:.2f})", fontsize=10, loc='left')
ax.spines[['top', 'right']].set_visible(False)
ax.legend(title='Brightness fifth', frameon=False, fontsize=8, title_fontsize=8, loc='upper left')
fig.tight_layout(); fig.savefig(FIG / 'fig7_cheng_monthly_check.png', dpi=150); plt.close(fig)
