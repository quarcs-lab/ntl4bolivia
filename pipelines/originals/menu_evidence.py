"""The evidence of the dashboard's menu (DECISIONS D22, D35, D47), read from the published original panels.

The frozen rule (registry.MENU_RULE): a statistic is admitted if, in MENU_RULE['year'], fewer than half of the 343
units share one value, in every series that has it (the monthly datasets: the 343 units x 12 months of the year,
pooled). The menu is curated among the admitted statistics (registry: each Stat's `menu`); an admitted statistic
left out has its reason in registry.MENU_DESIGN, and one that restates a menu statistic (registry.MENU_RESTATES) must
have a Spearman rank correlation with it across the units of at least registry.RESTATES_MIN in absolute value, in
every series that has both. The script fails if any of this does not hold.

Output:
    pipelines/originals/results/stats_menu.json           the annual rule, the menu, the reasons, the correlations
    pipelines/originals/results/stats_menu_monthly.json   the same rule on the monthly original dataset

Usage:  uv run python originals/menu_evidence.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]
from registry import (DS, MDS, MENU_DESIGN, MENU_RESTATES, MENU_RULE, RESTATES_MIN, SERIES, STATS)  # noqa: E402

# the correlations the documents quote (DECISIONS D47, DATA_GUIDE §7.1): the land Gini against the plain mean, and
# the people's Ginis against the share of people in lit pixels
QUOTED = [('ntl_gini', 'ntl_mean'), ('ntl_cv', 'ntl_gini'), ('ntl_pw_gini', 'pop_share_lit'),
          ('ntl_pw_gini_lit', 'pop_share_lit'), ('ntl_lpp_gini', 'ntl_pw_gini'), ('ntl_nldi', 'ntl_pw_gini'),
          ('primacy_light', 'ntl_pw_gini')]


def one_value_share(v: pd.Series) -> float:
    """The share of the values that equal the most frequent one (a missing value counts as one value)."""
    return float(v.fillna(-np.inf).value_counts().iloc[0] / len(v))


def rho(a: pd.Series, b: pd.Series) -> float:
    return float(a.corr(b, method='spearman'))


def annual():
    y, cap = MENU_RULE['year'], MENU_RULE['max_share_one_value']
    P = {s: pd.read_csv(DS[f'{s}-original'].folder / 'data' / 'panel.csv', dtype={'geo_id': str}, low_memory=False)
         for s in SERIES}
    Y = {s: p[p.year == y] for s, p in P.items()}
    ev, bad = {}, []
    for st in STATS.values():
        if st.kind == 'size' or st.years[1] < y:
            continue
        shares = {s: one_value_share(Y[s][st.id]) for s in st.series}
        passes = all(x < cap for x in shares.values())
        ev[st.id] = {'max_share_one_value': shares, 'passes': passes, 'menu': st.menu,
                     'left_out_by_design': MENU_DESIGN.get(st.id)}
        if st.menu and not passes:
            bad.append(f'{st.id}: in the menu but near-constant {shares}')
        if st.menu and st.id in MENU_DESIGN:
            bad.append(f'{st.id}: in the menu and in MENU_DESIGN')
        if not st.menu and passes and st.id not in MENU_DESIGN:
            bad.append(f'{st.id}: passes the menu rule, is not in the menu and has no reason in MENU_DESIGN {shares}')
    restates = {}
    for k, m in MENU_RESTATES.items():
        if not STATS[m].menu or STATS[k].menu:
            bad.append(f'MENU_RESTATES {k} -> {m}: {m} must be in the menu and {k} out of it')
        r = {s: rho(Y[s][k], Y[s][m]) for s in SERIES if s in STATS[k].series and s in STATS[m].series}
        restates[k] = {'menu_statistic': m, 'rank_correlation': r}
        if not r or min(abs(x) for x in r.values()) < RESTATES_MIN:
            bad.append(f'{k}: said to restate {m}, but the rank correlation is {r} (at least {RESTATES_MIN} needed)')
    quoted = {f'{a}~{b}': {s: rho(Y[s][a], Y[s][b]) for s in SERIES} for a, b in QUOTED}
    land = {s: {'ntl_gini_median': float(Y[s].ntl_gini.median()), 'ntl_gini_p10': float(Y[s].ntl_gini.quantile(0.1)),
                'ntl_gini_p90': float(Y[s].ntl_gini.quantile(0.9))} for s in SERIES}
    out = {'rule': MENU_RULE, 'menu': [k for k, st in STATS.items() if st.menu], 'restates_min': RESTATES_MIN,
           'by_statistic': ev, 'restates': restates, 'correlations': quoted, 'land_gini': land, 'disagreements': bad}
    return out, bad


def monthly():
    """The rule on the monthly original dataset, pooled over the units and the 12 months of the year; the monthly
    menu is the annual menu less the statistics the monthly datasets do not carry (D35, D47)."""
    y, cap = MENU_RULE['year'], MENU_RULE['max_share_one_value']
    D = MDS['viirs-like-monthly-original']
    cols = [st.id for st in D.stats() if st.kind != 'size' and st.years[1] >= y]
    panel = pd.read_csv(D.folder / 'data' / 'panel.csv', usecols=['year', *cols], low_memory=False)
    v = panel[panel.year == y]
    ev, bad = {}, []
    for st in D.stats():
        if st.kind == 'size' or st.years[1] < y:
            continue
        share = one_value_share(v[st.id])
        ev[st.id] = {'max_share_one_value': share, 'passes': share < cap, 'menu_annual': st.menu,
                     'menu': share < cap and st.menu, 'left_out_by_design': MENU_DESIGN.get(st.id)}
        if st.menu and share >= cap:
            bad.append(f'monthly {st.id}: in the menu but near-constant ({share:.3f})')
    menu = [k for k, x in ev.items() if x['menu']]
    expect = [k for k, st in STATS.items() if st.menu and 'monthly' in st.freqs]
    if menu != expect:
        bad.append(f'the monthly menu {menu} is not the annual menu less the annual-only statistics {expect}')
    differs = [k for k, x in ev.items() if x['passes'] != x['menu_annual'] and not x['left_out_by_design']]
    return ({'rule': {**MENU_RULE, 'pooled': 'the 343 units x the 12 months of the year'}, 'by_statistic': ev,
             'menu': menu, 'annual_only': [k for k, st in STATS.items() if st.menu and 'monthly' not in st.freqs],
             'differs_from_annual': differs}, bad)


def main():
    R = HERE / 'results'
    a, bad_a = annual()
    m, bad_m = monthly()
    (R / 'stats_menu.json').write_text(json.dumps(a, indent=1))
    (R / 'stats_menu_monthly.json').write_text(json.dumps(m, indent=1))
    print(f"menu ({len(a['menu'])}): {', '.join(a['menu'])}")
    print(f"monthly menu ({len(m['menu'])}): {', '.join(m['menu'])}")
    print(f"restating statistics checked: {len(a['restates'])} (|rho| >= {RESTATES_MIN} in every series)")
    for b in bad_a + bad_m:
        print('FAIL', b)
    sys.exit(1 if bad_a or bad_m else 0)


if __name__ == '__main__':
    main()
