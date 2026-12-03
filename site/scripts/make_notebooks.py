"""Write the Colab quick-start notebooks in notebooks/ (outputs cleared).

    python3 site/scripts/make_notebooks.py           # write
    python3 site/scripts/make_notebooks.py --check   # exit 1 if a notebook differs from this script

Standard library only. The notebooks read the published files from BASE, the website's data folder,
or from the NTL4B_BASE environment variable (for a local build: http://127.0.0.1:4322/data/).
To test them: NTL4B_BASE=http://127.0.0.1:4322/data/ jupyter nbconvert --to notebook --execute <file>.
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
BASE_DEFAULT = SITE + "data/"
V_FULL = "viirs-like/ntl_popw_bolivia343_annual_panel_full.csv"
D_FULL = "dmsp-like/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv"
V_DICT = "viirs-like/ntl_popw_bolivia343_annual_panel_variables.csv"
D_DICT = "dmsp-like/ntl_popw_bolivia343_dmsplike_annual_panel_variables.csv"
V_GPKG = "viirs-like/ntl_popw_bolivia343_annual_mun_wide.gpkg"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n")}


def code(text: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text.strip("\n")}


def header(file: str, title: str, lede: str) -> dict:
    return md(f"""
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)]({COLAB}{file})

# {title}

{lede}

Part of [NTL4Bolivia]({SITE}), nighttime lights for Bolivia's 343 municipalities, 1992–2024 (CC BY 4.0).
The Colab link and the data URLs work once the repository and the website are public.
""")


SETUP_PY = f"""
import os
import pathlib
import urllib.request

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# The website's data folder; set NTL4B_BASE to read a local build instead
BASE = os.environ.get("NTL4B_BASE", "{BASE_DEFAULT}")
CACHE = pathlib.Path("ntl4bolivia_data")


def fetch(path):
    \"\"\"Download a published file once and return its local path.\"\"\"
    local = CACHE / path
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(BASE + path, local)
    return local


def epsilon(dictionary, variable):
    \"\"\"The offset of a log variable, from the panel's dictionary (epsilon of ln_<variable>).\"\"\"
    row = dictionary.loc[dictionary["variable"] == f"ln_{{variable}}", "epsilon"]
    return float(row.iloc[0])
"""

ERA_NOTE = """
**Two eras, never compared in levels.** The VIIRS-like series is reconstructed from DMSP in
1992–2011 (`era` 1) and observed by VIIRS from 2012 (`era` 2). Levels and growth are comparable
within one era only, so every line below stops at the 2011 → 2012 seam. 1992 and 2012 are partial
years (`partial_year` = 1, April–December), drawn as hollow markers. In January 2017 the VIIRS input
changes (`viirs_phase`), a dotted line.
"""

# --------------------------------------------------------------------------------------------- 01
NB01 = [
    header("01_quickstart_python.ipynb", "Quick start in Python: the VIIRS-like panel",
           "Load the panel with pandas, follow one municipality through 33 years, and rank the brightest in 2024."),
    code(SETUP_PY),
    md("""
## The panel

One row per municipality and year: 343 units × 33 years = 11,319 rows. Read `ine_mun_id` and
`geo_id` as text, or the INE code loses its leading zero (`020101` is La Paz).
"""),
    code(f"""
df = pd.read_csv(fetch("{V_FULL}"), dtype={{"ine_mun_id": str, "geo_id": str}}, low_memory=False)
assert len(df) == 11_319 and df["ine_mun_id"].str.len().eq(6).all()
print(df.shape)
df[["ine_mun_id", "mun_name", "dept", "year", "era", "partial_year", "ntl_pw_mean", "lit_share"]].head()
"""),
    md(ERA_NOTE),
    md("""
## One municipality: Nuestra Señora de La Paz

`ntl_pw_mean` is the brightness where people live: each WorldPop cell takes the radiance of its light
pixel, weighted by the people in it (2024 weights in every year).
"""),
    code("""
COLOR = "#d98a26"
lp = df[df["ine_mun_id"] == "020101"].sort_values("year")

fig, ax = plt.subplots(figsize=(9, 4))
ax.axvspan(1991.5, 2011.5, color="0.93", zorder=0)
top = ax.get_xaxis_transform()
ax.text(2001.5, 0.97, "Reconstructed from DMSP", transform=top, ha="center", va="top", fontsize=9)
ax.text(2018, 0.97, "VIIRS", transform=top, ha="center", va="top", fontsize=9)
for era, g in lp.groupby("era"):                      # one line per era: none crosses the seam
    ax.plot(g["year"], g["ntl_pw_mean"], color=COLOR, lw=2)
    full, part = g[g["partial_year"] == 0], g[g["partial_year"] == 1]
    ax.plot(full["year"], full["ntl_pw_mean"], "o", color=COLOR, ms=4)
    ax.plot(part["year"], part["ntl_pw_mean"], "o", mfc="white", mec=COLOR, ms=6)
ax.axvline(2011.5, color="0.35", lw=1)
ax.axvline(2016.5, color="0.5", lw=1, ls=":")
ax.set_ylabel("nW/cm²/sr")
ax.set_title("Brightness where people live, La Paz", loc="left", pad=10)
ax.spines[["top", "right"]].set_visible(False)
plt.show()
"""),
    md("## The brightest municipalities in 2024"),
    code("""
top10 = (df[df["year"] == 2024]
         .nlargest(10, "ntl_pw_mean")[["ine_mun_id", "mun_name", "dept", "ntl_pw_mean"]]
         .reset_index(drop=True))
top10.index = top10.index + 1
top10.round({"ntl_pw_mean": 1})
"""),
    md("""
## Growth inside one era, 2013 → 2024

Growth in log points, ln((x₁ + ε) / (x₀ + ε)), with the ε the panel's dictionary gives for
`ln_ntl_pw_mean`. The window starts in 2013, the first full VIIRS year. It crosses the January 2017
input step: for unit-level growth the documentation recommends fitted trends with a `viirs_phase` step.
The largest rates belong to units that were almost dark in 2013: large rates on tiny bases.
"""),
    code(f"""
dictionary = pd.read_csv(fetch("{V_DICT}"))
eps = epsilon(dictionary, "ntl_pw_mean")
wide = df.pivot(index="ine_mun_id", columns="year", values="ntl_pw_mean")
growth = np.log((wide[2024] + eps) / (wide[2013] + eps)).rename("log_points")
names = df.drop_duplicates("ine_mun_id").set_index("ine_mun_id")[["mun_name", "dept"]]
out = names.join(growth).assign(pct=lambda t: 100 * np.expm1(t["log_points"]))
print(f"epsilon = {{eps}}")
out.sort_values("log_points", ascending=False).head(10).round(2)
"""),
    md("""
## Before you use it

- **Levels are credible from 2012; growth is precise but weakly validated.** Compare levels and
  growth within one era, never across 2011 → 2012.
- **Lights are not GDP.** They track how big, how electrified and how well-off a place is.
- **Per person, prefer the census** (`ntl_pc_census`); WorldPop per-person values are not credible unit by unit.
- The full list of limitations: [Quality and limitations](""" + SITE + """docs/viirs-like/quality/).
"""),
]

# --------------------------------------------------------------------------------------------- 02
NB02 = [
    header("02_maps_geopandas.ipynb", "Maps with geopandas: the wide, ready-to-map file",
           "One feature per municipality and one column per variable and year (`ntl_pw_mean_2024`, …), in a GeoPackage."),
    code(SETUP_PY + """
import geopandas as gpd
from matplotlib.colors import LogNorm, TwoSlopeNorm
"""),
    md("""
## Read the layer `mun_wide`

The GeoPackage also holds `dept_wide`, the nine departments. `ine_mun_id` is text.
"""),
    code(f"""
g = gpd.read_file(fetch("{V_GPKG}"), layer="mun_wide")
assert len(g) == 343 and g["ine_mun_id"].str.len().eq(6).all()
print(g.crs, g.shape)
g[["ine_mun_id", "mun_name", "dept", "ntl_pw_mean_2013", "ntl_pw_mean_2024"]].head()
"""),
    md("""
## Brightness where people live, 2024, on a log scale

Values span four orders of magnitude, so the colour follows a log scale. Units with no light at all
(exactly 0, observed dark) are drawn separately: a log scale cannot place them. The blank areas are
Lake Titicaca, Lake Poopó and the Uyuni and Coipasa salt flats, which lie outside every unit.
"""),
    code("""
col = "ntl_pw_mean_2024"
lit, dark = g[g[col] > 0], g[g[col] == 0]
fig, ax = plt.subplots(figsize=(7, 8))
lit.plot(column=col, cmap="inferno", ax=ax, linewidth=0.1, edgecolor="0.25", legend=True,
         norm=LogNorm(vmin=lit[col].quantile(0.005), vmax=lit[col].quantile(0.995)),
         legend_kwds={"label": "nW/cm²/sr (log scale)", "shrink": 0.6})
if len(dark):
    dark.plot(ax=ax, color="#1d3236", linewidth=0.1, edgecolor="0.25")
ax.set_title(f"Brightness where people live, 2024 ({len(dark)} units observed dark)", loc="left")
ax.set_axis_off()
plt.show()
"""),
    md("""
## Change 2013 → 2024, inside the VIIRS era

Change in log points, ln((x₁ + ε) / (x₀ + ε)), with ε from the dictionary; +1 log point is +172 %.
Both years are full VIIRS years. A change map across the 2011 → 2012 seam would show the change of
instrument, not of the lights.
"""),
    code(f"""
dictionary = pd.read_csv(fetch("{V_DICT}"))
eps = epsilon(dictionary, "ntl_pw_mean")
g["change"] = np.log((g["ntl_pw_mean_2024"] + eps) / (g["ntl_pw_mean_2013"] + eps))
fig, ax = plt.subplots(figsize=(7, 8))
g.plot(column="change", cmap="BrBG_r", norm=TwoSlopeNorm(vmin=-1, vcenter=0, vmax=1), ax=ax,
       linewidth=0.1, edgecolor="0.25", legend=True,
       legend_kwds={{"label": "log points (decline ← 0 → growth)", "shrink": 0.6}})
ax.set_title("Change in brightness where people live, 2013 → 2024", loc="left")
ax.set_axis_off()
plt.show()
g["change"].describe().round(3)
"""),
    md("""
Every other variable and year is a column of the same layer: `g.plot(column="lit_share_2024")`.
The same file comes as GeoJSON and as one Shapefile per variable on the
[Data page](""" + SITE + """data/viirs-like/).
"""),
]

# --------------------------------------------------------------------------------------------- 03
NB03 = [
    header("03_compare_series.ipynb", "Comparing the two series: growth and ranks, never levels",
           "The VIIRS-like (radiance, nW/cm²/sr) and DMSP-like (digital numbers) panels measure light in different units. "
           "They can be compared by how they rank municipalities and by how fast they grow, inside windows where both stay in one era."),
    code(SETUP_PY),
    md("""
## Both panels, side by side

Eras: VIIRS-like 1992–2011 | 2012–2024; DMSP-like 1992–2013 | 2014–2024. Before 2012 both are built
from DMSP, so their agreement there is not independent evidence.
"""),
    code(f"""
cols = ["ine_mun_id", "mun_name", "year", "era", "ntl_pw_mean", "ntl_sum"]
v = pd.read_csv(fetch("{V_FULL}"), dtype={{"ine_mun_id": str}}, usecols=cols, low_memory=False)
d = pd.read_csv(fetch("{D_FULL}"), dtype={{"ine_mun_id": str}}, usecols=cols, low_memory=False)
m = v.merge(d.drop(columns="mun_name"), on=["ine_mun_id", "year"], suffixes=("_v", "_d"))
assert len(m) == 11_319
m.head()
"""),
    md("""
## Rank agreement by year

Spearman's ρ between the two series' brightness where people live (the Pearson correlation of ranks),
across the 343 units, year by year.
"""),
    code("""
def spearman(a, b):
    return a.rank().corr(b.rank())

rho = m.groupby("year").apply(lambda t: spearman(t["ntl_pw_mean_v"], t["ntl_pw_mean_d"]), include_groups=False)
fig, ax = plt.subplots(figsize=(9, 3.5))
ax.plot(rho.index, rho.values, "o-", color="0.2", ms=4)
ax.axvline(2011.5, color="#d98a26", lw=1, label="VIIRS-like seam (2011 → 2012)")
ax.axvline(2013.5, color="#27aa9c", lw=1, label="DMSP-like seam (2013 → 2014)")
ax.set(ylabel="Spearman ρ", ylim=(min(0.5, rho.min() - 0.05), 1))
ax.legend(frameon=False, loc="lower left")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
rho.round(3).loc[[1993, 2001, 2011, 2014, 2024]]
"""),
    md("""
## Growth in the common within-era windows

1993 → 2011 (both in their first era; 1993 avoids the partial VIIRS-like 1992) and 2014 → 2024 (both
in their second era). Growth in log points with each series' own ε, from its dictionary. Growth rates
are unit-free, so the dashed 45° line is a fair reference; levels never are. The row of points at 0 on
the DMSP-like axis are units that series sees as dark in both years.
"""),
    code(f"""
eps_v = epsilon(pd.read_csv(fetch("{V_DICT}")), "ntl_pw_mean")
eps_d = epsilon(pd.read_csv(fetch("{D_DICT}")), "ntl_pw_mean")

def growth(y0, y1):
    w = m[m["year"].isin([y0, y1])].pivot(index="ine_mun_id", columns="year", values=["ntl_pw_mean_v", "ntl_pw_mean_d"])
    return pd.DataFrame({{
        "viirs_like": np.log((w[("ntl_pw_mean_v", y1)] + eps_v) / (w[("ntl_pw_mean_v", y0)] + eps_v)),
        "dmsp_like": np.log((w[("ntl_pw_mean_d", y1)] + eps_d) / (w[("ntl_pw_mean_d", y0)] + eps_d)),
    }})

fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, (y0, y1) in zip(axes, [(1993, 2011), (2014, 2024)]):
    gr = growth(y0, y1)
    ax.scatter(gr["viirs_like"], gr["dmsp_like"], s=10, color="0.3", alpha=0.6)
    lim = [min(gr.min()), max(gr.max())]
    ax.plot(lim, lim, ls="--", color="0.6", lw=1)
    ax.set(title=f"{{y0}} → {{y1}}  (Spearman ρ = {{spearman(gr['viirs_like'], gr['dmsp_like']):.2f}})",
           xlabel="VIIRS-like growth, log points", ylabel="DMSP-like growth, log points")
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""),
    md("""
## National total light, indexed inside each window

Total light (`ntl_sum`) summed over the 343 units, indexed to the first year of each window = 100.
The two series' levels are in different units and never shown together.
"""),
    code("""
nat = m.groupby("year")[["ntl_sum_v", "ntl_sum_d"]].sum()
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=False)
for ax, (y0, y1) in zip(axes, [(1993, 2011), (2014, 2024)]):
    w = nat.loc[y0:y1]
    ax.plot(w.index, 100 * w["ntl_sum_v"] / w["ntl_sum_v"].iloc[0], color="#d98a26", lw=2, label="VIIRS-like")
    ax.plot(w.index, 100 * w["ntl_sum_d"] / w["ntl_sum_d"].iloc[0], color="#27aa9c", lw=2, ls="--", label="DMSP-like")
    ax.set(title=f"{y0} = 100", ylabel="index")
    ax.spines[["top", "right"]].set_visible(False)
axes[0].legend(frameon=False)
plt.tight_layout()
plt.show()
"""),
    md("""
The site's [Compare the two series](""" + SITE + """compare-series/) page carries the same analysis,
and the two validation notebooks on the Data pages test both series against census and Atlas benchmarks.
"""),
]

# --------------------------------------------------------------------------------------------- 04
NB04_R = [
    header("04_quickstart_r.ipynb", "Quick start in R: the VIIRS-like panel",
           "Read the panel with readr, follow La Paz through 33 years with ggplot2, and rank 2024 with dplyr. "
           "In Colab, choose Runtime → Change runtime type → R."),
    code(f"""
suppressPackageStartupMessages({{
  library(readr)
  library(dplyr)
  library(ggplot2)
}})

options(repr.plot.width = 9, repr.plot.height = 4.5)   # figure size in Jupyter and Colab

# The website's data folder; set NTL4B_BASE to read a local build instead
base <- Sys.getenv("NTL4B_BASE", "{BASE_DEFAULT}")
"""),
    md("""
## The panel

343 units × 33 years = 11,319 rows. Read `ine_mun_id` and `geo_id` as character, or the INE code
loses its leading zero (`020101` is La Paz). `guess_max` makes readr look at every row before it picks
a column's type: some columns (WorldPop per person) are empty before 2015.
"""),
    code(f"""
df <- read_csv(paste0(base, "{V_FULL}"),
               col_types = cols(ine_mun_id = col_character(), geo_id = col_character()),
               guess_max = 20000, show_col_types = FALSE)
stopifnot(nrow(df) == 11319, all(nchar(df$ine_mun_id) == 6), nrow(problems(df)) == 0)
dim(df)
"""),
    md(ERA_NOTE),
    code("""
la_paz <- df |> filter(ine_mun_id == "020101")

ggplot(la_paz, aes(year, ntl_pw_mean)) +
  annotate("rect", xmin = 1991.5, xmax = 2011.5, ymin = -Inf, ymax = Inf, fill = "grey93") +
  annotate("text", x = c(2001.5, 2018), y = Inf, vjust = 1.5, size = 3,
           label = c("Reconstructed from DMSP", "VIIRS")) +
  geom_vline(xintercept = 2011.5, colour = "grey35") +
  geom_vline(xintercept = 2016.5, colour = "grey50", linetype = "dotted") +
  geom_line(aes(group = era), colour = "#d98a26", linewidth = 0.9) +   # one line per era
  geom_point(aes(shape = factor(partial_year)), colour = "#d98a26", fill = "white", size = 2) +
  scale_shape_manual(values = c(`0` = 16, `1` = 21), labels = c("full year", "partial year"), name = NULL) +
  labs(x = NULL, y = "nW/cm²/sr", title = "Brightness where people live, La Paz") +
  theme_minimal()
"""),
    md("## The brightest municipalities in 2024"),
    code("""
df |>
  filter(year == 2024) |>
  slice_max(ntl_pw_mean, n = 10) |>
  select(ine_mun_id, mun_name, dept, ntl_pw_mean)
"""),
    md("""
Compare levels and growth within one era only, never across 2011 → 2012. Before you use the panel,
read [Quality and limitations](""" + SITE + """docs/viirs-like/quality/).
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
