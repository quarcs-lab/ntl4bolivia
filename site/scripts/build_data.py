#!/usr/bin/env python
"""NTL4Bolivia 2.2: the website's data build.

Reads the four annual datasets (datasets/<id>/), the shared files (datasets/_shared/), the source rasters
(rasters/) and the common evaluation (evaluation/), never editing them, and writes what the site serves. The two
monthly datasets (2.1) are checked and written by build_monthly_data.py, called from here (app-data/v3/monthly.json,
ds/<monthly id>/..., public/data/<monthly id>/, the API's monthly endpoints):

  public/app-data/v3/        compact web data for the pages (meta.json, ds/<id>/..., unit/, bench, ...)
  public/data/<id>/          each dataset, mirrored byte for byte, plus maps/ (wide, ready to map)
  public/data/shared/        datasets/_shared mirrored, plus the boundaries as a GeoPackage
  public/data/sources/       the source rasters of both series (rasters/)
  public/data/evaluation/    the frozen criteria, the amendment, the results and the recommendation
  public/data/catalog.json   every published file, with its SHA-256, and public/data/SHA256SUMS
  public/api/                the JSON API (scripts/api.py: v2, and notices at v1)

The datasets, their statistics, the series and their eras come from pipelines/registry.py (DS, STATS);
the statistics' descriptions and caveats from scripts/stats_text.json. Every input is first checked against
its SHA256SUMS (strictly for the datasets and _shared: no file unlisted) and the evaluation against its lock
(evaluation/lock.py); the panels and aggregates are checked for balance, keys and their dictionaries; the
identities that tie the files together are asserted (total light = mean x pixels; reharmonized era 1 =
original x exp(link) for every scaled statistic, and = the original's for every inequality statistic; the interval of a reharmonized value; the departments' and
Bolivia's values against their units; the log offsets). Any failure stops the build.

The web data, one file per dataset and statistic (a statistic is loaded when the reader picks it):
  meta.json                   the units, departments, series, statistics, datasets (their statistics, columns,
                              domains, limitations, fitness, citation), the 1.0 -> 2.0 map
  ds/<id>/stat/<stat>.json    the 343 x 33 values (4 significant digits) and their yearly percentiles
  ds/<id>/agg.json            every statistic of the 9 departments and Bolivia (data/aggregates.csv); for the
                              reharmonized datasets the envelope of the additive ones (lo, hi)
  ds/<id>/link.json           (reharmonized) each unit's two links: the era-1 interval of any scaled statistic is
                              its value x exp(-/+ 1.96 link_sd of its family) (checked here on the panel's own)
  ds/<id>/anomalies/<stat>.json, ds/<id>/summary.json   the two evaluated statistics' anomaly flags; the notebooks'
  unit/<ine>.json             one unit: every statistic in the four datasets, census, assets, atlas, anomalies
  bench.json, evaluation.json, story.json, geo.topojson (scripts/geo.mjs)
  dict/...                    the data dictionary of the six datasets (build_dictionary.py, called from here)

Run after scripts/geo.mjs (it needs .cache/geo/mun_medium.geojson):
    uv run --project scripts scripts/build_data.py [--web-only] [--skip-api] [--api-only]

--web-only writes the web data only; --skip-api everything but the API; --api-only checks everything as usual but
writes only the API (public/api/), leaving the web data and the downloads of the last full run in place.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import math
import re
import shutil
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
PUB = SITE / "public"
DATA_OUT = PUB / "data"
APP = PUB / "app-data" / "v3"
CACHE = SITE / ".cache"
EVAL = ROOT / "evaluation"
SOURCES = ROOT / "rasters"
TEXT = json.loads((SITE / "scripts" / "stats_text.json").read_text(encoding="utf-8"))["stats"]
KEYS = {"geo_id": str, "ine_mun_id": str, "prov_id": str, "zone": str}
TOL = 1e-8                 # the original files are written to 10 significant digits
ZIP_DATE = (2026, 12, 4, 0, 0, 0)  # fixed, so that a zip's bytes repeat
WRITE = True               # False with --api-only: the web data are computed and checked but not written


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod   # dataclasses resolve their module by name
    spec.loader.exec_module(mod)
    return mod


REG = load_module("ntl4b_registry", ROOT / "pipelines" / "registry.py")
LOCK = load_module("ntl4b_eval_lock", EVAL / "lock.py")
YEARS = REG.YEARS
VERSION = REG.VERSION       # the annual datasets' version (their citations, the shapefile README)
RELEASE = REG.RELEASE       # the project's release (2.1: the monthly datasets): the site, the catalogue, the API
SERIES = REG.SERIES
STATS = REG.STATS
EVALUATED = REG.EVALUATED
HEADLINE = REG.HEADLINE
DS = dict(sorted(REG.DS.items(), key=lambda kv: kv[1].order))
MDS = dict(sorted(REG.MDS.items(), key=lambda kv: kv[1].order))     # the monthly datasets (2.1)
MSERIES = REG.MSERIES
SHARED = REG.SHARED
MONTHLY_EE = "ee_exports/viirs-like-monthly/"   # 1,179 files: served as one zip, not one by one
# the yearly WorldPop rasters of 2015-2023 (2.2; ~120 MB, read by the _tv statistics): in the repository, not on the site
# (like the monthly source rasters); the replication kit fetches them (replication_kit/fetch_monthly.py)
YEARLY_POP = re.compile(r"rasters/pop20(1[5-9]|2[0-3])_(15|30)s\.tif")
DEFAULT = {"ds": "viirs-like-original", "stat": REG.DEFAULT_STAT}
N, T = 343, len(YEARS)

ERA_ES = {"reconstructed from DMSP": "reconstruida desde DMSP", "VIIRS": "VIIRS", "DMSP-OLS": "DMSP-OLS",
          "derived from VIIRS": "derivada de VIIRS"}
LIMIT_TOPICS = [  # (topic, pattern on the QUALITY.md heading); the first match wins
    ("untested", r"other statistics"), ("seam", r"\bseam\b"), ("step", r"january 2017"), ("zeros", r"^zeros"),
    ("partial", r"nine-month"), ("model", r"partly a model"), ("water", r"water"), ("residents", r"without residents"),
    ("small", r"small units"), ("dmsp", r"dmsp-ols"), ("y2024", r"^2024"), ("weight", r"people weight"),
    ("link", r"not identified"), ("error", r"error model"), ("agg", r"^aggregates"),
    ("inequality", r"^inequality of light"), ("spread", r"spread of light"),
]
ATLAS_PROFILE = ["index_sdg", "sdg1_2_mpi", "sdg1_4_nbi", "sdg1_4_eep", "sdg1_4_ssb", "sdg7_1_cae", "sdg7_1_cep", "sdg11_1_ava", "sdg4_6_alf"]
EVAL_FILES = ["CRITERIA.md", "criteria.yaml", "criteria.lock", "lock.py", "amendments/2026-12-05.yaml",
              "amendments/2026-12-05.v1.sha256", "RECOMMENDATION.md", "scorecard.csv", "scorecard.md", "run.py",
              "results/recommendation.json"] + [f"results/{i}/{s}.json" for i in DS for s in EVALUATED] + [
              "amendments/2026-12-06-monthly.yaml", "MONTHLY.md", "monthly.py", "results/monthly/decision.json"] + [
              f"results/monthly/viirs-like-monthly-original/{s}.json" for s in EVALUATED]
# the additive statistics, whose departments' and Bolivia's values follow from the units' (the reharmonized
# envelope applies the same rule to the units' bounds): weighted mean (weight column), total, or a ratio of totals
ADDITIVE = {"ntl_mean": ("wmean", "n_px"), "ntl_pw": ("wmean", "pop_wp_2024"), "ntl_sum": ("sum", None),
            "ntl_pc_census": ("ratio", "pop_census")}


# ------------------------------------------------------------------------------------------------ #
def fail(msg: str) -> None:
    sys.exit(f"BUILD FAILED: {msg}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sums_of(folder: Path) -> dict[str, str]:
    out = {}
    for line in (folder / "SHA256SUMS").read_text().splitlines():
        if line.strip():
            digest, name = line.split(None, 1)
            out[name.strip()] = digest
    return out


def check_sums(folder: Path, strict: bool) -> dict[str, str]:
    """Every file listed matches, byte for byte; strict: and no file of the folder is unlisted."""
    sums = sums_of(folder)
    bad = [n for n, dg in sums.items() if not (folder / n).is_file() or sha256(folder / n) != dg]
    if bad:
        fail(f"{folder.name}: {len(bad)} files differ from SHA256SUMS, e.g. {bad[:3]}")
    if strict:
        present = {p.relative_to(folder).as_posix() for p in folder.rglob("*")
                   if p.is_file() and p.name not in ("SHA256SUMS", ".DS_Store") and "__pycache__" not in p.parts}
        if present - set(sums):
            fail(f"{folder.name}: files not in SHA256SUMS: {sorted(present - set(sums))[:5]}")
    print(f"  {folder.relative_to(ROOT)}: {len(sums)} files match SHA256SUMS{' (no file unlisted)' if strict else ''}")
    return sums


def sig(x, n=4):
    """Round to n significant digits; NaN -> None (JSON null)."""
    if x is None:
        return None
    x = float(x)
    if not math.isfinite(x):
        return None
    if x == 0:
        return 0
    return float(f"{x:.{n}g}")


def jdump(obj, path: Path) -> int:
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    if WRITE:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(s, encoding="utf-8")
    return len(s.encode())


def close(a, b, tol=TOL) -> np.ndarray:
    a, b = np.asarray(a, float), np.asarray(b, float)
    both_nan = np.isnan(a) & np.isnan(b)
    return both_nan | (np.abs(a - b) <= tol * np.maximum(1.0, np.maximum(np.abs(a), np.abs(b))))


def check(name: str, ok: bool, detail: str = "") -> None:
    if not ok:
        fail(f"identity {name} {detail}")
    print(f"  ok {name} {detail}")


def digits(st) -> int:
    """Significant digits of a statistic in the web data: more for totals and counts, which are summed or read whole."""
    return 7 if st.unit in ("count", "clusters", "persons", "sum") else 4


# ------------------------------------------------------------------------------------------------ #
# Reading
# ------------------------------------------------------------------------------------------------ #
def read_units() -> pd.DataFrame:
    u = pd.read_csv(SHARED / "units.csv", dtype=KEYS)
    if len(u) != N or u.geo_id.nunique() != N or not u.ine_mun_id.str.fullmatch(r"\d{6}").all():
        fail("units.csv: expected 343 units with 6-digit text ine_mun_id")
    if sorted(u.fifth.unique()) != [1, 2, 3, 4, 5]:
        fail("units.csv: fifth must be 1-5")
    return u


def balanced(df: pd.DataFrame, units: pd.DataFrame, name: str) -> pd.DataFrame:
    """The panel in the units' order, then by year; fails unless it is 343 x 33 with the units' keys."""
    if len(df) != N * T or set(df.geo_id) != set(units.geo_id) or sorted(df.year.unique()) != YEARS:
        fail(f"{name}: not a balanced 343 x 33 panel on the units of units.csv")
    idx = pd.MultiIndex.from_product([units.geo_id, YEARS], names=["geo_id", "year"])
    return df.set_index(["geo_id", "year"]).reindex(idx).reset_index()


def listed_columns(d, file: str) -> list[str]:
    dct = pd.read_csv(d.folder / "data" / "variables.csv", dtype=str).fillna("")
    return dct[dct.file == file].sort_values("position", key=lambda s: s.astype(int)).variable.tolist()


def read_panel(d, units: pd.DataFrame) -> pd.DataFrame:
    p = d.folder / "data" / "panel.csv"
    header = pd.read_csv(p, nrows=0).columns.tolist()
    df = balanced(pd.read_csv(p, dtype=KEYS, low_memory=False), units, f"{d.id}/data/panel.csv")
    missing = [d.col(s) for s in d.stats() if d.col(s) not in df]
    if missing:
        fail(f"{d.id}: statistics of the registry missing from the panel: {missing}")
    if listed_columns(d, "data/panel.csv") != header:
        fail(f"{d.id}: variables.csv does not list the panel's columns in order")
    ids = df[df.year == YEARS[-1]].set_index("geo_id")[["ine_mun_id", "mun_name", "dept"]]
    if not ids.equals(units.set_index("geo_id")[["ine_mun_id", "mun_name", "dept"]]):
        fail(f"{d.id}: unit keys or names differ from units.csv")
    if "fifth" in df and not (df.groupby("geo_id").fifth.first().reindex(units.geo_id).to_numpy() == units.fifth.to_numpy()).all():
        fail(f"{d.id}: fifth differs from units.csv")
    return df


def read_aggregates(d, units: pd.DataFrame) -> pd.DataFrame:
    """data/aggregates.csv: the 9 departments and Bolivia (zone 'BO'), 33 years each, the panel's statistics."""
    p = d.folder / "data" / "aggregates.csv"
    a = pd.read_csv(p, dtype=KEYS)
    zones = [str(int(c)) for c in sorted(units.dept_code.unique())] + ["BO"]
    if len(a) != len(zones) * T or set(a.zone) != set(zones) or sorted(a.year.unique()) != YEARS:
        fail(f"{d.id}/data/aggregates.csv: expected 9 departments and Bolivia x 33 years")
    missing = [d.col(s) for s in d.stats() if d.col(s) not in a]
    if missing:
        fail(f"{d.id}/data/aggregates.csv: statistics missing: {missing}")
    if listed_columns(d, "data/aggregates.csv") != pd.read_csv(p, nrows=0).columns.tolist():
        fail(f"{d.id}: variables.csv does not list the aggregates' columns in order")
    idx = pd.MultiIndex.from_product([zones, YEARS], names=["zone", "year"])
    return a.set_index(["zone", "year"]).reindex(idx).reset_index()


def cube(df: pd.DataFrame, col: str) -> np.ndarray:
    return df[col].to_numpy(dtype=float).reshape(N, T)


def zcube(a: pd.DataFrame, col: str) -> np.ndarray:
    """aggregates.csv as zones x years (the departments by code, then Bolivia)."""
    return a[col].to_numpy(dtype=float).reshape(-1, T)


def jcube(a: np.ndarray, n=4) -> list:
    return [[sig(v, n) for v in row] for row in a]


def dictionary(folder: Path, file: str) -> pd.DataFrame:
    dct = pd.read_csv(folder / "variables.csv" if folder == SHARED else folder / "data" / "variables.csv", dtype=str).fillna("")
    return dct[dct.file == file].set_index("variable")


def limits(d) -> list[dict]:
    """The QUALITY.md limitations register: code, heading and topic of each L-entry."""
    text = (d.folder / "QUALITY.md").read_text(encoding="utf-8")
    out = []
    for code, title in re.findall(r"^\*\*(L\d{2})\. ([^*]+?)\.?\*\*", text, flags=re.M):
        topic = next((t for t, pat in LIMIT_TOPICS if re.search(pat, title.lower())), None)
        if topic is None:
            fail(f"{d.id} QUALITY.md: no topic for {code} '{title}' (add it to LIMIT_TOPICS)")
        out.append({"code": code, "topic": topic, "title": title.strip()})
    if not out or len({x["topic"] for x in out}) != len(out):
        fail(f"{d.id} QUALITY.md: limitations missing or two with one topic")
    return out


def fitness(d) -> dict:
    """QUALITY.md §1: its bullets and its table (purpose, the recommended series of the dataset's series, and the
    evidence for each evaluated statistic of this dataset)."""
    text = (d.folder / "QUALITY.md").read_text(encoding="utf-8")
    sec = text.split("## 1. Fitness for use", 1)[1].split("\n## ", 1)[0].strip()
    bullets = [re.sub(r"\s+", " ", b).strip() for b in re.findall(r"^- (.+?)(?=\n- |\n\n|\Z)", sec, flags=re.M | re.S)]
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 2 + len(EVALUATED) and not set(cells[0]) <= set("-: ") and cells[0] != "purpose":
            rows.append({"purpose": cells[0], "recommended": cells[1].strip("`"),
                         "evidence": {s: cells[2 + k] for k, s in enumerate(EVALUATED)}})
    if len(rows) != 3 or len(bullets) < 2:
        fail(f"{d.id} QUALITY.md §1: parsed {len(rows)} rows and {len(bullets)} bullets, expected 3 and 2")
    return {"bullets": bullets, "rows": rows}


def cite(d) -> str:
    text = (d.folder / "README.md").read_text(encoding="utf-8")
    block = text.split("## Cite", 1)[1].strip().split("\n\n", 1)[0]
    s = " ".join(l.lstrip("> ").strip() for l in block.splitlines())
    s = re.sub(r"[*`]", "", s)
    if d.id not in s or VERSION not in s or not s.endswith(f"https://doi.org/{REG.DOI}"):
        fail(f"{d.id} README: the citation does not name the dataset and version, or does not end with the DOI")
    return s


def groups(units: pd.DataFrame) -> dict[str, np.ndarray]:
    g = {str(int(c)): (units.dept_code == c).to_numpy() for c in sorted(units.dept_code.unique())}
    g["BO"] = np.ones(N, bool)
    return g


def combine(rule: str, v: np.ndarray, w: np.ndarray | None, rows: np.ndarray) -> np.ndarray:
    """A department's (or Bolivia's) value from its units', per year, by the statistic's rule (ADDITIVE)."""
    vv = v[rows]
    if rule == "sum":
        return np.nansum(vv, 0)
    ww = w[rows]
    ok = np.isfinite(vv) & np.isfinite(ww)
    num, den = np.where(ok, vv * ww, 0).sum(0), np.where(ok, ww, 0).sum(0)   # ratio: light per person x people / people
    return np.where(den > 0, num / np.where(den > 0, den, 1), np.nan)


# ------------------------------------------------------------------------------------------------ #
def main() -> None:
    t0 = dt.datetime.now()
    global WRITE
    web_only, skip_api = "--web-only" in sys.argv, "--skip-api" in sys.argv or "--web-only" in sys.argv
    api_only = "--api-only" in sys.argv
    WRITE = not api_only
    medium = CACHE / "geo" / "mun_medium.geojson"
    if not medium.exists():
        fail("run scripts/geo.mjs first (.cache/geo/mun_medium.geojson is missing)")

    print("1. Integrity")
    dsums = {i: check_sums(d.folder, strict=True) for i, d in DS.items()}
    msums = MB.check_sums(B)
    shsums = check_sums(SHARED, strict=True)
    srcsums = check_sums(SOURCES, strict=False)
    missing = [f for f in EVAL_FILES if not (EVAL / f).is_file()]
    if missing:
        fail(f"evaluation: missing {missing}")
    bad = LOCK.problems()
    if bad:
        fail(f"evaluation: {bad} differ from criteria.lock (the criteria are frozen)")
    relabel = LOCK.relabel()
    if sorted((r["dataset"], r["statistic"]) for r in relabel.values()) != sorted((i, s) for i in DS for s in EVALUATED):
        fail("evaluation: the amendment's labels are not the four datasets x the evaluated statistics")
    print(f"  evaluation: {len(EVAL_FILES)} files present; the criteria and amendments 1 and 2 match criteria.lock")

    if not api_only:
        # earlier versions' web data (app-data/v2) and this build's own files; geo.topojson (scripts/geo.mjs, run first) stays
        for p in (PUB / "app-data").glob("*"):
            if p != APP:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
        for p in APP.glob("*"):
            if p.name != "geo.topojson":
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    if not web_only and not api_only:
        shutil.rmtree(DATA_OUT, ignore_errors=True)

    print("2. Panels and aggregates")
    units = read_units()
    panels = {i: read_panel(d, units) for i, d in DS.items()}
    aggs = {i: read_aggregates(d, units) for i, d in DS.items()}
    summaries = {i: json.loads((d.folder / "validation" / "notebook_summary.json").read_text()) for i, d in DS.items()}
    popc = balanced(pd.read_csv(SHARED / "bolivia343_population_annual_census.csv", dtype=KEYS), units, "population_annual_census")
    print(f"  {len(panels)} panels and their aggregates: 343 x 33 and 10 x 33, keys and dictionaries agree")
    mpanels = {i: MB.read_panel(B, d, units) for i, d in MDS.items()}
    maggs = {i: MB.read_aggregates(B, d, units) for i, d in MDS.items()}
    print(f"  {len(mpanels)} monthly panels and their aggregates: 343 x 393 and 10 x 393, keys and dictionaries agree")

    print("3. Identities")
    G = groups(units)
    W = {}
    for s, ser in SERIES.items():
        o, r = DS[f"{s}-original"], DS[f"{s}-reharmonized"]
        po, pr = panels[o.id], panels[r.id]
        check(f"{s} ntl_sum = ntl_mean x n_px", close(po.ntl_sum, po.ntl_mean * po.n_px).all())
        pw = cube(po, "pop_wp_2024")
        check(f"{s} pop_wp_2024 fixed over the years", (pw == pw[:, :1]).all())
        wp = summaries[o.id]["statistics"]["ntl_pw"]["validation"]["D"]["wp_total"]
        check(f"{s} WorldPop 2024 total = the notebook summary", bool(close(pw[:, -1].sum(), wp)), f"({pw[:, -1].sum():,.0f})")
        for c in ("n_px", "n_px_all", "pop_wp_2024"):
            check(f"{s} {c} identical in both kinds", bool((po[c].to_numpy() == pr[c].to_numpy()).all()))
        W[s] = {"n_px": cube(po, "n_px"), "pop_wp_2024": pw, "pop_census": cube(popc, "pop_census")}
        e1 = (pr.year <= ser.era1[1]).to_numpy() & ~((s == "dmsp-like") & (pr.year == 2009)).to_numpy()
        scaled = [st for st in r.stats() if st.kind != "size" and not st.shape]
        bad = [st.id for st in scaled
               if not close(pr[r.col(st)][e1], po[st.id][e1] * np.exp(pr[f"link_ln_{st.family}"][e1])).all()]
        check(f"{r.id} era 1 = original x exp(link of the family), {len(scaled)} statistics", not bad, str(bad) if bad else "")
        # 2.2: an inequality statistic ignores scale, and era 1 of the reharmonized image is the source times one factor
        # per unit, so there it equals the original's (D42)
        shape = [st for st in r.stats() if st.shape]
        bad = [st.id for st in shape if not close(pr[r.col(st)][e1], po[st.id][e1]).all()]
        check(f"{r.id} era 1: each inequality statistic = the original's, {len(shape)} statistics", not bad, str(bad) if bad else "")
        for w, h in HEADLINE.items():
            v, lo, hi = pr[r.col(h)], pr[f"{r.col(h)}_lo"], pr[f"{r.col(h)}_hi"]
            sd, ea = pr[f"link_sd_{w}"], (pr.year <= ser.era1[1]).to_numpy()
            check(f"{r.id} {h}: lo <= value <= hi", bool(((lo <= v + 1e-12) & (v <= hi + 1e-12)).all()))
            check(f"{r.id} {h}: flag_rh_dark_{w} => 0", bool((v[pr[f"flag_rh_dark_{w}"] == 1] == 0).all()))
            ok = close(lo[ea], v[ea] * np.exp(-1.96 * sd[ea]), 1e-12).all() and close(hi[ea], v[ea] * np.exp(1.96 * sd[ea]), 1e-12).all() \
                and bool((lo[~ea] == v[~ea]).all() and (hi[~ea] == v[~ea]).all())
            check(f"{r.id} {h}: interval = value x exp(-/+1.96 link_sd_{w}) in era 1, the value in era 2", ok)
        for d in (o, r):
            a, p = aggs[d.id], panels[d.id]
            for st_id, (rule, wcol) in ADDITIVE.items():
                col = d.col(st_id)
                got = np.vstack([combine(rule, cube(p, col if rule != "ratio" else col), W[s][wcol] if wcol else None, rows) for rows in G.values()])
                check(f"{d.id} departments and Bolivia: {col} from the units ({rule})", close(got, zcube(a, col), 1e-9).all())
    eps = {}
    for i, d in DS.items():
        for st in EVALUATED:
            col = d.col(st)
            e = summaries[i]["statistics"][st]["anomalies"]["series"]["eps"][col]
            x = panels[i][col].to_numpy(float)
            check(f"{i} {col} log offset = 0.1 x median positive", bool(close(e, 0.1 * float(np.median(x[x > 0])), 1e-6)), f"({e:.4g})")
            eps[(i, st)] = e
    MW = MB.identities(B, units, mpanels, maggs, panels, popc)

    print("4. Web data")
    sizes: dict[str, int] = {}
    geo = gpd.read_file(SHARED / "boundaries" / "bolivia343.geojson").merge(units, on="geo_id", validate="1:1")
    geo = geo.set_index("geo_id").loc[units.geo_id].reset_index()
    pts = geo.to_crs(4326).representative_point()
    bnd = geo.bounds
    dup = units.mun_name.value_counts()
    meta = {
        "version": RELEASE, "built": dt.date.today().isoformat(), "years": YEARS, "default": DEFAULT, "order": list(DS),
        "depts": [{"code": int(c), "name": n, "n": int(k)} for (c, n), k in units.groupby(["dept_code", "dept"]).size().items()],
        "units": [{"g": r.geo_id, "i": r.ine_mun_id, "n": r.mun_name, "a": r.mun_name_ascii, "d": int(r.dept_code),
                   "t": r.unit_type, "area": sig(r.area_geod_km2), "q": int(r.fifth), "p": r.prov_id,
                   "pop24": round(float(W["viirs-like"]["pop_wp_2024"][k, -1])),
                   "popc24": round(float(W["viirs-like"]["pop_census"][k, -1])),
                   "c": [round(pts.iloc[k].x, 4), round(pts.iloc[k].y, 4)], "b": [round(v, 4) for v in bnd.iloc[k].tolist()]}
                  for k, r in enumerate(units.itertuples())],
        "shared_names": sorted(dup[dup > 1].index.tolist()),
        "series": {}, "stats": {}, "stat_order": list(STATS), "datasets": {},
        "units_text": {s: {"bright": ser.unit, "bright_short": ser.unit_short, "sum": f"{ser.unit} × pixels",
                           "sum_short": f"{ser.unit_short} × px", "pc": f"{ser.unit} × pixels per person",
                           "pc_short": f"{ser.unit_short} × px / person"} for s, ser in SERIES.items()},
        "menu_rule": REG.MENU_RULE,
        "v1": REG.V1,
    }
    for s, ser in SERIES.items():
        meta["series"][s] = {
            "key": s, "label": ser.label, "source": ser.source, "doi": ser.doi, "unit": ser.unit, "unit_short": ser.unit_short,
            "grid": ser.grid, "pixel": ser.pixel, "seam": list(ser.seam), "partial": list(ser.partial_years), "step": 2017,
            "eras": [{"id": k + 1, "from": e[0], "to": e[1], "en": n, "es": ERA_ES[n]}
                     for k, (e, n) in enumerate(zip((ser.era1, ser.era2), ser.era_names))],
            "lit": ser.lit,
        }
    if set(TEXT) != set(STATS):
        fail(f"stats_text.json and registry.STATS differ: {sorted(set(TEXT) ^ set(STATS))}")
    noted = [k for k, st in STATS.items() if st.menu and (TEXT[k]["en"].get("note") or TEXT[k]["es"].get("note"))]
    if noted:
        fail(f"stats_text.json: {noted} are in the menu but carry a note on why they are left out of it")
    for k, st in STATS.items():
        tx = TEXT[k]
        meta["stats"][k] = {
            "id": k, "family": st.family, "kind": st.kind, "unit": st.unit, "scale": st.scale, "rh": st.rh, "shape": st.shape,
            "view": st.view, "menu": st.menu,
            "evaluated": st.evaluated, "series": list(st.series), "years": list(st.years), "source": st.source,
            "threshold": st.threshold, "q": st.q, "limit": tx["limit"],
            "en": {"name": st.en[0], "short": st.en[1], **tx["en"]}, "es": {"name": st.es[0], "short": st.es[1], **tx["es"]},
        }

    def domain(a: np.ndarray) -> dict:
        v = a[np.isfinite(a)]
        pos = v[v > 0]
        return {"min": sig(v.min()) if v.size else None, "max": sig(v.max()) if v.size else None,
                "p005": sig(np.quantile(pos, 0.005)) if pos.size else None,
                "p995": sig(np.quantile(pos, 0.995)) if pos.size else None,
                "eps_auto": sig(0.1 * float(np.median(pos))) if pos.size else None,
                # the colour classes of a linear statistic: the 8 inner ninths of its positive unit-years (all 33 years)
                "q9": [sig(float(q)) for q in np.quantile(pos, [k / 9 for k in range(1, 9)])] if pos.size else None}

    def bands(a: np.ndarray, n: int) -> list:
        return [{"year": y, **{f"p{q}": (sig(float(np.nanpercentile(a[:, j], q)), n) if np.isfinite(a[:, j]).any() else None)
                               for q in (10, 25, 50, 75, 90)}} for j, y in enumerate(YEARS)]

    zone_codes = list(G)
    for i, d in DS.items():
        df, a, dct = panels[i], aggs[i], dictionary(d.folder, "data/panel.csv")
        key = APP / "ds" / i
        s = d.series.key
        lim = limits(d)
        topics = {x["topic"] for x in lim}
        cat = {c["statistic"]: c for c in summaries[i]["overview"]["catalogue"]}
        # the inequality statistics are in their own notebook's catalogue (build_inequality.py): its 'one value, last' is 2024
        for c in json.loads((d.folder / "validation" / "inequality_summary.json").read_text())["catalogue"]:
            cat.setdefault(c["statistic"], {"one value 2024": c["one value, last"], "missing": c["missing"],
                                            "zero 2024": float(np.mean(cube(df, c["column"])[:, -1] == 0))})
        vars_meta, agg = {}, {"stats": [st.id for st in d.stats()], "zones": zone_codes, "v": {}, "lo": {}, "hi": {}}
        for st in d.stats():
            col = d.col(st)
            if TEXT[st.id]["limit"] not in topics:
                fail(f"stats_text.json: {st.id} cites the limitation '{TEXT[st.id]['limit']}', which {i} does not have")
            c3 = cube(df, col)
            r = dct.loc[col]
            c = cat.get(st.id, {})
            vars_meta[st.id] = {"col": col, "label": r.label, "units": r.units, "definition": r.definition[:700],
                                "eps": sig(eps[(i, st.id)], 6) if st.id in EVALUATED else None, **domain(c3),
                                "one2024": sig(c.get("one value 2024"), 3), "zero2024": sig(c.get("zero 2024"), 3),
                                "missing": sig(c.get("missing"), 3)}
            n = digits(st)
            sizes.setdefault("ds/*/stat/*", 0)
            sizes["ds/*/stat/*"] += jdump({"stat": st.id, "col": col, "data": jcube(c3, n), "bands": bands(c3, n)},
                                          key / "stat" / f"{st.id}.json")
            z = zcube(a, col)
            agg["v"][st.id] = {zc: [sig(x, n) for x in z[k]] for k, zc in enumerate(zone_codes)}
            if d.rh and st.id in ADDITIVE:   # the envelope: every unit at the end of its era-1 interval
                rule, wcol = ADDITIVE[st.id]
                sd = cube(df, f"link_sd_{st.family}")
                e1 = np.array([y <= d.series.era1[1] for y in YEARS])
                for b, sgn in (("lo", -1), ("hi", 1)):
                    cb = np.where(e1[None, :], c3 * np.exp(sgn * 1.96 * sd), c3)
                    env = np.vstack([combine(rule, cb, W[s][wcol] if wcol else None, rows) for rows in G.values()])
                    agg[b][st.id] = {zc: [sig(x, n) for x in env[k]] for k, zc in enumerate(zone_codes)}
        sizes[f"ds/{i}/agg.json"] = jdump(agg, key / "agg.json")
        if d.rh:
            first = df[df.year == YEARS[0]]
            link = {"era1": list(d.series.era1)}
            for w in HEADLINE:
                link[w] = {"ln": [sig(x, 6) for x in first[f"link_ln_{w}"]], "sd": [sig(x, 4) for x in first[f"link_sd_{w}"]],
                           "csd": [sig(x, 4) for x in first[f"link_common_sd_{w}"]], "id": [int(x) for x in first[f"link_identified_{w}"]],
                           "dark": jcube(cube(df, f"flag_rh_dark_{w}"), 1)}
            sizes[f"ds/{i}/link.json"] = jdump(link, key / "link.json")
        for st in EVALUATED:
            sizes.setdefault("ds/*/anomalies/*", 0)
            sizes["ds/*/anomalies/*"] += jdump(anomaly_data(d, st, units), key / "anomalies" / f"{st}.json")
        sizes[f"ds/{i}/summary.json"] = jdump(summaries[i], key / "summary.json")
        meta["datasets"][i] = {
            "id": i, "series": s, "kind": d.kind, "order": d.order, "version": d.version, "stem": d.stem,
            "title": {"en": d.title, "es": title_es(d)}, "stats": [st.id for st in d.stats()],
            "vars": vars_meta, "limits": lim, "fitness": fitness(d), "cite": cite(d),
            "anomalies": {st: {"rows": int(summaries[i]["statistics"][st]["anomalies"]["flags"]["rows"]),
                               "candidates": int(summaries[i]["statistics"][st]["anomalies"]["flags"]["candidates"])} for st in EVALUATED},
        }

    # per-unit files, benchmarks, evaluation, story
    census = pd.read_csv(SHARED / "bolivia343_census_benchmarks.csv", dtype=KEYS)
    assets = pd.read_csv(SHARED / "bolivia343_census_assets.csv", dtype=KEYS)
    atlas = pd.read_csv(SHARED / "bolivia343_sdsn_atlas_benchmarks.csv", dtype={**KEYS, "ref_period": str}, low_memory=False)
    ameta = atlas.drop_duplicates("indicator").set_index("indicator")
    if set(ATLAS_PROFILE) - set(ameta.index):
        fail(f"atlas: profile indicators not in the atlas file: {sorted(set(ATLAS_PROFILE) - set(ameta.index))}")
    anoms = {i: pd.read_csv(d.folder / "validation" / "anomalies.csv", dtype=KEYS) for i, d in DS.items()}
    cubes = {i: {st.id: cube(panels[i], d.col(st)) for st in d.stats()} for i, d in DS.items()}
    for k, r in enumerate(units.itertuples()):
        g = r.geo_id
        cz, az = census[census.geo_id == g].sort_values("census_year"), assets[assets.geo_id == g].sort_values("census_year")
        tz = atlas[(atlas.geo_id == g) & atlas.indicator.isin(ATLAS_PROFILE)]
        sizes.setdefault("unit/*", 0)
        sizes["unit/*"] += jdump({
            "values": {i: {st.id: [sig(x, digits(st)) for x in cubes[i][st.id][k]] for st in d.stats()} for i, d in DS.items()},
            "census": [{"y": int(x.census_year), "pop": sig(x.pop_census, 7), "elec": sig(x.elec_rate), "grid": sig(x.elec_grid_rate)}
                       for x in cz.itertuples()],
            "assets": [{"y": int(x.census_year), "index": sig(x.asset_index), "elec": sig(x.electricity), "internet": sig(x.internet),
                        "fridge": sig(x.fridge), "tv": sig(x.tv)} for x in az.itertuples()],
            "atlas": {kk: {str(int(x.atlas_year)): sig(x.value) for x in tz[tz.indicator == kk].itertuples()} for kk in ATLAS_PROFILE},
            "anomalies": {i: {st: [{"y": int(x.year), "w": str(x.window), "t": x.anomaly_type, "tag": "" if pd.isna(x.context_tag) else x.context_tag,
                                    "c": int(x.corroboration)} for x in a[(a.geo_id == g) & (a.statistic == st)].sort_values("year").itertuples()]
                              for st in EVALUATED} for i, a in anoms.items()},
        }, APP / "unit" / f"{r.ine_mun_id}.json")
    meta["atlas"] = {kk: {"title": ameta.at[kk, "title"], "sdg": int(ameta.at[kk, "sdg"]), "sign": int(ameta.at[kk, "expected_sign"])}
                     for kk in ATLAS_PROFILE}
    sizes["bench.json"] = jdump(bench_data(units, census, assets, atlas), APP / "bench.json")
    sizes["evaluation.json"] = jdump(evaluation_data(relabel), APP / "evaluation.json")
    sizes["story.json"] = jdump(story_numbers(units, panels), APP / "story.json")
    mmeta = MB.web(B, units, mpanels, maggs, MW, sizes)
    DICT.web(B, units, panels, aggs, mpanels, maggs, sizes)
    meta["monthly"] = {"version": REG.RELEASE, "order": list(MDS),
                       "titles": {i: {"en": d.title, "es": MB.title_es(d)} for i, d in MDS.items()}}
    sizes["meta.json"] = jdump(meta, APP / "meta.json")
    for f, b in sizes.items():
        print(f"  {f}: {b / 1024:,.0f} KB")
    print(f"  total {sum(sizes.values()) / 1e6:,.1f} MB")
    if web_only:
        print(f"done (web data only) in {(dt.datetime.now() - t0).seconds} s")
        return

    if api_only:
        print("5. Downloads: skipped (--api-only)")
    else:
        downloads(units, panels, aggs, geo, medium, dsums, shsums, srcsums, mpanels, maggs, msums)
    if skip_api:
        print(f"done (no API) in {(dt.datetime.now() - t0).seconds} s")
        return
    print("6. JSON API (public/api/v2/, and notices at public/api/v1/)")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from api import build_api
    api_out = PUB / "api"
    shutil.rmtree(api_out, ignore_errors=True)
    asz = build_api(api_out, dict(DS=DS, STATS=STATS, SERIES=SERIES, YEARS=YEARS, VERSION=RELEASE, EVALUATED=EVALUATED,
                                  HEADLINE=HEADLINE, V1=REG.V1, REG=REG, units=units, panels=panels, aggs=aggs, W=W, meta=meta,
                                  census=census, assets=assets, atlas=atlas, ATLAS_PROFILE=ATLAS_PROFILE, EVAL=EVAL, ROOT=ROOT,
                                  relabel=relabel, MDS=MDS, MSERIES=MSERIES, MONTHS=REG.MONTHS, mpanels=mpanels, maggs=maggs, mmeta=mmeta))
    for f, b in asz.items():
        print(f"  {f}: {b / 1024:,.0f} KB")
    print(f"  total {sum(asz.values()) / 1e6:,.1f} MB")
    print(f"done in {(dt.datetime.now() - t0).seconds} s")


def downloads(units, panels, aggs, geo, medium, dsums, shsums, srcsums, mpanels, maggs, msums) -> None:
    print("5. Downloads")
    catalog: list[dict] = []
    build_downloads(catalog, units, panels, aggs, geo, medium, dsums, shsums, srcsums)
    MB.downloads(B, catalog, units, mpanels, maggs, geo, msums)
    finish_catalog(catalog)
    print(f"  {len(catalog)} files, {sum(e['bytes'] for e in catalog) / 1e6:,.1f} MB")

    # the executed notebooks link to the evaluation by its repository path (../../../evaluation/...), which on the site,
    # where datasets/<id>/ is served at data/<id>/, lands on /evaluation/: serve the evaluation files there too
    ev_pub = PUB / "evaluation"
    shutil.rmtree(ev_pub, ignore_errors=True)
    for f in EVAL_FILES:
        (ev_pub / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(EVAL / f, ev_pub / f)
    print(f"  evaluation files also at /evaluation/ for the notebooks' links: {sum(1 for _ in ev_pub.rglob('*') if _.is_file())}")



def title_es(d) -> str:
    return f"{d.series.label}, {'original' if d.kind == 'original' else 'rearmonizado'}"


def anomaly_data(d, stat: str, units) -> dict:
    """The anomaly table of one evaluated statistic, compacted: dictionaries for the repeated strings, one row per
    flag and window."""
    a = pd.read_csv(d.folder / "validation" / "anomalies.csv", dtype=KEYS)
    if set(a.statistic) != set(EVALUATED):
        fail(f"{d.id} anomalies: statistics {set(a.statistic)}, expected {EVALUATED}")
    a = a[a.statistic == stat]
    idx = {g: n for n, g in enumerate(units.geo_id)}
    types = sorted(a.anomaly_type.unique())
    windows = sorted(a.window.astype(str).unique())
    tags = sorted({t for x in a.context_tag.fillna("") for t in x.split("+") if t})
    if len(tags) > 30:
        fail("anomalies: too many context tags for a bitmask")
    rows = []
    for x in a.itertuples():
        tg = [t for t in str(x.context_tag).split("+") if t and t != "nan"]
        rows.append([idx[x.geo_id], int(x.year), types.index(x.anomaly_type), windows.index(str(x.window)), sig(x.score, 3),
                     sig(x.effect, 3), sum(1 << tags.index(t) for t in tg), int(x.corroboration), str(x.era), str(x.detail)])
    return {"stat": stat, "col": d.col(stat), "cols": ["u", "y", "type", "win", "score", "effect", "tags", "corrob", "era", "detail"],
            "types": types, "windows": windows, "tags": tags, "rows": rows}


def bench_data(units, census, assets, atlas) -> dict:
    """Benchmarks for the Validation page, as arrays in the units' order (meta.units)."""
    idx = {g: n for n, g in enumerate(units.geo_id)}

    def arr(df, col):
        out = [None] * N
        for g, v in zip(df.geo_id, df[col]):
            out[idx[g]] = sig(v, 6) if pd.notna(v) else None
        return out

    out = {"census": {}, "assets": {}, "atlas": {"ind": [], "v": {}}, "gdp": {}}
    for y, g in census.groupby("census_year"):
        out["census"][str(int(y))] = {"pop": arr(g, "pop_census"), "elec": arr(g, "elec_rate"), "grid": arr(g, "elec_grid_rate")}
    for y, g in assets.groupby("census_year"):
        out["assets"][str(int(y))] = {"index": arr(g, "asset_index"), "internet": arr(g, "internet")}
    m = atlas.drop_duplicates("indicator").set_index("indicator")
    for ind in sorted(m.index, key=lambda a: (int(m.at[a, "sdg"]), a)):
        r = m.loc[ind]
        out["atlas"]["ind"].append({"k": ind, "t": r.title, "sdg": int(r.sdg), "kind": r.kind, "fam": r.family, "sign": int(r.expected_sign)})
        out["atlas"]["v"][ind] = {str(int(y)): arr(gy, "value") for y, gy in atlas[atlas.indicator == ind].groupby("atlas_year")}
    gdp = pd.read_csv(SHARED / "bolivia_dept_gdp_ine.csv")
    for dcode, g in gdp.groupby("dept_code"):
        out["gdp"][str(int(dcode))] = [{"y": int(x.year), "gdp": sig(x.gdp_mp, 6), "extr": sig(x.gdp_extractive, 6), "p": int(x.preliminary)}
                                       for x in g.sort_values("year").itertuples()]
    if len(out["atlas"]["ind"]) != 68:
        fail(f"atlas: {len(out['atlas']['ind'])} indicators, expected 68")
    return out


def evaluation_data(relabel: dict) -> dict:
    """The common evaluation as the site shows it: the frozen criteria's hashes, the amendment's labels (each
    evaluated series is `<dataset>/<statistic>`), every series' results, and the recommendation with its trail."""
    head = (EVAL / "criteria.yaml").read_text().split("\ndatasets:", 1)[0]
    frozen = re.search(r"^frozen:\s*(\S+)", head, re.M).group(1)
    seed = int(re.search(r"^seed:\s*(\d+)", head, re.M).group(1))
    labels = [r["label"] for r in relabel.values()]
    return {"frozen": frozen, "seed": seed, "amendment": {"date": "2026-12-05", "labels": labels,
                                                           "frozen_labels": {r["label"]: k for k, r in relabel.items()}},
            "lock": [{"sha256": h, "path": f, "prefix": n} for h, f, n in LOCK.entries()],
            "results": {lab: json.loads((EVAL / "results" / f"{lab}.json").read_text()) for lab in labels},
            "recommendation": json.loads((EVAL / "results" / "recommendation.json").read_text()),
            "monthly": monthly_eval()}


def monthly_eval() -> dict:
    """Amendment 2's seam check of the monthly datasets, as the evaluation page shows it: the rule's verdict
    (evaluation/results/monthly/decision.json) and, for each run, M1–M4 by fifth. The original's runs are the
    evaluation's own results; the reharmonized's are the same check re-run after the links (descriptive,
    pipelines/reharmonize/results/seam_stats_monthly.json), which must reproduce the original's (to the 10 digits the evaluation writes)."""
    runs = json.loads((ROOT / "pipelines/reharmonize/results/seam_stats_monthly.json").read_text())["results"]["runs"]
    test = lambda t: {"by_fifth": {q: {k: v[k] for k in ("z", "rank_p", "fails")} for q, v in t["by_fifth"].items()},
                      "gradient": {k: t["gradient"][k] for k in ("z", "rank_p", "fails")}, "passes": t["passes"]}
    out = {}
    for key, r in runs.items():
        ds, st = key.split(":")
        if ds.endswith("-original"):
            own = json.loads((EVAL / "results" / "monthly" / ds / f"{st}.json").read_text())
            for m in ("M1", "M3"):
                if any(abs(own[m]["by_fifth"][q]["z"] - r[m]["by_fifth"][q]["z"]) > 1e-8 * max(1, abs(r[m]["by_fifth"][q]["z"])) for q in r[m]["by_fifth"] if r[m]["by_fifth"][q]["z"] is not None):
                    fail(f"monthly evaluation: {key} {m} differs from evaluation/results/monthly")
            r = own
        out[f"{ds}/{st}"] = {"M1": test(r["M1"]), "M2": {k: r["M2"][k] for k in ("power", "false_alarm", "has_power")},
                             "M3": {**test(r["M3"]), "power": r["M3"]["power"], "false_alarm": r["M3"]["false_alarm"]},
                             "M4": {"block": test(r["M4"]["block"]), "one_month": test(r["M4"]["one_month"])},
                             "seam_check_passes": r["seam_check_passes"], "evaluated": ds.endswith("-original")}
    return {"amendment": "2026-12-06", "seam": ["2012-03", "2012-04"],
            "decision": json.loads((EVAL / "results" / "monthly" / "decision.json").read_text()), "runs": out}


def story_numbers(units, panels) -> dict:
    """Every number the story "From satellite pixel to municipal panel" quotes (La Paz, 2013), read from the
    original panels (VIIRS-like, and DMSP-like for the twin)."""
    y = 2013
    U = units.set_index("ine_mun_id")
    def at(df, ine, col):
        g = U.at[ine, "geo_id"]
        return float(df.loc[(df.geo_id == g) & (df.year == y), col].iloc[0])
    v, dm = panels["viirs-like-original"], panels["dmsp-like-original"]
    lp = "020101"
    if "La Paz" not in U.at[lp, "mun_name"]:
        fail("story: 020101 is not La Paz")
    vy = v[v.year == y]
    x = vy.ntl_pw.to_numpy() / vy.ntl_mean_lit.to_numpy()
    x = x[np.isfinite(x)]
    contrasts = []
    for i in ("020101", "070101", "020105", "021703"):
        pw, lit, mean = at(v, i, "ntl_pw"), at(v, i, "ntl_mean_lit"), at(v, i, "ntl_mean")
        contrasts.append({"id": i, "name": U.at[i, "mun_name"], "pw": sig(pw), "lit": sig(lit), "mean": sig(mean), "ratio": sig(pw / lit, 3)})
    return {
        "year": y, "unit": lp, "name": U.at[lp, "mun_name"], "short": "La Paz",
        "viirs": {"area_km2": sig(U.at[lp, "area_geod_km2"]), "n_px": int(at(v, lp, "n_px")), "n_px_lit": int(at(v, lp, "n_px_lit")),
                  "share_lit": sig(at(v, lp, "share_lit")), "ntl_sum": sig(at(v, lp, "ntl_sum"), 6),
                  "ntl_mean": sig(at(v, lp, "ntl_mean")), "ntl_mean_lit": sig(at(v, lp, "ntl_mean_lit")),
                  "pop_wp_2024": round(at(v, lp, "pop_wp_2024")), "ntl_pw": sig(at(v, lp, "ntl_pw")),
                  "ntl_max": sig(at(v, lp, "ntl_max")), "ntl_p50": sig(at(v, lp, "ntl_p50")), "pop_share_lit": sig(at(v, lp, "pop_share_lit")),
                  "ratio": sig(at(v, lp, "ntl_pw") / at(v, lp, "ntl_mean_lit"), 3), "threshold": SERIES["viirs-like"].lit["lit"]},
        "dmsp": {"ntl_mean": sig(at(dm, lp, "ntl_mean")), "ntl_mean_lit": sig(at(dm, lp, "ntl_mean_lit")), "ntl_pw": sig(at(dm, lp, "ntl_pw"), 5),
                 "gt63_share": sig(at(dm, lp, "ntl_sum_gt63") / at(dm, lp, "ntl_sum"), 3), "share_lit": sig(at(dm, lp, "share_lit"))},
        "contrasts": contrasts,
        "median_ratio": sig(float(np.median(x)), 2), "share_ratio_gt1": sig(float((x > 1).mean()), 2),
    }


# ------------------------------------------------------------------------------------------------ #
# Downloads
# ------------------------------------------------------------------------------------------------ #
DOC_TITLES = {
    "README.md": ("docs", "Read me first", "Léame primero"),
    "DATA_GUIDE.md": ("docs", "Data guide: files, variables, caveats", "Guía de datos: archivos, variables, advertencias"),
    "METHODS.md": ("docs", "Methods", "Métodos"),
    "INEQUALITY.md": ("docs", "Inequality inside the units", "Desigualdad dentro de las unidades"),
    "QUALITY.md": ("docs", "Quality: fitness for use and limitations", "Calidad: aptitud de uso y limitaciones"),
    "CLAIMS.md": ("docs", "Claims: every number of the documents, re-derived", "Afirmaciones: cada cifra de los documentos, re-derivada"),
    "DECISIONS.md": ("docs", "Decisions", "Decisiones"),
    "CHANGELOG.md": ("docs", "Changelog", "Registro de cambios"),
    "REPLICATION.md": ("docs", "Replication guide", "Guía de replicación"),
    "PRIMER.md": ("docs", "Primer for students", "Introducción para estudiantes"),
    "EXERCISES.md": ("docs", "Exercises", "Ejercicios"),
    "AUDIT.md": ("docs", "Audit record", "Registro de auditoría"),
    "LICENSE.md": ("license", "Licence (CC BY 4.0)", "Licencia (CC BY 4.0)"),
    "CITATION.cff": ("license", "Citation (CFF)", "Cita (CFF)"),
    "references.bib": ("license", "References (BibTeX)", "Referencias (BibTeX)"),
    "SHA256SUMS": ("license", "Checksums of every file (SHA-256)", "Sumas de verificación de cada archivo (SHA-256)"),
    "data/panel.csv": ("data", "Panel: 343 units x 33 years, every statistic (CSV)", "Panel: 343 unidades x 33 años, cada estadístico (CSV)"),
    "data/aggregates.csv": ("data", "The 9 departments and Bolivia x 33 years, every statistic (CSV)", "Los 9 departamentos y Bolivia x 33 años, cada estadístico (CSV)"),
    "data/panel.dta": ("data", "Panel (Stata, labelled)", "Panel (Stata, con etiquetas)"),
    "data/variables.csv": ("data", "Variable dictionary (CSV)", "Diccionario de variables (CSV)"),
    "data/codebook.pdf": ("data", "Stata codebook (PDF)", "Libro de códigos de Stata (PDF)"),
    "data/links.csv": ("data", "The links: two per unit (mean and PW), with their error model (CSV)", "Los enlaces: dos por unidad (media y PP), con su modelo de error (CSV)"),
    "rasters/README.md": ("rasters", "About the reharmonized pixel rasters", "Acerca de los rásteres de píxeles rearmonizados"),
    "validation/anomalies.csv": ("validation", "Anomaly flags of the two evaluated statistics (CSV)", "Señales de anomalía de los dos estadísticos evaluados (CSV)"),
    "validation/claims.json": ("validation", "The documents' numbers, machine-readable (JSON)", "Las cifras de los documentos, legibles por máquina (JSON)"),
    "validation/notebook_summary.json": ("validation", "Validation and anomaly results (JSON)", "Resultados de validación y anomalías (JSON)"),
    "validation/placebo_tasks.csv": ("validation", "Placebo-seam backtests (CSV)", "Pruebas de costura placebo (CSV)"),
    "notebooks/statistics.html": ("notebooks", "Executed notebook: every statistic, an overview (HTML)", "Cuaderno ejecutado: todos los estadísticos, un resumen (HTML)"),
    "notebooks/statistics.ipynb": ("notebooks", "Executed notebook: every statistic, an overview (Jupyter)", "Cuaderno ejecutado: todos los estadísticos, un resumen (Jupyter)"),
    "notebooks/inequality.html": ("notebooks", "Executed notebook: inequality inside the units (HTML)", "Cuaderno ejecutado: desigualdad dentro de las unidades (HTML)"),
    "notebooks/inequality.ipynb": ("notebooks", "Executed notebook: inequality inside the units (Jupyter)", "Cuaderno ejecutado: desigualdad dentro de las unidades (Jupyter)"),
    "validation/inequality_summary.json": ("validation", "The numbers the inequality notebook's text quotes (JSON)", "Las cifras que cita el texto del cuaderno de desigualdad (JSON)"),
    **{f"notebooks/{k}_{st}.{ext}": ("notebooks", f"Executed notebook: {en}, {st} ({fmt})", f"Cuaderno ejecutado: {es}, {st} ({fmt})")
       for k, en, es in (("validation", "validation", "validación"), ("anomalies", "space-time anomalies", "anomalías espacio-temporales"))
       for st in EVALUATED for ext, fmt in (("html", "HTML"), ("ipynb", "Jupyter"))},
}
SHARED_TITLES = {
    "README.md": ("docs", "Read me: the shared files", "Léame: los archivos compartidos"),
    "SHA256SUMS": ("license", "Checksums of every file (SHA-256)", "Sumas de verificación de cada archivo (SHA-256)"),
    "units.csv": ("units", "The 343 units: keys, names, departments, areas, fifths", "Las 343 unidades: claves, nombres, departamentos, áreas, quintos"),
    "variables.csv": ("units", "Dictionary of the shared files (CSV)", "Diccionario de los archivos compartidos (CSV)"),
    "bolivia343_census_benchmarks.csv": ("benchmarks", "Census population and household electricity, 1992–2024", "Población censal y electricidad de los hogares, 1992–2024"),
    "bolivia343_census_assets.csv": ("benchmarks", "Census household assets and asset index, 2001–2024", "Bienes de los hogares e índice de activos, 2001–2024"),
    "bolivia343_population_annual_census.csv": ("benchmarks", "Census population interpolated to every year", "Población censal interpolada a cada año"),
    "bolivia343_sdsn_atlas_benchmarks.csv": ("benchmarks", "SDSN Bolivia Atlas ODS indicators (long)", "Indicadores del Atlas ODS de SDSN Bolivia (largo)"),
    "bolivia_dept_gdp_ine.csv": ("benchmarks", "Department GDP (INE)", "PIB departamental (INE)"),
    "boundaries/bolivia343.geojson": ("maps", "Municipal boundaries, 343 units (GeoJSON)", "Límites municipales, 343 unidades (GeoJSON)"),
    "boundaries/bolivia343_clean_shp.zip": ("maps", "Municipal boundaries, 343 units (Shapefile, ZIP)", "Límites municipales, 343 unidades (Shapefile, ZIP)"),
    "membership/summary.json": ("membership", "Pixel membership: Earth Engine's rule reproduced (summary)", "Pertenencia de píxeles: la regla de Earth Engine reproducida (resumen)"),
    "membership/ee_exceptions_15s.csv": ("membership", "Pixel membership: Earth Engine's exceptions, 15″ grid", "Pertenencia de píxeles: excepciones de Earth Engine, grilla de 15″"),
    "membership/ee_exceptions_30s.csv": ("membership", "Pixel membership: Earth Engine's exceptions, 30″ grid", "Pertenencia de píxeles: excepciones de Earth Engine, grilla de 30″"),
}
RASTER_TITLES = {
    "units": ("Unit labels, local rule", "Etiquetas de unidad, regla local"), "units_ee": ("Unit labels, as Earth Engine counts", "Etiquetas de unidad, como cuenta Earth Engine"),
    "pop2024": ("WorldPop 2024 population on the light grid", "Población WorldPop 2024 en la grilla de luz"),
    "water": ("Permanent water mask", "Máscara de agua permanente"), "salt": ("Salt-flat mask", "Máscara de salares"),
}


def add(catalog, path: Path, ds, group, en, es, rows=None, cols=None, sha=None):
    catalog.append({
        "path": path.relative_to(DATA_OUT).as_posix(), "ds": ds, "group": group,
        "format": "shp" if path.name.endswith("_shp.zip") else path.suffix.lstrip(".").lower() or path.name,
        "bytes": path.stat().st_size, "sha256": sha or sha256(path), "rows": rows, "cols": cols, "title": {"en": en, "es": es},
    })


def table_shape(p: Path):
    if p.suffix != ".csv":
        return None, None
    t = pd.read_csv(p, dtype=str, low_memory=False)
    return len(t), t.shape[1]


def mirror(src: Path, dst: Path, sums: dict[str, str], extra: list[str], title_of, catalog, ds):
    """Copy every listed file (and `extra`) and check each copy against its checksum."""
    for rel in list(sums) + extra:
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, out)
        dg = sha256(out)
        if rel in sums and dg != sums[rel]:
            fail(f"{ds}/{rel}: the copy differs from SHA256SUMS")
        group, en, es = title_of(rel)
        add(catalog, out, ds, group, en, es, *table_shape(out), sha=dg)


def dataset_title(d):
    def f(rel):
        if rel in DOC_TITLES:
            return DOC_TITLES[rel]
        m = re.fullmatch(r"rasters/(mean|pw)/.+_(\d{4})\.tif", rel)
        if m:
            en, es = {"mean": ("mean-link image: the area statistics", "imagen del enlace de la media: los estadísticos de área"),
                      "pw": ("PW-link image: the people statistics", "imagen del enlace PP: los estadísticos de población")}[m.group(1)]
            return ("rasters", f"Reharmonized pixels, {en}, {m.group(2)} (Cloud-Optimized GeoTIFF)",
                    f"Píxeles rearmonizados, {es}, {m.group(2)} (GeoTIFF optimizado para la nube)")
        fail(f"{d.id}: no title for {rel} (add it to DOC_TITLES)")
    return f


def shared_title(rel):
    if rel in SHARED_TITLES:
        return SHARED_TITLES[rel]
    m = re.fullmatch(r"ee_exports/(.+)/(\d{4})(_asset)?\.json", rel)
    if m:
        what = "public asset" if m.group(3) else "image"
        return ("ee_exports", f"Earth Engine reduction, {m.group(1)} {m.group(2)} ({what})", f"Reducción de Earth Engine, {m.group(1)} {m.group(2)}")
    m = re.fullmatch(r"rasters/(units_ee|units|pop2024|water|salt)_(15s|30s)\.tif", rel)
    if m:
        en, es = RASTER_TITLES[m.group(1)]
        return ("rasters", f"{en}, {m.group(2).replace('s', '″')} grid (GeoTIFF)", f"{es}, grilla de {m.group(2).replace('s', '″')} (GeoTIFF)")
    fail(f"_shared: no title for {rel} (add it to SHARED_TITLES)")


def zip_folder(src: Path, rels: list[str], out: Path, top: str):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for rel in sorted(rels):
            info = zipfile.ZipInfo(f"{top}/{rel}", date_time=ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, (src / rel).read_bytes())


def wide(units: pd.DataFrame, cols: dict[str, np.ndarray]) -> pd.DataFrame:
    """One row per unit, one column per variable x year (variable_year), the keys first."""
    w = units[["geo_id", "ine_mun_id", "mun_name", "dept", "dept_code", "unit_type", "fifth"]].copy()
    block = {f"{c}_{y}": a[:, j] for c, a in cols.items() for j, y in enumerate(YEARS)}
    return pd.concat([w.reset_index(drop=True), pd.DataFrame(block)], axis=1)


def build_downloads(catalog, units, panels, aggs, geo, medium_path, dsums, shsums, srcsums):
    medium = gpd.read_file(medium_path)
    medium["ine_mun_id"] = medium.ine_mun_id.astype(str)
    medium = medium.set_index("geo_id").loc[units.geo_id].reset_index()
    dept_geo = geo.dissolve(by="dept_code", as_index=False)[["dept_code", "dept", "geometry"]]

    for i, d in DS.items():
        out = DATA_OUT / i
        mirror(d.folder, out, dsums[i], ["SHA256SUMS"], dataset_title(d), catalog, i)
        df, a = panels[i], aggs[i]
        heads = [d.col(h) for h in EVALUATED]          # the maps carry the two evaluated statistics (and their bounds)
        names = heads + ([f"{c}_{b}" for c in heads for b in ("lo", "hi")] if d.rh else [])
        cols = {c: cube(df, c) for c in names}
        w = wide(units, cols)
        what_en = " and ".join(heads) + (" with their 95 % bounds" if d.rh else "")
        what_es = " y ".join(heads) + (" con sus límites del 95 %" if d.rh else "")
        maps = out / "maps"
        maps.mkdir(parents=True, exist_ok=True)
        f = maps / f"{d.stem}_wide.csv"
        w.to_csv(f, index=False)
        add(catalog, f, i, "maps", f"Wide, one row per unit: {what_en} x 33 years (CSV)", f"Ancha, una fila por unidad: {what_es} x 33 años (CSV)", len(w), w.shape[1])
        mun = gpd.GeoDataFrame(w.merge(geo[["geo_id", "geometry"]], on="geo_id", validate="1:1"), geometry="geometry", crs=geo.crs)
        dz = a[a.zone != "BO"]
        dept = pd.DataFrame([{"dept_code": int(z), **{f"{c}_{y}": v for c in heads for y, v in zip(YEARS, g.sort_values("year")[c])}}
                             for z, g in dz.groupby("zone")])
        dept = gpd.GeoDataFrame(dept.merge(dept_geo, on="dept_code", validate="1:1"), geometry="geometry", crs=geo.crs)
        f = maps / f"{d.stem}_wide.gpkg"
        mun.to_file(f, layer="municipalities", driver="GPKG")
        dept.to_file(f, layer="departments", driver="GPKG", mode="a")
        add(catalog, f, i, "maps", "Wide, ready to map: municipalities and departments (GeoPackage)", "Ancha, lista para mapear: municipios y departamentos (GeoPackage)", N, mun.shape[1] - 1)
        mm = gpd.GeoDataFrame(w.merge(medium[["geo_id", "geometry"]], on="geo_id", validate="1:1"), geometry="geometry", crs=medium.crs)
        f = maps / f"{d.stem}_wide.geojson"
        pyogrio.write_dataframe(mm, f, driver="GeoJSON", layer_options={"COORDINATE_PRECISION": 5, "RFC7946": "YES"})
        add(catalog, f, i, "maps", "Wide, ready to map: municipalities (GeoJSON, simplified)", "Ancha, lista para mapear: municipios (GeoJSON, simplificado)", N, mm.shape[1] - 1)
        f = maps / f"{d.stem}_wide_shp.zip"
        tmp = CACHE / "shp" / i
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        short = {d.col("ntl_mean"): "m", d.col("ntl_pw"): "p"}       # shapefile fields: 10 characters at most
        s_ = mm[["geo_id", "ine_mun_id", "mun_name", "dept"] + [f"{c}_{y}" for c in heads for y in YEARS] + ["geometry"]].copy()
        s_.columns = ["geo_id", "ine_id", "name", "dept"] + [f"{short[c]}{y}" for c in heads for y in YEARS] + ["geometry"]
        pyogrio.write_dataframe(s_, tmp / f"{d.stem}.shp", driver="ESRI Shapefile", layer_options={"ENCODING": "UTF-8"})
        with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
            for part in sorted(tmp.glob(f"{d.stem}.*")):
                info = zipfile.ZipInfo(part.name, date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, part.read_bytes())
            info = zipfile.ZipInfo("README.txt", date_time=ZIP_DATE)
            z.writestr(info, (
                f"NTL4Bolivia {VERSION}, {i}: the plain mean ({heads[0]}) and the population-weighted mean ({heads[1]}),\n"
                "one column per year. Fields: geo_id (SDSN key), ine_id (INE 2024 code, TEXT with its leading zero), name,\n"
                "dept, m1992 ... m2024 (the plain mean), p1992 ... p2024 (the PW mean). Every other statistic is in\n"
                "data/panel.csv. Geometry simplified for mapping; the full geometry is in the GeoPackage.\n"
                "Encoding UTF-8 (.cpg). Licence CC BY 4.0; cite the dataset, the statistic and the sources (CITATION.cff).\n"))
        add(catalog, f, i, "maps", "Wide, ready to map: municipalities, the two evaluated statistics (Shapefile, ZIP)",
            "Ancha, lista para mapear: municipios, los dos estadísticos evaluados (Shapefile, ZIP)", N, None)

    sh = DATA_OUT / "shared"
    mirror(SHARED, sh, {k: v for k, v in shsums.items() if not k.startswith(MONTHLY_EE) and not YEARLY_POP.fullmatch(k)},
           ["SHA256SUMS"], shared_title, catalog, "shared")
    f = sh / "boundaries" / "bolivia343.gpkg"
    geo[["geo_id", "ine_mun_id", "mun_name", "mun_name_ascii", "dept", "dept_code", "unit_type", "area_geod_km2", "prov_id", "fifth", "geometry"]].to_file(
        f, layer="municipalities", driver="GPKG")
    add(catalog, f, "shared", "maps", "Municipal boundaries with the units' keys (GeoPackage)", "Límites municipales con las claves de las unidades (GeoPackage)", N, None)
    ee_rels = [r for r in shsums if r.startswith("ee_exports/") and not r.startswith(MONTHLY_EE)]
    f = sh / "ee_exports.zip"
    zip_folder(SHARED, ee_rels, f, "ee_exports")
    add(catalog, f, "shared", "ee_exports", f"All Earth Engine reductions of the annual datasets, cached ({len(ee_rels)} files, ZIP)", f"Todas las reducciones de Earth Engine de los conjuntos anuales ({len(ee_rels)} archivos, ZIP)")
    m_rels = [r for r in shsums if r.startswith(MONTHLY_EE)]
    f = sh / "ee_exports_monthly.zip"
    zip_folder(SHARED, m_rels, f, "ee_exports")
    add(catalog, f, "shared", "ee_exports", f"The Earth Engine reductions of the monthly datasets: every month, its statistics and its flags ({len(m_rels)} files, ZIP; unzip in datasets/_shared/)",
        f"Las reducciones de Earth Engine de los conjuntos mensuales: cada mes, sus estadísticos y sus señales ({len(m_rels)} archivos, ZIP; descomprimir en datasets/_shared/)")

    src = DATA_OUT / "sources"
    def source_title(rel):
        if rel in ("README.md", "SHA256SUMS"):
            return ("docs" if rel == "README.md" else "license"), ("About the source rasters" if rel == "README.md" else "Checksums (SHA-256)"), \
                   ("Acerca de los rásteres fuente" if rel == "README.md" else "Sumas de verificación (SHA-256)")
        m = re.fullmatch(r"(viirs-like|dmsp-like)/.+_(\d{4})\.tif", rel)
        if not m:
            fail(f"rasters/: no title for {rel}")
        lab = SERIES[m.group(1)].label
        return (m.group(1), f"{lab} source raster, {m.group(2)} (GeoTIFF)", f"Ráster fuente {lab}, {m.group(2)} (GeoTIFF)")
    mirror(SOURCES, src, srcsums, ["README.md", "SHA256SUMS"], source_title, catalog, "sources")

    ev = DATA_OUT / "evaluation"
    for rel in EVAL_FILES:
        out = ev / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(EVAL / rel, out)
        label = rel.removeprefix("results/").removesuffix(".json")
        en = {"CRITERIA.md": "The criteria, frozen before the run, and amendment 1", "criteria.yaml": "The criteria's parameters (YAML)",
              "criteria.lock": "The criteria's SHA-256 (the freeze)", "lock.py": "The freeze, read in one place (Python)",
              "amendments/2026-12-05.yaml": "Amendment 1: the eight evaluated series as statistics of the four datasets (YAML)",
              "amendments/2026-12-05.v1.sha256": "Amendment 1: the 1.0 outputs it reproduces (SHA-256)",
              "RECOMMENDATION.md": "The recommendation, by purpose",
              "scorecard.csv": "Scorecard: every criterion of every evaluated series (CSV)", "scorecard.md": "Scorecard (Markdown)",
              "run.py": "The evaluation's code (Python)", "results/recommendation.json": "The recommendation and its decision trail (JSON)",
              "amendments/2026-12-06-monthly.yaml": "Amendment 2: the monthly seam check, frozen before it ran (YAML)",
              "MONTHLY.md": "The monthly seam check: results and verdict", "monthly.py": "The monthly seam check's code (Python)",
              "results/monthly/decision.json": "The monthly seam check's verdict (JSON)"}.get(rel, f"Results: {label} (JSON)")
        es = {"CRITERIA.md": "Los criterios, congelados antes de la ejecución, y la enmienda 1", "criteria.yaml": "Los parámetros de los criterios (YAML)",
              "criteria.lock": "El SHA-256 de los criterios (la congelación)", "lock.py": "La congelación, leída en un solo lugar (Python)",
              "amendments/2026-12-05.yaml": "Enmienda 1: las ocho series evaluadas como estadísticos de los cuatro conjuntos (YAML)",
              "amendments/2026-12-05.v1.sha256": "Enmienda 1: las salidas de la 1.0 que reproduce (SHA-256)",
              "RECOMMENDATION.md": "La recomendación, por propósito",
              "scorecard.csv": "Tabla de resultados: cada criterio de cada serie evaluada (CSV)", "scorecard.md": "Tabla de resultados (Markdown)",
              "run.py": "El código de la evaluación (Python)", "results/recommendation.json": "La recomendación y su rastro de decisión (JSON)",
              "amendments/2026-12-06-monthly.yaml": "Enmienda 2: la prueba mensual de la costura, congelada antes de ejecutarse (YAML)",
              "MONTHLY.md": "La prueba mensual de la costura: resultados y veredicto", "monthly.py": "El código de la prueba mensual de la costura (Python)",
              "results/monthly/decision.json": "El veredicto de la prueba mensual de la costura (JSON)"}.get(rel, f"Resultados: {label} (JSON)")
        add(catalog, out, "evaluation", "evaluation", en, es, *table_shape(out))

    sys.path.insert(0, str(Path(__file__).resolve().parent / "replication_kit"))
    from build_kit import build as build_kit
    for f, kind in build_kit(DATA_OUT / "replication"):
        en, es = {"kit": ("The replication kit: code, inputs and published outputs (ZIP)", "El kit de replicación: código, insumos y salidas publicadas (ZIP)"),
                  "inputs": ("The replication kit: the input data (ZIP; unzip in the same folder)", "El kit de replicación: los datos de entrada (ZIP; descomprimir en la misma carpeta)"),
                  "readme": ("About the replication kit (README)", "Acerca del kit de replicación (README)")}[kind]
        add(catalog, f, "replication", "kit", en, es)


def finish_catalog(catalog: list[dict]) -> None:
    """The catalogue and its checksums, then the checks on every published file."""
    paths = [e["path"] for e in catalog]
    if len(paths) != len(set(paths)):
        fail("catalog: a path is listed twice")
    on_disk = {p.relative_to(DATA_OUT).as_posix() for p in DATA_OUT.rglob("*") if p.is_file()}
    if on_disk != set(paths):
        fail(f"catalog: files not catalogued {sorted(on_disk - set(paths))[:3]}, catalogued but absent {sorted(set(paths) - on_disk)[:3]}")
    jdump({"version": RELEASE, "built": dt.date.today().isoformat(), "files": catalog}, DATA_OUT / "catalog.json")
    (DATA_OUT / "SHA256SUMS").write_text("".join(f"{e['sha256']}  {e['path']}\n" for e in catalog))
    for e in catalog:
        if sha256(DATA_OUT / e["path"]) != e["sha256"]:
            fail(f"checksum drift in {e['path']}")
    for f in DATA_OUT.rglob("*_wide.gpkg"):
        t = pyogrio.read_dataframe(f, layer="municipalities", read_geometry=False)
        if len(t) != N or not t.ine_mun_id.astype(str).str.fullmatch(r"\d{6}").all():
            fail(f"{f.name}: ine_mun_id lost its leading zero, or rows missing")
    for f in DATA_OUT.rglob("*_wide.csv"):
        t = pd.read_csv(f, dtype=str)
        if len(t) != N or not t.ine_mun_id.str.fullmatch(r"\d{6}").all():
            fail(f"{f.name}: ine_mun_id or row count wrong")
    big = [e["path"] for e in catalog if e["bytes"] > 95_000_000]
    if big:
        fail(f"files over 95 MB (GitHub Pages refuses them): {big}")


B = sys.modules[__name__]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_monthly_data as MB  # noqa: E402
import build_dictionary as DICT  # noqa: E402

if __name__ == "__main__":
    main()
