# Inequality within the units: VIIRS-like monthly, original (NTL4Bolivia 2.2)

`viirs-like-monthly-original` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · **INEQUALITY** · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

How unequal the light is **inside** each of the 343 units, from its pixels: 12 statistics per unit and
month in `data/panel.csv`, the same for the nine departments and Bolivia in `data/aggregates.csv`, and there, for
departments and Bolivia, the split of the Theil T into
the part within units and the part between them. They are new in 2.2, except the area Gini and CV
(`ntl_gini`, `ntl_cv`), which 2.1 already carried.
A monthly dataset carries a core set; the annual datasets carry all of them (DECISIONS D39). The columns new
in 2.2 are written to 6 significant digits, so that the panel stays under GitHub's 100 MB limit.
None of them was judged by the common evaluation, and light is not income: §5 says what they can and cannot tell.

## 1. Three ways to look at a unit's light

A unit is a set of 15″ (about 464 m) pixels. Its light can be spread over three different populations, and each gives a
different inequality:

| view | columns | observations, weight | the value of an observation | the question |
|---|---|---|---|---|
| area | `ntl_…` | the unit's land pixels (no permanent water, no salt flat), each once | its light (dark = 0) | how unevenly light covers the land |
| people | `ntl_pw_…` | the pixels with people, each weighted by its WorldPop 2024 people | its light: each person gets the light of the pixel they live in | how unequal the light people live under is |
| light per person | `ntl_lpp_…` | the pixels with people, weighted by their people | its light divided by its people: the pixel's light shared among its residents | how unequal light per person is: the measure the literature compares with income and wealth |

Most of a unit's land is dark, so the area view is high almost everywhere (the median `ntl_gini` over
the units is 0.977 in 2024-12). The people and light-per-person views look
at people, the subject of most questions about inequality. The light-per-person view is the one of Elvidge et al.
(2012), Mirza et al. (2021), Weidmann and Theunissen (2021), Pérez-Sindín et al. (2025) and Martorano et al. (2026),
who compared it with income or wealth inequality where both exist (§5); Mirza et al. leave out the cells with no
detectable light, so their measure is closest to `ntl_lpp_gini_lit` of the annual datasets. Light on pixels where no one lives (roads,
mines, industry, airports) has no one to share it: the light-per-person view leaves it out.

The **Night Light Development Index** of Elvidge et al. (2012) is a concentration index of light against people.

## 2. The statistics

Every index is computed over one unit's observations, with ties merged (equal values form one step of the Lorenz
curve, so nothing depends on the order of equal values); a unit with no light (or no weight) in a view has none of
that view's indices. With k an observation's value, w its weight, a = w k its amount, W and A the totals and
μ = A / W:

| index | definition | range | most sensitive to |
|---|---|---|---|
| Gini | one minus twice the area under the Lorenz curve | 0–1 | the middle |
| CV | √(Σ w (k − μ)² / W) / μ | 0 up | the top |
| Theil T (GE(1)) | Σ (a / A) ln(k / μ), with 0 ln 0 = 0 | 0 to ln N | the top |
| top 10 % (1 %) share | 1 − L(0.9) (1 − L(0.99)), with L linear inside a step | 0–1 | the top |
| … among the lit (`_lit`) | the Gini of the lit observations only: light in the source image above 0.4 nW | 0–1 | inequality where there is light |

The statistics of this dataset:

| column | view | label |
|---|---|---|
| `ntl_cv` | area | Coefficient of variation |
| `ntl_gini` | area | Concentration of light (Gini) |
| `ntl_theil` | area | Theil T of land light |
| `ntl_top1` | area | Top 1 % share of land light |
| `ntl_pw_gini` | people | Gini of light among people |
| `ntl_pw_theil` | people | Theil T of light among people |
| `ntl_pw_top10` | people | Top 10 % share of light among people |
| `ntl_pw_gini_lit` | people | Gini of light among people, lit only |
| `ntl_lpp_gini` | light per person | Gini of light per person |
| `ntl_lpp_theil` | light per person | Theil T of light per person |
| `ntl_lpp_top10` | light per person | Top 10 % share of light per person |
| `ntl_nldi` | people against light | Night Light Development Index (NLDI) |


**Departments and Bolivia.** `data/aggregates.csv` holds every statistic computed over the zone's own pixels (the
Gini of a department is not an average of its units' Gini values) and, for each view, the Theil T split into a part within units and a part between them (Shorrocks 1980):
`<view>_theil_within` + `<view>_theil_between` = `<view>_theil`, the units weighted by their
share of the zone's amount (the zone's land light in the area view, its light summed over its people in the people
view, the light of its populated pixels in the light-per-person view).

## 3. Which statistic for which question

- **Who lives in the dark, and how far from the light?** The people view (`ntl_pw_gini`, `ntl_pw_theil`,
  …). Where many people live in dark pixels these indices mostly measure electrification (§4).
- **How unequal is the light where there is light?** The `_lit` versions: inequality among the lit pixels or people,
  whatever the share left dark.
- **An income-like inequality?** The light-per-person view, the one the literature compares with income (§5), with
  its caveats.
- **How unevenly is light spread over the land?** The area view.
- **Is a department's inequality between its municipalities or inside them?** The `_within` and `_between` columns of
  `data/aggregates.csv`.
- **Changes over time:** within one era only (§5).

## 4. What the numbers show here

In 2024-12, the Theil T of Bolivia's light among people splits into
0.186 within units and
0.436 between them (total 0.622);
that of light per person splits into 0.494 within and
0.195 between (total 0.690).

**Electrification dominates the full indices.** Across the units in 2024-12, the rank correlation (Spearman) with the
share of people in lit pixels (`pop_share_lit`) is
−0.91 for `ntl_pw_gini`,
−0.95 for `ntl_lpp_gini` and
−0.94 for `ntl_nldi`, but
+0.29 for `ntl_pw_gini_lit`. A unit
where few people have light has a high Gini because of who is in the dark; the `_lit` indices measure something else.

The median over the units, in four Decembers:

| column | 1992-12 | 2011-12 | 2013-12 | 2024-12 |
|---|---|---|---|---|
| `ntl_pw_gini` | 0.841 | 0.793 | 0.771 | 0.711 |
| `ntl_pw_gini_lit` | 0.216 | 0.306 | 0.337 | 0.379 |
| `ntl_lpp_gini` | 0.932 | 0.871 | 0.802 | 0.760 |
| `ntl_nldi` | 0.770 | 0.630 | 0.627 | 0.397 |

Compare months within one era: the step between 2011-12 and 2013-12 is partly the change of sensor (§5).

## 5. What they cannot tell

- **Light is not income.** Light-per-person inequality has tracked survey-based local inequality in African
  countries (Weidmann and Theunissen 2021), net income inequality across countries and across the states of the
  United States (Mirza et al. 2021) and municipal income Ginis in Spain, better over time than across municipalities
  (Pérez-Sindín et al. 2025); the relations are significant but partial, and none of these studies covers Bolivia. Elvidge et al. (2012) present the NLDI as a measure of
  human development and of the distribution of lighting, not of income.
- **One pixel is one place.** People in the same pixel get the same light, so the inequality inside a pixel is
  invisible: every index is a lower bound, and it depends on the pixel size (15″ (about 464 m) here). Do not compare values across series
  with different pixels.
- **The people are those of 2024.** WorldPop 2024 weights every month, so the people and light-per-person indices
  move with light only, never with where people moved.
- **The sensor changes the shape.** The seam (2012-03 to 2012-04) changes how light is spread among
  pixels, not only its level: DMSP-OLS blurs light into dark neighbours and saturates in city centres, which
  understates spatial inequality (Zhang, Gibson and Deng 2023); VIIRS sees dimmer light. A link that rescales a unit's
  light leaves every index unchanged, so the reharmonization cannot fix this: compare months within one era.
- **January 2017.** The VIIRS input changed in January 2017 (`viirs_phase` marks it); the lit set and the
  dim pixels move with it.
- **Electrification.** Where many people live in dark pixels the full indices measure who has light (§4).
- **Few people, much light.** In the light-per-person view a pixel with a fraction of a person and some light gets a
  very high light per person; such pixels carry little weight, but they raise the top shares. Light where no one
  lives is left out.

## 6. How they are computed and checked

The engine is `pipelines/lib/inequality.py`, run with the zonal engine on every image of every month. An
independent implementation, `pipelines/lib/inequality_ref.py` (pandas, trapezoids, term-by-term sums), must give every statistic of every unit, department and
Bolivia within 1e-10, in every month (`pipelines/originals/check_zonal_monthly.py`); the Gini
of every zone of up to 1,500 observations must also equal the mean absolute difference over all its pairs of
observations, and the within and between parts must add up to the total within 1e-12. The candidates that were left
out (the area top-10 % share, the bottom-40 % share and the Palma ratio, the light-per-person CV, the Williamson
index between settlements) and why are in
`pipelines/originals/results/inequality_candidates.json` (DECISIONS D41).

## References

- Atkinson, A. B. (1970). On the measurement of inequality. *Journal of Economic Theory*. doi:10.1016/0022-0531(70)90039-6
- Bondarenko, M., Priyatikanto, R., et al. (2025). Constrained estimates of 2015–2030 total number of people per grid square, R2025A version v1. WorldPop, University of Southampton. doi:10.5258/SOTON/WP00839
- Düben, C. and Krause, M. (2021). Population, light, and the size distribution of cities. *Journal of Regional Science*. doi:10.1111/jors.12507
- Elvidge, C. D., Baugh, K., et al. (2012). The Night Light Development Index (NLDI): a spatially explicit measure of human development from satellite data. *Social Geography*. doi:10.5194/sg-7-23-2012
- Gabaix, X. and Ibragimov, R. (2011). Rank − 1/2: a simple way to improve the OLS estimation of tail exponents. *Journal of Business & Economic Statistics*. doi:10.1198/jbes.2009.06157
- Hoover, E. M. (1936). The measurement of industrial localization. *The Review of Economics and Statistics*. doi:10.2307/1927875
- Martorano, B., Perra, E. and Tiberti, M. (2026). Beyond data gaps: tracking spatial inequality in Africa via nighttime lights. *The Journal of Economic Inequality*. doi:10.1007/s10888-026-09736-6
- Mirza, M. U., Xu, C., et al. (2021). Global inequality remotely sensed. *Proceedings of the National Academy of Sciences*. doi:10.1073/pnas.1919913118
- Moran, P. A. P. (1950). Notes on continuous stochastic phenomena. *Biometrika*. doi:10.1093/biomet/37.1-2.17
- Pérez-Sindín, X. S., Wójcik, P. T., et al. (2025). Can nighttime lights serve as a proxy for economic inequality at the local administrative unit scale? Evidence from Spain. *PLoS ONE*. doi:10.1371/journal.pone.0319890
- Shorrocks, A. F. (1980). The class of additively decomposable inequality measures. *Econometrica*. doi:10.2307/1913126
- Small, C., Elvidge, C. D., et al. (2011). Spatial scaling of stable night lights. *Remote Sensing of Environment*. doi:10.1016/j.rse.2010.08.021
- Weidmann, N. B. and Theunissen, G. (2021). Estimating local inequality from nighttime lights. *Remote Sensing*. doi:10.3390/rs13224624
- Zhang, X., Gibson, J. K. and Deng, X. (2023). Remotely too equal: Popular DMSP night-time lights data understate spatial inequality. *Regional Science Policy & Practice*. doi:10.1111/rsp3.12716
