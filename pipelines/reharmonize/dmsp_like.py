"""DMSP-like (Chiovelli et al. 2026): the pixel corrections and the emulator, ported from the legacy
package (legacy/ntl-reharmonized-bolivia-adm3-dmsp-like/harmonize/s2_repair2009.py, s3_emulator.py,
s4_link.py).

repair2009  D*2009 = max(D2009, sqrt(D2008 * D2010)) where D2009 >= 45 and max(D2008, D2010) >= 55
Emulator    the derived era's VIIRS -> DN mapping, learnt by extremely randomized trees on 13 VIIRS
            neighbourhood features (VIIRS-like averaged onto the 30" grid), trained on year t + 1 to
            emulate year t; the application trains on 2014 and emulates 2013.
noise       DMSP's transient year noise from centred residuals e_t = ln X_t - (ln X_{t-1} + ln X_{t+1}) / 2
"""
from __future__ import annotations

import numpy as np

from common import features, on_dmsp_grid, src

LO, TOP, CAP = 45, 55, 54
PARAMS = dict(n_estimators=60, min_samples_leaf=5, max_features=0.6, random_state=1, n_jobs=-1)
DMSP_YEARS = list(range(1992, 2014))
DERIVED_YEARS = list(range(2014, 2025))
STEP_YEAR = 2017


def repair(cur, prev, nxt):
    m = (cur >= LO) & (np.maximum(prev, nxt) >= TOP)
    out = cur.copy()
    out[m] = np.maximum(cur[m], np.sqrt(prev[m] * nxt[m]))
    return out, m


def dmsp(year, repaired=True) -> np.ndarray:
    """DMSP-like DN; 2009 repaired unless repaired=False."""
    if year == 2009 and repaired:
        return repair(src('dmsp-like', 2009), src('dmsp-like', 2008), src('dmsp-like', 2010))[0]
    return src('dmsp-like', year)


class Emulator:
    def __init__(self, mask: np.ndarray, truncate: float | None):
        self.M, self.trunc = mask, truncate
        self.shape = src('dmsp-like', 2013).shape
        self.F = {}

    def feat(self, y, offset=0.0):
        k = (y, offset)
        if k not in self.F:
            self.F[k] = features(on_dmsp_grid(y, offset), self.M, self.trunc)
        return self.F[k]

    def fit(self, y):
        """Trained on every core (each tree's seed is drawn from random_state before the threads start, so
        the forest is the same on every run); then n_jobs=1, so that predict adds the trees in their own
        order. With n_jobs=-1 predict adds them in the order the threads finish, which changes the last
        digits of the predictions from run to run."""
        from sklearn.ensemble import ExtraTreesRegressor
        g = ExtraTreesRegressor(**PARAMS).fit(self.feat(y), src('dmsp-like', y).ravel()[self.M])
        return g.set_params(n_jobs=1)

    def image(self, pred):
        out = np.zeros(self.M.size); out[self.M] = pred
        return out.reshape(self.shape)

    def predict(self, g, y, offset=0.0):
        return self.image(g.predict(self.feat(y, offset)))
