"""Earth Engine session for the NTL4Bolivia pipelines.

The project is read from EE_PROJECT (default: the owner's Cloud project, which holds the source
assets). Credentials are the user's own `earthengine authenticate` ones; nothing is written here.
"""
import os

import ee

PROJECT = os.environ.get('EE_PROJECT', 'ee-carlosmendez777')
ASSETS = f'projects/{PROJECT}/assets'
VIIRS_LIKE = f'{ASSETS}/viirs_like_annual'          # Cheng et al. (2026), 15", radiance
VIIRS_LIKE_MONTHLY = f'{ASSETS}/viirs_like_monthly'  # the same, monthly, 1992-04 to 2024-12 (properties year, month)
DMSP_LIKE = f'{ASSETS}/dmsp_like_econ'              # Chiovelli et al. (2026), 30", DN
BOUNDARIES = f'{ASSETS}/bolivia/bolivia343'         # SDSN Bolivia (2025), 343 units
WORLDPOP = 'WorldPop/GP/100m/R2025A/v1/pop'          # band population, country BOL
JRC_YEARLY = 'JRC/GSW1_4/YearlyHistory'             # waterClass: 0 no data, 1 not water, 2 seasonal, 3 permanent
OUT_ROOT = f'{ASSETS}/ntl4bolivia'                  # everything this project writes to EE

_done = False


def init():
    global _done
    if not _done:
        ee.Initialize(project=PROJECT)
        _done = True
    return ee
