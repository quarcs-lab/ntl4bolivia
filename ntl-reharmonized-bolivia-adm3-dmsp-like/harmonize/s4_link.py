"""Step 4: the link across the 2013 -> 2014 switch and its shrinkage (PREREGISTRATION step 4).

For X in {S (total light), PW (population-weighted mean)}:

  ln L_hat[i] = ln X_hat[i,2013] - ln X_dmsp[i,2013]        (identified where both > 0)

X_hat is the emulated derived 2013 (step 3, trained on 2014). The unit's variance is
sigma2_i = sigma2_emu,Q + sigma2_eps,Q:
  sigma2_emu,Q  the emulator's tuning-task variance by fifth (step 3);
  sigma2_eps,Q  DMSP's transient year noise, because one DMSP year anchors the link: centred
                residuals e_t = ln X_t - (ln X_{t-1} + ln X_{t+1}) / 2 over centres 1994-2012
                without 2008-2010, units with X > 0 in all three years; robust variance / 1.5.
Links are shrunk toward pooled-fifth and department means (common.shrink); units without an
identified link take the prior. NC-1's inputs (sigma_eps re-estimated on centres 1994-2007 and the
held-out residuals of 2011-2012) are computed here and tested in step 6.

Outputs: outputs/validation/links.csv, work/noise_residuals.csv; outputs/validation/s4_link.json
"""
import numpy as np
import pandas as pd

from common import (PANEL_CSV, PW, VAL, WORK, YEARS, Zonal, design, dmsp_path, fifths, load, panel, pool, read, record,
                    shrink)

Z = Zonal(); P = PW()
Q = fifths(Z.geo_id)
dept = panel().drop_duplicates('geo_id').set_index('geo_id').dept.reindex(Z.geo_id).values
D = {y: read(dmsp_path(y)) for y in YEARS if y <= 2013}
X = {'S': pd.DataFrame({y: Z.sum(D[y]) for y in D}, index=Z.geo_id),
     'PW': pd.DataFrame({y: P.mean(D[y]) for y in D}, index=Z.geo_id)}
u13 = pd.read_csv(WORK / 'emulated' / 'unit_2013.csv', dtype={'geo_id': str}).set_index('geo_id').reindex(Z.geo_id)
s3 = load('s3_emulator')
CENTRES = [t for t in range(1994, 2013) if t not in (2008, 2009, 2010)]
CENTRES_NC = list(range(1994, 2008))
HELD_NC = [2011, 2012]


def residuals(Xk, centres):
    L = np.log(Xk.where(Xk > 0))
    return pd.DataFrame({t: L[t] - (L[t - 1] + L[t + 1]) / 2 for t in centres}, index=Xk.index)


def noise_var(E):
    """Robust variance / 1.5 by fifth, pooled so that each group has >= 10 units with a residual."""
    has = E.notna().any(axis=1).values
    grp = pool(Q, has)
    out = {}
    for g in sorted(set(grp.values())):
        members = [q for q, gq in grp.items() if gq == g]
        v = E[np.isin(Q, members)].stack().dropna().values
        out[g] = dict(members=members, units=int((has & np.isin(Q, members)).sum()), n=int(len(v)),
                      sigma2=float((1.4826 * np.median(np.abs(v - np.median(v)))) ** 2 / 1.5))
    return dict(groups={int(q): int(g) for q, g in grp.items()}, by_group=out,
                by_fifth={int(q): out[grp[q]]['sigma2'] for q in range(1, 6)})


res, links, resid_rows = {}, {}, []
for k in ('S', 'PW'):
    E = residuals(X[k], CENTRES)
    eps = noise_var(E)
    E_nc = residuals(X[k], CENTRES_NC)
    eps_nc = noise_var(E_nc)
    H = residuals(X[k], HELD_NC)
    for t in HELD_NC:
        resid_rows.append(pd.DataFrame(dict(geo_id=Z.geo_id, stat=k, centre=t, fifth=Q, e=H[t].values,
                                            sigma_eps_nc=np.sqrt([eps_nc['by_fifth'][q] for q in Q]))))
    emu = s3['sigma2_emu'][k]['by_fifth']
    hat, dm = u13[f'{k}_hat_2013'].values, u13[f'{k}_dmsp_2013'].values
    ok = (hat > 0) & (dm > 0)
    lnL = np.full(Z.n, np.nan)
    lnL[ok] = np.log(hat[ok]) - np.log(dm[ok])
    s2 = np.array([emu[str(q)] + eps['by_fifth'][q] for q in Q])
    grp = pool(Q, ok)
    G = np.array([grp[q] for q in Q])
    Xd, names = design(G, dept)
    sh = shrink(lnL, s2, Xd)
    links[k] = pd.DataFrame({f'{k}_hat_2013': hat, f'{k}_dmsp_2013': dm, f'{k}_ln_L_hat': lnL, f'{k}_sigma2': s2,
                             f'{k}_ln_L': sh['post'], f'{k}_sd': sh['sd'], f'{k}_weight': sh['weight'],
                             f'{k}_prior': sh['prior'], f'{k}_identified': sh['identified'].astype(int)}, index=Z.geo_id)
    res[k] = dict(identified=int(ok.sum()), identified_by_fifth={int(q): int((ok & (Q == q)).sum()) for q in range(1, 6)},
                  design_groups={int(q): int(g) for q, g in grp.items()},
                  sigma2_eps=eps, sigma2_eps_nc=eps_nc, sigma2_emu=emu,
                  tau2=sh['tau2'], beta=dict(zip(names, sh['beta'])), beta_se=dict(zip(names, sh['beta_se'])),
                  raw_ln_L_by_fifth={int(q): dict(median=float(np.median(lnL[ok & (Q == q)])),
                                                  iqr=float(np.subtract(*np.percentile(lnL[ok & (Q == q)], [75, 25]))),
                                                  n=int((ok & (Q == q)).sum())) for q in range(1, 6) if (ok & (Q == q)).sum() >= 3},
                  median_ln_L_by_fifth={int(q): float(np.median(sh['post'][Q == q])) for q in range(1, 6)},
                  median_sd_by_fifth={int(q): float(np.median(sh['sd'][Q == q])) for q in range(1, 6)},
                  median_weight_by_fifth={int(q): float(np.median(sh['weight'][(Q == q) & ok])) if (ok & (Q == q)).any() else None
                                          for q in range(1, 6)})
    print(f"{k}: identified {res[k]['identified']} {res[k]['identified_by_fifth']}; tau2 {sh['tau2']:.3f}; "
          f"sigma_eps by fifth {({q: round(np.sqrt(v), 3) for q, v in eps['by_fifth'].items()})}; "
          f"median ln L {({q: round(v, 3) for q, v in res[k]['median_ln_L_by_fifth'].items()})}; "
          f"median sd {({q: round(v, 3) for q, v in res[k]['median_sd_by_fifth'].items()})}")

L = pd.concat([links['S'], links['PW']], axis=1)
L.insert(0, 'dept', dept); L.insert(0, 'fifth_2011', Q)
L.index.name = 'geo_id'
L.to_csv(VAL / 'links.csv', float_format='%.10g')
pd.concat(resid_rows).to_csv(WORK / 'noise_residuals.csv', index=False, float_format='%.10g')
record('s4_link', res, inputs=[dmsp_path(y) for y in D] + [WORK / 'emulated' / 'unit_2013.csv', PANEL_CSV])
