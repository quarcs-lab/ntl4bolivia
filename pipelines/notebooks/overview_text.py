"""The markdown of statistics.ipynb, rendered from the numbers the executed notebook wrote to
datasets/<id>/validation/notebook_summary.json ('overview'). No number is typed here.
"""
from nbbuild import link, num, pct
from registry import MENU_DESIGN


def _names(ids):
    ids = [f'`{k}`' for k in ids]
    return 'none' if not ids else ids[0] if len(ids) == 1 else ', '.join(ids[:-1]) + ' and ' + ids[-1]


def _shares(rows, key, ids):
    by = {r['statistic']: r for r in rows}
    return ', '.join(f"`{k}` ({pct(by[k][key])})" for k in ids)


def render(d, stat, J):
    O = J['overview']
    s = d.series
    T = {}
    rows = O['catalogue']
    by = {r['statistic']: r for r in rows}
    n, menu = O['n_statistics'], O['menu']
    mi = O.get('menu_inequality', [])
    rh = d.kind == 'reharmonized'
    first, last = O['first_year'], O['last_year']
    seam = O['seam']

    # ------------------------------------------------------------------------------------- title
    fam = {}
    for r in rows:
        fam.setdefault(r['family'], []).append(r['statistic'])
    rh_t = ''
    if rh:
        rh_t = (f"\n\n**Reharmonized.** Each statistic of light is the same statistic of a linked image: area statistics "
                f"use the mean link (`link_ln_mean`), people statistics the PW link (`link_ln_pw`). The counts and lit "
                f"shares are not here: a link rescales light, so it cannot fix a count or a share. They are in "
                f"`{s.key}-original`. The CV and the Gini ignore scale; this dataset computes them on its own images. The columns of the reharmonized statistics end in `_rh` (`ntl_mean_rh`); this "
                f"notebook names each statistic by its id (`ntl_mean`).")
    T['title'] = f"""# {d.title}: every statistic at a glance

**Dataset** `{d.id}` (version {d.version}). It carries {n} zonal statistics of each unit and year:
{len(fam.get('area', []))} over the unit's land pixels (area statistics) and {len(fam.get('people', []))} over all its
pixels weighted by WorldPop 2024 population (people statistics), size statistics included. The unit of light is
{O['unit']}; {O['n_units']} municipalities and indigenous territories (TIOCs), {first}–{last}. Its
{O['n_inequality']} further statistics of inequality inside the units (version 2.2) have their own notebook,
`inequality.ipynb`.{rh_t}

**What this notebook is.** A description of all the statistics side by side: which ones vary from unit to unit,
where they are zero, how differently they rank the units, how Bolivia's value of each moves, and how each behaves at
the seam between the two eras. Only {_names(O['evaluated'])} were evaluated
({link('evaluation/CRITERIA.md', 'the criteria')}, amendment 1); each has its own validation and anomaly notebook
(`validation_<statistic>.ipynb`, `anomalies_<statistic>.ipynb`). Nothing here evaluates the other statistics: it
shows what they look like.

**Sections.**
1. The catalogue and the menu rule.
2. Zeros over time.
3. How differently the statistics rank the units.
4. Bolivia over time.
5. Each statistic at the seam.
6. Summary.

**How it was made.** `pipelines/notebooks/build_overview.py` builds and executes this notebook. The definitions of
the statistics are in `data/variables.csv` and DATA_GUIDE.md; their computation is in `pipelines/lib/zonal.py`.
The text is rendered from the numbers this run wrote to `../validation/notebook_summary.json`."""

    # ------------------------------------------------------------------------------------- 1
    rule = O['menu_rule']
    T['catalogue'] = f"""## 1. The catalogue and the menu rule

The dashboard's statistic menu draws on the statistics that vary: one is admitted when, in {rule['year']}, fewer than
{pct(rule['max_share_one_value'])} of the units share one value, in every series that has it (a frozen rule:
`pipelines/registry.py`). A statistic that fails it is near-constant: one value, usually 0, describes most units.
Among those admitted, the menu keeps one statistic for each question (DECISIONS D47); the others restate a menu
statistic, cover few years or answer a narrower question, and the Explorer lists every statistic."""
    near = [r['statistic'] for r in rows if r['kind'] != 'size' and r['one value 2024'] >= rule['max_share_one_value']]
    design = [k for k in by if k in MENU_DESIGN and by[k]['one value 2024'] < rule['max_share_one_value'] and not by[k]['menu']]
    miss = [r for r in rows if r['missing'] > 0]
    miss_t = ', '.join(f"`{r['statistic']}` ({pct(r['missing'], 1)})" for r in miss) if miss else 'none'
    ids = {r['statistic'] for r in miss}
    why = [w for k, w in (('ntl_cv', "the CV and the Gini where the unit's light sums to 0"),
                          ('ntl_mean_lit', 'the mean of lit pixels where none is lit')) if k in ids]
    tv = sorted(k for k in ids if k.endswith('_tv'))
    miss_why = ((f" A ratio is missing where its denominator is 0 ({'; '.join(why)})." if why else '')
                + (f" {_names(tv)} {'is' if len(tv) == 1 else 'are'} missing before 2015, when the yearly WorldPop begins."
                   if tv else ''))
    mi_t = (f"; with {len(mi)} inequality statistics ({_names(mi)}), described in `inequality.ipynb`" if mi else '')
    T['catalogue_after'] = f"""- **In the menu:** {len(menu)} of the {n} statistics here: {_names(menu)}{mi_t}.
- **Near-constant in {rule['year']}** (one value shared by at least {pct(rule['max_share_one_value'])} of the units):
  {_shares(rows, 'one value 2024', near) if near else 'none'}.
- **Out of the menu by design:** {_names(design)}.
- **Missing values** (share of all unit-years): {miss_t}.{miss_why}"""

    # ------------------------------------------------------------------------------------- 2
    Z = O['zeros']
    y0, y1 = str(first), str(last)
    half_last = [k for k, v in Z.items() if v[y1] >= .5]
    half_first = [k for k, v in Z.items() if v[y0] >= .5]
    T['zeros'] = """## 2. Zeros over time

Most land pixels of most units are dark, so many statistics are 0 in many units. The chart shows, for every
statistic of light, the share of units at 0 in each year."""
    fell = [k for k, v in Z.items() if v[y1] < v[y0]]
    rose = [k for k, v in Z.items() if v[y1] > v[y0]]
    T['zeros_after'] = f"""- **At 0 in at least half the units in {y1}:** {', '.join(f"`{k}` ({pct(Z[k][y1])})" for k in half_last) or 'none'}.
- **In {y0}:** {', '.join(f"`{k}` ({pct(Z[k][y0])})" for k in half_first) or 'none'}.
- **From {y0} to {y1}** the share at 0 fell for {len(fell)} of the {len(Z)} statistics and rose for {len(rose)}{(': ' + _names(rose)) if rose else ''}.

A log scale drops the zeros, and a statistic at 0 in most units cannot rank those units."""

    # ------------------------------------------------------------------------------------- 3
    R = O['spearman_2024']
    ev = [k for k in O['evaluated'] if k in R]
    ev_t = ''
    if len(ev) == 2:
        ev_t = f"- **The two evaluated statistics:** ρ = {num(R[ev[0]][ev[1]])} between `{ev[0]}` and `{ev[1]}`.\n"
    T['ranks'] = """## 3. How differently the statistics rank the units

Spearman's ρ among the statistics of the dashboard's menu up to version 2.2, over the units in 2024. Two statistics
with ρ near 1 put the units in almost the same order; a low ρ means that the choice of statistic changes which units
count as bright. Where two of them order the units almost alike, the curated menu keeps one (DECISIONS D47)."""
    fam_of = {r['statistic']: r['family'] for r in rows}
    ks = list(R)
    within = [R[a][b] for i, a in enumerate(ks) for b in ks[i + 1:] if fam_of[a] == fam_of[b]]
    across = [R[a][b] for i, a in enumerate(ks) for b in ks[i + 1:] if fam_of[a] != fam_of[b]]
    med = lambda v: sorted(v)[len(v) // 2] if len(v) % 2 else (sorted(v)[len(v) // 2 - 1] + sorted(v)[len(v) // 2]) / 2
    fam_t = ''
    if within and across:
        fam_t = (f"\n\nThe median ρ between two statistics of the same family (area, or people) is {num(med(within))}; "
                 f"between an area and a people statistic it is {num(med(across))}. An area statistic describes the "
                 f"territory, a people statistic the places where people live.")
    T['ranks_after'] = f"""{ev_t}- **Most alike:** {'; '.join(f"`{a}` and `{b}` ({num(r)})" for a, b, r in O['spearman_highest'])}.
- **Least alike:** {'; '.join(f"`{a}` and `{b}` ({num(r)})" for a, b, r in O['spearman_lowest'])}.{fam_t}"""

    # ------------------------------------------------------------------------------------- 4
    N = O['nation']
    T['nation'] = f"""## 4. Bolivia over time

Each of these statistics for the whole country, from `data/aggregates.csv` (level `nation`). These are exact zonal
statistics over all of Bolivia's member pixels, not averages of the units' values: Bolivia's median pixel is not the
median of the units' medians. The shaded band marks the seam ({seam[0]} to {seam[1]})."""
    hl = [k for k in O['evaluated'] if k in N]
    line = lambda k: (f"`{k}` {num(N[k][y0], 4)} in {y0}, {num(N[k][str(seam[0])], 4)} in {seam[0]}, "
                      f"{num(N[k][str(seam[1])], 4)} in {seam[1]} and {num(N[k][y1], 4)} in {y1}.")
    T['nation_after'] = ('- ' + '\n- '.join(line(k) for k in hl if None not in N[k].values()) +
                         f"\n\n{'The first year is a partial year of the series. ' if first in O['partial'] else ''}"
                         "The department lines of every statistic are in the same file (level `dept`).")

    # ------------------------------------------------------------------------------------- 5
    SZ = O['seam_z']
    T['seam'] = f"""## 5. Each statistic at the seam

The seam joins two different sources ({seam[0]} to {seam[1]}). For each of these statistics of light, the median unit's
log change across the seam is set against the same median over the {O['seam_check']['windows']} ordinary windows of the
same length inside one era: z measures how far the seam lies from them (in robust standard deviations), and p is the
seam's rank among all windows. This is what criterion C1 of the evaluation asks of {_names(O['evaluated'])}, applied
here descriptively to every statistic; it reproduces `pipelines/reharmonize/results/seam_stats.json`
({O['seam_check']['same_as_seam_stats']} statistics checked)."""
    W = O['seam_check']['windows']
    beyond_ = lambda V, k: V[k]['rank_p'] <= 1 / (W + 1) + 1e-12
    within_ = lambda V, k: V[k]['z'] is not None and abs(V[k]['z']) < 2 and not beyond_(V, k)
    zt = lambda k, V: ('z n/a' if V[k]['z'] is None else f"z {num(V[k]['z'], 1, True)}") + f", p {num(V[k]['rank_p'], 3)}"
    beyond = [k for k in SZ if beyond_(SZ, k)]
    near_ = [k for k in SZ if within_(SZ, k)]
    other = [k for k in SZ if k not in beyond and k not in near_]
    after = (f"- **Beyond every ordinary window** (the seam changes it more than any of the {W}): "
             f"{', '.join(f'`{k}` ({zt(k, SZ)})' for k in beyond) or 'none'}.\n"
             f"- **Within the ordinary range** (|z| < 2): {', '.join(f'`{k}` ({zt(k, SZ)})' for k in near_) or 'none'}.\n"
             f"- **In between:** {', '.join(f'`{k}` ({zt(k, SZ)})' for k in other) or 'none'}.\n\n"
             "Read z with p: where ordinary changes hardly vary (a small MAD, as for integer DN maxima), a modest seam "
             "change gives a large |z| while several ordinary windows still change as much (a large p).")
    if rh and 'seam_original' in O:
        SO = O['seam_original']
        fixed = [k for k in SZ if not within_(SO, k) and within_(SZ, k)]
        worse = [k for k in SZ if not beyond_(SO, k) and beyond_(SZ, k)]
        fx = ', '.join(f'`{k}` ({zt(k, SO)} → {zt(k, SZ)})' for k in fixed)
        wx = ', '.join(f'`{k}` ({zt(k, SO)} → {zt(k, SZ)})' for k in worse)
        after += (f"\n\n**What the link changed** (against `{d.twin.id}`): "
                  f"{'it brought within the ordinary range ' + fx if fixed else 'it brought no statistic within the ordinary range'}; "
                  f"{'it moved beyond every ordinary window ' + wx if worse else 'it moved none beyond every ordinary window'}.")
        after += ("\n\nEach link was fitted so that its own headline (the plain mean, or the PW mean) continues across the "
                  "seam. The other statistics of a family are multiplied by the same factor, which keeps their era-1 "
                  "ratios but cannot make every one of them continuous: a tail statistic (the maximum, the 99th "
                  "percentile, the SD) can break at the seam even when the mean does not.")
    else:
        after += ("\n\nIn an original dataset the seam is the source's: a statistic beyond every ordinary window says "
                  "that the two sources disagree on it. The reharmonized dataset links era 1 to era 2 for the statistics "
                  "that scale with light.")
    T['seam_after'] = after

    # ------------------------------------------------------------------------------------- summary
    T['summary'] = f"""## 6. Summary

- **{n} statistics**, {len(menu)} of them in the dashboard's menu{f' (beside {len(mi)} inequality statistics)' if mi else ''};
  the others are near-constant, restate a menu statistic, cover few years or answer a narrower question, and the
  Explorer lists them.
- **Zeros:** {len(half_last)} statistics are at 0 in at least half the units in {y1}.
- **Rankings:** the statistics do not all order the units alike (section 3); a ranking names its statistic.
- **The seam:** of the {len(SZ)} statistics checked, {len(near_)} cross it within the ordinary range of change and
  {len(beyond)} change more across it than in any ordinary window.

**What these numbers do not show.** They describe the statistics; they do not say which is right for a question.
Only the plain mean and the PW mean were evaluated, on frozen criteria:
{link('evaluation/RECOMMENDATION.md', 'evaluation/RECOMMENDATION.md')}."""
    return T
