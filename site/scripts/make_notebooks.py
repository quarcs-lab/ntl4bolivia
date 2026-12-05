"""Write the Colab quick-start notebooks in notebooks/ (outputs cleared), for NTL4Bolivia 2.0.

    python3 site/scripts/make_notebooks.py           # write
    python3 site/scripts/make_notebooks.py --check   # exit 1 if a notebook differs from this script

Standard library only. The notebooks read the published files from the website's data folder, or from the
NTL4B_BASE environment variable (a local build: NTL4B_BASE=http://127.0.0.1:4321/ntl4bolivia/data/).
To test them: NTL4B_BASE=... jupyter nbconvert --to notebook --execute <file>.

NTL4Bolivia 2.0 has four datasets (pipelines/registry.py: DS), each with many zonal statistics (STATS); only the plain
mean and the PW mean were evaluated (EVALUATED). The notebooks choose a dataset AND a statistic.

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
    "VERSION": "2.0",
    "VO": "viirs-like-original",
    "VR": "viirs-like-reharmonized",
    "DO": "dmsp-like-original",
    "DR": "dmsp-like-reharmonized",
    "WIDE": "viirs-like-original/maps/ntl4bolivia_viirs_like_original_wide.gpkg",
    "WIDE_RH": "viirs-like-reharmonized/maps/ntl4bolivia_viirs_like_reharmonized_wide.gpkg",
    "BOUNDARIES": "shared/boundaries/bolivia343.gpkg",
    "QUALITY": SITE + "docs/viirs-like-original/quality/",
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

Part of [NTL4Bolivia @@VERSION@@](@@SITE@@): night light for Bolivia's 343 municipalities and indigenous territories,
1992–2024, in four datasets (two series, VIIRS-like and DMSP-like, each original and reharmonized), each with many
zonal statistics (CC BY 4.0). [Which dataset for what](@@WHICH@@) · [the main findings](@@FINDINGS@@).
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
# The four datasets of NTL4Bolivia @@VERSION@@: two series, each original and reharmonized
DATASETS = ["@@VO@@", "@@VR@@", "@@DO@@", "@@DR@@"]
EVALUATED = ["ntl_mean", "ntl_pw"]   # the only statistics the common evaluation judged


def fetch(path):
    \"\"\"Download a published file once and return its local path.\"\"\"
    local = CACHE / path
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(BASE + path, local)
    return local


def panel(dataset):
    \"\"\"A dataset's panel: 343 units x 33 years, one column per statistic. The codes are text (INE 020101 keeps its zero).\"\"\"
    return pd.read_csv(fetch(f"{dataset}/data/panel.csv"), dtype={"geo_id": str, "ine_mun_id": str})


def aggregates(dataset):
    \"\"\"The same statistics for the 9 departments (level 'dept') and Bolivia (level 'nation'), every year.\"\"\"
    return pd.read_csv(fetch(f"{dataset}/data/aggregates.csv"), dtype={"zone": str})


def dictionary(dataset):
    \"\"\"data/variables.csv: every column of every file of the dataset, with its label, units and definition.\"\"\"
    return pd.read_csv(fetch(f"{dataset}/data/variables.csv"))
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
    header("01_quickstart_python.ipynb", "Quick start in Python: pick a dataset, pick a statistic",
           "Load a panel with pandas, list its statistics from the dictionary, pick one, follow one municipality "
           "through 33 years, rank the brightest in 2024, compute change inside an era, read the departments and "
           "Bolivia from `aggregates.csv`, and cross the seam with the reharmonized dataset and its interval."),
    code(SETUP_PY),
    md("""
## Four datasets, many statistics

| | original | reharmonized (era 1 put on the scale of era 2) |
|---|---|---|
| **VIIRS-like** (Cheng et al. 2026, nW/cm²/sr, 15″ pixels) | `@@VO@@` | `@@VR@@` |
| **DMSP-like** (Chiovelli et al. 2026, digital numbers, 30″ pixels) | `@@DO@@` | `@@DR@@` |

Each dataset is one panel, `data/panel.csv`: one row per unit and year, 343 units × 33 years = 11,319 rows, and
one column per zonal statistic. A statistic is either an **area** statistic, over the unit's land pixels of the
year (permanent water and salt flats left out, a dark pixel as 0), or a **people** statistic, over all its pixels,
each weighted by its WorldPop 2024 population.
"""),
    code("""
df = panel("@@VO@@")
assert len(df) == 11_319 and df["ine_mun_id"].str.len().eq(6).all()
print(df.shape)
df[["geo_id", "ine_mun_id", "mun_name", "dept", "year", "era", "partial_year", "ntl_mean", "ntl_pw", "share_lit"]].head()
"""),
    md("""
## Which statistics? Ask the dictionary

Every dataset ships `data/variables.csv`: each column of each file, with its label, units and full definition.
The statistics are the panel's columns that are not keys, flags, logs or link terms.
"""),
    code("""
NOT_STATS = (r"^(?:geo_id|year|era|viirs_phase|vnl_phase|partial_year|ine_mun_id|mun_name|dept|fifth)$"
             r"|^(?:flag|ln|link|adj)_|_(?:lo|hi|rs|ds)$")


def statistics(dataset):
    \"\"\"The statistics of a dataset's panel, with their labels and units.\"\"\"
    d = dictionary(dataset)
    d = d[d["file"] == "data/panel.csv"].set_index("variable")
    return d[~d.index.str.contains(NOT_STATS)][["label", "units"]].fillna("")


for ds in DATASETS:
    print(f"{ds:26s} {len(statistics(ds))} statistics")

pd.set_option("display.max_colwidth", 90)
cat = statistics("@@VO@@").assign(evaluated=lambda t: np.where(t.index.isin(EVALUATED), "yes", ""))
cat
"""),
    code("""
# the full definition of any column of the panel
d = dictionary("@@VO@@")
print(d.loc[(d["file"] == "data/panel.csv") & (d["variable"] == "ntl_p99"), "definition"].item())
"""),
    md("""
## Pick a statistic

`STAT` drives the rest of this notebook. `ntl_mean` (the plain mean over land) and `ntl_pw` (the population-weighted
mean) are the two statistics the common evaluation judged; the others are described and checked, **not evaluated**.
Try `"ntl_pw"`, `"share_lit"` (the share of land pixels above 0.4 nW) or `"ntl_p99"` (the 99th percentile of the
unit's land pixels).
"""),
    code("""
STAT = "ntl_mean"   # try "ntl_pw", "share_lit", "ntl_p99" or any statistic listed above

LABEL, UNITS = cat.loc[STAT, "label"], cat.loc[STAT, "units"]
print(f"{STAT}: {LABEL}", f"[{UNITS}]" if UNITS else "", "(evaluated)" if STAT in EVALUATED else "(not evaluated)")
print(f"zero in {(df[STAT] == 0).mean():.1%} of unit-years, missing in {df[STAT].isna().mean():.1%}")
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


def frame(ax, title, units="", small=False):
    ax.axvspan(1991.5, 2011.5, color="0.93", zorder=0)
    top = ax.get_xaxis_transform()
    ax.text(2001.5, 0.97, "era 1" if small else "reconstructed from DMSP (era 1)", transform=top, ha="center", va="top", fontsize=9)
    ax.text(2020 if small else 2018, 0.97, "era 2" if small else "VIIRS (era 2)", transform=top, ha="center", va="top", fontsize=9)
    ax.axvline(2011.5, color="0.35", lw=1)
    ax.axvline(2016.5, color="0.5", lw=1, ls=":")
    ax.set_ylabel(units)
    ax.set_title(title, loc="left", pad=10, fontsize=9 if small else None)
    ax.spines[["top", "right"]].set_visible(False)


lp = df[df["ine_mun_id"] == "020101"].sort_values("year")
fig, ax = plt.subplots(figsize=(9, 4))
eras(ax, lp, STAT)
frame(ax, f"{LABEL}\\nNuestra Señora de La Paz (@@VO@@, {STAT})", UNITS)
plt.show()
"""),
    md("""
The statistics answer different questions about the same place: the plain mean describes the territory, the PW mean
the places where people live, the share lit how much of the land has any light, the 99th percentile its brightest
spots.
"""),
    code("""
fig, axes = plt.subplots(2, 2, figsize=(11, 6.5), sharex=True)
for ax, s in zip(axes.flat, ["ntl_mean", "ntl_pw", "share_lit", "ntl_p99"]):
    eras(ax, lp, s)
    frame(ax, f"{s}: {cat.loc[s, 'label']}", cat.loc[s, "units"], small=True)
plt.tight_layout()
plt.show()
"""),
    md("## The brightest units in 2024, by the statistic you picked"),
    code("""
top10 = (df[df["year"] == 2024]
         .nlargest(10, STAT)[["ine_mun_id", "mun_name", "dept", STAT]]
         .reset_index(drop=True))
top10.index = top10.index + 1
top10.round({STAT: 3})
"""),
    md("""
## Change inside one era, 2013 → 2024

Change in log points, ln(x₂₀₂₄ / x₂₀₁₃): +0.69 is a doubling, +0.10 about +10 %. A unit at 0 at either end has no log
change; it is left out and counted. The window starts in 2013, the first full VIIRS year, and crosses the January
2017 input step, which moved the dimmest units most: for one unit's growth, the documentation recommends a fitted
trend with a `viirs_phase` step. The largest changes belong to units that were almost dark in 2013: large rates on
tiny bases.
"""),
    code("""
wide = df.pivot(index="ine_mun_id", columns="year", values=STAT)
ok = (wide[2013] > 0) & (wide[2024] > 0)
print(f"{STAT}: {int((~ok).sum())} units at 0 (or missing) in 2013 or 2024 are left out")
change = np.log(wide.loc[ok, 2024] / wide.loc[ok, 2013]).rename("log_change")
names = df.drop_duplicates("ine_mun_id").set_index("ine_mun_id")[["mun_name", "dept"]]
out = names.join(change, how="inner").assign(pct=lambda t: 100 * np.expm1(t["log_change"]))
print(f"median change: {out['log_change'].median():+.2f} log points")
out.sort_values("log_change", ascending=False).head(10).round(2)
"""),
    md("""
## Departments and Bolivia: `aggregates.csv`

The same statistics for the 9 departments (`level` = `dept`, `zone` = the INE department code) and Bolivia
(`level` = `nation`, `zone` = `BO`), every year. Each value is the statistic of **all the zone's pixels**, computed
directly, not an average of units: Bolivia's 99th percentile is that of all of Bolivia's land pixels. For the two
means it equals the average of the units weighted by `n_px` (plain mean) or `pop_wp_2024` (PW mean), up to the
CSV's 10 significant digits.
"""),
    code("""
agg = aggregates("@@VO@@")
print(agg["level"].value_counts().to_dict())

y = df[df["year"] == 2024]
nat = agg[(agg["level"] == "nation") & (agg["year"] == 2024)].iloc[0]
print("Bolivia's ntl_mean = the units' ntl_mean weighted by n_px:",
      bool(np.isclose(nat["ntl_mean"], (y["ntl_mean"] * y["n_px"]).sum() / y["n_px"].sum(), rtol=1e-9)))
print("Bolivia's ntl_pw = the units' ntl_pw weighted by pop_wp_2024:",
      bool(np.isclose(nat["ntl_pw"], (y["ntl_pw"] * y["pop_wp_2024"]).sum() / y["pop_wp_2024"].sum(), rtol=1e-9)))
print(f"Bolivia's ntl_p99: {nat['ntl_p99']:.2f}; the median of the units' ntl_p99: {y['ntl_p99'].median():.2f}")

agg[agg["year"] == 2024].set_index(["level", "name"])[["n_px", "ntl_mean", "ntl_pw", "share_lit", "ntl_p99"]].round(3)
"""),
    code("""
bo = agg[agg["level"] == "nation"].sort_values("year")
lpz = agg[(agg["level"] == "dept") & (agg["name"] == "La Paz")].sort_values("year")
fig, ax = plt.subplots(figsize=(9, 4))
eras(ax, bo, STAT, label="Bolivia")
eras(ax, lpz, STAT, color="#27aa9c", label="La Paz (department)")
frame(ax, f"{LABEL}: Bolivia and the department of La Paz ({STAT})", UNITS)
ax.legend(frameon=False, loc="lower right")
plt.show()
"""),
    md("""
## Across the seam: the reharmonized dataset

`@@VR@@` puts era 1 on the scale of era 2, unit by unit. Its columns end in `_rh` (`ntl_mean_rh`, `ntl_p99_rh`, …).
Each unit has two links, estimated where the eras meet: `link_ln_mean`, fitted on the plain mean, rescales every
**area** statistic; `link_ln_pw`, fitted on the PW mean, every **people** statistic (those named `ntl_pw…`). A link
rescales light, so it cannot fix a count or a share: the statistics above a threshold (`share_lit`, `pop_share_lit`,
…), the CV and the Gini are only in the original dataset.

The links are uncertain, so an era-1 value carries a 95 % interval: the value × exp(∓1.96 `link_sd_<family>`), with
the family of the statistic (`mean` or `pw`). The panel carries it for the two evaluated statistics (`ntl_mean_rh_lo`,
`_hi`, `ntl_pw_rh_lo`, `_hi`); for any other, compute it the same way. Era-2 values are VIIRS, with no interval.
"""),
    code("""
rh = panel("@@VR@@")
orig = set(statistics("@@VO@@").index)
print("statistics of @@VR@@:", len(statistics("@@VR@@")))
print("only in @@VO@@:", sorted(s for s in orig if s not in rh.columns and f"{s}_rh" not in rh.columns))


def interval(t, stat):
    \"\"\"The 95 % interval of a reharmonized statistic: in era 1 the value x exp(-/+1.96 link_sd of its family).\"\"\"
    family = "pw" if stat.startswith("ntl_pw") else "mean"   # people statistics: the PW link; area statistics: the mean link
    sd = t[f"link_sd_{family}"].where(t["era"] == 1, 0.0)    # era 2 is not linked
    v = t[f"{stat}_rh"]
    return v * np.exp(-1.96 * sd), v * np.exp(1.96 * sd)


for s in EVALUATED:   # the formula gives the published intervals
    lo, hi = interval(rh, s)
    assert np.allclose(lo, rh[f"{s}_rh_lo"], rtol=1e-9, equal_nan=True)
    assert np.allclose(hi, rh[f"{s}_rh_hi"], rtol=1e-9, equal_nan=True)
print("interval() = the published ntl_mean_rh_lo/_hi and ntl_pw_rh_lo/_hi")
"""),
    code("""
S = STAT if f"{STAT}_rh" in rh.columns else "ntl_mean"   # a share, CV or Gini has no reharmonized version
if S != STAT:
    print(f"{STAT} is only in the original dataset (a link cannot rescale it): showing ntl_mean instead")
lp_rh = rh[rh["ine_mun_id"] == "020101"].sort_values("year")
lo, hi = interval(lp_rh, S)
fig, ax = plt.subplots(figsize=(9, 4))
ax.fill_between(lp_rh["year"], lo, hi, color=COLOR, alpha=0.2, lw=0, label="95 % interval")
ax.plot(lp_rh["year"], lp_rh[f"{S}_rh"], color=COLOR, lw=2, label=f"@@VR@@ ({S}_rh)")
eras(ax, lp, S, color="0.45", label=f"@@VO@@ ({S}, by era)")
frame(ax, f"Nuestra Señora de La Paz, original and reharmonized: {S}", cat.loc[S, "units"])
ax.legend(frameon=False, loc="lower right")
plt.show()

a, b = lp_rh.set_index("year").loc[1993], lp_rh.set_index("year").loc[2024]
lo93, hi93 = lo[lp_rh["year"] == 1993].item(), hi[lp_rh["year"] == 1993].item()
v = f"{S}_rh"
print(f"{S}_rh, 1993 -> 2024: {np.log(b[v] / a[v]):+.2f} log points, 95 % interval "
      f"[{np.log(b[v] / hi93):+.2f}, {np.log(b[v] / lo93):+.2f}]")
"""),
    md("""
The common evaluation found **no** dataset fit for growth across the seam: none passes its frozen seam gate
([the recommendation](@@EVALUATION@@)). A change across the seam is reported with its interval, and that caveat.

## Before you use it

- **Pick the dataset by purpose**: [which dataset for what](@@WHICH@@), and the evaluation's
  [recommendation](@@EVALUATION@@).
- **Pick the statistic, and name it.** Only `ntl_mean` and `ntl_pw` were evaluated; many others are 0 in most units
  (the minimum and the lower percentiles: most land pixels are dark).
- **In an original dataset, compare within one era only**, never across 2011 → 2012.
- **Avoid 1992 and 2012 as endpoints**, and mind the January 2017 step.
- **Lights are not GDP.** They track how big, how electrified and how well-off a place is.
- Every limitation, with its code: [Quality and limitations](@@QUALITY@@).

**Cite the dataset, the statistic and the version**, e.g. "`@@VO@@`, statistic `ntl_mean`, NTL4Bolivia
@@VERSION@@", and the source series (Cheng et al. 2026 for VIIRS-like, Chiovelli et al. 2026 for DMSP-like).
"""),
]

# --------------------------------------------------------------------------------------------- 02
NB02 = [
    header("02_maps_geopandas.ipynb", "Maps with geopandas: the wide, ready-to-map file, and any statistic",
           "Every dataset ships, in `maps/`, a GeoPackage with one feature per unit and one column per year of its "
           "two evaluated statistics (`ntl_mean_1992` … `ntl_pw_2024`). Any other statistic is one merge away: "
           "the panel on the boundaries."),
    code(SETUP_PY + """
import geopandas as gpd
from matplotlib.colors import LogNorm, TwoSlopeNorm
"""),
    md("""
## Read the layer `municipalities`

The GeoPackage of `@@VO@@` holds two layers: `municipalities` (343 units) and `departments` (9). The codes are
text. The same table comes as CSV, GeoJSON and a zipped Shapefile on the dataset's Data page.
"""),
    code("""
g = gpd.read_file(fetch("@@WIDE@@"), layer="municipalities")
assert len(g) == 343 and g["ine_mun_id"].str.len().eq(6).all()
print(g.crs, g.shape)
print("statistics, one column per year:", sorted({c.rsplit("_", 1)[0] for c in g.columns if c[-4:].isdigit()}))
g[["geo_id", "ine_mun_id", "mun_name", "dept", "fifth", "ntl_mean_2013", "ntl_mean_2024", "ntl_pw_2024"]].head()
"""),
    md("""
## One statistic, 2024, on a log scale

`STAT` picks the column: `ntl_mean` (the plain mean of the light over land) or `ntl_pw` (the population-weighted
mean). Values span four orders of magnitude, so the colour follows a log scale. Units with no light at all (exactly
0, observed dark) are drawn apart: a log scale cannot place them.
"""),
    code("""
STAT = "ntl_mean"   # or "ntl_pw"
LABEL = {"ntl_mean": "Mean light over land", "ntl_pw": "Population-weighted mean light"}[STAT]

col = f"{STAT}_2024"
lit, dark = g[g[col] > 0], g[g[col] == 0]
fig, ax = plt.subplots(figsize=(7, 8))
lit.plot(column=col, cmap="inferno", ax=ax, linewidth=0.1, edgecolor="0.25", legend=True,
         norm=LogNorm(vmin=lit[col].quantile(0.005), vmax=lit[col].quantile(0.995)),
         legend_kwds={"label": "nW/cm²/sr (log scale)", "shrink": 0.6})
if len(dark):
    dark.plot(ax=ax, color="#1d3236", linewidth=0.1, edgecolor="0.25")
ax.set_title(f"{LABEL}, 2024 ({STAT}; {len(dark)} units dark)", loc="left")
ax.set_axis_off()
plt.show()
"""),
    md("""
## Change 2013 → 2024, inside the VIIRS era

Change in log points, ln(x₂₀₂₄ / x₂₀₁₃); +1 log point is +172 %. Both years are full VIIRS years. A unit dark at
either end has no log change and is drawn grey. A change map across the 2011 → 2012 seam would show the change of
instrument, not of the lights: across the seam, use a reharmonized dataset and its interval (below).
"""),
    code("""
ok = (g[f"{STAT}_2013"] > 0) & (g[f"{STAT}_2024"] > 0)
g["change"] = np.log(g[f"{STAT}_2024"].where(ok) / g[f"{STAT}_2013"].where(ok))   # NaN where dark at an end
fig, ax = plt.subplots(figsize=(7, 8))
g[ok].plot(column="change", cmap="BrBG_r", norm=TwoSlopeNorm(vmin=-1, vcenter=0, vmax=1), ax=ax,
           linewidth=0.1, edgecolor="0.25", legend=True,
           legend_kwds={"label": "log points (decline ← 0 → growth)", "shrink": 0.6})
g[~ok].plot(ax=ax, color="0.8", linewidth=0.1, edgecolor="0.25")
ax.set_title(f"Change in {STAT}, 2013 → 2024 ({int((~ok).sum())} units dark at an end, grey)", loc="left")
ax.set_axis_off()
plt.show()
g["change"].describe().round(3)
"""),
    md("""
## The departments

The layer `departments` carries each department's statistics, year by year: the statistic of all the department's
pixels, the values of `data/aggregates.csv` (not an average of its units' values).
"""),
    code("""
d = gpd.read_file(fetch("@@WIDE@@"), layer="departments")
agg = aggregates("@@VO@@")
a24 = agg[(agg["level"] == "dept") & (agg["year"] == 2024)].set_index("zone")[STAT]
print(len(d), "departments; equal to aggregates.csv:",
      bool(np.allclose(d.set_index(d["dept_code"].astype(str))[col].loc[a24.index], a24, rtol=1e-9)))
d.drop(columns="geometry").filter(regex="^dept|_2013$|_2024$").round(3)
"""),
    md("""
## Any statistic: the panel on the boundaries

The wide file carries the two evaluated statistics. For any other, pivot the panel to one column per year and merge
it on `geo_id` with the boundaries (`shared/boundaries/bolivia343.gpkg`, the same 343 units). Here the share of
each unit's land pixels above 0.4 nW (`share_lit`), a share between 0 and 1, on a linear scale. It is not evaluated,
and only the original datasets carry it.
"""),
    code("""
units = gpd.read_file(fetch("@@BOUNDARIES@@"))
S2 = "share_lit"   # or any statistic of the panel: "ntl_p99", "ntl_gini", "pop_share_lit", ...
w = panel("@@VO@@").pivot(index="geo_id", columns="year", values=S2).add_prefix(f"{S2}_")
m = units.merge(w, left_on="geo_id", right_index=True)
assert len(m) == 343

fig, ax = plt.subplots(figsize=(7, 8))
m.plot(column=f"{S2}_2024", cmap="magma", vmin=0, vmax=1, ax=ax, linewidth=0.1, edgecolor="0.25", legend=True,
       legend_kwds={"label": "share of land pixels above 0.4 nW", "shrink": 0.6})
ax.set_title(f"{S2}, 2024 (@@VO@@)", loc="left")
ax.set_axis_off()
plt.show()
"""),
    md("""
## The reharmonized file: values and intervals

The wide file of `@@VR@@` carries `ntl_mean_rh_<year>` and `ntl_pw_rh_<year>`, with the ends of their 95 %
intervals (`ntl_mean_rh_lo_<year>`, `ntl_mean_rh_hi_<year>`, …). In era 1 the ratio hi / lo is
exp(2 × 1.96 `link_sd`): how uncertain the unit's link is. It is widest where the unit's own light could not measure
the link. A unit at 0 that year has no interval to show (grey).
"""),
    code("""
r = gpd.read_file(fetch("@@WIDE_RH@@"), layer="municipalities")
Y = 2005
r["width"] = np.log(r[f"{STAT}_rh_hi_{Y}"] / r[f"{STAT}_rh_lo_{Y}"])   # = 2 x 1.96 x link_sd
fig, ax = plt.subplots(figsize=(7, 8))
r.plot(column="width", cmap="viridis", ax=ax, linewidth=0.1, edgecolor="0.25", legend=True,
       legend_kwds={"label": "ln(hi / lo) of the 95 % interval", "shrink": 0.6},
       missing_kwds={"color": "0.85", "edgecolor": "0.25", "linewidth": 0.1})
ax.set_title(f"Width of the 95 % interval of {STAT}_rh, {Y} ({int(r['width'].isna().sum())} units at 0, grey)", loc="left")
ax.set_axis_off()
plt.show()
r["width"].describe().round(2)
"""),
    md("""
Every year is a column of the same layer: `g.plot(column="ntl_pw_2017")`. Each of the four datasets ships the same
file (`<dataset>/maps/`) with its own values; see the [Data pages](@@SITE@@data/). When you publish a map, name the
dataset, the statistic and the version (NTL4Bolivia @@VERSION@@).
"""),
]

# --------------------------------------------------------------------------------------------- 03
NB03 = [
    header("03_compare_series.ipynb", "Comparing the two series: ranks and growth, never levels",
           "The VIIRS-like (radiance, nW/cm²/sr) and DMSP-like (digital numbers, DN) series measure light in different "
           "units. They can be compared by how they rank units and by how fast light grows, inside windows where both "
           "stay in one era. Here: the two original datasets, one statistic at a time."),
    code(SETUP_PY),
    md("""
## Both panels, side by side

`STAT` picks the statistic, the same in both series. `ntl_pw` is the population-weighted mean light: each light
pixel weighted by its WorldPop 2024 residents. Try `ntl_mean` (the other evaluated statistic) or `ntl_p99`.
Statistics defined by a threshold do not compare across series: the VIIRS-like `share_lit` counts pixels above
0.4 nW, the DMSP-like one pixels above DN 0.

Eras: VIIRS-like 1992–2011 | 2012–2024; DMSP-like 1992–2013 | 2014–2024. Before 2012 both are built from DMSP,
so their agreement there is not independent evidence.
"""),
    code("""
STAT = "ntl_pw"   # or "ntl_mean", "ntl_p99", "ntl_pw_p90", ...

cols = ["geo_id", "ine_mun_id", "mun_name", "year", "era", STAT]
pv, pdm = panel("@@VO@@"), panel("@@DO@@")
m = pv[cols].merge(pdm[cols].drop(columns=["ine_mun_id", "mun_name"]), on=["geo_id", "year"], suffixes=("_v", "_d"))
assert len(m) == 11_319
V, D = f"{STAT}_v", f"{STAT}_d"
m.head()
"""),
    md("""
## Rank agreement by year

Spearman's ρ (the Pearson correlation of ranks) between the two series, year by year, over the units above 0 in
**both** series that year. The DMSP-like series has many dark units before 2014; ties at zero would pile up and
distort ρ, so units at 0 are left out and the number of units kept is shown.
"""),
    code("""
def spearman(a, b):
    return a.rank().corr(b.rank())


def by_year(t):
    k = t[(t[V] > 0) & (t[D] > 0)]
    return pd.Series({"rho": spearman(k[V], k[D]), "n": len(k)})


rho = m.groupby("year")[[V, D]].apply(by_year)
fig, (ax, bx) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, height_ratios=[2, 1])
ax.plot(rho.index, rho["rho"], "o-", color="0.2", ms=4)
bx.bar(rho.index, rho["n"], color="0.7")
for a in (ax, bx):
    a.axvline(2011.5, color="#d98a26", lw=1, label="VIIRS-like seam (2011 → 2012)")
    a.axvline(2013.5, color="#27aa9c", lw=1, label="DMSP-like seam (2013 → 2014)")
    a.spines[["top", "right"]].set_visible(False)
ax.set(ylabel="Spearman ρ", ylim=(min(0.5, rho["rho"].min() - 0.05), 1), title=f"{STAT}: rank agreement of the two series")
bx.set(ylabel="units above 0 in both")
ax.legend(frameon=False, loc="lower left")
plt.show()
rho.loc[[1993, 2001, 2011, 2014, 2024]].round(3)
"""),
    md("""
## Growth in the common within-era windows

1993 → 2011 (both in their first era; 1993 avoids the partial VIIRS-like 1992) and 2014 → 2024 (both in their
second era). Change in log points; a unit at 0 at either end in either series has no log change and is left
out (the count is printed). Growth rates are unit-free, so the dashed 45° line is a fair reference; levels never are.
"""),
    code("""
def growth(y0, y1):
    w = m[m["year"].isin([y0, y1])].pivot(index="geo_id", columns="year", values=[V, D])
    keep = (w > 0).all(axis=1)
    print(f"{y0} → {y1}: {int((~keep).sum())} units at 0 at an end in either series left out, {int(keep.sum())} kept")
    w = w[keep]
    return pd.DataFrame({
        "viirs_like": np.log(w[(V, y1)] / w[(V, y0)]),
        "dmsp_like": np.log(w[(D, y1)] / w[(D, y0)]),
    })


fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, (y0, y1) in zip(axes, [(1993, 2011), (2014, 2024)]):
    gr = growth(y0, y1)
    ax.scatter(gr["viirs_like"], gr["dmsp_like"], s=10, color="0.3", alpha=0.6)
    lim = [gr.min().min(), gr.max().max()]
    ax.plot(lim, lim, ls="--", color="0.6", lw=1)
    ax.set(title=f"{STAT}, {y0} → {y1}  (Spearman ρ = {spearman(gr['viirs_like'], gr['dmsp_like']):.2f})",
           xlabel="VIIRS-like change, log points", ylabel="DMSP-like change, log points")
    ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.show()
"""),
    md("""
## Bolivia, indexed inside each window

Bolivia's value of the statistic, from each dataset's `data/aggregates.csv` (`level` = `nation`): the statistic of
all of Bolivia's pixels, computed directly (for the PW mean, the same as Σ(`ntl_pw` × `pop_wp_2024`) / Σ `pop_wp_2024`
over the 343 units, each series with its own weights). Each series is indexed to the first year of each window
= 100; the two series' levels are in different units and are never drawn together.
"""),
    code("""
def nation(dataset):
    a = aggregates(dataset)
    return a[a["level"] == "nation"].set_index("year")[STAT]


nat = pd.DataFrame({"v": nation("@@VO@@"), "d": nation("@@DO@@")})
if STAT in EVALUATED:   # a mean of Bolivia = the units' means weighted by n_px (plain) or pop_wp_2024 (PW)
    for p, s in ((pv, "v"), (pdm, "d")):
        t = p[p["year"] == 2024]
        wt = t["n_px"] if STAT == "ntl_mean" else t["pop_wp_2024"]
        assert np.isclose(nat.loc[2024, s], (t[STAT] * wt).sum() / wt.sum(), rtol=1e-9)

fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
for ax, (y0, y1) in zip(axes, [(1993, 2011), (2014, 2024)]):
    w = nat.loc[y0:y1]
    ax.plot(w.index, 100 * w["v"] / w["v"].iloc[0], color="#d98a26", lw=2, label="VIIRS-like")
    ax.plot(w.index, 100 * w["d"] / w["d"].iloc[0], color="#27aa9c", lw=2, ls="--", label="DMSP-like")
    ax.set(title=f"Bolivia, {STAT}: {y0} = 100", ylabel="index")
    ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.spines[["top", "right"]].set_visible(False)
axes[0].legend(frameon=False)
plt.tight_layout()
plt.show()
"""),
    md("""
The website's [Compare the two series](@@SITE@@compare-series/) page carries the same analysis for every pair of
datasets, and the [evaluation](@@EVALUATION@@) tests the plain mean and the PW mean of all four against the census
and the SDSN atlas. Name the datasets, the statistic and the version (NTL4Bolivia @@VERSION@@) when you report a
comparison.
"""),
]

# --------------------------------------------------------------------------------------------- 04
NB04_R = [
    header("04_quickstart_r.ipynb", "Quick start in R: pick a dataset, pick a statistic",
           "Read a panel with readr, list its statistics from the dictionary, follow La Paz through 33 years with "
           "ggplot2, rank 2024, compute change inside an era with dplyr, read Bolivia from `aggregates.csv`, and "
           "compute a reharmonized interval. In Colab, choose Runtime → Change runtime type → R."),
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
# The four datasets of NTL4Bolivia @@VERSION@@: two series, each original and reharmonized
datasets <- c("@@VO@@", "@@VR@@", "@@DO@@", "@@DR@@")
evaluated <- c("ntl_mean", "ntl_pw")   # the only statistics the common evaluation judged

read <- function(dataset, file, ...) {
  read_csv(paste0(base, dataset, "/data/", file), guess_max = 20000, show_col_types = FALSE, ...)
}
panel <- function(dataset) {
  read(dataset, "panel.csv", col_types = cols(geo_id = col_character(), ine_mun_id = col_character()))
}
aggregates <- function(dataset) read(dataset, "aggregates.csv", col_types = cols(zone = col_character()))
dictionary <- function(dataset) read(dataset, "variables.csv")
"""),
    md("""
## The panel

343 units × 33 years = 11,319 rows, one column per statistic. Read `geo_id` and `ine_mun_id` as character, or the
INE code loses its leading zero (`020101` is La Paz).
"""),
    code("""
df <- panel("@@VO@@")
stopifnot(nrow(df) == 11319, all(nchar(df$ine_mun_id) == 6), nrow(problems(df)) == 0)
dim(df)
"""),
    md("""
## Which statistics? Ask the dictionary

`data/variables.csv` lists every column with its label, units and definition. The statistics are the panel's
columns that are not keys, flags, logs or link terms. Only `ntl_mean` and `ntl_pw` were evaluated.
"""),
    code("""
not_stats <- paste0("^(geo_id|year|era|viirs_phase|vnl_phase|partial_year|ine_mun_id|mun_name|dept|fifth)$",
                    "|^(flag|ln|link|adj)_|_(lo|hi|rs|ds)$")
statistics <- function(dataset) {
  dictionary(dataset) |>
    filter(file == "data/panel.csv", !grepl(not_stats, variable)) |>
    select(variable, label, units)
}
cat_vo <- statistics("@@VO@@") |> mutate(evaluated = variable %in% evaluated)
cat_vo
"""),
    code("""
stat <- "ntl_mean"   # try "ntl_pw", "share_lit", "ntl_p99" or any statistic listed above
label <- cat_vo$label[cat_vo$variable == stat]
units <- coalesce(cat_vo$units[cat_vo$variable == stat], "")
cat(stat, ":", label, if (stat %in% evaluated) "(evaluated)" else "(not evaluated)", "\\n")
"""),
    md(ERA_NOTE),
    code("""
la_paz <- df |> filter(ine_mun_id == "020101")

ggplot(la_paz, aes(year, .data[[stat]])) +
  annotate("rect", xmin = 1991.5, xmax = 2011.5, ymin = -Inf, ymax = Inf, fill = "grey93") +
  annotate("text", x = c(2001.5, 2018), y = Inf, vjust = 1.5, size = 3,
           label = c("reconstructed from DMSP (era 1)", "VIIRS (era 2)")) +
  geom_vline(xintercept = 2011.5, colour = "grey35") +
  geom_vline(xintercept = 2016.5, colour = "grey50", linetype = "dotted") +
  geom_line(aes(group = era), colour = "#d98a26", linewidth = 0.9) +   # one line per era
  geom_point(aes(shape = factor(partial_year)), colour = "#d98a26", fill = "white", size = 2) +
  scale_shape_manual(values = c(`0` = 16, `1` = 21), labels = c("full year", "partial year"), name = NULL) +
  labs(x = NULL, y = units, title = paste0(label, "\\nNuestra Señora de La Paz (", stat, ")")) +
  theme_minimal()
"""),
    md("## The brightest units in 2024, by the statistic you picked"),
    code("""
df |>
  filter(year == 2024) |>
  slice_max(.data[[stat]], n = 10) |>
  select(ine_mun_id, mun_name, dept, all_of(stat))
"""),
    md("""
## Change inside one era, 2013 → 2024

Log points, ln(x₂₀₂₄ / x₂₀₁₃). A unit at 0 at either end has no log change and is left out. The largest changes
belong to units that were almost dark in 2013: large rates on tiny bases.
"""),
    code("""
change <- df |>
  filter(year %in% c(2013, 2024)) |>
  select(ine_mun_id, mun_name, dept, year, value = all_of(stat)) |>
  pivot_wider(names_from = year, values_from = value, names_prefix = "y") |>
  filter(y2013 > 0, y2024 > 0) |>
  mutate(log_change = log(y2024 / y2013), pct = 100 * expm1(log_change))
cat(nrow(change), "units above 0 at both ends; median change", round(median(change$log_change), 2), "log points\\n")
change |> arrange(desc(log_change)) |> head(10)
"""),
    md("""
## Departments and Bolivia

`data/aggregates.csv` holds the same statistics for the 9 departments (`level` = `dept`) and Bolivia
(`level` = `nation`): each the statistic of all the zone's pixels, not an average of units.
"""),
    code("""
aggregates("@@VO@@") |>
  filter(year == 2024) |>
  select(level, name, n_px, ntl_mean, ntl_pw, share_lit, ntl_p99)
"""),
    md("""
## Across the seam: a reharmonized interval

In `@@VR@@` the columns end in `_rh`. An era-1 value carries a 95 % interval: the value × exp(∓1.96 `link_sd_mean`)
for an area statistic, × exp(∓1.96 `link_sd_pw`) for a people statistic (`ntl_pw…`). The panel carries it for
`ntl_mean_rh` and `ntl_pw_rh` (`_lo`, `_hi`); here it is computed for the 99th percentile of land pixels.
"""),
    code("""
rh <- panel("@@VR@@")
rh |>
  filter(ine_mun_id == "020101", year %in% c(1993, 2005, 2011, 2013, 2024)) |>
  mutate(sd = if_else(era == 1, link_sd_mean, 0),
         ntl_p99_rh_lo = ntl_p99_rh * exp(-1.96 * sd), ntl_p99_rh_hi = ntl_p99_rh * exp(1.96 * sd),
         check = abs(ntl_mean_rh * exp(-1.96 * sd) / ntl_mean_rh_lo - 1) < 1e-9) |>
  select(year, era, ntl_p99_rh, ntl_p99_rh_lo, ntl_p99_rh_hi, check)
"""),
    md("""
In an original dataset, compare within one era only, never across 2011 → 2012; across the seam, use
`@@VR@@` and its 95 % interval (the evaluation found no dataset fit for growth across the seam). Before you use
the panel, read [Quality and limitations](@@QUALITY@@) and [which dataset for what](@@WHICH@@). Cite the dataset, the
statistic and the version (NTL4Bolivia @@VERSION@@).
"""),
]

# --------------------------------------------------------------------------------------------- 05
NB05 = [
    header("05_zonal_statistics.ipynb", "Zonal statistics: from night-light pixels to the published panel",
           "Open the yearly VIIRS-like raster of Bolivia, put the 343 units on its grid, and rebuild every zonal "
           "statistic of the panel with numpy, with the definitions of the NTL4Bolivia engine "
           "(`pipelines/lib/zonal.py`): the same values as the published panel and `aggregates.csv`. Then check the "
           "reharmonized rasters, and the DMSP-like series."),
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
LIT = {"viirs-like": {"lit": 0.4}, "dmsp-like": {"lit": 0, "litt": 9, "gt63": 63}}   # lit thresholds (strictly above)


def source(year, series="viirs-like"):
    \"\"\"One annual source raster, cropped to Bolivia (about 1-2 MB).\"\"\"
    return fetch(f"sources/{series}/ntl_{series.replace('-', '')}_bolivia_{year}.tif")


def aux(name, series="viirs-like"):
    \"\"\"A shared raster on the series' light grid: units, units_ee, water, salt, pop2024.\"\"\"
    return fetch(f"shared/rasters/{name}_{GRID[series]}.tif")


def read(path, band=1):
    with rasterio.open(path) as r:
        return r.read(band)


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
rad = src.read(1).astype("float64")   # the engine reduces float64 values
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

A pixel belongs to the unit that holds its centre, and to one unit only. `rasterio.features.rasterize` burns the
343 polygons onto the raster's grid as labels 1–343 (0 outside): the exact centre rule, which the project ships as
`shared/rasters/units_15s.tif`. Earth Engine, which computed the 1.0 panels, assigns a few border pixels
differently; its labels are `units_ee_15s.tif`, and every published statistic uses them. The exceptions are listed
in `shared/membership/`.
"""),
    code("""
mine = features.rasterize(((geom, i + 1) for i, geom in enumerate(units.geometry)),
                          out_shape=rad.shape, transform=src.transform, fill=0, dtype="int32")
exact = read(aux("units"))
lab = read(aux("units_ee")).astype("int64")
print("pixels where rasterio differs from units_15s:", int((mine != exact).sum()))
print("pixels where Earth Engine differs from the exact rule:", int((lab != exact).sum()), "of", int((lab > 0).sum()))
"""),
    md("""
## The engine: every statistic of a zone

Two families of statistics (the dataset's DATA_GUIDE §7 has the catalogue and the definitions):

- **Area statistics**, over the zone's **land pixels of the year**: each member pixel once, a dark pixel as 0;
  permanent water of that year (`water_15s.tif`, one band per year, `w1992` … `w2024`) and salt flats (`salt_15s.tif`,
  the share of the pixel meeting the salt-flat rule; half or more is salt) left out. The count `n_px`, the sum, the
  mean; the **population SD** (divided by n); the **quantiles of type 1** (Hyndman and Fan): the k-th smallest value
  with k = ⌈q·n/100⌉, always an observed pixel value, q = 0 the minimum, q = 100 the maximum; the CV (SD / mean) and
  the Gini (zeros included); and, for each lit threshold of the series (strictly above), the count, share, total
  and mean of the lit pixels.
- **People statistics**, over **all** the zone's member pixels (water and salt hold no people), each weighted by its
  WorldPop 2024 people (`pop2024_15s.tif`, the same weight in every year): the people, the pixel count, the PW mean,
  the PW SD, the **lower weighted quantiles** (the light of the q-th percentile person: the smallest value whose
  cumulative people, over the pixels ordered by light and then by pixel, reach q % of the zone's), and the people in
  lit pixels and their share.

`zone` labels each pixel with its zone, 1 … `nz` (0 outside). The same code serves units, departments and Bolivia.
"""),
    code("""
AREA_Q = {0: "ntl_min", 10: "ntl_p10", 25: "ntl_p25", 50: "ntl_p50", 75: "ntl_p75", 90: "ntl_p90", 99: "ntl_p99", 100: "ntl_max"}


def land(year, series="viirs-like"):
    \"\"\"Pixels that are not permanent water in `year` and not salt flat.\"\"\"
    with rasterio.open(aux("water", series)) as w:
        water = w.read(list(w.descriptions).index(f"w{year}") + 1)
    return (water == 0) & (read(aux("salt", series)) < 0.5)


def area_stats(x, zone, nz, keep, lit):
    \"\"\"The area statistics of each zone over its pixels in `keep` (land).\"\"\"
    k = keep & (zone > 0)
    z, v = zone[k] - 1, x[k]
    o = np.lexsort((v, z))                    # by zone, then by value
    z, v = z[o], v[o]
    n = np.bincount(z, minlength=nz)
    s = np.bincount(z, weights=v, minlength=nz)
    start = np.concatenate([[0], np.cumsum(n)[:-1]])
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = s / n
        sd = np.sqrt(np.bincount(z, weights=(v - mean[z]) ** 2, minlength=nz) / n)   # population SD
        out = {"n_px": n, "ntl_sum": s, "ntl_mean": mean, "ntl_sd": sd, "ntl_cv": np.where(mean > 0, sd / mean, np.nan)}
        for q, name in AREA_Q.items():
            kq = np.maximum(-(-q * n // 100), 1)          # k = ceil(q n / 100), at least the first value
            out[name] = v[start + kq - 1]
        i = np.arange(len(v)) - start[z] + 1             # rank within the zone
        g = np.bincount(z, weights=(2 * i - n[z] - 1) * v, minlength=nz)
        out["ntl_gini"] = np.where(s > 0, g / (n * s), np.nan)
        for name, thr in lit.items():
            hit = v > thr
            nk = np.bincount(z[hit], minlength=nz)
            sk = np.bincount(z[hit], weights=v[hit], minlength=nz)
            out.update({f"n_px_{name}": nk, f"share_{name}": nk / n, f"ntl_sum_{name}": sk,
                        f"ntl_mean_{name}": np.where(nk > 0, sk / np.maximum(nk, 1), np.nan)})
    return pd.DataFrame(out)


def people_stats(x, zone, nz, pop, thr):
    \"\"\"The people statistics of each zone over all its pixels, each weighted by its WorldPop 2024 people.\"\"\"
    f = np.flatnonzero(zone > 0)              # pixel index: breaks ties in light
    z, v, p = zone.ravel()[f] - 1, x.ravel()[f], pop.ravel()[f]
    P = np.bincount(z, weights=p, minlength=nz)
    with np.errstate(invalid="ignore", divide="ignore"):
        pw = np.bincount(z, weights=p * v, minlength=nz) / P
        lit = np.bincount(z, weights=p * (v > thr), minlength=nz)
        out = {"n_px_all": np.bincount(z, minlength=nz), "pop_wp_2024": P, "ntl_pw": pw,
               "ntl_pw_sd": np.sqrt(np.bincount(z, weights=p * (v - pw[z]) ** 2, minlength=nz) / P),
               "pop_lit": lit, "pop_share_lit": lit / P}
    o = np.lexsort((f, v, z))                 # by zone, then by light, then by pixel
    z, v, p = z[o], v[o], p[o]
    bounds = np.searchsorted(z, np.arange(nz + 1))
    for q in (10, 50, 90):
        out[f"ntl_pw_p{q}"] = np.full(nz, np.nan)
    for j in range(nz):
        cw = np.cumsum(p[bounds[j]:bounds[j + 1]])     # cumulative people, darkest pixel first
        if len(cw) and cw[-1] > 0:
            for q in (10, 50, 90):
                out[f"ntl_pw_p{q}"][j] = v[bounds[j] + np.searchsorted(cw, cw[-1] * q / 100)]
    return pd.DataFrame(out)


def gaps(mine, published):
    \"\"\"The largest relative gap of each statistic between `mine` and the published values (same rows).\"\"\"
    out = {}
    for c in mine.columns:
        a, b = mine[c].to_numpy(float), published[c].to_numpy(float)
        g = np.abs(a - b) / np.maximum(np.abs(b), 1e-12)
        g = np.where(np.isnan(a) & np.isnan(b), 0, np.where(np.isnan(a) | np.isnan(b), np.inf, g))
        out[c] = g.max()
    return pd.Series(out, name="largest relative gap")
"""),
    md("""
## Every statistic of the 343 units, from the pixels

Light per person (`ntl_pc_census`) is the total light over the unit's census population
(`shared/bolivia343_population_annual_census.csv`).
"""),
    code("""
pop = read(aux("pop2024")).astype("float64")
census = pd.read_csv(fetch("shared/bolivia343_population_annual_census.csv"), dtype={"geo_id": str})


def unit_stats(x, year, series="viirs-like", labels=None):
    \"\"\"Every statistic of the 343 units in `year`, in units.csv order.\"\"\"
    labels = lab if labels is None else labels
    p = pop if series == "viirs-like" else read(aux("pop2024", series)).astype("float64")
    t = pd.concat([area_stats(x, labels, 343, land(year, series), LIT[series]),
                   people_stats(x, labels, 343, p, LIT[series]["lit"])], axis=1)
    c = census[census["year"] == year].set_index("geo_id").loc[order["geo_id"], "pop_census"].to_numpy()
    return t.assign(ntl_pc_census=t["ntl_sum"] / c, geo_id=order["geo_id"]).set_index("geo_id")


mine = unit_stats(rad, YEAR)
pm = panel("@@VO@@")
p = pm[pm["year"] == YEAR].set_index("geo_id").loc[mine.index]
g = gaps(mine, p)
print(f"{len(g)} statistics of {YEAR} rebuilt; largest relative gap: {g.max():.1e}")
assert g.max() < 1e-9
print("pixel counts identical:", bool(g.filter(regex=r"^n_px").eq(0).all()))
g.sort_values(ascending=False).map("{:.1e}".format).to_frame()
"""),
    md("""
Every statistic of every unit is rebuilt. The gaps are rounding: the original panels keep 10 significant digits
(the reharmonized ones 15), and sums run in a different order. The only statistic of the panel not rebuilt here is
`ntl_pw_tv`, the PW mean with each year's WorldPop (2015–2024), which only Earth Engine computes.

## Departments and Bolivia, the same way

`aggregates.csv` holds the statistics of the 9 departments and of Bolivia, each over all of the zone's pixels: the
same code with the department (or the nation) as the zone. Bolivia's 99th percentile is that of all its land pixels,
not a summary of the units' 99th percentiles.
"""),
    code("""
dept_of = np.concatenate([[0], order["dept_code"].to_numpy()])    # unit label -> department code (1-9)
dzone = dept_of[lab]
nzone = (lab > 0).astype("int64")                                 # Bolivia: one zone
agg = aggregates("@@VO@@")
ay = agg[agg["year"] == YEAR]
for zone, nz, level, keys in ((dzone, 9, "dept", [str(i) for i in range(1, 10)]), (nzone, 1, "nation", ["BO"])):
    t = pd.concat([area_stats(rad, zone, nz, land(YEAR), LIT["viirs-like"]),
                   people_stats(rad, zone, nz, pop, LIT["viirs-like"]["lit"])], axis=1)
    pub = ay[ay["level"] == level].set_index("zone").loc[keys]
    print(f"{level}: largest relative gap over {t.shape[1]} statistics: {gaps(t, pub).max():.1e}")
print(f"Bolivia's 99th percentile of land pixels, {YEAR}: {ay.loc[ay['level'] == 'nation', 'ntl_p99'].item():.3f} nW; "
      f"the median of the units' ntl_p99: {p['ntl_p99'].median():.3f} nW")
"""),
    md("""
## One unit by hand: Nuestra Señora de La Paz

Its pixels are those with its label.
"""),
    code("""
i = int(np.flatnonzero(order["ine_mun_id"] == "020101")[0]) + 1     # its label
rows, cols = np.nonzero(lab == i)
r0, r1, c0, c1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
v = rad[(lab == i) & land(YEAR)]
lp = mine.iloc[i - 1]
print(f"{units['mun_name'].iloc[i - 1]}: {v.size:,} land pixels; mean {lp['ntl_mean']:.3f} nW, median {lp['ntl_p50']:.3f}, "
      f"99th percentile {lp['ntl_p99']:.2f}, maximum {lp['ntl_max']:.2f}; {lp['share_lit']:.0%} lit (above 0.4 nW)")
k = int(np.ceil(99 * v.size / 100))
print(f"the 99th percentile is the {k:,}th smallest of the {v.size:,} values:", np.sort(v)[k - 1] == lp["ntl_p99"])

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

Each reharmonized dataset ships its pixels too, one image per link family and year (`<dataset>/rasters/mean/` and
`rasters/pw/`, float64 Cloud-Optimized GeoTIFFs, NaN outside every unit). The **mean-link image** gives every area
statistic of the panel (`ntl_mean_rh`, `ntl_p99_rh`, …), the **PW-link image** every people statistic (`ntl_pw_rh`,
`ntl_pw_p90_rh`, …), with the same engine. In era 1 a pixel of the mean-link image is the source pixel times its
unit's mean link, exp(`link_ln_mean`); of the PW-link image, times exp(`link_ln_pw`). The files and their tags are
those of NTL4Bolivia 1.0, unchanged (the tag `dataset` names the 1.0 dataset of the family).
"""),
    code("""
Y1 = 2005
stem = "@@VR@@".replace("-", "_")
img = {}
for fam in ("mean", "pw"):
    with rasterio.open(fetch(f"@@VR@@/rasters/{fam}/ntl4bolivia_{stem}_{fam}_{Y1}.tif")) as r:
        print(fam, "|", r.tags()["meaning"][:110], "...")
        img[fam] = np.nan_to_num(r.read(1))

pr = panel("@@VR@@")
prh = pr[pr["year"] == Y1].set_index("geo_id").loc[order["geo_id"]]
a = area_stats(img["mean"], lab, 343, land(Y1), {}).set_index(order["geo_id"])
b = people_stats(img["pw"], lab, 343, pop, 0.4).set_index(order["geo_id"])
mine_rh = pd.concat([a.drop(columns=["ntl_cv", "ntl_gini"]).add_suffix("_rh").rename(columns={"n_px_rh": "n_px"}),
                     b[["n_px_all", "pop_wp_2024", "ntl_pw", "ntl_pw_sd", "ntl_pw_p10", "ntl_pw_p50", "ntl_pw_p90"]]
                     .add_suffix("_rh").rename(columns={"n_px_all_rh": "n_px_all", "pop_wp_2024_rh": "pop_wp_2024"})], axis=1)
g = gaps(mine_rh, prh)
print(f"{len(g)} statistics of @@VR@@ {Y1} rebuilt from its two images; largest relative gap: {g.max():.1e}")
assert g.max() < 1e-9

x = read(source(Y1)).astype("float64")
for fam in ("mean", "pw"):
    link = np.concatenate([[np.nan], np.exp(prh[f"link_ln_{fam}"].to_numpy())])[lab]
    k = (lab > 0) & (x > 0)
    print(f"{fam}-link pixel = source pixel x exp(link_ln_{fam}) of its unit:", bool(np.allclose(img[fam][k], x[k] * link[k])))
"""),
    md("""
## Thirty-three years from the rasters

Bolivia's mean light over land, year by year, straight from the 33 source rasters (about 35 MB in all), against
`aggregates.csv` (`level` = `nation`). The line breaks at the 2011 → 2012 seam: in an original dataset the two eras
are different instruments. 1992 and 2012 are partial years, hollow markers; the dotted line marks the January 2017
change of VIIRS input.
"""),
    code("""
nat = agg[agg["level"] == "nation"].set_index("year")["ntl_mean"]
rows = []
for year in range(1992, 2025):
    x = read(source(year)).astype("float64")
    rows.append({"year": year, "rasters": x[land(year) & (lab > 0)].mean(), "published": nat[year]})
ts = pd.DataFrame(rows)
ts["era"] = np.where(ts["year"] <= 2011, 1, 2)
print(f"largest relative gap: {(ts['rasters'] / ts['published'] - 1).abs().max():.1e}")

fig, ax = plt.subplots(figsize=(9, 4))
ax.axvspan(1991.5, 2011.5, color="0.93", zorder=0)
for era, e in ts.groupby("era"):
    ax.plot(e["year"], e["rasters"], color="#d98a26", lw=2, label="from the rasters" if era == 1 else None)
    ax.plot(e["year"], e["published"], color="0.25", lw=1, ls="--", label="aggregates.csv" if era == 1 else None)
    full, part = e[~e["year"].isin([1992, 2012])], e[e["year"].isin([1992, 2012])]
    ax.plot(full["year"], full["rasters"], "o", color="#d98a26", ms=4)
    ax.plot(part["year"], part["rasters"], "o", mfc="white", mec="#d98a26", ms=6)
ax.axvline(2011.5, color="0.35", lw=1)
ax.axvline(2016.5, color="0.5", lw=1, ls=":")
ax.set_ylabel("nW/cm²/sr")
ax.set_title("Bolivia's mean light over land (ntl_mean), @@VO@@", loc="left", pad=10)
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
plt.show()
"""),
    md("""
## The DMSP-like series works the same way

Its rasters hold digital numbers (DN) on a 30″ grid (about 928 m), with their own shared rasters (`*_30s.tif`) and
three lit thresholds: above DN 0 (`lit`), above DN 9 (`litt`) and above DN 63 (`gt63`). Its seam is 2013 → 2014, and
it has no partial years.
"""),
    code("""
dsrc = rasterio.open(source(YEAR, "dmsp-like"))
dlab = read(aux("units_ee", "dmsp-like")).astype("int64")
dmine = unit_stats(dsrc.read(1).astype("float64"), YEAR, "dmsp-like", labels=dlab)
dp = panel("@@DO@@")
dq = dp[dp["year"] == YEAR].set_index("geo_id").loc[dmine.index]
dg = gaps(dmine, dq)
print(dsrc.width, "x", dsrc.height, "pixels |", dsrc.tags()["units"])
print(f"{len(dg)} statistics of @@DO@@ {YEAR} rebuilt; largest relative gap: {dg.max():.1e}")
assert dg.max() < 1e-9
"""),
    md("""
## Try it

1. Rebuild 2024 and map a statistic: `units.assign(m=unit_stats(rad24, 2024)["ntl_p90"].to_numpy()).plot(column="m")`.
2. Leave the salt mask out (`keep = water == 0`). Which units change, and by how much?
3. Add a statistic of your own, say the 95th percentile of land pixels, with the same type-1 rule
   (`k = ceil(95 n / 100)`), and say clearly that it is yours, not NTL4Bolivia's.
4. Change 2014 → 2024 per unit from the rasters. Both years are VIIRS years; never compute a change across
   2011 → 2012 in an original dataset.

Before you use any of this, read [Quality and limitations](@@QUALITY@@). Cite the source series (Cheng et al.
2026; Chiovelli et al. 2026) and the NTL4Bolivia dataset, statistic and version (@@VERSION@@) you use.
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
