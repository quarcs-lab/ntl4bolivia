#!/usr/bin/env python
"""NTL4Bolivia data build.

Reads the two delivered panels (the pipeline folders are the single source of truth, never edited
here) and writes everything the site serves:

  public/data/{viirs-like,dmsp-like,shared}/   download files (copies, conversions, wide files)
  public/data/catalog.json, SHA256SUMS         the download catalogue and its checksums
  public/app-data/v1/                          compact web data for the explorer and the pages

Run after scripts/geo.mjs (it needs .cache/geo/mun_medium.geojson):
    uv run --project scripts scripts/build_data.py
Every input is first checked against its pipeline's SHA256SUMS; the department and national
aggregates are checked against the national figures quoted in the pipelines' variable
dictionaries. Any failure stops the build.
"""
from __future__ import annotations

import datetime as dt
import hashlib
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

import build_rh

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
PUB = SITE / "public"
DATA_OUT = PUB / "data"
RASTERS = ROOT / "rasters"
APP = PUB / "app-data" / "v1"
CACHE = SITE / ".cache"
MEASURES = json.loads((SITE / "scripts" / "measures.json").read_text(encoding="utf-8"))
YEARS = list(range(1992, 2025))
KEYS = {"geo_id": str, "ine_mun_id": str}

DS = {
    "viirs": dict(
        slug="viirs-like", label="VIIRS-like", pipe=ROOT / "ntl-popweighted-bolivia-adm3-viirs-like",
        data="viirs-like-via-bolivia343-boundaries", prefix="ntl_popw_bolivia343_annual",
        script="ntl-popweighted-bolivia-adm3-viirs-like.js", do="build_bolivia343_panel_dta.do",
        py=["build_bolivia343_benchmarks.py", "verify_bolivia343_claims.py", "check_bolivia343_panel_dta.py"],
        notebooks=["bolivia343_validation", "bolivia343_space_time_anomalies"],
        anomalies="bolivia343_anomalies.csv", diagnostics="bolivia343_light_diagnostics.csv",
        tests=["bolivia343_seam_bridge_tests.json"],
        eras=[{"id": 1, "from": 1992, "to": 2011, "en": "Reconstructed from DMSP", "es": "Reconstruido desde DMSP", "badge": "reconstructed"},
              {"id": 2, "from": 2012, "to": 2024, "en": "VIIRS", "es": "VIIRS", "badge": "viirs"}],
        seam=[2011, 2012], step=2017, partial=[1992, 2012],
        units="nW/cm²/sr", grid_m=463.83, source="Cheng et al. (2026)",
        source_doi="10.5194/essd-18-3449-2026", data_doi="10.25442/hku.31321315.v2",
    ),
    "dmsp": dict(
        slug="dmsp-like", label="DMSP-like", pipe=ROOT / "ntl-popweighted-bolivia-adm3-dmsp-like",
        data="dmsp-like-via-bolivia343-boundaries", prefix="ntl_popw_bolivia343_dmsplike_annual",
        script="ntl-popweighted-bolivia-adm3-dmsp-like.js", do="build_bolivia343_dmsplike_panel_dta.do",
        py=["build_bolivia343_benchmarks.py", "verify_bolivia343_dmsplike_claims.py", "check_bolivia343_dmsplike_panel_dta.py"],
        notebooks=["bolivia343_dmsplike_validation", "bolivia343_dmsplike_space_time_anomalies"],
        anomalies="bolivia343_dmsplike_anomalies.csv", diagnostics="bolivia343_dmsplike_light_diagnostics.csv",
        tests=["bolivia343_dmsplike_seam_tests.json", "bolivia343_dmsplike_threshold_test.json",
               "bolivia343_dmsplike_measurement_tests.json"],
        eras=[{"id": 1, "from": 1992, "to": 2013, "en": "DMSP-OLS (corrected)", "es": "DMSP-OLS (corregido)", "badge": "dmsp"},
              {"id": 2, "from": 2014, "to": 2024, "en": "VIIRS converted to DMSP-like", "es": "VIIRS convertido a DMSP-like", "badge": "viirs-derived"}],
        seam=[2013, 2014], step=2017, partial=[],
        units="DN", grid_m=927.66, source="Chiovelli et al. (2026)",
        source_doi="10.1093/ej/ueaf134", data_doi="10.5281/zenodo.20558766",
    ),
}
SHARED = [  # byte-identical in both packages (asserted), published once under /data/shared/
    "ntl_popw_bolivia343_annual_boundaries.geojson", "bolivia343_census_benchmarks.csv",
    "bolivia343_census_assets.csv", "bolivia343_population_annual_census.csv",
    "pop_bolivia343_wpr2025a_2015_2024.csv", "bolivia343_sdsn_atlas_benchmarks.csv",
    "bolivia_dept_gdp_ine.csv",
]
ID_COLS = ["ine_mun_id", "geo_id", "mun_name", "mun_name_ascii", "dept", "dept_code", "unit_type"]
NON_VARS = set(ID_COLS) | {"mun_id", "unit_type_code", "year"}
ATLAS_PROFILE = ["index_sdg", "sdg1_2_mpi", "sdg1_4_nbi", "sdg1_4_eep", "sdg1_4_ssb",
                 "sdg7_1_cee", "sdg11_1_ava", "sdg4_1_tad"]


def fail(msg: str) -> None:
    sys.exit(f"BUILD FAILED: {msg}")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_sums(folder: Path) -> None:
    """Every file listed in the pipeline's SHA256SUMS must match, byte for byte."""
    lines = (folder / "SHA256SUMS").read_text().splitlines()
    bad = [name for digest, name in (l.split(None, 1) for l in lines if l.strip())
           if sha256(folder / name.strip()) != digest]
    if bad:
        fail(f"{folder.name}: files differ from SHA256SUMS: {bad}")
    print(f"  {folder.name}: {len(lines)} files match SHA256SUMS")


def sig(x, n=4):
    """Round to n significant digits; NaN -> None (JSON null)."""
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return None
    if x == 0:
        return 0
    return float(f"{x:.{n}g}")


def jdump(obj, path: Path) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    path.write_text(s, encoding="utf-8")
    return len(s.encode())


def read_panel(cfg) -> pd.DataFrame:
    p = cfg["pipe"] / cfg["data"] / f"{cfg['prefix']}_panel_full.csv"
    df = pd.read_csv(p, dtype=KEYS, low_memory=False)
    if len(df) != 343 * 33 or df.geo_id.nunique() != 343 or sorted(df.year.unique()) != YEARS:
        fail(f"{p.name}: not a balanced 343 x 33 panel")
    if not df.ine_mun_id.str.fullmatch(r"\d{6}").all():
        fail(f"{p.name}: ine_mun_id is not 6-digit text")
    if "ntl_sum_gt63" in df:  # derived DMSP-like measure (measures.json: gt63_share)
        df["gt63_share"] = np.where(df.ntl_sum > 0, df.ntl_sum_gt63 / df.ntl_sum.where(df.ntl_sum > 0), np.nan)
    return df.sort_values(["ine_mun_id", "year"]).reset_index(drop=True)


def read_dictionary(cfg) -> pd.DataFrame:
    p = cfg["pipe"] / cfg["data"] / f"{cfg['prefix']}_panel_variables.csv"
    return pd.read_csv(p, dtype=str).fillna("")


# --------------------------------------------------------------------------------------------- #
# Aggregation to departments and Bolivia (documented on the methods page; formulas follow the
# variable dictionaries: sums add; brightness is re-weighted by its own denominator).
# --------------------------------------------------------------------------------------------- #
def aggregate(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    g = df.assign(_pw=df.ntl_pw_mean * df.pop_2024,
                  _nr=df.nonres_share * df.ntl_sum,
                  _nrw=df.ntl_sum.where(df.nonres_share.notna())).groupby(by + ["year"])
    out = pd.DataFrame({
        "ntl_sum": g.ntl_sum.sum(),
        "ntl_sum_lit": g.ntl_sum_lit.sum(),
        "ntl_sum_res": g.ntl_sum_res.sum(min_count=1),
        "pop_2024": g.pop_2024.sum(),
        "pop_census": g.pop_census.sum(),
        "n_px_lit_w": g.n_px_lit_w.sum(),
        "n_px_valid_w": g.n_px_valid_w.sum(),
        "units": g.geo_id.nunique(),
    })
    out["ntl_pw_mean"] = g._pw.sum() / out.pop_2024
    out["ntl_pc_census"] = out.ntl_sum / out.pop_census
    out["lit_share"] = out.n_px_lit_w / out.n_px_valid_w
    out["ntl_mean_lit"] = out.ntl_sum_lit / out.n_px_lit_w
    out["nonres_share"] = g._nr.sum() / g._nrw.sum()
    if "n_px_lit_t_w" in df:
        out["lit_share_t"] = g.n_px_lit_t_w.sum() / out.n_px_valid_w
        out["gt63_share"] = g.ntl_sum_gt63.sum() / out.ntl_sum
    return out.reset_index()


def assert_close(name, got, want, tol):
    if not abs(got - want) <= tol:
        fail(f"aggregate check {name}: got {got:.6g}, expected {want} ± {tol}")
    print(f"  ok {name}: {got:.4g} (dictionary: {want})")


def check_national(key: str, nat: pd.DataFrame) -> None:
    n = nat.set_index("year")
    r = lambda c, a, b: n.at[b, c] / n.at[a, c]
    assert_close(f"{key} pop_2024 total", n.at[2024, "pop_2024"], 12326588.92, 0.01)
    if key == "viirs":  # variable dictionary: era, viirs_phase, nonres_share notes
        assert_close("viirs total light 2011->12", r("ntl_sum", 2011, 2012) - 1, 0.053, 0.0005)
        assert_close("viirs lit share 2011->12", r("lit_share", 2011, 2012) - 1, -0.131, 0.0005)
        assert_close("viirs lit mean 2011->12 (x)", r("ntl_mean_lit", 2011, 2012), 1.25, 0.005)
        assert_close("viirs lit share 2016->17", r("lit_share", 2016, 2017) - 1, 0.41, 0.005)
        assert_close("viirs lit mean 2016->17", r("ntl_mean_lit", 2016, 2017) - 1, -0.25, 0.005)
        for y, v in [(1994, 0.378), (2012, 0.070), (2024, 0.143)]:
            assert_close(f"viirs nonres_share {y}", n.at[y, "nonres_share"], v, 0.0005)
    else:  # DMSP-like README §5.4 (log points) and the dictionary
        assert_close("dmsp total light 2013->14 (log)", math.log(r("ntl_sum", 2013, 2014)), 0.002, 0.0005)
        assert_close("dmsp lit share 2013->14 (log)", math.log(r("lit_share", 2013, 2014)), 0.236, 0.0005)
        assert_close("dmsp lit mean 2013->14 (log)", math.log(r("ntl_mean_lit", 2013, 2014)), -0.233, 0.0005)


# --------------------------------------------------------------------------------------------- #
def main() -> None:
    t0 = dt.datetime.now()
    medium = CACHE / "geo" / "mun_medium.geojson"
    if not medium.exists():
        fail("run scripts/geo.mjs first (.cache/geo/mun_medium.geojson is missing)")

    print("1. Integrity")
    for cfg in DS.values():
        check_sums(cfg["pipe"] / cfg["data"])
    check_sums(RASTERS)  # the annual rasters, byte for byte
    for f in SHARED:
        a, b = (sha256(cfg["pipe"] / cfg["data"] / f) for cfg in DS.values())
        if a != b:
            fail(f"{f} differs between the two packages; it cannot be published once as shared")
    print(f"  {len(SHARED)} shared files are byte-identical in both packages")

    for d in (DATA_OUT, APP / "viirs", APP / "dmsp", APP / "unit"):
        shutil.rmtree(d, ignore_errors=True)
    for f in ("meta.json",):
        (APP / f).unlink(missing_ok=True)

    print("2. Panels and aggregates")
    panels = {k: read_panel(c) for k, c in DS.items()}
    dicts = {k: read_dictionary(c) for k, c in DS.items()}
    aggs = {}
    for k, df in panels.items():
        dept = aggregate(df, ["dept_code"])
        nat = aggregate(df.assign(nation=0), ["nation"])
        check_national(k, nat)
        aggs[k] = (dept, nat)

    base = panels["viirs"]
    units = base[base.year == 2024].sort_values("ine_mun_id").reset_index(drop=True)
    order = units.ine_mun_id.tolist()
    for k, df in panels.items():  # same units, same order, same keys in both panels
        u = df[df.year == 2024].sort_values("ine_mun_id")
        if u.ine_mun_id.tolist() != order or u.geo_id.tolist() != units.geo_id.tolist():
            fail(f"{k}: units differ from the VIIRS-like panel")

    print("3. Geometry facts")
    full = gpd.read_file(DS["viirs"]["pipe"] / DS["viirs"]["data"] / SHARED[0])
    full["ine_mun_id"] = full.ine_mun_id.astype(str)
    full = full.set_index("ine_mun_id").loc[order].reset_index()
    pts = full.to_crs(4326).representative_point()
    bounds = full.bounds

    # ---------------------------------------------------------------------------------- meta
    measures = MEASURES["measures"]
    deps = (units.groupby(["dept_code", "dept"]).size().reset_index(name="n")
            .rename(columns={"dept_code": "code", "dept": "name"}).to_dict("records"))
    meta = {
        "version": {"viirs": "3.1.1", "dmsp": "1.0"},
        "built": dt.date.today().isoformat(),
        "years": YEARS,
        "depts": [{k: (int(v) if isinstance(v, (np.integer,)) else v) for k, v in d.items()} for d in deps],
        "units": [
            {"g": r.geo_id, "i": r.ine_mun_id, "n": r.mun_name, "a": r.mun_name_ascii,
             "d": int(r.dept_code), "t": r.unit_type, "area": sig(r.area_ea_km2),
             "pop24": round(float(r.pop_2024)), "popc24": round(float(r.pop_census)),
             "c": [round(pts.iloc[i].x, 4), round(pts.iloc[i].y, 4)],
             "b": [round(v, 4) for v in bounds.iloc[i].tolist()]}
            for i, r in enumerate(units.itertuples())
        ],
        "datasets": {},
        "units_text": MEASURES["units"],
        "measures": measures,
    }
    dup = units.mun_name.value_counts()
    meta["shared_names"] = sorted(dup[dup > 1].index.tolist())

    print("4. Web data")
    sizes = {}
    for k, df in panels.items():
        cfg = DS[k]
        dct = dicts[k].set_index("variable")
        curated = [m["id"] for m in measures if k in m["datasets"]]
        numeric = [c for c in df.columns if c not in NON_VARS and pd.api.types.is_numeric_dtype(df[c])]
        allvars = [c for c in numeric if c in dct.index or c in curated]

        def cube(col):
            a = df[col].to_numpy(dtype=float).reshape(343, 33)
            return [[sig(v) for v in row] for row in a]

        def domain(col):
            v = df[col].to_numpy(dtype=float)
            v = v[np.isfinite(v)]
            pos = v[v > 0]
            return {"min": sig(v.min()) if v.size else None, "max": sig(v.max()) if v.size else None,
                    "p005": sig(np.quantile(pos, 0.005)) if pos.size else None,
                    "p995": sig(np.quantile(pos, 0.995)) if pos.size else None,
                    "eps_auto": sig(0.1 * float(np.median(pos))) if pos.size else None}

        # municipal distribution per year (p10, p25, p50, p75, p90) for the trajectory bands
        bands = {}
        for c in curated:
            a = df[c].to_numpy(dtype=float).reshape(343, 33)
            bands[c] = [{"year": y, **{f"p{q}": sig(float(np.nanpercentile(a[:, j], q))) if np.isfinite(a[:, j]).any() else None
                                       for q in (10, 25, 50, 75, 90)}} for j, y in enumerate(YEARS)]
        sizes[f"{k}/bands.json"] = jdump(bands, APP / k / "bands.json")
        sizes[f"{k}/core.json"] = jdump({"years": YEARS, "vars": curated,
                                         "data": {c: cube(c) for c in curated}}, APP / k / "core.json")
        for c in allvars:
            sizes.setdefault(f"{k}/var/*", 0)
            sizes[f"{k}/var/*"] += jdump({"var": c, "data": cube(c)}, APP / k / "var" / f"{c}.json")

        dept, nat = aggs[k]
        aggvars = [c for c in curated if c in dept.columns]
        agg = {"vars": aggvars, "dept": {}, "nat": {}}
        for code, g in dept.groupby("dept_code"):
            g = g.set_index("year").loc[YEARS]
            agg["dept"][str(int(code))] = {c: [sig(x) for x in g[c]] for c in aggvars}
        n = nat.set_index("year").loc[YEARS]
        agg["nat"] = {c: [sig(x) for x in n[c]] for c in aggvars}
        sizes[f"{k}/agg.json"] = jdump(agg, APP / k / "agg.json")

        meta["datasets"][k] = {
            "slug": cfg["slug"], "label": cfg["label"], "units": cfg["units"], "grid_m": cfg["grid_m"],
            "eras": cfg["eras"], "seam": cfg["seam"], "step": cfg["step"], "partial": cfg["partial"],
            "source": cfg["source"], "source_doi": cfg["source_doi"], "data_doi": cfg["data_doi"],
            "curated": curated,
            "vars": {c: {"label": dct.at[c, "label"] if c in dct.index else "",
                         "units": dct.at[c, "units"] if c in dct.index else "",
                         "formula": dct.at[c, "formula"] if c in dct.index else "",
                         "notes": (dct.at[c, "notes"] if c in dct.index else "")[:600],
                         # the dictionary documents the log offset on the ln_<var> row: ln(<var> + eps)
                         "eps": sig(float(dct.at[f"ln_{c}", "epsilon"])) if f"ln_{c}" in dct.index and dct.at[f"ln_{c}", "epsilon"] else None,
                         **domain(c)}
                     for c in allvars},
            "shortlist": int(df.groupby("geo_id").anom_shortlist.max().sum()),
        }

    # ------------------------------------------------------------------------- per-unit files
    V = DS["viirs"]["pipe"] / DS["viirs"]["data"]
    census = pd.read_csv(V / "bolivia343_census_benchmarks.csv", dtype=KEYS)
    assets = pd.read_csv(V / "bolivia343_census_assets.csv", dtype=KEYS)
    atlas = pd.read_csv(V / "bolivia343_sdsn_atlas_benchmarks.csv", dtype={**KEYS, "ref_period": str},
                        low_memory=False)
    atlas_meta = (atlas.drop_duplicates("indicator").set_index("indicator")
                  [["title", "sdg", "kind", "expected_sign"]])
    atlas_sel = [a for a in ATLAS_PROFILE if a in atlas_meta.index]
    anoms = {k: pd.read_csv(c["pipe"] / c["data"] / c["anomalies"], dtype=KEYS) for k, c in DS.items()}
    for r in units.itertuples():
        i = r.ine_mun_id
        cz = census[census.ine_mun_id == i].sort_values("census_year")
        az = assets[assets.ine_mun_id == i].sort_values("census_year")
        tz = atlas[(atlas.ine_mun_id == i) & atlas.indicator.isin(atlas_sel)]
        rec = {
            "census": [{"y": int(x.census_year), "pop": sig(x.pop_census, 7), "elec": sig(x.elec_rate),
                        "grid": sig(x.elec_grid_rate)} for x in cz.itertuples()],
            "assets": [{"y": int(x.census_year), "index": sig(x.asset_index), "elec": sig(x.electricity),
                        "internet": sig(x.internet), "fridge": sig(x.fridge), "tv": sig(x.tv)}
                       for x in az.itertuples()],
            "atlas": {a: {str(int(x.atlas_year)): sig(x.value) for x in tz[tz.indicator == a].itertuples()}
                      for a in atlas_sel},
            "anomalies": {k: [{"m": x.measure, "y": int(x.year), "w": x.window, "t": x.anomaly_type,
                               "tag": x.context_tag, "c": int(x.corroboration)}
                              for x in a[a.ine_mun_id == i].sort_values("year").itertuples()]
                          for k, a in anoms.items()},
        }
        jdump(rec, APP / "unit" / f"{i}.json")
    meta["atlas"] = {a: {"title": atlas_meta.at[a, "title"], "sdg": int(atlas_meta.at[a, "sdg"]),
                         "sign": int(atlas_meta.at[a, "expected_sign"])} for a in atlas_sel}
    rh = build_rh.web(sys.modules[__name__], panels, dicts, meta, sizes)  # the reharmonized panels
    sizes["meta.json"] = jdump(meta, APP / "meta.json")
    sizes["story.json"] = jdump(story_numbers(panels), APP / "story.json")
    sizes["bench.json"] = jdump(bench_data(order, census, assets, atlas, V), APP / "bench.json")
    for k, a in anoms.items():
        sizes[f"{k}/anomalies.json"] = jdump(anomaly_data(a, order), APP / k / "anomalies.json")
        sizes[f"{k}/fitness.json"] = jdump(fitness_rows(DS[k]), APP / k / "fitness.json")
    for f, b in sizes.items():
        print(f"  {f}: {b / 1024:,.0f} KB")

    print("5. Downloads")
    catalog = build_downloads(panels, aggs, units, full, medium)
    build_rh.files(sys.modules[__name__], rh, units, full, medium, catalog)
    finish_catalog(catalog)
    print(f"  {len(catalog)} files, {sum(e['bytes'] for e in catalog) / 1e6:,.1f} MB")
    print(f"done in {(dt.datetime.now() - t0).seconds} s")


ANOM_MEASURE = {"PWMean_NTL": "ntl_pw_mean", "SumPC_NTL": "ntl_pc_census", "Mean_NTL": "ntl_mean_lit", "LitShare": "lit_share"}


def bench_data(order, census, assets, atlas, folder) -> dict:
    """Benchmarks for the Validation page, as arrays in the units' order (meta.units)."""
    idx = {i: n for n, i in enumerate(order)}

    def arr(df, col):
        out = [None] * len(order)
        for i, v in zip(df.ine_mun_id, df[col]):
            out[idx[i]] = sig(v, 6) if pd.notna(v) else None
        return out

    out = {"census": {}, "assets": {}, "atlas": {"ind": [], "v": {}}, "gdp": {}}
    for y, g in census.groupby("census_year"):
        out["census"][str(int(y))] = {"pop": arr(g, "pop_census"), "elec": arr(g, "elec_rate"), "grid": arr(g, "elec_grid_rate")}
    for y, g in assets.groupby("census_year"):
        out["assets"][str(int(y))] = {"index": arr(g, "asset_index"), "internet": arr(g, "internet")}
    meta = atlas.drop_duplicates("indicator").set_index("indicator")
    for ind in sorted(meta.index, key=lambda a: (int(meta.at[a, "sdg"]), a)):
        m = meta.loc[ind]
        out["atlas"]["ind"].append({"k": ind, "t": m.title, "sdg": int(m.sdg), "kind": m.kind, "fam": m.family,
                                    "sign": int(m.expected_sign)})
        g = atlas[atlas.indicator == ind]
        out["atlas"]["v"][ind] = {str(int(y)): arr(gy, "value") for y, gy in g.groupby("atlas_year")}
    gdp = pd.read_csv(folder / "bolivia_dept_gdp_ine.csv")
    for d, g in gdp.groupby("dept_code"):
        out["gdp"][str(int(d))] = [{"y": int(x.year), "gdp": sig(x.gdp_mp, 6), "extr": sig(x.gdp_extractive, 6),
                                    "p": int(x.preliminary)} for x in g.sort_values("year").itertuples()]
    if len(out["atlas"]["ind"]) != 68:
        fail(f"atlas: {len(out['atlas']['ind'])} indicators, expected 68")
    return out


def anomaly_data(a: pd.DataFrame, order) -> dict:
    """The anomaly table, compacted: dictionaries for the repeated strings, one row per flag and window."""
    idx = {i: n for n, i in enumerate(order)}
    if set(a.measure) - set(ANOM_MEASURE):
        fail(f"anomalies: unknown measures {set(a.measure) - set(ANOM_MEASURE)}")
    types = sorted(a.anomaly_type.unique())
    windows = sorted(a.window.astype(str).unique())
    tags = sorted({t for x in a.context_tag.fillna("") for t in x.split("+") if t})
    rows = []
    for x in a.itertuples():
        tg = [t for t in str(x.context_tag).split("+") if t and t != "nan"]
        rows.append([idx[x.ine_mun_id], ANOM_MEASURE[x.measure], int(x.year), types.index(x.anomaly_type),
                     windows.index(str(x.window)), sig(x.score, 3), sig(x.effect, 3),
                     sum(1 << tags.index(t) for t in tg), int(x.corroboration), str(x.era), str(x.detail)])
    return {"cols": ["u", "m", "y", "type", "win", "score", "effect", "tags", "corrob", "era", "detail"],
            "types": types, "windows": windows, "tags": tags, "rows": rows}


def fitness_rows(cfg) -> list:
    """QUALITY.md §1 'Fitness for use', parsed from the pipeline's own table (never re-worded here)."""
    text = (cfg["pipe"] / cfg["data"] / "QUALITY.md").read_text(encoding="utf-8")
    sec = text.split("## 1. Fitness for use", 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0] in ("use", "") or set(cells[0]) <= set("-: "):
            continue
        use, verdict, evidence = cells
        v = verdict.lower()
        level = ("na" if "not testable" in v else "good" if v.startswith("**credible") or "no artifact" in v else
                 "fair" if any(w in v for w in ("indicative", "weakly validated", "precise")) else "poor")
        rows.append({"use": use, "verdict": verdict, "evidence": evidence.replace("\\|", "|"), "level": level})
    if len(rows) < 8:
        fail(f"{cfg['label']} QUALITY.md §1: parsed {len(rows)} rows")
    return rows


def story_numbers(panels) -> dict:
    """Every number the story "From satellite pixel to municipal panel" quotes, read from the panels."""
    v = panels["viirs"].set_index(["ine_mun_id", "year"])
    d = panels["dmsp"].set_index(["ine_mun_id", "year"])
    lp, y = "020101", 2013
    r = v.loc[(lp, y)]
    q = d.loc[(lp, y)]
    x = panels["viirs"][panels["viirs"].year == y]
    ratio = (x.ntl_pw_mean / x.ntl_mean_lit).replace([np.inf, -np.inf], np.nan)
    contrasts = []
    for i in ("020101", "070101", "020105", "021703"):
        rr = v.loc[(i, y)]
        contrasts.append({"id": i, "name": rr.mun_name, "pw": sig(rr.ntl_pw_mean), "lit": sig(rr.ntl_mean_lit),
                          "ratio": sig(rr.ntl_pw_mean / rr.ntl_mean_lit, 3)})
    return {
        "year": y, "unit": lp, "name": r.mun_name,
        "viirs": {"area_km2": sig(r.area_ea_km2), "n_px_valid": int(r.n_px_valid), "n_px_lit": int(r.n_px_lit),
                  "lit_share": sig(r.lit_share), "ntl_sum": sig(r.ntl_sum, 6), "ntl_mean_lit": sig(r.ntl_mean_lit),
                  "pop_2024": round(float(r.pop_2024)), "ntl_pw_mean": sig(r.ntl_pw_mean),
                  "ratio": sig(r.ntl_pw_mean / r.ntl_mean_lit, 3), "threshold": 0.4},
        "dmsp": {"ntl_mean_lit": sig(q.ntl_mean_lit), "ntl_pw_mean": sig(q.ntl_pw_mean, 5), "gt63_share": sig(q.ntl_sum_gt63 / q.ntl_sum, 3),
                 "lit_share": sig(q.lit_share)},
        "contrasts": contrasts,
        "median_ratio": sig(float(ratio.median()), 2), "share_ratio_gt1": sig(float((ratio > 1).mean()), 2),
        # not in the panel: the weight experiment of the VIIRS-like README §5.6 (constrained R2025A vs unconstrained GP)
        "weight_swap": {"constrained": 42.54, "unconstrained": 21.14, "source": "README §5.6"},
    }


# --------------------------------------------------------------------------------------------- #
# Downloads
# --------------------------------------------------------------------------------------------- #
TITLES = {  # (group, EN, ES) per file pattern; the description comes from the pipeline docs
    "panel.csv": ("panel", "Panel, Earth Engine columns (CSV)", "Panel, columnas de Earth Engine (CSV)"),
    "panel_full.csv": ("panel", "Analysis panel, all variables (CSV)", "Panel de análisis, todas las variables (CSV)"),
    "panel.dta": ("panel", "Analysis panel, all variables (Stata)", "Panel de análisis, todas las variables (Stata)"),
    "panel_variables.csv": ("panel", "Variable dictionary (CSV)", "Diccionario de variables (CSV)"),
    "panel_codebook.pdf": ("panel", "Stata codebook (PDF)", "Libro de códigos de Stata (PDF)"),
    "mun_wide.csv": ("maps", "Wide table, headline measures × years (CSV)", "Tabla ancha, medidas principales × años (CSV)"),
    "mun_wide.gpkg": ("maps", "Wide, ready to map: municipalities + departments (GeoPackage)", "Ancha, lista para mapear: municipios + departamentos (GeoPackage)"),
    "mun_wide.geojson": ("maps", "Wide, ready to map: municipalities (GeoJSON)", "Ancha, lista para mapear: municipios (GeoJSON)"),
    "mun_wide_shp.zip": ("maps", "Wide, ready to map: one Shapefile per measure (ZIP)", "Ancha, lista para mapear: un Shapefile por medida (ZIP)"),
}


def add(catalog, path: Path, ds, group, en, es, rows=None, cols=None):
    catalog.append({
        "path": str(path.relative_to(DATA_OUT)), "ds": ds, "group": group,
        "format": path.suffix.lstrip(".").lower() if not path.name.endswith("_shp.zip") else "shp",
        "bytes": path.stat().st_size, "sha256": sha256(path), "rows": rows, "cols": cols,
        "title": {"en": en, "es": es},
    })


def wide(df: pd.DataFrame, vars_: list[str], ids: list[str]) -> pd.DataFrame:
    """One row per unit, one column per measure x year (measure_year), ID columns first."""
    key = ids[0]
    w = df.pivot(index=key, columns="year", values=vars_)
    w.columns = [f"{v}_{y}" for v, y in w.columns]
    idf = df[ids].drop_duplicates(key).set_index(key)
    if len(idf) != len(w):
        fail(f"wide(): ID columns are not constant within {key}")
    return idf.join(w).reset_index()


def build_downloads(panels, aggs, units, full: gpd.GeoDataFrame, medium_path: Path):
    catalog: list[dict] = []
    medium = gpd.read_file(medium_path)
    medium["ine_mun_id"] = medium.ine_mun_id.astype(str)
    medium = medium.set_index("ine_mun_id").loc[units.ine_mun_id].reset_index()

    # Shared: boundaries and benchmarks, once.
    sh = DATA_OUT / "shared"
    sh.mkdir(parents=True, exist_ok=True)
    src = DS["viirs"]["pipe"] / DS["viirs"]["data"]
    shared_titles = {
        "ntl_popw_bolivia343_annual_boundaries.geojson": ("maps", "Municipal boundaries, 343 units (GeoJSON)", "Límites municipales, 343 unidades (GeoJSON)"),
        "bolivia343_census_benchmarks.csv": ("benchmarks", "Census population and household electricity, 1992–2024", "Población censal y electricidad de los hogares, 1992–2024"),
        "bolivia343_census_assets.csv": ("benchmarks", "Census household assets and asset index, 2001–2024", "Bienes de los hogares e índice de activos, 2001–2024"),
        "bolivia343_population_annual_census.csv": ("benchmarks", "Census population interpolated to every year", "Población censal interpolada a cada año"),
        "pop_bolivia343_wpr2025a_2015_2024.csv": ("benchmarks", "WorldPop R2025A population by year, 2015–2024", "Población WorldPop R2025A por año, 2015–2024"),
        "bolivia343_sdsn_atlas_benchmarks.csv": ("benchmarks", "SDSN Bolivia Atlas ODS 2026 indicators (long)", "Indicadores del Atlas ODS 2026 de SDSN Bolivia (largo)"),
        "bolivia_dept_gdp_ine.csv": ("benchmarks", "Department GDP (INE)", "PIB departamental (INE)"),
    }
    for f in SHARED:
        out = sh / f
        shutil.copyfile(src / f, out)
        g, en, es = shared_titles[f]
        rows = cols = None
        if out.suffix == ".csv":
            t = pd.read_csv(out, dtype=str, low_memory=False)
            rows, cols = len(t), t.shape[1]
        add(catalog, out, "shared", g, en, es, rows, cols)
    gpkg = sh / "ntl_popw_bolivia343_annual_boundaries.gpkg"
    full.to_file(gpkg, layer="municipalities", driver="GPKG")
    add(catalog, gpkg, "shared", "maps", "Municipal boundaries, 343 units (GeoPackage)", "Límites municipales, 343 unidades (GeoPackage)", 343, None)
    shpzip = sh / "ntl_popw_bolivia343_annual_boundaries_shp.zip"
    with zipfile.ZipFile(shpzip, "w", zipfile.ZIP_DEFLATED) as z:
        for ext in ("shp", "shx", "dbf", "prj", "cpg"):
            part = src / f"ntl_popw_bolivia343_annual_boundaries.{ext}"
            if not part.exists():
                fail(f"missing Shapefile part {part.name}")
            z.write(part, part.name)
    add(catalog, shpzip, "shared", "maps", "Municipal boundaries, 343 units (Shapefile, ZIP)", "Límites municipales, 343 unidades (Shapefile, ZIP)", 343, None)

    dept_geo = full.dissolve(by="dept", as_index=False)[["dept", "geometry"]]
    for k, cfg in DS.items():
        out = DATA_OUT / cfg["slug"]
        out.mkdir(parents=True, exist_ok=True)
        d = cfg["pipe"] / cfg["data"]
        p = cfg["prefix"]
        for suffix in ("panel.csv", "panel_full.csv", "panel.dta", "panel_variables.csv", "panel_codebook.pdf"):
            f = d / f"{p}_{suffix}"
            shutil.copyfile(f, out / f.name)
            rows = cols = None
            if f.suffix == ".csv":
                t = pd.read_csv(f, dtype=str, low_memory=False)
                rows, cols = len(t), t.shape[1]
            g, en, es = TITLES[suffix]
            add(catalog, out / f.name, cfg["slug"], g, en, es, rows, cols)
        for f, g, en, es in [
            (cfg["anomalies"], "diagnostics", "Anomaly flags (spikes, breaks, spatial outliers)", "Señales de anomalía (picos, quiebres, atípicos espaciales)"),
            (cfg["diagnostics"], "diagnostics", "Light diagnostics: non-residential, fire, impervious, monthly precision", "Diagnósticos de luz: no residencial, fuego, superficie impermeable, precisión mensual"),
        ] + [(t, "diagnostics", f"Pre-registered test results ({t.split('_', 1)[1].replace('.json', '').replace('_', ' ')})",
              f"Resultados de pruebas prerregistradas ({t.split('_', 1)[1].replace('.json', '').replace('_', ' ')})") for t in cfg["tests"]]:
            shutil.copyfile(d / f, out / f)
            rows = cols = None
            if f.endswith(".csv"):
                t = pd.read_csv(out / f, dtype=str, low_memory=False)
                rows, cols = len(t), t.shape[1]
            add(catalog, out / f, cfg["slug"], g, en, es, rows, cols)
        for nb in cfg["notebooks"]:
            for ext in ("html", "ipynb"):
                shutil.copyfile(cfg["pipe"] / f"{nb}.{ext}", out / f"{nb}.{ext}")
                kind = "validation" if "validation" in nb else "space-time anomalies"
                add(catalog, out / f"{nb}.{ext}", cfg["slug"], "notebooks",
                    f"Executed notebook: {kind} ({ext.upper()})", f"Cuaderno ejecutado: {'validación' if kind == 'validation' else 'anomalías espacio-temporales'} ({ext.upper()})")
        code = out / "code"
        code.mkdir(exist_ok=True)
        for f, en, es in [(cfg["script"], "Earth Engine build script (JavaScript)", "Script de construcción en Earth Engine (JavaScript)"),
                          (cfg["do"], "Stata panel build (.do)", "Construcción del panel en Stata (.do)")] + \
                         [(f, f"Python: {f}", f"Python: {f}") for f in cfg["py"]]:
            shutil.copyfile(cfg["pipe"] / f, code / f)
            add(catalog, code / f, cfg["slug"], "code", en, es)
        for f in ("LICENSE", "CITATION.cff"):
            shutil.copyfile(cfg["pipe"] / "publish" / f, out / f)
            add(catalog, out / f, cfg["slug"], "license", f, f)
        shutil.copyfile(d / "references.bib", out / "references.bib")
        add(catalog, out / "references.bib", cfg["slug"], "license", "References (BibTeX)", "Referencias (BibTeX)")
        # Annual rasters (rasters/ at the repository root, fetched from Earth Engine and committed)
        rsrc = RASTERS / cfg["slug"]
        tifs = sorted(rsrc.glob("*.tif"))
        if [int(f.stem[-4:]) for f in tifs] != list(range(1992, 2025)):
            fail(f"rasters/{cfg['slug']}: expected one GeoTIFF per year 1992-2024, found {len(tifs)}")
        rout = out / "rasters"
        rout.mkdir(exist_ok=True)
        shutil.copyfile(RASTERS / "README.md", rout / "README.md")
        add(catalog, rout / "README.md", cfg["slug"], "rasters", "About these rasters: grid, units, sources, how to read them",
            "Acerca de estos rásteres: grilla, unidades, fuentes, cómo leerlos")
        for f in tifs:
            shutil.copyfile(f, rout / f.name)
            y = f.stem[-4:]
            add(catalog, rout / f.name, cfg["slug"], "rasters", f"Night-light raster of Bolivia, {y} (GeoTIFF)",
                f"Ráster de luces nocturnas de Bolivia, {y} (GeoTIFF)")

        # Wide, ready to map: headline measures x 33 years
        df = panels[k]
        vars_ = [m["id"] for m in MEASURES["measures"] if k in m["datasets"]]
        w = wide(df, vars_, ID_COLS)
        w = w.set_index("ine_mun_id").loc[units.ine_mun_id].reset_index()[ID_COLS + [c for c in w.columns if c not in ID_COLS]]
        f = out / f"{p}_mun_wide.csv"
        w.to_csv(f, index=False)
        add(catalog, f, cfg["slug"], "maps", *TITLES["mun_wide.csv"][1:], len(w), w.shape[1])

        mun_full = gpd.GeoDataFrame(w.merge(full[["ine_mun_id", "geometry"]], on="ine_mun_id", validate="1:1"),
                                    geometry="geometry", crs=full.crs)
        dept, _ = aggs[k]
        dw = wide(dept.merge(units[["dept_code", "dept"]].drop_duplicates(), on="dept_code"),
                  [c for c in vars_ if c in dept.columns], ["dept_code", "dept"])
        dept_full = gpd.GeoDataFrame(dw.merge(dept_geo, on="dept", validate="1:1"), geometry="geometry", crs=full.crs)
        f = out / f"{p}_mun_wide.gpkg"
        mun_full.to_file(f, layer="mun_wide", driver="GPKG")
        dept_full.to_file(f, layer="dept_wide", driver="GPKG", mode="a")
        add(catalog, f, cfg["slug"], "maps", *TITLES["mun_wide.gpkg"][1:], 343, mun_full.shape[1] - 1)

        mun_med = gpd.GeoDataFrame(w.merge(medium[["ine_mun_id", "geometry"]], on="ine_mun_id", validate="1:1"),
                                   geometry="geometry", crs=medium.crs)
        f = out / f"{p}_mun_wide.geojson"
        pyogrio.write_dataframe(mun_med, f, driver="GeoJSON", layer_options={"COORDINATE_PRECISION": 5, "RFC7946": "YES"})
        add(catalog, f, cfg["slug"], "maps", *TITLES["mun_wide.geojson"][1:], 343, mun_med.shape[1] - 1)

        # One Shapefile per measure: geo_id, ine_id, name, dept, y1992..y2024 (all names <= 10 chars)
        f = out / f"{p}_mun_wide_shp.zip"
        tmp = CACHE / "shp" / k
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
            for v in vars_:
                s = mun_med[["geo_id", "ine_mun_id", "mun_name", "dept"] + [f"{v}_{y}" for y in YEARS] + ["geometry"]].copy()
                s.columns = ["geo_id", "ine_id", "name", "dept"] + [f"y{y}" for y in YEARS] + ["geometry"]
                assert all(len(c) <= 10 for c in s.columns)
                base = tmp / f"{p}_{v}"
                pyogrio.write_dataframe(s, base.with_suffix(".shp"), driver="ESRI Shapefile",
                                        layer_options={"ENCODING": "UTF-8"})
                for part in sorted(tmp.glob(f"{p}_{v}.*")):
                    z.write(part, part.name)
            z.writestr("README.txt", (
                f"NTL4Bolivia - {cfg['label']} panel, one Shapefile per headline measure.\n"
                "Fields: geo_id (SDSN key), ine_id (INE 2024 code, TEXT with its leading zero), name, dept,\n"
                "y1992 ... y2024 (the measure's value in each year; empty = not defined, see the dictionary).\n"
                "Geometry: simplified for mapping; the full-resolution geometry is in the GeoPackage.\n"
                "Encoding UTF-8 (.cpg). Licence CC BY 4.0; cite the data set and its sources (CITATION.cff).\n"))
        add(catalog, f, cfg["slug"], "maps", *TITLES["mun_wide_shp.zip"][1:], 343, None)

    return catalog


def finish_catalog(catalog: list[dict]) -> None:
    """The catalogue and its checksums, then the checks on every published file."""
    jdump({"built": dt.date.today().isoformat(), "files": catalog}, DATA_OUT / "catalog.json")
    (DATA_OUT / "SHA256SUMS").write_text("".join(f"{e['sha256']}  {e['path']}\n" for e in catalog))
    for e in catalog:  # re-read: every published file matches its catalogue entry
        if sha256(DATA_OUT / e["path"]) != e["sha256"]:
            fail(f"checksum drift in {e['path']}")
    # ine_mun_id survives as text in every converted format
    for f in DATA_OUT.rglob("*_mun_wide.gpkg"):
        t = pyogrio.read_dataframe(f, layer="mun_wide", read_geometry=False)
        if not t.ine_mun_id.astype(str).str.fullmatch(r"\d{6}").all():
            fail(f"{f.name}: ine_mun_id lost its leading zero")
    for f in DATA_OUT.rglob("*_mun_wide.csv"):
        t = pd.read_csv(f, dtype=str)
        if not t.ine_mun_id.str.fullmatch(r"\d{6}").all() or len(t) != 343:
            fail(f"{f.name}: ine_mun_id or row count wrong")


if __name__ == "__main__":
    main()
