"""The eight NTL4Bolivia datasets: one record each, the single source every builder reads (panels,
documents, Stata, notebooks, evaluation, website)."""
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DATASETS = REPO / 'datasets'
SHARED = DATASETS / '_shared'
YEARS = list(range(1992, 2025))
VERSION = '1.0'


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


@dataclass(frozen=True)
class Dataset:
    id: str
    series: Series
    kind: str            # 'original' or 'reharmonized'
    weight: str          # 'mean' or 'pw'
    order: int

    @property
    def folder(self):
        return DATASETS / self.id

    @property
    def measure(self):
        """The dataset's headline column."""
        return {('original', 'mean'): 'ntl_mean', ('original', 'pw'): 'ntl_pw',
                ('reharmonized', 'mean'): 'ntl_mean_rh', ('reharmonized', 'pw'): 'ntl_pw_rh'}[(self.kind, self.weight)]

    @property
    def title(self):
        w = 'plain mean' if self.weight == 'mean' else 'population-weighted mean'
        k = 'original' if self.kind == 'original' else 'reharmonized'
        return f'{self.series.label}, {k}, {w}'

    @property
    def stem(self):
        return f"ntl4bolivia_{self.id.replace('-', '_')}"

    version: str = VERSION


def _make():
    out, i = {}, 0
    for kind in ('original', 'reharmonized'):
        for weight in ('mean', 'pw'):
            for s in ('dmsp-like', 'viirs-like'):
                i += 1
                d = Dataset(id=f'{s}-{kind}-{weight}', series=SERIES[s], kind=kind, weight=weight, order=i)
                out[d.id] = d
    return out


DS = _make()
