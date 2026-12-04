#!/usr/bin/env python
"""NTL4Bolivia 1.0: the website's data build.

Reads the eight datasets (datasets/<id>/), the shared files (datasets/_shared/), the source rasters
(rasters/) and the common evaluation (evaluation/), never editing them, and writes what the site serves:

  public/app-data/v2/        compact web data for the pages (meta.json, ds/<key>/..., unit/, bench, ...)
  public/data/<id>/          each dataset, mirrored byte for byte, plus maps/ (wide, ready to map)
  public/data/shared/        datasets/_shared mirrored, plus the boundaries as a GeoPackage
  public/data/sources/       the source rasters of both series (rasters/)
  public/data/evaluation/    the frozen criteria, the results and the recommendation
  public/data/catalog.json   every published file, with its SHA-256, and public/data/SHA256SUMS

The dataset list, the series and their eras come from pipelines/registry.py. Every input is first
checked against its SHA256SUMS (strictly for the datasets and _shared: no file unlisted); the panels
are checked for balance, keys and their dictionaries; the identities that tie the files together are
asserted (total light = mean x pixels; era-1 reharmonized = original x exp(link); lo <= value <= hi;
the population weight; the log offsets). Any failure stops the build.

Run after scripts/geo.mjs (it needs .cache/geo/mun_medium.geojson):
    uv run --project scripts scripts/build_data.py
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
APP = PUB / "app-data" / "v2"
CACHE = SITE / ".cache"
EVAL = ROOT / "evaluation"
SOURCES = ROOT / "rasters"
MEASURES = json.loads((SITE / "scripts" / "measures.json").read_text(encoding="utf-8"))
KEYS = {"geo_id": str, "ine_mun_id": str, "prov_id": str}
TOL = 1e-8                 # the files are written to about 10 significant digits
ZIP_DATE = (2026, 12, 4, 0, 0, 0)  # fixed, so that a zip's bytes repeat


def load_registry():
    spec = importlib.util.spec_from_file_location("ntl4b_registry", ROOT / "pipelines" / "registry.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod   # dataclasses resolve their module by name
    spec.loader.exec_module(mod)
    return mod


REG = load_registry()
YEARS = REG.YEARS
VERSION = REG.VERSION
SERIES = REG.SERIES
DS = dict(sorted(REG.DS.items(), key=lambda kv: kv[1].order))
SHARED = REG.SHARED
DEFAULT = "viirs-like-original-mean"
N, T = 343, len(YEARS)

ERA_ES = {"reconstructed from DMSP": "reconstruida desde DMSP", "VIIRS": "VIIRS", "DMSP-OLS": "DMSP-OLS",
          "derived from VIIRS": "derivada de VIIRS"}
LIMIT_TOPICS = [  # (topic, pattern on the QUALITY.md heading); the first match wins
    ("seam", r"\bseam\b"), ("step", r"january 2017"), ("zeros", r"^zeros"), ("partial", r"nine-month"),
    ("model", r"partly a model"), ("water", r"water"), ("residents", r"without residents"), ("small", r"small units"),
    ("dmsp", r"dmsp-ols"), ("y2024", r"^2024"), ("weight", r"modelled weight"), ("link", r"not identified"),
    ("error", r"error model"), ("agg", r"^aggregates"),
]
ATLAS_PROFILE = ["index_sdg", "sdg1_2_mpi", "sdg1_4_nbi", "sdg1_4_eep", "sdg1_4_ssb", "sdg7_1_cae", "sdg7_1_cep", "sdg11_1_ava", "sdg4_6_alf"]
EVAL_FILES = ["CRITERIA.md", "criteria.yaml", "criteria.lock", "RECOMMENDATION.md", "scorecard.csv", "scorecard.md",
              "run.py", "results/recommendation.json"] + [f"results/{i}.json" for i in DS]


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
    path.parent.mkdir(parents=True, exist_ok=True)
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    path.write_text(s, encoding="utf-8")
    return len(s.encode())


def close(a, b, tol=TOL) -> np.ndarray:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return np.abs(a - b) <= tol * np.maximum(1.0, np.maximum(np.abs(a), np.abs(b)))


def check(name: str, ok: bool, detail: str = "") -> None:
    if not ok:
        fail(f"identity {name} {detail}")
    print(f"  ok {name} {detail}")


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


def read_panel(d, units: pd.DataFrame) -> pd.DataFrame:
    p = d.folder / "data" / "panel.csv"
    df = balanced(pd.read_csv(p, dtype=KEYS, low_memory=False), units, f"{d.id}/data/panel.csv")
    if d.measure not in df:
        fail(f"{d.id}: the measure {d.measure} is not in the panel")
    dct = pd.read_csv(d.folder / "data" / "variables.csv", dtype=str).fillna("")
    listed = dct[dct.file == "data/panel.csv"].sort_values("position", key=lambda s: s.astype(int)).variable.tolist()
    if listed != list(df.columns[[list(df.columns).index(c) for c in pd.read_csv(p, nrows=0).columns]]) or \
            listed != pd.read_csv(p, nrows=0).columns.tolist():
        fail(f"{d.id}: variables.csv does not list the panel's columns in order")
    ids = df[df.year == YEARS[-1]].set_index("geo_id")[["ine_mun_id", "mun_name", "dept"]]
    if not ids.equals(units.set_index("geo_id")[["ine_mun_id", "mun_name", "dept"]]):
        fail(f"{d.id}: unit keys or names differ from units.csv")
    if "fifth" in df and not (df.groupby("geo_id").fifth.first().reindex(units.geo_id).to_numpy() == units.fifth.to_numpy()).all():
        fail(f"{d.id}: fifth differs from units.csv")
    return df


def cube(df: pd.DataFrame, col: str) -> np.ndarray:
    return df[col].to_numpy(dtype=float).reshape(N, T)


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
    """QUALITY.md §1: its first paragraph and its table (purpose, recommended dataset, this dataset's statistic)."""
    text = (d.folder / "QUALITY.md").read_text(encoding="utf-8")
    sec = text.split("## 1. Fitness for use", 1)[1].split("\n## ", 1)[0].strip()
    lead = sec.split("\n\n", 1)[0].replace("\n", " ").strip()
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and line.startswith("|") and not set(cells[0]) <= set("-: ") and cells[0] != "purpose":
            rows.append({"purpose": cells[0], "recommended": cells[1].strip("`"), "statistic": cells[2]})
    if len(rows) != 3:
        fail(f"{d.id} QUALITY.md §1: parsed {len(rows)} rows, expected 3")
    return {"lead": lead, "rows": rows}


def cite(d) -> str:
    text = (d.folder / "README.md").read_text(encoding="utf-8")
    block = text.split("## Cite", 1)[1].strip().split("\n\n", 1)[0]
    s = " ".join(l.lstrip("> ").strip() for l in block.splitlines())
    s = re.sub(r"[*`]", "", s)
    if d.id not in s or VERSION not in s:
        fail(f"{d.id} README: the citation does not name the dataset and version")
    return s


# ------------------------------------------------------------------------------------------------ #
# Aggregates (departments and Bolivia)
# ------------------------------------------------------------------------------------------------ #
def wmean(v: np.ndarray, w: np.ndarray, rows: np.ndarray) -> list:
    """Per year: sum(v w) / sum(w) over the units in `rows` where v is defined."""
    vv, ww = v[rows], w[rows]
    ok = np.isfinite(vv) & np.isfinite(ww)
    num = np.where(ok, vv * ww, 0).sum(0)
    den = np.where(ok, ww, 0).sum(0)
    return [sig(a / b) if b > 0 else None for a, b in zip(num, den)]


def ratio(num: np.ndarray, den: np.ndarray, rows: np.ndarray) -> list:
    a, b = np.nansum(num[rows], 0), np.nansum(den[rows], 0)
    return [sig(x / y) if y > 0 else None for x, y in zip(a, b)]


def total(v: np.ndarray, rows: np.ndarray) -> list:
    return [sig(x, 6) for x in np.nansum(v[rows], 0)]


def split(agg: dict) -> dict:
    """{vars, ..., g: {code | nat: series}} -> {vars, ..., dept: {code: series}, nat: series}."""
    g = agg.pop("g")
    return {**agg, "dept": {k: v for k, v in g.items() if k != "nat"}, "nat": g["nat"]}


def groups(units: pd.DataFrame) -> dict[str, np.ndarray]:
    g = {str(int(c)): (units.dept_code == c).to_numpy() for c in sorted(units.dept_code.unique())}
    g["nat"] = np.ones(N, bool)
    return g


# ------------------------------------------------------------------------------------------------ #
def main() -> None:
    t0 = dt.datetime.now()
    medium = CACHE / "geo" / "mun_medium.geojson"
    if not medium.exists():
        fail("run scripts/geo.mjs first (.cache/geo/mun_medium.geojson is missing)")

    print("1. Integrity")
    dsums = {i: check_sums(d.folder, strict=True) for i, d in DS.items()}
    shsums = check_sums(SHARED, strict=True)
    srcsums = check_sums(SOURCES, strict=False)
    missing = [f for f in EVAL_FILES if not (EVAL / f).is_file()]
    if missing:
        fail(f"evaluation: missing {missing}")
    for line in (EVAL / "criteria.lock").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            digest, name = line.split(None, 1)
            if sha256(ROOT / name.strip()) != digest:
                fail(f"evaluation: {name.strip()} differs from criteria.lock (the criteria are frozen)")
    print(f"  evaluation: {len(EVAL_FILES)} files present; the criteria match criteria.lock")

    for p in (DATA_OUT, APP / "ds", APP / "unit"):
        shutil.rmtree(p, ignore_errors=True)
    for f in ("meta.json", "bench.json", "evaluation.json", "story.json"):
        (APP / f).unlink(missing_ok=True)

    print("2. Panels")
    units = read_units()
    panels = {i: read_panel(d, units) for i, d in DS.items()}
    aux = {s: balanced(pd.read_csv(SHARED / f"{s}_auxiliaries.csv", dtype=KEYS), units, f"{s}_auxiliaries.csv") for s in SERIES}
    summaries = {i: json.loads((d.folder / "validation" / "notebook_summary.json").read_text()) for i, d in DS.items()}
    print(f"  {len(panels)} panels and {len(aux)} auxiliary files: 343 x 33, keys and dictionaries agree")

    print("3. Identities")
    W = {}
    for s, ser in SERIES.items():
        om, op, a = panels[f"{s}-original-mean"], panels[f"{s}-original-pw"], aux[s]
        check(f"{s} ntl_sum = ntl_mean x n_px", close(a.ntl_sum, om.ntl_mean * om.n_px).all())
        pw = cube(op, "pop_wp_2024")
        check(f"{s} pop_wp_2024 fixed over the years", (pw == pw[:, :1]).all())
        wp = summaries[f"{s}-original-pw"]["validation"]["D"]["wp_total"]
        check(f"{s} WorldPop 2024 total = the notebook summary", bool(close(pw[:, -1].sum(), wp)), f"({pw[:, -1].sum():,.0f})")
        W[(s, "mean")], W[(s, "pw")] = cube(om, "n_px"), pw
        for w in ("mean", "pw"):
            o, r = DS[f"{s}-original-{w}"], DS[f"{s}-reharmonized-{w}"]
            po, pr = panels[o.id], panels[r.id]
            e1 = (pr.year <= ser.era1[1]) & ~((s == "dmsp-like") & (pr.year == 2009))
            check(f"{r.id} era 1 = original x exp(link_ln)", close(pr[r.measure][e1], po[o.measure][e1] * np.exp(pr.link_ln[e1])).all())
            v, lo, hi = pr[r.measure], pr[f"{r.measure}_lo"], pr[f"{r.measure}_hi"]
            check(f"{r.id} lo <= value <= hi", bool(((lo <= v + 1e-12) & (v <= hi + 1e-12)).all()))
            check(f"{r.id} flag_rh_dark => 0", bool((v[pr.flag_rh_dark == 1] == 0).all()))
        nat_mean = np.nansum(cube(om, "ntl_mean") * W[(s, "mean")], 0)
        check(f"{s} national mean x pixels = total light", close(nat_mean, cube(a, "ntl_sum").sum(0)).all())
    eps = {}
    for i, d in DS.items():
        e = summaries[i]["anomalies"]["series"]["eps"]
        x = panels[i][d.measure].to_numpy(float)
        auto = 0.1 * float(np.median(x[x > 0]))
        check(f"{i} log offset = 0.1 x median positive", bool(close(e[d.measure], auto, 1e-6)), f"({e[d.measure]:.4g})")
        eps[i] = e
    for s in SERIES:
        same = [eps[i] for i in DS if DS[i].series.key == s]
        for k in ("ntl_pc_census", "ntl_mean_lit", "share_lit"):
            check(f"{s} {k} offset equal in the 4 datasets", len({round(x[k], 12) for x in same}) == 1)

    print("4. Web data")
    sizes = {}
    G = groups(units)
    geo = gpd.read_file(SHARED / "boundaries" / "bolivia343.geojson").merge(units, on="geo_id", validate="1:1")
    geo = geo.set_index("geo_id").loc[units.geo_id].reset_index()
    pts = geo.to_crs(4326).representative_point()
    bnd = geo.bounds
    dup = units.mun_name.value_counts()
    measures = MEASURES["measures"]
    for m in measures:
        for k in m["panels"]:
            if k not in DS and k not in SERIES:
                fail(f"measures.json: {m['id']} names an unknown panel {k}")
    meta = {
        "version": VERSION, "built": dt.date.today().isoformat(), "years": YEARS, "default": DEFAULT,
        "order": list(DS),
        "depts": [{"code": int(c), "name": n, "n": int(k)} for (c, n), k in units.groupby(["dept_code", "dept"]).size().items()],
        "units": [{"g": r.geo_id, "i": r.ine_mun_id, "n": r.mun_name, "a": r.mun_name_ascii, "d": int(r.dept_code),
                   "t": r.unit_type, "area": sig(r.area_geod_km2), "q": int(r.fifth), "p": r.prov_id,
                   "pop24": round(float(W[("viirs-like", "pw")][k, -1])),
                   "popc24": round(float(aux["viirs-like"].pop_census.to_numpy().reshape(N, T)[k, -1])),
                   "c": [round(pts.iloc[k].x, 4), round(pts.iloc[k].y, 4)], "b": [round(v, 4) for v in bnd.iloc[k].tolist()]}
                  for k, r in enumerate(units.itertuples())],
        "shared_names": sorted(dup[dup > 1].index.tolist()),
        "series": {}, "datasets": {}, "measures": measures, "units_text": MEASURES["units"],
    }
    for s, ser in SERIES.items():
        meta["series"][s] = {
            "key": s, "label": ser.label, "source": ser.source, "doi": ser.doi, "unit": ser.unit, "unit_short": ser.unit_short,
            "grid": ser.grid, "pixel": ser.pixel, "seam": list(ser.seam), "partial": list(ser.partial_years), "step": 2017,
            "eras": [{"id": k + 1, "from": e[0], "to": e[1], "en": n, "es": ERA_ES[n]}
                     for k, (e, n) in enumerate(zip((ser.era1, ser.era2), ser.era_names))],
            "lit": ser.lit,
        }

    def domain(a: np.ndarray) -> dict:
        v = a[np.isfinite(a)]
        pos = v[v > 0]
        return {"min": sig(v.min()) if v.size else None, "max": sig(v.max()) if v.size else None,
                "p005": sig(np.quantile(pos, 0.005)) if pos.size else None,
                "p995": sig(np.quantile(pos, 0.995)) if pos.size else None,
                "eps_auto": sig(0.1 * float(np.median(pos))) if pos.size else None}

    def bands(a: np.ndarray) -> list:
        return [{"year": y, **{f"p{q}": (sig(float(np.nanpercentile(a[:, j], q))) if np.isfinite(a[:, j]).any() else None)
                               for q in (10, 25, 50, 75, 90)}} for j, y in enumerate(YEARS)]

    def var_meta(dct, col, a, e=None):
        r = dct.loc[col] if col in dct.index else None
        return {"label": r.label if r is not None else "", "units": r.units if r is not None else "",
                "definition": (r.definition if r is not None else "")[:600], "eps": sig(e, 6) if e is not None else None, **domain(a)}

    NOT_VARS = {"year", "era", "viirs_phase", "vnl_phase", "partial_year", "fifth", "link_identified", "flag_rh_dark",
                "flag_mask_change"}
    for i, d in DS.items():
        df, dct = panels[i], dictionary(d.folder, "data/panel.csv")
        key = APP / "ds" / i
        m = d.measure
        a = cube(df, m)
        core = {"years": YEARS, "vars": [m], "data": {m: jcube(a)}}
        allvars = [c for c in df.columns if c not in NOT_VARS and not c.startswith("ln_") and not c.startswith("link_")
                   and pd.api.types.is_numeric_dtype(df[c]) and c not in (f"{m}_lo", f"{m}_hi")]
        vars_meta = {c: var_meta(dct, c, cube(df, c), eps[i][m] if c == m else None) for c in allvars}
        w = W[(d.series.key, d.weight)]
        agg = {"vars": [m], "weight": "n_px" if d.weight == "mean" else "pop_wp_2024",
               "g": {g: {m: wmean(a, w, rows)} for g, rows in G.items()}}
        if d.kind == "reharmonized":
            lo, hi = cube(df, f"{m}_lo"), cube(df, f"{m}_hi")
            core["lo"], core["hi"] = {m: jcube(lo)}, {m: jcube(hi)}
            first = df[df.year == YEARS[0]]
            core["link"] = {"ln": [sig(x, 6) for x in first.link_ln], "sd": [sig(x, 4) for x in first.link_sd],
                            "csd": [sig(x, 4) for x in first.link_common_sd], "id": [int(x) for x in first.link_identified],
                            "dark": jcube(cube(df, "flag_rh_dark"), 1)}
            for g, rows in G.items():   # the envelope: every unit at the end of its interval
                agg["g"][g]["lo"], agg["g"][g]["hi"] = wmean(lo, w, rows), wmean(hi, w, rows)
            vars_meta[m]["lo_hi"] = True
        sizes[f"ds/{i}/core.json"] = jdump(core, key / "core.json")
        sizes[f"ds/{i}/agg.json"] = jdump(split(agg), key / "agg.json")
        sizes[f"ds/{i}/bands.json"] = jdump({m: bands(a)}, key / "bands.json")
        for c in allvars:
            if c != m:
                sizes.setdefault("ds/*/var/*", 0)
                sizes["ds/*/var/*"] += jdump({"var": c, "data": jcube(cube(df, c))}, key / "var" / f"{c}.json")
        sizes[f"ds/{i}/anomalies.json"] = jdump(anomaly_data(d, units), key / "anomalies.json")
        sizes[f"ds/{i}/summary.json"] = jdump(summaries[i], key / "summary.json")
        lim = limits(d)
        topics = {x["topic"] for x in lim}
        for mm in measures:
            if (i in mm["panels"] or d.series.key in mm["panels"]) and mm["limit"] not in topics:
                fail(f"measures.json: {mm['id']} cites the limitation '{mm['limit']}', which {i} does not have")
        meta["datasets"][i] = {
            "id": i, "series": d.series.key, "kind": d.kind, "weight": d.weight, "order": d.order, "measure": m,
            "version": d.version, "stem": d.stem,
            "title": {"en": d.title, "es": title_es(d)},
            "curated": [mm["id"] for mm in measures if i in mm["panels"] or d.series.key in mm["panels"]],
            "vars": vars_meta, "limits": lim, "fitness": fitness(d), "cite": cite(d),
            "anomalies": {"rows": int(summaries[i]["anomalies"]["flags"]["rows"]),
                          "candidates": int(summaries[i]["anomalies"]["flags"]["candidates"])},
        }

    for s in SERIES:   # the series-wide auxiliaries: one copy per series, on the source's scale
        a, dct = aux[s], dictionary(SHARED, f"{s}_auxiliaries.csv")
        key = APP / "ds" / s
        if s == "dmsp-like":
            a = a.assign(gt63_share=np.where(a.ntl_sum > 0, a.ntl_sum_gt63 / a.ntl_sum.where(a.ntl_sum > 0), np.nan))
        ids = [mm["id"] for mm in measures if s in mm["panels"]]
        e = eps[f"{s}-original-mean"]
        core = {"years": YEARS, "vars": ids, "data": {c: jcube(cube(a, c), 6 if c in ("ntl_sum", "pop_census") else 4) for c in ids}}
        n_px = W[(s, "mean")]
        def agg_of(c, rows):
            if c in ("ntl_sum", "pop_census"):
                return total(cube(a, c), rows)
            num, den = {"ntl_pc_census": ("ntl_sum", "pop_census"), "ntl_mean_lit": ("ntl_sum_lit", "n_px_lit"),
                        "gt63_share": ("ntl_sum_gt63", "ntl_sum")}.get(c, (None, None))
            if c in ("share_lit", "share_litt"):
                return ratio(cube(a, "n_px_lit" if c == "share_lit" else "n_px_litt"), n_px, rows)
            return ratio(cube(a, num), cube(a, den), rows)
        agg = {"vars": ids, "g": {g: {c: agg_of(c, rows) for c in ids} for g, rows in G.items()}}
        nat_pc = np.array(agg["g"]["nat"]["ntl_pc_census"], float)
        check(f"{s} national light per person = total light / population",
              close(nat_pc, cube(a, "ntl_sum").sum(0) / cube(a, "pop_census").sum(0), 1e-3).all())
        sizes[f"ds/{s}/core.json"] = jdump(core, key / "core.json")
        sizes[f"ds/{s}/agg.json"] = jdump(split(agg), key / "agg.json")
        sizes[f"ds/{s}/bands.json"] = jdump({c: bands(cube(a, c)) for c in ids}, key / "bands.json")
        meta["series"][s]["curated"] = ids
        meta["series"][s]["vars"] = {c: var_meta(dct, c, cube(a, c), e.get(c)) for c in ids}
        meta["series"][s]["vars"].get("gt63_share", {}).update(label="Share of light above 63 DN: ntl_sum_gt63 / ntl_sum")

    # per-unit files, benchmarks, evaluation, story
    census = pd.read_csv(SHARED / "bolivia343_census_benchmarks.csv", dtype=KEYS)
    assets = pd.read_csv(SHARED / "bolivia343_census_assets.csv", dtype=KEYS)
    atlas = pd.read_csv(SHARED / "bolivia343_sdsn_atlas_benchmarks.csv", dtype={**KEYS, "ref_period": str}, low_memory=False)
    ameta = atlas.drop_duplicates("indicator").set_index("indicator")
    if set(ATLAS_PROFILE) - set(ameta.index):
        fail(f"atlas: profile indicators not in the atlas file: {sorted(set(ATLAS_PROFILE) - set(ameta.index))}")
    anoms = {i: pd.read_csv(d.folder / "validation" / "anomalies.csv", dtype=KEYS) for i, d in DS.items()}
    for r in units.itertuples():
        g = r.geo_id
        cz, az = census[census.geo_id == g].sort_values("census_year"), assets[assets.geo_id == g].sort_values("census_year")
        tz = atlas[(atlas.geo_id == g) & atlas.indicator.isin(ATLAS_PROFILE)]
        jdump({
            "census": [{"y": int(x.census_year), "pop": sig(x.pop_census, 7), "elec": sig(x.elec_rate), "grid": sig(x.elec_grid_rate)}
                       for x in cz.itertuples()],
            "assets": [{"y": int(x.census_year), "index": sig(x.asset_index), "elec": sig(x.electricity), "internet": sig(x.internet),
                        "fridge": sig(x.fridge), "tv": sig(x.tv)} for x in az.itertuples()],
            "atlas": {k: {str(int(x.atlas_year)): sig(x.value) for x in tz[tz.indicator == k].itertuples()} for k in ATLAS_PROFILE},
            "anomalies": {i: [{"y": int(x.year), "w": str(x.window), "t": x.anomaly_type, "tag": "" if pd.isna(x.context_tag) else x.context_tag,
                               "c": int(x.corroboration)} for x in a[a.geo_id == g].sort_values("year").itertuples()]
                          for i, a in anoms.items()},
        }, APP / "unit" / f"{r.ine_mun_id}.json")
    meta["atlas"] = {k: {"title": ameta.at[k, "title"], "sdg": int(ameta.at[k, "sdg"]), "sign": int(ameta.at[k, "expected_sign"])}
                     for k in ATLAS_PROFILE}
    sizes["bench.json"] = jdump(bench_data(units, census, assets, atlas), APP / "bench.json")
    sizes["evaluation.json"] = jdump(evaluation_data(), APP / "evaluation.json")
    sizes["story.json"] = jdump(story_numbers(units, panels, aux), APP / "story.json")
    sizes["meta.json"] = jdump(meta, APP / "meta.json")
    for f, b in sizes.items():
        print(f"  {f}: {b / 1024:,.0f} KB")

    print("5. Downloads")
    catalog: list[dict] = []
    build_downloads(catalog, units, panels, geo, medium, dsums, shsums, srcsums, G, W)
    finish_catalog(catalog)
    print(f"  {len(catalog)} files, {sum(e['bytes'] for e in catalog) / 1e6:,.1f} MB")

    # the executed notebooks link to the evaluation by its repository path (../../../evaluation/...), which on the site,
    # where datasets/<id>/ is served at data/<id>/, lands on /evaluation/: serve the evaluation files there too
    ev_pub = PUB / "evaluation"
    shutil.rmtree(ev_pub, ignore_errors=True)
    for f in EVAL_FILES:
        if (EVAL / f).is_file():
            (ev_pub / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(EVAL / f, ev_pub / f)
    print(f"  evaluation files also at /evaluation/ for the notebooks' links: {sum(1 for _ in ev_pub.rglob('*') if _.is_file())}")

    print("6. JSON API (public/api/v1/)")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from api import build_api
    api_out = PUB / "api" / "v1"
    shutil.rmtree(api_out, ignore_errors=True)
    asz = build_api(api_out, dict(DS=DS, SERIES=SERIES, YEARS=YEARS, VERSION=VERSION, units=units, panels=panels, aux=aux, W=W, G=G,
                                  meta=meta, census=census, assets=assets, atlas=atlas, ATLAS_PROFILE=ATLAS_PROFILE, EVAL=EVAL, ROOT=ROOT))
    for f, b in asz.items():
        print(f"  {f}: {b / 1024:,.0f} KB")
    print(f"  total {sum(asz.values()) / 1e6:,.1f} MB")
    print(f"done in {(dt.datetime.now() - t0).seconds} s")


def title_es(d) -> str:
    k = "original" if d.kind == "original" else "rearmonizado"
    w = "media simple" if d.weight == "mean" else "media ponderada por población"
    return f"{d.series.label}, {k}, {w}"


def anomaly_data(d, units) -> dict:
    """The anomaly table, compacted: dictionaries for the repeated strings, one row per flag and window."""
    a = pd.read_csv(d.folder / "validation" / "anomalies.csv", dtype=KEYS)
    if set(a.measure) != {d.measure}:
        fail(f"{d.id} anomalies: measures {set(a.measure)}, expected only {d.measure}")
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
    return {"measure": d.measure, "cols": ["u", "y", "type", "win", "score", "effect", "tags", "corrob", "era", "detail"],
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


def evaluation_data() -> dict:
    """The common evaluation as the site shows it: the frozen criteria's hashes, every dataset's results,
    and the recommendation with its decision trail."""
    lock = {}
    for line in (EVAL / "criteria.lock").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            digest, name = line.split(None, 1)
            lock[name.strip()] = digest
    head = (EVAL / "criteria.yaml").read_text().split("\ndatasets:", 1)[0]
    frozen = re.search(r"^frozen:\s*(\S+)", head, re.M).group(1)
    seed = int(re.search(r"^seed:\s*(\d+)", head, re.M).group(1))
    return {"frozen": frozen, "seed": seed, "lock": lock,
            "results": {i: json.loads((EVAL / "results" / f"{i}.json").read_text()) for i in DS},
            "recommendation": json.loads((EVAL / "results" / "recommendation.json").read_text())}


def story_numbers(units, panels, aux) -> dict:
    """Every number the story "From satellite pixel to municipal panel" quotes (La Paz, 2013), read from
    the panels: the VIIRS-like original datasets and auxiliaries, and the DMSP-like ones for the twin."""
    y = 2013
    U = units.set_index("ine_mun_id")
    def at(df, ine, col):
        g = U.at[ine, "geo_id"]
        return float(df.loc[(df.geo_id == g) & (df.year == y), col].iloc[0])
    vm, vp, va = panels["viirs-like-original-mean"], panels["viirs-like-original-pw"], aux["viirs-like"]
    dm, dp, da = panels["dmsp-like-original-mean"], panels["dmsp-like-original-pw"], aux["dmsp-like"]
    lp = "020101"
    if "La Paz" not in U.at[lp, "mun_name"]:
        fail("story: 020101 is not La Paz")
    x = vp[vp.year == y].ntl_pw.to_numpy() / va[va.year == y].ntl_mean_lit.to_numpy()
    x = x[np.isfinite(x)]
    contrasts = []
    for i in ("020101", "070101", "020105", "021703"):
        pw, lit, mean = at(vp, i, "ntl_pw"), at(va, i, "ntl_mean_lit"), at(vm, i, "ntl_mean")
        contrasts.append({"id": i, "name": U.at[i, "mun_name"], "pw": sig(pw), "lit": sig(lit), "mean": sig(mean), "ratio": sig(pw / lit, 3)})
    return {
        "year": y, "unit": lp, "name": U.at[lp, "mun_name"], "short": "La Paz",
        "viirs": {"area_km2": sig(U.at[lp, "area_geod_km2"]), "n_px": int(at(vm, lp, "n_px")), "n_px_lit": int(at(va, lp, "n_px_lit")),
                  "share_lit": sig(at(va, lp, "share_lit")), "ntl_sum": sig(at(va, lp, "ntl_sum"), 6),
                  "ntl_mean": sig(at(vm, lp, "ntl_mean")), "ntl_mean_lit": sig(at(va, lp, "ntl_mean_lit")),
                  "pop_wp_2024": round(at(vp, lp, "pop_wp_2024")), "ntl_pw": sig(at(vp, lp, "ntl_pw")),
                  "ratio": sig(at(vp, lp, "ntl_pw") / at(va, lp, "ntl_mean_lit"), 3), "threshold": SERIES["viirs-like"].lit["lit"]},
        "dmsp": {"ntl_mean": sig(at(dm, lp, "ntl_mean")), "ntl_mean_lit": sig(at(da, lp, "ntl_mean_lit")), "ntl_pw": sig(at(dp, lp, "ntl_pw"), 5),
                 "gt63_share": sig(at(da, lp, "ntl_sum_gt63") / at(da, lp, "ntl_sum"), 3), "share_lit": sig(at(da, lp, "share_lit"))},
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
    "data/panel.csv": ("data", "Panel: 343 units x 33 years (CSV)", "Panel: 343 unidades x 33 años (CSV)"),
    "data/panel.dta": ("data", "Panel (Stata, labelled)", "Panel (Stata, con etiquetas)"),
    "data/variables.csv": ("data", "Variable dictionary (CSV)", "Diccionario de variables (CSV)"),
    "data/codebook.pdf": ("data", "Stata codebook (PDF)", "Libro de códigos de Stata (PDF)"),
    "data/links.csv": ("data", "The links: one per unit, with its error model (CSV)", "Los enlaces: uno por unidad, con su modelo de error (CSV)"),
    "validation/anomalies.csv": ("validation", "Anomaly flags (CSV)", "Señales de anomalía (CSV)"),
    "validation/claims.json": ("validation", "The documents' numbers, machine-readable (JSON)", "Las cifras de los documentos, legibles por máquina (JSON)"),
    "validation/notebook_summary.json": ("validation", "Validation and anomaly results (JSON)", "Resultados de validación y anomalías (JSON)"),
    "validation/placebo_tasks.csv": ("validation", "Placebo-seam backtests (CSV)", "Pruebas de costura placebo (CSV)"),
    "notebooks/validation.html": ("notebooks", "Executed notebook: validation (HTML)", "Cuaderno ejecutado: validación (HTML)"),
    "notebooks/validation.ipynb": ("notebooks", "Executed notebook: validation (Jupyter)", "Cuaderno ejecutado: validación (Jupyter)"),
    "notebooks/anomalies.html": ("notebooks", "Executed notebook: space-time anomalies (HTML)", "Cuaderno ejecutado: anomalías espacio-temporales (HTML)"),
    "notebooks/anomalies.ipynb": ("notebooks", "Executed notebook: space-time anomalies (Jupyter)", "Cuaderno ejecutado: anomalías espacio-temporales (Jupyter)"),
}
SHARED_TITLES = {
    "README.md": ("docs", "Read me: the shared files", "Léame: los archivos compartidos"),
    "SHA256SUMS": ("license", "Checksums of every file (SHA-256)", "Sumas de verificación de cada archivo (SHA-256)"),
    "units.csv": ("units", "The 343 units: keys, names, departments, areas, fifths", "Las 343 unidades: claves, nombres, departamentos, áreas, quintos"),
    "variables.csv": ("units", "Dictionary of the shared files (CSV)", "Diccionario de los archivos compartidos (CSV)"),
    "viirs-like_auxiliaries.csv": ("auxiliaries", "VIIRS-like auxiliaries: total light, lit share, light per person (CSV)", "Auxiliares VIIRS-like: luz total, territorio iluminado, luz por habitante (CSV)"),
    "dmsp-like_auxiliaries.csv": ("auxiliaries", "DMSP-like auxiliaries: total light, lit shares, light per person (CSV)", "Auxiliares DMSP-like: luz total, territorio iluminado, luz por habitante (CSV)"),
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
        m = re.fullmatch(r"rasters/.+_(\d{4})\.tif", rel)
        if m:
            return ("rasters", f"Reharmonized pixel values, {m.group(1)} (Cloud-Optimized GeoTIFF)",
                    f"Valores de píxel rearmonizados, {m.group(1)} (GeoTIFF optimizado para la nube)")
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


def build_downloads(catalog, units, panels, geo, medium_path, dsums, shsums, srcsums, G, W):
    medium = gpd.read_file(medium_path)
    medium["ine_mun_id"] = medium.ine_mun_id.astype(str)
    medium = medium.set_index("geo_id").loc[units.geo_id].reset_index()
    dept_geo = geo.dissolve(by="dept_code", as_index=False)[["dept_code", "dept", "geometry"]]

    for i, d in DS.items():
        out = DATA_OUT / i
        mirror(d.folder, out, dsums[i], ["SHA256SUMS"], dataset_title(d), catalog, i)
        df, m = panels[i], d.measure
        cols = {m: cube(df, m)}
        if d.kind == "reharmonized":
            cols[f"{m}_lo"], cols[f"{m}_hi"] = cube(df, f"{m}_lo"), cube(df, f"{m}_hi")
        w = wide(units, cols)
        maps = out / "maps"
        maps.mkdir(parents=True, exist_ok=True)
        f = maps / f"{d.stem}_wide.csv"
        w.to_csv(f, index=False)
        add(catalog, f, i, "maps", "Wide, one row per unit: the measure x 33 years (CSV)", "Ancha, una fila por unidad: la medida x 33 años (CSV)", len(w), w.shape[1])
        mun = gpd.GeoDataFrame(w.merge(geo[["geo_id", "geometry"]], on="geo_id", validate="1:1"), geometry="geometry", crs=geo.crs)
        wt = W[(d.series.key, d.weight)]
        dept = pd.DataFrame([{"dept_code": int(g), **{f"{m}_{y}": v for y, v in zip(YEARS, wmean(cols[m], wt, rows))}}
                             for g, rows in G.items() if g != "nat"])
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
        s = mm[["geo_id", "ine_mun_id", "mun_name", "dept"] + [f"{m}_{y}" for y in YEARS] + ["geometry"]].copy()
        s.columns = ["geo_id", "ine_id", "name", "dept"] + [f"y{y}" for y in YEARS] + ["geometry"]
        pyogrio.write_dataframe(s, tmp / f"{d.stem}.shp", driver="ESRI Shapefile", layer_options={"ENCODING": "UTF-8"})
        with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
            for part in sorted(tmp.glob(f"{d.stem}.*")):
                info = zipfile.ZipInfo(part.name, date_time=ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, part.read_bytes())
            info = zipfile.ZipInfo("README.txt", date_time=ZIP_DATE)
            z.writestr(info, (
                f"NTL4Bolivia {VERSION}, {i}: the measure {m}, one column per year.\n"
                "Fields: geo_id (SDSN key), ine_id (INE 2024 code, TEXT with its leading zero), name, dept,\n"
                "y1992 ... y2024. Geometry simplified for mapping; the full geometry is in the GeoPackage.\n"
                "Encoding UTF-8 (.cpg). Licence CC BY 4.0; cite the dataset and its sources (CITATION.cff).\n"))
        add(catalog, f, i, "maps", "Wide, ready to map: municipalities (Shapefile, ZIP)", "Ancha, lista para mapear: municipios (Shapefile, ZIP)", N, None)

    sh = DATA_OUT / "shared"
    mirror(SHARED, sh, shsums, ["SHA256SUMS"], shared_title, catalog, "shared")
    f = sh / "boundaries" / "bolivia343.gpkg"
    geo[["geo_id", "ine_mun_id", "mun_name", "mun_name_ascii", "dept", "dept_code", "unit_type", "area_geod_km2", "prov_id", "fifth", "geometry"]].to_file(
        f, layer="municipalities", driver="GPKG")
    add(catalog, f, "shared", "maps", "Municipal boundaries with the units' keys (GeoPackage)", "Límites municipales con las claves de las unidades (GeoPackage)", N, None)
    ee_rels = [r for r in shsums if r.startswith("ee_exports/")]
    f = sh / "ee_exports.zip"
    zip_folder(SHARED, ee_rels, f, "ee_exports")
    add(catalog, f, "shared", "ee_exports", f"All Earth Engine reductions, cached ({len(ee_rels)} files, ZIP)", f"Todas las reducciones de Earth Engine ({len(ee_rels)} archivos, ZIP)")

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
        en = {"CRITERIA.md": "The criteria, frozen before the run", "criteria.yaml": "The criteria's parameters (YAML)",
              "criteria.lock": "The criteria's SHA-256 (the freeze)", "RECOMMENDATION.md": "The recommendation, by purpose",
              "scorecard.csv": "Scorecard: every statistic of every dataset (CSV)", "scorecard.md": "Scorecard (Markdown)",
              "run.py": "The evaluation's code (Python)"}.get(rel, f"Results: {Path(rel).stem} (JSON)")
        es = {"CRITERIA.md": "Los criterios, congelados antes de la ejecución", "criteria.yaml": "Los parámetros de los criterios (YAML)",
              "criteria.lock": "El SHA-256 de los criterios (la congelación)", "RECOMMENDATION.md": "La recomendación, por propósito",
              "scorecard.csv": "Tabla de resultados: cada estadístico de cada conjunto (CSV)", "scorecard.md": "Tabla de resultados (Markdown)",
              "run.py": "El código de la evaluación (Python)"}.get(rel, f"Resultados: {Path(rel).stem} (JSON)")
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
    jdump({"version": VERSION, "built": dt.date.today().isoformat(), "files": catalog}, DATA_OUT / "catalog.json")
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


if __name__ == "__main__":
    main()
