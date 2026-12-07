"""The static JSON API of the website, written by build_data.py step 6 from the same panels and files the rest of
the site uses. English only. Every endpoint is a plain GET of a static file; GitHub Pages serves them with
Access-Control-Allow-Origin: *.

public/api/v2/ (NTL4Bolivia 2.0: four datasets, each with many zonal statistics; 2.1 adds the two monthly datasets,
api_monthly.py: datasets/<monthly id>.json, datasets/<monthly id>/aggregates.json, datasets/<monthly id>/units/<geo_id>.json;
2.2 adds the inequality statistics inside each unit, with their view, and the within/between parts of the zones)

    index.json                              what is here, licence, how to cite, endpoints
    openapi.json                            OpenAPI 3.1 description of the paths below
    datasets.json                           the four datasets, one line each
    statistics.json                         every statistic: family, kind (and view), unit, which datasets carry them, how
                                            the reharmonized datasets treat them, definition, evaluated or not
    datasets/<id>.json                      one dataset: series, eras, its statistics and their columns, recommended
                                            uses, limitations, caveats, evaluation results, files, documents, citation
    datasets/<id>/years/<year>.json         one cross-section: the 343 units x every statistic of the dataset in one
                                            year, the rank of the two evaluated statistics, and (reharmonized) what the
                                            era-1 interval of any scaled statistic needs
    datasets/<id>/aggregates.json           the 9 departments and Bolivia x 33 years x every statistic, and the parts
                                            within and between units of the inequality decompositions
    units.json                              the 343 units
    units/<geo_id>.json                     one unit: every statistic in the four datasets, the links, census and
                                            atlas benchmarks, anomaly flags of the evaluated statistics, caveats
    findings.json                           the main findings (FINDINGS.md), every number with its source
    evaluation.json                         the frozen criteria, amendment 1 (labels <dataset>/<statistic>), the
                                            recommendation and its trail, the scorecard and every series' results

public/api/v1/ (NTL4Bolivia 1.0, retired): notices at the paths a 1.0 client reads, in the shapes it parses, so that
an installed 1.0 MCP server (ntl4bolivia-mcp 1.0.0) or a script says that the website now serves 2.0, where each 1.0
dataset went, and how to upgrade, instead of failing on a missing file. The 1.0 server checks a dataset id against
the ids of datasets.json before it reads anything else, so datasets.json lists one entry whose id IS the notice: every
tool that takes a dataset answers "unknown dataset '<id>'; one of: <the notice>". The units keep their keys (they did
not change) and carry the notice in unit_type, so that find_unit shows it too.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

# the site's absolute URL: SITE_URL is the origin and SITE_BASE the path, as in astro.config.mjs and geolibre.mjs
_BASE = os.environ.get("SITE_BASE", "/ntl4bolivia/").strip("/")
SITE_URL = os.environ.get("SITE_URL", "https://quarcs-lab.github.io").rstrip("/") + "/" + (_BASE + "/" if _BASE else "")
REPO_URL = "https://github.com/quarcs-lab/ntl4bolivia"
RELEASE_V1 = f"{REPO_URL}/releases/tag/v1.0"
API = "api/v2/"
DOC_SLUG = {"README.md": "readme", "DATA_GUIDE.md": "data-guide", "METHODS.md": "methods", "QUALITY.md": "quality",
            "REPLICATION.md": "replication", "LICENSE.md": "license", "PRIMER.md": "primer", "EXERCISES.md": "exercises",
            "AUDIT.md": "audit", "CLAIMS.md": "claims", "DECISIONS.md": "decisions", "CHANGELOG.md": "changelog",
            "INEQUALITY.md": "inequality"}
PROJECT_DOC = {"datasets/_shared/README.md": "docs/shared/readme/", "evaluation/CRITERIA.md": "docs/evaluation/criteria/",
               "evaluation/RECOMMENDATION.md": "docs/evaluation/recommendation/",
               "evaluation/scorecard.md": "docs/evaluation/scorecard/", "FINDINGS.md": "findings/"}
PURPOSE = {"L": "levels (a cross-section in one year)", "W": "growth within an era", "S": "growth across the seam"}
Z = 1.96   # the panels' 95 % factor: lo, hi = value x exp(-/+ 1.96 link_sd)
NOT_SCALED = "a link rescales light; it cannot fix counts or shares"
UNIT_WORDS = {"count": "pixels", "clusters": "clusters (of lit land)", "persons": "persons", "share": "share (0 to 1)", "ratio": "ratio (unitless)"}
FAMILY = {"mean": "area: the unit's land pixels of the year (permanent water and salt flats left out), each pixel once, "
                  "a dark pixel as 0",
          "pw": "people: all the unit's member pixels, each weighted by its WorldPop 2024 population"}
KIND = {"level": "how bright", "spread": "how unequal the light is across pixels or people",
        "extent": "how much is lit (above a threshold)", "size": "how large (pixels, people): the weights of every aggregate",
        "inequality": "how unequal the light is inside the unit, in three views (area, people, light per person), with the NLDI, "
                      "the spatial structure of the lit land and its settlements (INEQUALITY.md); not evaluated"}
# the views of the inequality statistics (registry Stat.view; INEQUALITY.md §2), and of ntl_cv/ntl_gini ('ntl')
VIEW = {"ntl": "area: the unit's land pixels, each once; a dark pixel counts as 0",
        "ntl_pw": "people: the pixels with people, each weighted by its people (the light people live under)",
        "ntl_lpp": "light per person: the pixels with people, each weighted by its people; the value is the pixel's light "
                   "divided among its residents",
        "nldi": "people against light: the Night Light Development Index (Elvidge et al. 2012) over the pixels with people or light",
        "spatial": "spatial structure: the connected clusters of lit land, the brightest one's share of light and people, and "
                   "Moran's I of light over the land",
        "lpp": "light per person: the share of the light the view leaves out (in pixels with no people)",
        "settle": "between settlements: the unit's clusters of lit land, each with its light and its people"}
SHAPE = ("Recomputed: the reharmonized datasets carry it as {col}, the same statistic computed on the image made with the "
         "{link} link, with the lit pixels read from the source image; no interval. It ignores scale, so it equals the "
         "original dataset's value wherever the image is the source times one factor per unit; no link fixes it across the "
         "seam, so compare it within one era (INEQUALITY.md).")
PARTS_RULE = ("parts: for each zone, the Theil T and the mean log deviation of the lit (MLD) of each view, split into the part "
              "within the units and the part between them; within + between = the zone's own value (in 'values'), up to "
              "rounding. Theil T: within = the sum over the zone's units of each unit's share of the light (area) or of the "
              "people-weighted light times its own Theil T; MLD of the lit: the same with each unit's share of the lit weight "
              "(Shorrocks 1980; INEQUALITY.md).")
CAVEATS = {
    "seam": "Do not compute change across the seam ({a} to {b}) with an original dataset: it mixes growth with a change of "
            "satellite. For a statistic that scales with light, use {rh} and report its 95 % interval (the common evaluation "
            "recommends no series for change across the seam); counts and lit shares have no reharmonized counterpart ("
            + NOT_SCALED + "), and no link fixes the inequality statistics (the CV, the Gini and the others): compare them "
            "within one era.",
    "seam_rh": "Era 1 ({e1}) is linked to era 2 unit by unit. A change across the seam ({a} to {b}) carries the link's "
               "uncertainty: report the 95 % interval. The common evaluation recommends no series for change across the seam.",
    "partial": "1992 and 2012 cover April-December only (partial_year = 1): use 1993 and 2013 as endpoints.",
    "step": "The VIIRS input changed in January 2017 and dim units step up; the original datasets do not correct it: avoid a "
            "growth window that crosses January 2017.",
    "step_rh": "The January 2017 step of the VIIRS input is corrected in this dataset; the correction is an estimate.",
    "zeros": "Zeros are real (no detected light), not missing; a log drops them, so say how many units a growth rate uses.",
    "interval": "In era 1 every scaled statistic carries the link's uncertainty: its 95 % interval is value x exp(-/+1.96 "
                "link_sd_<family>) (link_sd_mean for the area statistics, link_sd_pw for the people statistics); the panel "
                "gives it for the two headlines (<column>_lo, <column>_hi). In era 2, lo = hi = value. For a sum or mean over "
                "many units, add link_common_sd_<family> of each fifth in full.",
    "only_scaled": "Here are the statistics that scale with light (linked), the sizes (unchanged) and the inequality statistics "
                   "(recomputed on this dataset's images, no interval): " + NOT_SCALED + ", so the counts and lit shares are "
                   "only in the original dataset.",
    "inequality": "The inequality statistics (kind 'inequality', and the CV and the Gini) describe how light is spread over the "
                  "pixels and people inside a unit, not income; where many people live in dark pixels the full people and "
                  "light-per-person indices mostly measure who has light (read them with pop_share_lit, or use the _lit ones); "
                  "a change of satellite changes them, so compare them within one era (INEQUALITY.md).",
    "untested": "Only ntl_mean and ntl_pw were evaluated by the common, pre-registered evaluation; every other statistic is "
                "descriptive (not evaluated).",
    "untested_rh": "The other scaled statistics are multiplied by their family's link, fitted on the headline; their continuity "
                   "across the seam was not tested, and ntl_max and ntl_sd change across the seam more than in any ordinary window.",
    "pw": "The people statistics weight by WorldPop 2024 in every year: they move with light only, never with migration "
          "(the _tv statistics, 2015-2024, weight by each year's WorldPop instead).",
}
CITE_RULE = ("Name the dataset, the statistic and the version with every number (for example: viirs-like-original, ntl_mean, "
             "NTL4Bolivia 2.2), and cite the dataset (its 'cite') and its source series. Only ntl_mean and ntl_pw were "
             "evaluated; say 'not evaluated' for any other statistic.")
# the additive statistics, whose departments' and Bolivia's values follow from the units' (build_data.py ADDITIVE): the
# reharmonized envelope puts every unit at the end of its era-1 interval and combines them by the same rule
ADDITIVE = {"ntl_mean": ("wmean", "n_px"), "ntl_pw": ("wmean", "pop_wp_2024"), "ntl_sum": ("sum", None),
            "ntl_pc_census": ("ratio", "pop_census")}


def url(path: str) -> str:
    return SITE_URL + path.lstrip("/")


def num(x, n=6):
    """A JSON number with n significant digits (an integer when it is one), or None for NaN."""
    if x is None:
        return None
    x = float(x)
    if not math.isfinite(x):
        return None
    if x == 0:
        return 0
    v = float(f"{x:.{n}g}")
    return int(v) if v.is_integer() and abs(v) < 1e15 else v


def jwrite(obj, path: Path) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    b = json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")
    path.write_bytes(b)
    return len(b)


def mcp_version(root: Path) -> str:
    m = re.search(r'^version\s*=\s*"([^"]+)"', (root / "mcp" / "pyproject.toml").read_text(), re.M)
    if not m:
        raise SystemExit("api: no version in mcp/pyproject.toml")
    return m.group(1)


def source_url(path: str, published: dict[str, set[str]]) -> str:
    """A repository path (with an optional #anchor) as a URL of the website, or of GitHub when the site has no page
    or download for it."""
    p, _, anchor = path.partition("#")
    a = f"#{anchor}" if anchor else ""
    if p in PROJECT_DOC:
        return url(PROJECT_DOC[p]) + a
    m = re.fullmatch(r"datasets/([a-z-]+|_shared)/(.+)", p)
    if m:
        ds, rel = m.group(1), m.group(2)
        if ds != "_shared" and rel in DOC_SLUG:
            return url(f"docs/{ds}/{DOC_SLUG[rel]}/") + a
        key = "shared" if ds == "_shared" else ds
        if rel in published.get(key, set()):
            return url(f"data/{key}/{rel}")
    m = re.fullmatch(r"evaluation/(.+)", p)
    if m and m.group(1) in published.get("evaluation", set()):
        return url(f"data/{p}")
    return f"{REPO_URL}/blob/main/{p}{a}"


def listed(folder: Path) -> list[str]:
    """The files a folder's SHA256SUMS lists (the files build_data mirrors to public/data/)."""
    return [line.split(None, 1)[1].strip() for line in (folder / "SHA256SUMS").read_text().splitlines() if line.strip()]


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


def ranks(v: np.ndarray, keys: list[str]) -> list:
    """Rank 1 = largest; ties broken by geo_id; None where there is no value."""
    out = [None] * len(v)
    for r, k in enumerate(sorted(np.flatnonzero(np.isfinite(v)), key=lambda k: (-v[k], keys[k]))):
        out[k] = r + 1
    return out


def combine(rule: str, v: np.ndarray, w: np.ndarray | None, rows: np.ndarray) -> np.ndarray:
    """A zone's value from its units' (build_data.combine): a weighted mean, a total, or a ratio of totals."""
    vv = v[rows]
    if rule == "sum":
        return np.nansum(vv, 0)
    ww = w[rows]
    ok = np.isfinite(vv) & np.isfinite(ww)
    a, b = np.where(ok, vv * ww, 0).sum(0), np.where(ok, ww, 0).sum(0)
    return np.where(b > 0, a / np.where(b > 0, b, 1), np.nan)


def zone_parts(zr: pd.DataFrame) -> dict:
    """The within/between parts of a zone's rows (sorted by period) of aggregates.csv: {decomposition: {within, between}},
    the decomposition named as its total's statistic (ntl_pw_theil, ...; no _rh)."""
    out: dict[str, dict] = {}
    for c in zr.columns:
        m = re.fullmatch(r"(.+)_(within|between)(_rh)?", c)
        if m:
            out.setdefault(m.group(1), {})[m.group(2)] = [num(x) for x in zr[c]]
    return out


# ================================================================================================ build
def build_api(out: Path, ctx: dict) -> dict:
    """ctx: DS, STATS, SERIES, YEARS, VERSION, EVALUATED, HEADLINE, V1, REG, units, panels, aggs, W, meta, census, assets,
    atlas, ATLAS_PROFILE, EVAL, ROOT, relabel. Clears `out` (public/api/) and writes v2/ and the notices of v1/."""
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    sizes: dict[str, int] = {}
    v2 = V2(out / "v2", ctx, sizes)
    v2.build()
    build_v1(out / "v1", ctx, sizes, v2)
    return sizes


class V2:
    def __init__(self, out: Path, ctx: dict, sizes: dict):
        self.out, self.ctx, self.sizes = out, ctx, sizes
        c = ctx
        self.DS, self.STATS, self.SERIES, self.YEARS, self.VERSION = c["DS"], c["STATS"], c["SERIES"], c["YEARS"], c["VERSION"]
        self.EVALUATED, self.HEADLINE, self.REG = c["EVALUATED"], c["HEADLINE"], c["REG"]
        self.units, self.panels, self.aggs, self.W, self.meta = c["units"], c["panels"], c["aggs"], c["W"], c["meta"]
        self.EVAL, self.ROOT = c["EVAL"], c["ROOT"]
        self.N, self.T = len(self.units), len(self.YEARS)
        self.keys = self.units.geo_id.tolist()
        self.rec = json.loads((self.EVAL / "results" / "recommendation.json").read_text())
        self.labels = {r["label"]: r for r in c["relabel"].values()}           # '<dataset>/<statistic>' -> relabel entry
        self.ev = {lab: json.loads((self.EVAL / "results" / f"{lab}.json").read_text()) for lab in self.labels}
        self.published = {i: set(listed(d.folder)) | {"SHA256SUMS"} for i, d in self.DS.items()}
        self.published["shared"] = set(listed(self.REG.SHARED)) | {"SHA256SUMS"}
        self.published["evaluation"] = {p.relative_to(self.EVAL).as_posix() for p in self.EVAL.rglob("*")
                                        if p.is_file() and "__pycache__" not in p.parts}
        self.mcp = mcp_version(self.ROOT)
        seam = json.loads((self.ROOT / "pipelines" / "reharmonize" / "results" / "seam_stats.json").read_text())["results"]
        self.seam_check = seam
        self.dicts = {i: pd.read_csv(d.folder / "data" / "variables.csv", dtype=str).fillna("") for i, d in self.DS.items()}

    # ------------------------------------------------------------------------------------------ helpers
    def w(self, name: str, obj) -> None:
        rel = name.replace("<", "").replace(">", "")
        key = "v2/" + re.sub(r"(years/)\d{4}", r"\1*", re.sub(r"datasets/[a-z-]+(/|\.json)", r"datasets/*\1",
                                                                  re.sub(r"units/BO-[\d-]+\.json", "units/*", rel)))
        self.sizes[key] = self.sizes.get(key, 0) + jwrite(obj, self.out / rel)

    def cube(self, i: str, col: str) -> np.ndarray:
        return self.panels[i][col].to_numpy(float).reshape(self.N, self.T)

    def era_list(self, s: str) -> list[dict]:
        ser = self.SERIES[s]
        return [{"era": k + 1, "from": e[0], "to": e[1], "source": n}
                for k, (e, n) in enumerate(zip((ser.era1, ser.era2), ser.era_names))]

    def unit_of(self, st, s: str) -> str:
        t = self.meta["units_text"][s]
        return t.get(st.unit, UNIT_WORDS.get(st.unit, st.unit))

    def digits(self, st) -> int:
        return 7 if st.unit in ("count", "clusters", "persons", "sum") else 6

    def rh_behaviour(self, st) -> tuple[str, str]:
        if st.kind == "size":
            return "unchanged", "A size, not light: the reharmonized datasets carry it unchanged, under the same column name."
        if st.shape:
            link = "PW" if st.family == "pw" else "mean"
            return "recomputed", SHAPE.format(col=st.id + "_rh", link=link)
        if st.rh:
            return "scaled", (f"Scaled: the reharmonized datasets carry it as {st.id}_rh, the same statistic of the image made "
                              f"with the {st.family} link (fitted on {self.HEADLINE[st.family]}); in era 1 its 95 % interval is "
                              f"value x exp(-/+1.96 link_sd_{st.family}), in era 2 lo = hi = value.")
        if st.source == "ee":
            why = "it exists for 2015-2024 only, all within era 2, and serves as a check of the fixed 2024 weights"
        else:
            why = "which pixels or people pass a threshold changes with the satellite, and rescaling light does not undo that"
        return "original only", f"Only in the original datasets: {NOT_SCALED} ({why})."

    def recommended(self, i: str) -> list[dict]:
        out = []
        for k, r in self.rec.items():
            ch = r.get("choice")
            if ch and ch.split("/")[0] == i:
                p, scope = k.split(":")
                out.append({"purpose": PURPOSE[p], "statistic": ch.split("/")[1], "series": ch,
                            "among": "all eight evaluated series" if scope == "overall" else f"the four {scope} series"})
        return out

    def caveats_of(self, d) -> list[str]:
        s = d.series
        c = []
        if d.rh:
            c += [CAVEATS["seam_rh"].format(e1=f"{s.era1[0]}-{s.era1[1]}", a=s.seam[0], b=s.seam[1]), CAVEATS["interval"],
                  CAVEATS["only_scaled"], CAVEATS["untested_rh"]]
        else:
            c.append(CAVEATS["seam"].format(a=s.seam[0], b=s.seam[1], rh=d.twin.id))
        if s.partial_years:
            c.append(CAVEATS["partial"])
        c += [CAVEATS["step_rh"] if d.rh else CAVEATS["step"], CAVEATS["zeros"], CAVEATS["untested"], CAVEATS["pw"],
              CAVEATS["inequality"]]
        return c

    def files(self, i: str, d) -> dict:
        rels = sorted(self.published[i])
        groups: dict[str, list] = {}
        for r in rels:
            g = r.split("/")[0] if "/" in r else "documents"
            groups.setdefault(g, []).append({"path": r, "url": url(f"data/{i}/{r}")})
        groups["maps"] = [{"path": f"maps/{d.stem}{x}", "url": url(f"data/{i}/maps/{d.stem}{x}")}
                          for x in ("_wide.csv", "_wide.gpkg", "_wide.geojson", "_wide_shp.zip")]
        main = {"panel_csv": url(f"data/{i}/data/panel.csv"), "aggregates_csv": url(f"data/{i}/data/aggregates.csv"),
                "panel_dta": url(f"data/{i}/data/panel.dta"), "variables_csv": url(f"data/{i}/data/variables.csv"),
                "codebook_pdf": url(f"data/{i}/data/codebook.pdf"), "anomalies_csv": url(f"data/{i}/validation/anomalies.csv"),
                "citation_cff": url(f"data/{i}/CITATION.cff"), "sha256sums": url(f"data/{i}/SHA256SUMS")}
        if d.rh:
            main["links_csv"] = url(f"data/{i}/data/links.csv")
        return {"main": main, "by_folder": groups, "catalog": url("data/catalog.json"),
                "note": "maps/ holds the two evaluated statistics in wide form, ready to map; every statistic is in data/panel.csv."}

    # ------------------------------------------------------------------------------------------ build
    def build(self) -> None:
        from api_monthly import build_monthly
        self.monthly = build_monthly(self)
        self.build_statistics()
        self.build_datasets()
        self.build_years()
        self.build_aggregates()
        self.build_units()
        self.build_findings()
        self.build_evaluation()
        self.build_index()

    def build_statistics(self) -> None:
        DS, out = self.DS, []
        self.stat_entries = {}
        for k, st in self.STATS.items():
            m = self.meta["stats"][k]
            beh, note = self.rh_behaviour(st)
            e = {"id": k, "label": st.en[0], "short": st.en[1], "definition": m["en"].get("desc", ""), "caveat": m["en"].get("caveat", ""),
                 "family": st.family, "kind": st.kind, "unit": st.unit,
                 "units": {s: self.unit_of(st, s) for s in st.series}, "scale": st.scale, "series": list(st.series),
                 "years": list(st.years), "evaluated": st.evaluated, "menu": st.menu,
                 "reharmonized": beh, "reharmonized_note": note,
                 "datasets": {i: d.col(st) for i, d in DS.items() if st in d.stats()},
                 "monthly_datasets": self.monthly["columns"].get(k, {})}
            if st.view:
                e["view"], e["view_note"] = st.view, VIEW[st.view]
            if st.threshold:
                e["threshold"] = {s: {"key": st.threshold, "value": self.SERIES[s].lit[st.threshold],
                                      "unit": self.SERIES[s].unit_short} for s in st.series}
            if st.id in ("ntl_min", "ntl_max") or re.fullmatch(r"ntl_(pw_)?p\d+", st.id):
                e["percentile"] = st.q
            if not st.menu and k in self.REG.MENU_DESIGN:
                e["menu_note"] = self.REG.MENU_DESIGN[k]
            if st.source == "ee":
                e["source"] = "Earth Engine only (yearly WorldPop people, 2015-2024)"
            sc = {s: {kind: {kk: num(vv, 4) for kk, vv in v[kind].items() if kk in ("seam_median_change", "z", "rank_p")}
                         for kind in ("original", "reharmonized")}
                  for s, v in ((s, self.seam_check[s]["by_statistic"].get(k)) for s in st.series) if v}
            if sc:
                e["seam_check"] = {**sc, "note": "Descriptive check (DATA_GUIDE §8.8): the median unit's log change across "
                                                 "the seam against the 25 ordinary windows of the same length; z and the rank p "
                                                 "among them. Not part of the evaluation."}
            out.append(e)
            self.stat_entries[k] = e
        self.w("statistics.json", {
            "version": self.VERSION, "n": len(out), "evaluated": self.EVALUATED, "default": self.REG.DEFAULT_STAT,
            "families": FAMILY, "kinds": KIND, "views": VIEW,
            "reharmonized": {"scaled": "in the reharmonized datasets as <id>_rh, with an era-1 interval",
                             "unchanged": "a size: in the reharmonized datasets unchanged",
                             "recomputed": "an inequality statistic: in the reharmonized datasets as <id>_rh, computed on their "
                                           "own images, no interval; it ignores scale",
                             "original only": "only in the original datasets: " + NOT_SCALED},
            "menu_rule": self.REG.MENU_RULE,
            "note": CAVEATS["untested"] + " Units: 'bright' is the series' light unit, 'sum' light x pixels, 'pc' light x "
                    "pixels per person; see 'units' of each statistic for each series.",
            "statistics": out})

    def build_datasets(self) -> None:
        DS, lines = self.DS, []
        for i, d in DS.items():
            md, s = self.meta["datasets"][i], d.series
            stats = d.stats()
            heads = {h: d.col(h) for h in self.EVALUATED}
            line = {"id": i, "title": d.title, "series": s.key, "kind": d.kind, "version": d.version, "frequency": "annual",
                    "statistics": len(stats), "evaluated": {h: f"{i}/{h}" for h in self.EVALUATED}, "headline_columns": heads,
                    "unit": s.unit, "eras": " | ".join(f"{e['from']}-{e['to']}" for e in self.era_list(s.key)),
                    "recommended_for": self.recommended(i), "url": url(f"data/{i}/"), "api": url(f"{API}datasets/{i}.json"),
                    "panel_csv": url(f"data/{i}/data/panel.csv"), "aggregates_csv": url(f"data/{i}/data/aggregates.csv")}
            lines.append(line)
            dct = self.dicts[i]
            pdct = dct[dct.file == "data/panel.csv"].set_index("variable")
            scols = {d.col(st) for st in stats}
            statlist = []
            for st in stats:
                col = d.col(st)
                r = pdct.loc[col]
                e = {"id": st.id, "column": col, "label": r.label, "units": r.units or None, "family": st.family, "kind": st.kind,
                     "scale": st.scale, "evaluated": st.evaluated, "menu": st.menu, "definition": r.definition}
                if st.view:
                    e["view"] = st.view
                if st.years != tuple(self.YEARS[::len(self.YEARS) - 1]):
                    e["years"] = list(st.years)
                if d.rh and st.rh and st.kind != "size":
                    e["interval"] = (f"{col}_lo, {col}_hi" if st.id in self.EVALUATED
                                     else f"value x exp(-/+1.96 link_sd_{st.family}) in era 1; lo = hi = value in era 2")
                statlist.append(e)
            other = [{"name": v, "label": r.label, "units": r.units or None} for v, r in pdct.iterrows() if v not in scols]
            evaluation = {}
            for h in self.EVALUATED:
                lab = f"{i}/{h}"
                evaluation[h] = {"series": lab, "results": self.ev[lab],
                                 "results_url": url(f"data/evaluation/results/{lab}.json"),
                                 "anomalies": md["anomalies"][h]}
            doc = {
                **line,
                "description": (f"{d.title}: {len(stats)} zonal statistics per unit and year for Bolivia's 343 municipalities and "
                                f"indigenous territories, 1992-2024. Source series: {s.label}, {s.source} (doi:{s.doi})."
                                + (" Era 1 is linked to era 2 unit by unit, with two links per unit: one fitted on the plain mean "
                                   "(for the area statistics), one on the PW mean (for the people statistics)." if d.rh else "")),
                "source": {"series": s.label, "authors": s.source, "doi": s.doi, "pixel": s.pixel, "grid": s.grid, "unit": s.unit},
                "eras": self.era_list(s.key), "seam": list(s.seam), "partial_years": list(s.partial_years),
                "step_2017": {"year": 2017, "corrected": d.rh},
                "keys": {"unit": "geo_id", "time": "year", "also": ["ine_mun_id", "mun_name", "dept"]},
                "rows": int(len(self.panels[i])), "units": self.N, "years": [self.YEARS[0], self.YEARS[-1]],
                "statistics": statlist, "other_columns": other,
                "statistics_elsewhere": [] if not d.rh else [
                    {"id": st.id, "in": d.twin.id, "why": self.rh_behaviour(st)[1]} for st in d.twin.stats() if st not in stats],
                "interval": None if not d.rh else {
                    "rule": CAVEATS["interval"],
                    "link_sd": {f: f"link_sd_{f}" for f in self.HEADLINE}, "link_common_sd": {f: f"link_common_sd_{f}" for f in self.HEADLINE},
                    "headline_columns": {h: [f"{d.col(h)}_lo", f"{d.col(h)}_hi"] for h in self.EVALUATED}},
                "evaluation": evaluation, "fitness": md["fitness"],
                "scorecard": url("docs/evaluation/scorecard/"), "criteria": url("docs/evaluation/criteria/"),
                "limitations": [{"code": x["code"], "title": x["title"], "topic": x["topic"], "url": url(f"docs/{i}/quality/#{x['code']}")}
                                for x in md["limits"]],
                "caveats": self.caveats_of(d),
                "files": self.files(i, d), "documents": dataset_docs(i),
                "notebooks": {n.removeprefix("notebooks/").rsplit(".", 1)[0]: url(f"data/{i}/{n}") for n in sorted(self.published[i])
                              if n.startswith("notebooks/") and n.endswith(".html")},
                "endpoints": {"year": url(f"{API}datasets/{i}/years/{{year}}.json"), "aggregates": url(f"{API}datasets/{i}/aggregates.json")},
                "inequality": {"statistics": sum(st.kind == "inequality" or bool(st.shape) for st in stats),
                               "views": sorted({st.view for st in stats if st.view}),
                               "document": url(f"docs/{i}/inequality/"),
                               "parts": url(f"{API}datasets/{i}/aggregates.json") + " (parts)",
                               "notebook": url(f"data/{i}/notebooks/inequality.html")},
                "cite": md["cite"], "how_to_cite": CITE_RULE, "license": "CC BY 4.0",
            }
            self.w(f"datasets/{i}.json", doc)
        self.w("datasets.json", {"version": self.VERSION, "default": {"dataset": "viirs-like-original", "statistic": self.REG.DEFAULT_STAT},
                                 "datasets": lines, "monthly": self.monthly["lines"], "statistics": url(f"{API}statistics.json"),
                                 "how_to_choose": url("learn/which-dataset/"), "how_to_cite": CITE_RULE,
                                 "v1": {k: {**v, "series": f"{v['dataset']}/{v['stat']}"} for k, v in self.ctx["V1"].items()}})

    def build_years(self) -> None:
        DS, U = self.DS, self.units
        ident = [[u.geo_id, u.ine_mun_id, u.mun_name, u.dept, int(u.fifth)] for u in U.itertuples()]
        for i, d in DS.items():
            df, s = self.panels[i], d.series
            stats = d.stats()
            cubes = {st.id: self.cube(i, d.col(st)) for st in stats}
            rk = {h: [ranks(cubes[h][:, j], self.keys) for j in range(self.T)] for h in self.EVALUATED}
            era = df.era.to_numpy().reshape(self.N, self.T)[0]
            part = df.partial_year.to_numpy().reshape(self.N, self.T)[0] if "partial_year" in df else np.zeros(self.T)
            phase = df[s.phase_name].to_numpy().reshape(self.N, self.T)[0]
            extra = {}
            if d.rh:
                for h in self.EVALUATED:
                    extra[f"{h}_lo"], extra[f"{h}_hi"] = self.cube(i, f"{d.col(h)}_lo"), self.cube(i, f"{d.col(h)}_hi")
                for f in self.HEADLINE:
                    extra[f"dark_{f}"] = self.cube(i, f"flag_rh_dark_{f}")
                sd = {f: self.cube(i, f"link_sd_{f}")[:, 0] for f in self.HEADLINE}
            for j, y in enumerate(self.YEARS):
                e1 = d.rh and int(era[j]) == 1
                fields = ["geo_id", "ine_mun_id", "name", "dept", "fifth"] + [st.id for st in stats] + [f"rank_{h}" for h in self.EVALUATED]
                columns = {st.id: d.col(st) for st in stats}
                if d.rh:
                    fields += list(extra)
                    columns.update({f"{h}_{b}": f"{d.col(h)}_{b}" for h in self.EVALUATED for b in ("lo", "hi")})
                    columns.update({f"dark_{f}": f"flag_rh_dark_{f}" for f in self.HEADLINE})
                    if e1:
                        fields += [f"link_sd_{f}" for f in self.HEADLINE]
                        columns.update({f"link_sd_{f}": f"link_sd_{f}" for f in self.HEADLINE})
                dig = [self.digits(st) for st in stats]
                rows = []
                for k in range(self.N):
                    r = ident[k] + [num(cubes[st.id][k, j], n) for st, n in zip(stats, dig)] + [rk[h][j][k] for h in self.EVALUATED]
                    if d.rh:
                        r += [num(a[k, j]) if not b.startswith("dark") else int(a[k, j]) for b, a in extra.items()]
                        if e1:
                            r += [num(sd[f][k]) for f in self.HEADLINE]
                    rows.append(r)
                note = ("rank_<statistic>: 1 = largest value; ties broken by geo_id. Values: 6 significant digits (7 for counts, "
                        "people and sums). Each statistic's column in data/panel.csv: 'columns'.")
                if d.rh:
                    note += (" Era 1: the 95 % interval of any scaled statistic is value x exp(-/+1.96 link_sd_<family>) (family: see "
                             "'family'); the two headlines' bounds are given. dark_<family> = 1 where the era-1 source is 0, so the "
                             "value is 0 x link." if e1 else " Era 2: no link applies; lo = hi = value.")
                self.w(f"datasets/{i}/years/{y}.json", {
                    "dataset": i, "version": d.version, "year": y, "era": int(era[j]), "partial_year": int(part[j]),
                    s.phase_name: int(phase[j]), "unit": s.unit, "fields": fields, "columns": columns,
                    "units_of_measure": {st.id: self.unit_of(st, s.key) for st in stats},
                    "family": {st.id: st.family for st in stats}, "evaluated": self.EVALUATED,
                    "note": note, "rows": rows})

    def build_aggregates(self) -> None:
        DS = self.DS
        G = {str(int(c)): (self.units.dept_code == c).to_numpy() for c in sorted(self.units.dept_code.unique())}
        G["BO"] = np.ones(self.N, bool)
        for i, d in DS.items():
            a, s = self.aggs[i], d.series
            stats = d.stats()
            zones = []
            for z, zr in a.groupby("zone", sort=False):
                zr = zr.sort_values("year")
                zones.append({"zone": z, "level": zr.level.iloc[0], "name": zr.name.iloc[0], "units": int(G[z].sum()),
                              "values": {st.id: [num(x, self.digits(st)) for x in zr[d.col(st)]] for st in stats},
                              "parts": zone_parts(zr)})
            doc = {"dataset": i, "version": d.version, "years": self.YEARS, "statistics": [st.id for st in stats],
                   "columns": {st.id: d.col(st) for st in stats},
                   "units_of_measure": {st.id: self.unit_of(st, s.key) for st in stats},
                   "rule": "Each value is the statistic over all the member pixels of the zone, computed directly: Bolivia's median "
                           "land pixel is the median of all of Bolivia's land pixels, not the median of the units' medians. For the "
                           "plain and PW means this equals the average of the units weighted by n_px and by pop_wp_2024 (DATA_GUIDE §7.5).",
                   "zones": zones, "source": url(f"data/{i}/data/aggregates.csv"), "cite": self.meta["datasets"][i]["cite"]}
            doc["parts_rule"] = PARTS_RULE
            if d.rh:
                era1 = np.array([y <= s.era1[1] for y in self.YEARS])
                env = {}
                for st_id, (rule, wcol) in ADDITIVE.items():
                    st = self.STATS[st_id]
                    c3 = self.cube(i, d.col(st))
                    sd = self.cube(i, f"link_sd_{st.family}")
                    for b, sgn in (("lo", -1), ("hi", 1)):
                        cb = np.where(era1[None, :], c3 * np.exp(sgn * Z * sd), c3)
                        for z, rows in G.items():
                            v = combine(rule, cb, self.W[s.key][wcol] if wcol else None, rows)
                            env.setdefault(z, {}).setdefault(st_id, {})[b] = [num(x, self.digits(st)) for x in v]
                doc["envelope"] = {"statistics": list(ADDITIVE), "zones": env,
                                   "note": "Era 1: every unit at the end of its 95 % interval, combined by the zone's rule (a weighted "
                                           "mean, a total, or light per person). An envelope, wider than a 95 % interval of the "
                                           "aggregate; for that interval add link_common_sd_<family> of each fifth in full (DATA_GUIDE §8.1)."}
            self.w(f"datasets/{i}/aggregates.json", doc)

    def build_units(self) -> None:
        DS, U = self.DS, self.units
        ulist = [{"geo_id": u.geo_id, "ine_mun_id": u.ine_mun_id, "name": u.mun_name, "name_ascii": u.mun_name_ascii, "dept": u.dept,
                  "dept_code": int(u.dept_code), "unit_type": u.unit_type, "area_km2": num(u.area_geod_km2, 5), "province": u.prov_id,
                  "fifth": int(u.fifth), "api": url(f"{API}units/{u.geo_id}.json"), "page": url(f"municipality/{u.ine_mun_id}/")}
                 for u in U.itertuples()]
        self.ulist = ulist
        self.w("units.json", {"version": self.VERSION, "n": self.N,
                              "note": "fifth: the common fifth of brightness (1 = darkest), quintiles of the PW mean (ntl_pw) of "
                                      "viirs-like-original over 2009-2011, the same in all four datasets",
                              "units": ulist})
        census, assets, atlas, profile = self.ctx["census"], self.ctx["assets"], self.ctx["atlas"], self.ctx["ATLAS_PROFILE"]
        ameta = atlas.drop_duplicates("indicator").set_index("indicator")
        cubes = {i: {st.id: self.cube(i, d.col(st)) for st in d.stats()} for i, d in DS.items()}
        heads = {i: {h: (self.cube(i, f"{d.col(h)}_lo"), self.cube(i, f"{d.col(h)}_hi")) for h in self.EVALUATED} for i, d in DS.items() if d.rh}
        dark = {i: {f: self.cube(i, f"flag_rh_dark_{f}") for f in self.HEADLINE} for i, d in DS.items() if d.rh}
        first = {i: self.panels[i][self.panels[i].year == self.YEARS[0]].reset_index(drop=True) for i, d in DS.items() if d.rh}
        anoms = {}
        for i, d in DS.items():
            a = pd.read_csv(d.folder / "validation" / "anomalies.csv", dtype={"geo_id": str, "ine_mun_id": str, "window": str})
            anoms[i] = {g: x for g, x in a.groupby("geo_id")}
        ends = {s: ((1993 if 1992 in ser.partial_years else ser.era1[0], ser.seam[0]), (ser.seam[1], ser.era2[1])) for s, ser in self.SERIES.items()}
        for k, (u, ul) in enumerate(zip(U.itertuples(), ulist)):
            g = u.geo_id
            dsv = {}
            for i, d in DS.items():
                e = {"title": d.title, "unit": d.series.unit,
                     "statistics": {st.id: [num(x, self.digits(st)) for x in cubes[i][st.id][k]] for st in d.stats()}}
                if d.rh:
                    L = first[i].iloc[k]
                    e["interval"] = {"rule": "era 1: value x exp(-/+1.96 link.<family>.sd); era 2: lo = hi = value",
                                     **{h: {"lo": [num(x) for x in heads[i][h][0][k]], "hi": [num(x) for x in heads[i][h][1][k]]}
                                        for h in self.EVALUATED}}
                    e["link"] = {f: {"ln": num(L[f"link_ln_{f}"]), "sd": num(L[f"link_sd_{f}"]), "common_sd": num(L[f"link_common_sd_{f}"]),
                                     "identified": int(L[f"link_identified_{f}"])} for f in self.HEADLINE}
                    e["dark"] = {f: [int(x) for x in dark[i][f][k]] for f in self.HEADLINE}
                rows = anoms[i].get(g)
                e["anomalies"] = {h: ([] if rows is None else [
                    {"year": int(x.year), "window": str(x.window), "type": x.anomaly_type, "score": num(x.score, 3), "effect": num(x.effect, 3),
                     "tags": "" if pd.isna(x.context_tag) else x.context_tag, "corroboration": int(x.corroboration)}
                    for x in rows[rows.statistic == h].sort_values(["year", "window"]).itertuples()]) for h in self.EVALUATED}
                dsv[i] = e
            cz = census[census.geo_id == g].sort_values("census_year")
            az = assets[assets.geo_id == g].sort_values("census_year")
            tz = atlas[(atlas.geo_id == g) & atlas.indicator.isin(profile)]
            cav = ["Change is valid within an era only: VIIRS-like 1992-2011 | 2012-2024, DMSP-like 1992-2013 | 2014-2024. "
                   "Across the seam, use a reharmonized dataset (statistics that scale with light only) and its interval.",
                   CAVEATS["partial"], CAVEATS["untested"]]
            for i in ("dmsp-like-original", "viirs-like-original"):
                z = int(np.sum(cubes[i]["ntl_mean"][k] == 0))
                if z:
                    cav.append(f"ntl_mean is 0 (dark) in {z} of 33 years in {i}.")
            for i in first:
                for f in self.HEADLINE:
                    if not int(first[i].iloc[k][f"link_identified_{f}"]):
                        cav.append(f"{i}: the unit's own {f} link could not be measured; it is a prior from similar units (wide interval).")
            self.w(f"units/{g}.json", {
                "unit": {kk: v for kk, v in ul.items() if kk != "api"}, "version": self.VERSION, "years": self.YEARS,
                "eras": {s: self.era_list(s) for s in self.SERIES},
                "within_era_endpoints": {s: [list(a) for a in e] for s, e in ends.items()},
                "datasets": dsv,
                "monthly": {i: url(f"{API}datasets/{i}/units/{g}.json") for i in self.monthly["ids"]},
                "statistics": url(f"{API}statistics.json"),
                "census": [{"year": int(x.census_year), "population": num(x.pop_census, 7), "electrification_rate": num(x.elec_rate),
                            "grid_electrification_rate": num(x.elec_grid_rate)} for x in cz.itertuples()],
                "census_assets": [{"year": int(x.census_year), "asset_index": num(x.asset_index), "electricity": num(x.electricity),
                                   "internet": num(x.internet), "fridge": num(x.fridge), "tv": num(x.tv)} for x in az.itertuples()],
                "sdsn_atlas": {kk: {"title": ameta.at[kk, "title"], "values": {str(int(x.atlas_year)): num(x.value) for x in tz[tz.indicator == kk].itertuples()}}
                               for kk in profile},
                "caveats": cav, "how_to_cite": CITE_RULE,
            })

    def build_findings(self) -> None:
        F = json.loads((self.ROOT / "pipelines" / "docs" / "results" / "findings.json").read_text())
        for x in F["findings"]:
            x["source_urls"] = [source_url(p, self.published) for p in x["sources"]]
            for n in x.get("numbers", []):
                if n.get("source"):
                    n["source_url"] = source_url(n["source"], self.published)
            x["series"] = [{"label": lab, "dataset": lab.split("/")[0], "statistic": lab.split("/")[1],
                            "evaluated": lab.split("/")[1] in self.EVALUATED} for lab in x["datasets"]]
        F["page"], F["markdown"] = url("findings/"), url("findings/index.md")
        F["how_to_cite"] = CITE_RULE
        self.w("findings.json", F)

    def build_evaluation(self) -> None:
        EVAL = self.EVAL
        crit = criteria_table((EVAL / "CRITERIA.md").read_text(encoding="utf-8"))
        self.criteria = crit
        head = (EVAL / "criteria.yaml").read_text().split("\ndatasets:", 1)[0]
        score = pd.read_csv(EVAL / "scorecard.csv", dtype=str).fillna("")
        recs = []
        for k, r in self.rec.items():
            p, scope = k.split(":")
            ch = r.get("choice")
            det = r["detail"]
            recs.append({"purpose": PURPOSE[p], "scope": "all eight" if scope == "overall" else scope, "choice": ch,
                         "dataset": ch.split("/")[0] if ch else None, "statistic": ch.split("/")[1] if ch else None,
                         "reason": det.get("reason"), "failed": det.get("failed"), "trail": det.get("trail"),
                         "holm_adjusted_p": det.get("holm_adjusted_p")})
        relabel = self.ctx["relabel"]
        self.w("evaluation.json", {
            "version": self.VERSION, "frozen": re.search(r"^frozen:\s*(\S+)", head, re.M).group(1),
            "seed": int(re.search(r"^seed:\s*(\d+)", head, re.M).group(1)),
            "amendment": {"id": 1, "date": "2026-12-05", "label_format": "<dataset>/<statistic>",
                          "series": [r["label"] for r in relabel.values()],
                          "frozen_labels": {r["label"]: k for k, r in relabel.items()},
                          "columns": {r["label"]: r["column"] for r in relabel.values()},
                          "not_evaluated": "every other statistic of the four datasets",
                          "url": url("data/evaluation/amendments/2026-12-05.yaml")},
            "criteria": crit, "recommendation": recs,
            "scorecard": [{"series": r.dataset, "dataset": r.dataset.split("/")[0], "statistic": r.dataset.split("/")[1],
                           "criterion": r.criterion, "metric": r.statistic,
                           "value": (None if r.value == "" else True if r.value == "True" else False if r.value == "False" else num(float(r.value)))}
                          for r in score.itertuples()],
            "scorecard_note": "metric: the criterion's own quantity (scorecard.csv's column 'statistic'); statistic: the 2.0 statistic of the series.",
            "results": self.ev,
            "documents": {"criteria": url("docs/evaluation/criteria/"), "recommendation": url("docs/evaluation/recommendation/"),
                          "scorecard": url("docs/evaluation/scorecard/"), "page": url("evaluation/"),
                          "files": url("data/shared/") + "#evaluation"},
        })

    def endpoints(self) -> list[tuple[str, str]]:
        return [
            ("index.json", "This index."), ("openapi.json", "OpenAPI 3.1 description of this API."),
            ("datasets.json", "The four datasets, one line each, with what each is recommended for."),
            ("statistics.json", f"The {len(self.STATS)} statistics: family, kind (and, for the inequality statistics, view), unit, "
                                "which datasets carry them (and under which column), how the reharmonized datasets treat them, "
                                "definition, evaluated or not."),
            ("datasets/{id}.json", "One dataset: series, eras and seam, its statistics with their columns and units, recommended "
                                   "uses, evaluation results, limitations, caveats, files, documents, citation."),
            ("datasets/{id}/years/{year}.json", "One cross-section: the 343 units x every statistic of the dataset in one year, the "
                                                "rank of the two evaluated statistics, and (reharmonized, era 1) what the 95 % "
                                                "interval of any scaled statistic needs."),
            ("datasets/{id}/aggregates.json", "The 9 departments and Bolivia x 33 years x every statistic of the dataset, and the "
                                              "parts within and between units of each view's Theil T and MLD of the lit."),
            ("units.json", "The 343 units: geo_id, INE code, name, department, type, area, fifth."),
            ("units/{geo_id}.json", "One unit: every statistic in the four datasets, the links, anomaly flags of the evaluated "
                                    "statistics, census and atlas benchmarks, caveats."),
            ("findings.json", "The main findings, each number with its source."),
            ("evaluation.json", "The frozen criteria, amendment 1, the recommendation by purpose and its trail, the scorecard and "
                                "every evaluated series' results."),
        ] + self.monthly["endpoints"]

    def build_index(self) -> None:
        DS, ep = self.DS, self.endpoints()
        self.w("index.json", {
            "name": "NTL4Bolivia API", "version": self.VERSION, "base": url(API),
            "description": "Night lights for Bolivia's 343 municipalities and indigenous territories, 1992-2024, in four annual "
                           "datasets (VIIRS-like and DMSP-like, each original and reharmonized) and, since 2.1, two monthly datasets "
                           "(VIIRS-like monthly, original and reharmonized, April 1992 to December 2024), each with many zonal "
                           "statistics per unit and year or month; since 2.2 they include inequality statistics inside each "
                           "unit (INEQUALITY.md). Two statistics of each annual dataset, the plain mean (ntl_mean) "
                           "and the population-weighted mean (ntl_pw), were evaluated on common, pre-registered criteria; the "
                           "monthly datasets were judged at the seam only (amendment 2). Static JSON; no key.",
            "license": "CC BY 4.0 (data, documents and code).",
            "doi": f"https://doi.org/{self.REG.DOI}",
            "how_to_cite": CITE_RULE,
            "datasets": list(DS), "monthly_datasets": self.monthly["ids"],
            "default": {"dataset": "viirs-like-original", "statistic": self.REG.DEFAULT_STAT},
            "statistics": len(self.STATS), "evaluated": self.EVALUATED,
            "endpoints": [{"path": p, "url": url(API + p), "description": t} for p, t in ep],
            "rules": [f"Name the dataset, the statistic and its version with every number (every dataset is version {self.VERSION}).",
                      "Only ntl_mean and ntl_pw were evaluated; every other statistic is descriptive: say 'not evaluated'.",
                      "Compute change within an era only. Across the seam, use a reharmonized dataset (statistics that scale with "
                      "light) and report its 95 % interval; counts and lit shares cannot be reharmonized "
                      f"({NOT_SCALED}), and no link fixes the inequality statistics.",
                      "The inequality statistics describe light, not income; read the people and light-per-person indices with "
                      "pop_share_lit (where many people live in dark pixels they mostly measure who has light).",
                      "VIIRS-like 1992 and 2012 are partial years (April-December).",
                      "Zeros are real darkness, common in DMSP-like; say how many units a log growth rate uses.",
                      "Monthly datasets: compare a month with the same calendar month (seasons); the seam is 2012-03 | 2012-04; "
                      "flag_obs_gap (clouds), flag_fire (fires), flag_repeat_months and flag_viirs_2012 mark months to treat with "
                      "care; the months do not average to the annual dataset."],
            "also": {"llms_txt": url("llms.txt"), "llms_full_txt": url("llms-full.txt"), "findings": url("findings/"),
                     "ai_page": url("ai/"), "data_catalog": url("data/catalog.json"),
                     "mcp_server": {"page": url("ai/"), "wheel": url(f"mcp/ntl4bolivia_mcp-{self.mcp}-py3-none-any.whl"),
                                    "tools": url("mcp/tools.json")}},
            "v1": {"status": "retired: /api/v1/ serves notices", "map": {k: f"{v['dataset']}/{v['stat']}" for k, v in self.ctx["V1"].items()},
                   "release": RELEASE_V1},
            "cite": {**{i: self.meta["datasets"][i]["cite"] for i in DS},
                     **{i: self.ctx["mmeta"]["datasets"][i]["cite"] for i in self.monthly["ids"]}},
        })
        self.w("openapi.json", openapi(ep, list(DS), list(self.STATS), self.YEARS, self.VERSION, self.monthly["ids"], self.monthly["periods"]))
        rows = "".join(f'<li><a href="{p}">{p}</a>: {t}</li>' for p, t in ep if "{" not in p)
        rows += "".join(f"<li><code>{p}</code>: {t}</li>" for p, t in ep if "{" in p)
        (self.out / "index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>NTL4Bolivia API {self.VERSION}</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><link rel="alternate" type="application/json" href="index.json"></head>
<body style="font:16px/1.5 system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem">
<h1>NTL4Bolivia API {self.VERSION}</h1><p>Static JSON files: plain GET, no key, CORS open. Four annual and two monthly datasets,
each with many statistics; name the dataset, the statistic and the version with every number. Start with <a href="index.json">index.json</a>;
the paths are described in <a href="openapi.json">openapi.json</a>. More: <a href="{url('ai/')}">AI &amp; LLMs</a>.</p><ul>{rows}</ul></body></html>
""", encoding="utf-8")


def openapi(endpoints, ids, stats, years, version, mids=(), periods=()) -> dict:
    p_id = {"name": "id", "in": "path", "required": True, "schema": {"$ref": "#/components/schemas/DatasetId"}, "description": "Dataset id"}
    p_mid = {"name": "monthly_id", "in": "path", "required": True, "schema": {"$ref": "#/components/schemas/MonthlyDatasetId"},
             "description": "Monthly dataset id (2.1)"}
    p_year = {"name": "year", "in": "path", "required": True, "schema": {"$ref": "#/components/schemas/Year"}}
    p_geo = {"name": "geo_id", "in": "path", "required": True, "schema": {"$ref": "#/components/schemas/GeoId"},
             "description": "Unit key, e.g. BO-04-17-02 for El Alto (see units.json; INE codes map to geo_id there)"}
    num_or_null = {"type": ["number", "null"]}
    schemas = {
        "DatasetId": {"type": "string", "enum": ids},
        "StatisticId": {"type": "string", "enum": stats, "description": "A zonal statistic (statistics.json); not every dataset carries every statistic"},
        "Year": {"type": "integer", "enum": years},
        "MonthlyDatasetId": {"type": "string", "enum": list(mids)},
        "Period": {"type": "string", "pattern": "^\\d{4}-\\d{2}$", "description": f"A month, YYYY-MM, {periods[0]} to {periods[-1]}" if periods else "A month, YYYY-MM"},
        "MonthlyUnit": {"type": "object", "properties": {
            "unit": {"type": "object"}, "dataset": {"$ref": "#/components/schemas/MonthlyDatasetId"},
            "periods": {"type": "array", "items": {"$ref": "#/components/schemas/Period"}},
            "statistics": {"type": "object", "description": "ntl_mean and ntl_pw, one value per period",
                           "additionalProperties": {"type": "array", "items": num_or_null}},
            "flags": {"type": "object", "description": "flag -> indices into periods where it is 1",
                      "additionalProperties": {"type": "array", "items": {"type": "integer"}}},
            "shares": {"type": "object", "additionalProperties": {"type": "array", "items": num_or_null}},
            "interval": {"type": "object"}, "link": {"type": "object"}}},
        "MonthlyAggregates": {"type": "object", "properties": {
            "dataset": {"$ref": "#/components/schemas/MonthlyDatasetId"},
            "periods": {"type": "array", "items": {"$ref": "#/components/schemas/Period"}},
            "zones": {"type": "array", "items": {"type": "object"}}}},
        "GeoId": {"type": "string", "pattern": "^BO-\\d{2}-\\d{2}-\\d{2}$"},
        "Statistic": {"type": "object", "properties": {
            "id": {"$ref": "#/components/schemas/StatisticId"}, "label": {"type": "string"}, "definition": {"type": "string"},
            "family": {"type": "string", "enum": ["mean", "pw"]}, "kind": {"type": "string", "enum": ["level", "spread", "extent", "size", "inequality"]},
            "view": {"type": "string", "enum": ["ntl", "ntl_pw", "ntl_lpp", "nldi", "spatial", "lpp", "settle"],
                     "description": "Inequality statistics and the CV and Gini: the view (statistics.json 'views')"},
            "unit": {"type": "string"}, "units": {"type": "object", "additionalProperties": {"type": "string"}},
            "scale": {"type": "string", "enum": ["log", "linear"]}, "evaluated": {"type": "boolean"}, "menu": {"type": "boolean"},
            "reharmonized": {"type": "string", "enum": ["scaled", "unchanged", "recomputed", "original only"]},
            "datasets": {"type": "object", "description": "dataset id -> column in its data/panel.csv",
                         "additionalProperties": {"type": "string"}}}},
        "YearFile": {"type": "object", "properties": {
            "dataset": {"$ref": "#/components/schemas/DatasetId"}, "year": {"$ref": "#/components/schemas/Year"},
            "era": {"type": "integer"}, "fields": {"type": "array", "items": {"type": "string"},
                                                   "description": "Names of the entries of each row: geo_id, ine_mun_id, name, dept, fifth, then the statistics, rank_ntl_mean, rank_ntl_pw (and, reharmonized, the headlines' lo/hi, dark flags and in era 1 link_sd_mean, link_sd_pw)"},
            "columns": {"type": "object", "description": "field -> column of data/panel.csv"},
            "rows": {"type": "array", "items": {"type": "array", "items": {"type": ["string", "number", "integer", "null"]}}}}},
        "Aggregates": {"type": "object", "properties": {
            "dataset": {"$ref": "#/components/schemas/DatasetId"}, "years": {"type": "array", "items": {"type": "integer"}},
            "zones": {"type": "array", "items": {"type": "object", "properties": {
                "zone": {"type": "string", "description": "department INE code 1-9, or BO"}, "level": {"type": "string"},
                "name": {"type": "string"}, "values": {"type": "object", "additionalProperties": {"type": "array", "items": num_or_null}},
                "parts": {"type": "object", "description": "decomposition -> {within, between}: one value per year",
                          "additionalProperties": {"type": "object", "properties": {
                              "within": {"type": "array", "items": num_or_null}, "between": {"type": "array", "items": num_or_null}}}}}}},
            "parts_rule": {"type": "string"}}},
        "Unit": {"type": "object", "properties": {
            "unit": {"type": "object"}, "years": {"type": "array", "items": {"type": "integer"}},
            "datasets": {"type": "object", "additionalProperties": {"type": "object", "properties": {
                "statistics": {"type": "object", "additionalProperties": {"type": "array", "items": num_or_null}},
                "interval": {"type": "object"}, "link": {"type": "object"}, "anomalies": {"type": "object"}}}}}},
    }
    resp = {"datasets/{id}/years/{year}.json": "YearFile", "datasets/{id}/aggregates.json": "Aggregates", "units/{geo_id}.json": "Unit",
            "datasets/{monthly_id}/aggregates.json": "MonthlyAggregates", "datasets/{monthly_id}/units/{geo_id}.json": "MonthlyUnit"}
    paths = {}
    for p, t in endpoints:
        params = ([p_id] if "{id}" in p else []) + ([p_mid] if "{monthly_id}" in p else []) + ([p_year] if "{year}" in p else []) \
            + ([p_geo] if "{geo_id}" in p else [])
        op = p.replace(".json", "").replace("/", "_").replace("{", "").replace("}", "")
        schema = {"$ref": f"#/components/schemas/{resp[p]}"} if p in resp else {"type": "object"}
        if p == "statistics.json":
            schema = {"type": "object", "properties": {"statistics": {"type": "array", "items": {"$ref": "#/components/schemas/Statistic"}}}}
        paths["/" + p] = {"get": {"operationId": f"get_{op}", "summary": t, "parameters": params,
                                  "responses": {"200": {"description": "JSON", "content": {"application/json": {"schema": schema}}},
                                                "404": {"description": "No such dataset, unit or year"}}}}
    return {"openapi": "3.1.0",
            "info": {"title": "NTL4Bolivia API", "version": version,
                     "description": "Static, read-only JSON files of the NTL4Bolivia website. Every path is a plain GET. " + CITE_RULE,
                     "license": {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"}},
            "servers": [{"url": url("api/v2")}], "paths": paths, "components": {"schemas": schemas}}


# ================================================================================================ v1: notices
def notice_texts(V1: dict, wheel: str, V: str) -> dict:
    """The notice in its forms. `id` is read by a 1.0 server as the only dataset id, so it appears in every error about a
    dataset ('unknown dataset X; one of: <id>'); it must hold no '#', '?' or '%' (it can end up in a URL path) and no
    path segment over 200 bytes (it can end up in a cache path)."""
    pairs = "; ".join(f"{k} is {v['dataset']}/{v['stat']}" for k, v in V1.items())
    id_ = (f"none - NTL4Bolivia 1.0 is retired. This website now serves NTL4Bolivia {V}, which this 1.0 MCP server cannot read. "
           f"To upgrade, change the server's command to: uvx --from {wheel} ntl4bolivia-mcp "
           f"(setup: {url('ai/')}); or use the JSON API at {url('api/v2/index.json')}. In 2.0 each 1.0 dataset is one "
           f"statistic of one of four datasets, written dataset/statistic: {pairs}. The 1.0 data stay in the GitHub "
           f"release v1.0: {RELEASE_V1}")
    short = (f"NTL4Bolivia 1.0 is retired: this website now serves NTL4Bolivia {V} (four annual and two monthly datasets, each with many statistics). "
             f"A 1.0 client cannot read it. MCP server: install {V} (uvx --from {wheel} ntl4bolivia-mcp; setup: {url('ai/')}). "
             f"JSON API: {url('api/v2/index.json')}. The 1.0 data: the GitHub release v1.0, {RELEASE_V1}.")
    bad = [s for s in id_.split("/") if len(s.encode()) > 200] + [c for c in "#?%" if c in id_]
    if bad:
        raise SystemExit(f"api v1: the notice id has a path segment over 200 bytes or a reserved character: {bad[:1]}")
    return {"id": id_, "short": short, "pairs": pairs}


def build_v1(out: Path, ctx: dict, sizes: dict, v2: V2) -> None:
    V1, DS, YEARS, units = ctx["V1"], ctx["DS"], ctx["YEARS"], ctx["units"]
    wheel = url(f"mcp/ntl4bolivia_mcp-{v2.mcp}-py3-none-any.whl")
    nt = notice_texts(V1, wheel, ctx["VERSION"])
    V = ctx["VERSION"]
    NOTICE = nt["short"]

    def w(rel: str, obj) -> None:
        key = "v1/" + re.sub(r"(years/)\d{4}", r"\1*", re.sub(r"datasets/[a-z-]+(/|\.json)", r"datasets/*\1",
                                                               re.sub(r"units/BO-[\d-]+\.json", "units/*", rel)))
        sizes[key] = sizes.get(key, 0) + jwrite(obj, out / rel)

    def moved(k: str) -> dict:
        v = V1[k]
        return {"dataset": v["dataset"], "statistic": v["stat"], "column": v["column"], "family": v["family"],
                "series": f"{v['dataset']}/{v['stat']}", "api": url(f"{API}datasets/{v['dataset']}.json"),
                "data": url(f"data/{v['dataset']}/data/panel.csv")}

    upgrade = {"mcp_server": {"command": f"uvx --from {wheel} ntl4bolivia-mcp", "setup": url("ai/"), "tools": url("mcp/tools.json")},
               "api_v2": url("api/v2/index.json"), "release_v1": RELEASE_V1}
    entry = {"id": nt["id"], "title": f"NTL4Bolivia 1.0 is retired; this website serves NTL4Bolivia {V}", "notice": NOTICE,
             "version": ctx["VERSION"], "moved": {k: moved(k) for k in V1}, "upgrade": upgrade}
    w("datasets.json", {"version": "1.0 (retired)", "notice": NOTICE, "datasets": [entry], "moved": entry["moved"], "upgrade": upgrade})
    for k in V1:
        m = moved(k)
        spec = (f"The 1.0 dataset {k} is the statistic {m['statistic']} (column {m['column']}) of the 2.0 dataset {m['dataset']}. ")
        w(f"datasets/{k}.json", {"id": k, "version": "1.0 (retired)", "notice": spec + NOTICE, "moved_to": m, "upgrade": upgrade})
        w(f"datasets/{k}/departments.json", {"id": k, "notice": spec + NOTICE, "moved_to": url(f"{API}datasets/{m['dataset']}/aggregates.json"),
                                             "statistic": m["statistic"], "upgrade": upgrade})
        for y in YEARS:
            w(f"datasets/{k}/years/{y}.json", {"id": k, "year": y, "notice": spec + NOTICE, "statistic": m["statistic"],
                                               "moved_to": url(f"{API}datasets/{m['dataset']}/years/{y}.json"), "upgrade": upgrade})
    short_unit = f"NOTICE: this website now serves NTL4Bolivia {V}, which this 1.0 server cannot read; call list_datasets to see how to upgrade"
    ul = [{"geo_id": u.geo_id, "ine_mun_id": u.ine_mun_id, "name": u.mun_name, "name_ascii": u.mun_name_ascii, "dept": u.dept,
           "dept_code": int(u.dept_code), "unit_type": f"{u.unit_type} ({short_unit})", "area_km2": num(u.area_geod_km2, 5),
           "province": u.prov_id, "fifth": int(u.fifth), "api": url(f"{API}units/{u.geo_id}.json"), "page": url(f"municipality/{u.ine_mun_id}/")}
          for u in units.itertuples()]
    w("units.json", {"version": "1.0 (retired)", "notice": NOTICE, "n": len(ul), "moved_to": url(f"{API}units.json"),
                     "note": "The units and their keys did not change in 2.0; unit_type carries the notice for 1.0 clients.", "units": ul})
    for u in units.itertuples():
        w(f"units/{u.geo_id}.json", {"unit": {"geo_id": u.geo_id, "ine_mun_id": u.ine_mun_id, "name": u.mun_name, "dept": u.dept},
                                     "notice": NOTICE, "moved_to": url(f"{API}units/{u.geo_id}.json"), "upgrade": upgrade})
    topics = [("evaluation", "Which dataset for what"), ("light", "What the light shows"), ("problems", "Problems found in the data"),
              ("methods", "Methods in brief")]
    findings_v1 = f"{REPO_URL}/blob/v1.0/FINDINGS.md"
    w("findings.json", {
        "version": "1.0 (retired)", "notice": NOTICE, "moved_to": url(f"{API}findings.json"),
        "topics": [{"id": t, "title": title, "lead": NOTICE} for t, title in topics],
        "findings": [{"id": f"NOTICE-{t}", "topic": t, "title": f"NTL4Bolivia 1.0 is retired; this website serves NTL4Bolivia {V}",
                      "statement": NOTICE + f" The 2.0 findings: {url('findings/')}; the 1.0 findings: {findings_v1}.",
                      "caveats": [f"In 2.0 each 1.0 dataset is one statistic of one of four datasets: {nt['pairs']}."],
                      "datasets": [], "source_urls": [url(f"{API}findings.json"), findings_v1]} for t, _ in topics],
        "page": findings_v1, "markdown": f"https://raw.githubusercontent.com/quarcs-lab/ntl4bolivia/v1.0/FINDINGS.md"})
    rec2 = {f"{k.split(':')[0]}:{k.split(':')[1]}": r.get("choice") for k, r in v2.rec.items()}
    w("evaluation.json", {
        "version": "1.0 (retired)", "notice": NOTICE, "moved_to": url(f"{API}evaluation.json"),
        "frozen": "2026-12-04", "seed": 20261204, "criteria": v2.criteria,
        "recommendation": [{"purpose": PURPOSE[p], "scope": "NTL4Bolivia 1.0 is retired", "choice": None, "reason": NOTICE,
                            "failed": None, "trail": None,
                            "in_2_0": {k.split(":")[1]: v for k, v in rec2.items() if k.startswith(p + ":")}} for p in PURPOSE],
        "scorecard": [{"dataset": None, "notice": NOTICE, "moved_to": url(f"{API}evaluation.json")}],
        "results": {},
        "documents": {"criteria": url("docs/evaluation/criteria/"), "recommendation": url("docs/evaluation/recommendation/"),
                      "scorecard": url("docs/evaluation/scorecard/"), "page": url("evaluation/")},
        "upgrade": upgrade})
    paths = ["index.json", "openapi.json", "datasets.json", "datasets/{id}.json", "datasets/{id}/years/{year}.json",
             "datasets/{id}/departments.json", "units.json", "units/{geo_id}.json", "findings.json", "evaluation.json"]
    w("index.json", {"name": "NTL4Bolivia API", "version": "1.0 (retired)", "notice": NOTICE, "moved_to": url("api/v2/index.json"),
                     "map": {k: moved(k) for k in V1}, "upgrade": upgrade,
                     "endpoints": [{"path": p, "status": "retired: returns a notice"} for p in paths]})
    w("openapi.json", {"openapi": "3.1.0",
                       "info": {"title": "NTL4Bolivia API (1.0, retired)", "version": "1.0", "description": NOTICE,
                                "license": {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"}},
                       "servers": [{"url": url("api/v1")}],
                       "paths": {"/" + p: {"get": {"operationId": "get_" + re.sub(r"\W+", "_", p.replace(".json", "")).strip("_"),
                                                   "summary": "Retired: returns a notice that points to /api/v2/", "deprecated": True,
                                                   "responses": {"200": {"description": "A notice (JSON)"}}}} for p in paths}})
    rows = "".join(f"<li><code>{k}</code> is the statistic <code>{v['stat']}</code> of <a href=\"{url(f'{API}datasets/{v['dataset']}.json')}\">"
                   f"<code>{v['dataset']}</code></a></li>" for k, v in V1.items())
    (out / "index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>NTL4Bolivia API 1.0 (retired)</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><link rel="alternate" type="application/json" href="index.json"></head>
<body style="font:16px/1.5 system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem">
<h1>NTL4Bolivia API 1.0 is retired</h1><p>This website now serves NTL4Bolivia {V}: four annual and two monthly datasets, each with many statistics.
Use the <a href="{url('api/v2/')}">v2 API</a>; for an AI assistant, install the {V} MCP server
(<code>uvx --from {wheel} ntl4bolivia-mcp</code>; <a href="{url('ai/')}">setup</a>). The 1.0 data are in the
<a href="{RELEASE_V1}">GitHub release v1.0</a>.</p><p>In 2.0 each 1.0 dataset is one statistic of one of four datasets:</p><ul>{rows}</ul></body></html>
""", encoding="utf-8")
