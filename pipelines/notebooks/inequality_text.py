"""The markdown of inequality.ipynb, rendered from the numbers the executed notebook wrote to
datasets/<id>/validation/inequality_summary.json. No number is typed here.
"""
from nbbuild import link, num


def render(d, J):
    s = d.series
    T = {}
    per = 'month' if J['monthly'] else 'year'
    last, t4 = J['last'], J['t4']
    R = '_rh' if d.rh else ''
    cat = {r['statistic']: r for r in J['catalogue']}
    rho = J['rho']
    doc = link(f'datasets/{d.id}/INEQUALITY.md', 'INEQUALITY.md')

    T['title'] = f"""# {d.title}: inequality within the units

The {J['n_statistics']} inequality statistics of `{d.id}` at a glance: how unequal the light is **inside** each of
the 343 units, in three views (the area of the land, the people, the light per person), with the Night Light
Development Index{'' if J['monthly'] else ' and the spatial structure of the lit land'}. {doc} defines each one and
says what it can and cannot tell; light is not income. Every number below is computed in this notebook from
`data/panel.csv` and `data/aggregates.csv`.{' A reharmonized dataset computes them on its own images (their columns end in `_rh`); this notebook names each statistic by its id.' if d.rh else ''}"""

    T['catalogue'] = f"""## 1. The catalogue

For each statistic: its view, how often it is missing (a unit with no light, or nothing lit, has none), how many units
share one value in the last period, the median unit in four periods, and its rank correlation with the share of people
in lit pixels (`pop_share_lit`{' of the original dataset, which a reharmonized one does not carry' if d.rh else ''})."""
    T['catalogue_after'] = (
        f"In {last} the median unit's `ntl_gini{R}` (area) is {num(cat['ntl_gini']['median ' + str(t4[3])], 3)}, its "
        f"`ntl_pw_gini{R}` (people) {num(cat['ntl_pw_gini']['median ' + str(t4[3])], 3)} and its `ntl_lpp_gini{R}` "
        f"(light per person) {num(cat['ntl_lpp_gini']['median ' + str(t4[3])], 3)}: most land is dark, so the area view "
        f"is high almost everywhere.")

    T['electrification'] = """## 2. The electrification margin

Where many people live in dark pixels, a Gini over all residents mostly measures who has light. The `_lit` version
looks only at the residents of lit pixels."""
    T['electrification_after'] = (
        f"Across the units in {last}, `ntl_pw_gini{R}` has a rank correlation of {num(rho['ntl_pw_gini'], 2, True)} with "
        f"`pop_share_lit`, `ntl_lpp_gini{R}` {num(rho['ntl_lpp_gini'], 2, True)} and `ntl_nldi{R}` "
        f"{num(rho['ntl_nldi'], 2, True)}; `ntl_pw_gini_lit{R}` has {num(rho['ntl_pw_gini_lit'], 2, True)}. Read the "
        f"full indices together with `pop_share_lit`, or use the `_lit` ones for inequality where there is light.")

    T['overtime'] = f"""## 3. The median unit over time

The median over the units in each {per}, with the band between the 25th and 75th percentiles. The shaded band is the
seam ({s.seam[0]} to {s.seam[1]}): the sensor changes there, and with it how light is spread among pixels, so compare
{per}s within one era."""
    m = J['median']
    T['overtime_after'] = (
        f"The median unit's `ntl_pw_gini{R}` is {num(m['ntl_pw_gini'][str(t4[0])], 3)} in {t4[0]} and "
        f"{num(m['ntl_pw_gini'][str(t4[1])], 3)} in {t4[1]} (era 1), {num(m['ntl_pw_gini'][str(t4[2])], 3)} in {t4[2]} "
        f"and {num(m['ntl_pw_gini'][str(t4[3])], 3)} in {t4[3]} (era 2).")

    dec = J['decomposition']
    L = str(t4[3])
    T['decomposition'] = """## 4. Bolivia: within and between units

The Theil T of Bolivia splits exactly into a part within the units (each unit's own Theil T, weighted by its share of
the light) and a part between them (how far the units' means are from Bolivia's)."""
    T['decomposition_after'] = (
        f"In {L}, of Bolivia's Theil T of light among people ({num(dec['ntl_pw'][L]['total'], 3)}), "
        f"{num(dec['ntl_pw'][L]['within'], 3)} is within units and {num(dec['ntl_pw'][L]['between'], 3)} between them; "
        f"of light per person ({num(dec['ntl_lpp'][L]['total'], 3)}), {num(dec['ntl_lpp'][L]['within'], 3)} is within "
        f"and {num(dec['ntl_lpp'][L]['between'], 3)} between. The table gives each department's totals and the share "
        f"within its units, in {last}.")

    if d.rh:
        idn = J['identity']
        T['identity'] = f"""## 5. Where this dataset equals the original

Every index ignores scale: wherever each unit's image is the source times one factor, the statistics equal those of
`{d.twin.id}`."""
        T['identity_after'] = (
            f"The statistics equal the original's (within the files' rounding) in {idn['n_equal']} of the "
            f"{idn['n_periods']} {per}s" + (f"; the first {per} where they differ is {idn['first_differs']}."
                                             if idn['first_differs'] != 'None' else '.'))

    T['summary'] = (f"The last cell writes the numbers this text quotes to "
                    f"{link(f'datasets/{d.id}/validation/inequality_summary.json')}.")
    return T
