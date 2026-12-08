"""The geometrics notebooks (07-15): NTL4Bolivia analysed with geometrics, one notebook per Learn article.

Imported by make_notebooks.py, which renders them with its md() / code() / header() helpers and checks them in CI
(--check). Each notebook replicates one article of the website's Learn tab (/learn/geometrics/<slug>/); the articles'
metadata, and the names of the notebook objects each article shows (figures, tables, facts), are in
geometrics_articles.json. scripts/build_geometrics.py executes the notebooks locally and exports those objects for the
site; CI never runs geometrics.

The articles' rules (decided with the project owner, 2026-12-08): the outcome statistic is the plain mean; the dataset
is chosen per article; municipalities with zero light are dropped only where a method needs positive values (logs,
Theil, beta and sigma convergence, convergence clubs), and the notebook says how many and which.
"""
from __future__ import annotations

GEOMETRICS = "0.2.5"

# ---------------------------------------------------------------------------------------------------------------------
# Cells shared by every notebook
# ---------------------------------------------------------------------------------------------------------------------

INSTALL = """
# Colab: install geometrics, pinned to the version the articles were run with (skipped where it is installed)
import importlib.util
import subprocess
import sys

if importlib.util.find_spec("geometrics") is None:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "geometrics[dynamics]==@@GM@@"])
"""

SETUP = """
import json
import os
import pathlib
import urllib.request
import warnings

import numpy as np
import pandas as pd
import geopandas as gpd
import geometrics as gm
from IPython.display import Markdown, display
from shapely.geometry import MultiPolygon
from shapely.geometry.polygon import orient

warnings.filterwarnings("ignore", category=FutureWarning)
print("geometrics", gm.__version__)

# The website's data folder; set NTL4B_BASE to read a local build instead
BASE = os.environ.get("NTL4B_BASE", "@@BASE@@")
CACHE = pathlib.Path("ntl4bolivia_data")


def fetch(path):
    \"\"\"Download a published file once and return its local path.\"\"\"
    local = CACHE / path
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(BASE + path, local)
    return local


def panel(dataset):
    \"\"\"A dataset's panel: 343 units x 33 years, one column per statistic. The codes are text.\"\"\"
    return pd.read_csv(fetch(f"{dataset}/data/panel.csv"), dtype={"geo_id": str, "ine_mun_id": str})


def clockwise(geom):
    \"\"\"Outer rings clockwise, holes counter-clockwise: the winding Plotly's maps (d3-geo) need; a few of the
    published polygons are wound the other way, and d3 would fill the whole globe around them.\"\"\"
    if geom.geom_type == "MultiPolygon":
        return MultiPolygon([orient(p, sign=-1.0) for p in geom.geoms])
    return orient(geom, sign=-1.0)


def units():
    \"\"\"The 343 units as geometrics wants them: the id, a readable name and the polygon (WGS84).\"\"\"
    b = gpd.read_file(fetch("@@BOUNDARIES@@"))
    b["geometry"] = b.geometry.map(clockwise)
    return gm.read_gdf(b[["geo_id", "mun_name", "geometry"]], entity="geo_id", entity_name="mun_name")


def declare(d):
    \"\"\"Tell geometrics which column is the unit and which the period (a pandas copy can lose it).\"\"\"
    return gm.set_panel(d, entity="geo_id", time="year", entity_name="mun_name")


def light(dataset, col):
    \"\"\"A long panel (one row per unit and year) of one statistic, with the unit's name and department.\"\"\"
    return declare(panel(dataset)[["geo_id", "mun_name", "dept", "year", col]].copy())


def keep(d, ids):
    \"\"\"The rows of some units only.\"\"\"
    return declare(d[d["geo_id"].isin(set(ids))].copy())


def names(ids, d):
    \"\"\"'Name (Department)' for a list of unit ids: how the notebooks report the units a method had to drop.\"\"\"
    n = d.drop_duplicates("geo_id").set_index("geo_id")
    return [f"{n.at[i, 'mun_name']} ({n.at[i, 'dept']})" for i in sorted(ids)]


gdf = units()
print(len(gdf), "units")
"""

FACTS_MD = """
## The numbers quoted in the article

Every number the article on the website quotes is computed here; the page reads them from this cell's output.
"""


def _facts(body: str) -> str:
    return body.strip("\n") + "\n\nprint(json.dumps(facts, indent=1, default=float, ensure_ascii=False))"


def about(slug: str) -> str:
    return f"""
**The article**: [@@GEO@@{slug}/](@@GEO@@{slug}/) · **All the geometrics articles**: [@@LEARN@@](@@LEARN@@) ·
**geometrics**: [quarcs-lab.github.io/geometrics](https://quarcs-lab.github.io/geometrics/) (version @@GM@@)

Part of [NTL4Bolivia @@VERSION@@](@@SITE@@): night light for Bolivia's 343 municipalities and indigenous territories,
1992–2024 (CC BY 4.0). The notebook reads the published files from the website; nothing to upload.
"""


def notebooks(md, code, header) -> dict[str, list[dict]]:
    """The nine notebooks' cells, keyed by file name."""

    def start(file, slug, title, lede):
        return [header(file, title, lede, about=about(slug)), code(INSTALL), code(SETUP)]

    def end(body):
        return [md(FACTS_MD), code(_facts(body))]

    out: dict[str, list[dict]] = {}

    # -----------------------------------------------------------------------------------------------------------------
    # 08 Spatial dependence
    # -----------------------------------------------------------------------------------------------------------------
    out["08_geometrics_spatial_dependence.ipynb"] = start(
        "08_geometrics_spatial_dependence.ipynb", "spatial-dependence",
        "Spatial dependence: where Bolivia's night light clusters",
        "Maps, spatial weights, global Moran's I year by year, local clusters (LISA) and a space-time heatmap of the "
        "plain mean of `@@VR@@`, for all 343 units, 1992–2024.",
    ) + [
        md("""
## The data

The plain mean radiance of each unit (`ntl_mean_rh`, nW/cm²/sr) in `@@VR@@`: the 1992–2012 images are put on the
scale of the 2013–2024 ones, so the 33 years read as one series. Zeros are kept: a unit with no detected light is a
legitimate value for a map, a Moran's I or a LISA.
"""),
        code("""
VAR = "ntl_mean_rh"
df = light("@@VR@@", VAR)
gm.set_labels(df, {VAR: "Mean radiance (nW/cm²/sr)"})
dark = df.loc[df[VAR] <= 0]
print(df.shape, "| unit-years with zero light:", len(dark), "| units dark in 2024:", (dark["year"] == 2024).sum())
df.head()
"""),
        md("""
## The map

Radiance is extremely skewed: a few cities hold most of the light. Quantile classes show the whole distribution.
"""),
        code("""
choro = gm.explore_choropleth_map(df, VAR, gdf=gdf, period=2024, scheme="quantiles", k=5, tiles=None,
                                  title="Mean radiance, 2024 (quintiles)")
y24 = df[df["year"] == 2024].set_index("geo_id")
jenks = gm.explore_choropleth_map(df, VAR, gdf=gdf, period=2024, tiles=None)   # natural breaks, for comparison
jenks_bottom = int((y24[VAR] <= jenks.bins[0]).sum())
top5 = y24.sort_values(VAR, ascending=False).head(5)
print("Fisher-Jenks: units in the lowest of 5 classes:", jenks_bottom)
print("Brightest in 2024:", names(top5.index, df))
choro.fig
"""),
        md("""
## Who is a neighbour?

Queen contiguity (units sharing a border or a corner), row-standardized; geometrics attaches any unit without a
neighbour to its nearest one. Six nearest neighbours (k = 6) is the alternative we check against.
"""),
        code("""
w_queen = gm.make_weights(gdf, method="queen")
w_knn = gm.make_weights(gdf, method="knn", k=6)
# the graph map draws every polygon: simplify a copy for drawing, as geometrics' other maps do (W keeps the full one)
draw = gdf.to_crs(gdf.estimate_utm_crs())
draw["geometry"] = draw.simplify(max(draw.total_bounds[2:] - draw.total_bounds[:2]) / 2000)
conn = gm.explore_connectivity_map(draw.to_crs(4326), w=w_queen, entity="geo_id", tiles=None,
                                   title="Queen contiguity: 343 units")
attached = w_queen.geometrics_meta["islands_attached"]
print(conn.w_spec, "| attached:", names(attached, df))
conn.fig
"""),
        md("""
## Global Moran's I

$I = \\frac{n}{S_0} \\frac{\\sum_i \\sum_j w_{ij} z_i z_j}{\\sum_i z_i^2}$, with $z$ the deviations from the mean and
inference by 999 random permutations.
"""),
        code("""
moran = gm.explore_moran_plot(df, VAR, gdf=gdf, w=w_queen, period=2024, title="Moran scatterplot, 2024 (queen)")
moran_knn = gm.explore_moran_plot(df, VAR, gdf=gdf, w=w_knn, period=2024)
print(f"queen: I = {moran.moran_i:.3f} (p = {moran.p_sim:.3f}); knn6: I = {moran_knn.moran_i:.3f} (p = {moran_knn.p_sim:.3f})")
moran.fig
"""),
        md("""
The levels are dominated by a few bright cities. On the log scale the dependence is much stronger, but a log needs
positive values, so the units with no light in 2024 are dropped for this check only.
"""),
        code("""
lit24 = df.loc[(df["year"] == 2024) & (df[VAR] > 0), "geo_id"]
dropped_log = sorted(set(df["geo_id"]) - set(lit24))
d24 = keep(df[df["year"] == 2024], lit24)
d24["ln_ntl"] = np.log(d24[VAR])
moran_log = gm.explore_moran_plot(d24, "ln_ntl", gdf=gdf, w=w_queen)
print(f"log, {len(lit24)} lit units: I = {moran_log.moran_i:.3f} (p = {moran_log.p_sim:.3f}); dropped:", names(dropped_log, df))
"""),
        md("""
## Moran's I, year by year
"""),
        code("""
mt = gm.explore_moran_over_time(df, VAR, gdf=gdf, w=w_queen, title="Global Moran's I, 1992–2024 (queen)")
display(Markdown(mt.interpret()))
mt.fig
"""),
        md("""
## Local clusters (LISA), 2024

Local Moran's $I_i = z_i \\sum_j w_{ij} z_j$ (Anselin 1995), 999 permutations, 5 % level; then the same with the
false discovery rate (FDR) correction for 343 simultaneous tests.
"""),
        code("""
lisa = gm.explore_lisa_cluster_map(df, VAR, gdf=gdf, w=w_queen, period=2024, tiles=None,
                                   title="LISA clusters, 2024 (queen, 5 %)")
lisa_fdr = gm.explore_lisa_cluster_map(df, VAR, gdf=gdf, w=w_queen, period=2024, tiles=None, adjust="fdr")
order = ["High-High", "Low-Low", "High-Low", "Low-High", "Not significant"]
lisa_counts = pd.DataFrame({
    "cluster": order,
    "p < 0.05": [int((lisa.df["cluster"] == c).sum()) for c in order],
    "FDR": [int((lisa_fdr.df["cluster"] == c).sum()) for c in order],
})
hh = lisa.df.loc[lisa.df["cluster"] == "High-High", "entity"]
print("High-High:", names(hh, df))
# Santa Cruz de la Sierra, the largest city: its class, and how bright its neighbours are
scz = y24.index[y24["mun_name"] == "Santa Cruz de la Sierra"][0]
scz_row = lisa.df.set_index("entity").loc[scz]
scz_nbrs = list(w_queen.neighbors[scz])
print("Santa Cruz de la Sierra:", scz_row["cluster"], "| own light", round(y24.at[scz, VAR], 1),
      "| neighbours' mean", round(y24.loc[scz_nbrs, VAR].mean(), 2), "| neighbours:", names(scz_nbrs, df))
display(lisa_counts)
lisa.fig
"""),
        md("""
## Space and time together

Rows are the 343 units from north (top) to south; columns are the years.
"""),
        code("""
heat = gm.explore_spacetime_heatmap(df, VAR, gdf=gdf, sort_by="north_south",
                                    title="Mean radiance by unit and year (north to south)")
wide = df.pivot(index="geo_id", columns="year", values=VAR)
rank_rho = wide[1992].rank().corr(wide[2024].rank())
print(f"Spearman rank correlation 1992 vs 2024: {rank_rho:.3f}")
heat.fig
"""),
    ] + end("""
facts = {
    "n_units": len(gdf),
    "zero_unit_years": len(dark),
    "dark_2024": int((dark["year"] == 2024).sum()),
    "bottom_quintile_max": float(choro.bins[0]),
    "jenks_bottom": jenks_bottom,
    "top5": "; ".join(names(top5.index, df)),
    "scz_cluster": scz_row["cluster"], "scz_light": float(y24.at[scz, VAR]),
    "scz_nbr_mean": float(y24.loc[scz_nbrs, VAR].mean()), "scz_n_nbrs": len(scz_nbrs),
    "scz_nbrs": "; ".join(names(scz_nbrs, df)),
    "mean_neighbors": conn.mean_neighbors, "min_neighbors": conn.min_neighbors, "max_neighbors": conn.max_neighbors,
    "pct_nonzero": conn.pct_nonzero,
    "island": "; ".join(names(attached, df)),
    "moran_2024": moran.moran_i, "moran_2024_p": moran.p_sim, "moran_2024_z": moran.z_sim,
    "moran_2024_knn": moran_knn.moran_i, "moran_2024_knn_p": moran_knn.p_sim,
    "moran_log": moran_log.moran_i, "moran_log_p": moran_log.p_sim, "n_log": len(lit24),
    "dropped_log": "; ".join(names(dropped_log, df)),
    "moran_1992": float(mt.df["moran_i"].iloc[0]), "moran_last": float(mt.df["moran_i"].iloc[-1]),
    "moran_2012": float(mt.df.set_index("period").at[2012, "moran_i"]),
    "moran_2013": float(mt.df.set_index("period").at[2013, "moran_i"]),
    "moran_min": float(mt.df["moran_i"].min()), "moran_min_year": int(mt.df.loc[mt.df["moran_i"].idxmin(), "period"]),
    "moran_max": float(mt.df["moran_i"].max()), "moran_max_year": int(mt.df.loc[mt.df["moran_i"].idxmax(), "period"]),
    "moran_sig_years": int((mt.df["p_sim"] < 0.05).sum()), "n_years": len(mt.df),
    "lisa_hh": int(lisa.n_hh), "lisa_ll": int(lisa.n_ll), "lisa_hl": int(lisa.n_hl), "lisa_lh": int(lisa.n_lh),
    "lisa_ns": int(lisa.n_ns),
    "lisa_fdr_hh": int((lisa_fdr.df["cluster"] == "High-High").sum()),
    "lisa_fdr_ll": int((lisa_fdr.df["cluster"] == "Low-Low").sum()),
    "lisa_hh_names": "; ".join(names(hh, df)),
    "rank_rho": rank_rho,
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # 09 Beta and sigma convergence
    # -----------------------------------------------------------------------------------------------------------------
    out["09_geometrics_beta_sigma_convergence.ipynb"] = start(
        "09_geometrics_beta_sigma_convergence.ipynb", "beta-sigma-convergence",
        "Beta and sigma convergence of municipal night light",
        "Do dim municipalities brighten faster than bright ones (β-convergence), and does the spread of light narrow "
        "(σ-convergence)? `@@VR@@` 1992–2024, with spatial models and a check within the VIIRS era.",
    ) + [
        md("""
## The sample

Growth rates are log differences, so a unit needs light at both ends of the window: the units dark in 1992 or in
2024 are dropped (and named). σ-convergence compares the whole cross-section year by year, so it uses the units lit in
every year.
"""),
        code("""
VAR = "ntl_mean_rh"
df = light("@@VR@@", VAR)
wide = df.pivot(index="geo_id", columns="year", values=VAR)
lit_ends = wide.index[(wide[1992] > 0) & (wide[2024] > 0)]
lit_all = wide.index[(wide > 0).all(axis=1)]
drop_ends = sorted(set(wide.index) - set(lit_ends))
print(len(lit_ends), "units lit in 1992 and 2024; dropped", len(drop_ends), ":", names(drop_ends, df))
print(len(lit_all), "units lit in every year")
dE = keep(df, lit_ends)
dA = keep(df, lit_all)
w_queen = gm.make_weights(gdf, method="queen")
"""),
        md("""
## Absolute β-convergence

$\\frac{1}{T}\\ln\\frac{y_{i,T}}{y_{i,0}} = \\alpha + \\beta \\ln y_{i,0} + \\varepsilon_i$; $\\beta < 0$ is
convergence, with speed $\\lambda = -\\ln(1 + \\beta T)/T$ and half-life $\\ln 2/\\lambda$ (Barro and Sala-i-Martin 1992).
"""),
        code("""
ols = gm.analyze_beta_convergence(dE, VAR, start=1992, end=2024, model="ols", gdf=gdf, tiles=None,
                                  title="Annual growth 1992–2024 vs initial light (log)")
display(Markdown(ols.interpret()))
ols.fig
"""),
        code("""
ols.fig_map
"""),
        md("""
## Spatial β-convergence

The growth of a unit may depend on its neighbours' growth (SAR), on their initial light (SLX) or on spatially
correlated shocks (SEM); the spatial Durbin model (SDM) nests the lag and the cross-regressive terms and splits the
association into a direct and an indirect (spillover) part (LeSage and Pace 2009).
"""),
        code("""
fits = {m.upper(): gm.analyze_beta_convergence(dE, VAR, start=1992, end=2024, model=m, gdf=gdf, w=w_queen)
        for m in ["sar", "sem", "sdm"]}
cmp = gm.compare_beta_convergence({"OLS": ols, **fits}, include_ols=False,
                                  title="β-convergence: total association by model (queen)")
keep_cols = {"column": "model", "direct": "direct", "se_direct": "se (direct)", "indirect": "indirect",
             "se_indirect": "se (indirect)", "total": "total", "se_total": "se (total)", "rho": "rho", "lam": "lambda",
             "r2": "(pseudo) R2", "aic": "AIC", "half_life": "half-life (years)"}
beta_table = cmp.summary[list(keep_cols)].rename(columns=keep_cols)
display(beta_table)
sdm = fits["SDM"]
display(Markdown(sdm.interpret()))
cmp.fig
"""),
        md("""
## Within the VIIRS era only

The reharmonization links two satellite eras; a check that never crosses the seam uses `@@VO@@` for 2013–2024 only.
"""),
        code("""
vo = light("@@VO@@", "ntl_mean")
wv = vo.pivot(index="geo_id", columns="year", values="ntl_mean")
lit_v = wv.index[(wv[2013] > 0) & (wv[2024] > 0)]
drop_v = sorted(set(wv.index) - set(lit_v))
dV = keep(vo, lit_v)
ols_v = gm.analyze_beta_convergence(dV, "ntl_mean", start=2013, end=2024, model="ols")
sdm_v = gm.analyze_beta_convergence(dV, "ntl_mean", start=2013, end=2024, model="sdm", gdf=gdf, w=w_queen)
print(len(lit_v), "units; dropped", len(drop_v), ":", names(drop_v, vo))
print(f"OLS beta {ols_v.beta_total:.4f} (se {ols_v.se_total:.4f}); SDM total {sdm_v.beta_total:.4f} (se {sdm_v.se_total:.4f})")
"""),
        md("""
## σ-convergence

The standard deviation of log light across units, year by year, with a linear trend test (and the Gini and the
coefficient of variation of the levels as checks).
"""),
        code("""
sig = gm.analyze_sigma_convergence(dA, VAR, method="trend", title="Dispersion of log light, 1992–2024")
display(Markdown(sig.interpret()))
sig.fig
"""),
        code("""
dV_all = keep(vo[vo["year"] >= 2013], wv.index[(wv.loc[:, 2013:2024] > 0).all(axis=1)])
sig_v = gm.analyze_sigma_convergence(dV_all, "ntl_mean", method="trend")
print(f"VIIRS era 2013–2024: slope {sig_v.std_slope:.4f} (p = {sig_v.std_pvalue:.3f}), {dV_all['geo_id'].nunique()} units")
"""),
    ] + end("""
facts = {
    "n_ends": len(lit_ends), "n_drop_ends": len(drop_ends), "drop_ends": "; ".join(names(drop_ends, df)),
    "n_all": len(lit_all), "n_drop_all": len(wide) - len(lit_all),
    "ols_beta": ols.beta_total, "ols_se": ols.se_total, "ols_r2": ols.r2, "ols_speed": ols.speed,
    "ols_half_life": ols.half_life,
    "sar_total": fits["SAR"].beta_total, "sar_rho": fits["SAR"].rho,
    "sem_beta": fits["SEM"].beta_total, "sem_lambda": fits["SEM"].lam,
    "sdm_direct": sdm.beta_direct, "sdm_direct_se": sdm.se_direct,
    "sdm_indirect": sdm.beta_indirect, "sdm_indirect_se": sdm.se_indirect,
    "sdm_total": sdm.beta_total, "sdm_total_se": sdm.se_total, "sdm_rho": sdm.rho, "sdm_half_life": sdm.half_life,
    "v_n": len(lit_v), "v_drop": len(drop_v), "v_ols_beta": ols_v.beta_total, "v_ols_se": ols_v.se_total,
    "v_ols_half_life": ols_v.half_life, "v_sdm_total": sdm_v.beta_total, "v_sdm_total_se": sdm_v.se_total,
    "v_sdm_direct": sdm_v.beta_direct, "v_sdm_indirect": sdm_v.beta_indirect,
    "sigma_slope": sig.std_slope, "sigma_p": sig.std_pvalue,
    "sigma_start": float(sig.df["std"].iloc[0]), "sigma_end": float(sig.df["std"].iloc[-1]),
    "gini_slope": sig.gini_slope, "gini_p": sig.gini_pvalue, "cv_slope": sig.cv_slope, "cv_p": sig.cv_pvalue,
    "v_sigma_slope": sig_v.std_slope, "v_sigma_p": sig_v.std_pvalue,
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # 10 Convergence clubs
    # -----------------------------------------------------------------------------------------------------------------
    out["10_geometrics_convergence_clubs.ipynb"] = start(
        "10_geometrics_convergence_clubs.ipynb", "convergence-clubs",
        "Convergence clubs: Phillips and Sul's log(t) test on municipal light",
        "Is Bolivia's night light heading to one common path, or to several? The log(t) test and club clustering of "
        "Phillips and Sul (2007, 2009) on `@@VR@@`, 1992–2024.",
    ) + [
        md("""
## The sample

The test works on the log of light over a balanced panel, so it uses the units lit in every year from 1992 to 2024;
the others are dropped and named.
"""),
        code("""
VAR = "ntl_mean_rh"
df = light("@@VR@@", VAR)
wide = df.pivot(index="geo_id", columns="year", values=VAR)
lit_all = wide.index[(wide > 0).all(axis=1)]
dropped = sorted(set(wide.index) - set(lit_all))
print(len(lit_all), "units lit in every year; dropped", len(dropped), ":", names(dropped, df))
d = keep(df, lit_all)
d["ln_ntl"] = np.log(d[VAR])
d = declare(d)
gm.set_labels(d, {"ln_ntl": "Log mean radiance"})
"""),
        md("""
## The log(t) test and the clubs

With $h_{it} = \\ln y_{it} / \\frac{1}{N}\\sum_j \\ln y_{jt}$ (the relative transition path, after a
Hodrick-Prescott filter, λ = 400) and $H_t = \\frac{1}{N}\\sum_i (h_{it}-1)^2$, the regression
$\\ln(H_1/H_t) - 2\\ln\\ln t = a + b \\ln t + u_t$ on the last 70 % of the periods tests convergence: a one-sided
$t_b < -1.65$ rejects it. The clustering algorithm then looks for subgroups that do pass the test, and merges
clubs that converge together.
"""),
        code("""
clubs = gm.analyze_convergence_clubs(d, "ln_ntl", gdf=gdf, tiles=None, title="Convergence clubs, 1992–2024")
display(Markdown(clubs.interpret()))
display(clubs.summary)
clubs.fig_map
"""),
        code("""
clubs.fig_paths
"""),
        code("""
clubs.fig_clubs
"""),
        md("""
## Who is in which club?
"""),
        code("""
m = clubs.membership[["entity", "club"]].rename(columns={"entity": "geo_id"})
info = df[df["year"] == 2024].set_index("geo_id")[["mun_name", "dept", VAR]]
m = m.join(info, on="geo_id")
club_table = (m.groupby("club")
               .agg(units=("geo_id", "size"), median_light_2024=(VAR, "median"),
                    brightest=("mun_name", lambda s: ", ".join(m.loc[s.index].sort_values(VAR, ascending=False)["mun_name"].head(3))))
               .reset_index())
club_table["club"] = club_table["club"].map(lambda c: "divergent" if c == 0 else f"Club {c}")
club_by_dept = pd.crosstab(m["dept"], m["club"].map(lambda c: "divergent" if c == 0 else f"Club {c}"))
display(club_table)
display(club_by_dept)
"""),
        md("""
## Within the VIIRS era only

The same test on `@@VO@@`, 2013–2024 (12 years, no seam crossed), for the units lit in every one of those years.
"""),
        code("""
vo = light("@@VO@@", "ntl_mean")
vo = vo[vo["year"] >= 2013]
wv = vo.pivot(index="geo_id", columns="year", values="ntl_mean")
lit_v = wv.index[(wv > 0).all(axis=1)]
dv = keep(vo, lit_v)
dv["ln_ntl"] = np.log(dv["ntl_mean"])
clubs_v = gm.analyze_convergence_clubs(declare(dv), "ln_ntl")
print(len(lit_v), "units;", clubs_v.n_clubs, "clubs; global t =", round(clubs_v.global_tstat, 2))
label = lambda r: r.membership.set_index("entity")["club_label"]
same = pd.crosstab(label(clubs).rename("1992–2024"), label(clubs_v).rename("2013–2024"))
display(same)
"""),
    ] + end("""
sizes = m["club"].value_counts().sort_index()
facts = {
    "n_units": len(lit_all), "n_dropped": len(dropped), "dropped": "; ".join(names(dropped, df)),
    "global_t": clubs.global_tstat, "global_b": clubs.global_beta, "n_clubs": int(clubs.n_clubs),
    "n_divergent": int(clubs.n_divergent),
    "club_sizes": ", ".join(f"{('divergent' if c == 0 else 'Club ' + str(c))}: {n}" for c, n in sizes.items()),
    "club1_n": int(sizes.get(1, 0)), "club1_top": club_table.loc[club_table["club"] == "Club 1", "brightest"].iloc[0],
    "club1_members": "; ".join(names(m.loc[m["club"] == 1, "geo_id"], df)),
    "largest_club": f"Club {int(sizes.drop(0, errors='ignore').idxmax())}",
    "largest_club_n": int(sizes.drop(0, errors="ignore").max()),
    "v_n": len(lit_v), "v_clubs": int(clubs_v.n_clubs), "v_global_t": clubs_v.global_tstat,
    "v_divergent": int(clubs_v.n_divergent),
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # 11 Distribution dynamics
    # -----------------------------------------------------------------------------------------------------------------
    out["11_geometrics_distribution_dynamics.ipynb"] = start(
        "11_geometrics_distribution_dynamics.ipynb", "distribution-dynamics",
        "Distribution dynamics: how municipalities move within Bolivia's distribution of light",
        "Densities over time, a Markov chain of relative light, and a spatial Markov chain that conditions on the "
        "neighbours, for all 343 units of `@@VR@@`, 1992–2024.",
    ) + [
        md("""
## Relative light

Each unit's light divided by the year's cross-sectional mean (1 = the national average of units). Zeros are kept: a
dark unit sits at 0.
"""),
        code("""
VAR = "ntl_mean_rh"
df = light("@@VR@@", VAR)
w_queen = gm.make_weights(gdf, method="queen")
dist = gm.explore_distribution_over_time(df, VAR, relative=True, periods=[1992, 2000, 2008, 2016, 2024],
                                         title="Relative light: densities, 1992–2024")
display(Markdown(dist.interpret()))
dist.fig
"""),
        md("""
## A Markov chain of relative light

Five classes of relative light, with **pooled** bounds (the same thresholds in every year). With per-year quantile
classes the long-run distribution is uniform by construction; pooled classes let it say where the system is heading.
$P_{ij}$ is the probability of moving from class $i$ to class $j$ in one year; the ergodic vector $\\pi = \\pi P$ is the
distribution the chain would settle in.
"""),
        code("""
mk = gm.analyze_markov_transitions(df, VAR, k=5, relative=True, per_period=False,
                                   title="Transition probabilities, relative light (pooled quintiles)")
P = mk.p.copy()
P["steady state"] = mk.steady_state
P["sojourn (years)"] = mk.sojourn
initial = mk.df[mk.df["year"] == 1992]["state"].value_counts(normalize=True).reindex(mk.states).fillna(0)
final = mk.df[mk.df["year"] == 2024]["state"].value_counts(normalize=True).reindex(mk.states).fillna(0)
shares = pd.DataFrame({"1992": initial, "2024": final, "steady state": mk.steady_state})
display(P.round(3))
display(shares.round(3))
display(Markdown(mk.interpret()))
mk.fig
"""),
        md("""
## Does the neighbourhood matter? Spatial Markov

The same chain, one matrix per class of the neighbours' (spatially lagged) relative light (Rey 2001). The likelihood
ratio and Q tests compare the conditional matrices with the pooled one: rejecting means that where a unit goes depends
on where its neighbours are.
"""),
        code("""
smk = gm.analyze_spatial_markov(df, VAR, gdf=gdf, w=w_queen, k=5, relative=True,
                                title="Spatial Markov: transitions by the neighbours' class")
smk_tests = pd.DataFrame({"test": ["likelihood ratio", "Q"], "statistic": [smk.lr_stat, smk.q_stat],
                          "df": [smk.dof, smk.dof], "p": [smk.lr_p, smk.q_p]})
up_poor = float(smk.p_conditional[0].iloc[0, 1]) if hasattr(smk.p_conditional[0], "iloc") else float(smk.p_conditional[0][0][1])
up_rich = float(smk.p_conditional[-1].iloc[0, 1]) if hasattr(smk.p_conditional[-1], "iloc") else float(smk.p_conditional[-1][0][1])
print(f"P(Q1 -> Q2): dim neighbours {up_poor:.3f}, bright neighbours {up_rich:.3f}")
display(smk_tests)
display(Markdown(smk.interpret()))
smk.fig
"""),
        md("""
## Two eras

The same chain on 1992–2012 and on 2013–2024 separately, to see whether mobility changed when the satellite changed;
the reharmonized data put both on one scale, and the classes are recomputed within each era.
"""),
        code("""
eras = {}
for label, (a, b) in {"1992–2012": (1992, 2012), "2013–2024": (2013, 2024)}.items():
    r = gm.analyze_markov_transitions(declare(df[df["year"].between(a, b)].copy()), VAR, k=5, relative=True,
                                      per_period=False)
    eras[label] = {"Shorrocks": r.shorrocks, "Prais": r.prais, "Bartholomew": r.bartholomew,
                   "mean stay probability": float(np.diag(r.p).mean()), "transitions": r.n_transitions}
era_table = pd.DataFrame(eras).T.reset_index().rename(columns={"index": "era"})
display(era_table)
"""),
    ] + end("""
facts = {
    "n_units": df["geo_id"].nunique(), "n_transitions": int(mk.n_transitions),
    "shorrocks": mk.shorrocks, "prais": mk.prais, "bartholomew": mk.bartholomew,
    "stay_mean": float(np.diag(mk.p).mean()), "stay_q1": float(mk.p.iloc[0, 0]), "stay_q5": float(mk.p.iloc[-1, -1]),
    "sojourn_q5": float(mk.sojourn.iloc[-1]), "sojourn_q1": float(mk.sojourn.iloc[0]),
    "ss_q1": float(mk.steady_state.iloc[0]), "ss_q5": float(mk.steady_state.iloc[-1]),
    "share_q1_1992": float(initial.iloc[0]), "share_q1_2024": float(final.iloc[0]),
    "share_q5_1992": float(initial.iloc[-1]), "share_q5_2024": float(final.iloc[-1]),
    "lr": smk.lr_stat, "lr_p": smk.lr_p, "q": smk.q_stat, "q_p": smk.q_p, "dof": int(smk.dof),
    "up_poor": up_poor, "up_rich": up_rich,
    "era1_shorrocks": eras["1992–2012"]["Shorrocks"], "era2_shorrocks": eras["2013–2024"]["Shorrocks"],
    "era1_stay": eras["1992–2012"]["mean stay probability"], "era2_stay": eras["2013–2024"]["mean stay probability"],
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # 12 Regional inequality
    # -----------------------------------------------------------------------------------------------------------------
    out["12_geometrics_regional_inequality.ipynb"] = start(
        "12_geometrics_regional_inequality.ipynb", "regional-inequality",
        "Regional inequality of night light: Gini, Theil and the departments",
        "Inequality of light between Bolivia's municipalities, 1992–2024: the Gini, the Theil index and the coefficient "
        "of variation with a trend test, the spatial Gini, and the Theil split between and within the nine "
        "departments, on `@@VR@@`.",
    ) + [
        md("""
## The sample

The Theil index takes logs, so the main sample is the units lit in every year (a balanced panel); the Gini and the
coefficient of variation are also computed on all 343 units as a check.
"""),
        code("""
VAR = "ntl_mean_rh"
df = light("@@VR@@", VAR)
wide = df.pivot(index="geo_id", columns="year", values=VAR)
lit_all = wide.index[(wide > 0).all(axis=1)]
dropped = sorted(set(wide.index) - set(lit_all))
print(len(lit_all), "units lit in every year; dropped", len(dropped), ":", names(dropped, df))
d = keep(df, lit_all)
w_queen = gm.make_weights(gdf, method="queen")
"""),
        md("""
## Three measures, one trend test

$G = \\frac{\\sum_i\\sum_j |y_i-y_j|}{2n^2\\bar y}$, $T = \\frac{1}{n}\\sum_i \\frac{y_i}{\\bar y}\\ln\\frac{y_i}{\\bar y}$,
$CV = s/\\bar y$; the trend test regresses the log of each measure on time. The spatial Gini (Rey and Smith 2013) splits
the Gini into the part between neighbours and the part between non-neighbours, with a permutation p-value.
"""),
        code("""
ineq = gm.analyze_inequality_over_time(d, VAR, measures=("gini", "theil", "cv"), gdf=gdf, w=w_queen,
                                       title="Inequality of light between units, 1992–2024")
trend = ineq.summary
display(trend)
display(Markdown(ineq.interpret()))
ineq.fig
"""),
        code("""
ineq_all = gm.analyze_inequality_over_time(df, VAR, measures=("gini", "cv"))
display(ineq_all.summary)
"""),
        md("""
## Between and within departments

$T = T_{between} + T_{within}$: the between part is the Theil index of the department means (weighted by their
share of light), the within part the light-weighted average of the Theil indexes inside each department. The
permutation test reshuffles units across departments (99 draws).
"""),
        code("""
theil = gm.analyze_theil_decomposition(d, VAR, "dept", permutations=99,
                                       title="Theil index: between and within the nine departments")
theil_years = theil.df[theil.df["time"].isin([1992, 2000, 2008, 2012, 2016, 2020, 2024])]
display(theil_years)
display(Markdown(theil.interpret()))
theil.fig
"""),
    ] + end("""
g, t = ineq.df.set_index("time"), theil.df.set_index("time")
gall = ineq_all.df.set_index("time")
tr = trend.set_index("measure")
facts = {
    "n_units": len(lit_all), "n_dropped": len(dropped), "dropped": "; ".join(names(dropped, df)),
    "gini_1992": g.at[1992, "gini"], "gini_2024": g.at[2024, "gini"],
    "theil_1992": g.at[1992, "theil"], "theil_2024": g.at[2024, "theil"],
    "cv_1992": g.at[1992, "cv"], "cv_2024": g.at[2024, "cv"],
    "gini_slope": tr.at["gini", "slope"], "gini_p": tr.at["gini", "pvalue"],
    "theil_slope": tr.at["theil", "slope"], "theil_p": tr.at["theil", "pvalue"],
    "cv_slope": tr.at["cv", "slope"], "cv_p": tr.at["cv", "pvalue"],
    "sgini_2024": g.at[2024, "gini_spatial"], "sgini_2024_p": g.at[2024, "gini_spatial_p"],
    "sgini_sig_years": int((g["gini_spatial_p"] < 0.05).sum()),
    "gini_all_1992": gall.at[1992, "gini"], "gini_all_2024": gall.at[2024, "gini"],
    "gini_all_slope": ineq_all.summary.set_index("measure").at["gini", "slope"],
    "gini_all_p": ineq_all.summary.set_index("measure").at["gini", "pvalue"],
    "between_1992": t.at[1992, "between"], "between_2024": t.at[2024, "between"],
    "within_2024": t.at[2024, "within"],
    "between_share_1992": t.at[1992, "between_share"], "between_share_2024": t.at[2024, "between_share"],
    "between_share_min": t["between_share"].min(), "between_share_max": t["between_share"].max(),
    "p_between_2024": t.at[2024, "p_between"],
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # Shared data for 13-15: the SDSN Sustainable Development Index and light averaged around its two years
    # -----------------------------------------------------------------------------------------------------------------
    ids_data = """
VAR = "ntl_mean_rh"
df = light("@@VR@@", VAR)
atlas = pd.read_csv(fetch("shared/bolivia343_sdsn_atlas_benchmarks.csv"), dtype={"geo_id": str, "ine_mun_id": str})
ids = atlas[atlas["indicator"] == "index_sdg"].pivot(index="geo_id", columns="atlas_year", values="value")
print("IDS years:", list(ids.columns), "| units:", len(ids))


def around(y0, y1):
    \"\"\"Each unit's mean light over a few years (smoother than one year).\"\"\"
    return df[df["year"].between(y0, y1)].groupby("geo_id")[VAR].mean()


light_avg = {2012: around(2011, 2013), 2024: around(2022, 2024)}


def cross_section(year):
    \"\"\"IDS (~year) and the log of light averaged around it; units with no light are dropped (the log).\"\"\"
    c = pd.DataFrame({"ids": ids[year], "ntl": light_avg[year]}).rename_axis("geo_id").reset_index()
    dark = sorted(c.loc[c["ntl"] <= 0, "geo_id"])
    c = c[c["ntl"] > 0].assign(ln_ntl=lambda x: np.log(x["ntl"]), year=year)
    c = declare(c.merge(df[["geo_id", "mun_name"]].drop_duplicates(), on="geo_id"))
    gm.set_labels(c, LABELS)
    return c, dark


LABELS = {"ids": "Sustainable Development Index (0–100)", "ln_ntl": "Log mean radiance"}


def impact(r):
    \"\"\"The direct, indirect and total impacts of log light (the only regressor) in a spatial model's result.\"\"\"
    t = r.impacts
    if "horizon" in t.columns:
        t = t[t["horizon"].isin(["static", "short-run", "short_run"])] if t["horizon"].nunique() > 1 else t
    return t.iloc[0]
"""

    # -----------------------------------------------------------------------------------------------------------------
    # 13 Spatial regression
    # -----------------------------------------------------------------------------------------------------------------
    out["13_geometrics_spatial_regression.ipynb"] = start(
        "13_geometrics_spatial_regression.ipynb", "spatial-regression",
        "Spatial regression: night light and the Sustainable Development Index",
        "How does a municipality's light relate to its Sustainable Development Index (IDS, SDSN Bolivia), and do "
        "neighbours matter? LM diagnostics, SAR, SEM and SDM with impacts, and seven weight matrices, for ~2024.",
    ) + [
        md("""
## The data

The outcome is the composite Sustainable Development Index of the SDSN municipal atlas (0–100, all 15 goals; about
2024, and about 2012 for the aside). The regressor is the log of the plain mean of `@@VR@@` averaged over 2022–2024
(2011–2013 for 2012). The units with no light in those years are dropped (the log) and named.
"""),
        code(ids_data),
        code("""
cs, dark = cross_section(2024)
print(len(cs), "units; dropped", len(dark), ":", names(dark, df))
w_queen = gm.make_weights(gdf, method="queen")
ids_map = gm.explore_choropleth_map(cs, "ids", gdf=gdf, scheme="quantiles", k=5, tiles=None,
                                    title="Sustainable Development Index, ~2024 (quintiles)")
ids_map.fig
"""),
        md("""
## Which spatial model? The LM tests

OLS first, then Moran's I on its residuals and the Lagrange multiplier tests of Anselin et al. (1996): the robust
forms test the spatial lag allowing for a spatial error, and the reverse.
"""),
        code("""
diag = gm.analyze_spatial_diagnostics(cs, "ids", ["ln_ntl"], gdf=gdf, w=w_queen)
diagnostics = diag.df
display(diagnostics)
display(Markdown(diag.interpret()))
"""),
        md("""
## OLS, SAR, SEM, SDM

$y = \\rho W y + X\\beta + W X \\theta + u$, $u = \\lambda W u + \\varepsilon$: SAR sets $\\theta = 0, \\lambda = 0$; SEM
sets $\\rho = 0, \\theta = 0$; SDM sets $\\lambda = 0$. In SAR and SDM a change in $x_i$ reaches the neighbours, so the
coefficient is not the effect: the direct, indirect and total impacts are the averages of
$(I-\\rho W)^{-1}(I\\beta + W\\theta)$ (LeSage and Pace 2009). Maximum likelihood, exact impacts.
"""),
        code("""
fits = {m: gm.analyze_spatial_model(cs, "ids", ["ln_ntl"], gdf=gdf, w=w_queen, model=m)
        for m in ["ols", "sar", "sem", "sdm"]}


def row(name, r):
    coef = r.df.set_index("term") if "term" in r.df.columns else r.df
    out = {"model": name.upper(), "rho": r.rho, "lambda": r.lam, "pseudo R2": r.r2, "AIC": r.aic}
    if r.impacts is not None and len(r.impacts):
        i = impact(r)
        out.update({"direct": i["direct"], "indirect": i["indirect"], "total": i["total"], "se (total)": i["se_total"]})
    else:
        b = coef.loc[[t for t in coef.index if t in ("ln_ntl", LABELS["ln_ntl"])][0]]
        est = b.get("coef", b.get("estimate", b.iloc[0]))
        se = b.get("se", b.get("std_err", np.nan))
        out.update({"direct": est, "indirect": np.nan, "total": est, "se (total)": se})
    return out


models = pd.DataFrame([row(k, v) for k, v in fits.items()])
display(models)
display(Markdown(fits["sdm"].interpret()))
"""),
        md("""
## Does the answer depend on W?

The SDM re-estimated under seven weight matrices: 4, 6 and 8 nearest neighbours, queen, rook, and inverse distance
(powers 1 and 2).
"""),
        code("""
# The seven matrices are built on the units in the model: geometrics 0.2.5 restricts a W built on all 343 units with
# libpysal's w_subset, which keeps the links but drops their values, so both inverse-distance matrices would
# silently become the same binary distance band. Contiguity and k-NN weights are binary, so they are unaffected.
g340 = gdf[gdf["geo_id"].isin(cs["geo_id"])]
suite = {"knn4": dict(method="knn", k=4), "knn6": dict(method="knn", k=6), "knn8": dict(method="knn", k=8),
         "queen": dict(method="queen"), "rook": dict(method="rook"),
         "inv_distance": dict(method="inverse_distance", power=1.0),
         "inv_distance2": dict(method="inverse_distance", power=2.0)}
weights = {name: gm.make_weights(g340, **kw) for name, kw in suite.items()}
byw = gm.analyze_spatial_model_by_weights(cs, "ids", ["ln_ntl"], gdf=gdf, weights=weights, baseline="queen",
                                          model="sdm", title="SDM impacts of log light under seven weight matrices")
weights_table = byw.df[[c for c in byw.df.columns if c not in ("w_spec",)]]
display(weights_table)
display(Markdown(byw.interpret()))
byw.fig
"""),
        md("""
## Aside: about 2012
"""),
        code("""
cs12, dark12 = cross_section(2012)
sdm12 = gm.analyze_spatial_model(cs12, "ids", ["ln_ntl"], gdf=gdf, w=w_queen, model="sdm")
i12 = impact(sdm12)
print(len(cs12), "units; dropped", len(dark12), ":", names(dark12, df))
print(f"SDM ~2012: direct {i12['direct']:.2f}, indirect {i12['indirect']:.2f}, total {i12['total']:.2f} (se {i12['se_total']:.2f}), rho {sdm12.rho:.2f}")
"""),
    ] + end("""
D = diagnostics.set_index("test")
M = models.set_index("model")
W = byw.df.set_index(byw.df.columns[0])
facts = {
    "n": len(cs), "n_dropped": len(dark), "dropped": "; ".join(names(dark, df)),
    "ids_min": cs["ids"].min(), "ids_max": cs["ids"].max(), "ids_median": cs["ids"].median(),
    "corr": cs["ids"].corr(cs["ln_ntl"]),
    "moran_resid": diag.moran_i_resid, "lm_lag": D.at["lm_lag", "statistic"], "lm_error": D.at["lm_error", "statistic"],
    "rlm_lag": D.at["robust_lm_lag", "statistic"], "rlm_lag_p": D.at["robust_lm_lag", "p"],
    "rlm_error": D.at["robust_lm_error", "statistic"], "rlm_error_p": D.at["robust_lm_error", "p"],
    "recommendation": diag.recommendation.upper(),
    "ols_b": M.at["OLS", "total"], "ols_se": M.at["OLS", "se (total)"], "ols_r2": M.at["OLS", "pseudo R2"],
    "ols_aic": M.at["OLS", "AIC"],
    "sar_rho": M.at["SAR", "rho"], "sar_total": M.at["SAR", "total"], "sar_direct": M.at["SAR", "direct"],
    "sar_indirect": M.at["SAR", "indirect"], "sar_aic": M.at["SAR", "AIC"],
    "sem_lambda": M.at["SEM", "lambda"], "sem_b": M.at["SEM", "total"], "sem_aic": M.at["SEM", "AIC"],
    "sdm_rho": M.at["SDM", "rho"], "sdm_direct": M.at["SDM", "direct"], "sdm_indirect": M.at["SDM", "indirect"],
    "sdm_total": M.at["SDM", "total"], "sdm_total_se": M.at["SDM", "se (total)"], "sdm_aic": M.at["SDM", "AIC"],
    "w_total_min": byw.df["total"].min(), "w_total_max": byw.df["total"].max(),
    "w_same_sign": bool((np.sign(byw.df["total"]) == np.sign(byw.df["total"].iloc[0])).all()),
    "n12": len(cs12), "sdm12_direct": i12["direct"], "sdm12_indirect": i12["indirect"], "sdm12_total": i12["total"],
    "sdm12_total_se": i12["se_total"], "sdm12_rho": sdm12.rho,
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # 14 Spatial panel
    # -----------------------------------------------------------------------------------------------------------------
    out["14_geometrics_spatial_panel.ipynb"] = start(
        "14_geometrics_spatial_panel.ipynb", "spatial-panel",
        "A spatial panel: light and the Sustainable Development Index, ~2012 and ~2024",
        "Fixed-effects spatial Durbin panel of the IDS on log light for 343 units and two periods: what changes within "
        "a municipality between the two atlases, and how the neighbours' changes enter.",
    ) + [
        md("""
## The panel

Two periods: the IDS of about 2012 with light averaged over 2011–2013, and the IDS of about 2024 with light averaged
over 2022–2024 (`@@VR@@`, plain mean). A unit dark in either period is dropped from both (a balanced panel).
"""),
        code(ids_data),
        code("""
c12, d12 = cross_section(2012)
c24, d24 = cross_section(2024)
dark = sorted(set(d12) | set(d24))
both = sorted(set(c12["geo_id"]) & set(c24["geo_id"]))
pn = declare(pd.concat([c12, c24])[lambda x: x["geo_id"].isin(both)].copy())
gm.set_labels(pn, LABELS)
print(pn["geo_id"].nunique(), "units x", pn["year"].nunique(), "periods; dropped", len(dark), ":", names(dark, df))
w_queen = gm.make_weights(gdf, method="queen")
change = pn.pivot(index="geo_id", columns="year", values=["ids", "ln_ntl"])
print("IDS change: median", round((change["ids"][2024] - change["ids"][2012]).median(), 1),
      "| log light change: median", round((change["ln_ntl"][2024] - change["ln_ntl"][2012]).median(), 2))
"""),
        md("""
## The model

$y_{it} = \\rho \\sum_j w_{ij} y_{jt} + x_{it}\\beta + \\sum_j w_{ij} x_{jt}\\theta + \\mu_i + \\tau_t + \\varepsilon_{it}$,
estimated by maximum likelihood after removing the unit effects $\\mu_i$ and the period effects $\\tau_t$; the Lee and
Yu (2010) transformation corrects the bias of $\\sigma^2$ and $\\rho$ that the demeaning causes when $T$ is small. With
$T = 2$, the two-way fixed effects use the change between the two atlases only.
"""),
        code("""
sdm = gm.analyze_spatial_panel_model(pn, "ids", ["ln_ntl"], gdf=gdf, w=w_queen, model="sdm", fe_type="both",
                                     leeyu=True, tiles=None, title="SDM panel, two-way FE (Lee-Yu): impacts of log light")
display(Markdown(sdm.interpret()))
sdm.fig
"""),
        md("""
## Specifications compared

The same SDM without the Lee-Yu correction, with unit effects only (which leaves the common shock between the two
atlases in the slope), and a two-way SAR.
"""),
        code("""
specs = {
    "SDM, two-way FE, Lee-Yu": sdm,
    "SDM, two-way FE": gm.analyze_spatial_panel_model(pn, "ids", ["ln_ntl"], gdf=gdf, w=w_queen, model="sdm", fe_type="both"),
    "SDM, unit FE": gm.analyze_spatial_panel_model(pn, "ids", ["ln_ntl"], gdf=gdf, w=w_queen, model="sdm", fe_type="ind"),
    "SAR, two-way FE, Lee-Yu": gm.analyze_spatial_panel_model(pn, "ids", ["ln_ntl"], gdf=gdf, w=w_queen, model="sar",
                                                              fe_type="both", leeyu=True),
}
rows = []
for name, r in specs.items():
    i = impact(r)
    rows.append({"specification": name, "rho": r.rho, "direct": i["direct"], "se (direct)": i["se_direct"],
                 "indirect": i["indirect"], "se (indirect)": i["se_indirect"], "total": i["total"],
                 "se (total)": i["se_total"], "within R2": r.r2_within})
panel_table = pd.DataFrame(rows)
display(panel_table)
"""),
        code("""
sdm.fig_map
"""),
    ] + end("""
P = panel_table.set_index("specification")
main = P.loc["SDM, two-way FE, Lee-Yu"]
facts = {
    "n_units": pn["geo_id"].nunique(), "n_obs": len(pn), "n_dropped": len(dark), "dropped": "; ".join(names(dark, df)),
    "ids_change_median": float((change["ids"][2024] - change["ids"][2012]).median()),
    "ntl_change_median": float((change["ln_ntl"][2024] - change["ln_ntl"][2012]).median()),
    "rho": main["rho"], "direct": main["direct"], "direct_se": main["se (direct)"],
    "indirect": main["indirect"], "indirect_se": main["se (indirect)"], "total": main["total"],
    "total_se": main["se (total)"], "r2_within": main["within R2"],
    "noly_total": P.at["SDM, two-way FE", "total"], "noly_rho": P.at["SDM, two-way FE", "rho"],
    "unit_total": P.at["SDM, unit FE", "total"], "unit_rho": P.at["SDM, unit FE", "rho"],
    "unit_direct": P.at["SDM, unit FE", "direct"],
    "sar_total": P.at["SAR, two-way FE, Lee-Yu", "total"], "sar_rho": P.at["SAR, two-way FE, Lee-Yu", "rho"],
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # 15 GWR and MGWR
    # -----------------------------------------------------------------------------------------------------------------
    out["15_geometrics_gwr_mgwr.ipynb"] = start(
        "15_geometrics_gwr_mgwr.ipynb", "gwr-mgwr",
        "GWR and MGWR: where light says more about development",
        "Geographically weighted regression of the Sustainable Development Index (~2024) on log light: one slope per "
        "municipality, and a multiscale version that lets the intercept and the slope work at their own scale.",
    ) + [
        md("""
## The data

The same cross-section as the spatial regression article: the IDS of about 2024 and the log of the plain mean of
`@@VR@@` averaged over 2022–2024, the units with no light dropped and named.
"""),
        code(ids_data),
        code("""
cs, dark = cross_section(2024)
print(len(cs), "units; dropped", len(dark), ":", names(dark, df))
ols = gm.analyze_spatial_model(cs, "ids", ["ln_ntl"], gdf=gdf, model="ols")
display(ols.df)
"""),
        md("""
## GWR

At each unit $i$, $y_j = \\beta_0(u_i) + \\beta_1(u_i) x_j + \\varepsilon_j$ is fitted by weighted least squares, the
weights falling with distance by an adaptive bisquare kernel over the nearest $b$ units; $b$ minimises the AICc
(Brunsdon et al. 1996). Local significance uses the corrected level of da Silva and Fotheringham (2016).
"""),
        code("""
gwr = gm.analyze_gwr(cs, "ids", ["ln_ntl"], gdf=gdf, tiles=None)
display(Markdown(gwr.interpret()))
gwr.figs["ln_ntl"]
"""),
        code("""
gwr.fig
"""),
        md("""
## MGWR

Multiscale GWR (Fotheringham et al. 2017) gives every term its own bandwidth by back-fitting; the variables are
z-standardized, so the local slopes are in standard deviations of the IDS per standard deviation of log light.
"""),
        code("""
mgwr = gm.analyze_mgwr(cs, "ids", ["ln_ntl"], gdf=gdf, tiles=None)
display(Markdown(mgwr.interpret()))
mgwr.figs["ln_ntl"]
"""),
        code("""
loc = gwr.df.set_index("geo_id")
locm = mgwr.df.set_index("geo_id")
local_table = pd.DataFrame({
    "model": ["OLS (global)", "GWR", "MGWR (standardized)"],
    "bandwidth (neighbours)": [len(cs), gwr.bw, mgwr.bw["ln_ntl"]],
    "slope: min": [np.nan, loc["ln_ntl_coef"].min(), locm["ln_ntl_coef"].min()],
    "slope: median": [np.nan, loc["ln_ntl_coef"].median(), locm["ln_ntl_coef"].median()],
    "slope: max": [np.nan, loc["ln_ntl_coef"].max(), locm["ln_ntl_coef"].max()],
    "significant units": [np.nan, int(loc["ln_ntl_significant"].sum()), int(locm["ln_ntl_significant"].sum())],
    "R2": [ols.r2, gwr.r2, mgwr.r2],
    "AICc": [np.nan, gwr.aicc, mgwr.aicc],
})
top = loc.join(cs.set_index("geo_id")["mun_name"]).sort_values("ln_ntl_coef", ascending=False)
print("Strongest local slopes:", names(top.index[:5], df))
display(local_table)
"""),
    ] + end("""
coef = ols.df.set_index("term") if "term" in ols.df.columns else ols.df
ob = coef.loc[[t for t in coef.index if t in ("ln_ntl", LABELS["ln_ntl"])][0]]
facts = {
    "n": len(cs), "n_dropped": len(dark), "dropped": "; ".join(names(dark, df)),
    "ols_b": float(ob.get("coef", ob.get("estimate", ob.iloc[0]))), "ols_r2": ols.r2,
    "gwr_bw": gwr.bw, "gwr_r2": gwr.r2, "gwr_aicc": gwr.aicc,
    "gwr_min": loc["ln_ntl_coef"].min(), "gwr_median": loc["ln_ntl_coef"].median(), "gwr_max": loc["ln_ntl_coef"].max(),
    "gwr_sig": int(loc["ln_ntl_significant"].sum()), "gwr_neg": int((loc["ln_ntl_coef"] < 0).sum()),
    "gwr_top": "; ".join(names(top.index[:5], df)),
    "adj_alpha": gwr.adj_alpha["ln_ntl"] if isinstance(gwr.adj_alpha, dict) else gwr.adj_alpha,
    "critical_t": gwr.critical_t["ln_ntl"] if isinstance(gwr.critical_t, dict) else gwr.critical_t,
    "mgwr_bw_const": mgwr.bw["const"], "mgwr_bw_ntl": mgwr.bw["ln_ntl"], "mgwr_r2": mgwr.r2,
    "mgwr_min": locm["ln_ntl_coef"].min(), "mgwr_max": locm["ln_ntl_coef"].max(),
    "mgwr_sig": int(locm["ln_ntl_significant"].sum()),
}
""")

    # -----------------------------------------------------------------------------------------------------------------
    # 07 Case study (last: it condenses the eight)
    # -----------------------------------------------------------------------------------------------------------------
    out["07_geometrics_case_study.ipynb"] = start(
        "07_geometrics_case_study.ipynb", "case-study",
        "Bolivia's night lights, 1992–2024: a spatial case study with geometrics",
        "The whole arc in one notebook: map and spatial dependence, β- and σ-convergence, convergence clubs, "
        "distribution dynamics, inequality between departments, and light as a correlate of the Sustainable "
        "Development Index with spatial models and GWR. Each step has its own article and notebook.",
    ) + [
        md("""
## 1. The data and the map

The plain mean radiance (`ntl_mean_rh`) of `@@VR@@`: 343 municipalities and indigenous territories, 1992–2024, the
first era put on the scale of the second.
"""),
        code("""
VAR = "ntl_mean_rh"
df = light("@@VR@@", VAR)
w_queen = gm.make_weights(gdf, method="queen")
wide = df.pivot(index="geo_id", columns="year", values=VAR)
lit_ends = wide.index[(wide[1992] > 0) & (wide[2024] > 0)]
lit_all = wide.index[(wide > 0).all(axis=1)]
choro = gm.explore_choropleth_map(df, VAR, gdf=gdf, period=2024, scheme="quantiles", k=5, tiles=None,
                                  title="Mean radiance, 2024 (quintiles)")
choro.fig
"""),
        md("""
## 2. Spatial dependence ([article](@@GEO@@spatial-dependence/))
"""),
        code("""
mt = gm.explore_moran_over_time(df, VAR, gdf=gdf, w=w_queen, title="Global Moran's I, 1992–2024 (queen)")
lisa = gm.explore_lisa_cluster_map(df, VAR, gdf=gdf, w=w_queen, period=2024, tiles=None)
print(f"Moran's I 1992 {mt.df['moran_i'].iloc[0]:.3f}, 2024 {mt.df['moran_i'].iloc[-1]:.3f}; LISA 2024: {lisa.n_hh} High-High, {lisa.n_ll} Low-Low")
mt.fig
"""),
        md("""
## 3. β- and σ-convergence ([article](@@GEO@@beta-sigma-convergence/))
"""),
        code("""
ols = gm.analyze_beta_convergence(keep(df, lit_ends), VAR, start=1992, end=2024, model="ols",
                                  title="Annual growth 1992–2024 vs initial light (log)")
sdm = gm.analyze_beta_convergence(keep(df, lit_ends), VAR, start=1992, end=2024, model="sdm", gdf=gdf, w=w_queen)
sig = gm.analyze_sigma_convergence(keep(df, lit_all), VAR, method="trend")
print(f"OLS beta {ols.beta_total:.4f}, half-life {ols.half_life:.0f} years; SDM total {sdm.beta_total:.4f} (se {sdm.se_total:.4f})")
print(f"sigma trend {sig.std_slope:.4f} (p = {sig.std_pvalue:.3f})")
ols.fig
"""),
        md("""
## 4. Convergence clubs ([article](@@GEO@@convergence-clubs/))
"""),
        code("""
dl = keep(df, lit_all)
dl["ln_ntl"] = np.log(dl[VAR])
clubs = gm.analyze_convergence_clubs(declare(dl), "ln_ntl", gdf=gdf, tiles=None, title="Convergence clubs, 1992–2024")
print(f"log(t) = {clubs.global_tstat:.1f}: {clubs.n_clubs} clubs, {clubs.n_divergent} divergent units")
clubs.fig_map
"""),
        md("""
## 5. Distribution dynamics ([article](@@GEO@@distribution-dynamics/))
"""),
        code("""
mk = gm.analyze_markov_transitions(df, VAR, k=5, relative=True, per_period=False)
smk = gm.analyze_spatial_markov(df, VAR, gdf=gdf, w=w_queen, k=5, relative=True)
print(f"mean stay probability {np.diag(mk.p).mean():.3f}; Shorrocks {mk.shorrocks:.3f}; spatial Markov LR = {smk.lr_stat:.0f} (p = {smk.lr_p:.2g})")
"""),
        md("""
## 6. Inequality between departments ([article](@@GEO@@regional-inequality/))
"""),
        code("""
theil = gm.analyze_theil_decomposition(keep(df, lit_all), VAR, "dept", permutations=99,
                                       title="Theil index: between and within the nine departments")
t = theil.df.set_index("time")
print(f"Theil 1992 {t.at[1992, 'theil']:.2f} -> 2024 {t.at[2024, 'theil']:.2f}; between-department share {t.at[2024, 'between_share']:.0%}")
theil.fig
"""),
        md("""
## 7. Light and development: spatial models and GWR ([regression](@@GEO@@spatial-regression/), [panel](@@GEO@@spatial-panel/), [GWR](@@GEO@@gwr-mgwr/))
"""),
        code(ids_data),
        code("""
cs, dark = cross_section(2024)
reg = gm.analyze_spatial_model(cs, "ids", ["ln_ntl"], gdf=gdf, w=w_queen, model="sdm")
imp = impact(reg)
gwr = gm.analyze_gwr(cs, "ids", ["ln_ntl"], gdf=gdf, tiles=None)
print(f"SDM: direct {imp['direct']:.2f}, indirect {imp['indirect']:.2f}, total {imp['total']:.2f}; GWR slopes {gwr.df['ln_ntl_coef'].min():.2f} to {gwr.df['ln_ntl_coef'].max():.2f}")
gwr.figs["ln_ntl"]
"""),
    ] + end("""
facts = {
    "moran_1992": float(mt.df["moran_i"].iloc[0]), "moran_2024": float(mt.df["moran_i"].iloc[-1]),
    "lisa_hh": int(lisa.n_hh), "lisa_ll": int(lisa.n_ll),
    "n_ends": len(lit_ends), "n_all": len(lit_all),
    "ols_beta": ols.beta_total, "ols_half_life": ols.half_life, "sdm_total": sdm.beta_total, "sdm_total_se": sdm.se_total,
    "sdm_direct": sdm.beta_direct, "sdm_indirect": sdm.beta_indirect,
    "sigma_slope": sig.std_slope, "sigma_p": sig.std_pvalue,
    "global_t": clubs.global_tstat, "n_clubs": int(clubs.n_clubs), "n_divergent": int(clubs.n_divergent),
    "stay_mean": float(np.diag(mk.p).mean()), "shorrocks": mk.shorrocks, "lr": smk.lr_stat, "lr_p": smk.lr_p,
    "theil_1992": t.at[1992, "theil"], "theil_2024": t.at[2024, "theil"], "between_share_2024": t.at[2024, "between_share"],
    "p_between_2024": t.at[2024, "p_between"],
    "reg_n": len(cs), "reg_direct": imp["direct"], "reg_indirect": imp["indirect"], "reg_total": imp["total"],
    "reg_total_se": imp["se_total"], "reg_rho": reg.rho,
    "gwr_min": float(gwr.df["ln_ntl_coef"].min()), "gwr_max": float(gwr.df["ln_ntl_coef"].max()), "gwr_bw": gwr.bw,
}
""")

    return dict(sorted(out.items()))
