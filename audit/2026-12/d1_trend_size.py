"""D-3 (R3-A1 re-verified): size of the original panels' unit-trend test (validation notebook B3).

B3 estimates one pooled AR(1) coefficient from the OLS-detrended residuals of all units (T = 12 years,
2013-2024), applies Prais-Winsten unit by unit and counts |t| > t(0.975, T-2). Here: series with no
trend and a known AR(1) coefficient rho (stationary start), the same estimator, 2,000 replications of
300 units. Reported: the mean pooled estimate and the rejection rate of the nominal 5 % test.
Then the shipped share recomputed on the real panel, and with a fixed rho of 0.8 / 0.9.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from lib import SEED, orig_panel, save

rng = np.random.default_rng(SEED)


def b3(Y):
    T = Y.shape[1]
    t = np.arange(T, dtype=float)
    Xc = np.c_[np.ones(T), t]
    res = Y - (Xc @ np.linalg.lstsq(Xc, Y.T, rcond=None)[0]).T
    rho = float(np.sum(res[:, 1:] * res[:, :-1]) / np.sum(res[:, :-1] ** 2))
    return rho, pw_t(Y, rho)


def pw_t(Y, rho):
    T = Y.shape[1]
    t = np.arange(T, dtype=float)
    Xc = np.c_[np.ones(T), t]
    Xs = np.r_[[np.sqrt(1 - rho ** 2) * Xc[0]], Xc[1:] - rho * Xc[:-1]]
    Ys = np.c_[np.sqrt(1 - rho ** 2) * Y[:, :1], Y[:, 1:] - rho * Y[:, :-1]]
    XtX = np.linalg.inv(Xs.T @ Xs)
    B = Ys @ Xs @ XtX
    R = Ys - B @ Xs.T
    s2 = (R ** 2).sum(axis=1) / (T - 2)
    return B[:, 1] / np.sqrt(s2 * XtX[1, 1])


def sim(rho, T=12, n=300, reps=2000):
    crit = stats.t.ppf(0.975, T - 2)
    est, rej = [], []
    for _ in range(reps):
        e = rng.standard_normal((n, T))
        y = np.empty((n, T))
        y[:, 0] = e[:, 0] / np.sqrt(1 - rho ** 2)
        for j in range(1, T):
            y[:, j] = rho * y[:, j - 1] + e[:, j]
        r, tt = b3(y)
        est.append(r); rej.append(np.mean(np.abs(tt) > crit))
    return {'mean_pooled_rho': float(np.mean(est)), 'rejection_rate': float(np.mean(rej))}


res = {'monte_carlo_T12': {str(r): sim(r) for r in (0.0, 0.5, 0.8, 0.9)}}
P = orig_panel('viirs')
crit = stats.t.ppf(0.975, 10)
for var in ('ntl_sum_area', 'ntl_pw_mean'):
    W = P.pivot(index='geo_id', columns='year', values=var).loc[:, 2013:2024]
    X = np.log(W); X = X[np.isfinite(X).all(axis=1)].values
    rho, tt = b3(X)
    res[var] = {'n': int(len(X)), 'pooled_rho': rho, 'share_sig_shipped_estimator': float(np.mean(np.abs(tt) > crit))}
    for r in (0.8, 0.9):
        res[var][f'share_sig_rho_{r}'] = float(np.mean(np.abs(pw_t(X, r)) > crit))
save('d1_trend_size', res)
print(res)
