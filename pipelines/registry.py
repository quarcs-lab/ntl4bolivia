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
Statistics that do not scale with light (counts and shares above a threshold) exist only in the original
datasets: a link rescales light; it cannot fix a count.

2.2 adds the INEQUALITY statistics (kind 'inequality', Stat.shape): how unequal light is inside each unit, in three
views (area: land pixels; people: pixels weighted by their people; light per person), with the NLDI and the spatial
structure of the lit land, inequality between the unit's settlements (its lit clusters) and, 2015-2024, the
people statistics again with each year's WorldPop (suffix _tv; Stat.years) (lib/inequality.py). Every one ignores
scale, so a reharmonized dataset carries them computed on its own images (columns ending in _rh), with 'lit' read
from the source image; ntl_cv and ntl_gini join them there. The monthly datasets carry a core set (Stat.freqs).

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
# The version of every dataset (2.2 adds the inequality statistics to all six, so every data file changes) and its
# date (CITATION.cff, the documents); the project's release is the same.
VERSION = '2.2'
RELEASED = '2026-12-07'
RELEASE = VERSION
RELEASE_DATE = RELEASED
# The Zenodo concept DOI: every GitHub Release is archived under it with a version DOI of its own (2.2: 10.5281/zenodo.24919720);
# the concept DOI always resolves to the latest version, so the documents of any version can carry it.
DOI = '10.5281/zenodo.24919719'
# The earlier versions the documents speak of: 2.0, the four annual datasets (D18-D27); 2.1, the two monthly
# datasets (D28-D38), whose annual data files were 2.0's, byte for byte.
V20, V20_DATE = '2.0', '2026-12-05'
V21, V21_DATE = '2.1', '2026-12-06'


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

    @property
    def freq_key(self):
        return 'monthly' if self.monthly else 'annual'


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
        return [s for s in STATS.values() if self.series.stats_key in s.series and (s.rh or s.shape or not self.rh)
                and self.series.freq_key in s.freqs]

    def col(self, stat):
        """The column of a statistic in this dataset's panel (reharmonized columns end in _rh)."""
        s = STATS[stat] if isinstance(stat, str) else stat
        return s.id + '_rh' if self.rh and (s.rh or s.shape) and s.kind != 'size' else s.id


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
    (the near-constant ones are not; see MENU_RULE). `evaluated`: judged by the frozen common evaluation.
    `shape`: an inequality statistic (2.2): it ignores scale, so a reharmonized dataset carries it computed on its
    own images (lib/inequality.py). `freqs`: the frequencies that carry it. `view`: its view (INEQUALITY.md)."""
    id: str
    family: str          # 'mean' (area: land pixels) or 'pw' (people: all member pixels, WorldPop 2024)
    kind: str            # 'level' | 'spread' | 'extent' | 'size' | 'inequality'
    unit: str            # 'bright' (light units) | 'sum' (light units x pixels) | 'pc' (per person) | 'count'
                         # (pixels) | 'clusters' (of lit land: n_clusters_lit)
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
    shape: bool = False
    freqs: tuple = ('annual', 'monthly')
    view: str = ''           # inequality statistics: 'ntl' | 'ntl_pw' | 'ntl_lpp' | 'nldi' | 'spatial' | 'lpp' | 'settle'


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
        add(Stat(name, 'mean', 'level', 'bright', 'log', True, q == 100, (en, short), (es, short), q=q))
    add(Stat('ntl_pc_census', 'mean', 'level', 'pc', 'log', True, True, ('Light per person (census)', 'per person'), ('Luz por persona (censo)', 'por persona')))
    # spread, area
    add(Stat('ntl_sd', 'mean', 'spread', 'bright', 'log', True, False, ('Spread of land pixels (SD)', 'SD'), ('Dispersión de los píxeles (DE)', 'DE')))
    add(Stat('ntl_cv', 'mean', 'spread', 'ratio', 'log', False, False, ('Coefficient of variation', 'CV'), ('Coeficiente de variación', 'CV'), shape=True, view='ntl'))
    add(Stat('ntl_gini', 'mean', 'spread', 'ratio', 'linear', False, False, ('Concentration of light (Gini)', 'Gini'), ('Concentración de la luz (Gini)', 'Gini'), stata_format='%6.4f', shape=True, view='ntl'))
    # extent, area: above the series' lit thresholds
    for k, ser, en, es in (('lit', ('viirs-like', 'dmsp-like'), 'lit', 'iluminados'),
                           ('litt', ('dmsp-like',), 'strictly lit (DN > 9)', 'claramente iluminados (DN > 9)'),
                           ('gt63', ('dmsp-like',), 'above DN 63', 'sobre DN 63')):
        main = k == 'lit'
        add(Stat(f'n_px_{k}', 'mean', 'extent', 'count', 'log', False, False, (f'Land pixels {en}', f'px {k}'), (f'Píxeles de tierra {es}', f'px {k}'), series=ser, threshold=k, stata_format='%9.0f'))
        add(Stat(f'share_{k}', 'mean', 'extent', 'share', 'linear', False, False, (f'Share of land {en}', f'share {k}'), (f'Proporción de tierra {es}', f'prop. {k}'), series=ser, threshold=k, stata_format='%6.4f'))
        add(Stat(f'ntl_sum_{k}', 'mean', 'extent', 'sum', 'log', False, False, (f'Total light of pixels {en}', f'total {k}'), (f'Luz total de los píxeles {es}', f'total {k}'), series=ser, threshold=k))
        add(Stat(f'ntl_mean_{k}', 'mean', 'extent', 'bright', 'log', False, main, (f'Mean light of pixels {en}', f'mean {k}'), (f'Luz media de los píxeles {es}', f'media {k}'), series=ser, threshold=k))
    # level, people
    add(Stat('ntl_pw', 'pw', 'level', 'bright', 'log', True, True, ('Brightness where people live (PW mean)', 'PW mean'), ('Brillo donde vive la gente (media PP)', 'media PP'), evaluated=True))
    for q, en, es in ((10, 'Light of the 10th-percentile person', 'Luz de la persona del percentil 10'),
                      (50, 'Light of the median person', 'Luz de la persona mediana'),
                      (90, 'Light of the 90th-percentile person', 'Luz de la persona del percentil 90')):
        add(Stat(f'ntl_pw_p{q}', 'pw', 'level', 'bright', 'log', True, False, (en, f'PW p{q}'), (es, f'PP p{q}'), q=q))
    add(Stat('ntl_pw_tv', 'pw', 'level', 'bright', 'log', False, False, ('PW mean with each year\'s people (2015-2024)', 'PW mean, yearly people'), ('Media PP con la población de cada año (2015-2024)', 'media PP, población anual'), years=(2015, 2024), source='ee'))
    # spread, people
    add(Stat('ntl_pw_sd', 'pw', 'spread', 'bright', 'log', True, False, ('Spread of light among people (PW SD)', 'PW SD'), ('Dispersión de la luz entre la gente (DE PP)', 'DE PP')))
    # extent, people
    add(Stat('pop_lit', 'pw', 'extent', 'persons', 'log', False, False, ('People in lit pixels', 'people lit'), ('Personas en píxeles iluminados', 'personas ilum.'), threshold='lit', stata_format='%12.1f'))
    add(Stat('pop_share_lit', 'pw', 'extent', 'share', 'linear', False, True, ('Share of people in lit pixels', 'people lit, share'), ('Proporción de personas en píxeles iluminados', 'prop. personas ilum.'), threshold='lit', stata_format='%6.4f'))
    # inequality inside the unit (2.2, lib/inequality.py): area view (ntl_), people view (ntl_pw_), light per person
    # (ntl_lpp_), the NLDI, the spatial structure of the lit land; the monthly datasets carry the core set
    add(Stat('ntl_theil', 'mean', 'inequality', 'ratio', 'linear', False, False, ('Theil T of land light', 'Theil T'), ('Theil T de la luz de la tierra', 'Theil T'), shape=True, view='ntl', freqs=('annual', 'monthly'), stata_format='%7.4f'))
    add(Stat('ntl_atk05', 'mean', 'inequality', 'ratio', 'linear', False, False, ('Atkinson (0.5) of land light', 'Atkinson (0.5)'), ('Atkinson (0,5) de la luz de la tierra', 'Atkinson (0,5)'), shape=True, view='ntl', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_hoover', 'mean', 'inequality', 'share', 'linear', False, False, ('Hoover of land light', 'Hoover'), ('Hoover de la luz de la tierra', 'Hoover'), shape=True, view='ntl', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_top1', 'mean', 'inequality', 'share', 'linear', False, False, ('Top 1 % share of land light', 'top 1 %'), ('Parte del 1 % superior de la luz de la tierra', 'sup. 1 %'), shape=True, view='ntl', freqs=('annual', 'monthly'), stata_format='%6.4f'))
    add(Stat('ntl_gini_lit', 'mean', 'inequality', 'ratio', 'linear', False, False, ('Gini of land light, lit only', 'Gini lit'), ('Gini de la luz de la tierra, solo iluminados', 'Gini ilum.'), shape=True, view='ntl', freqs=('annual',), threshold='lit', stata_format='%6.4f'))
    add(Stat('ntl_theil_lit', 'mean', 'inequality', 'ratio', 'linear', False, False, ('Theil T of land light, lit only', 'Theil T lit'), ('Theil T de la luz de la tierra, solo iluminados', 'Theil T ilum.'), shape=True, view='ntl', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_mld_lit', 'mean', 'inequality', 'ratio', 'linear', False, False, ('MLD of land light, lit only', 'MLD lit'), ('DLM de la luz de la tierra, solo iluminados', 'DLM ilum.'), shape=True, view='ntl', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_pw_gini', 'pw', 'inequality', 'ratio', 'linear', False, True, ('Gini of light among people', 'PW Gini'), ('Gini de la luz entre la gente', 'Gini PP'), shape=True, view='ntl_pw', freqs=('annual', 'monthly'), stata_format='%6.4f'))
    add(Stat('ntl_pw_cv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('CV of light among people', 'PW CV'), ('CV de la luz entre la gente', 'CV PP'), shape=True, view='ntl_pw', freqs=('annual',), stata_format='%9.4f'))
    add(Stat('ntl_pw_theil', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light among people', 'PW Theil T'), ('Theil T de la luz entre la gente', 'Theil T PP'), shape=True, view='ntl_pw', freqs=('annual', 'monthly'), stata_format='%7.4f'))
    add(Stat('ntl_pw_atk05', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Atkinson (0.5) of light among people', 'PW Atkinson (0.5)'), ('Atkinson (0,5) de la luz entre la gente', 'Atkinson (0,5) PP'), shape=True, view='ntl_pw', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_pw_hoover', 'pw', 'inequality', 'share', 'linear', False, False, ('Hoover of light among people', 'PW Hoover'), ('Hoover de la luz entre la gente', 'Hoover PP'), shape=True, view='ntl_pw', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_pw_top10', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 10 % share of light among people', 'PW top 10 %'), ('Parte del 10 % superior de la luz entre la gente', 'sup. 10 % PP'), shape=True, view='ntl_pw', freqs=('annual', 'monthly'), stata_format='%6.4f'))
    add(Stat('ntl_pw_top1', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 1 % share of light among people', 'PW top 1 %'), ('Parte del 1 % superior de la luz entre la gente', 'sup. 1 % PP'), shape=True, view='ntl_pw', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_pw_gini_lit', 'pw', 'inequality', 'ratio', 'linear', False, True, ('Gini of light among people, lit only', 'PW Gini lit'), ('Gini de la luz entre la gente, solo iluminados', 'Gini PP ilum.'), shape=True, view='ntl_pw', freqs=('annual', 'monthly'), threshold='lit', stata_format='%6.4f'))
    add(Stat('ntl_pw_theil_lit', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light among people, lit only', 'PW Theil T lit'), ('Theil T de la luz entre la gente, solo iluminados', 'Theil T PP ilum.'), shape=True, view='ntl_pw', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_pw_mld_lit', 'pw', 'inequality', 'ratio', 'linear', False, False, ('MLD of light among people, lit only', 'PW MLD lit'), ('DLM de la luz entre la gente, solo iluminados', 'DLM PP ilum.'), shape=True, view='ntl_pw', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_lpp_gini', 'pw', 'inequality', 'ratio', 'linear', False, True, ('Gini of light per person', 'LPP Gini'), ('Gini de la luz por persona', 'Gini LPP'), shape=True, view='ntl_lpp', freqs=('annual', 'monthly'), stata_format='%6.4f'))
    add(Stat('ntl_lpp_theil', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light per person', 'LPP Theil T'), ('Theil T de la luz por persona', 'Theil T LPP'), shape=True, view='ntl_lpp', freqs=('annual', 'monthly'), stata_format='%7.4f'))
    add(Stat('ntl_lpp_atk05', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Atkinson (0.5) of light per person', 'LPP Atkinson (0.5)'), ('Atkinson (0,5) de la luz por persona', 'Atkinson (0,5) LPP'), shape=True, view='ntl_lpp', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_lpp_hoover', 'pw', 'inequality', 'share', 'linear', False, False, ('Hoover of light per person', 'LPP Hoover'), ('Hoover de la luz por persona', 'Hoover LPP'), shape=True, view='ntl_lpp', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_lpp_top10', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 10 % share of light per person', 'LPP top 10 %'), ('Parte del 10 % superior de la luz por persona', 'sup. 10 % LPP'), shape=True, view='ntl_lpp', freqs=('annual', 'monthly'), stata_format='%6.4f'))
    add(Stat('ntl_lpp_top1', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 1 % share of light per person', 'LPP top 1 %'), ('Parte del 1 % superior de la luz por persona', 'sup. 1 % LPP'), shape=True, view='ntl_lpp', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('ntl_lpp_gini_lit', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Gini of light per person, lit only', 'LPP Gini lit'), ('Gini de la luz por persona, solo iluminados', 'Gini LPP ilum.'), shape=True, view='ntl_lpp', freqs=('annual',), threshold='lit', stata_format='%6.4f'))
    add(Stat('ntl_lpp_theil_lit', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light per person, lit only', 'LPP Theil T lit'), ('Theil T de la luz por persona, solo iluminados', 'Theil T LPP ilum.'), shape=True, view='ntl_lpp', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_lpp_mld_lit', 'pw', 'inequality', 'ratio', 'linear', False, False, ('MLD of light per person, lit only', 'LPP MLD lit'), ('DLM de la luz por persona, solo iluminados', 'DLM LPP ilum.'), shape=True, view='ntl_lpp', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_nldi', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Night Light Development Index (NLDI)', 'NLDI'), ('Índice de Desarrollo de Luz Nocturna (NLDI)', 'NLDI'), shape=True, view='nldi', freqs=('annual', 'monthly'), stata_format='%6.4f'))
    add(Stat('n_clusters_lit', 'mean', 'inequality', 'clusters', 'linear', False, False, ('Clusters of lit land', 'lit clusters'), ('Grupos de tierra iluminada', 'grupos ilum.'), shape=True, view='spatial', freqs=('annual',), threshold='lit', stata_format='%6.0f'))
    add(Stat('primacy_light', 'mean', 'inequality', 'share', 'linear', False, True, ('Light in the brightest cluster', 'light primacy'), ('Luz en el grupo más brillante', 'primacía luz'), shape=True, view='spatial', freqs=('annual',), threshold='lit', stata_format='%6.4f'))
    add(Stat('primacy_pop', 'mean', 'inequality', 'share', 'linear', False, False, ('People in the brightest cluster', 'people primacy'), ('Gente en el grupo más brillante', 'primacía gente'), shape=True, view='spatial', freqs=('annual',), threshold='lit', stata_format='%6.4f'))
    add(Stat('moran_i', 'mean', 'inequality', 'ratio', 'linear', False, False, ("Spatial clustering of light (Moran's I)", "Moran's I"), ('Agrupamiento espacial de la luz (I de Moran)', 'I de Moran'), shape=True, view='spatial', freqs=('annual',), stata_format='%7.4f'))
    add(Stat('share_light_nopop', 'pw', 'inequality', 'share', 'linear', False, False, ('Light where no one lives', 'light, no people'), ('Luz donde no vive nadie', 'luz sin gente'), shape=True, view='lpp', freqs=('annual',), stata_format='%6.4f'))
    add(Stat('sett_gini', 'mean', 'inequality', 'ratio', 'linear', False, False, ('Inequality between settlements (Gini of their light)', 'settlement Gini'), ('Desigualdad entre asentamientos (Gini de su luz)', 'Gini asent.'), shape=True, view='settle', freqs=('annual',), threshold='lit', stata_format='%6.4f'))
    add(Stat('sett_theil', 'mean', 'inequality', 'ratio', 'linear', False, False, ('Inequality between settlements (Theil T of their light)', 'settlement Theil'), ('Desigualdad entre asentamientos (Theil T de su luz)', 'Theil asent.'), shape=True, view='settle', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('sett_pw_gini', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Light per person between settlements (Gini)', 'settlement LPP Gini'), ('Luz por persona entre asentamientos (Gini)', 'Gini LPP asent.'), shape=True, view='settle', freqs=('annual',), threshold='lit', stata_format='%6.4f'))
    add(Stat('sett_pw_theil', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Light per person between settlements (Theil T)', 'settlement LPP Theil'), ('Luz por persona entre asentamientos (Theil T)', 'Theil LPP asent.'), shape=True, view='settle', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('sett_zipf', 'mean', 'inequality', 'ratio', 'linear', False, False, ("Zipf exponent of the settlements' light", 'settlement Zipf'), ('Exponente de Zipf de la luz de los asentamientos', 'Zipf asent.'), shape=True, view='settle', freqs=('annual',), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_pw_gini_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Gini of light among people, yearly people', 'PW Gini (yearly)'), ('Gini de la luz entre la gente, población anual', 'Gini PP (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_pw_cv_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('CV of light among people, yearly people', 'PW CV (yearly)'), ('CV de la luz entre la gente, población anual', 'CV PP (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), stata_format='%9.4f'))
    add(Stat('ntl_pw_theil_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light among people, yearly people', 'PW Theil T (yearly)'), ('Theil T de la luz entre la gente, población anual', 'Theil T PP (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), stata_format='%7.4f'))
    add(Stat('ntl_pw_atk05_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Atkinson (0.5) of light among people, yearly people', 'PW Atkinson (0.5) (yearly)'), ('Atkinson (0,5) de la luz entre la gente, población anual', 'Atkinson (0,5) PP (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_pw_hoover_tv', 'pw', 'inequality', 'share', 'linear', False, False, ('Hoover of light among people, yearly people', 'PW Hoover (yearly)'), ('Hoover de la luz entre la gente, población anual', 'Hoover PP (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_pw_top10_tv', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 10 % share of light among people, yearly people', 'PW top 10 % (yearly)'), ('Parte del 10 % superior de la luz entre la gente, población anual', 'sup. 10 % PP (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_pw_top1_tv', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 1 % share of light among people, yearly people', 'PW top 1 % (yearly)'), ('Parte del 1 % superior de la luz entre la gente, población anual', 'sup. 1 % PP (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_pw_gini_lit_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Gini of light among people, lit only, yearly people', 'PW Gini lit (yearly)'), ('Gini de la luz entre la gente, solo iluminados, población anual', 'Gini PP ilum. (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%6.4f'))
    add(Stat('ntl_pw_theil_lit_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light among people, lit only, yearly people', 'PW Theil T lit (yearly)'), ('Theil T de la luz entre la gente, solo iluminados, población anual', 'Theil T PP ilum. (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_pw_mld_lit_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('MLD of light among people, lit only, yearly people', 'PW MLD lit (yearly)'), ('DLM de la luz entre la gente, solo iluminados, población anual', 'DLM PP ilum. (anual)'), shape=True, view='ntl_pw', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_lpp_gini_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Gini of light per person, yearly people', 'LPP Gini (yearly)'), ('Gini de la luz por persona, población anual', 'Gini LPP (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_lpp_theil_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light per person, yearly people', 'LPP Theil T (yearly)'), ('Theil T de la luz por persona, población anual', 'Theil T LPP (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), stata_format='%7.4f'))
    add(Stat('ntl_lpp_atk05_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Atkinson (0.5) of light per person, yearly people', 'LPP Atkinson (0.5) (yearly)'), ('Atkinson (0,5) de la luz por persona, población anual', 'Atkinson (0,5) LPP (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_lpp_hoover_tv', 'pw', 'inequality', 'share', 'linear', False, False, ('Hoover of light per person, yearly people', 'LPP Hoover (yearly)'), ('Hoover de la luz por persona, población anual', 'Hoover LPP (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_lpp_top10_tv', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 10 % share of light per person, yearly people', 'LPP top 10 % (yearly)'), ('Parte del 10 % superior de la luz por persona, población anual', 'sup. 10 % LPP (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_lpp_top1_tv', 'pw', 'inequality', 'share', 'linear', False, False, ('Top 1 % share of light per person, yearly people', 'LPP top 1 % (yearly)'), ('Parte del 1 % superior de la luz por persona, población anual', 'sup. 1 % LPP (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('ntl_lpp_gini_lit_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Gini of light per person, lit only, yearly people', 'LPP Gini lit (yearly)'), ('Gini de la luz por persona, solo iluminados, población anual', 'Gini LPP ilum. (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%6.4f'))
    add(Stat('ntl_lpp_theil_lit_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Theil T of light per person, lit only, yearly people', 'LPP Theil T lit (yearly)'), ('Theil T de la luz por persona, solo iluminados, población anual', 'Theil T LPP ilum. (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_lpp_mld_lit_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('MLD of light per person, lit only, yearly people', 'LPP MLD lit (yearly)'), ('DLM de la luz por persona, solo iluminados, población anual', 'DLM LPP ilum. (anual)'), shape=True, view='ntl_lpp', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%7.4f'))
    add(Stat('ntl_nldi_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Night Light Development Index (NLDI), yearly people', 'NLDI (yearly)'), ('Índice de Desarrollo de Luz Nocturna (NLDI), población anual', 'NLDI (anual)'), shape=True, view='nldi', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('share_light_nopop_tv', 'pw', 'inequality', 'share', 'linear', False, False, ('Light where no one lives, yearly people', 'light, no people (yearly)'), ('Luz donde no vive nadie, población anual', 'luz sin gente (anual)'), shape=True, view='lpp', freqs=('annual',), years=(2015, 2024), stata_format='%6.4f'))
    add(Stat('primacy_pop_tv', 'mean', 'inequality', 'share', 'linear', False, False, ('People in the brightest cluster, yearly people', 'people primacy (yearly)'), ('Gente en el grupo más brillante, población anual', 'primacía gente (anual)'), shape=True, view='spatial', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%6.4f'))
    add(Stat('sett_pw_gini_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Light per person between settlements (Gini), yearly people', 'settlement LPP Gini (yearly)'), ('Luz por persona entre asentamientos (Gini), población anual', 'Gini LPP asent. (anual)'), shape=True, view='settle', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%6.4f'))
    add(Stat('sett_pw_theil_tv', 'pw', 'inequality', 'ratio', 'linear', False, False, ('Light per person between settlements (Theil T), yearly people', 'settlement LPP Theil (yearly)'), ('Luz por persona entre asentamientos (Theil T), población anual', 'Theil LPP asent. (anual)'), shape=True, view='settle', freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%7.4f'))
    add(Stat('pop_share_lit_tv', 'pw', 'extent', 'share', 'linear', False, False, ('Share of people in lit pixels, yearly people', 'people lit, yearly'), ('Proporción de personas en píxeles iluminados, población anual', 'prop. ilum. (anual)'), freqs=('annual',), years=(2015, 2024), threshold='lit', stata_format='%6.4f'))
    return {s.id: s for s in S}


STATS = _stats()
# the statistics new in 2.2 (the inequality statistics and pop_share_lit_tv); the others are 2.0's (the documents' history)
NEW22 = frozenset(s.id for s in STATS.values() if s.kind == 'inequality') | {'pop_share_lit_tv'}
# The statistics whose published values in the original datasets are Earth Engine's (the 1.0 reductions,
# ee/originals.py; the local engine must equal them within 1e-12): the counts, sums and means NTL4Bolivia 1.0
# published. Every other statistic comes from the local zonal engine (lib/zonal.py).
FROM_EE = ('n_px', 'n_px_all', 'pop_wp_2024', 'ntl_mean', 'ntl_sum', 'ntl_pw', 'ntl_pw_tv') + tuple(
    f'{a}_{k}' for k in ('lit', 'litt', 'gt63') for a in ('n_px', 'ntl_sum', 'ntl_mean', 'share'))
DEFAULT_STAT = 'ntl_mean'
EVALUATED = [s for s in STATS if STATS[s].evaluated]          # ['ntl_mean', 'ntl_pw']
HEADLINE = {'mean': 'ntl_mean', 'pw': 'ntl_pw'}                 # the statistic each link was fitted on
# The menu rule, frozen: a statistic is admitted to the dashboard's menu if, in 2024, fewer than half of the
# 343 units share one value, in every series that has it (D22; originals/menu_evidence.py checks it and writes the
# evidence to originals/results/stats_menu.json and stats_menu_monthly.json).
MENU_RULE = {'year': 2024, 'max_share_one_value': 0.5}
# The menu is curated among the admitted statistics (D47, owner, 2026-12-07): one statistic for each question, the
# `menu` flag of each Stat above. The two evaluated means; the total, the brightest pixel, light per person (census)
# and the mean of the lit land; the share of people in lit pixels; and, inside the unit, the Gini of the light people
# live under, the same among the lit, the Gini of light per person and the brightest settlement's share of the light.
# The monthly menu is the same, less the statistics the monthly datasets do not carry (primacy_light).
#
# MENU_RESTATES: an admitted statistic left out because it restates a menu statistic: their Spearman rank correlation
# across the 343 units in MENU_RULE['year'] is at least RESTATES_MIN in absolute value, in every series that has both
# (menu_evidence.py checks it).
RESTATES_MIN = 0.9
MENU_RESTATES = {
    'ntl_p99': 'ntl_mean', 'ntl_sd': 'ntl_mean', 'share_lit': 'ntl_mean', 'n_px_lit': 'ntl_sum', 'ntl_sum_lit': 'ntl_sum',
    'ntl_pw_p90': 'ntl_pw', 'ntl_pw_sd': 'ntl_pw',
    **{k: 'ntl_pw_gini' for k in ('ntl_pw_cv', 'ntl_pw_theil', 'ntl_pw_atk05', 'ntl_pw_hoover', 'ntl_pw_top10', 'ntl_pw_top1',
                                  'ntl_nldi')},
    **{k: 'ntl_pw_gini_lit' for k in ('ntl_pw_theil_lit', 'ntl_pw_mld_lit')},
    **{k: 'ntl_lpp_gini' for k in ('ntl_lpp_theil', 'ntl_lpp_atk05', 'ntl_lpp_hoover', 'ntl_lpp_top10')},
}
_LAND = ('the land view of inequality: it mostly says how much of the land is dark (it falls as ntl_mean rises); '
         'ntl_pw_gini and ntl_lpp_gini measure inequality among people')
MENU_DESIGN = {      # statistics the rule admits but the menu leaves to the Explorer's list, and why
    **{k: f'restates {v} (rank correlation across the units in {MENU_RULE["year"]} of at least {RESTATES_MIN} in every '
          f'series; stats_menu.json)' for k, v in MENU_RESTATES.items()},
    **{k: _LAND for k in ('ntl_cv', 'ntl_gini', 'ntl_theil', 'ntl_atk05', 'ntl_hoover', 'ntl_top1')},
    **{k: 'the land among the lit: it mostly follows how bright the lit land is (ntl_mean_lit, ntl_max); the menu keeps '
          'one Gini among the lit, of the people (ntl_pw_gini_lit)' for k in ('ntl_gini_lit', 'ntl_theil_lit', 'ntl_mld_lit')},
    'ntl_lpp_top1': 'the light-per-person view: ntl_lpp_gini stands for it in the menu',
    **{k: 'light per person among the lit also measures how many people share each lit pixel; the menu keeps one Gini '
          'among the lit, of the people (ntl_pw_gini_lit)' for k in ('ntl_lpp_gini_lit', 'ntl_lpp_theil_lit', 'ntl_lpp_mld_lit')},
    **{k: 'the spatial structure: primacy_light stands for it in the menu' for k in ('n_clusters_lit', 'primacy_pop', 'moran_i')},
    'share_light_nopop': 'the light the light-per-person view leaves out (where no one lives): a check of that view',
    **{s.id: 'ten years only (2015-2024): the statistic again with each year\'s people, a check of the fixed 2024 weights'
       for s in STATS.values() if s.id.endswith('_tv')},
    'pop_lit': 'restates pop_share_lit (a count of the same people)',
    **{f'{a}_{k}': 'one series only (DMSP-like)' for k in ('litt', 'gt63') for a in ('n_px', 'share', 'ntl_sum', 'ntl_mean')},
}
# The menu of 2.0-2.2, before the curation (D22, D47). The descriptive seam check (D26, reharmonize/seam_stats.py) and
# the statistics notebook's comparisons (notebooks/build_overview.py, sections 3-5) keep it, so that they do not move
# with the menu; the notebook's rank correlations among these statistics are the evidence of the curation.
MENU_V20 = ('ntl_mean', 'ntl_sum', 'ntl_p99', 'ntl_max', 'ntl_pc_census', 'ntl_sd', 'ntl_cv', 'ntl_gini', 'share_lit',
            'ntl_mean_lit', 'ntl_pw', 'ntl_pw_p90', 'ntl_pw_sd', 'pop_share_lit')
# the statistics of MENU_V20 that scale with light (a link rescales them), less light per person (census)
SEAM_CHECK = tuple(k for k in MENU_V20 if STATS[k].rh and STATS[k].kind != 'size' and k != 'ntl_pc_census')
assert SEAM_CHECK == ('ntl_mean', 'ntl_sum', 'ntl_p99', 'ntl_max', 'ntl_sd', 'ntl_pw', 'ntl_pw_p90', 'ntl_pw_sd')

# 1.0 -> 2.0: each 1.0 dataset is a family of a 2.0 dataset; its headline column keeps its name
V1 = {f'{s}-{k}-{w}': {'dataset': f'{s}-{k}', 'family': w, 'stat': HEADLINE[w],
                       'column': HEADLINE[w] + ('_rh' if k == 'reharmonized' else '')}
      for s in SERIES for k in KINDS for w in FAMILIES}
