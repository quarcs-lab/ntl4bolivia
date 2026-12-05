"""Probe 6: how Earth Engine's reducers define the statistics that 2.0 adds, before they are relied on.

For one year of each series it reduces, over the 343 units with the same membership, grid and masks as
ee/originals.py:
    minMax().unweighted() and stdDev().unweighted() of the light over land
    stdDev().splitWeights() of [light, people] over all member pixels (it does not give a weighted SD: its
        outputs are one value per input band), and the moments mean().splitWeights() of [light, people] and of
        [light^2, people], whose PW SD sqrt(E_w[x^2] - E_w[x]^2) is what ee/originals.py exports
    sum().unweighted() of the people in pixels above the series' 'lit' threshold
and compares them with the local engine (lib/zonal.py): is stdDev the population SD (divide by n) or the
sample SD (n - 1), and is the weighted SD sqrt(sum p (x - m)^2 / sum p)?

Output: ee/probes/results/p6_reducers.json
Usage:  uv run python ee/probes/p6_reducers.py [year]
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / 'lib'), str(HERE.parents[1]), str(HERE.parent)]
from auth import init  # noqa: E402
from originals import AUX, LIT, land, light, reduce  # noqa: E402
from grid import GRIDS  # noqa: E402
import zonal  # noqa: E402

ee = init()


def main():
    year = int(sys.argv[1]) if len(sys.argv) > 1 else 2024
    out = {'year': year}
    for s in ('dmsp-like', 'viirs-like'):
        g = GRIDS[s]
        x = light(s, year)
        pop = ee.Image(f'{AUX}/pop2024_{g.key}').select('pop')
        area = reduce(x.updateMask(land(s, year)).rename('ntl'),
                      ee.Reducer.minMax().unweighted().combine(ee.Reducer.stdDev().unweighted(), sharedInputs=True), s)
        pwsd = reduce(ee.Image.cat([x.rename('ntl'), pop.rename('w')]), ee.Reducer.stdDev().splitWeights(), s)
        pw1 = reduce(ee.Image.cat([x.rename('ntl'), pop.rename('w')]), ee.Reducer.mean().splitWeights(), s)
        pw2 = reduce(ee.Image.cat([x.multiply(x).rename('ntl'), pop.rename('w')]), ee.Reducer.mean().splitWeights(), s)
        plit = reduce(pop.updateMask(x.gt(LIT[s]['lit'])).rename('pop'), ee.Reducer.sum().unweighted(), s)
        L = zonal.Zonal(s).year(year, levels=('unit',))['unit'].set_index('zone')
        gids = list(L.index)
        first = next(iter(area.values()))
        res = {'area_keys': sorted(first), 'pw_keys': sorted(next(iter(pwsd.values()))), 'lit_keys': sorted(next(iter(plit.values())))}

        def col(d, k):
            return np.array([np.nan if d[gid].get(k) is None else d[gid][k] for gid in gids], float)
        ka = {k: k for k in first}
        e_min, e_max, e_sd = (col(area, next(k for k in ka if k.endswith(t))) for t in ('min', 'max', 'stdDev'))
        e_pwsd = col(pwsd, next(iter(next(iter(pwsd.values())))))
        e_m1, e_m2 = col(pw1, 'mean'), col(pw2, 'mean')
        e_pwsd_m = np.sqrt(np.maximum(e_m2 - e_m1 ** 2, 0))
        e_plit = col(plit, next(iter(next(iter(plit.values())))))
        n = L.n_px.to_numpy(float)
        sd_pop = L.ntl_sd.to_numpy()
        sd_smp = sd_pop * np.sqrt(n / np.maximum(n - 1, 1))

        def rel(a, b, scale=None):
            ok = ~np.isnan(a) & ~np.isnan(b)
            den = np.maximum(np.abs(b[ok]) if scale is None else scale[ok], 1e-300)
            return float(np.max(np.abs(a[ok] - b[ok]) / den)) if ok.any() else None
        scale = np.maximum(sd_pop, L.ntl_mean.to_numpy())
        res.update(
            min_rel=rel(e_min, L.ntl_min.to_numpy()), max_rel=rel(e_max, L.ntl_max.to_numpy()),
            sd_vs_population=rel(e_sd, sd_pop, scale), sd_vs_sample=rel(e_sd, sd_smp, scale),
            pwsd_vs_weighted_population=rel(e_pwsd, L.ntl_pw_sd.to_numpy(), np.maximum(L.ntl_pw_sd.to_numpy(), L.ntl_pw.to_numpy())),
            pwsd_moments_vs_weighted_population=rel(e_pwsd_m, L.ntl_pw_sd.to_numpy(), np.maximum(L.ntl_pw_sd.to_numpy(), L.ntl_pw.to_numpy())),
            pwsd_split_first_unit=next(iter(pwsd.values())),
            pop_lit_rel=rel(e_plit, L.pop_lit.to_numpy()),
            missing={'min': int(np.isnan(e_min).sum()), 'sd': int(np.isnan(e_sd).sum()), 'pwsd': int(np.isnan(e_pwsd).sum()),
                     'pop_lit': int(np.isnan(e_plit).sum())})
        out[s] = res
        print(s, json.dumps(res))
    (HERE / 'results').mkdir(exist_ok=True)
    (HERE / 'results' / 'p6_reducers.json').write_text(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
