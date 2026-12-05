"""The markdown of anomalies.ipynb, rendered from the numbers the executed notebook wrote to
datasets/<id>/validation/notebook_summary.json ('anomalies'). No number is typed here.
"""
from nbbuild import ival, link, num, pct, pval
from registry import STATS
from validation_text import NAME, _desc

STEP = 2017


def _fifths(d):
    return ', '.join(pct(d[f'fifth {q}']) for q in range(1, 6))


def _tr(r, n):
    z = '' if r['robust z'] is None else f", robust z {num(r['robust z'], 1, True)}"
    return f"{num(r['median unit change'], 2, True)} ({int(r['units'])} units; rank {int(r['rank of |change|'])} of {n}{z})"


def render(d, stat, J):
    A = J['statistics'][stat]['anomalies']
    P = A['params']
    s = d.series
    M = d.col(stat)
    w = STATS[stat].family
    T = {}
    e1, e2, f1, f2 = P['era1'], P['era2'], P['full1'], P['full2']
    seam = P['seam']
    partial = P['partial']
    dmsp = bool(P['sensor_2009_years'])
    rh = d.kind == 'reharmonized'
    W = P['windows']
    FL = A['flags']

    # ------------------------------------------------------------------------------------- title
    part = (f" {' and '.join(map(str, partial))} {'is a partial year' if len(partial) == 1 else 'are partial (April–December) years'}"
            f" of the series." if partial else '')
    T['title'] = f"""# {d.title}: {NAME[stat]} (`{M}`), space-time dynamics and anomalies

**Dataset** `{d.id}` (version {d.version}). This notebook is about its statistic `{M}`, {_desc(d, stat)}. The other
evaluated statistic of the dataset has its own notebook. The unit is {P['unit']};
{P['n_units']} municipalities and indigenous territories (TIOCs), {P['first_year']}–{P['last_year']}, from {P['source']}.
- Era 1, {e1[0]}–{e1[1]}: {P['era_names'][0]}.
- Era 2, {e2[0]}–{e2[1]}: {P['era_names'][1]}.
- The seam is compared {seam[0]}→{seam[1]}.{part}
- The VIIRS inputs of both series step in January {STEP}.

**What this notebook is.** It describes how `{M}` moves in time and space and lists the unit-years where it moves
unusually, in `../validation/anomalies.csv` (its rows with `statistic` = `{stat}`). A flag says that the series moved in an unusual way. It does not say
why: a mine, a road, a power line or a new town can make one, and so can the seam, a change of sensor, a dark unit
whose few lit pixels come and go, or a boundary.

So flags are leads to inspect, not findings. Each flag carries:
- **context tags** naming what else might explain it;
- a **corroboration**: how many of four series of the same light flag the same unit within a year.

This is a descriptive companion to the common evaluation of eight series, the plain mean and the PW mean of the
four datasets ({link('evaluation/CRITERIA.md', 'criteria')}, {link('evaluation/RECOMMENDATION.md', 'recommendation')}). It makes no
recommendation.

**Sections.**
1. The four series.
2. Year-on-year changes.
3. Maps.
4. Spatial dependence (global Moran's I; local Moran with a false-discovery rate).
5. Dispersion and rank stability, within each era.
6. The detectors (spikes and dips; breaks; spatial outliers).
7. Corroboration, the file and the candidates.
8. Summary.

**How it was made.** `pipelines/notebooks/build_anomaly.py` builds and executes this notebook; the shared statistics
are in `pipelines/notebooks/nbstats.py`. The detectors and their thresholds are those of the earlier VIIRS-like and
DMSP-like packages. What changed after the 2026-12 audit:
- the local Moran outliers pass a false-discovery rate before they are flagged (AUDIT_2026-12, F33);
- dispersion trends are fitted within an era, with the seam's own change reported apart (F59);
- light per person uses the census population (F60).

The text is rendered from the numbers this run wrote to `../validation/notebook_summary.json`. Random draws are
seeded (seed {P['seed']}), so a re-run reproduces every number."""

    # ------------------------------------------------------------------------------------- 1
    lit = ('above 0.4 nW/cm²/sr' if s.key == 'viirs-like' else 'above 0 DN')
    rh_t = ''
    if rh:
        rh_t = (f"\n\n**The auxiliaries are the source's, not reharmonized.** They come from the original dataset's "
                f"panel (`datasets/{s.key}-original/data/panel.csv`), so across the seam they keep the source's seam. Inside an "
                f"era nothing differs: the link is one factor per unit, so a log change of `{M}` within era 1 equals "
                f"the source's. The detectors inside an era therefore see the same moves as in "
                f"`{s.key}-original` (`{stat}`). Only the whole-panel window, the seam and the maps differ.")
    T['series'] = f"""## 1. Four series of the same light

The detectors run on four series of the same light:
- **`{M}`**, the statistic of this notebook.
- **`ntl_pc_census`**, the series' total light over the unit's land pixels divided by the **census population**,
  interpolated geometrically between the censuses of 1992, 2001, 2012 and 2024 (1 July of each year). It is never
  divided by WorldPop 2024, whose unit totals are modelled, not counted (AUDIT_2026-12, F60).
- **`ntl_mean_lit`**, the mean light of the lit land pixels (lit: {lit}). It is blank where no land pixel is lit.
- **`share_lit`**, the share of land pixels that are lit.

A real change in activity tends to move total light, and with it the first two. A change in how the sensor or the
processing separates lit from unlit pixels can move the last two in opposite directions.

Only `{M}`'s flags are written to `anomalies.csv`. The other three only corroborate them.{rh_t}

**One transform for all four:** y = log(x + ε), with ε one tenth of the series' median positive value, so that "a 25 %
move" means the same everywhere. Far above ε this is a plain log. Near zero it keeps a dark unit's move from 0 to a
trace of light finite, but it also flattens real moves among values below ε. So the dispersion statistics below
are repeated in pure logs."""
    st = A['series']
    tb = st['table'][M]
    dc = st['dcorr']
    T['series_after'] = f"""- **`{M}`:** {pct(tb['zero or blank, era 1'])} of era-1 and {pct(tb['zero or blank, era 2'])} of era-2 unit-years
  are zero. {pct(tb['below eps, era 1'])} and {pct(tb['below eps, era 2'])} lie below ε ({num(st['eps'][M], 3)}), where
  the transform compresses them.
- **How the series move together:** within an era, the correlation of one-year changes of `{M}` with those of
  `ntl_pc_census` is {num(dc['ntl_pc_census'])}, with `ntl_mean_lit` {num(dc['ntl_mean_lit'])} and with `share_lit`
  {num(dc['share_lit'])}. The four series share one light, so their agreement is partly mechanical. A flag that all
  four carry is a large move of that light, not four independent confirmations."""

    # ------------------------------------------------------------------------------------- 2
    tr = A['transitions']
    n = tr['n']
    rows = tr['rows']
    seam_y = tr['seam_years']
    lines = []
    for m in rows:
        parts = [f"into {y}: {_tr(rows[m][str(y)], n)}" for y in tr['key_years']]
        lines.append(f"- `{m}`: " + '; '.join(parts) + '.')
    top = tr['top_own']
    top_t = '; '.join(f"into {r['year']} ({num(r['median unit change'], 2, True)})" for r in top)
    tagged = set(P['seam_years']) | set(P['step_years']) | set(P['sensor_2009_years']) | set(partial)
    untag = [r['year'] for r in top if r['year'] not in tagged]
    untag_t = ''
    if untag:
        untag_t = (f" {' and '.join(f'Into {untag[0]}' if i == 0 else f'into {y}' for i, y in enumerate(untag))} "
                   f"{'falls' if len(untag) == 1 else 'fall'} outside those years, so flags there are not tagged. A move "
                   f"shared by most units is a property of the series, not of any one unit, so such flags deserve the "
                   f"same suspicion.")
    sensor = (', and 2009 and 2010 are purple: the earlier DMSP-like package examined them as a possible dip and '
              'step of the DMSP composites' if dmsp else '')
    T['trans'] = f"""## 2. Year-on-year changes: the seam and the {STEP} step

For each year: the median change of log(x + ε) from the previous year, over the units above zero in both years. Where
most units are dark, a median over all units would be a dark unit's 0 → 0. Beside it, its robust z among all {n}
transitions (median and MAD across the transitions, so one or two large years do not hide each other) and its
rank by size. In the bars, the seam transitions ({', '.join(f'into {y}' for y in seam_y)}) are red and January {STEP}
is orange{sensor}. A z is blank where the transitions barely differ (their MAD is zero)."""
    T['trans_after'] = '\n'.join(lines) + f"""

The largest median moves of `{M}` are {top_t}. Flags in the seam years, in 2016–2018{', in 2008–2011' if dmsp else ''}{' and in a partial year' if partial else ''}
carry a context tag and are not counted as candidates.{untag_t}"""

    # ------------------------------------------------------------------------------------- 3
    T['maps'] = f"""## 3. Maps

The first figure maps log(`{M}` + ε) in {', '.join(map(str, A['maps']['years']))}, on one colour scale. The second maps
its change within era 1 ({f1[0]}→{f1[1]}), within era 2 ({f2[0]}→{f2[1]}) and across the seam ({seam[0]}→{seam[1]}).
The scale is symmetric, red brighter and blue dimmer. A change across the seam mixes real change with the
difference between the two eras' sources{' that the link removes on average for each unit' if rh else ''}."""

    # ------------------------------------------------------------------------------------- 4
    T['moran'] = """## 4. Spatial dependence

Global Moran's I of log(x + ε) in every year, for the four series (row-standardised queen contiguity, the island
attached to its nearest neighbour; 999 permutations; the p-value is one-sided, for positive dependence)."""
    mo = A['moran']
    T['moran_after'] = '\n'.join(
        f"- `{m}`: I from {num(r['I_min'])} ({r['year_min']}) to {num(r['I_max'])} ({r['year_max']}); p ≤ {pval(r['p_max'])} in every year."
        for m, r in mo.items()) + f"""

Every series is positively dependent in space in every year: neighbouring units resemble each other. For `{M}`, I
goes from {num(mo[M]['I_first'])} in {f1[0]} to {num(mo[M]['I_last'])} in {P['last_year']}."""

    li = A['lisa']['rows']
    lev = [k for k in li if k.startswith('level')][0]
    T['lisa'] = f"""**Local Moran (LISA).** For `{M}`'s level in {P['last_year']} and its change within each era, each unit is
labelled HH or LL (a bright or dim unit among similar neighbours: a cluster) or HL or LH (a unit unlike its
neighbours: a spatial outlier). A permutation p ({ival(P['lisa_permutations'])} conditional permutations) says
whether the label is more than noise. There are 343 tests, so the rule matters.
- **Folded:** esda's default p, the nearer tail of the permutation distribution, at 0.05 with no correction. This
  was the earlier notebooks' rule. It is a one-sided test folded onto the side the statistic falls on, so at 0.05 it
  rejects about as often as a two-sided test at 0.10.
- **Two-sided:** a two-sided permutation p at 0.05, uncorrected.
- **FDR:** two-sided p with a Benjamini–Hochberg false-discovery rate of 5 % across the 343 units.

Each rule is also applied to the same values shuffled across the map, where no spatial pattern is left
({P['chance_shuffles']} shuffles): that is the count each rule reports by chance. Only HL and LH units that pass the
FDR are flagged (AUDIT_2026-12, F33)."""
    rows_l = []
    for k, r in li.items():
        rows_l.append(f"| {k} | {int(r['HL+LH folded'])} ({num(r['chance HL+LH folded'], 1)}) | "
                      f"{int(r['HL+LH two-sided'])} ({num(r['chance HL+LH two-sided'], 1)}) | "
                      f"{int(r['HL+LH FDR'])} ({num(r['chance HL+LH FDR'], 1)}) | {int(r['HH+LL folded'])} | {int(r['HH+LL FDR'])} |")
    fdr_out = sum(int(r['HL+LH FDR']) for r in li.values())
    near = all(r['HL+LH folded'] <= r['chance HL+LH folded max'] for r in li.values())
    T['lisa_after'] = ("| | HL+LH, folded (by chance) | HL+LH, two-sided (by chance) | HL+LH, FDR (by chance) | HH+LL, folded | HH+LL, FDR |\n"
                       "|---|---|---|---|---|---|\n" + '\n'.join(rows_l) + f"""

- **Chance alone makes outliers.** By chance the folded rule labels about {num(li[lev]['chance HL+LH folded'], 0)} units HL or LH
  (5 % of 343 is 17). On the real values it labels {', '.join(str(int(r['HL+LH folded'])) for r in li.values())}.
  {'That is within the range of the shuffles, so the outliers it reports are no more numerous than chance would give.' if near else 'In at least one case that exceeds every shuffle.'}
- **After the FDR,** {fdr_out} {'unit is left as a spatial outlier' if fdr_out == 1 else 'units are left as spatial outliers'} over the three variables
  ({', '.join(str(int(r['HL+LH FDR'])) for r in li.values())}). {'None enters the file.' if fdr_out == 0 else 'Only these enter the file.'}
- **Clusters survive better:** HH and LL units number {', '.join(str(int(r['HH+LL folded'])) for r in li.values())} under the
  folded rule and {', '.join(str(int(r['HH+LL FDR'])) for r in li.values())} under the FDR.

The maps show the folded and the FDR labels side by side.""")

    # ------------------------------------------------------------------------------------- 5
    T['conv'] = f"""## 5. Dispersion and rank stability, within each era

**σ-convergence** asks whether units become more alike: the cross-unit s.d. of the log measure, year by year. A fall
across the seam says nothing about convergence: the two eras come from different sources, and the seam can widen
or narrow the spread by itself. So the trend of the s.d. is fitted inside one era at a time (the full years), and
its change over the panel is split into three pieces (AUDIT_2026-12, F59):
- the change within era 1;
- the change at the seam ({seam[0]}→{seam[1]});
- the change within era 2.

Both log(x + ε) and pure logs (units above zero) are shown.

**β-convergence** is the slope of yearly growth on the initial log level, within each era. Mean reversion of
measurement noise also makes it negative, so it describes the data; it is not evidence that poorer units caught
up. **Rank stability** is Kendall's τ between consecutive years, between each era's ends and across the seam."""
    sd = {(r['series'], r['transform']): r for r in A['conv']['sd']}
    ke1 = f"change within era 1 ({f1[0]}→{seam[0]})"
    ks = f"change at the seam ({seam[0]}→{seam[1]})"
    ke2 = f"change within era 2 ({seam[1]}→{f2[1]})"

    def sdline(tr_):
        r = sd[(M, tr_)]
        tot = r[ke1] + r[ks] + r[ke2]
        return (f"in {tr_}, the s.d. goes from {num(r[str(f1[0])])} ({f1[0]}) to {num(r[str(f2[1])])} ({f2[1]}), a change "
                f"of {num(tot, 2, True)}: {num(r[ke1], 2, True)} within era 1, {num(r[ks], 2, True)} at the seam and "
                f"{num(r[ke2], 2, True)} within era 2. Its slope is {num(r['slope /yr, era 1'], 3, True)} a year in era 1 "
                f"and {num(r['slope /yr, era 2'], 3, True)} in era 2")
    be = {(r['series'], r['window']): r for r in A['conv']['beta']}
    b1, b2 = be[(M, f'{f1[0]}-{f1[1]}')], be[(M, f'{f2[0]}-{f2[1]}')]
    ta = A['conv']['tau'][M]
    T['conv_after'] = f"""**For `{M}`:**
- {sdline('log(x + eps)').replace('log(x + eps)', 'log(x + ε)')}.
- {sdline('pure log')}.
- **β, pure logs:** {num(b1['beta, pure log'], 3, True)} in era 1 ({int(b1['units, pure log'])} units) and
  {num(b2['beta, pure log'], 3, True)} in era 2 ({int(b2['units, pure log'])} units). In log(x + ε):
  {num(b1['beta, log(x + eps)'], 3, True)} and {num(b2['beta, log(x + eps)'], 3, True)}.
- **Kendall's τ:** {num(ta[f'era 1 ends ({f1[0]}, {f1[1]})'])} between era 1's ends and
  {num(ta[f'era 2 ends ({f2[0]}, {f2[1]})'])} between era 2's; {num(ta[f'across the seam ({seam[0]}, {seam[1]})'])} across the
  seam ({seam[0]} against {seam[1]}). Between consecutive years inside an era the median is
  {num(ta['median consecutive, inside an era'])}, and the lowest is {num(ta['lowest consecutive, inside an era'])} (into {int(ta['its year'])}).

Where the two transforms disagree, the units below ε are the reason: log(x + ε) squeezes them together, and pure
logs drop the zeros. A seam piece as large as the within-era pieces means that the whole-panel change of the s.d.
cannot be read as convergence or divergence."""

    # ------------------------------------------------------------------------------------- 6
    sensor_tag = ('\n- `sensor-2009`: 2008–2011, around 2009 and 2010, which the earlier DMSP-like package examined as a '
                  'possible dip and step of the composites (DMSP-like only).'
                  if dmsp else '')
    T['detect'] = f"""## 6. The detectors

Each detector runs on the four series; only `{M}`'s flags go to the file. The thresholds are the earlier packages':
- **Spikes and dips.** The distance of a year from the midpoint of its two neighbours, against the robust scale (MAD)
  of that distance over the era's full years. Flagged when |z| > {num(P['z_spike'], 0)}, the move is at least
  {P['min_effect_pct']} % and the year reverses (up then down, or down then up).
- **Breaks.** Each unit's series in a window is cut into linear pieces of at least {P['min_seg']} years by an exact
  penalised least-squares search (penalty {num(P['break_pen'], 0)} σ² log T for each extra piece, σ the unit's noise,
  floored at the panel's). It finds the same optimum as the PELT search the earlier packages ran with `ruptures`.
  - A break whose fitted jump is at least {P['min_effect_pct']} % is a **level shift**.
  - Otherwise, a slope change of at least {num(P['slope_min'])} a year makes it a **trend change**.
  - Windows: the whole panel ({W[0]}) and each era's full years ({W[1]}, {W[2]}).
- **Spatial outliers.** LISA HL and LH units that pass the FDR (section 4). Also units whose change within an era is
  out of line with their neighbours' average change (robust z > {num(P['z_spatial'], 1)} and a gap of at least
  {P['min_effect_pct']} %).

**Context tags.** A flag is a *candidate* only when no tag applies:
- `seam`: {', '.join(map(str, P['seam_years']))}, the last era-1 year and the first two era-2 years.
{'- `partial-year`: ' + ', '.join(map(str, partial)) + '.' + chr(10) if partial else ''}- `system-step`: {', '.join(map(str, P['step_years']))}, around January {STEP}.{sensor_tag}
- `dark/zero`: the series is zero, or no land pixel is lit, within a year of the flag.
- `low-signal`: the unit's median number of lit land pixels over the window is below {P['low_signal_nlit']}.
- `small-unit`: the unit's area is in the smallest tenth.
- `window-edge`: a break at the first or last position the search allows."""
    tg = A['tags']
    sbe = FL['spikes_by_era']
    sc = FL['spike_scale'][M]
    sp_n = FL['by_type'].get('spike', 0)
    dp_n = FL['by_type'].get('dip', 0)
    era_bits = '; '.join(f"era {k}: {sbe.get(f'era {k} | candidate', 0)} candidates and {sbe.get(f'era {k} | tagged', 0)} tagged"
                         for k in (1, 2))
    T['spikes_after'] = f"""**Tags in use.**
- `small-unit`: area up to {num(tg['small_cut_km2'], 0)} km², {tg['small_units']} units.
- `low-signal`: {', '.join(f"{v} units over {k}" for k, v in tg['low_signal'].items())}.

**Spikes and dips of `{M}`:** {sp_n} spikes and {dp_n} dips ({era_bits}). The noise scale of a one-year reversal is
{num(sc['era 1'], 3)} in era 1 and {num(sc['era 2'], 3)} in era 2. A spike must clear five times its era's scale, so
the noisier era needs a larger move to be flagged."""
    br = FL['breaks']
    bl = [f"{w}: {int(br[f'{M} | {w}']['units with a break'])} units, {int(br[f'{M} | {w}']['breaks'])} breaks "
          f"({int(br[f'{M} | {w}']['in the seam years'])} in the seam years, {int(br[f'{M} | {w}']['in 2016-2018'])} in 2016–2018)"
          for w in W]
    sl = FL['seam_level_shift_units']
    shf = FL['seam_level_shift_share_by_fifth']
    T['breaks_after'] = f"""**Breaks of `{M}`, by window.**
""" + '\n'.join(f'- {x}' for x in bl) + f"""

**The seam as the break detector sees it.** In the whole-panel window, {sl[M]} units have a level shift of `{M}` in the
seam years. By fifth (1 to 5), that is {_fifths(shf[M])} of the units. In the auxiliaries the counts are
{sl['ntl_pc_census']} (`ntl_pc_census`), {sl['ntl_mean_lit']} (`ntl_mean_lit`) and {sl['share_lit']} (`share_lit`){'; these keep the source scale across the seam' if rh else ''}.
These flags carry the `seam` tag and never become candidates. Inside an era no window crosses the seam, so the era
windows' breaks are the ones that can be candidates."""
    bt = FL['by_type']
    lisa_n = sum(v for k, v in bt.items() if k.startswith('LISA'))
    out_n = bt.get('change out of line with neighbours', 0)
    T['spatial_after'] = f"""**Spatial outliers of `{M}`:** {lisa_n} LISA {'outlier' if lisa_n == 1 else 'outliers'} after the FDR and {out_n}
{'unit' if out_n == 1 else 'units'} whose change within an era is out of line with the neighbours' change."""

    # ------------------------------------------------------------------------------------- 7
    T['corro'] = f"""## 7. Corroboration, the file and the candidates

For each flag of `{M}`, **corroboration** counts the series among the four that flag the same unit, by any detector
and in any window, within one year: 1 means `{M}` alone, 4 means all four. The detail column names the auxiliaries
that agree.

**`../validation/anomalies.csv`** has one row per flag of `{M}` (and, in its other rows, of the dataset's other
evaluated statistic):
- the unit (`geo_id`, `ine_mun_id`, `mun_name`, `dept`), `statistic` (here `{stat}`), `year`, `era` and `window`;
- `anomaly_type` and `score` (a robust z; for a LISA outlier, the local I);
- `effect`, the move in log(x + ε): exp(effect) − 1 is the relative move;
- `context_tag`, `corroboration` and `detail`.

A break found in both the whole-panel window and an era window appears once for each."""
    tg_n = FL['tags']
    tag_t = ', '.join(f"`{k}` {v}" for k, v in tg_n.items() if v)
    T['corro_after'] = f"""- **The file:** {ival(FL['rows'])} rows on {FL['units']} units; {ival(FL['distinct'])} distinct flags (one per unit,
  year and kind, whatever the window).
- **By kind:** {', '.join(f'{k} {v}' for k, v in FL['by_type'].items())}.
- **Context tags** (a flag can carry several): {tag_t}.
- **Candidates** (no tag): {FL['candidates']} rows ({FL['distinct_candidates']} distinct) on {FL['candidate_units']} units."""
    cc = FL['candidate_corroboration']
    sh = FL['shortlist']
    tops = FL['top']
    top_t = '\n'.join(f"  - {t['mun_name']} ({t['dept']}): {t['types']} in {t['years']}; corroboration up to {int(t['best_corroboration'])}."
                      for t in tops)
    T['short_after'] = f"""- **Corroboration of the candidates:** {', '.join(f'{v} by {k} {"series" if k != "1" else "series (the measure alone)"}' for k, v in cc.items())}.
- **The shortlist:** {len(sh)} units with a candidate flag that at least three of the four series corroborate.
- **The most corroborated candidates:**
{top_t}

The figure shows the four series of the six most corroborated units. A candidate is a place to look, at the map,
the imagery and what is known locally. It is not a confirmed event, and a flag that all four series carry may still
come from one cause in the light itself (section 1)."""

    # ------------------------------------------------------------------------------------- summary
    trm = rows[M]
    seam_t = '; '.join(f"into {y}: {_tr(trm[str(y)], n)}" for y in seam_y)
    step_t = _tr(trm[str(STEP)], n)
    sdl = sd[(M, 'log(x + eps)')]
    sdp = sd[(M, 'pure log')]
    T['summary'] = f"""## 8. Summary

- **Year-on-year** (median change of log(`{M}` + ε) over lit units): {seam_t} across the seam; into {STEP},
  {step_t}.
- **Spatial dependence:** Moran's I of `{M}` lies between {num(mo[M]['I_min'])} and {num(mo[M]['I_max'])} in every year.
- **Spatial outliers:** {'the folded LISA rule labels no more HL and LH units than chance would' if near else 'the folded LISA rule labels more HL and LH units than any shuffle in at least one case'}. After the FDR, {fdr_out}
  {'remains' if fdr_out == 1 else 'remain'}.
- **Dispersion:** the s.d. of log(`{M}` + ε) changes by {num(sdl[ks], 2, True)} at the seam, against
  {num(sdl[ke1], 2, True)} within era 1 and {num(sdl[ke2], 2, True)} within era 2. In pure logs the three pieces are
  {num(sdp[ks], 2, True)}, {num(sdp[ke1], 2, True)} and {num(sdp[ke2], 2, True)}.
- **Flags:** {ival(FL['rows'])} rows of `{M}` on {FL['units']} units. {FL['candidates']} rows carry no context tag;
  {len(sh)} units are on the shortlist (a candidate that three or more series corroborate).
- **Population:** light per person here divides by the census population, interpolated between censuses
  (AUDIT_2026-12, F60). {"The PW mean's own weight is WorldPop 2024, fixed in every year." if w == 'pw' else ''}

**What these numbers do not show.** A flag is an unusual move of one series of light, not an event on the ground,
and corroboration among series of the same light is not independent evidence. Nothing here ranks this statistic
against the other seven evaluated series: see {link('evaluation/RECOMMENDATION.md', 'evaluation/RECOMMENDATION.md')}."""
    return T
