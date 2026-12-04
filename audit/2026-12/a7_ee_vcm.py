"""A-7 (Earth Engine): does the VIIRS input's change of configuration at 2014 bias the DMSP-like link?

The DMSP-like emulator is trained on derived years (input: VNL v2 annual, built from vcmslcfg data
from 2014) and applied to VNL v2 2013 (built from vcmcfg data). If the configuration changes the
input differently in dim and bright units, the emulated 2013, and so each link, is biased by fifth.

Measured per municipality (sum of radiance over the union of VNL v2 lit pixels 2013-2016, coverage-
weighted polygon sums at the native ~464 m scale):
  vnl    : VNL v2 annual average_masked (NOAA/VIIRS/DNB/ANNUAL_V21), 2013-2016
  vcm    : annual mean of monthly avg_rad, vcmcfg (NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG), months with
           cf_cvg > 0, negatives set to 0, 2013-2016
  vcmsl  : the same from vcmslcfg (NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG), 2014-2016
Tests: (1) pure configuration effect in a common year, ln(vcmsl / vcm) for 2014-2016, by fifth;
(2) the 2013 -> 2014 change of VNL v2 (configuration switch inside) against the change of the
monthly vcmcfg series (one configuration), by fifth.
Run: uv run --project audit/2026-12 --with earthengine-api python audit/2026-12/a7_ee_vcm.py
(needs Earth Engine credentials and project ee-carlosmendez777; computations only, no export task).
"""
import ee
import numpy as np
import pandas as pd

from lib import fifths_2011, save, OUT

ee.Initialize(project='ee-carlosmendez777')
units = ee.FeatureCollection('projects/ee-carlosmendez777/assets/bolivia/bolivia343').select(['geo_id'])
vnl_ic = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21').select('average_masked')
vcm_ic = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG')
vsl_ic = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG')
proj = vcm_ic.first().projection()


def vnl(y):
    return vnl_ic.filterDate(f'{y}-01-01', f'{y + 1}-01-01').first()


lit = ee.ImageCollection([vnl(y).gt(0) for y in range(2013, 2017)]).max()


def monthly_mean(ic, y):
    m = ic.filterDate(f'{y}-01-01', f'{y + 1}-01-01').map(lambda i: i.select('avg_rad').updateMask(i.select('cf_cvg').gt(0)))
    return m.mean().max(0)


rows = []
for y in range(2013, 2017):
    bands = [vnl(y).unmask(0).rename('vnl'), monthly_mean(vcm_ic, y).unmask(0).rename('vcm')]
    if y >= 2014:
        bands.append(monthly_mean(vsl_ic, y).unmask(0).rename('vcmsl'))
    img = ee.Image.cat(bands).updateMask(lit)
    fc = img.reduceRegions(collection=units, reducer=ee.Reducer.sum(), crs=proj, scale=proj.nominalScale())
    data = fc.getInfo()['features']
    for f in data:
        p = f['properties']
        rows.append({'geo_id': p['geo_id'], 'year': y, **{k: p.get(k) for k in ('vnl', 'vcm', 'vcmsl')}})
    print('year', y, 'done', len(data))

df = pd.DataFrame(rows)
df.to_csv(OUT / 'a7_ee_vcm_units.csv', index=False)
F = fifths_2011()
df['fifth'] = df.geo_id.map(F)


def lr(a, b):
    with np.errstate(divide='ignore', invalid='ignore'):
        return np.log(a) - np.log(b)


res = {'n_units': int(df.geo_id.nunique())}
# (1) pure configuration effect
cfg = {}
for y in (2014, 2015, 2016):
    d = df[df.year == y].copy()
    d['r'] = lr(d.vcmsl.astype(float), d.vcm.astype(float))
    d = d[np.isfinite(d.r)]
    cfg[y] = {'national': float(np.log(d.vcmsl.sum() / d.vcm.sum())), 'n': int(len(d)),
              'by_fifth_median': {int(q): float(g.r.median()) for q, g in d.groupby('fifth')}}
res['config_effect_ln_vcmsl_over_vcm'] = cfg
# (2) 2013 -> 2014 change, VNL v2 (switch inside) vs monthly vcmcfg (no switch)
w = {s: df.pivot(index='geo_id', columns='year', values=s).astype(float) for s in ('vnl', 'vcm')}
ch = {}
for s in ('vnl', 'vcm'):
    c = lr(w[s][2014], w[s][2013])
    c = c[np.isfinite(c)]
    ch[s] = {'national': float(np.log(w[s][2014].sum() / w[s][2013].sum())),
             'by_fifth_median': {int(q): float(g.median()) for q, g in c.groupby(F.reindex(c.index))}}
    # a within-configuration placebo: 2014 -> 2015 and 2015 -> 2016
    for a in (2014, 2015):
        c2 = lr(w[s][a + 1], w[s][a]); c2 = c2[np.isfinite(c2)]
        ch[s][f'{a}_{a + 1}_by_fifth_median'] = {int(q): float(g.median()) for q, g in c2.groupby(F.reindex(c2.index))}
res['change_2013_2014'] = ch
res['switch_minus_noswitch_by_fifth'] = {q: ch['vnl']['by_fifth_median'][q] - ch['vcm']['by_fifth_median'][q] for q in range(1, 6)
                                         if q in ch['vnl']['by_fifth_median'] and q in ch['vcm']['by_fifth_median']}
save('a7_ee_vcm', res)
print(res)
