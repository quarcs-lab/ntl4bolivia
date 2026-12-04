"""NTL4Bolivia data build: the two reharmonized panels.

Called by build_data.py (which passes itself as B, for its helpers and paths). The reharmonized
packages (ntl-reharmonized-bolivia-adm3-{viirs,dmsp}-like/) are the single source of truth; nothing
here re-estimates anything. Before anything is written:

  - every file of each package's outputs/ is checked against its outputs/SHA256SUMS;
  - each panel's `*_panel` columns must equal the published panel they were built from;
  - the national totals aggregated here must equal the ones the package's step 5 recorded.

It writes:
  public/app-data/v1/{viirs_rh,dmsp_rh}/   web data (core, bands, aggregates, every variable)
  public/app-data/v1/rh.json               the reharmonization summary (seam tests, status tables)
  public/data/{slug}/                      downloads of each package (panel, Stata, maps, tests, code, docs)
  public/data/replication/                 the replication kit: both packages, every input, one command
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio

KIT_DIR = Path(__file__).resolve().parent / "replication_kit"
KIT_NAME = "ntl4bolivia_reharmonization_kit"
KIT_MAX_BYTES = 95_000_000  # the Pages workflow refuses files over 95 MB

RH = {
    "viirs_rh": dict(
        orig="viirs", series="viirs", slug="viirs-like-reharmonized", label="VIIRS-like, reharmonized", version="1.1.1",
        pkg="ntl-reharmonized-bolivia-adm3-viirs-like", prefix="ntl_reharmonized_bolivia343",
        seam=[2011, 2012], window=[2011, 2013], partial=[1992, 2012], units="nW/cm²/sr", grid_m=463.83,
        source="Cheng et al. (2026)", source_doi="10.5194/essd-18-3449-2026", data_doi="10.25442/hku.31321315.v2",
        eras=[{"id": 1, "from": 1992, "to": 2011, "en": "Reconstruction, linked to VIIRS", "es": "Reconstrucción enlazada a VIIRS", "badge": "linked"},
              {"id": 2, "from": 2012, "to": 2024, "en": "VIIRS, 2017 step removed", "es": "VIIRS, sin el salto de 2017", "badge": "viirs"}],
        title="Reharmonized VIIRS-like nighttime lights for Bolivia's 343 municipalities, 1992-2024",
    ),
    "dmsp_rh": dict(
        orig="dmsp", series="dmsp", slug="dmsp-like-reharmonized", label="DMSP-like, reharmonized", version="1.0.1",
        pkg="ntl-reharmonized-bolivia-adm3-dmsp-like", prefix="ntl_reharmonized_dmsplike_bolivia343",
        seam=[2013, 2014], window=[2013, 2014], partial=[], units="DN", grid_m=927.66,
        source="Chiovelli et al. (2026)", source_doi="10.1093/ej/ueaf134", data_doi="10.5281/zenodo.20558766",
        eras=[{"id": 1, "from": 1992, "to": 2013, "en": "DMSP, linked to the VIIRS-derived scale", "es": "DMSP enlazado a la escala derivada de VIIRS", "badge": "linked"},
              {"id": 2, "from": 2014, "to": 2024, "en": "VIIRS-derived, 2017 step removed", "es": "Derivado de VIIRS, sin el salto de 2017", "badge": "viirs-derived"}],
        title="Reharmonized DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992-2024",
    ),
}
# The site's headline measures and the reharmonized columns behind them: (value, lower, upper, link prefix)
CURATED = {
    "ntl_pw_mean": ("ntl_pw_rh", "ntl_pw_rh_lo", "ntl_pw_rh_hi", "link_pw"),
    "ntl_sum": ("ntl_sum_rh", "ntl_sum_rh_lo", "ntl_sum_rh_hi", "link"),
    "ntl_pc_census": ("ntl_pc_rh", "ntl_pc_rh_lo", "ntl_pc_rh_hi", "link"),
}
TEXT_COLS = {"geo_id", "ine_mun_id", "mun_name", "dept", "unit_type", "link_source", "link_pw_source"}
# bookkeeping columns: constant within a year or a unit, kept in the downloads but not mapped
NOT_MAPPED = {"era", "viirs_phase", "vnl_phase", "partial_year", "fifth_2011", "dept_code", "pop_2024"}
# What the reharmonization pipelines read from the published packages (their common.py), for the kit
ORIG_INPUTS = {
    "ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries": [
        "ntl_popw_bolivia343_annual_panel_full.csv", "ntl_popw_bolivia343_annual_boundaries.geojson",
        "bolivia343_census_benchmarks.csv", "bolivia343_census_assets.csv"],
    "ntl-popweighted-bolivia-adm3-dmsp-like/dmsp-like-via-bolivia343-boundaries": [
        "ntl_popw_bolivia343_dmsplike_annual_panel_full.csv", "ntl_popw_bolivia343_annual_boundaries.geojson",
        "bolivia343_census_benchmarks.csv", "bolivia343_census_assets.csv"],
}
DOCS = [  # (file in the package, name in the downloads, EN, ES)
    ("README.md", "README.md", "Overview: what passes and what does not (README)", "Resumen: qué pasa y qué no (README)"),
    ("METHODS.md", "METHODS.md", "Methods, step by step, written for a paper", "Métodos, paso a paso, escritos para un artículo"),
    ("PREREGISTRATION.md", "PREREGISTRATION.md", "Pre-registration: the tests and bars fixed in advance", "Prerregistro: las pruebas y umbrales fijados de antemano"),
    ("DECISIONS.md", "DECISIONS.md", "Decision log: every judgement call", "Registro de decisiones: cada elección"),
    ("REPLICATION.md", "REPLICATION.md", "Replication: environment, commands, run time", "Replicación: entorno, comandos, tiempo"),
    ("CHANGELOG.md", "CHANGELOG.md", "Changelog: what was done, in order", "Historial: qué se hizo, en orden"),
    ("inputs/README.md", "INPUTS.md", "Downloaded inputs: sources, sizes, checksums", "Insumos descargados: fuentes, tamaños, sumas"),
]


def web(B, panels, dicts, meta, sizes):
    """Web data and the summary; updates meta (written afterwards by build_data). Returns the panels."""
    print("6. Reharmonized panels")
    for cfg in RH.values():
        B.check_sums(B.ROOT / cfg["pkg"] / "outputs")
    rh = {k: read_panel(B, k, cfg, panels[cfg["orig"]]) for k, cfg in RH.items()}
    summary = {}
    for k, cfg in RH.items():
        df = rh[k]
        dct = pd.read_csv(B.ROOT / cfg["pkg"] / "outputs" / "panel" / f"{cfg['prefix']}_panel_variables.csv", dtype=str).fillna("")
        dept, nat = aggregate(df, ["dept_code"]), aggregate(df.assign(nation=0), ["nation"])
        check_national(B, k, cfg, nat)
        write_web(B, k, cfg, df, dct, dicts[cfg["orig"]], dept, nat, meta, sizes)
        summary[k] = rh_summary(B, k, cfg, df, nat, panels[cfg["orig"]])
    meta["version"].update({k: cfg["version"] for k, cfg in RH.items()})
    for m in meta["measures"]:  # the three headline measures exist in both reharmonized panels
        if m["id"] in CURATED:
            m["datasets"] = m["datasets"] + list(RH)
    meta["units_text"].update({k: meta["units_text"][cfg["orig"]] for k, cfg in RH.items()})
    sizes["rh.json"] = B.jdump(summary, B.APP / "rh.json")
    return rh


def files(B, rh, units, full, medium_path, catalog):
    """Downloads of both packages and the replication kit, added to the catalogue."""
    print("7. Reharmonized downloads and the replication kit")

    def add(path, ds, group, en, es, rows=None, cols=None):
        B.add(catalog, path, ds, group, en, es, rows, cols)
        return catalog[-1]

    entries: list[dict] = []
    for k, cfg in RH.items():
        downloads(B, k, cfg, rh[k], units, full, medium_path, add, entries)
    replication_kit(B, add, entries)
    print(f"  {len(entries)} files, {sum(e['bytes'] for e in entries) / 1e6:,.1f} MB")


# --------------------------------------------------------------------------------------------- #
def read_panel(B, k, cfg, orig: pd.DataFrame) -> pd.DataFrame:
    p = B.ROOT / cfg["pkg"] / "outputs" / "panel" / f"{cfg['prefix']}_panel.csv"
    df = pd.read_csv(p, dtype=B.KEYS, low_memory=False).sort_values(["ine_mun_id", "year"]).reset_index(drop=True)
    if len(df) != 343 * 33 or sorted(df.year.unique()) != B.YEARS:
        B.fail(f"{p.name}: not a balanced 343 x 33 panel")
    if df.ine_mun_id.tolist() != orig.ine_mun_id.tolist() or df.geo_id.tolist() != orig.geo_id.tolist():
        B.fail(f"{k}: units or their order differ from the published panel")
    # the panel must carry the published values it was built from, unchanged
    for col, src in (("ntl_sum_panel", "ntl_sum"), ("ntl_pw_panel", "ntl_pw_mean"), ("pop_census", "pop_census")):
        a, b = df[col].to_numpy(float), orig[src].to_numpy(float)
        ok = np.isclose(a, b, rtol=1e-7, atol=1e-9) | (np.isnan(a) & np.isnan(b))
        if not ok.all():
            B.fail(f"{k}: {col} differs from the published {src} in {int((~ok).sum())} rows")
    pc = df.ntl_sum_rh / df.pop_census
    if not (np.isclose(df.ntl_pc_rh, pc, rtol=1e-6) | (df.ntl_pc_rh.isna() & pc.isna())).all():
        B.fail(f"{k}: ntl_pc_rh is not ntl_sum_rh / pop_census")
    df["ntl_pc_rh_lo"] = df.ntl_sum_rh_lo / df.pop_census
    df["ntl_pc_rh_hi"] = df.ntl_sum_rh_hi / df.pop_census
    # bounds exist only where the link applies (era 1); elsewhere the bound is the value itself
    for v, lo, hi, _ in CURATED.values():
        df[lo] = df[lo].where(df[lo].notna(), df[v])
        df[hi] = df[hi].where(df[hi].notna(), df[v])
        bad = df[v].notna() & ((df[lo] > df[v] * (1 + 1e-9)) | (df[hi] < df[v] * (1 - 1e-9)))
        if bad.any():
            B.fail(f"{k}: {int(bad.sum())} rows where {v} lies outside [{lo}, {hi}]")
    df["pop_2024"] = orig.pop_2024.to_numpy()
    df["dept_code"] = orig.dept_code.to_numpy()
    print(f"  {k}: {len(df)} rows; published columns reproduced; "
          f"{int(df.ntl_sum_rh.isna().sum())} unit-years without total light, {int(df.ntl_pw_rh.isna().sum())} without the PW mean")
    return df


def aggregate(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Departments and Bolivia. As in the packages' own national totals (step 5), a unit-year without a
    value (the source is dark there) counts as zero light; its people still count in the denominators."""
    s, slo, shi = (df[c].fillna(0) for c in ("ntl_sum_rh", "ntl_sum_rh_lo", "ntl_sum_rh_hi"))
    p, plo, phi = (df[c].fillna(0) * df.pop_2024 for c in ("ntl_pw_rh", "ntl_pw_rh_lo", "ntl_pw_rh_hi"))
    g = df.assign(_s=s, _slo=slo, _shi=shi, _p=p, _plo=plo, _phi=phi,
                  _ms=df.ntl_sum_rh.isna(), _mp=df.ntl_pw_rh.isna()).groupby(by + ["year"])
    out = pd.DataFrame({"ntl_sum": g._s.sum(), "ntl_sum_lo": g._slo.sum(), "ntl_sum_hi": g._shi.sum(),
                        "pop_2024": g.pop_2024.sum(), "pop_census": g.pop_census.sum(),
                        "miss_sum": g._ms.sum(), "miss_pw": g._mp.sum(), "units": g.geo_id.nunique()})
    for suf, col in (("", "_p"), ("_lo", "_plo"), ("_hi", "_phi")):
        out[f"ntl_pw_mean{suf}"] = g[col].sum() / out.pop_2024
        out[f"ntl_pc_census{suf}"] = out[f"ntl_sum{suf}"] / out.pop_census
    return out.reset_index()


def check_national(B, k, cfg, nat):
    rec = json.loads((B.ROOT / cfg["pkg"] / "outputs" / "validation" / "s5_products.json").read_text())["results"]["national"]["rh"]
    n = nat.set_index("year")
    worst = max(abs(n.at[int(y), "ntl_sum"] / v - 1) for y, v in rec.items())
    if worst > 1e-9:
        B.fail(f"{k}: national total light differs from the package's step 5 (max relative gap {worst:.2e})")
    print(f"  ok {k}: national total light equals the package's step 5 in all 33 years (max gap {worst:.1e})")


def bands_missing_low(a: np.ndarray) -> list[dict]:
    """Percentiles of the 343 units per year, with a missing value counted as the dimmest (the source is
    dark there): a percentile that falls among the missing units is null, never computed from the rest."""
    out = []
    for j, y in enumerate(range(1992, 2025)):
        col = a[:, j]
        miss = np.isnan(col)
        vals = np.sort(col[~miss])
        rec = {"year": y}
        for q in (10, 25, 50, 75, 90):
            pos = q / 100 * (len(col) - 1) - miss.sum()  # position among the units with a value
            rec[f"p{q}"] = None if pos < 0 else float(np.interp(pos, np.arange(len(vals)), vals))
        out.append({kk: (vv if kk == "year" else (None if vv is None else float(f"{vv:.4g}"))) for kk, vv in rec.items()})
    return out


def write_web(B, k, cfg, df, dct, odct, dept, nat, meta, sizes):
    out = B.APP / k
    shutil.rmtree(out, ignore_errors=True)
    cube = lambda col: [[B.sig(v) for v in row] for row in df[col].to_numpy(dtype=float).reshape(343, 33)]
    core = {"years": B.YEARS, "vars": list(CURATED), "data": {}, "lo": {}, "hi": {}, "link": {}}
    bands = {}
    for mid, (v, lo, hi, _) in CURATED.items():
        core["data"][mid], core["lo"][mid], core["hi"][mid] = cube(v), cube(lo), cube(hi)
        bands[mid] = bands_missing_low(df[v].to_numpy(dtype=float).reshape(343, 33))
    first = df.groupby("ine_mun_id", sort=False).first()
    for key, pre in (("sum", "link"), ("pw", "link_pw")):
        if (df.groupby("ine_mun_id")[f"{pre}_ln"].nunique(dropna=False) > 1).any():
            B.fail(f"{k}: {pre}_ln is not constant within a unit")
        core["link"][key] = [[B.sig(r[f"{pre}_ln"]), B.sig(r[f"{pre}_sd"]), B.sig(r[f"{pre}_weight"]), 1 if r[f"{pre}_source"] == "prior" else 0]
                             for _, r in first.iterrows()]
    sizes[f"{k}/core.json"] = B.jdump(core, out / "core.json")
    sizes[f"{k}/bands.json"] = B.jdump(bands, out / "bands.json")

    d = dct.set_index("variable")
    numeric = [c for c in d.index if c in df and c not in TEXT_COLS | NOT_MAPPED and c != "year" and pd.api.types.is_numeric_dtype(df[c])]
    for c in numeric:
        sizes.setdefault(f"{k}/var/*", 0)
        sizes[f"{k}/var/*"] += B.jdump({"var": c, "data": cube(c)}, out / "var" / f"{c}.json")

    agg = {"vars": list(CURATED), "dept": {}, "nat": {}, "lo": {"dept": {}, "nat": {}}, "hi": {"dept": {}, "nat": {}},
           "miss": {"dept": {}, "nat": {}}}
    for code, g in dept.groupby("dept_code"):
        g = g.set_index("year").loc[B.YEARS]
        agg["dept"][str(int(code))] = {m: [B.sig(x) for x in g[m]] for m in CURATED}
        for b in ("lo", "hi"):
            agg[b]["dept"][str(int(code))] = {m: [B.sig(x) for x in g[f"{m}_{b}"]] for m in CURATED}
        agg["miss"]["dept"][str(int(code))] = {"sum": [int(x) for x in g.miss_sum], "pw": [int(x) for x in g.miss_pw]}
    n = nat.set_index("year").loc[B.YEARS]
    agg["nat"] = {m: [B.sig(x) for x in n[m]] for m in CURATED}
    for b in ("lo", "hi"):
        agg[b]["nat"] = {m: [B.sig(x) for x in n[f"{m}_{b}"]] for m in CURATED}
    agg["miss"]["nat"] = {"sum": [int(x) for x in n.miss_sum], "pw": [int(x) for x in n.miss_pw]}
    sizes[f"{k}/agg.json"] = B.jdump(agg, out / "agg.json")

    od = odct.set_index("variable")

    def domain(col):
        v = df[col].to_numpy(dtype=float)
        v = v[np.isfinite(v)]
        pos = v[v > 0]
        return {"min": B.sig(v.min()) if v.size else None, "max": B.sig(v.max()) if v.size else None,
                "p005": B.sig(np.quantile(pos, 0.005)) if pos.size else None,
                "p995": B.sig(np.quantile(pos, 0.995)) if pos.size else None,
                "eps_auto": B.sig(0.1 * float(np.median(pos))) if pos.size else None}

    def row(c, eps=None):
        return {"label": d.at[c, "label"], "units": d.at[c, "units"], "formula": d.at[c, "formula"],
                "notes": d.at[c, "notes"][:600], "eps": eps, **domain(c)}

    vars_ = {}
    for mid, (v, *_rest) in CURATED.items():
        # the published panel's log offset ε for the same measure: the reharmonized values are on the
        # scale of its later era, so classes and change read alike in both editions
        e = od.at[f"ln_{mid}", "epsilon"] if f"ln_{mid}" in od.index and "epsilon" in od.columns else ""
        vars_[mid] = row(v, B.sig(float(e)) if e else None)
    for c in numeric:
        vars_[c] = row(c)
    meta["datasets"][k] = {
        "slug": cfg["slug"], "label": cfg["label"], "units": cfg["units"], "grid_m": cfg["grid_m"], "eras": cfg["eras"],
        "seam": cfg["seam"], "step": None, "partial": cfg["partial"], "source": cfg["source"], "source_doi": cfg["source_doi"],
        "data_doi": cfg["data_doi"], "curated": list(CURATED), "vars": vars_, "shortlist": 0, "rh": True, "series": cfg["series"],
        "version": cfg["version"],
    }


def status_rows(readme: str) -> list[list[str]]:
    """The README's 'Status: what passes and what does not' table, row by row (never re-worded here)."""
    sec = readme.split("## Status", 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] and not set(cells[0]) <= set("-: ") and cells[1] != "result":
            rows.append(cells)
    if len(rows) < 6:
        raise SystemExit(f"BUILD FAILED: README status table: parsed {len(rows)} rows")
    return rows


def test_group(k: str, t: str) -> str:
    """Which series a pre-registered test is about. In the VIIRS-like package A-* and B-1/B-2 test the
    two pre-registered alternatives that were not published (METHODS §6, §8.1), SB-* tests the method
    on a synthetic back-cast, and every other test is about the published series (B′)."""
    if k == "viirs_rh" and (t.startswith("A-") or t in ("B-1", "B-2")):
        return "alternative"
    if t.startswith("SB-"):
        return "method"
    return "published"


def rh_summary(B, k, cfg, df, nat, orig) -> dict:
    root = B.ROOT / cfg["pkg"]
    v6 = json.loads((root / "outputs" / "validation" / "s6_validate.json").read_text())["results"]
    S6 = lambda x: B.sig(x, 6)  # the page rounds these to 2 decimals: keep enough digits to round once
    fifths = lambda f: [{"q": int(q), "change": S6(x.get("change")), "lo": S6(x.get("lo")), "hi": S6(x.get("hi")),
                         "passed": x.get("passed"), "n": x.get("n")} for q, x in sorted(f.items(), key=lambda t: int(t[0]))]
    nat3 = lambda x: {"value": S6(x["value"]), "lo": S6(x["lo"]), "hi": S6(x["hi"]), "passed": x["passed"]}
    if k == "viirs_rh":
        pw = v6["pw"]["seam"]
        seam = {"sum": {"raw": fifths(v6["seam"]["raw"]["fifths"]), "rh": fifths(v6["seam"]["B'"]["fifths"]),
                        "gradient": [S6(v6["seam"]["raw"]["gradient"]["value"]), S6(v6["seam"]["B'"]["gradient"]["value"])],
                        "national": [nat3(v6["seam"]["raw"]["national"]), nat3(v6["seam"]["B'"]["national"])]},
                "pw": {"raw": fifths(pw["raw"]["fifths"]), "rh": fifths(pw["B'"]["fifths"]),
                       "gradient": [S6(pw["raw"]["gradient"]["value"]), S6(pw["B'"]["gradient"]["value"])]}}
    else:
        S, P = v6["seam"]["S"], v6["seam"]["PW"]
        seam = {"sum": {"raw": fifths(S["raw"]["fifths"]), "rh": fifths(S["rh"]["fifths"]),
                        "gradient": [S6(S["raw"]["gradient"]["value"]), S6(S["rh"]["gradient"]["value"])],
                        "national": [nat3(S["raw"]["national"]), nat3(S["rh"]["national"])]},
                "pw": {"raw": fifths(P["raw"]["fifths"]), "rh": fifths(P["rh"]["fifths"]),
                       "gradient": [S6(P["raw"]["gradient"]["value"]), S6(P["rh"]["gradient"]["value"])]}}
    onat = orig.groupby("year").ntl_sum.sum().loc[B.YEARS]
    n = nat.set_index("year").loc[B.YEARS]
    first = df.drop_duplicates("geo_id")
    return {
        "version": cfg["version"], "slug": cfg["slug"], "seam": cfg["seam"], "window": cfg["window"], "seam_tests": seam,
        "status": status_rows((root / "README.md").read_text(encoding="utf-8")),
        "tests": v6["tests"],
        "test_group": {t: test_group(k, t) for t in v6["tests"]},
        "national": {"published": [B.sig(x, 6) for x in onat], "rh": [B.sig(x, 6) for x in n.ntl_sum],
                     "lo": [B.sig(x, 6) for x in n.ntl_sum_lo], "hi": [B.sig(x, 6) for x in n.ntl_sum_hi]},
        "missing": {"sum": int(df.ntl_sum_rh.isna().sum()), "pw": int(df.ntl_pw_rh.isna().sum())},
        "links": {"sum": first.link_source.value_counts().to_dict(), "pw": first.link_pw_source.value_counts().to_dict()},
    }


# --------------------------------------------------------------------------------------------- #
def downloads(B, k, cfg, df, units, full, medium_path, add, entries):
    root = B.ROOT / cfg["pkg"]
    out = B.DATA_OUT / cfg["slug"]
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    slug, p = cfg["slug"], cfg["prefix"]

    def put(src: Path, rel: str, group: str, en: str, es: str, table=False):
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        rows = cols = None
        if table:
            t = pd.read_csv(dst, dtype=str, low_memory=False)
            rows, cols = len(t), t.shape[1]
        entries.append(add(dst, slug, group, en, es, rows, cols))

    # the panel, its dictionary and a Stata copy with variable labels
    put(root / "outputs/panel" / f"{p}_panel.csv", f"{p}_panel.csv", "panel", "Reharmonized panel (CSV)", "Panel rearmonizado (CSV)", True)
    put(root / "outputs/panel" / f"{p}_panel_variables.csv", f"{p}_panel_variables.csv", "panel", "Variable dictionary (CSV)", "Diccionario de variables (CSV)", True)
    dct = pd.read_csv(root / "outputs/panel" / f"{p}_panel_variables.csv", dtype=str).fillna("").set_index("variable")
    raw = pd.read_csv(root / "outputs/panel" / f"{p}_panel.csv", dtype=B.KEYS, low_memory=False)
    dta = out / f"{p}_panel.dta"
    labels = {c: (dct.at[c, "label"] if c in dct.index else "")[:80] for c in raw.columns}
    raw.to_stata(dta, write_index=False, version=118, variable_labels=labels,
                 data_label=f"{cfg['label']} night lights, Bolivia 343 units, 1992-2024, v{cfg['version']}"[:80])
    back = pd.read_stata(dta)
    if len(back) != len(raw) or not back.ine_mun_id.astype(str).str.fullmatch(r"\d{6}").all():
        B.fail(f"{dta.name}: Stata copy lost rows or the text ine_mun_id")
    entries.append(add(dta, slug, "panel", "Reharmonized panel (Stata, with variable labels)", "Panel rearmonizado (Stata, con etiquetas)", len(raw), raw.shape[1]))

    # tests, links and figures
    for f in sorted((root / "outputs/validation").iterdir()):
        if f.suffix == ".json":
            put(f, f"validation/{f.name}", "validation", f"Step results and provenance: {f.stem}", f"Resultados y procedencia del paso: {f.stem}")
        elif f.suffix == ".csv":
            what = ("Every unit's links: raw and shrunk factors, variance, weight, prior" if f.name == "links.csv"
                    else "Pre-registered alternative products A and B, for the record")
            what_es = ("Los enlaces de cada unidad: factores brutos y contraídos, varianza, peso, a priori" if f.name == "links.csv"
                       else "Productos alternativos prerregistrados A y B, para el registro")
            put(f, f"validation/{f.name}", "validation", what, what_es, True)
    for f in sorted((root / "outputs/figures").glob("*.png")):
        put(f, f"figures/{f.name}", "figures", f"Figure: {f.stem.split('_', 1)[1].replace('_', ' ')}", f"Figura: {f.stem.split('_', 1)[1].replace('_', ' ')}")
    put(root / "outputs/SHA256SUMS", "outputs_SHA256SUMS.txt", "validation", "Checksums of every output of the package (outputs/SHA256SUMS)",
        "Sumas de verificación de todas las salidas del paquete (outputs/SHA256SUMS)")
    for f in sorted((root / "outputs/rasters").glob("*.tif")) if (root / "outputs/rasters").exists() else []:
        put(f, f"rasters/{f.name}", "rasters", f"Corrected VIIRS image V*, {f.stem[-4:]} (GeoTIFF)", f"Imagen VIIRS corregida V*, {f.stem[-4:]} (GeoTIFF)")

    # documentation and code, exactly as in the package
    for src, name, en, es in DOCS:
        if (root / src).exists():
            put(root / src, f"docs/{name}", "docs", en, es)
    for f in sorted((root / "harmonize").rglob("*.py")):
        rel = f.relative_to(root)
        put(f, f"code/{rel}", "code", f"Python: {rel}", f"Python: {rel}")
    for f, en, es in (("run_all.sh", "run_all.sh: rebuilds everything from the inputs", "run_all.sh: reconstruye todo desde los insumos"),
                      ("pyproject.toml", "pyproject.toml: the Python dependencies", "pyproject.toml: las dependencias de Python"),
                      ("uv.lock", "uv.lock: the locked environment", "uv.lock: el entorno fijado"),
                      (".python-version", "python-version.txt: the Python version (.python-version)", "python-version.txt: la versión de Python (.python-version)")):
        put(root / f, f"code/{f.lstrip('.') + ('.txt' if f.startswith('.') else '')}", "code", en, es)

    # wide, ready to map: the three headline measures x 33 years
    wvars = ["ntl_pw_rh", "ntl_pw_rh_lo", "ntl_pw_rh_hi", "ntl_sum_rh", "ntl_sum_rh_lo", "ntl_sum_rh_hi", "ntl_pc_rh"]
    ids = units[B.ID_COLS].copy()
    w = B.wide(df[["ine_mun_id", "year"] + wvars], wvars, ["ine_mun_id"])
    w = ids.merge(w, on="ine_mun_id", validate="1:1")
    f = out / f"{p}_mun_wide.csv"
    w.to_csv(f, index=False)
    entries.append(add(f, slug, "maps", "Wide table: the three measures and their 95 % bounds × years (CSV)",
                       "Tabla ancha: las tres medidas y sus cotas del 95 % × años (CSV)", len(w), w.shape[1]))
    mun_full = gpd.GeoDataFrame(w.merge(full[["ine_mun_id", "geometry"]], on="ine_mun_id", validate="1:1"), geometry="geometry", crs=full.crs)
    f = out / f"{p}_mun_wide.gpkg"
    mun_full.to_file(f, layer="mun_wide", driver="GPKG")
    entries.append(add(f, slug, "maps", "Wide, ready to map: municipalities (GeoPackage)", "Ancha, lista para mapear: municipios (GeoPackage)", 343, mun_full.shape[1] - 1))
    medium = gpd.read_file(medium_path)
    medium["ine_mun_id"] = medium.ine_mun_id.astype(str)
    mun_med = gpd.GeoDataFrame(w.merge(medium[["ine_mun_id", "geometry"]], on="ine_mun_id", validate="1:1"), geometry="geometry", crs=medium.crs)
    f = out / f"{p}_mun_wide.geojson"
    pyogrio.write_dataframe(mun_med, f, driver="GeoJSON", layer_options={"COORDINATE_PRECISION": 5, "RFC7946": "YES"})
    entries.append(add(f, slug, "maps", "Wide, ready to map: municipalities (GeoJSON)", "Ancha, lista para mapear: municipios (GeoJSON)", 343, mun_med.shape[1] - 1))
    f = out / f"{p}_mun_wide_shp.zip"
    tmp = B.CACHE / "shp" / k
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    with zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED) as z:
        for v in ("ntl_pw_rh", "ntl_sum_rh", "ntl_pc_rh"):
            s = mun_med[["geo_id", "ine_mun_id", "mun_name", "dept"] + [f"{v}_{y}" for y in B.YEARS] + ["geometry"]].copy()
            s.columns = ["geo_id", "ine_id", "name", "dept"] + [f"y{y}" for y in B.YEARS] + ["geometry"]
            base = tmp / f"{p}_{v}"
            pyogrio.write_dataframe(s, base.with_suffix(".shp"), driver="ESRI Shapefile", layer_options={"ENCODING": "UTF-8"})
            for part in sorted(tmp.glob(f"{p}_{v}.*")):
                z.write(part, part.name)
        z.writestr("README.txt", (
            f"NTL4Bolivia - {cfg['label']} panel v{cfg['version']}, one Shapefile per measure.\n"
            "Fields: geo_id, ine_id (INE 2024 code, TEXT with its leading zero), name, dept, y1992 ... y2024.\n"
            "Empty = no value (the source is dark there). The 95 % bounds are in the CSV and GeoPackage.\n"
            "Geometry simplified for mapping; full resolution in the GeoPackage. UTF-8. CC BY 4.0.\n"))
    entries.append(add(f, slug, "maps", "Wide, ready to map: one Shapefile per measure (ZIP)", "Ancha, lista para mapear: un Shapefile por medida (ZIP)", 343, None))


def git_files(B, path: str) -> list[str]:
    r = subprocess.run(["git", "ls-files", "-z", path], cwd=B.ROOT, capture_output=True, check=True)
    return [x for x in r.stdout.decode().split("\0") if x]


def replication_kit(B, add, entries):
    """One zip that rebuilds both reharmonized panels from the original data: the two packages as
    committed, the 66 annual rasters, the files they read from the published panels (with those
    folders' SHA256SUMS, which step 1 checks), and a script that runs both and compares the results
    with the published outputs. Paths inside the zip mirror the repository, so run_all.sh works as is."""
    out = B.DATA_OUT / "replication"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    files: list[tuple[Path, str]] = []
    for pkg in (RH["viirs_rh"]["pkg"], RH["dmsp_rh"]["pkg"]):
        for rel in git_files(B, pkg):
            # the corrected rasters V* are rebuilt by the run and checked against outputs/SHA256SUMS:
            # leaving them out keeps the kit under the 95 MB file limit
            if "/outputs/rasters/" in rel:
                continue
            files.append((B.ROOT / rel, rel))
    for rel in git_files(B, "rasters"):
        files.append((B.ROOT / rel, rel))
    for folder, names in ORIG_INPUTS.items():
        for name in ["SHA256SUMS"] + names:
            files.append((B.ROOT / folder / name, f"{folder}/{name}"))
    missing = [rel for src, rel in files if not src.exists()]
    if missing:
        B.fail(f"replication kit: {len(missing)} files are missing, e.g. {missing[:3]}")
    for must in ("rasters/SHA256SUMS", "ntl-reharmonized-bolivia-adm3-viirs-like/inputs/worldpop/bol_pop_2024_CN_100m_R2025A_v1.tif",
                 "ntl-reharmonized-bolivia-adm3-viirs-like/run_all.sh", "ntl-reharmonized-bolivia-adm3-dmsp-like/run_all.sh"):
        if must not in {rel for _, rel in files}:
            B.fail(f"replication kit: {must} is not in it")
    if any(re.search(r"(^|/)(work|\.venv|__pycache__)/|build_.*\.log$|\.DS_Store$", rel) for _, rel in files):
        B.fail("replication kit: an intermediate or private file slipped in")
    for f in ("README.md", "replicate.sh", "compare_outputs.py"):
        files.append((KIT_DIR / f, f))

    zpath = out / f"{KIT_NAME}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for src, rel in sorted(files, key=lambda t: t[1]):
            info = zipfile.ZipInfo(f"{KIT_NAME}/{rel}", date_time=(2026, 12, 3, 0, 0, 0))  # fixed: the zip's bytes repeat
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if rel.endswith(".sh") else 0o644) << 16
            z.writestr(info, src.read_bytes())
    size = zpath.stat().st_size
    if size > KIT_MAX_BYTES:
        B.fail(f"replication kit is {size / 1e6:.1f} MB, over the {KIT_MAX_BYTES / 1e6:.0f} MB limit")
    shutil.copyfile(KIT_DIR / "README.md", out / "README.md")
    entries.append(add(out / "README.md", "replication", "replication", "Read me first: what the kit holds and how to run it",
                       "Léame primero: qué contiene el kit y cómo ejecutarlo"))
    entries.append(add(zpath, "replication", "replication", f"Replication kit: both packages, every input, one command ({len(files)} files)",
                       f"Kit de replicación: ambos paquetes, todos los insumos, un comando ({len(files)} archivos)"))
    print(f"  replication kit: {len(files)} files, {size / 1e6:.1f} MB")
