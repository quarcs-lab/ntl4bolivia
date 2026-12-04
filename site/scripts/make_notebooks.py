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
are unit-free, so the dashed 45° line is a fair reference; levels never are. Units that either series
sees as dark in both years are left out, as on the website's Compare page: they have no growth to
compare, and counting them as zero growth would pile them on one line and inflate or deflate ρ.
"""),
    code(f"""
eps_v = epsilon(pd.read_csv(fetch("{V_DICT}")), "ntl_pw_mean")
eps_d = epsilon(pd.read_csv(fetch("{D_DICT}")), "ntl_pw_mean")

def growth(y0, y1):
    w = m[m["year"].isin([y0, y1])].pivot(index="ine_mun_id", columns="year", values=["ntl_pw_mean_v", "ntl_pw_mean_d"])
    dark = lambda c: (w[(c, y0)].fillna(0) == 0) & (w[(c, y1)].fillna(0) == 0)   # dark at both ends
    keep = ~(dark("ntl_pw_mean_v") | dark("ntl_pw_mean_d"))
    print(f"{{y0}} → {{y1}}: {{int((~keep).sum())}} units dark at both ends in either series left out")
    w = w[keep]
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

# --------------------------------------------------------------------------------------------- 05
BOUNDARIES_GPKG = "shared/ntl_popw_bolivia343_annual_boundaries.gpkg"

NB05 = [
    header("05_zonal_statistics.ipynb", "Zonal statistics with rasterio: from night-light pixels to municipal values",
           "Open the yearly VIIRS-like raster of Bolivia, map it with the national border, and compute zonal "
           "statistics for the 343 municipalities in two ways: whole pixels with rasterio, and coverage-weighted "
           "pixels with exactextract. Then check both against the published panel."),
    md("""
## Setup

rasterio reads and writes rasters; exactextract measures how much of each pixel lies inside a polygon.
Neither is part of every Python install, so the next cell installs whichever is missing (in Colab,
both: it takes about 20 seconds).
"""),
    code("""
import importlib.util
import subprocess
import sys

missing = [p for p in ("rasterio", "exactextract") if importlib.util.find_spec(p) is None]
if missing:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *missing])
"""),
    code(SETUP_PY + """
import geopandas as gpd
import rasterio
from rasterio import features
from rasterio.mask import mask
from rasterio.plot import plotting_extent
from matplotlib.colors import LinearSegmentedColormap, LogNorm

YEAR = 2013  # a full VIIRS year, and the La Paz example of the documentation


def raster(year, series="viirs-like"):
    \"\"\"Local path of one annual raster (downloaded once, ~1-2 MB).\"\"\"
    tag = series.replace("-", "")
    return fetch(f"{series}/rasters/ntl_{tag}_bolivia_{year}.tif")


# The website's colours for light at night: ember -> amber -> cream -> white
NIGHT = LinearSegmentedColormap.from_list("night", ["#7d2e0c", "#c45210", "#f3981c", "#ffde84", "#fffff5"])
CITIES = [("La Paz", -68.13, -16.50), ("Cochabamba", -66.16, -17.39), ("Santa Cruz", -63.18, -17.78),
          ("Sucre", -65.26, -19.03), ("Oruro", -67.11, -17.97), ("Tarija", -64.73, -21.53),
          ("Trinidad", -64.90, -14.83), ("Cobija", -68.77, -11.03)]
"""),
    md("""
## The raster

One GeoTIFF per year, 1992–2024, cropped to the bounding box of Bolivia's 343 units on the source's
own grid; the values are those of the source, unchanged. A pixel is 15″ of longitude and latitude
(about 464 m) and holds the year's radiance in nW/cm²/sr. 0 means dark: there is no masked pixel
and no nodata value. Each file is a Cloud-Optimized GeoTIFF whose tags record its source, licence
(CC BY 4.0) and the Earth Engine image it came from.

The municipal boundaries are the panel's own 343 units (municipalities and indigenous territories,
TIOC), in the same coordinate system.
"""),
    code("""
units = gpd.read_file(fetch(\"""" + BOUNDARIES_GPKG + """\"))
assert len(units) == 343 and units["ine_mun_id"].str.len().eq(6).all()

src = rasterio.open(raster(YEAR))
rad = src.read(1)
assert units.crs.to_epsg() == src.crs.to_epsg() == 4326

print("grid:", src.width, "x", src.height, "pixels of", round(src.res[0], 7), "degrees (~464 m)")
print("values:", rad.dtype, "| nodata:", src.nodata, "|", src.tags()["units"])
print("source:", src.tags()["source"])
print(f"of the box: {(rad > 0).mean():.2%} of pixels have light, {(rad > 0.4).mean():.2%} are above "
      f"0.4 nW (the panel's lit threshold); brightest pixel {rad.max():.1f} nW")
"""),
    md("""
## A map of the light

Most pixels are dark or faint and a few city cores are hundreds of times brighter, so the colour
follows a log scale. Pixels below 0.1 nW are left out, as on the website. The white line is the
national border; the thin lines are the nine departments.

The box also holds slivers of Peru, Brazil, Chile, Argentina and Paraguay. The file keeps them (it is
a rectangle); the map draws Bolivia only, using a mask burned from the national outline.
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
ax.set_aspect(1 / np.cos(np.radians(16.3)))  # degrees of longitude are shorter at Bolivia's latitude
cb = fig.colorbar(im, ax=ax, shrink=0.55, pad=0.02)
cb.ax.minorticks_off()
cb.set_ticks([0.1, 0.4, 2, 10, 50], labels=["0.1", "0.4 lit", "2", "10", "≥ 50"])
cb.set_label("radiance, nW/cm²/sr (log scale)", color="white")
cb.ax.tick_params(colors="white")
ax.set_title(f"Bolivia at night, {YEAR}: the VIIRS-like annual composite", loc="left", color="white")
ax.set_axis_off()
plt.show()
"""),
    md("""
## Method A: whole pixels, with rasterio

Each pixel goes to the municipality that holds its centre. `rasterio.features.rasterize` burns the
343 polygons onto the raster's own grid, a label image (0 outside Bolivia, 1–343 inside), and
`np.bincount` adds up the pixels of each label in one pass.

The statistics, as the panel defines them (VIIRS-like data guide, §7):

| statistic | definition |
| --- | --- |
| total light, `ntl_sum` | Σ radiance over pixels with radiance > 0 |
| lit pixels, `n_px_lit` | pixels with radiance > 0.4 nW/cm²/sr |
| lit share, `lit_share` | lit pixels ÷ all pixels of the unit |
| mean radiance of lit land, `ntl_mean_lit` | Σ radiance over lit pixels ÷ lit pixels |
"""),
    code("""
LIT = 0.4  # nW/cm²/sr: the VIIRS-like panel's lit threshold


def whole_pixel_stats(values, transform, units, lit=LIT):
    \"\"\"Zonal statistics, each pixel to the unit that holds its centre.\"\"\"
    labels = features.rasterize(((geom, i + 1) for i, geom in enumerate(units.geometry)),
                                out_shape=values.shape, transform=transform, fill=0, dtype="int32")
    lab, v, n = labels.ravel(), values.ravel().astype("float64"), len(units) + 1
    is_lit = v > lit
    out = pd.DataFrame({
        "ine_mun_id": units["ine_mun_id"].to_numpy(),
        "ntl_sum": np.bincount(lab, weights=np.where(v > 0, v, 0), minlength=n)[1:],
        "n_px": np.bincount(lab, minlength=n)[1:],
        "n_px_lit": np.bincount(lab, weights=is_lit, minlength=n)[1:],
        "ntl_sum_lit": np.bincount(lab, weights=np.where(is_lit, v, 0), minlength=n)[1:],
    })
    out["lit_share"] = out["n_px_lit"] / out["n_px"]
    out["ntl_mean_lit"] = out["ntl_sum_lit"] / out["n_px_lit"].where(out["n_px_lit"] > 0)
    return out


A = whole_pixel_stats(rad, src.transform, units)
A = A.merge(units[["ine_mun_id", "name", "dept"]], on="ine_mun_id")
print("pixels per unit: min", A["n_px"].min(), "| median", int(A["n_px"].median()))
A.nlargest(10, "ntl_sum")[["ine_mun_id", "name", "dept", "ntl_sum", "lit_share", "ntl_mean_lit"]].round(3)
"""),
    md("""
## One municipality by hand: Nuestra Señora de La Paz

`rasterio.mask.mask` cuts the raster to one polygon. With `filled=False` it returns a masked array in
which the pixels whose centre lies outside are masked: the same rule as Method A, for one unit.
"""),
    code("""
lp = units[units["ine_mun_id"] == "020101"]
img, tr = mask(src, lp.geometry, crop=True, filled=False)
v = img[0].compressed().astype("float64")
print(f"{lp['name'].iloc[0]}: {v.size:,} pixels, lit share {np.mean(v > LIT):.4f}, mean radiance of "
      f"lit land {v[v > LIT].mean():.2f} nW, total light {v[v > 0].sum():,.1f}")
assert v.size == A.loc[A["ine_mun_id"] == "020101", "n_px"].item()  # the same pixels as Method A

fig, ax = plt.subplots(figsize=(5, 6.5), facecolor="#071417")
ax.set_facecolor("#071417")
ax.imshow(np.ma.masked_less(img[0], 0.1), cmap=NIGHT, norm=LogNorm(vmin=0.1, vmax=50),
          extent=plotting_extent(img[0], tr), interpolation="nearest")
lp.boundary.plot(ax=ax, color="white", linewidth=1)
ax.set_aspect(1 / np.cos(np.radians(16.3)))
ax.set_title("La Paz, " + str(YEAR) + ": the city in the south, dark valleys to the north", loc="left",
             color="white", fontsize=10)
ax.set_axis_off()
plt.show()
"""),
    md("""
## Method B: coverage-weighted pixels, with exactextract (as the panel does)

The panel does not give a border pixel to one side. It splits each light pixel into WorldPop's 93 m
cells and sends each cell's share of the light to the unit that holds it, so a border pixel's light
is shared by the units it straddles. exactextract computes the exact fraction of each pixel inside
each polygon (`coverage`), so the same sums weighted by that fraction come close to the panel.
The pixel counts become pixel-equivalents: `n_px_lit_w`, `n_px_valid_w`.
"""),
    code("""
from exactextract import exact_extract


def coverage_stats(src, units, lit=LIT):
    \"\"\"Zonal statistics with each pixel weighted by the share of it inside the unit.\"\"\"
    res = exact_extract(src, units, ["coverage", "values"], include_cols=["ine_mun_id"], output="pandas")
    rows = []
    for _, r in res.iterrows():
        c, v = np.asarray(r["coverage"], float), np.asarray(r["values"], float)
        is_lit = v > lit
        rows.append({"ine_mun_id": r["ine_mun_id"], "ntl_sum": (c * np.where(v > 0, v, 0)).sum(),
                     "n_px_valid_w": c.sum(), "n_px_lit_w": c[is_lit].sum(), "ntl_sum_lit": (c * v)[is_lit].sum()})
    out = pd.DataFrame(rows)
    out["lit_share"] = out["n_px_lit_w"] / out["n_px_valid_w"]
    out["ntl_mean_lit"] = out["ntl_sum_lit"] / out["n_px_lit_w"].where(out["n_px_lit_w"] > 0)
    return out


B = coverage_stats(src, units)
B.merge(units[["ine_mun_id", "name"]], on="ine_mun_id").nlargest(5, "ntl_sum").round(3)
"""),
    md("""
## Check against the published panel

The panel was computed in Earth Engine from the same images. Both methods should land close to it,
Method B closer.
"""),
    code("""
panel = pd.read_csv(fetch(\"""" + V_FULL + """\"), dtype={"ine_mun_id": str, "geo_id": str}, low_memory=False)
p = panel.loc[panel["year"] == YEAR, ["ine_mun_id", "ntl_sum", "lit_share", "ntl_mean_lit"]]


def agreement(mine, label):
    d = mine.merge(p, on="ine_mun_id", suffixes=("", "_panel"))
    pos = d[d["ntl_sum_panel"] > 0]
    gap = (pos["ntl_sum"] / pos["ntl_sum_panel"] - 1).abs()
    return pd.Series({
        "total light, Bolivia": d["ntl_sum"].sum(),
        "total light, panel": d["ntl_sum_panel"].sum(),
        "gap in the total, %": 100 * (d["ntl_sum"].sum() / d["ntl_sum_panel"].sum() - 1),
        "median gap per unit, %": 100 * gap.median(),
        "90th percentile gap per unit, %": 100 * gap.quantile(0.9),
        "correlation of lit share": d["lit_share"].corr(d["lit_share_panel"]),
    }, name=label)


pd.concat([agreement(A, "A: whole pixels"), agreement(B, "B: coverage-weighted")], axis=1).round(4)
"""),
    code("""
d = B.merge(p, on="ine_mun_id", suffixes=("", "_panel"))
fig, axs = plt.subplots(1, 2, figsize=(10, 4.4))
pos = d[(d["ntl_sum"] > 0) & (d["ntl_sum_panel"] > 0)]
axs[0].scatter(pos["ntl_sum_panel"], pos["ntl_sum"], s=9, color="#d98a26", alpha=0.75)
axs[0].set_xscale("log"); axs[0].set_yscale("log")
axs[1].scatter(d["lit_share_panel"], d["lit_share"], s=9, color="#d98a26", alpha=0.75)
for ax, col, title in [(axs[0], "ntl_sum", "Total light (log scale)"), (axs[1], "lit_share", "Lit share")]:
    lo, hi = pos[[col, col + "_panel"]].min().min(), d[[col, col + "_panel"]].max().max()
    ax.plot([lo, hi], [lo, hi], color="0.45", lw=1, ls="--")
    ax.set_xlabel("published panel"); ax.set_ylabel("this notebook, Method B")
    ax.set_title(title, loc="left"); ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""),
    md("""
The points sit on the line. What is left comes from small units and border pixels: the panel's
93 m cells approximate the coverage that exactextract computes exactly, and Earth Engine measures the
polygons on the sphere rather than in degrees.

The population-weighted measures (`ntl_pw_mean`, brightness where people live) also need WorldPop's
population grid, which these files do not include: take them from the panel.
"""),
    md("""
## Thirty-three years from the rasters

Total light inside Bolivia, year by year, straight from the 33 rasters (about 35 MB in all), against
the sum of the panel's municipal totals. The line breaks at the 2011 → 2012 seam: the reconstructed
years and the VIIRS years are different instruments, and their levels are not comparable. 1992 and 2012
are partial years (April–December), hollow markers. The dotted line marks the January 2017 change of
VIIRS input.
"""),
    code("""
inside = None
rows = []
for year in range(1992, 2025):
    with rasterio.open(raster(year)) as s:
        r = s.read(1)
        if inside is None:
            inside = features.rasterize(((g, 1) for g in units.geometry), out_shape=r.shape,
                                        transform=s.transform, fill=0, dtype="uint8").astype(bool)
    rows.append({"year": year, "rasters": float(r[inside & (r > 0)].sum())})
ts = pd.DataFrame(rows).merge(panel.groupby("year", as_index=False)["ntl_sum"].sum()
                              .rename(columns={"ntl_sum": "panel"}), on="year")
ts["era"] = np.where(ts["year"] <= 2011, 1, 2)

fig, ax = plt.subplots(figsize=(9, 4))
ax.axvspan(1991.5, 2011.5, color="0.93", zorder=0)
for era, g in ts.groupby("era"):
    ax.plot(g["year"], g["rasters"] / 1e3, color="#d98a26", lw=2, label="from the rasters" if era == 1 else None)
    ax.plot(g["year"], g["panel"] / 1e3, color="0.25", lw=1, ls="--", label="the panel" if era == 1 else None)
    full, part = g[~g["year"].isin([1992, 2012])], g[g["year"].isin([1992, 2012])]
    ax.plot(full["year"], full["rasters"] / 1e3, "o", color="#d98a26", ms=4)
    ax.plot(part["year"], part["rasters"] / 1e3, "o", mfc="white", mec="#d98a26", ms=6)
ax.axvline(2011.5, color="0.35", lw=1)
ax.axvline(2016.5, color="0.5", lw=1, ls=":")
top = ax.get_xaxis_transform()
ax.text(2001.5, 0.97, "Reconstructed from DMSP", transform=top, ha="center", va="top", fontsize=9)
ax.text(2018, 0.97, "VIIRS", transform=top, ha="center", va="top", fontsize=9)
ax.set_ylabel("thousand nW/cm²/sr × pixels")
ax.set_title("Total light in Bolivia", loc="left", pad=10)
ax.legend(frameon=False, loc="center left")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
ts.assign(gap_pct=100 * (ts["rasters"] / ts["panel"] - 1)).round(2).tail()
"""),
    md("""
## The DMSP-like series works the same way

Its rasters hold digital numbers (DN) on a 30″ grid (~928 m), and its panel counts a pixel as lit
above DN 0. Values above DN 63 are modelled (top-code correction), and its seam is 2013 → 2014.
"""),
    code("""
dsrc = rasterio.open(raster(YEAR, "dmsp-like"))
dpanel = pd.read_csv(fetch(\"""" + D_FULL + """\"), dtype={"ine_mun_id": str, "geo_id": str}, low_memory=False)
D = coverage_stats(dsrc, units, lit=0)
dp = dpanel.loc[dpanel["year"] == YEAR, ["ine_mun_id", "ntl_sum", "lit_share"]]
dd = D.merge(dp, on="ine_mun_id", suffixes=("", "_panel"))
print(f"DMSP-like {YEAR}: total light {dd['ntl_sum'].sum():,.0f} DN × pixels from the rasters, "
      f"{dd['ntl_sum_panel'].sum():,.0f} in the panel; correlation of lit share "
      f"{dd['lit_share'].corr(dd['lit_share_panel']):.4f}")
"""),
    md("""
## Try it

1. Map the lit share of 2024 from Method B: merge `coverage_stats(...)` into `units` and call
   `units.plot(column="lit_share")`.
2. Raise the lit threshold to 1 nW (`lit=1`). Which municipalities lose most of their lit land?
3. Compute the statistics for the nine departments: `coverage_stats(src, depts.reset_index())`.
4. Growth of total light 2014 → 2024, per municipality. Both years are VIIRS years; never compute
   growth across 2011 → 2012.

Before you use any of this, read [Quality and limitations](""" + SITE + """docs/viirs-like/quality/) and
the [raster README](""" + BASE_DEFAULT + """viirs-like/rasters/README.md). Cite the source data sets
(Cheng et al. 2026; Chiovelli et al. 2026) and NTL4Bolivia.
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
