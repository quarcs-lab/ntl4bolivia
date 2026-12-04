"""Write the Colab quick-start notebooks in notebooks/ (outputs cleared), for NTL4Bolivia 1.0.

    python3 site/scripts/make_notebooks.py           # write
    python3 site/scripts/make_notebooks.py --check   # exit 1 if a notebook differs from this script

Standard library only. The notebooks read the published files from the website's data folder, or from the
NTL4B_BASE environment variable (a local build: NTL4B_BASE=http://127.0.0.1:4321/ntl4bolivia/data/).
To test them: NTL4B_BASE=... jupyter nbconvert --to notebook --execute <file>.

In the cell sources below, @@NAME@@ stands for a constant of this script (fill()), so the code needs no brace escaping.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "notebooks"
COLAB = "https://colab.research.google.com/github/quarcs-lab/ntl4bolivia/blob/main/notebooks/"
SITE = "https://quarcs-lab.github.io/ntl4bolivia/"
CONST = {
    "SITE": SITE,
    "BASE": SITE + "data/",
    "VM": "viirs-like-original-mean",
    "VRM": "viirs-like-reharmonized-mean",
    "VP": "viirs-like-original-pw",
    "DP": "dmsp-like-original-pw",
    "DM": "dmsp-like-original-mean",
    "WIDE": "viirs-like-original-mean/maps/ntl4bolivia_viirs_like_original_mean_wide.gpkg",
    "BOUNDARIES": "shared/boundaries/bolivia343.gpkg",
    "QUALITY": SITE + "docs/viirs-like-original-mean/quality/",
    "WHICH": SITE + "learn/which-dataset/",
    "EVALUATION": SITE + "evaluation/",
    "FINDINGS": SITE + "findings/",
}


def fill(text: str) -> str:
    for k, v in CONST.items():
        text = text.replace(f"@@{k}@@", v)
    assert "@@" not in text, text[text.index("@@"):][:40]
    return text


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": fill(text).strip("\n")}


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": fill(text).strip("\n")}


def header(file: str, title: str, lede: str) -> dict:
    return md(f"""
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB}{file})

# {title}

{lede}

Part of [NTL4Bolivia 1.0](@@SITE@@): eight night-light datasets for Bolivia's 343 municipalities and indigenous
territories, 1992–2024 (CC BY 4.0). [Which dataset for what](@@WHICH@@) · [the main findings](@@FINDINGS@@).
""")


SETUP_PY = """
import os
import pathlib
import urllib.request

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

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
    \"\"\"One dataset's panel: 343 units x 33 years. The codes are text (INE 020101 keeps its zero).\"\"\"
    return pd.read_csv(fetch(f"{dataset}/data/panel.csv"), dtype={"geo_id": str, "ine_mun_id": str})
"""

ERA_NOTE = """
**Two eras, never compared in an original dataset.** The VIIRS-like series is reconstructed from DMSP in
1992–2011 (`era` 1) and observed by VIIRS from 2012 (`era` 2). In the original datasets, levels and change
are comparable within one era only, so every line below stops at the 2011 → 2012 seam. 1992 and 2012 cover
April–December only (`partial_year` = 1, hollow markers): change runs from 1993 or 2013. In January 2017
the VIIRS input changes (`viirs_phase` 2), a dotted line.
"""

# --------------------------------------------------------------------------------------------- 01
NB01 = [
    header("01_quickstart_python.ipynb", "Quick start in Python: viirs-like-original-mean",
           "Load a panel with pandas, follow one municipality through 33 years, rank the brightest in 2024, "
           "compute change inside an era, and cross the seam with the reharmonized dataset and its interval."),
    code(SETUP_PY),
    md("""
## The panel

One row per unit and year: 343 units × 33 years = 11,319 rows. `ntl_mean` is the plain mean of the light
over the unit's land pixels (permanent water and salt flats left out), in nW/cm²/sr; 0 means dark.
`ln_ntl_mean` is its plain logarithm, missing where the unit is dark.
"""),
    code("""
df = panel("@@VM@@")
assert len(df) == 11_319 and df["ine_mun_id"].str.len().eq(6).all()
print(df.shape)
df[["geo_id", "ine_mun_id", "mun_name", "dept", "year", "era", "partial_year", "viirs_phase", "ntl_mean", "n_px"]].head()
"""),
    md(ERA_NOTE),
    md("""
## One municipality: Nuestra Señora de La Paz
"""),
    code("""
COLOR = "#d98a26"


def eras(ax, g, col, color=COLOR, label=None):
    \"\"\"One line per era (none crosses the seam), hollow markers on partial years.\"\"\"
    for era, e in g.groupby("era"):
        ax.plot(e["year"], e[col], color=color, lw=2, label=label if era == 1 else None)
        full, part = e[e["partial_year"] == 0], e[e["partial_year"] == 1]
        ax.plot(full["year"], full[col], "o", color=color, ms=4)
        ax.plot(part["year"], part[col], "o", mfc="white", mec=color, ms=6)


def frame(ax, title):
    ax.axvspan(1991.5, 2011.5, color="0.93", zorder=0)
    top = ax.get_xaxis_transform()
    ax.text(2001.5, 0.97, "reconstructed from DMSP (era 1)", transform=top, ha="center", va="top", fontsize=9)
    ax.text(2018, 0.97, "VIIRS (era 2)", transform=top, ha="center", va="top", fontsize=9)
    ax.axvline(2011.5, color="0.35", lw=1)
    ax.axvline(2016.5, color="0.5", lw=1, ls=":")
    ax.set_ylabel("nW/cm²/sr")
    ax.set_title(title, loc="left", pad=10)
    ax.spines[["top", "right"]].set_visible(False)


lp = df[df["ine_mun_id"] == "020101"].sort_values("year")
fig, ax = plt.subplots(figsize=(9, 4))
eras(ax, lp, "ntl_mean")
frame(ax, "Mean light over land, Nuestra Señora de La Paz (viirs-like-original-mean)")
plt.show()
"""),
    md("## The brightest units in 2024"),
    code("""
top10 = (df[df["year"] == 2024]
         .nlargest(10, "ntl_mean")[["ine_mun_id", "mun_name", "dept", "ntl_mean"]]
         .reset_index(drop=True))
top10.index = top10.index + 1
top10.round({"ntl_mean": 2})
"""),
    md("""
## Change inside one era, 2013 → 2024

Change in log points, ln(x₂₀₂₄ / x₂₀₁₃): +0.69 is a doubling, +0.10 about +10 %. A unit dark (0) at either
end has no log change; it is left out and counted. The window starts in 2013, the first full VIIRS year, and
crosses the January 2017 input step, which moved the dimmest units most: for one unit's growth, the
documentation recommends a fitted trend with a `viirs_phase` step. The largest changes belong to units that were
almost dark in 2013: large rates on tiny bases.
"""),
    code("""
wide = df.pivot(index="ine_mun_id", columns="year", values="ntl_mean")
lit = (wide[2013] > 0) & (wide[2024] > 0)
print(f"{int((~lit).sum())} units dark in 2013 or 2024 are left out")
change = np.log(wide.loc[lit, 2024] / wide.loc[lit, 2013]).rename("log_change")
names = df.drop_duplicates("ine_mun_id").set_index("ine_mun_id")[["mun_name", "dept"]]
out = names.join(change, how="inner").assign(pct=lambda t: 100 * np.expm1(t["log_change"]))
print(f"median change: {out['log_change'].median():+.2f} log points")
out.sort_values("log_change", ascending=False).head(10).round(2)
"""),
    md("""
## Across the seam: the reharmonized dataset

`@@VRM@@` puts era 1 on the scale of era 2: each unit's era-1 values are multiplied by a link,
exp(`link_ln`), estimated where the two eras overlap. The link is uncertain, so era-1 values carry a 95 %
interval (`ntl_mean_rh_lo`, `ntl_mean_rh_hi`); era-2 values are VIIRS, with no interval. A change across the
seam takes its interval from the era-1 end. The evaluation did **not** validate any dataset for change across
the seam in version 1.0: report the interval and say so.
"""),
    code("""
rh = panel("@@VRM@@")
lp_rh = rh[rh["ine_mun_id"] == "020101"].sort_values("year")
fig, ax = plt.subplots(figsize=(9, 4))
ax.fill_between(lp_rh["year"], lp_rh["ntl_mean_rh_lo"], lp_rh["ntl_mean_rh_hi"], color=COLOR, alpha=0.2, lw=0,
                label="95 % interval")
ax.plot(lp_rh["year"], lp_rh["ntl_mean_rh"], color=COLOR, lw=2, label="@@VRM@@")
eras(ax, lp, "ntl_mean", color="0.45", label="@@VM@@ (by era)")
frame(ax, "Nuestra Señora de La Paz, original and reharmonized")
ax.legend(frameon=False, loc="lower right")
plt.show()

a = lp_rh.set_index("year").loc[1993]
b = lp_rh.set_index("year").loc[2024]
print(f"1993 -> 2024: {np.log(b.ntl_mean_rh / a.ntl_mean_rh):+.2f} log points, 95 % interval "
      f"[{np.log(b.ntl_mean_rh / a.ntl_mean_rh_hi):+.2f}, {np.log(b.ntl_mean_rh / a.ntl_mean_rh_lo):+.2f}] "
      "(not validated for change across the seam in version 1.0)")
"""),
    md("""
## Before you use it

- **Pick the dataset by purpose.** The evaluation compares the eight on frozen criteria:
  [the recommendation](@@EVALUATION@@).
- **In an original dataset, compare within one era only**, never across 2011 → 2012.
- **Avoid 1992 and 2012 as endpoints**, and mind the January 2017 step.
- **Lights are not GDP.** They track how big, how electrified and how well-off a place is.
- Every limitation, with its code: [Quality and limitations](@@QUALITY@@).

Cite the dataset you use, its version (1.0) and its source series (Cheng et al. 2026 for VIIRS-like).
"""),
]

# --------------------------------------------------------------------------------------------- 02
NB02 = [
    header("02_maps_geopandas.ipynb", "Maps with geopandas: the wide, ready-to-map file",
           "One feature per unit and one column per year (`ntl_mean_1992` … `ntl_mean_2024`), in a GeoPackage "
           "that every dataset ships in `maps/`."),
    code(SETUP_PY + """
import geopandas as gpd
from matplotlib.colors import LogNorm, TwoSlopeNorm
"""),
    md("""
## Read the layer `municipalities`

The GeoPackage of `@@VM@@` holds two layers: `municipalities` (343 units) and `departments` (9).
The codes are text. The same table comes as CSV, GeoJSON and a zipped Shapefile on the dataset's Data page.
"""),
    code("""
g = gpd.read_file(fetch("@@WIDE@@"), layer="municipalities")
assert len(g) == 343 and g["ine_mun_id"].str.len().eq(6).all()
print(g.crs, g.shape)
g[["geo_id", "ine_mun_id", "mun_name", "dept", "fifth", "ntl_mean_2013", "ntl_mean_2024"]].head()
"""),
    md("""
## Mean light over land, 2024, on a log scale

Values span four orders of magnitude, so the colour follows a log scale. Units with no light at all (exactly 0,
observed dark) are drawn apart: a log scale cannot place them.
"""),
    code("""
col = "ntl_mean_2024"
lit, dark = g[g[col] > 0], g[g[col] == 0]
fig, ax = plt.subplots(figsize=(7, 8))
lit.plot(column=col, cmap="inferno", ax=ax, linewidth=0.1, edgecolor="0.25", legend=True,
         norm=LogNorm(vmin=lit[col].quantile(0.005), vmax=lit[col].quantile(0.995)),
         legend_kwds={"label": "nW/cm²/sr (log scale)", "shrink": 0.6})
if len(dark):
    dark.plot(ax=ax, color="#1d3236", linewidth=0.1, edgecolor="0.25")
ax.set_title(f"Mean light over land, 2024 ({len(dark)} units dark)", loc="left")
ax.set_axis_off()
plt.show()
"""),
    md("""
## Change 2013 → 2024, inside the VIIRS era

Change in log points, ln(x₂₀₂₄ / x₂₀₁₃); +1 log point is +172 %. Both years are full VIIRS years. A unit dark at
either end has no log change and is drawn grey. A change map across the 2011 → 2012 seam would show the change of
instrument, not of the lights: across the seam, use a reharmonized dataset and its interval.
"""),
    code("""
ok = (g["ntl_mean_2013"] > 0) & (g["ntl_mean_2024"] > 0)
g["change"] = np.log(g["ntl_mean_2024"].where(ok) / g["ntl_mean_2013"].where(ok))   # NaN where dark at an end
fig, ax = plt.subplots(figsize=(7, 8))
g[ok].plot(column="change", cmap="BrBG_r", norm=TwoSlopeNorm(vmin=-1, vcenter=0, vmax=1), ax=ax,
           linewidth=0.1, edgecolor="0.25", legend=True,
           legend_kwds={"label": "log points (decline ← 0 → growth)", "shrink": 0.6})
g[~ok].plot(ax=ax, color="0.8", linewidth=0.1, edgecolor="0.25")
ax.set_title(f"Change in mean light, 2013 → 2024 ({int((~ok).sum())} units dark at an end, grey)", loc="left")
ax.set_axis_off()
plt.show()
g["change"].describe().round(3)
"""),
    md("""
## The departments

The layer `departments` carries each department's mean over its land pixels, year by year.
"""),
    code("""
d = gpd.read_file(fetch("@@WIDE@@"), layer="departments")
print(len(d), "departments")
d.drop(columns="geometry").filter(regex="dept|_2013$|_2024$").round(3)
"""),
    md("""
Every year is a column of the same layer: `g.plot(column="ntl_mean_2017")`. Each of the eight datasets ships the
same file (`<dataset>/maps/`) with its own measure; see the [Data pages](@@SITE@@data/).
"""),
]

# --------------------------------------------------------------------------------------------- 03
NB03 = [
    header("03_compare_series.ipynb", "Comparing the two series: ranks and growth, never levels",
           "The VIIRS-like (radiance, nW/cm²/sr) and DMSP-like (digital numbers, DN) series measure light in different "
           "units. They can be compared by how they rank units and by how fast light grows, inside windows where both "
           "stay in one era. Here: the two population-weighted originals."),
    code(SETUP_PY),
    md("""
## Both panels, side by side

`ntl_pw` is the population-weighted mean light: each light pixel weighted by its WorldPop 2024 residents.
Eras: VIIRS-like 1992–2011 | 2012–2024; DMSP-like 1992–2013 | 2014–2024. Before 2012 both are built from DMSP,
so their agreement there is not independent evidence.
"""),
    code("""
cols = ["geo_id", "ine_mun_id", "mun_name", "year", "era", "ntl_pw", "pop_wp_2024"]
v = panel("@@VP@@")[cols]
d = panel("@@DP@@")[cols]
m = v.merge(d.drop(columns=["ine_mun_id", "mun_name"]), on=["geo_id", "year"], suffixes=("_v", "_d"))
assert len(m) == 11_319
m.head()
"""),
    md("""
## Rank agreement by year

Spearman's ρ (the Pearson correlation of ranks) between the two series, year by year, over the units lit in
**both** series that year. The DMSP-like series has many dark units before 2014; ties at zero would pile up and
distort ρ, so dark units are left out and the number of units kept is shown.
"""),
    code("""
def spearman(a, b):
    return a.rank().corr(b.rank())


def by_year(t):
    k = t[(t["ntl_pw_v"] > 0) & (t["ntl_pw_d"] > 0)]
    return pd.Series({"rho": spearman(k["ntl_pw_v"], k["ntl_pw_d"]), "n": len(k)})


rho = m.groupby("year")[["ntl_pw_v", "ntl_pw_d"]].apply(by_year)
fig, (ax, bx) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, height_ratios=[2, 1])
ax.plot(rho.index, rho["rho"], "o-", color="0.2", ms=4)
bx.bar(rho.index, rho["n"], color="0.7")
for a in (ax, bx):
    a.axvline(2011.5, color="#d98a26", lw=1, label="VIIRS-like seam (2011 → 2012)")
    a.axvline(2013.5, color="#27aa9c", lw=1, label="DMSP-like seam (2013 → 2014)")
    a.spines[["top", "right"]].set_visible(False)
ax.set(ylabel="Spearman ρ", ylim=(min(0.5, rho["rho"].min() - 0.05), 1))
bx.set(ylabel="units lit in both")
ax.legend(frameon=False, loc="lower left")
plt.show()
rho.loc[[1993, 2001, 2011, 2014, 2024]].round(3)
"""),
    md("""
## Growth in the common within-era windows

1993 → 2011 (both in their first era; 1993 avoids the partial VIIRS-like 1992) and 2014 → 2024 (both in their
second era). Change in log points; a unit dark at either end in either series has no log change and is left
out (the count is printed). Growth rates are unit-free, so the dashed 45° line is a fair reference; levels never are.
"""),
    code("""
def growth(y0, y1):
    w = m[m["year"].isin([y0, y1])].pivot(index="geo_id", columns="year", values=["ntl_pw_v", "ntl_pw_d"])
    keep = (w > 0).all(axis=1)
    print(f"{y0} → {y1}: {int((~keep).sum())} units dark at an end in either series left out, {int(keep.sum())} kept")
    w = w[keep]
    return pd.DataFrame({
        "viirs_like": np.log(w[("ntl_pw_v", y1)] / w[("ntl_pw_v", y0)]),
        "dmsp_like": np.log(w[("ntl_pw_d", y1)] / w[("ntl_pw_d", y0)]),
    })


fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, (y0, y1) in zip(axes, [(1993, 2011), (2014, 2024)]):
    gr = growth(y0, y1)
    ax.scatter(gr["viirs_like"], gr["dmsp_like"], s=10, color="0.3", alpha=0.6)
    lim = [gr.min().min(), gr.max().max()]
    ax.plot(lim, lim, ls="--", color="0.6", lw=1)
    ax.set(title=f"{y0} → {y1}  (Spearman ρ = {spearman(gr['viirs_like'], gr['dmsp_like']):.2f})",
           xlabel="VIIRS-like change, log points", ylabel="DMSP-like change, log points")
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""),
    md("""
## National light, indexed inside each window

The national population-weighted mean, Σ(`ntl_pw` × `pop_wp_2024`) / Σ `pop_wp_2024` over the 343 units, each series
with its own weights, indexed to the first year of each window = 100. The two series' levels are in different
units and are never drawn together.
"""),
    code("""
def national(t, s):
    return (t[f"ntl_pw_{s}"] * t[f"pop_wp_2024_{s}"]).sum() / t[f"pop_wp_2024_{s}"].sum()


nat = m.groupby("year").apply(lambda t: pd.Series({"v": national(t, "v"), "d": national(t, "d")}), include_groups=False)
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
for ax, (y0, y1) in zip(axes, [(1993, 2011), (2014, 2024)]):
    w = nat.loc[y0:y1]
    ax.plot(w.index, 100 * w["v"] / w["v"].iloc[0], color="#d98a26", lw=2, label="VIIRS-like")
    ax.plot(w.index, 100 * w["d"] / w["d"].iloc[0], color="#27aa9c", lw=2, ls="--", label="DMSP-like")
    ax.set(title=f"{y0} = 100", ylabel="index")
    ax.spines[["top", "right"]].set_visible(False)
axes[0].legend(frameon=False)
plt.tight_layout()
plt.show()
"""),
    md("""
The website's [Compare the two series](@@SITE@@compare-series/) page carries the same analysis for every pair of
datasets, and the [evaluation](@@EVALUATION@@) tests all eight against the census and the SDSN atlas.
"""),
]

# --------------------------------------------------------------------------------------------- 04
NB04_R = [
    header("04_quickstart_r.ipynb", "Quick start in R: viirs-like-original-mean",
           "Read the panel with readr, follow La Paz through 33 years with ggplot2, rank 2024 and compute change "
           "inside an era with dplyr. In Colab, choose Runtime → Change runtime type → R."),
    code("""
suppressPackageStartupMessages({
  library(readr)
  library(dplyr)
  library(tidyr)
  library(ggplot2)
})

options(repr.plot.width = 9, repr.plot.height = 4.5)   # figure size in Jupyter and Colab

# The website's data folder; set NTL4B_BASE to read a local build instead
base <- Sys.getenv("NTL4B_BASE", "@@BASE@@")
panel <- function(dataset) {
  read_csv(paste0(base, dataset, "/data/panel.csv"),
           col_types = cols(geo_id = col_character(), ine_mun_id = col_character()),
           guess_max = 20000, show_col_types = FALSE)
}
"""),
    md("""
## The panel

343 units × 33 years = 11,319 rows. Read `geo_id` and `ine_mun_id` as character, or the INE code loses its
leading zero (`020101` is La Paz). `ntl_mean` is the plain mean of the light over the unit's land pixels, in
nW/cm²/sr; 0 means dark.
"""),
    code("""
df <- panel("@@VM@@")
stopifnot(nrow(df) == 11319, all(nchar(df$ine_mun_id) == 6), nrow(problems(df)) == 0)
dim(df)
"""),
    md(ERA_NOTE),
    code("""
la_paz <- df |> filter(ine_mun_id == "020101")

ggplot(la_paz, aes(year, ntl_mean)) +
  annotate("rect", xmin = 1991.5, xmax = 2011.5, ymin = -Inf, ymax = Inf, fill = "grey93") +
  annotate("text", x = c(2001.5, 2018), y = Inf, vjust = 1.5, size = 3,
           label = c("reconstructed from DMSP (era 1)", "VIIRS (era 2)")) +
  geom_vline(xintercept = 2011.5, colour = "grey35") +
  geom_vline(xintercept = 2016.5, colour = "grey50", linetype = "dotted") +
  geom_line(aes(group = era), colour = "#d98a26", linewidth = 0.9) +   # one line per era
  geom_point(aes(shape = factor(partial_year)), colour = "#d98a26", fill = "white", size = 2) +
  scale_shape_manual(values = c(`0` = 16, `1` = 21), labels = c("full year", "partial year"), name = NULL) +
  labs(x = NULL, y = "nW/cm²/sr", title = "Mean light over land, Nuestra Señora de La Paz") +
  theme_minimal()
"""),
    md("## The brightest units in 2024"),
    code("""
df |>
  filter(year == 2024) |>
  slice_max(ntl_mean, n = 10) |>
  select(ine_mun_id, mun_name, dept, ntl_mean)
"""),
    md("""
## Change inside one era, 2013 → 2024

Log points, ln(x₂₀₂₄ / x₂₀₁₃). A unit dark at either end has no log change and is left out. The largest changes
belong to units that were almost dark in 2013: large rates on tiny bases.
"""),
    code("""
change <- df |>
  filter(year %in% c(2013, 2024)) |>
  select(ine_mun_id, mun_name, dept, year, ntl_mean) |>
  pivot_wider(names_from = year, values_from = ntl_mean, names_prefix = "y") |>
  filter(y2013 > 0, y2024 > 0) |>
  mutate(log_change = log(y2024 / y2013), pct = 100 * expm1(log_change))
cat(nrow(change), "units lit at both ends; median change", round(median(change$log_change), 2), "log points\\n")
change |> arrange(desc(log_change)) |> head(10)
"""),
    md("""
In an original dataset, compare within one era only, never across 2011 → 2012; across the seam, use
`@@VRM@@` and its 95 % interval. Before you use the panel, read
[Quality and limitations](@@QUALITY@@) and [which dataset for what](@@EVALUATION@@).
"""),
]

# --------------------------------------------------------------------------------------------- 05
NB05 = [
    header("05_zonal_statistics.ipynb", "Zonal statistics: from night-light pixels to the published panel",
           "Open the yearly VIIRS-like raster of Bolivia, put the 343 units on its grid, and rebuild "
           "`ntl_mean`, `n_px` and `ntl_pw` from the pixels with numpy: the same values as the published panels. "
           "Then check a reharmonized raster, and the DMSP-like series."),
    md("""
## Setup

rasterio reads and writes rasters. It is not part of every Python install, so the next cell installs it if it
is missing (in Colab it takes a few seconds).
"""),
    code("""
import importlib.util
import subprocess
import sys

if importlib.util.find_spec("rasterio") is None:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "rasterio"])
"""),
    code(SETUP_PY + """
import geopandas as gpd
import rasterio
from rasterio import features
from rasterio.plot import plotting_extent
from matplotlib.colors import LinearSegmentedColormap, LogNorm

YEAR = 2013   # a full VIIRS year
GRID = {"viirs-like": "15s", "dmsp-like": "30s"}


def source(year, series="viirs-like"):
    \"\"\"One annual source raster, cropped to Bolivia (about 1-2 MB).\"\"\"
    return fetch(f"sources/{series}/ntl_{series.replace('-', '')}_bolivia_{year}.tif")


def aux(name, series="viirs-like"):
    \"\"\"A shared raster on the series' light grid: units, units_ee, water, salt, pop2024.\"\"\"
    return fetch(f"shared/rasters/{name}_{GRID[series]}.tif")


# The website's colours for light at night: ember -> amber -> cream -> white
NIGHT = LinearSegmentedColormap.from_list("night", ["#7d2e0c", "#c45210", "#f3981c", "#ffde84", "#fffff5"])
CITIES = [("La Paz", -68.13, -16.50), ("Cochabamba", -66.16, -17.39), ("Santa Cruz", -63.18, -17.78),
          ("Sucre", -65.26, -19.03), ("Oruro", -67.11, -17.97), ("Tarija", -64.73, -21.53),
          ("Trinidad", -64.90, -14.83), ("Cobija", -68.77, -11.03)]
"""),
    md("""
## The raster

One GeoTIFF per year, 1992–2024, cropped to the bounding box of Bolivia's 343 units on the source's own grid,
values unchanged. A pixel is 15″ of longitude and latitude (about 464 m) and holds the year's radiance in
nW/cm²/sr; 0 means dark. The tags record the source and the Earth Engine image it came from.

The units are the panel's 343 (335 municipalities, 5 indigenous autonomies and 3 TIOC), in `units.csv` order
(sorted by `geo_id`); the boundary file has the same order.
"""),
    code("""
units = gpd.read_file(fetch("@@BOUNDARIES@@"))
order = pd.read_csv(fetch("shared/units.csv"), dtype={"geo_id": str, "ine_mun_id": str})
assert len(units) == 343 and (units["geo_id"].to_numpy() == order["geo_id"].to_numpy()).all()

src = rasterio.open(source(YEAR))
rad = src.read(1).astype("float64")
assert units.crs.to_epsg() == src.crs.to_epsg() == 4326
print("grid:", src.width, "x", src.height, "pixels of", round(src.res[0], 7), "degrees (~464 m)")
print("values:", src.dtypes[0], "|", src.tags()["units"])
print("source:", src.tags()["source"])
"""),
    md("""
## A map of the light

Most pixels are dark or faint and a few city cores are hundreds of times brighter, so the colour follows a log
scale; pixels below 0.1 nW are left out. The white line is the national border, the thin lines the departments.
The rectangle also holds slivers of the neighbouring countries: the map draws Bolivia only.
"""),
    code("""
nation = units.dissolve()
depts = units.dissolve(by="dept")
in_bolivia = features.rasterize(nation.geometry, out_shape=rad.shape, transform=src.transform,
                                fill=0, dtype="uint8").astype(bool)

fig, ax = plt.subplots(figsize=(8, 8.8), facecolor="#071417")
ax.set_facecolor("#071417")
shown = np.where(in_bolivia & (rad >= 0.1), rad, np.nan)
im = ax.imshow(shown, cmap=NIGHT, norm=LogNorm(vmin=0.1, vmax=50), extent=plotting_extent(src),
               interpolation="nearest")
depts.boundary.plot(ax=ax, color="white", linewidth=0.3, alpha=0.35)
nation.boundary.plot(ax=ax, color="white", linewidth=1)
for name, lon, lat in CITIES:
    ax.annotate(name, (lon, lat), xytext=(5, 3), textcoords="offset points", color="white", fontsize=8)
ax.set_aspect(1 / np.cos(np.radians(16.3)))   # degrees of longitude are shorter at Bolivia's latitude
cb = fig.colorbar(im, ax=ax, shrink=0.55, pad=0.02)
cb.ax.minorticks_off()
cb.set_ticks([0.1, 0.4, 2, 10, 50], labels=["0.1", "0.4", "2", "10", "≥ 50"])
cb.set_label("radiance, nW/cm²/sr (log scale)", color="white")
cb.ax.tick_params(colors="white")
ax.set_title(f"Bolivia at night, {YEAR}: the VIIRS-like annual composite", loc="left", color="white")
ax.set_axis_off()
plt.show()
"""),
    md("""
## The units on the light grid

A pixel belongs to the unit that holds its centre. `rasterio.features.rasterize` burns the 343 polygons onto the
raster's grid as labels 1–343 (0 outside): the exact centre rule, which the project ships as
`shared/rasters/units_15s.tif`. Earth Engine, which computed the panels, assigns a few border pixels
differently; its labels are `units_ee_15s.tif`, and every panel value uses them. The exceptions are listed in
`shared/membership/`.
"""),
    code("""
mine = features.rasterize(((geom, i + 1) for i, geom in enumerate(units.geometry)),
                          out_shape=rad.shape, transform=src.transform, fill=0, dtype="int32")
exact = rasterio.open(aux("units")).read(1)
lab = rasterio.open(aux("units_ee")).read(1).astype("int64")
print("pixels where rasterio differs from units_15s:", int((mine != exact).sum()))
print("pixels where Earth Engine differs from the exact rule:", int((lab != exact).sum()), "of", int((lab > 0).sum()))
"""),
    md("""
## `ntl_mean` and `n_px`: the plain mean over land

Land is every member pixel that is not permanent water in that year (`water_15s.tif`, one band per year,
`w1992` … `w2024`) and not salt flat (`salt_15s.tif`: the share of the pixel meeting the salt-flat rule; a
pixel with half or more is left out). `np.bincount` adds up each label's pixels in one pass.
"""),
    code("""
def land(year, series="viirs-like"):
    with rasterio.open(aux("water", series)) as w:
        water = w.read(list(w.descriptions).index(f"w{year}") + 1)
    salt = rasterio.open(aux("salt", series)).read(1)
    return (water == 0) & (salt < 0.5)


def plain_mean(x, lab, keep):
    \"\"\"(mean, pixel count) per unit over the pixels in `keep`, in units.csv order.\"\"\"
    k = keep & (lab > 0)
    n = np.bincount(lab[k], minlength=344)[1:]
    s = np.bincount(lab[k], weights=x[k], minlength=344)[1:]
    return np.where(n > 0, s / np.maximum(n, 1), np.nan), n


mean, n_px = plain_mean(rad, lab, land(YEAR))
pm = panel("@@VM@@")
p = pm[pm["year"] == YEAR].set_index("geo_id").loc[order["geo_id"]]
print("n_px equal to the panel in every unit:", bool((n_px == p["n_px"].to_numpy()).all()))
gap = np.abs(mean - p["ntl_mean"].to_numpy()) / np.maximum(p["ntl_mean"].to_numpy(), 1e-12)
print(f"largest relative gap in ntl_mean: {gap.max():.1e}")
assert (n_px == p["n_px"].to_numpy()).all() and gap.max() < 1e-8
"""),
    md("""
The gap is rounding: Earth Engine adds in a different order. Every unit's mean light and land-pixel count is
rebuilt from the pixels.

## `ntl_pw`: the population-weighted mean

Each member pixel (water and salt included) is weighted by its WorldPop 2024 residents (`pop2024_15s.tif`, people
per light pixel). The weights are the same in every year.
"""),
    code("""
pop = rasterio.open(aux("pop2024")).read(1).astype("float64")
k = lab > 0
pw = np.bincount(lab[k], weights=pop[k] * rad[k], minlength=344)[1:] / np.bincount(lab[k], weights=pop[k], minlength=344)[1:]
pp = panel("@@VP@@")
q = pp[pp["year"] == YEAR].set_index("geo_id").loc[order["geo_id"]]
gap = np.abs(pw - q["ntl_pw"].to_numpy()) / np.maximum(q["ntl_pw"].to_numpy(), 1e-12)
print(f"largest relative gap in ntl_pw: {gap.max():.1e}")
print(f"residents on the grid: {pop[k].sum():,.0f}; in the panel: {q['pop_wp_2024'].sum():,.0f}")
"""),
    md("""
## One unit by hand: Nuestra Señora de La Paz

Its pixels are those with its label.
"""),
    code("""
i = int(np.flatnonzero(order["ine_mun_id"] == "020101")[0]) + 1     # its label
rows, cols = np.nonzero(lab == i)
r0, r1, c0, c1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
v = rad[lab == i]
print(f"{units['mun_name'].iloc[i - 1]}: {v.size:,} pixels; mean over land {mean[i - 1]:.3f} nW; "
      f"{(v > 0).mean():.0%} of its pixels have some light")

win = np.where(lab[r0:r1, c0:c1] == i, rad[r0:r1, c0:c1], np.nan)
fig, ax = plt.subplots(figsize=(5, 6.5), facecolor="#071417")
ax.set_facecolor("#071417")
ax.imshow(np.ma.masked_less(win, 0.1), cmap=NIGHT, norm=LogNorm(vmin=0.1, vmax=50), interpolation="nearest")
ax.set_aspect(1 / np.cos(np.radians(16.3)))
ax.set_title(f"La Paz, {YEAR}: the city in the south, dark valleys to the north", loc="left", color="white", fontsize=10)
ax.set_axis_off()
plt.show()
"""),
    md("""
## The reharmonized rasters

Each reharmonized dataset ships its pixels too (`<dataset>/rasters/`, one float64 Cloud-Optimized GeoTIFF per
year; NaN outside every unit). Reduced with the same plain mean over land, a raster gives the dataset's panel
value. In era 1, a reharmonized pixel is the source pixel times its unit's link, exp(`link_ln`).
"""),
    code("""
Y1 = 2005
rh_path = fetch(f"@@VRM@@/rasters/ntl4bolivia_viirs_like_reharmonized_mean_{Y1}.tif")
with rasterio.open(rh_path) as r:
    print(r.tags()["meaning"])
    rh = np.nan_to_num(r.read(1))
rh_mean, _ = plain_mean(rh, lab, land(Y1))
pr = panel("@@VRM@@")
prh = pr[pr["year"] == Y1].set_index("geo_id").loc[order["geo_id"]]
print(f"largest relative gap in ntl_mean_rh {Y1}: "
      f"{np.nanmax(np.abs(rh_mean - prh['ntl_mean_rh'].to_numpy()) / np.maximum(prh['ntl_mean_rh'].to_numpy(), 1e-12)):.1e}")

x = rasterio.open(source(Y1)).read(1).astype("float64")
link = np.concatenate([[np.nan], np.exp(prh["link_ln"].to_numpy())])[lab]
lit = (lab > 0) & (x > 0)
print("reharmonized pixel = source pixel × exp(link_ln) of its unit:", bool(np.allclose(rh[lit], x[lit] * link[lit])))
"""),
    md("""
## Thirty-three years from the rasters

The national mean over land, year by year, straight from the 33 source rasters (about 35 MB in all), against the
panel's Σ(`ntl_mean` × `n_px`) / Σ `n_px`. The line breaks at the 2011 → 2012 seam: in an original dataset the
two eras are different instruments. 1992 and 2012 are partial years, hollow markers; the dotted line marks the
January 2017 change of VIIRS input.
"""),
    code("""
rows = []
for year in range(1992, 2025):
    x = rasterio.open(source(year)).read(1).astype("float64")
    k = land(year) & (lab > 0)
    py = pm[pm["year"] == year]
    rows.append({"year": year, "rasters": x[k].mean(),
                 "panel": (py["ntl_mean"] * py["n_px"]).sum() / py["n_px"].sum()})
ts = pd.DataFrame(rows)
ts["era"] = np.where(ts["year"] <= 2011, 1, 2)
print(f"largest relative gap: {(ts['rasters'] / ts['panel'] - 1).abs().max():.1e}")

fig, ax = plt.subplots(figsize=(9, 4))
ax.axvspan(1991.5, 2011.5, color="0.93", zorder=0)
for era, g in ts.groupby("era"):
    ax.plot(g["year"], g["rasters"], color="#d98a26", lw=2, label="from the rasters" if era == 1 else None)
    ax.plot(g["year"], g["panel"], color="0.25", lw=1, ls="--", label="from the panel" if era == 1 else None)
    full, part = g[~g["year"].isin([1992, 2012])], g[g["year"].isin([1992, 2012])]
    ax.plot(full["year"], full["rasters"], "o", color="#d98a26", ms=4)
    ax.plot(part["year"], part["rasters"], "o", mfc="white", mec="#d98a26", ms=6)
ax.axvline(2011.5, color="0.35", lw=1)
ax.axvline(2016.5, color="0.5", lw=1, ls=":")
ax.set_ylabel("nW/cm²/sr")
ax.set_title("National mean light over land, viirs-like-original-mean", loc="left", pad=10)
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
"""),
    md("""
## The DMSP-like series works the same way

Its rasters hold digital numbers (DN) on a 30″ grid (about 928 m), with their own shared rasters (`*_30s.tif`).
Its seam is 2013 → 2014.
"""),
    code("""
dsrc = rasterio.open(source(YEAR, "dmsp-like"))
dlab = rasterio.open(aux("units_ee", "dmsp-like")).read(1).astype("int64")
dmean, dn = plain_mean(dsrc.read(1).astype("float64"), dlab, land(YEAR, "dmsp-like"))
dp = panel("@@DM@@")
dq = dp[dp["year"] == YEAR].set_index("geo_id").loc[order["geo_id"]]
print(dsrc.width, "x", dsrc.height, "pixels |", dsrc.tags()["units"])
print("n_px equal:", bool((dn == dq["n_px"].to_numpy()).all()), "| largest relative gap in ntl_mean:",
      f"{np.nanmax(np.abs(dmean - dq['ntl_mean'].to_numpy()) / np.maximum(dq['ntl_mean'].to_numpy(), 1e-12)):.1e}")
"""),
    md("""
## Try it

1. Rebuild `ntl_mean` for 2024 and map it: `units.assign(m=plain_mean(...)[0]).plot(column="m")`.
2. Leave the salt mask out (`keep = water == 0`). Which units change, and by how much?
3. Compute the plain mean for the nine departments: label each pixel with its unit's department and use the same
   `bincount`.
4. Change 2014 → 2024 per unit from the rasters. Both years are VIIRS years; never compute a change across
   2011 → 2012 in an original dataset.

Before you use any of this, read [Quality and limitations](@@QUALITY@@). Cite the source series (Cheng et al.
2026; Chiovelli et al. 2026) and the NTL4Bolivia dataset you use.
"""),
]

PY_META = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
           "language_info": {"name": "python"}, "colab": {"provenance": []}}
R_META = {"kernelspec": {"display_name": "R", "language": "R", "name": "ir"},
          "language_info": {"name": "R"}, "colab": {"provenance": []}}

NOTEBOOKS = {
    "01_quickstart_python.ipynb": (NB01, PY_META),
    "02_maps_geopandas.ipynb": (NB02, PY_META),
    "03_compare_series.ipynb": (NB03, PY_META),
    "04_quickstart_r.ipynb": (NB04_R, R_META),
    "05_zonal_statistics.ipynb": (NB05, PY_META),
}


def render(cells: list[dict], meta: dict, name: str) -> str:
    for i, c in enumerate(cells):
        c["id"] = hashlib.sha1(f"{name}:{i}".encode()).hexdigest()[:8]   # stable ids: no diff on rewrite
        src = c["source"]
        c["source"] = [line + "\n" for line in src.split("\n")[:-1]] + [src.split("\n")[-1]]
    nb = {"cells": cells, "metadata": meta, "nbformat": 4, "nbformat_minor": 5}
    return json.dumps(nb, indent=1, ensure_ascii=False) + "\n"


def main() -> int:
    check = "--check" in sys.argv
    OUT.mkdir(exist_ok=True)
    stale = []
    for name, (cells, meta) in NOTEBOOKS.items():
        text = render([dict(c) for c in cells], meta, name)
        path = OUT / name
        if check:
            if not path.exists() or path.read_text() != text:
                stale.append(name)
        else:
            path.write_text(text)
            print(f"notebooks: wrote {path.relative_to(REPO)}")
    if stale:
        print("notebooks: out of date, run site/scripts/make_notebooks.py:", ", ".join(stale))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
