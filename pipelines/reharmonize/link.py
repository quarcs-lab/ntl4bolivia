"""The link estimator of 2.0: anchors fitted over several years (audit R4), heavy-tailed error scales
(R1), and shrinkage with a between-unit variance by fifth group and a t random effect (R2).

ANCHOR (R4; owner, checkpoint 2). Both sides are anchored in 2013, as in legacy: matched in time, a
real change of light in 2013 is seen by both sides and cancels in the link. What R4 adds is the
anchor's year noise: each side's year-noise variance (residual variance of lines through 4-year windows
of ln m, by fifth; noise_by_fifth) enters the link's error variance. A unit is identified only if
m x N >= 1 (light x pixels) and >= 2 lit pixels on both sides in 2013 (R3). Lines through several years
at 2013 (anchor(), below) are kept as a reported sensitivity: they widened the spread of the raw links
in the brighter fifths.

ERROR SCALE (R1). Errors are heavy-tailed (excess kurtosis 7-22 in the audit). By fifth, the scale of the
idiosyncratic errors (each error minus its task's fifth median) is their empirical 95th percentile in
absolute value / 1.96 (a Student t fit is reported as a diagnostic: matched to the t, the scale
under-covered where the t's df sat at its bound). The task-level fifth
medians give the common error (`common_sd`), shared by every unit of a fifth: it is added to a unit's
interval and, fully correlated, to the variance of any aggregate.

SHRINKAGE (R2). y_i = x_i b + u_i + e_i, e_i ~ N(0, s2_i) known, u_i ~ t_nu(0, tau2_g), g = the unit's
fifth group (fifths pooled upward until a group has >= 10 identified units), nu = 4. Fitted by EM on
the scale mixture u_i | lam_i ~ N(0, tau2_g / lam_i), with the likelihood multiplied by tau2_g (the
adjusted likelihood of Li and Lahiri 2010, whose M-step divides by n_g - 2): the plain maximum sits on
tau2 = 0 when a group's raw links spread no more than their error variance, and the intervals then
collapse onto the prior; the adjustment keeps tau2 > 0. tau2_g is then multiplied by n / (n - p)
(degrees of freedom of the fixed effects). Posterior of an identified unit: mean w y + (1 - w) x b, variance
w s2 + (1 - w)^2 x V_b x', w = (tau2_g / lam_i) / (tau2_g / lam_i + s2_i). A unit without an identified
link takes the prior: mean x b, variance tau2_g nu / (nu - 2) + x V_b x'.
"""
from __future__ import annotations

import numpy as np
from scipy import stats

NU = 4.0
MIN_GROUP = 10


def line_weights(years, at):
    """OLS line through (years, y): its value at `at` is sum_j c_j y_j. Returns c."""
    t = np.asarray(years, float)
    if len(t) == 1:
        return np.ones(1)
    X = np.stack([np.ones_like(t), t - t.mean()], axis=1)
    x0 = np.array([1.0, at - t.mean()])
    return x0 @ np.linalg.pinv(X)


def anchor(L: np.ndarray, years, at, ok: np.ndarray):
    """Per unit: (level at `at`, sum c^2, c of each year) from the line through the years where ok.
    L, ok: (units, years). Units with fewer than 2 usable years get NaN."""
    n = L.shape[0]
    lev, c2 = np.full(n, np.nan), np.full(n, np.nan)
    C = np.zeros_like(L)
    for i in range(n):
        j = np.flatnonzero(ok[i])
        if len(j) < 2:
            continue
        c = line_weights(np.asarray(years)[j], at)
        lev[i] = float(c @ L[i, j]); c2[i] = float(c @ c); C[i, j] = c
    return lev, c2, C


def t_scale(e) -> dict:
    """Scale of heavy-tailed errors e (already centred). sd: the empirical 95th percentile of |e| / 1.96,
    so that +-1.96 sd covers 95 % of the errors whatever their tails (owner, checkpoint 2). Reported
    alongside: the Student t fit (df, scale), the normal sd matched to the t's 95 % interval, the MAD sd."""
    e = np.asarray(e, float)
    e = e[np.isfinite(e)]
    nu, _, sc = stats.t.fit(e, floc=0.0)
    nu = max(nu, 2.5)
    return dict(n=int(len(e)), sd=float(np.quantile(np.abs(e), 0.95) / 1.959963984540054),
                nu=float(nu), t_scale=float(sc), sd_t_matched=float(sc * stats.t.ppf(0.975, nu) / 1.959963984540054),
                mad_sd=float(1.4826 * np.median(np.abs(e - np.median(e)))))


def error_scales(E, fifth, task, k=MIN_GROUP):
    """E: errors (n,), with the unit's fifth and the task id. Fifths with fewer than k errors in a
    typical task (median over tasks) are pooled with the next brighter fifth, repeatedly. Per fifth:
    the idiosyncratic scale (t fit to E minus its task-and-group median) and the common error's s.d.
    across tasks (s.d. of the task medians)."""
    import pandas as pd
    d = pd.DataFrame(dict(e=E, q=fifth, task=task)).dropna()
    per = d.groupby(['q', 'task']).size().groupby('q').median().reindex(range(1, 6)).fillna(0)
    grp, cur = {}, []
    for q in range(1, 6):
        cur.append(q)
        if per[cur].sum() >= k or q == 5:
            for c in cur:
                grp[c] = q
            cur = []
    d['g'] = d.q.map(grp)
    med = d.groupby(['task', 'g']).e.transform('median')
    d['idio'] = d.e - med
    by_g = {}
    for gq, g in d.groupby('g'):
        sc = t_scale(g.idio)
        c = g.groupby('task').e.median()
        sc['common_sd'] = float(c.std(ddof=1)) if len(c) > 1 else 0.0
        sc['common_by_task'] = {str(kk): float(v) for kk, v in c.items()}
        sc['bias_median'] = float(c.median())
        sc['members'] = [q for q, gg in grp.items() if gg == gq]
        by_g[int(gq)] = sc
    return {q: dict(by_g[grp[q]], group=int(grp[q])) for q in range(1, 6)}


def noise_by_fifth(q, s2, k=MIN_GROUP) -> dict:
    """A side's year noise by fifth: the median over 4-year windows of the residual variance of a line
    (s2 = RSS / 2), divided by ln 2 (the median of chi2_2 / 2); fifths with fewer than k windows are
    pooled with the next brighter fifth, as the error scales and the tau2 groups are."""
    import pandas as pd
    d = pd.DataFrame(dict(q=q, s2=s2)).dropna()
    n = d.groupby('q').size().reindex(range(1, 6)).fillna(0)
    grp, cur = {}, []
    for f in range(1, 6):
        cur.append(f)
        if n[cur].sum() >= k or f == 5:
            for c in cur:
                grp[c] = list(cur)
            cur = []
    return {f: float(d[d.q.isin(grp[f])].s2.median() / np.log(2)) for f in range(1, 6)}


def shift_by_fifth(q, d, k=MIN_GROUP) -> dict:
    """The fifth's median of d (a unit's change of ln m between two years) and its robust variance (MAD^2),
    fifths with fewer than k units pooled with the next brighter fifth."""
    import pandas as pd
    D = pd.DataFrame(dict(q=q, d=d)).dropna()
    n = D.groupby('q').size().reindex(range(1, 6)).fillna(0)
    grp, cur = {}, []
    for f in range(1, 6):
        cur.append(f)
        if n[cur].sum() >= k or f == 5:
            for c in cur:
                grp[c] = list(cur)
            cur = []
    out = {}
    for f in range(1, 6):
        x = D[D.q.isin(grp[f])].d.to_numpy()
        med = float(np.median(x)) if len(x) else 0.0
        out[f] = (med, float((1.4826 * np.median(np.abs(x - med))) ** 2) if len(x) else np.nan)
    return out


def groups(fifth, has, k=MIN_GROUP):
    g, cur = {}, []
    for q in range(1, 6):
        cur.append(q)
        if int((has & np.isin(fifth, cur)).sum()) >= k or q == 5:
            for c in cur:
                g[c] = q
            cur = []
    return np.array([g[q] for q in fifth]), {int(q): int(v) for q, v in g.items()}


def shrink_t(y, s2, X, grp, nu=NU, iters=2000, tol=1e-10, adjusted=True) -> dict:
    """adjusted=False: the plain likelihood (for the R2 comparison only)."""
    has = np.isfinite(y)
    n, p = int(has.sum()), X.shape[1]
    G = sorted(set(grp))
    yh, Xh, sh, gh = y[has], X[has], s2[has], grp[has]
    tau2 = {g: max(float(np.var(yh[gh == g]) - np.mean(sh[gh == g])), 1e-4) if (gh == g).sum() > 1 else 0.1 for g in G}
    lam = np.ones(n)
    for it in range(iters):
        tv = np.array([tau2[g] for g in gh]) / lam
        wgt = 1 / (tv + sh)
        XtW = Xh.T * wgt
        b = np.linalg.solve(XtW @ Xh, XtW @ yh)
        r = yh - Xh @ b
        m = tv / (tv + sh) * r                       # E[u | y]
        c = tv * sh / (tv + sh)                      # Var[u | y]
        eu2 = m ** 2 + c
        t_unit = np.array([tau2[g] for g in gh])
        lam = (nu + 1) / (nu + eu2 / t_unit)
        new = {g: max(float(np.sum((lam * eu2)[gh == g]) / max((gh == g).sum() - (2 if adjusted else 0), 1)), 1e-4) for g in G}   # adjusted likelihood
        delta = max(abs(new[g] - tau2[g]) for g in G)
        tau2 = new
        if delta < tol:
            break
    dfc = n / max(n - p, 1)
    tau2 = {g: v * dfc for g, v in tau2.items()}
    t_all = np.array([tau2[g] for g in grp])
    lam_all = np.ones(len(y)); lam_all[has] = lam
    tv_all = t_all / lam_all
    wgt = 1 / (tv_all[has] + sh)
    Vb = np.linalg.inv((Xh.T * wgt) @ Xh)
    prior = X @ b
    xvx = np.einsum('ij,jk,ik->i', X, Vb, X)
    w = np.where(has, tv_all / (tv_all + np.where(has, s2, 1.0)), 0.0)
    post = prior.copy()
    post[has] = w[has] * y[has] + (1 - w[has]) * prior[has]
    var = t_all * nu / (nu - 2) + xvx
    var[has] = w[has] * s2[has] + (1 - w[has]) ** 2 * xvx[has]
    return dict(post=post, sd=np.sqrt(var), prior=prior, beta=b, beta_se=np.sqrt(np.diag(Vb)), tau2=tau2,
                lam=lam_all, weight=w, identified=has, iterations=it + 1, df_correction=dfc)
