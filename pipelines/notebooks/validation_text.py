"""The markdown of validation.ipynb, rendered from the numbers the executed notebook wrote to
datasets/<id>/validation/notebook_summary.json ('validation'). No number is typed here: each one is read
from that summary, so the text follows the data of whichever dataset is built.
"""
import math

from nbbuild import ci, ival, link, num, pct, pval, rng
from registry import STATS

NAME = {'ntl_mean': 'the plain mean', 'ntl_pw': 'the PW mean'}

STEP_YEAR = 2017


def _desc(d, stat):
    s = d.series
    w = STATS[stat].family
    M = d.col(stat)
    base = {'mean': "the plain mean of light over the unit's land pixels (pixels whose centre lies in the unit; "
                    "water and salt flats are masked)",
            'pw': 'the population-weighted mean of light: each light pixel weighted by its WorldPop 2024 population, '
                  'the same weight in every year'}[w]
    if d.kind == 'reharmonized':
        base += (f', **reharmonized**: era-1 values are rescaled by a per-unit link (the '
                 f'{"mean" if w == "mean" else "PW"} link, `link_ln_{w}`) so that they continue era 2, with a 95 % '
                 f'interval in `{M}_lo` and `{M}_hi` (the same statistic as `{stat}` of `{s.key}-original` before '
                 f'the link)')
    return base


def _sig(rows, alpha=0.05, col='p_holm'):
    return [r for r in rows if r[col] is not None and r[col] < alpha]


def _r_ci(r, nd=2):
    return f"{num(r['partial_r'], nd)} {ci(r['ci_lo'], r['ci_hi'], nd)}"


def _fifth_name(f):
    return f.replace('Q', 'fifth ') if f != 'all' else 'all units'


def _by_era(b3, key):
    return ' and '.join(f"{pct(r[key])} in {k}" for k, r in b3.items())


def _factor(width_log):
    x = math.exp(width_log)
    return f'{x:,.0f}' if x >= 100 else num(x, 1)


def _spct(x):
    return num(100 * x, 0, signed=True) + ' %'


def render(d, stat, J):
    S = J['statistics'][stat]['validation']
    D0 = S['data']
    s = d.series
    M = d.col(stat)
    w = STATS[stat].family
    T = {}
    e1, e2 = D0['era1'], D0['era2']
    partial = D0['partial']
    n_uy = D0['n_units'] * (D0['last_year'] - D0['first_year'] + 1)
    B = S['params']['bootstrap_draws']

    # ------------------------------------------------------------------------------------- title
    part = ''
    if partial:
        part = (f'; {" and ".join(map(str, partial))} are partial (April–December) years, so a census in one of them '
                f'is matched with the next year\'s light')
    rh = ''
    if d.kind == 'reharmonized':
        rh = ('\n\n**Reharmonized.** The link is estimated once per unit at the anchor and applied to every era-1 year; '
              'era-2 values are the source\'s (with the corrections described in `pipelines/reharmonize/`). '
              'Section C describes the links and their intervals.')
    T['title'] = f"""# {d.title}: {NAME[stat]} (`{M}`), levels and growth against independent benchmarks

**Dataset** `{d.id}` (version {d.version}). This notebook is about its statistic `{M}`, {_desc(d, stat)}. It is one
of the dataset's two evaluated statistics; the other has its own notebook, and every statistic of the dataset is
described in `statistics.ipynb`. The unit is {D0['unit']};
the panel covers {D0['n_units']} municipalities and indigenous territories (TIOCs), {D0['first_year']}–{D0['last_year']}.
The light comes from {D0['source']} ({D0['label']} series).

**Two eras, one seam.**
- Era 1, {e1[0]}–{e1[1]}: {D0['era_names'][0]}.
- Era 2, {e2[0]}–{e2[1]}: {D0['era_names'][1]}.
- The seam is compared {D0['seam'][0]}→{D0['seam'][1]}{part}.
- The VIIRS inputs of both series step in January {STEP_YEAR}.{rh}

**What this notebook is.** It describes how `{M}` relates to benchmarks that do not use night lights: census
population, household electrification and a household asset index (INE), SDSN Bolivia's Sustainable Development
Index (IDS), and department GDP (INE). It is a descriptive companion to the common evaluation of eight series, the
plain mean and the PW mean of the four datasets: {link('evaluation/CRITERIA.md', 'the criteria')},
{link(f'evaluation/results/{d.id}/{stat}.json', "this statistic's results")}
and {link('evaluation/RECOMMENDATION.md', 'the recommendation')}. It is not a second evaluation and makes no
recommendation. Where a statistic here resembles a criterion there, the evaluation's version is the one that decides.

**Sections.**
- **0.** The measure, its eras and its zeros.
- **A. Levels:** census size (A1); electrification, assets and the IDS net of size (A2); spatial dependence (A3).
- **B. Growth:** census changes by window (B1); era 2 on fitted trends (B1b); department GDP (B2); unit trends (B3);
  the seam and the {STEP_YEAR} step by fifth (B4).
{'- **C. The link and its interval.**' + chr(10) if d.kind == 'reharmonized' else ''}- **D. The population behind the measure.**
- **Summary.**

**How it was made.** `pipelines/notebooks/build_validation.py` builds and executes this notebook; the statistics
are in `pipelines/notebooks/nbstats.py`. The text is rendered from the numbers this run wrote to
`../validation/notebook_summary.json`, so it follows the data and is not typed in by hand. Random draws are seeded
(seed {S['params']['seed']}): a re-run reproduces every number."""

    # ------------------------------------------------------------------------------------- reading
    T['reading'] = f"""**Reading the tables.**
- **Regressions** are OLS across units. `se_prov` and `p_prov` cluster on INE's {D0['n_prov']} provinces, the main
  inference. `se_conley50/100/200` are Conley spatial-HAC standard errors (Bartlett kernel, 50, 100 and 200 km
  between unit centroids), shown as a check. `spearman` is the rank correlation.
- **`partial_r`** is the Pearson correlation of two variables after each has been regressed on the listed
  controls (and a constant).
  - `ci_lo`, `ci_hi`: a 95 % interval for r itself, from a bootstrap that resamples the provinces with
    replacement ({B} draws) and recomputes r each time. The earlier packages gave the interval of the slope of one
    standardised residual on the other, which is wider and is not an interval for r (AUDIT_2026-12, F34).
  - `p`: from the regression of one standardised residual on the other, with province-clustered errors. It tests
    whether there is any partial association. `p_holm` adjusts it within the family named in the table (Holm).
  - `partial_rank_r` is the same correlation on ranks; `n` counts the units with every variable, and `clusters`
    the provinces among them.
- **Logs are pure logs.** A unit-year at zero has no log and drops out, so `n` varies between tables.
- **A significant correlation is not a validation of the measure.** It says that units ranked by the measure are
  ranked similarly by the benchmark. Each benchmark has its own error, and the samples differ between datasets
  where zeros drop out, so these numbers do not rank the eight evaluated series."""

    # ------------------------------------------------------------------------------------- 0
    zf = D0['zero_share_by_fifth']
    lit = D0['units_lit']
    y0, y1 = str(D0['first_year']), str(D0['last_year'])
    always = f", and {D0['units_always_zero']} in every year" if D0['units_always_zero'] else ''
    darkest = (f"Zeros concentrate in the darkest units: in era 1, {pct(zf['era 1']['1'])} of fifth 1's unit-years "
               f"are zero, against {pct(zf['era 1']['5'])} of fifth 5's; in era 2, {pct(zf['era 2']['1'])} and "
               f"{pct(zf['era 2']['5'])}.")
    rhd = ''
    if 'rh_dark_unit_years' in D0:
        rhd = (f"\n\n{ival(D0['rh_dark_unit_years'])} era-1 unit-years are flagged `flag_rh_dark_{w}`: the source is zero "
               f"there, and zero times the link stays zero.")
    T['data'] = f"""## 0. The measure, its eras and its zeros

`{M}` is zero in {pct(D0['zero_share'], 1)} of the {ival(n_uy)} unit-years: {pct(D0['zero_share_era1'], 1)} in era 1
and {pct(D0['zero_share_era2'], 1)} in era 2. {D0['units_ever_zero']} units are zero in at least one year{always}.
The number of units with light goes from {lit[y0]} in {y0} to {lit[y1]} in {y1}. {darkest}{rhd}

A zero has no logarithm. Every log below drops it, so samples shrink where the measure is dark, and every table
says how many units remain. The fifths are the common fifths of `datasets/_shared/units.csv` (fifth 1 is the
darkest; they are defined in {link('evaluation/CRITERIA.md', 'evaluation/CRITERIA.md')} §1), the same in all four
datasets."""

    # ------------------------------------------------------------------------------------- A1
    a1 = S['A1']['rows']
    main = [r for r in a1 if not r['sensitivity']]
    pop = [r for r in main if r['regressor'] == 'ln census population']
    den = [r for r in main if r['regressor'] == 'ln population density']
    sens = [r for r in a1 if r['sensitivity'] and r['regressor'] == 'ln census population']
    match = ('The census years take their own light year' if not partial else
             f'A census in a partial year ({", ".join(map(str, partial))}) takes the next year\'s light; its own year\'s '
             f'light is a sensitivity row')
    natural = {'mean': 'The plain mean is light per unit of land, so density is its natural size variable.',
               'pw': 'The PW mean is the brightness where people live, not a total, so it need not scale one for one '
                     'with either.'}[w]
    T['A'] = f"""## A. Levels

**A1. Size.** ln `{M}` is regressed on ln census population, and separately on ln population density (census
population per km² of the unit's geodesic area), across units, one census at a time. {match}. This asks whether
the measure ranks units by where people are. {natural}"""
    better = sum(dn['R2'] > p_['R2'] for p_, dn in zip(pop, den))
    if better == len(pop):
        cmp_ = 'Density explains more of the cross-section than population in every census year.'
    elif better == 0:
        cmp_ = 'Population explains more of the cross-section than density in every census year.'
    else:
        cmp_ = f'Density explains more of the cross-section than population in {better} of the {len(pop)} census years.'
    above = all(r['b'] > 1 for r in pop)
    el = (' The elasticity on population is above one in every year: the measure rises more than proportionally with '
          'size.' if above else
          ' The elasticity on population is below one in some years: the measure rises less than proportionally with '
          'size there.' if any(r['b'] < 1 for r in pop) else '')
    sens_t = ''
    if sens:
        pm = {p_['census']: p_ for p_ in pop}
        sens_t = ('\n- With the partial year\'s own light, the elasticity on population is ' +
                  '; '.join(f"{num(r['b'])} for census {r['census']} (against {num(pm[r['census']]['b'])} with "
                            f"{pm[r['census']]['light year']}'s light)" for r in sens) + '.')
    ratio = (f"The Conley standard errors are {num(S['A1']['conley_ratio_min'])} to {num(S['A1']['conley_ratio_max'])} "
             f"times the province-clustered ones")
    ratio += (', so the inference does not hinge on the error model.' if S['A1']['conley_ratio_max'] < 1.5
              else '; where they are larger, the Conley errors are the more cautious reading.')
    T['A1'] = f"""- **On ln census population:** elasticity {rng([r['b'] for r in pop])}, R² {rng([r['R2'] for r in pop])},
  on {rng([r['n'] for r in pop], 0)} units with light (census years {', '.join(str(r['census']) for r in pop)}).{el}
- **On ln population density:** elasticity {rng([r['b'] for r in den])}, R² {rng([r['R2'] for r in den])}. {cmp_}
- {ratio}{sens_t}

*What this shows and does not.* The measure ranks units roughly as their size does, which any night-light measure
should. It is not evidence that the measure tracks living standards beyond size: that is A2's question."""

    # ------------------------------------------------------------------------------------- A2
    a2 = S['A2']['rows']
    cen = [r for r in a2 if r['family'] == 'census']
    el_ = [r for r in cen if r['benchmark'] == 'electrification']
    as_ = [r for r in cen if r['benchmark'] == 'asset index']
    ids = [r for r in a2 if r['family'] == 'IDS']
    ns_ = [r for r in cen if r['p_holm'] >= 0.05]
    ns_t = ''
    if ns_:
        ns_t = ('\n- Not significant after Holm: ' + '; '.join(
            f"{r['benchmark']} {r['year']} (r {_r_ci(r)}, {r['n']} units, Holm p {pval(r['p_holm'])})" for r in ns_) + '.')
    halfw = sorted((r['ci_hi'] - r['ci_lo']) / 2 for r in cen)
    med_hw = halfw[len(halfw) // 2]
    rk = [r['partial_rank_r'] for r in a2]
    T['A2'] = f"""**A2. Development net of size.** The partial correlation of ln `{M}` with each benchmark, after both have
been regressed on ln census population and ln area. The census family is electrification ({', '.join(str(r['year']) for r in el_)})
and the asset index ({', '.join(str(r['year']) for r in as_)}), with Holm across its {len(cen)} tests. The IDS has
satellite-based inputs among its components, so it is kept in a family of its own.
- **Electrification:** r {rng([r['partial_r'] for r in el_])} ({len(_sig(el_))} of {len(el_)} with Holm p < 0.05).
- **Asset index:** r {rng([r['partial_r'] for r in as_])} ({len(_sig(as_))} of {len(as_)} with Holm p < 0.05).
- **IDS:** {'; '.join(f"{_r_ci(r)} with the {r['year']} slot (light {r['light year']})" for r in ids)}.{ns_t}
- The bootstrap intervals have a median half-width of {num(med_hw)}. The rank versions range from {rng(rk)}.

*What this shows and does not.* Among units of the same population and area, those where `{M}` is higher are more
electrified, own more assets and score higher on the IDS. A correlation of this size leaves most of each
benchmark's variance unexplained, so the measure cannot stand in for these benchmarks unit by unit."""

    # ------------------------------------------------------------------------------------- A3
    a3 = S['A3']['rows']
    lv = [r for r in a3 if r['variable'] == 'ln measure']
    rs = [r for r in a3 if r['variable'] == 'A1 residual']
    nonsig = [r for r in a3 if r['p_sim'] > 0.05]
    lit_n = {str(r['census']): lit[str(r['light_year'])] for r in lv}
    drop = [f"{r['light_year']}: {r['n']} of {lit_n[str(r['census'])]}" for r in lv if r['n'] < lit_n[str(r['census'])]]
    drop_t = (' Units with light but no neighbour with light leave the sample (' + '; '.join(drop) + ').') if drop else ''
    sig_t = ('positive and significant in every census year' if not nonsig and all(r['I'] > 0 for r in a3) else
             'positive in most census years; not significant at 5 % in ' +
             '; '.join(f"{r['variable']} {r['light_year']} (I {num(r['I'])}, p {pval(r['p_sim'])})" for r in nonsig))
    T['A3'] = f"""**A3. Spatial dependence.** Global Moran's I with row-standardised queen contiguity (the island
{', '.join(D0['islands'])} attached to its nearest neighbour), 999 permutations; `p_sim` is one-sided (positive
dependence) and cannot fall below 0.001.{drop_t}
- The level ln `{M}`: I {rng([r['I'] for r in lv])}.
- A1's residual (on ln census population): I {rng([r['I'] for r in rs])}.
- Dependence is {sig_t}.

So neighbouring units resemble each other even after size is accounted for. Errors are not independent across
units, which is why every regression here clusters on provinces and reports Conley errors beside them."""

    # ------------------------------------------------------------------------------------- B
    W = S['B1']['windows']
    wl = '\n'.join(f"- census {w['c0']}→{w['c1']}, light {w['a']}→{w['b']}: {w['kind']}" for w in W)
    cross = any(w['kind'] == 'crosses the seam' for w in W)
    f61 = (' For a population-weighted mean in particular, the earlier VIIRS-like package controlled for initial light '
           'per person instead of the PW mean\'s own level (AUDIT_2026-12, F61).' if w == 'pw' else '')
    T['B'] = f"""## B. Growth

**B1. Changes against census changes.** For each intercensal window, the light change is ln `{M}` in the matched
end year minus ln `{M}` in the matched start year, on the units with light at both ends. The benchmark change is the
census change in electrification, the asset index (from 2001) and ln population, and the change in the IDS between
its two Atlas slots. The windows:
{wl}

**Controls:** the benchmark's initial level, the measure's own initial level ln `{M}`(start), ln census population at
the start and ln area. A log change is mechanically related to its starting level (regression to the mean, and
floors near zero), so the measure's own level belongs among the controls.{f61} The same tests without it are printed
as a sensitivity. Holm adjusts within each window, specification and family (census benchmarks; IDS).{(' A window whose light years fall in different eras crosses the seam. It is shown for reference only: criterion C3 of the evaluation is the test of growth across the seam.') if cross else ''}"""

    b1 = S['B1']['rows']
    own = [r for r in b1 if r['spec'] == 'own initial level']
    wo = [r for r in b1 if r['spec'] == 'without it']
    lines = ['| census | light | window | benchmark change | partial r [95 % CI] | Holm p | units |', '|---|---|---|---|---|---|---|']
    for r in own:
        lines.append(f"| {r['census'].replace('->', '→')} | {r['light'].replace('->', '→')} | {r['kind']} | "
                     f"{r['benchmark'].replace('change in ', '')} | {_r_ci(r)} | {pval(r['p_holm'])} | {r['n']} |")
    within = [r for r in own if r['kind'].startswith('within')]
    acr = [r for r in own if r['kind'] == 'crosses the seam']
    sw = _sig(within)
    sw_t = (': ' + '; '.join(f"{r['benchmark'].replace('change in ', '')} over {r['light'].replace('->', '→')}, r = {num(r['partial_r'])}" for r in sw)
            if sw else '')
    sa = _sig(acr)
    acr_t = ''
    if acr:
        acr_t = (f"\n- **Across the seam** (reference only): {len(sa)} of {len(acr)} tests {'has' if len(sa) == 1 else 'have'} Holm p < 0.05, r "
                 f"{rng([r['partial_r'] for r in acr])}.")
    key = lambda r: (r['light'], r['benchmark'])
    wmap = {key(r): r for r in wo}
    flips_lost = [r for r in own if r['p_holm'] < 0.05 and wmap[key(r)]['p_holm'] >= 0.05]
    flips_won = [r for r in own if r['p_holm'] >= 0.05 and wmap[key(r)]['p_holm'] < 0.05]
    dr = sorted(abs(r['partial_r'] - wmap[key(r)]['partial_r']) for r in own)
    maxr = max(abs(r['partial_r']) for r in within) if within else None
    T['B1'] = '\n'.join(lines) + f"""

- **Within an era:** {len(sw)} of {len(within)} tests {'has' if len(sw) == 1 else 'have'} Holm p < 0.05{sw_t}. The correlations range from
  {rng([r['partial_r'] for r in within], signed=True)}.{acr_t}
- **Without the measure's own initial level** the correlations move by a median {num(dr[len(dr) // 2])} (at most
  {num(dr[-1])}). {len(flips_lost)} {'test loses' if len(flips_lost) == 1 else 'tests lose'} Holm significance and {len(flips_won)} {'gains' if len(flips_won) == 1 else 'gain'} it, so the
  specification matters for which tests pass.

*What this shows and does not.* Where a correlation is positive and significant, units whose light grew more also
gained more of that benchmark, net of where they started. The correlations are small: growth in `{M}` carries a
weak signal about census changes, and a test that fails here may lack power rather than show that the signal is
absent."""

    # ------------------------------------------------------------------------------------- B1b
    bb = S['B1b']
    rows_b = bb['rows']
    era2_end = [r for r in own if r['kind'] == 'within era 2']
    both = [r['benchmark'] for r in rows_b if r['p_holm'] < 0.05 and any(e['benchmark'] == r['benchmark'] and e['p_holm'] < 0.05 for e in era2_end)]
    only_t = [r['benchmark'] for r in rows_b if r['p_holm'] < 0.05 and r['benchmark'] not in both]
    only_e = [e['benchmark'] for e in era2_end if e['p_holm'] < 0.05 and e['benchmark'] not in both]
    agree = ('The endpoint and the trend versions agree on which benchmarks clear Holm.' if not only_t and not only_e else
             'Which benchmarks clear Holm depends on how the change is measured'
             + (f": only on trends, {', '.join(b.replace('change in ', '') for b in only_t)}" if only_t else '')
             + (f"{';' if only_t else ':'} only on endpoints, {', '.join(b.replace('change in ', '') for b in only_e)}" if only_e else '') + '.')
    T['B1b'] = f"""**B1b. Era 2 on fitted trends.** An endpoint difference is sensitive to the two years it uses, and the era-2
window spans the January {STEP_YEAR} step. Here each unit's change is its OLS trend of ln `{M}` over
{bb['window'][0]}–{bb['window'][1]}, fitted with a step from {STEP_YEAR}, times the window's length; {bb['units']} units
have light in every year. The census changes are those of 2012→2024, with B1's controls.
- """ + '\n- '.join(f"{r['benchmark'].replace('change in ', 'change in ')}: {_r_ci(r)}, Holm p {pval(r['p_holm'])}" for r in rows_b) + f"""
- {agree}"""

    # ------------------------------------------------------------------------------------- B2
    b2 = S['B2']['rows']
    lines = ['| era | years | outcome | elasticity (SE) | wild bootstrap p | t(8) p |', '|---|---|---|---|---|---|']
    for r in b2:
        lines.append(f"| {r['era']} | {r['years']} | {r['outcome']} | {num(r['elasticity'])} ({num(r['se_cr1'])}) | "
                     f"{pval(r['p_wild'])} | {pval(r['p_t'])} |")
    sig2 = [r for r in b2 if r['p_wild'] < 0.05]
    sig_t = ('; '.join(f"{r['outcome']} in {r['era']} ({num(r['elasticity'])})" for r in sig2) if sig2 else 'none')
    wgt = 'land pixels (`n_px`)' if w == 'mean' else 'WorldPop 2024 population (`pop_wp_2024`)'
    T['B2'] = f"""**B2. Department GDP.** ln GDP (and ln non-extractive GDP) of the {b2[0]['clusters']} departments on ln
department `{M}` (the unit values weighted by {wgt}), with department and year fixed effects, within each era's
full years. With {b2[0]['clusters']} clusters the usual clustered errors over-reject, so p comes from a wild-cluster
restricted bootstrap with Webb weights ({b2[0]['draws']} draws).

""" + '\n'.join(lines) + f"""

- {(f"{len(sig2)} of {len(b2)} elasticities {'has' if len(sig2) == 1 else 'have'} a bootstrap p below 0.05: {sig_t}." if sig2 else f"None of the {len(b2)} elasticities has a bootstrap p below 0.05.")}
- The elasticities range from {rng([r['elasticity'] for r in b2])}.

*What this shows and does not.* With {b2[0]['clusters']} departments there is little power: an elasticity of the usual size can
fail the test, and a pass says little about unit-level growth. These are department aggregates, not a test of the
units."""

    # ------------------------------------------------------------------------------------- B3
    b3 = S['B3']['rows']
    lines = ['| | years (T) | units | pooled AR(1): estimated → bias-corrected | positive slope | significant: PW uncorrected / PW bias-corrected / fixed-b | trend / residual s.d., median [IQR] |',
             '|---|---|---|---|---|---|---|']
    for k, r in b3.items():
        lines.append(f"| {k} | {r['window']} ({r['T']}) | {r['units']} | {num(r['rho_hat'])} → {num(r['rho_bc'])}"
                     f"{' (capped)' if r['rho_bc_capped'] else ''} | {pct(r['share_positive'])} | "
                     f"{pct(r['share_sig_pw_naive'])} / {pct(r['share_sig_pw_bc'])} / {pct(r['share_sig_fixedb'])} | "
                     f"{num(r['median_trend_to_sd'])} [{num(r['q25_trend_to_sd'])}, {num(r['q75_trend_to_sd'])}] |")
    bias = []
    for k, r in b3.items():
        at = r['expected_rho_hat_at']
        t_ = (f"in {k} (T = {r['T']}{', with the step' if r['step_dummy'] else ''}) the expected pooled estimate is "
              f"{num(at['0.0'])} when the true ρ is 0, {num(at['0.8'])} when it is 0.8 and {num(at['0.99'])} when it is 0.99")
        if r['rho_bc_capped']:
            t_ += (f"; the estimate {num(r['rho_hat'])} lies above even the last of these, so the corrected ρ is set to "
                   f"the end of the grid, 0.99, and the correction is imprecise")
        bias.append(t_)
    pos = [r['share_positive'] for r in b3.values()]
    T['B3'] = f"""**B3. Unit trends.** Each unit's OLS trend of ln `{M}` within an era, over the era's full years (era 2 with
a step from {STEP_YEAR}), on the units with light in every year. Three tests of the slope at 5 %:
- **PW uncorrected:** Prais–Winsten with one AR(1) coefficient pooled over units from the detrended residuals, the
  earlier packages' test. In short series that estimate is biased towards zero, so the test over-rejects
  (AUDIT_2026-12, F10).
- **PW bias-corrected:** the same, with the ρ whose expected pooled estimate, simulated for this design, equals the
  one observed.
- **Fixed-b:** OLS with a Bartlett HAC standard error of bandwidth T and a critical value simulated for the design
  ({' and '.join(f"{num(r['crit_fixedb'])} in {k}" for k, r in b3.items())}, against {' and '.join(f"{num(r['crit_t'])}" for r in b3.values())} for t). It needs no estimate of ρ.

""" + '\n'.join(lines) + f"""

**The trends are positive in most units ({' and '.join(pct(p) for p in pos)}); their significance depends on the
serial-correlation model.** Uncorrected Prais–Winsten calls {_by_era(b3, 'share_sig_pw_naive')} of the slopes
significant; bias-corrected, {_by_era(b3, 'share_sig_pw_bc')}; fixed-b, {_by_era(b3, 'share_sig_fixedb')}. The bias is
large at these lengths: {'; '.join(bias)}.

*What this shows and does not.* A positive trend in most units reflects a common upward drift (and, in era 2, a
step that the dummy absorbs only on average). It does not say whether the units that grew more are those whose
conditions improved more; B1 asks that."""

    # ------------------------------------------------------------------------------------- B4
    b4 = S['B4']

    def ftab(rows):
        L = ['| | units | change | ordinary windows: median [min, max] | outside the range |', '|---|---|---|---|---|']
        for r in rows:
            ch = 'n/a' if r['change'] is None else num(r['change'], 2, True)
            L.append(f"| {_fifth_name(r['fifth'])} | {r['units']} | {ch} | {num(r['ordinary median'], 2, True)} "
                     f"[{num(r['ordinary min'], 2, True)}, {num(r['ordinary max'], 2, True)}] | "
                     f"{'yes' if r['outside ordinary range'] else 'no'} |")
        return '\n'.join(L)

    def fsum(rows):
        f5 = [r for r in rows if r['fifth'] != 'all' and r['change'] is not None and r['units'] >= 5]
        out = [r for r in f5 if r['outside ordinary range']]
        allr = [r for r in rows if r['fifth'] == 'all'][0]
        empty = [r['fifth'] for r in rows if r['fifth'] != 'all' and (r['units'] < 5)]
        t_ = (f"over all {allr['units']} units the median change is {num(allr['change'], 2, True)}; by fifth it runs from "
              f"{num(f5[0]['change'], 2, True)} ({_fifth_name(f5[0]['fifth'])}) to {num(f5[-1]['change'], 2, True)} "
              f"({_fifth_name(f5[-1]['fifth'])}), and {len(out)} of the {len(f5)} fifths shown {'lies' if len(out) == 1 else 'lie'} outside the range of the "
              f"ordinary windows")
        if empty:
            t_ += (f" ({', '.join(_fifth_name(e) for e in empty)} {'has' if len(empty) == 1 else 'have'} fewer than five units with "
                   f"light at both ends and {'is' if len(empty) == 1 else 'are'} left out of this comparison)")
        return t_

    T['B4'] = f"""**B4. The seam and the {STEP_YEAR} step, by fifth.** The median change of ln `{M}` across the seam
({D0['seam'][0]}→{D0['seam'][1]}) and into {STEP_YEAR}, by fifth, on units with light at both ends. Each is set beside
the medians of the *ordinary* windows of the same length: inside one era, with no partial year, not crossing
January {STEP_YEAR} ({b4['seam_windows']} windows for the seam; for the step, era 2's {b4['step_windows']} one-year
windows).

*The seam:*

{ftab(b4['seam'])}

*Into {STEP_YEAR}:*

{ftab(b4['step'])}

- **The seam:** {fsum(b4['seam'])}.
- **The step:** {fsum(b4['step'])}.

*What this shows and does not.* A fifth outside the ordinary range moved across the seam (or into {STEP_YEAR}) by
more than it moves in any ordinary window. It is a description: the evaluation's criterion C1 compares the seam with
the ordinary windows formally, and C2 reports whether that comparison has the power to see a seam."""

    # ------------------------------------------------------------------------------------- C
    if d.kind == 'reharmonized':
        C = S['C']
        T['C'] = f"""## C. The link and its interval

Each unit's era-1 values are the source's era-1 values times exp(`link_ln_{w}`), one link per unit.
- A link is **identified** when the unit has enough light at the anchor on both sides to estimate it. The estimate
  is then shrunk towards a prior (a regression on the unit's fifth group and department), with weight `link_weight_{w}`
  on the unit's own estimate.
- A unit without an identified link takes the prior.
- The 95 % interval multiplies an era-1 value by exp(∓1.96 `link_sd_{w}`). `link_sd_{w}` combines the link's posterior s.d.
  with a common error shared by the units of a fifth (`link_common_sd_{w}`). Era-2 values carry no interval.

The method is in `pipelines/reharmonize/` (`run_{s.key.split('-')[0]}.py` and `link.py`)."""
        bf = C['by_fifth']
        idt = {r['kind']: r for r in C['identified']}
        w_id, w_pr = idt.get('identified'), idt.get('prior only')
        pr_t = ''
        if w_pr:
            pr_t = (f" The {w_pr['units']} prior-only units have a median width of {num(w_pr['width_log_median'])} "
                    f"(hi / lo = {_factor(w_pr['width_log_median'])}), against {num(w_id['width_log_median'])} "
                    f"for the {w_id['units']} identified ones.")
        adj = ''
        if 'adj_2017' in C:
            a = C['adj_2017']
            adj = (f"\n- **The {STEP_YEAR} adjustment** (`adj_2017_{w}`, era 2 from {STEP_YEAR}): the median factor runs from "
                   f"{num(a[0]['median'])} (fifth 1) to {num(a[-1]['median'])} (fifth 5); it equals 1 (no adjustment) in "
                   f"{pct(a[0]['share_equal_1'])} of fifth 1's unit-years and sits at its floor of 0.5 in "
                   f"{pct(max(r['share_at_floor_0.5'] for r in a))} at most of any fifth's.")
        T['C_after'] = f"""- **Identified links:** {C['n_identified']} of {sum(r['units'] for r in bf)} units; by fifth (1 to 5):
  {', '.join(f"{r['identified']} of {r['units']}" for r in bf)}.
- **The link:** median `link_ln_{w}` {num(C['link_ln_median'], 2, True)} (a factor of {num(math.exp(C['link_ln_median']))});
  by fifth the medians run {', '.join(num(r['link_ln median'], 2, True) for r in bf)}.
- **The interval:** the median era-1 width ln(hi / lo) is {num(C['width_log_median'])} (hi / lo =
  {_factor(C['width_log_median'])}); by fifth, from {num(bf[0]['interval width (log) median'])} in fifth 1 to
  {num(bf[-1]['interval width (log) median'])} in fifth 5.{pr_t} Recomputed from `link_sd_{w}`, the widths match the
  published bounds to {C['width_check_max_abs']:.0e}.{adj}

*What this shows and does not.* The interval carries the uncertainty of the link, one number per unit and the same
in every era-1 year; it does not carry the source's own year-to-year noise. Whether it covers the truth at the
stated rate is the evaluation's criterion C9 (interval coverage), and how well the link's emulation step does at
placebo seams is C8."""

    # ------------------------------------------------------------------------------------- D
    Dd = S['D']
    lead = ('The PW mean weights each light pixel by its WorldPop 2024 population, the same weight in every year. It '
            'cannot see migration, and WorldPop\'s unit totals are modelled, not counted.' if w == 'pw' else
            'The plain mean uses no population at all. The comparison below is the weight of the PW mean, shown '
            'here so that the eight validation notebooks report the same facts.')
    T['D'] = f"""## D. The population behind the measure

{lead} **Wherever these notebooks divide light by people** (light per person, in the anomaly notebook), **the
population is the census population, interpolated between the censuses**
(`datasets/_shared/bolivia343_population_annual_census.csv`; `ntl_pc_census` in the series' original panel), never
WorldPop 2024 (AUDIT_2026-12, F60). The table compares WorldPop 2024's unit totals with the 2024 census."""
    T['D_after'] = f"""- WorldPop 2024 totals {ival(Dd['wp_total'])} people over the {D0['n_units']} units, against {ival(Dd['census_total'])}
  in the 2024 census.
- Unit by unit, the median ratio WorldPop / census is {num(Dd['median_ratio'])}, and 90 % of the units lie between
  {num(Dd['p05_ratio'])} and {num(Dd['p95_ratio'])}. The Spearman correlation is {num(Dd['spearman'])}.
- By department, WorldPop's total differs from the census by {_spct(Dd['dept_min'][1])} ({Dd['dept_min'][0]}) to
  {_spct(Dd['dept_max'][1])} ({Dd['dept_max'][0]}).

So WorldPop ranks units almost as the census does, but its unit totals are not census counts. A per-person figure
built on WorldPop must say so; it is never "per census person"."""

    # ------------------------------------------------------------------------------------- summary
    sig_lv = len(_sig(cen))
    trend_t = ' and '.join(pct(p) for p in pos)
    seam_all = [r for r in b4['seam'] if r['fifth'] == 'all'][0]
    step_all = [r for r in b4['step'] if r['fifth'] == 'all'][0]
    link_t = ''
    if d.kind == 'reharmonized':
        link_t = (f"\n- **The link:** {S['C']['n_identified']} of {D0['n_units']} units have an identified link; the median "
                  f"era-1 interval spans a factor of {_factor(S['C']['width_log_median'])} from low to high.")
    T['summary'] = f"""## Summary: what the numbers show, and what they do not

- **Zeros:** `{M}` is zero in {pct(D0['zero_share'], 1)} of unit-years, mostly in the darkest fifths and in era 1; every
  log drops them.
- **Levels:** across units, R² on ln census population is {rng([r['R2'] for r in pop])} and on ln density
  {rng([r['R2'] for r in den])}. Net of size, the partial correlation with electrification is
  {rng([r['partial_r'] for r in el_])}, with the asset index {rng([r['partial_r'] for r in as_])} and with the IDS
  {rng([r['partial_r'] for r in ids])}; {sig_lv} of the {len(cen)} census tests clear Holm.
- **Growth within an era:** {len(sw)} of {len(within)} tests against census changes clear Holm, with |r| at most
  {num(maxr)}.
- **Department GDP:** {len(sig2)} of {len(b2)} elasticities {'has' if len(sig2) == 1 else 'have'} a wild-bootstrap p below 0.05.
- **Unit trends:** positive in {trend_t} of the units lit every year (era 1 and era 2); their significance depends on
  the serial-correlation model (B3).
- **The seam and the step:** the median unit changes by {num(seam_all['change'], 2, True)} across the seam and by
  {num(step_all['change'], 2, True)} into {STEP_YEAR}; B4 shows how this differs by fifth.{link_t}
- **Population:** per-person light in these notebooks uses census population; WorldPop 2024 is the PW weight only.

**What these numbers do not show.** They are associations with benchmarks that carry their own error, on samples
that shrink where the statistic is zero. They describe this statistic; they do not rank it against the other seven
evaluated series. That
comparison, on identical criteria and samples, is the common evaluation's:
{link('evaluation/RECOMMENDATION.md', 'evaluation/RECOMMENDATION.md')}."""
    return T
