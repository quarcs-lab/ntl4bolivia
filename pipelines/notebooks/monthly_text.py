"""The markdown of monthly.ipynb (the monthly datasets, 2.1), rendered from the numbers the executed notebook wrote to
datasets/<id>/validation/notebook_summary.json ('monthly'). No number is typed here.
"""
from nbbuild import ival, link, num

MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
       'December']


def _ext(prof):
    lo, hi = min(range(12), key=lambda i: prof[i]), max(range(12), key=lambda i: prof[i])
    return f'lowest in {MON[lo]} ({num(prof[lo])}) and highest in {MON[hi]} ({num(prof[hi])})'


def render(d, J):
    O = J['monthly']
    rh = O['kind'] == 'reharmonized'
    H = O['heads']
    cm, cp = H['ntl_mean'], H['ntl_pw']
    T = {}
    T['title'] = f"""# {d.title}: the months

**Dataset** `{d.id}` (version {d.version}): {ival(O['rows'])} unit-months, {O['units']} units, {O['months']} months from
{O['first']} to {O['last']}. This notebook looks at what the months add to the annual dataset
{link('datasets/' + O['annual'] + '/README.md', '`' + O['annual'] + '`')}: Bolivia month by month, the seasons of each era, the
cloud and fire flags, the seam between the reconstructed and the VIIRS months, and how the months compare with the
annual values. {'Era-1 months are rescaled unit by unit by the links of the reharmonization; see ' + link('datasets/' + d.id + '/METHODS.md', 'METHODS.md') + '.' if rh else 'The values are the source' + chr(39) + 's, reduced as they are.'}

Every number in this text is computed by the cells below and written to `validation/notebook_summary.json`; the
dataset's documents ({link('datasets/' + d.id + '/DATA_GUIDE.md', 'DATA_GUIDE.md')}, {link('datasets/' + d.id + '/QUALITY.md', 'QUALITY.md')}) state the same facts, checked by
`pipelines/docs/verify_claims.py`."""
    T['nation'] = """## 1. Bolivia, month by month

The national plain mean and PW mean are exact zonal statistics over all of the country's member pixels
(`data/aggregates.csv`). Month-to-month moves are mostly seasons and noise; the mean of the last twelve months shows
the trend."""
    n = O['nation']
    T['nation_after'] = (f"Over the VIIRS era, the 12-month mean of the plain mean goes from {num(n['ntl_mean']['mean12_2013'], 3)} in "
                         f"2013 to {num(n['ntl_mean']['mean12_2024'], 3)} in 2024 ({num(n['ntl_mean']['growth_2013_2024'], 2, True)} log "
                         f"points), and that of the PW mean from {num(n['ntl_pw']['mean12_2013'], 1)} to {num(n['ntl_pw']['mean12_2024'], 1)} "
                         f"({num(n['ntl_pw']['growth_2013_2024'], 2, True)}). "
                         + ("At the seam (solid rule) the linked months meet the VIIRS months; QUALITY.md describes the seam that "
                            "remains." if rh else "Do not read the step at the seam (solid rule) as growth."))
    T['season'] = """## 2. The seasons

Each calendar month's national value, averaged over an era's full years and divided by the mean of the twelve: 1 is
an average month."""
    se = O['season']
    T['season_after'] = (f"In the VIIRS era the plain mean is {_ext(se['ntl_mean']['2'])}; the PW mean is {_ext(se['ntl_pw']['2'])}. "
                         f"In the reconstructed era the plain mean is {_ext(se['ntl_mean']['1'])}: its seasons come from DMSP-OLS "
                         "months through a model, and differ from VIIRS's. So compare a month with the same calendar month, and fit "
                         "any seasonal adjustment on one era at a time.")
    T['flags'] = """## 3. Clouds and fires

Where VIIRS had no cloud-free view of a pixel in a month, the source holds 0 there, and the source screens no
fires. The flags measure both, unit by unit and month by month."""
    f = O['flags']
    ob, fi = f['flag_obs_gap'], f['flag_fire']
    pk = lambda v: max(range(12), key=lambda i: v[i])
    T['flags_after'] = (f"`flag_obs_gap` is 1 in {ival(ob['total'])} unit-months of {O['flags_units']['flag_obs_gap']} units, most in "
                        f"{MON[pk(ob['by_month'])]} ({ival(max(ob['by_month']))}); `flag_fire` in {ival(fi['total'])} unit-months of "
                        f"{O['flags_units']['flag_fire']} units, most in {MON[pk(fi['by_month'])]} ({ival(max(fi['by_month']))}). Clouds belong "
                        "to the wet season and fires to the dry season, so both shape the seasonal cycle of section 2. "
                        f"`flag_repeat_months` (era 1: a month that repeats another of the same year) is 1 in "
                        f"{ival(f['flag_repeat_months']['total'])} unit-months.")
    T['seam'] = """## 4. The seam

For each 12-month window, the median change of the log over the units of each fifth of brightness; the chart
shows the mean of every block of twelve consecutive windows, the unit of the frozen check's M1. The dots are the block
of the twelve windows that straddle the seam (March to April 2012); the shaded spans are the blocks that cross the
seam or January 2017. The cell asserts that its numbers equal `pipelines/reharmonize/results/seam_stats_monthly.json`."""
    ex, an = O['seam_excess'], O['seam_annual']
    fifths = lambda v: ', '.join(num(x, 2, True) for x in v)
    T['seam_after'] = (f"The seam block less the ordinary blocks' median, by fifth 1 to 5: {fifths(ex['ntl_mean'])} log points for "
                       f"`{cm}` and {fifths(ex['ntl_pw'])} for `{cp}`. In the annual dataset `{O['annual']}`, 2011 to 2013 against "
                       f"ordinary two-year changes: {fifths(an['ntl_mean'])} and {fifths(an['ntl_pw'])}. "
                       + ("The links remove most of the darkest fifth's seam; a downward seam remains in the second to fourth "
                          "fifths." if rh else "The darkest fifth jumps at the seam far more than in an ordinary block; see the "
                          f"reharmonized dataset `{O['twin']}`."))
    T['annual'] = f"""## 5. The months and the year

Each unit's mean of its twelve months against the annual dataset `{O['annual']}`, year by year."""
    ma = O['months_vs_annual']
    T['annual_after'] = (f"Median ratio, plain mean: {num(ma['ntl_mean']['era1_median'], 3)} in era 1 (1993–2011) and "
                         f"{num(ma['ntl_mean']['era2_median'], 3)} in era 2 (2013–2024); PW mean: {num(ma['ntl_pw']['era1_median'], 3)} and "
                         f"{num(ma['ntl_pw']['era2_median'], 3)}. The source calibrated its annual composites on their own"
                         + (", and the monthly links were fit apart from the annual ones" if rh else "")
                         + ", so the months do not average to the annual values: do not join the two datasets into one series.")
    T['summary'] = """## Summary

The last cell writes every number quoted above to `validation/notebook_summary.json`."""
    return T
