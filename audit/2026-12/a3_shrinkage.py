"""A-3: the empirical-Bayes link model, re-implemented and stress-tested.

Model (both packages, METHODS 7.3 / 6): y_i = x_i'b + u_i + e_i, u ~ N(0, tau2), e ~ N(0, s2_i) known.
1. Re-implement the shipped estimator (iterated WLS + method-of-moments tau2) and compare.
2. Alternatives: df-corrected moments; ML and REML for a pooled tau2; REML with a tau2 per fifth
   group; posterior with the beta-uncertainty term for identified units.
3. Distribution of standardised residuals (tails).
Reported: posterior means and sds under each, by fifth, identified vs prior-only.
"""
import numpy as np
import pandas as pd
from scipy import optimize, stats

from lib import DL, VL, links, save

res = {}


def design(groups, dept):
    """intercept + dummies of each group except the first (sorted) + department dummies except the first
    alphabetically (Beni), as the packages' METHODS state."""
    g = pd.Series(groups).astype(int)
    d = pd.Series(dept)
    cols = [np.ones(len(g))]
    names = ['const']
    for v in sorted(g.unique())[1:]:
        cols.append((g == v).astype(float).values); names.append(f'G{v}')
    for v in sorted(d.unique())[1:]:
        cols.append((d == v).astype(float).values); names.append(f'dept:{v}')
    return np.column_stack(cols), names


def mom(y, s2, X, df_correct=False):
    has = np.isfinite(y)
    Xh, yh, sh = X[has], y[has], s2[has]
    n, p = Xh.shape
    tau2 = max(np.var(yh) - np.mean(sh), 1e-4)
    for _ in range(1000):
        w = 1 / (tau2 + sh)
        beta = np.linalg.solve((Xh.T * w) @ Xh, (Xh.T * w) @ yh)
        r = yh - Xh @ beta
        new = np.mean(r ** 2 - sh)
        if df_correct:
            new = (np.sum(r ** 2) * n / (n - p) - np.sum(sh)) / n
        new = max(new, 1e-4)
        if abs(new - tau2) < 1e-12:
            tau2 = new
            break
        tau2 = new
    return tau2


def reml(y, s2, X, groups=None, ml=False):
    """REML (or ML) for tau2, pooled (groups=None) or one tau2 per group label."""
    has = np.isfinite(y)
    Xh, yh, sh = X[has], y[has], s2[has]
    labels = np.zeros(has.sum(), int) if groups is None else np.asarray(groups)[has]
    uniq = np.unique(labels)

    def nll(lt):
        t2 = np.exp(lt)
        v = sh + t2[np.searchsorted(uniq, labels)]
        w = 1 / v
        A = (Xh.T * w) @ Xh
        b = np.linalg.solve(A, (Xh.T * w) @ yh)
        r = yh - Xh @ b
        out = 0.5 * (np.sum(np.log(v)) + np.sum(w * r ** 2))
        if not ml:
            out += 0.5 * np.linalg.slogdet(A)[1]
        return out
    x0 = np.full(len(uniq), np.log(max(np.var(yh) - np.mean(sh), 0.05)))
    o = optimize.minimize(nll, x0, method='L-BFGS-B', bounds=[(np.log(1e-4), np.log(50))] * len(uniq))
    return dict(zip(uniq.tolist(), np.exp(o.x).tolist())), bool(o.success)


def posterior(y, s2, X, tau2_i, beta_term=False):
    """posterior mean/sd given per-unit tau2_i (array)."""
    has = np.isfinite(y)
    w = 1 / (tau2_i[has] + s2[has])
    Xh = X[has]
    Vb = np.linalg.inv((Xh.T * w) @ Xh)
    beta = Vb @ ((Xh.T * w) @ y[has])
    prior = X @ beta
    xvx = np.einsum('ij,jk,ik->i', X, Vb, X)
    post = prior.copy()
    var = tau2_i + xvx
    wt = tau2_i[has] / (tau2_i[has] + s2[has])
    post[has] = wt * y[has] + (1 - wt) * prior[has]
    var[has] = 1 / (1 / tau2_i[has] + 1 / s2[has])
    if beta_term:
        var[has] += (1 - wt) ** 2 * xvx[has]
    return post, np.sqrt(var), prior, beta


def summarise(post, sd, fifth, has):
    out = {}
    for q in range(1, 6):
        m = fifth == q
        out[q] = {'median_post': float(np.median(post[m])),
                  'median_sd_identified': float(np.median(sd[m & has])) if (m & has).any() else None,
                  'median_sd_prior': float(np.median(sd[m & ~has])) if (m & ~has).any() else None}
    return out


def analyse(y, s2, groups, dept, fifth, shipped_post, shipped_sd, shipped_tau2):
    X, names = design(groups, dept)
    has = np.isfinite(y)
    r = {'n_identified': int(has.sum()), 'p': X.shape[1]}
    t_mom = mom(y, s2, X)
    post, sd, prior, beta = posterior(y, s2, X, np.full(len(y), t_mom))
    r['reimplementation'] = {'tau2': t_mom, 'tau2_shipped': shipped_tau2,
                             'max_abs_post_diff': float(np.max(np.abs(post - shipped_post))),
                             'max_abs_sd_diff': float(np.max(np.abs(sd - shipped_sd)))}
    r['baseline'] = summarise(post, sd, fifth, has)
    # standardised residuals from the prior: tails
    z = (y[has] - prior[has]) / np.sqrt(t_mom + s2[has])
    r['std_resid'] = {'excess_kurtosis': float(stats.kurtosis(z)), 'skew': float(stats.skew(z)),
                      'share_abs_gt_1.96': float((np.abs(z) > 1.96).mean()),
                      'share_abs_gt_2.58': float((np.abs(z) > 2.58).mean()),
                      'shapiro_p': float(stats.shapiro(z).pvalue)}
    # beta-uncertainty term
    _, sd_b, _, _ = posterior(y, s2, X, np.full(len(y), t_mom), beta_term=True)
    rel = sd_b[has] / sd[has] - 1
    r['beta_term'] = {'median_rel_sd_increase': float(np.median(rel)), 'max_rel_sd_increase': float(np.max(rel))}
    # alternatives for a pooled tau2
    r['tau2_alternatives'] = {'mom': t_mom, 'mom_df_corrected': mom(y, s2, X, df_correct=True),
                              'ml': reml(y, s2, X, ml=True)[0][0], 'reml': reml(y, s2, X)[0][0]}
    # tau2 by fifth group (REML) and by fifth from moments of residuals around the prior
    tg, ok = reml(y, s2, X, groups=groups)
    r['tau2_by_group_reml'] = tg
    r['tau2_by_group_reml_converged'] = ok
    resid = y - prior
    r['tau2_by_fifth_moments'] = {int(q): float(np.mean(resid[has & (fifth == q)] ** 2 - s2[has & (fifth == q)]))
                                  for q in range(1, 6) if (has & (fifth == q)).any()}
    r['tau2_by_fifth_robust'] = {int(q): float((1.4826 * np.median(np.abs(resid[has & (fifth == q)] - np.median(resid[has & (fifth == q)])))) ** 2
                                               - np.median(s2[has & (fifth == q)]))
                                 for q in range(1, 6) if (has & (fifth == q)).sum() >= 5}
    t_i = np.array([tg[g] for g in groups])
    post2, sd2, _, _ = posterior(y, s2, X, t_i)
    r['group_tau2_posterior'] = summarise(post2, sd2, fifth, has)
    r['group_tau2_vs_baseline'] = {
        'median_abs_post_shift_by_fifth': {q: float(np.median(np.abs(post2 - post)[fifth == q])) for q in range(1, 6)},
        'median_weight_by_fifth_baseline': {q: float(np.median((t_mom / (t_mom + s2))[has & (fifth == q)])) if (has & (fifth == q)).any() else None for q in range(1, 6)},
        'median_weight_by_fifth_group': {q: float(np.median((t_i / (t_i + s2))[has & (fifth == q)])) if (has & (fifth == q)).any() else None for q in range(1, 6)},
    }
    return r


if __name__ == '__main__':
    # VIIRS-like, total light and PW
    L = links(VL)
    fifth = L.fifth_2011.values
    for stat, pre in (('S', ''), ('PW', 'pw_')):
        y = L[f'{pre}ln_L_hat'].values.astype(float)
        s2 = L[f'{pre}sigma2'].values.astype(float)
        tau2_shipped = __import__('lib').val(VL, 's5_products')['link' if stat == 'S' else 'link_pw']['tau2']
        res[f'viirs_{stat}'] = analyse(y, s2, fifth, L.dept.values, fifth, L[f'{pre}ln_L'].values, L[f'{pre}sd'].values, tau2_shipped)

    # DMSP-like: design groups pool fifths with < 10 identified units into the next brighter (Q1 -> 2 in practice)
    Ld = links(DL)
    fd = Ld.fifth_2011.values
    s4 = __import__('lib').val(DL, 's4_link')
    for stat in ('S', 'PW'):
        grp = np.array([s4[stat]['design_groups'][str(q)] for q in fd])
        y = Ld[f'{stat}_ln_L_hat'].values.astype(float)
        s2 = Ld[f'{stat}_sigma2'].values.astype(float)
        res[f'dmsp_{stat}'] = analyse(y, s2, grp, Ld.dept.values, fd, Ld[f'{stat}_ln_L'].values, Ld[f'{stat}_sd'].values, s4[stat]['tau2'])

    save('a3_shrinkage', res)
    for k, r in res.items():
        print('==', k, 'n', r['n_identified'], 'reimpl', {a: round(b, 6) for a, b in r['reimplementation'].items()})
        print('   tau2 alt', {a: round(b, 3) for a, b in r['tau2_alternatives'].items()}, 'by group REML', {a: round(b, 3) for a, b in r['tau2_by_group_reml'].items()})
        print('   tails', {a: round(b, 3) for a, b in r['std_resid'].items()}, 'beta term', r['beta_term'])
        print('   base sd prior', {q: v['median_sd_prior'] for q, v in r['baseline'].items()}, ' group-tau2 sd prior', {q: v['median_sd_prior'] for q, v in r['group_tau2_posterior'].items()})
        print('   weights base', r['group_tau2_vs_baseline']['median_weight_by_fifth_baseline'], ' group', r['group_tau2_vs_baseline']['median_weight_by_fifth_group'])
        print('   post shift', r['group_tau2_vs_baseline']['median_abs_post_shift_by_fifth'])
