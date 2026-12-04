"""Exploration x1 (cited in DECISIONS H03): does a higher common floor remove the dim units' 2017 jump?

After the step-2 offset (c0 = 0.085 nW, rounded as in the exploration), every VIIRS year 2013-2024
is floored at F (values < F set to 0) for F in a grid, and the 2016 -> 2017 change of each
brightness fifth is compared with the range of its other one-year changes (the V-1 test). It also
reports how much of 2013's light each fifth keeps at that floor.
Run after step 2:  uv run python harmonize/explore/x1_floor.py   -> outputs/validation/explore_x1_floor.json
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from common import Zonal, fifths, panel, read, record, viirs_path  # noqa: E402

Z = Zonal(); pan = panel(); Q = fifths(pan, Z.geo_id)
FULL = list(range(2013, 2025))
V = {y: read(viirs_path(y)) for y in FULL}
C0 = 0.085
out = {}
for F in (0.05, 0.17, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6):
    S = {}
    for y in FULL:
        x = V[y] - (C0 if y >= 2017 else 0) * (V[y] > 0)
        x[x < F] = 0
        S[y] = Z.sum(x)
    S = pd.DataFrame(S, index=Z.geo_id); L = np.log(S.where(S > 0))
    ch = {a: (L[b] - L[a]).groupby(Q).median() for a, b in zip(FULL[:-1], FULL[1:])}
    row = {}
    for k in range(1, 6):
        typ = [ch[a][k] for a in ch if a != 2016]
        row[k] = dict(change=float(ch[2016][k]), lo=float(min(typ)), hi=float(max(typ)), passed=bool(min(typ) <= ch[2016][k] <= max(typ)))
    raw13 = Z.sum(V[2013]); kept = S[2013].values / np.where(raw13 > 0, raw13, np.nan)
    out[F] = dict(fifths=row, all_passed=all(r['passed'] for r in row.values()),
                  light_kept_2013_median_by_fifth={k: float(np.nanmedian(kept[Q == k])) for k in range(1, 6)},
                  units_dark_2013=int((S[2013] == 0).sum()))
    print(f'F {F:.2f}: ' + '  '.join(f"Q{k} {r['change']:+.2f} [{r['lo']:+.2f},{r['hi']:+.2f}]{'' if r['passed'] else 'x'}" for k, r in row.items())
          + ' | kept ' + ' '.join(f'{v:.2f}' for v in out[F]['light_kept_2013_median_by_fifth'].values()) + f" | dark units {out[F]['units_dark_2013']}")
record('explore_x1_floor', dict(c0=C0, floors=out), inputs=[viirs_path(y) for y in FULL])
