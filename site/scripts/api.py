"""The static JSON API of the website (public/api/v1/), written by build_data.py step 6 from the same panels and
files the rest of the site uses. English only. Every endpoint is a plain GET of a static file; GitHub Pages serves
them with Access-Control-Allow-Origin: *.

    index.json                              what is here, licence, citation, endpoints
    openapi.json                            OpenAPI 3.1 description of the paths below
    datasets.json                           the eight datasets, one line each
    datasets/<id>.json                      one dataset: measure, eras, variables, recommended uses, limitations,
                                            evaluation results, files and documents
    datasets/<id>/years/<year>.json         one cross-section: the 343 units in one year (value, interval, rank)
    datasets/<id>/departments.json          department and national aggregates by year
    units.json                              the 343 units
    units/<geo_id>.json                     one unit: its values in the eight datasets, the series auxiliaries,
                                            census and atlas benchmarks, flags and caveats
    findings.json                           the main findings (FINDINGS.md), every number with its source
    evaluation.json                         the frozen criteria, the recommendation and every dataset's results
"""
import json
import math
import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

# the site's absolute URL: SITE_URL is the origin and SITE_BASE the path, as in astro.config.mjs and geolibre.mjs
_BASE = os.environ.get("SITE_BASE", "/ntl4bolivia/").strip("/")
SITE_URL = os.environ.get("SITE_URL", "https://quarcs-lab.github.io").rstrip("/") + "/" + (_BASE + "/" if _BASE else "")
REPO_URL = "https://github.com/quarcs-lab/ntl4bolivia"
DOC_SLUG = {"README.md": "readme", "DATA_GUIDE.md": "data-guide", "METHODS.md": "methods", "QUALITY.md": "quality",
            "REPLICATION.md": "replication", "LICENSE.md": "license", "PRIMER.md": "primer", "EXERCISES.md": "exercises",
            "AUDIT.md": "audit", "CLAIMS.md": "claims", "DECISIONS.md": "decisions", "CHANGELOG.md": "changelog"}
PROJECT_DOC = {"datasets/_shared/README.md": "docs/shared/readme/", "evaluation/CRITERIA.md": "docs/evaluation/criteria/",
               "evaluation/RECOMMENDATION.md": "docs/evaluation/recommendation/",
               "evaluation/scorecard.md": "docs/evaluation/scorecard/", "FINDINGS.md": "findings/"}
PURPOSE = {"L": "levels (a cross-section in one year)", "W": "growth within an era", "S": "growth across the seam"}
CAVEATS = {
    "seam": "Do not compute change across the seam ({a} to {b}) with an original dataset: it mixes growth with a change of "
            "satellite. Use growth within an era, or a reharmonized dataset with its 95 % interval (the common "
            "evaluation does not validate that use in version 1.0).",
    "partial": "1992 and 2012 cover April-December only (partial_year = 1): use 1993 and 2013 as endpoints.",
    "step2017": "The VIIRS input changed in January 2017 and dim units step up; the original datasets do not correct it.",
    "zeros": "Zeros are real (no detected light), not missing; a log drops them, so say how many units a growth rate uses.",
    "interval": "Era-1 values come with a 95 % interval (_lo, _hi) that carries the link's uncertainty; for an aggregate, "
                "add link_common_sd in full.",
    "pw": "The population weight is WorldPop 2024 in every year: the measure moves with light only, never with migration.",
}


def url(path: str) -> str:
    return SITE_URL + path.lstrip("/")


def num(x, n=6):
    """A JSON number with n significant digits, or None for NaN."""
    if x is None:
        return None
    x = float(x)
    if not math.isfinite(x):
        return None
    if x == 0:
        return 0
    return float(f"{x:.{n}g}")


def jwrite(obj, path: Path) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    b = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    path.write_bytes(b)
    return len(b)


def source_url(path: str) -> str:
    """A repository path (with an optional #anchor) as a URL of the website, or of GitHub when the site has no page for it."""
    p, _, anchor = path.partition("#")
    a = f"#{anchor}" if anchor else ""
    if p in PROJECT_DOC:
        return url(PROJECT_DOC[p]) + a
    m = re.fullmatch(r"datasets/([a-z-]+)/([A-Z_]+\.md)", p)
    if m and m.group(2) in DOC_SLUG:
        return url(f"docs/{m.group(1)}/{DOC_SLUG[m.group(2)]}/") + a
    m = re.fullmatch(r"evaluation/(results/.+\.json|scorecard\.csv|criteria\.yaml)", p)
    if m:
        return url(f"data/{p}")
    return f"{REPO_URL}/blob/main/{p}{a}"


def dataset_docs(i: str) -> dict:
    return {slug: {"html": url(f"docs/{i}/{slug}/"), "markdown": url(f"docs/{i}/{slug}/index.md")} for slug in DOC_SLUG.values()}


def criteria_table(text: str) -> list[dict]:
    """CRITERIA.md §3: id, name, definition and purposes of the ten criteria."""
    out = []
    for line in text.splitlines():
        m = re.match(r"^\| (C\d+) \| \*\*(.+?)\*\*(.*?) \| (.+) \| ([LWS, ]+) \|$", line)
        if m:
            out.append({"id": m.group(1), "name": (m.group(2) + m.group(3)).strip(), "definition": m.group(4).strip(),
                        "purposes": [PURPOSE[p.strip()] for p in m.group(5).split(",")]})
    if len(out) != 10:
        raise SystemExit(f"api: parsed {len(out)} criteria from CRITERIA.md, expected 10")
    return out


def build_api(out: Path, ctx: dict) -> dict:
    """ctx: REG, DS, SERIES, YEARS, VERSION, units, panels, aux, W, G, meta, census, assets, atlas, ATLAS_PROFILE, EVAL, ROOT."""
    DS, SERIES, YEARS, VERSION = ctx["DS"], ctx["SERIES"], ctx["YEARS"], ctx["VERSION"]
    units, panels, aux, W, G, meta = ctx["units"], ctx["panels"], ctx["aux"], ctx["W"], ctx["G"], ctx["meta"]
    EVAL, ROOT = ctx["EVAL"], ctx["ROOT"]
    N, T = len(units), len(YEARS)
    sizes: dict[str, int] = {}
    rec = json.loads((EVAL / "results" / "recommendation.json").read_text())
    ev = {i: json.loads((EVAL / "results" / f"{i}.json").read_text()) for i in DS}
    dept_name = dict(zip(units.dept_code.astype(int).astype(str), units.dept))

    def cube(df, col):
        return df[col].to_numpy(float).reshape(N, T)

    def recommended(i):
        return [{"purpose": PURPOSE[k.split(":")[0]], "among": "all eight" if k.endswith(":overall") else f"the four {k.split(':')[1]} datasets"}
                for k, r in rec.items() if r.get("choice") == i]

    def era_list(s):
        ser = SERIES[s]
        return [{"era": k + 1, "from": e[0], "to": e[1], "source": n} for k, (e, n) in enumerate(zip((ser.era1, ser.era2), ser.era_names))]

    def caveats_of(d):
        s = d.series
        c = [CAVEATS["seam"].format(a=s.seam[0], b=s.seam[1]), CAVEATS["step2017"], CAVEATS["zeros"]]
        if s.partial_years:
            c.insert(1, CAVEATS["partial"])
        if d.kind == "reharmonized":
            c.append(CAVEATS["interval"])
        if d.weight == "pw":
            c.append(CAVEATS["pw"])
        return c

    cite_all = {i: meta["datasets"][i]["cite"] for i in DS}

    # ---------------------------------------------------------------------------------------- datasets
    lines = []
    for i, d in DS.items():
        md, s = meta["datasets"][i], d.series
        df = panels[i]
        m = d.measure
        a = cube(df, m)
        lo = cube(df, f"{m}_lo") if d.kind == "reharmonized" else None
        hi = cube(df, f"{m}_hi") if d.kind == "reharmonized" else None
        files = {f: url(f"data/{i}/{f}") for f in ("data/panel.csv", "data/panel.dta", "data/variables.csv", "data/codebook.pdf",
                                                    "CITATION.cff", "references.bib", "SHA256SUMS")}
        files.update({"wide_csv": url(f"data/{i}/maps/{d.stem}_wide.csv"), "wide_gpkg": url(f"data/{i}/maps/{d.stem}_wide.gpkg"),
                      "wide_geojson": url(f"data/{i}/maps/{d.stem}_wide.geojson"),
                      "notebook_validation": url(f"data/{i}/notebooks/validation.html"),
                      "notebook_anomalies": url(f"data/{i}/notebooks/anomalies.html")})
        if d.kind == "reharmonized":
            files["links_csv"] = url(f"data/{i}/data/links.csv")
        variables = [{"name": k, "label": v["label"], "units": v["units"], "definition": v["definition"]} for k, v in md["vars"].items()]
        vdict = pd.read_csv(d.folder / "data" / "variables.csv")
        vdict = vdict[vdict.file == "data/panel.csv"]
        line = {"id": i, "title": d.title, "series": s.key, "kind": d.kind, "weight": d.weight, "measure": m, "unit": s.unit,
                "version": VERSION, "recommended_for": recommended(i), "url": url(f"data/{i}/"), "api": url(f"api/v1/datasets/{i}.json"),
                "panel_csv": files["data/panel.csv"]}
        lines.append(line)
        doc = {
            **line,
            "description": f"{d.title}: one value per unit and year for Bolivia's 343 municipalities and indigenous territories, "
                           f"1992-2024. Source series: {s.label}, {s.source} (doi:{s.doi}).",
            "source": {"series": s.label, "authors": s.source, "doi": s.doi, "pixel": s.pixel, "unit": s.unit},
            "eras": era_list(s.key), "seam": list(s.seam), "partial_years": list(s.partial_years), "step_2017": True,
            "keys": {"unit": "geo_id", "time": "year", "also": ["ine_mun_id", "mun_name", "dept"]},
            "rows": int(len(df)), "units": N, "years": [YEARS[0], YEARS[-1]],
            "columns": [{"name": r.variable, "label": r.label, "units": None if pd.isna(r.units) else r.units}
                        for r in vdict.itertuples()] if "variable" in vdict else [],
            "variables": variables,
            "evaluation": {"fitness": md["fitness"], "results": ev[i], "scorecard": url("docs/evaluation/scorecard/")},
            "limitations": [{"code": x["code"], "title": x["title"], "url": url(f"docs/{i}/quality/#{x['code']}")} for x in md["limits"]],
            "caveats": caveats_of(d),
            "files": files, "documents": dataset_docs(i),
            "endpoints": {"year": url(f"api/v1/datasets/{i}/years/{{year}}.json"), "departments": url(f"api/v1/datasets/{i}/departments.json")},
            "cite": md["cite"], "license": "CC BY 4.0",
        }
        sizes["datasets/<id>.json"] = sizes.get("datasets/<id>.json", 0) + jwrite(doc, out / "datasets" / f"{i}.json")

        # cross-sections
        ranks = np.full((N, T), np.nan)
        for j in range(T):
            v = a[:, j]
            ok = np.isfinite(v)
            order = sorted(np.flatnonzero(ok), key=lambda k: (-v[k], units.geo_id.iloc[k]))
            for r, k in enumerate(order):
                ranks[k, j] = r + 1
        era_of = df.era.to_numpy().reshape(N, T)[0]
        partial = df.partial_year.to_numpy().reshape(N, T)[0] if "partial_year" in df else np.zeros(T)
        dark = cube(df, "flag_rh_dark") if d.kind == "reharmonized" else None
        for j, y in enumerate(YEARS):
            rows = []
            for k, u in enumerate(units.itertuples()):
                r = {"geo_id": u.geo_id, "ine_mun_id": u.ine_mun_id, "name": u.mun_name, "dept": u.dept, "fifth": int(u.fifth),
                     "value": num(a[k, j])}
                if lo is not None:
                    r["lo"], r["hi"] = num(lo[k, j]), num(hi[k, j])
                    r["dark"] = int(dark[k, j])
                r["rank"] = None if not np.isfinite(ranks[k, j]) else int(ranks[k, j])
                rows.append(r)
            sizes["datasets/<id>/years/*"] = sizes.get("datasets/<id>/years/*", 0) + jwrite({
                "dataset": i, "measure": m, "unit": s.unit, "year": y, "era": int(era_of[j]), "partial_year": int(partial[j]),
                "note": "rank 1 = largest value; ties broken by geo_id" + ("; lo and hi: 95 % interval (era 1), dark: 1 if the unit is dark" if lo is not None else ""),
                "rows": rows}, out / "datasets" / i / "years" / f"{y}.json")

        # aggregates
        w = W[(s.key, d.weight)]
        def wm(v, rows):
            vv, ww = v[rows], w[rows]
            ok = np.isfinite(vv) & np.isfinite(ww)
            nn, dd = np.where(ok, vv * ww, 0).sum(0), np.where(ok, ww, 0).sum(0)
            return [num(x / y) if y > 0 else None for x, y in zip(nn, dd)]
        agg = {"dataset": i, "measure": m, "unit": s.unit, "years": YEARS,
               "weight": "land pixels (n_px of the original plain-mean dataset)" if d.weight == "mean" else "WorldPop 2024 population (pop_wp_2024)",
               "rule": "sum(value x weight) / sum(weight) over the units with a value",
               "national": {"value": wm(a, G["nat"])}, "departments": []}
        if lo is not None:
            agg["national"]["lo"], agg["national"]["hi"] = wm(lo, G["nat"]), wm(hi, G["nat"])
            agg["note"] = ("lo and hi aggregate every unit at the end of its interval: an envelope, wider than a 95 % interval "
                           "of the aggregate; for that interval use link_common_sd (DATA_GUIDE).")
        for code, rows in G.items():
            if code == "nat":
                continue
            e = {"dept_code": int(code), "dept": dept_name[code], "units": int(rows.sum()), "value": wm(a, rows)}
            if lo is not None:
                e["lo"], e["hi"] = wm(lo, rows), wm(hi, rows)
            agg["departments"].append(e)
        sizes["datasets/<id>/departments.json"] = sizes.get("datasets/<id>/departments.json", 0) + jwrite(agg, out / "datasets" / i / "departments.json")

    sizes["datasets.json"] = jwrite({"version": VERSION, "default": "viirs-like-original-mean", "datasets": lines,
                                     "how_to_choose": url("learn/which-dataset/")}, out / "datasets.json")

    # ---------------------------------------------------------------------------------------- units
    ulist = [{"geo_id": u.geo_id, "ine_mun_id": u.ine_mun_id, "name": u.mun_name, "name_ascii": u.mun_name_ascii, "dept": u.dept,
              "dept_code": int(u.dept_code), "unit_type": u.unit_type, "area_km2": num(u.area_geod_km2, 5), "province": u.prov_id,
              "fifth": int(u.fifth), "api": url(f"api/v1/units/{u.geo_id}.json"), "page": url(f"municipality/{u.ine_mun_id}/")}
             for u in units.itertuples()]
    sizes["units.json"] = jwrite({"version": VERSION, "n": N, "note": "fifth: the common fifth of brightness (1 = darkest), "
                                  "quintiles of viirs-like-original-pw over 2009-2011, the same in all eight datasets",
                                  "units": ulist}, out / "units.json")
    census, assets, atlas, profile = ctx["census"], ctx["assets"], ctx["atlas"], ctx["ATLAS_PROFILE"]
    ameta = atlas.drop_duplicates("indicator").set_index("indicator")
    auxv = {s: [c for c in ("ntl_sum", "ntl_pc_census", "share_lit", "ntl_mean_lit", "pop_census", "share_litt") if c in aux[s]] for s in SERIES}
    cubes = {i: {c: cube(panels[i], c) for c in [d.measure] + ([f"{d.measure}_lo", f"{d.measure}_hi", "flag_rh_dark"] if d.kind == "reharmonized" else [])}
             for i, d in DS.items()}
    acubes = {s: {c: cube(aux[s], c) for c in auxv[s]} for s in SERIES}
    links = {i: panels[i][panels[i].year == YEARS[0]].reset_index(drop=True) for i, d in DS.items() if d.kind == "reharmonized"}
    for k, (u, ul) in enumerate(zip(units.itertuples(), ulist)):
        g = u.geo_id
        dsv = {}
        for i, d in DS.items():
            m = d.measure
            e = {"measure": m, "unit": d.series.unit, "value": [num(x) for x in cubes[i][m][k]]}
            if d.kind == "reharmonized":
                e["lo"] = [num(x) for x in cubes[i][f"{m}_lo"][k]]
                e["hi"] = [num(x) for x in cubes[i][f"{m}_hi"][k]]
                e["dark"] = [int(x) for x in cubes[i]["flag_rh_dark"][k]]
                L = links[i].iloc[k]
                e["link"] = {"ln": num(L.link_ln), "sd": num(L.link_sd), "common_sd": num(L.link_common_sd),
                             "identified": int(L.link_identified)}
            dsv[i] = e
        cz = census[census.geo_id == g].sort_values("census_year")
        az = assets[assets.geo_id == g].sort_values("census_year")
        tz = atlas[(atlas.geo_id == g) & atlas.indicator.isin(profile)]
        zeros = {i: int(np.sum(cubes[i][DS[i].measure][k] == 0)) for i in ("viirs-like-original-mean", "dmsp-like-original-mean")}
        cav = ["Change is valid within an era only: VIIRS-like 1992-2011 | 2012-2024, DMSP-like 1992-2013 | 2014-2024. "
               "Across the seam, use a reharmonized dataset and its interval.",
               CAVEATS["partial"]]
        if zeros["dmsp-like-original-mean"]:
            cav.append(f"Dark (0) in {zeros['dmsp-like-original-mean']} of 33 years in dmsp-like-original-mean"
                       + (f" and {zeros['viirs-like-original-mean']} in viirs-like-original-mean" if zeros["viirs-like-original-mean"] else "") + ".")
        for i in links:
            if not int(links[i].iloc[k].link_identified):
                cav.append(f"{i}: the unit's own link could not be measured; its link is a prior from similar units (wide interval).")
        sizes["units/*"] = sizes.get("units/*", 0) + jwrite({
            "unit": {kk: v for kk, v in ul.items() if kk != "api"}, "version": VERSION, "years": YEARS,
            "eras": {s: era_list(s) for s in SERIES},
            "datasets": dsv,
            "auxiliaries": {s: {"unit": SERIES[s].unit, **{c: [num(x) for x in acubes[s][c][k]] for c in auxv[s]}} for s in SERIES},
            "census": [{"year": int(x.census_year), "population": num(x.pop_census, 7), "electrification_rate": num(x.elec_rate),
                        "grid_electrification_rate": num(x.elec_grid_rate)} for x in cz.itertuples()],
            "census_assets": [{"year": int(x.census_year), "asset_index": num(x.asset_index), "electricity": num(x.electricity),
                               "internet": num(x.internet), "fridge": num(x.fridge), "tv": num(x.tv)} for x in az.itertuples()],
            "sdsn_atlas": {kk: {"title": ameta.at[kk, "title"], "values": {str(int(x.atlas_year)): num(x.value) for x in tz[tz.indicator == kk].itertuples()}}
                           for kk in profile},
            "caveats": cav,
            "cite": "Cite the dataset you use; see each dataset's 'cite' in api/v1/datasets/<id>.json.",
        }, out / "units" / f"{g}.json")

    # ---------------------------------------------------------------------------------------- findings, evaluation
    F = json.loads((ROOT / "pipelines" / "docs" / "results" / "findings.json").read_text())
    for x in F["findings"]:
        x["source_urls"] = [source_url(p) for p in x["sources"]]
    F["page"], F["markdown"] = url("findings/"), url("findings/index.md")
    sizes["findings.json"] = jwrite(F, out / "findings.json")
    crit = criteria_table((EVAL / "CRITERIA.md").read_text(encoding="utf-8"))
    head = (EVAL / "criteria.yaml").read_text().split("\ndatasets:", 1)[0]
    score = pd.read_csv(EVAL / "scorecard.csv")
    recs = []
    for k, r in rec.items():
        p, scope = k.split(":")
        recs.append({"purpose": PURPOSE[p], "scope": "all eight" if scope == "overall" else scope, "choice": r.get("choice"),
                     "reason": r["detail"].get("reason"), "failed": r["detail"].get("failed"), "trail": r["detail"].get("trail")})
    sizes["evaluation.json"] = jwrite({
        "version": VERSION, "frozen": re.search(r"^frozen:\s*(\S+)", head, re.M).group(1),
        "seed": int(re.search(r"^seed:\s*(\d+)", head, re.M).group(1)),
        "criteria": crit, "recommendation": recs,
        "scorecard": json.loads(score.to_json(orient="records")),
        "results": ev,
        "documents": {"criteria": url("docs/evaluation/criteria/"), "recommendation": url("docs/evaluation/recommendation/"),
                      "scorecard": url("docs/evaluation/scorecard/"), "page": url("evaluation/")},
    }, out / "evaluation.json")

    # ---------------------------------------------------------------------------------------- index, openapi
    endpoints = [
        ("index.json", "This index."), ("openapi.json", "OpenAPI 3.1 description of this API."),
        ("datasets.json", "The eight datasets, one line each, with what each is recommended for."),
        ("datasets/{id}.json", "One dataset: measure, eras, columns, recommended uses, limitations, evaluation results, files, documents, citation."),
        ("datasets/{id}/years/{year}.json", "One cross-section: the 343 units in one year, with value, 95 % interval (reharmonized) and rank."),
        ("datasets/{id}/departments.json", "Department and national aggregates by year (land- or population-weighted)."),
        ("units.json", "The 343 units: geo_id, INE code, name, department, type, area, fifth."),
        ("units/{geo_id}.json", "One unit: its series in the eight datasets, the auxiliaries, census and atlas benchmarks, caveats."),
        ("findings.json", "The main findings, each number with its source."),
        ("evaluation.json", "The frozen criteria, the recommendation by purpose and every dataset's results."),
    ]
    sizes["index.json"] = jwrite({
        "name": "NTL4Bolivia API", "version": VERSION, "base": url("api/v1/"),
        "description": "Night lights for Bolivia's 343 municipalities and indigenous territories, 1992-2024, in eight datasets "
                       "evaluated on common, pre-registered criteria. Static JSON; no key, no rate limit beyond GitHub Pages'.",
        "license": "CC BY 4.0 (data, documents and code); cite the dataset you use and its source series.",
        "datasets": list(DS), "default_dataset": "viirs-like-original-mean",
        "endpoints": [{"path": p, "url": url("api/v1/" + p), "description": t} for p, t in endpoints],
        "rules": ["Name the dataset id and version 1.0 with every number.",
                  "Compute change within an era only; across the seam use a reharmonized dataset and report its 95 % interval.",
                  "VIIRS-like 1992 and 2012 are partial years (April-December).",
                  "Zeros are real darkness, common in DMSP-like; say how many units a log growth rate uses."],
        "also": {"llms_txt": url("llms.txt"), "llms_full_txt": url("llms-full.txt"), "findings": url("findings/"),
                 "ai_page": url("ai/"), "data_catalog": url("data/catalog.json"),
                 "mcp_server": url("ai/#mcp")},
        "cite": cite_all,
    }, out / "index.json")
    sizes["openapi.json"] = jwrite(openapi(endpoints, list(DS), YEARS, VERSION), out / "openapi.json")
    rows = "".join(f'<li><a href="{p}">{p}</a>: {t}</li>' for p, t in endpoints if "{" not in p)
    rows += "".join(f"<li><code>{p}</code>: {t}</li>" for p, t in endpoints if "{" in p)
    (out / "index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>NTL4Bolivia API {VERSION}</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><link rel="alternate" type="application/json" href="index.json"></head>
<body style="font:16px/1.5 system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem">
<h1>NTL4Bolivia API {VERSION}</h1><p>Static JSON files: plain GET, no key, CORS open. Start with <a href="index.json">index.json</a>;
the paths are described in <a href="openapi.json">openapi.json</a>. More: <a href="{url('ai/')}">AI &amp; LLMs</a>.</p><ul>{rows}</ul></body></html>
""", encoding="utf-8")
    return sizes


def openapi(endpoints, ids, years, version) -> dict:
    p_id = {"name": "id", "in": "path", "required": True, "schema": {"type": "string", "enum": ids}, "description": "Dataset id"}
    p_year = {"name": "year", "in": "path", "required": True, "schema": {"type": "integer", "minimum": years[0], "maximum": years[-1]}}
    p_geo = {"name": "geo_id", "in": "path", "required": True, "schema": {"type": "string", "pattern": "^BO-\\d{2}-\\d{2}-\\d{2}$"},
             "description": "Unit key, e.g. BO-04-17-02 for El Alto (see units.json; INE codes map to geo_id there)"}
    paths = {}
    for p, t in endpoints:
        params = ([p_id] if "{id}" in p else []) + ([p_year] if "{year}" in p else []) + ([p_geo] if "{geo_id}" in p else [])
        op = p.replace(".json", "").replace("/", "_").replace("{", "").replace("}", "")
        paths["/" + p] = {"get": {"operationId": f"get_{op}", "summary": t, "parameters": params,
                                  "responses": {"200": {"description": "JSON", "content": {"application/json": {"schema": {"type": "object"}}}},
                                                "404": {"description": "No such dataset, unit or year"}}}}
    return {"openapi": "3.1.0",
            "info": {"title": "NTL4Bolivia API", "version": version,
                     "description": "Static, read-only JSON files of the NTL4Bolivia website. Every path is a plain GET.",
                     "license": {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"}},
            "servers": [{"url": url("api/v1")}], "paths": paths}
