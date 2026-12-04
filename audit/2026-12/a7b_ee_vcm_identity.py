"""A-7b (Earth Engine): are the vcmcfg and vcmslcfg monthly composites the same over Bolivia?

Compares NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG with .../VCMSLCFG for June and December 2014: max and mean
of |difference| in avg_rad and cf_cvg at 2 km over a rectangle around Bolivia, and over Scandinavia
as a control (stray-light correction matters at high latitude). Result (2026-12-04): identical over
Bolivia (max |diff| 0 in both bands and months); different over Scandinavia.
Run: uv run --project audit/2026-12 --with earthengine-api python audit/2026-12/a7b_ee_vcm_identity.py
(needs Earth Engine credentials and project ee-carlosmendez777; computations only, no export task).
"""
import ee
ee.Initialize(project='ee-carlosmendez777')
a = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMCFG').filterDate('2014-01-01', '2015-01-01')
b = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG').filterDate('2014-01-01', '2015-01-01')
print('ids', a.aggregate_array('system:index').getInfo()[:3], b.aggregate_array('system:index').getInfo()[:3], a.size().getInfo(), b.size().getInfo())
boli = ee.Geometry.Rectangle([-69.7, -22.9, -57.4, -9.6])
scan = ee.Geometry.Rectangle([5, 55, 25, 65])
for name, g in (('bolivia', boli), ('scandinavia', scan)):
    for m in ('2014-06-01', '2014-12-01'):
        ia = ee.Image(a.filterDate(m, ee.Date(m).advance(1, 'month')).first())
        ib = ee.Image(b.filterDate(m, ee.Date(m).advance(1, 'month')).first())
        d = ia.select(['avg_rad', 'cf_cvg']).subtract(ib.select(['avg_rad', 'cf_cvg'])).abs()
        st = d.reduceRegion(ee.Reducer.max().combine(ee.Reducer.mean(), sharedInputs=True), g, 2000, maxPixels=1e9, bestEffort=True).getInfo()
        cv = ia.select('cf_cvg').reduceRegion(ee.Reducer.mean(), g, 2000, bestEffort=True).getInfo()
        cvb = ib.select('cf_cvg').reduceRegion(ee.Reducer.mean(), g, 2000, bestEffort=True).getInfo()
        print(name, m, st, 'cf_cvg mean vcm', cv, 'vcmsl', cvb)
