"""The four NTL4Bolivia datasets and their zonal statistics: the single source every builder reads
(panels, documents, Stata, notebooks, evaluation, website, API, MCP).

A dataset is a series (VIIRS-like, DMSP-like) in one kind (original, reharmonized). Each carries many
zonal statistics per unit and year (STATS). A statistic belongs to one FAMILY, which fixes its pixels:

    mean   area statistics: the unit's land pixels of the year (permanent water of the year and salt flats
           left out), each pixel once, a dark pixel as 0
    pw     population statistics: all the unit's member pixels, each weighted by its WorldPop 2024 people

In a reharmonized dataset, a statistic that scales with light (rh=True) is computed on the reharmonized
image of its family: area statistics on the image made with the link fitted on the plain mean, population
statistics on the image made with the link fitted on the PW mean (two links per unit, as in 1.0).
Statistics that do not scale with light (counts and shares above a threshold, CV, Gini) exist only in the
original datasets: a link rescales light; it cannot fix a count or a shape.

V1 maps each of the eight 1.0 datasets to its 2.0 dataset and statistic family (CHANGELOG, notices,
the evaluation's amendment).

2.1 adds the MONTHLY datasets (MSERIES, MDS): the same series' monthly images (Cheng et al. 2026's monthly
VIIRS-like, April 1992 - December 2024; 393 months, keyed by the period 'YYYY-MM'), on the same grid, with the
same masks, weights and statistics as the annual VIIRS-like (their `base` series). SERIES and DS stay the four
annual datasets, so every annual builder is unchanged; ALL_DS holds all of them, annual first.
"""
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DATASETS = REPO / 'datasets'
SHARED = DATASETS / '_shared'
YEARS = list(range(1992, 2025))
MONTHS = [f'{y}-{m:02d}' for y in YEARS for m in range(1, 13) if (y, m) >= (1992, 4)]     # 393 periods 'YYYY-MM'
VERSION = '2.0'
RELEASED = '2026-12-05'      # the date of the version's data (CITATION.cff, the documents)
# The project's release (2.1 adds the monthly datasets). The four annual datasets keep version 2.0: their data files
# and numbers are 2.0's, unchanged; the monthly datasets are new in 2.1.
RELEASE = '2.1'
RELEASE_DATE = '2026-12-06'


@dataclass(frozen=True)
class Series:
    key: str
    label: str
    source: str
    doi: str
    unit: str            # unit of the light value
    unit_short: str
    grid: str            # '15s' or '30s'
    pixel: str
    era1: tuple
    era2: tuple
    era_names: tuple
    seam: tuple          # the two years compared across the seam
    phase_name: str      # name of the column for the VIIRS input phase
    phases: dict = field(default_factory=dict)
    partial_years: tuple = ()
    lit: dict = field(default_factory=dict)
    freq: str = 'annual'     # 'annual' (eras, seam, phases in years) or 'monthly' (in periods 'YYYY-MM')
    base: str = ''           # the annual series whose grid, masks, thresholds and statistics a monthly series uses
    asset: str = ''          # the Earth Engine collection (monthly series; the annual ones are in ee/auth.py)

    @property
    def stats_key(self):
        """The series key the catalogue (Stat.series) and the grids (lib/grid.GRIDS) know it by."""
        return self.base or self.key

    @property
    def monthly(self):
        return self.freq == 'monthly'


SERIES = {
    'viirs-like': Series(
        key='viirs-like', label='VIIRS-like', source='Cheng et al. (2026)', doi='10.5194/essd-18-3449-2026',
        unit='nW/cm²/sr', unit_short='nW', grid='15s', pixel='15″ (about 464 m)',
        era1=(1992, 2011), era2=(2012, 2024), era_names=('reconstructed from DMSP', 'VIIRS'),
        seam=(2011, 2013), phase_name='viirs_phase', phases={0: (1992, 2011), 1: (2012, 2016), 2: (2017, 2024)},
        partial_years=(1992, 2012), lit={'lit': 0.4}),
    'dmsp-like': Series(
        key='dmsp-like', label='DMSP-like', source='Chiovelli et al. (2026)', doi='10.1093/ej/ueaf134',
        unit='DN', unit_short='DN', grid='30s', pixel='30″ (about 928 m)',
        era1=(1992, 2013), era2=(2014, 2024), era_names=('DMSP-OLS', 'derived from VIIRS'),
        seam=(2013, 2014), phase_name='vnl_phase', phases={0: (1992, 2013), 1: (2014, 2016), 2: (2017, 2024)},
        lit={'lit': 0, 'litt': 9, 'gt63': 63}),
}
KINDS = ('original', 'reharmonized')
FAMILIES = ('mean', 'pw')
MSERIES = {
    'viirs-like-monthly': Series(
        key='viirs-like-monthly', label='VIIRS-like monthly', source='Cheng et al. (2026)', doi='10.5194/essd-18-3449-2026',
        unit='nW/cm²/sr', unit_short='nW', grid='15s', pixel='15″ (about 464 m)',
        era1=('1992-04', '2012-03'), era2=('2012-04', '2024-12'), era_names=('reconstructed from DMSP', 'VIIRS'),
        seam=('2012-03', '2012-04'), phase_name='viirs_phase',
        phases={0: ('1992-04', '2012-03'), 1: ('2012-04', '2016-12'), 2: ('2017-01', '2024-12')},
        lit={'lit': 0.4}, freq='monthly', base='viirs-like', asset='viirs_like_monthly'),
}
# The first VIIRS months (April-December 2012) sit 0.09-0.20 log points below the VIIRS era's trend in every fifth
# of units, in the source itself (the annual 2012 composite too): flag_viirs_2012 marks them in both monthly
# datasets (owner, 2026-12-06, checkpoint 3 of 2.1; pipelines/reharmonize/results/seam_stats_monthly.json)
VIIRS_2012 = ('2012-04', '2012-12')


@dataclass(frozen=True)
class Dataset:
    id: str
    series: Series
    kind: str            # 'original' or 'reharmonized'
    order: int
    version: str = VERSION

    @property
    def folder(self):
        return DATASETS / self.id

    @property
    def rh(self):
        return self.kind == 'reharmonized'

    @property
    def title(self):
        return f'{self.series.label}, {self.kind}'

    @property
    def stem(self):
        return f"ntl4bolivia_{self.id.replace('-', '_')}"

    @property
    def monthly(self):
        return self.series.monthly

    @property
    def twin(self):
        """The same series in the other kind (None for a monthly series without its reharmonized dataset)."""
        return ALL_DS.get(f"{self.series.key}-{'original' if self.rh else 'reharmonized'}")

    @property
    def sibling(self):
        """The same kind in the other series (annual only: there is no monthly DMSP-like)."""
        if self.monthly:
            return None
        return DS[f"{'dmsp-like' if self.series.key == 'viirs-like' else 'viirs-like'}-{self.kind}"]

    @property
    def annual(self):
        """The annual dataset of the same base series and kind (for a monthly dataset)."""
        return DS[f'{self.series.stats_key}-{self.kind}']

    def stats(self):
        """The statistics this dataset carries, in column order."""
        return [s for s in STATS.values() if self.series.stats_key in s.series and (s.rh or not self.rh)]

    def col(self, stat):
        """The column of a statistic in this dataset's panel (reharmonized columns end in _rh)."""
        s = STATS[stat] if isinstance(stat, str) else stat
        return s.id + '_rh' if self.rh and s.rh and s.kind != 'size' else s.id


def _make():
    out, i = {}, 0
    for kind in KINDS:
        for s in ('dmsp-like', 'viirs-like'):
            i += 1
            d = Dataset(id=f'{s}-{kind}', series=SERIES[s], kind=kind, order=i)
            out[d.id] = d
    return out


DS = _make()
# the monthly datasets, after the four annual ones. The reharmonized one is built because the frozen seam check
# (evaluation amendment 2, evaluation/MONTHLY.md) called for it: both statistics failed M1 and M3 (2026-12-06)
MONTHLY_KINDS = ('original', 'reharmonized')
MDS = {f'{k}-{kind}': Dataset(id=f'{k}-{kind}', series=S, kind=kind, order=len(DS) + 1 + i, version=RELEASE)
       for k, S in MSERIES.items() for i, kind in enumerate(MONTHLY_KINDS)}
ALL_DS = {**DS, **MDS}


def period(year, month):
    return f'{year}-{month:02d}'


def era_of(series, t):
    """1 or 2: the era of a year (annual series) or a period 'YYYY-MM' (monthly)."""
    return 1 if t <= series.era1[1] else 2


def phase_of(series, t):
    return next(k for k, (a, b) in series.phases.items() if a <= t <= b)


@dataclass(frozen=True)
class Stat:
    """One zonal statistic. `rh`: scales with light, so the reharmonized datasets carry it (on the image of
    its family); size statistics are carried unchanged. `menu`: offered in the dashboard's statistic menu
    (the near-constant ones are not; see MENU_RULE). `evaluated`: judged by the frozen common evaluation."""
    id: str
    family: str          # 'mean' (area: land pixels) or 'pw' (people: all member pixels, WorldPop 2024)
    kind: str            # 'level' | 'spread' | 'extent' | 'size'
    unit: str            # 'bright' (light units) | 'sum' (light units x pixels) | 'pc' (per person) | 'count'
                         # (pixels) | 'persons' | 'share' (0-1) | 'ratio' (unitless)
    scale: str           # 'log' or 'linear' (the default axis and colour scale)
    rh: bool
    menu: bool
    en: tuple            # (label, short)
    es: tuple
    evaluated: bool = False
    series: tuple = ('viirs-like', 'dmsp-like')
    years: tuple = (1992, 2024)
    source: str = 'local'    # 'local' (pipelines/lib/zonal.py) or 'ee' (Earth Engine only: ntl_pw_tv)
    threshold: str = ''      # the lit threshold key of Series.lit, for the threshold statistics
    q: int = 0               # the percentile, for quantiles (0 = min, 100 = max)
    stata_format: str = '%12.0g'


def _stats():
    S = []
    add = S.append
    # size (the weights of every aggregate; identical in the reharmonized datasets)
    add(Stat('n_px', 'mean', 'size', 'count', 'log', True, False, ('Land pixels', 'land px'), ('Píxeles de tierra', 'px de tierra'), stata_format='%9.0f'))
    add(Stat('n_px_all', 'pw', 'size', 'count', 'log', True, False, ('All pixels', 'all px'), ('Todos los píxeles', 'todos los px'), stata_format='%9.0f'))
    add(Stat('pop_wp_2024', 'pw', 'size', 'persons', 'log', True, False, ('People (WorldPop 2024)', 'people'), ('Personas (WorldPop 2024)', 'personas'), stata_format='%12.1f'))
    # level, area
    add(Stat('ntl_mean', 'mean', 'level', 'bright', 'log', True, True, ('Mean light over land', 'mean'), ('Luz media sobre tierra', 'media'), evaluated=True))
    add(Stat('ntl_sum', 'mean', 'level', 'sum', 'log', True, True, ('Total light', 'total'), ('Luz total', 'total')))
    for q, en, es in ((0, 'Darkest land pixel (minimum)', 'Píxel de tierra más oscuro (mínimo)'),
                      (10, '10th percentile of land pixels', 'Percentil 10 de los píxeles de tierra'),
                      (25, '25th percentile of land pixels', 'Percentil 25 de los píxeles de tierra'),
                      (50, 'Median land pixel', 'Píxel de tierra mediano'),
                      (75, '75th percentile of land pixels', 'Percentil 75 de los píxeles de tierra'),
                      (90, '90th percentile of land pixels', 'Percentil 90 de los píxeles de tierra'),
                      (99, '99th percentile of land pixels', 'Percentil 99 de los píxeles de tierra'),
                      (100, 'Brightest land pixel (maximum)', 'Píxel de tierra más brillante (máximo)')):
        name = {0: 'ntl_min', 100: 'ntl_max'}.get(q, f'ntl_p{q}')
        short = {0: 'min', 100: 'max'}.get(q, f'p{q}')
        add(Stat(name, 'mean', 'level', 'bright', 'log', True, q in (99, 100), (en, short), (es, short), q=q))
    add(Stat('ntl_pc_census', 'mean', 'level', 'pc', 'log', True, True, ('Light per person (census)', 'per person'), ('Luz por persona (censo)', 'por persona')))
    # spread, area
    add(Stat('ntl_sd', 'mean', 'spread', 'bright', 'log', True, True, ('Spread of land pixels (SD)', 'SD'), ('Dispersión de los píxeles (DE)', 'DE')))
    add(Stat('ntl_cv', 'mean', 'spread', 'ratio', 'log', False, True, ('Coefficient of variation', 'CV'), ('Coeficiente de variación', 'CV')))
    add(Stat('ntl_gini', 'mean', 'spread', 'ratio', 'linear', False, True, ('Concentration of light (Gini)', 'Gini'), ('Concentración de la luz (Gini)', 'Gini'), stata_format='%6.4f'))
    # extent, area: above the series' lit thresholds
    for k, ser, en, es in (('lit', ('viirs-like', 'dmsp-like'), 'lit', 'iluminados'),
                           ('litt', ('dmsp-like',), 'strictly lit (DN > 9)', 'claramente iluminados (DN > 9)'),
                           ('gt63', ('dmsp-like',), 'above DN 63', 'sobre DN 63')):
        main = k == 'lit'
        add(Stat(f'n_px_{k}', 'mean', 'extent', 'count', 'log', False, False, (f'Land pixels {en}', f'px {k}'), (f'Píxeles de tierra {es}', f'px {k}'), series=ser, threshold=k, stata_format='%9.0f'))
        add(Stat(f'share_{k}', 'mean', 'extent', 'share', 'linear', False, main, (f'Share of land {en}', f'share {k}'), (f'Proporción de tierra {es}', f'prop. {k}'), series=ser, threshold=k, stata_format='%6.4f'))
        add(Stat(f'ntl_sum_{k}', 'mean', 'extent', 'sum', 'log', False, False, (f'Total light of pixels {en}', f'total {k}'), (f'Luz total de los píxeles {es}', f'total {k}'), series=ser, threshold=k))
        add(Stat(f'ntl_mean_{k}', 'mean', 'extent', 'bright', 'log', False, main, (f'Mean light of pixels {en}', f'mean {k}'), (f'Luz media de los píxeles {es}', f'media {k}'), series=ser, threshold=k))
    # level, people
    add(Stat('ntl_pw', 'pw', 'level', 'bright', 'log', True, True, ('Brightness where people live (PW mean)', 'PW mean'), ('Brillo donde vive la gente (media PP)', 'media PP'), evaluated=True))
    for q, en, es in ((10, 'Light of the 10th-percentile person', 'Luz de la persona del percentil 10'),
                      (50, 'Light of the median person', 'Luz de la persona mediana'),
                      (90, 'Light of the 90th-percentile person', 'Luz de la persona del percentil 90')):
        add(Stat(f'ntl_pw_p{q}', 'pw', 'level', 'bright', 'log', True, q == 90, (en, f'PW p{q}'), (es, f'PP p{q}'), q=q))
    add(Stat('ntl_pw_tv', 'pw', 'level', 'bright', 'log', False, False, ('PW mean with each year\'s people (2015-2024)', 'PW mean, yearly people'), ('Media PP con la población de cada año (2015-2024)', 'media PP, población anual'), years=(2015, 2024), source='ee'))
    # spread, people
    add(Stat('ntl_pw_sd', 'pw', 'spread', 'bright', 'log', True, True, ('Spread of light among people (PW SD)', 'PW SD'), ('Dispersión de la luz entre la gente (DE PP)', 'DE PP')))
    # extent, people
    add(Stat('pop_lit', 'pw', 'extent', 'persons', 'log', False, False, ('People in lit pixels', 'people lit'), ('Personas en píxeles iluminados', 'personas ilum.'), threshold='lit', stata_format='%12.1f'))
    add(Stat('pop_share_lit', 'pw', 'extent', 'share', 'linear', False, True, ('Share of people in lit pixels', 'people lit, share'), ('Proporción de personas en píxeles iluminados', 'prop. personas ilum.'), threshold='lit', stata_format='%6.4f'))
    return {s.id: s for s in S}


STATS = _stats()
# The statistics whose published values in the original datasets are Earth Engine's (the 1.0 reductions,
# ee/originals.py; the local engine must equal them within 1e-12): the counts, sums and means NTL4Bolivia 1.0
# published. Every other statistic comes from the local zonal engine (lib/zonal.py).
FROM_EE = ('n_px', 'n_px_all', 'pop_wp_2024', 'ntl_mean', 'ntl_sum', 'ntl_pw', 'ntl_pw_tv') + tuple(
    f'{a}_{k}' for k in ('lit', 'litt', 'gt63') for a in ('n_px', 'ntl_sum', 'ntl_mean', 'share'))
DEFAULT_STAT = 'ntl_mean'
EVALUATED = [s for s in STATS if STATS[s].evaluated]          # ['ntl_mean', 'ntl_pw']
HEADLINE = {'mean': 'ntl_mean', 'pw': 'ntl_pw'}                 # the statistic each link was fitted on
# The menu rule, frozen: a statistic is offered in the dashboard's menu if, in 2024, fewer than half of the
# 343 units share one value, in every series that has it (originals/assemble.py checks it and writes the
# evidence to originals/results/stats_menu.json). Size statistics and the counts and sums that restate a
# menu share (n_px_lit, ntl_sum_lit, pop_lit) are left to the Explorer's list by design.
MENU_RULE = {'year': 2024, 'max_share_one_value': 0.5}
MENU_DESIGN = {      # statistics the rule would admit but the menu leaves to the Explorer's list, and why
    'n_px_lit': 'restates share_lit (a count of the same pixels)',
    'ntl_sum_lit': 'restates ntl_sum (almost all light is in lit pixels)',
    'pop_lit': 'restates pop_share_lit (a count of the same people)',
    'ntl_pw_tv': 'ten years only (2015-2024), and a check of the fixed 2024 weights rather than a measure',
    **{f'{a}_{k}': 'one series only (DMSP-like)' for k in ('litt', 'gt63') for a in ('n_px', 'share', 'ntl_sum', 'ntl_mean')},
}

# 1.0 -> 2.0: each 1.0 dataset is a family of a 2.0 dataset; its headline column keeps its name
V1 = {f'{s}-{k}-{w}': {'dataset': f'{s}-{k}', 'family': w, 'stat': HEADLINE[w],
                       'column': HEADLINE[w] + ('_rh' if k == 'reharmonized' else '')}
      for s in SERIES for k in KINDS for w in FAMILIES}
