# Inequality within the units: VIIRS-like, reharmonized (NTL4Bolivia 2.2)

`viirs-like-reharmonized` · NTL4Bolivia 2.2 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · **INEQUALITY** · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · [REPLICATION](REPLICATION.md) · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

How unequal the light is **inside** each of the 343 units, from its pixels: 39 statistics per unit and
year and, in 2015–2024, 24 more in `data/panel.csv`, the same for the nine departments and Bolivia in `data/aggregates.csv`, and there, for
departments and Bolivia, the split of the Theil T and of the mean log deviation (MLD) into
the part within units and the part between them. They are new in 2.2, except the area Gini and CV
(`ntl_gini_rh`, `ntl_cv_rh`), which 2.0 carried in the original datasets only.
The 24 more are the statistics that weight by people again, with each year's WorldPop (columns
ending in `_tv_rh`, §1).
None of them was judged by the common evaluation, and light is not income: §5 says what they can and cannot tell.

## 1. Three ways to look at a unit's light

A unit is a set of 15″ (about 464 m) pixels. Its light can be spread over three different populations, and each gives a
different inequality:

| view | columns | observations, weight | the value of an observation | the question |
|---|---|---|---|---|
| area | `ntl_…` | the unit's land pixels (no permanent water, no salt flat), each once | its light (dark = 0) | how unevenly light covers the land |
| people | `ntl_pw_…` | the pixels with people, each weighted by its WorldPop 2024 people | its light: each person gets the light of the pixel they live in | how unequal the light people live under is |
| light per person | `ntl_lpp_…` | the pixels with people, weighted by their people | its light divided by its people: the pixel's light shared among its residents | how unequal light per person is: the measure the literature compares with income and wealth |

Most of a unit's land is dark, so the area view is high almost everywhere (the median `ntl_gini_rh` over
the units is 0.976 in 2024). The people and light-per-person views look
at people, the subject of most questions about inequality. The light-per-person view is the one of Elvidge et al.
(2012), Mirza et al. (2021), Weidmann and Theunissen (2021), Pérez-Sindín et al. (2025) and Martorano et al. (2026),
who compared it with income or wealth inequality where both exist (§5); Mirza et al. leave out the cells with no
detectable light, so their measure is closest to `ntl_lpp_gini_lit_rh`. Light on pixels where no one lives (roads,
mines, industry, airports) has no one to share it: the light-per-person view leaves it out, and
`share_light_nopop_rh` says how much that is.

The **Night Light Development Index** of Elvidge et al. (2012) is a concentration index of light against people.
The **spatial structure** of the lit land says how many separate lit places a unit has, how much of
its light and of its people the brightest holds, and how clustered its bright pixels are.

**Between settlements.** The pixel views weigh a town's hundred lit pixels against a village's one. The settlement
statistics compare the places themselves: a unit's settlements are its separate clusters of lit land (the clusters of
`n_clusters_lit_rh`), each with its light and its people, and `sett_…` measure how unequal they are, each once by
its light or, per resident, weighted by its people. This is how a system of towns is described (rank-size, primacy;
Small et al. 2011, Düben and Krause 2021).

**Yearly people.** WorldPop 2024 weights every year, so that the people statistics are comparable over all 33 years
and move with light only. In 2015–2024 each statistic that weights by people is also given with WorldPop of the same
year (columns ending in `_tv_rh`); in 2024 the two are equal.
The difference between them in a year is how much the movement of people since then matters.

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
| Atkinson (ε = 0.5) | 1 − (Σ w √k / W)² / μ | 0–1 | the bottom, mildly |
| Hoover | Σ w \|k − μ\| / (2 A): the share of the amount to move for equality | 0–1 | — |
| top 10 % (1 %) share | 1 − L(0.9) (1 − L(0.99)), with L linear inside a step | 0–1 | the top |
| … among the lit (`_lit`) | the Gini, the Theil T and the mean log deviation (GE(0): ln μ − Σ w ln k / W) of the lit observations only: light in the source image above 0.4 nW | 0–1; 0 up | inequality where there is light |

The statistics of this dataset (each column ends in `_rh`):

| column | view | label |
|---|---|---|
| `ntl_cv_rh` | area | Coefficient of variation |
| `ntl_gini_rh` | area | Concentration of light (Gini) |
| `ntl_theil_rh` | area | Theil T of land light |
| `ntl_atk05_rh` | area | Atkinson (0.5) of land light |
| `ntl_hoover_rh` | area | Hoover of land light |
| `ntl_top1_rh` | area | Top 1 % share of land light |
| `ntl_gini_lit_rh` | area | Gini of land light, lit only |
| `ntl_theil_lit_rh` | area | Theil T of land light, lit only |
| `ntl_mld_lit_rh` | area | MLD of land light, lit only |
| `ntl_pw_gini_rh` | people | Gini of light among people |
| `ntl_pw_cv_rh` | people | CV of light among people |
| `ntl_pw_theil_rh` | people | Theil T of light among people |
| `ntl_pw_atk05_rh` | people | Atkinson (0.5) of light among people |
| `ntl_pw_hoover_rh` | people | Hoover of light among people |
| `ntl_pw_top10_rh` | people | Top 10 % share of light among people |
| `ntl_pw_top1_rh` | people | Top 1 % share of light among people |
| `ntl_pw_gini_lit_rh` | people | Gini of light among people, lit only |
| `ntl_pw_theil_lit_rh` | people | Theil T of light among people, lit only |
| `ntl_pw_mld_lit_rh` | people | MLD of light among people, lit only |
| `ntl_lpp_gini_rh` | light per person | Gini of light per person |
| `ntl_lpp_theil_rh` | light per person | Theil T of light per person |
| `ntl_lpp_atk05_rh` | light per person | Atkinson (0.5) of light per person |
| `ntl_lpp_hoover_rh` | light per person | Hoover of light per person |
| `ntl_lpp_top10_rh` | light per person | Top 10 % share of light per person |
| `ntl_lpp_top1_rh` | light per person | Top 1 % share of light per person |
| `ntl_lpp_gini_lit_rh` | light per person | Gini of light per person, lit only |
| `ntl_lpp_theil_lit_rh` | light per person | Theil T of light per person, lit only |
| `ntl_lpp_mld_lit_rh` | light per person | MLD of light per person, lit only |
| `ntl_nldi_rh` | people against light | Night Light Development Index (NLDI) |
| `n_clusters_lit_rh` | spatial structure | Clusters of lit land |
| `primacy_light_rh` | spatial structure | Light in the brightest cluster |
| `primacy_pop_rh` | spatial structure | People in the brightest cluster |
| `moran_i_rh` | spatial structure | Spatial clustering of light (Moran's I) |
| `share_light_nopop_rh` | light per person | Light where no one lives |
| `sett_gini_rh` | between settlements | Inequality between settlements (Gini of their light) |
| `sett_theil_rh` | between settlements | Inequality between settlements (Theil T of their light) |
| `sett_pw_gini_rh` | between settlements | Light per person between settlements (Gini) |
| `sett_pw_theil_rh` | between settlements | Light per person between settlements (Theil T) |
| `sett_zipf_rh` | between settlements | Zipf exponent of the settlements' light |
| `ntl_pw_gini_tv_rh` | people | Gini of light among people, yearly people |
| `ntl_pw_cv_tv_rh` | people | CV of light among people, yearly people |
| `ntl_pw_theil_tv_rh` | people | Theil T of light among people, yearly people |
| `ntl_pw_atk05_tv_rh` | people | Atkinson (0.5) of light among people, yearly people |
| `ntl_pw_hoover_tv_rh` | people | Hoover of light among people, yearly people |
| `ntl_pw_top10_tv_rh` | people | Top 10 % share of light among people, yearly people |
| `ntl_pw_top1_tv_rh` | people | Top 1 % share of light among people, yearly people |
| `ntl_pw_gini_lit_tv_rh` | people | Gini of light among people, lit only, yearly people |
| `ntl_pw_theil_lit_tv_rh` | people | Theil T of light among people, lit only, yearly people |
| `ntl_pw_mld_lit_tv_rh` | people | MLD of light among people, lit only, yearly people |
| `ntl_lpp_gini_tv_rh` | light per person | Gini of light per person, yearly people |
| `ntl_lpp_theil_tv_rh` | light per person | Theil T of light per person, yearly people |
| `ntl_lpp_atk05_tv_rh` | light per person | Atkinson (0.5) of light per person, yearly people |
| `ntl_lpp_hoover_tv_rh` | light per person | Hoover of light per person, yearly people |
| `ntl_lpp_top10_tv_rh` | light per person | Top 10 % share of light per person, yearly people |
| `ntl_lpp_top1_tv_rh` | light per person | Top 1 % share of light per person, yearly people |
| `ntl_lpp_gini_lit_tv_rh` | light per person | Gini of light per person, lit only, yearly people |
| `ntl_lpp_theil_lit_tv_rh` | light per person | Theil T of light per person, lit only, yearly people |
| `ntl_lpp_mld_lit_tv_rh` | light per person | MLD of light per person, lit only, yearly people |
| `ntl_nldi_tv_rh` | people against light | Night Light Development Index (NLDI), yearly people |
| `share_light_nopop_tv_rh` | light per person | Light where no one lives, yearly people |
| `primacy_pop_tv_rh` | spatial structure | People in the brightest cluster, yearly people |
| `sett_pw_gini_tv_rh` | between settlements | Light per person between settlements (Gini), yearly people |
| `sett_pw_theil_tv_rh` | between settlements | Light per person between settlements (Theil T), yearly people |

The spatial statistics: lit land pixels that touch at a side or a corner form one **cluster** (inside the unit);
`n_clusters_lit_rh` counts them, `primacy_light_rh` is the brightest cluster's share of the lit light and
`primacy_pop_rh` the share of the unit's people who live in it (where clusters tie for brightest, as small
DMSP-like clusters can, since that light is whole numbers, the one of them with the most people); `moran_i_rh` is Moran's I (1950) of the light of
the land pixels, with a pixel's 8 neighbours inside the unit as its neighbours: near 1 when bright pixels sit
together, near 0 when light is scattered.

The settlement statistics, over the unit's settlements (its clusters of lit land), with L_c a settlement's light (the
sum over its pixels), P_c its people and n the number of settlements:

| column | observations, weight | value | definition |
|---|---|---|---|
| `sett_gini_rh`, `sett_theil_rh` | the settlements, each once | L_c | the Gini and the Theil T of the settlements' light (0 when all are equally bright) |
| `sett_pw_gini_rh`, `sett_pw_theil_rh` | the settlements with people, weighted by P_c | L_c / P_c | the Gini and the Theil T of light per person across the settlements; the people outside every settlement are left out |
| `sett_zipf_rh` | the settlements, n ≥ 5 | L_c | the Pareto exponent: minus the slope of the least-squares line of ln(rank − ½) on ln(L_c), the brightest ranked 1 (Gabaix and Ibragimov 2011) |

They are missing where a unit has fewer than two settlements (two with people for `sett_pw_…`; five for
`sett_zipf_rh`). A Pareto exponent of 1 is Zipf's law: the second brightest settlement has half the light of the
first, the third a third, and so on. Below 1, the brightest settlements hold more of the light than Zipf's law says (a
dominant centre); above 1, the light is spread more evenly among them. Its standard error is about the exponent times
√(2 / n) (Gabaix and Ibragimov 2011): with five settlements, about two thirds of the exponent.

The yearly-people statistics (2015–2024; missing in other years) are the people and light-per-person views, the NLDI,
`share_light_nopop`, `primacy_pop` and the settlements' light per person, computed as above with WorldPop of the same
year (R2025A, Bondarenko et al. 2025, put on the light grid the same way as 2024's):
`ntl_pw_gini_tv_rh`, `ntl_pw_cv_tv_rh`, `ntl_pw_theil_tv_rh`, `ntl_pw_atk05_tv_rh`, `ntl_pw_hoover_tv_rh`, `ntl_pw_top10_tv_rh`, `ntl_pw_top1_tv_rh`, `ntl_pw_gini_lit_tv_rh`, `ntl_pw_theil_lit_tv_rh`, `ntl_pw_mld_lit_tv_rh`, `ntl_lpp_gini_tv_rh`, `ntl_lpp_theil_tv_rh`, `ntl_lpp_atk05_tv_rh`, `ntl_lpp_hoover_tv_rh`, `ntl_lpp_top10_tv_rh`, `ntl_lpp_top1_tv_rh`, `ntl_lpp_gini_lit_tv_rh`, `ntl_lpp_theil_lit_tv_rh`, `ntl_lpp_mld_lit_tv_rh`, `ntl_nldi_tv_rh`, `share_light_nopop_tv_rh`, `primacy_pop_tv_rh`, `sett_pw_gini_tv_rh`, `sett_pw_theil_tv_rh`.


**Departments and Bolivia.** `data/aggregates.csv` holds every statistic computed over the zone's own pixels (the
Gini of a department is not an average of its units' Gini values) and, for each view, the Theil T and
the MLD of the lit split into a part within units and a part between them (Shorrocks 1980):
`<view>_theil_within_rh` + `<view>_theil_between_rh` = `<view>_theil_rh`, the units weighted by their
share of the zone's amount (the zone's land light in the area view, its light summed over its people in the people
view, the light of its populated pixels in the light-per-person view), and the same for
`<view>_mld_lit…`, the units weighted by their share of the zone's lit observations (lit land pixels, lit people).

## 3. Which statistic for which question

- **Who lives in the dark, and how far from the light?** The people view (`ntl_pw_gini_rh`, `ntl_pw_theil_rh`,
  …). Where many people live in dark pixels these indices mostly measure electrification (§4).
- **How unequal is the light where there is light?** The `_lit` versions: inequality among the lit pixels or people,
  whatever the share left dark.
- **An income-like inequality?** The light-per-person view, the one the literature compares with income (§5), with
  its caveats.
- **How unevenly is light spread over the land, and in how many places?** The area view and the spatial statistics.
- **One dominant town, or many comparable places?** The settlement statistics: `sett_gini_rh` and
  `sett_zipf_rh` for their light, `sett_pw_gini_rh` for their light per resident, with `primacy_light_rh`.
- **Does it matter that people moved?** In 2015–2024, a statistic's `_tv_rh` column against the fixed-weight one.
- **Is a department's inequality between its municipalities or inside them?** The `_within` and `_between` columns of
  `data/aggregates.csv`.
- **Changes over time:** within one era only (§5).

## 4. What the numbers show here

In 2024, the Theil T of Bolivia's light among people splits into
0.167 within units and
0.449 between them (total 0.616);
that of light per person splits into 0.455 within and
0.206 between (total 0.661).

**Electrification dominates the full indices.** Across the units in 2024, the rank correlation (Spearman) with the
share of people in lit pixels (`pop_share_lit`, of the original dataset) is
−0.92 for `ntl_pw_gini_rh`,
−0.95 for `ntl_lpp_gini_rh` and
−0.94 for `ntl_nldi_rh`, but
+0.16 for `ntl_pw_gini_lit_rh`. A unit
where few people have light has a high Gini because of who is in the dark; the `_lit` indices measure something else.

The median over the units:

| column | 1993 | 2011 | 2013 | 2024 |
|---|---|---|---|---|
| `ntl_pw_gini_rh` | 0.826 | 0.794 | 0.759 | 0.691 |
| `ntl_pw_gini_lit_rh` | 0.241 | 0.305 | 0.317 | 0.381 |
| `ntl_lpp_gini_rh` | 0.907 | 0.872 | 0.775 | 0.741 |
| `ntl_nldi_rh` | 0.741 | 0.626 | 0.590 | 0.338 |
| `ntl_lpp_gini_lit_rh` | 0.455 | 0.544 | 0.342 | 0.492 |
| `n_clusters_lit_rh` | 1 | 1 | 3 | 8 |
| `moran_i_rh` | 0.783 | 0.814 | 0.653 | 0.740 |
| `sett_gini_rh` | 0.487 | 0.500 | 0.609 | 0.671 |

Compare years within one era: the step between 2011 and 2013 is partly the change of sensor (§5).

## 5. What they cannot tell

- **Light is not income.** Light-per-person inequality has tracked survey-based local inequality in African
  countries (Weidmann and Theunissen 2021), net income inequality across countries and across the states of the
  United States (Mirza et al. 2021) and municipal income Ginis in Spain, better over time than across municipalities
  (Pérez-Sindín et al. 2025); the relations are significant but partial, and none of these studies covers Bolivia. Elvidge et al. (2012) present the NLDI as a measure of
  human development and of the distribution of lighting, not of income.
- **One pixel is one place.** People in the same pixel get the same light, so the inequality inside a pixel is
  invisible: every index is a lower bound, and it depends on the pixel size (15″ (about 464 m) here;
  30″ (about 928 m) in DMSP-like). Do not compare values across series
  with different pixels.
- **The people are those of 2024.** WorldPop 2024 weights every year, so the people and light-per-person indices
  move with light only, never with where people moved; the `_tv` columns use each year's WorldPop, but only
  in 2015–2024, and WorldPop's yearly maps are a model (with night lights among its inputs), not a count.
- **The sensor changes the shape.** The seam (2011 to 2013) changes how light is spread among
  pixels, not only its level: DMSP-OLS blurs light into dark neighbours and saturates in city centres, which
  understates spatial inequality (Zhang, Gibson and Deng 2023); VIIRS sees dimmer light. A link that rescales a unit's
  light leaves every index unchanged, so the reharmonization cannot fix this: compare years within one era.
- **January 2017.** The VIIRS input changed in January 2017 (`viirs_phase` marks it); the lit set and the
  dim pixels move with it.
- **Electrification.** Where many people live in dark pixels the full indices measure who has light (§4).
- **Few people, much light.** In the light-per-person view a pixel with a fraction of a person and some light gets a
  very high light per person; such pixels carry little weight, but they raise the top shares. Light where no one
  lives is left out.
- **Clusters depend on the threshold and the border.** A lit place is what is above the series' lit threshold; a
  settlement cut by a unit border counts in each unit. Two villages whose lit pixels touch are one settlement, and a
  town whose lit pixels are cut by a dark pixel is two: the settlement statistics depend on the pixel size and the
  sensor more than the others, and many units have too few settlements for them (missing).
- **Few settlements, noisy exponent.** `sett_zipf_rh` is estimated from as few as five settlements; read it as a
  rough description of the unit, not a test of Zipf's law.

## 6. In this reharmonized dataset

Every statistic is computed on this dataset's images: the area view and the spatial statistics
on the image of the link fitted on the plain mean, the people and light-per-person views, the settlements'
light per person and the NLDI on the image of the PW link. Which pixels are lit is read from the source image, because a link rescales light and does not change
what the sensor detected. Every index is unchanged when all of a unit's pixels are multiplied by one number, so
wherever this dataset's image is the source times one factor per unit, each unit's statistics equal those of
`viirs-like-original` (a gate of the build, `pipelines/reharmonize/assemble_rh.py`, checks it to 1e-10); they differ where the reharmonization is not one
factor per unit. The departments' and Bolivia's statistics differ wherever their units have different factors: each
unit's own index is unchanged, but the units' shares of the zone's light, which weight them in the part within units,
change, and so does the part between units.

## 7. How they are computed and checked

The engine is `pipelines/lib/inequality.py`, run with the zonal engine on every image of every year. An
independent implementation, `pipelines/lib/inequality_ref.py` (pandas, trapezoids, term-by-term sums, a
breadth-first search for the clusters and settlements, a convolution for Moran's I, a least-squares fit for the Pareto
exponent), must give every statistic of every unit, department and
Bolivia within 1e-10, in every year (`pipelines/originals/check_zonal.py`); the Gini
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
