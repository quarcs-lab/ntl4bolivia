"""The NTL4Bolivia MCP server (stdio). Tools in four groups: data lookup, findings and documents, read-only SQL, and
ready-made analyses. Every answer names the dataset, the statistic and the version and carries caveats, sources and a
citation.

Run:  ntl4bolivia-mcp            (or: python -m ntl4bolivia_mcp)
"""
from __future__ import annotations

import functools
import re
import threading
from typing import Annotated, Literal

import duckdb
import httpx
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from . import DATA_VERSION, __version__
from .analysis import NOT_SCALED, AnalysisError, Analyst
from .data import API, TABLES, DataVersionError, Store, fold

INSTRUCTIONS = f"""NTL4Bolivia {DATA_VERSION}: night lights for Bolivia's 343 municipalities and indigenous territories, 1992-2024,
in four datasets: viirs-like-original, viirs-like-reharmonized, dmsp-like-original, dmsp-like-reharmonized. Each carries
many zonal statistics per unit and year (list_statistics): ntl_mean (plain mean over land, the default), ntl_pw
(population-weighted mean), quantiles, totals, spread, lit shares and more. Only ntl_mean and ntl_pw were evaluated.
Rules: name the dataset, the statistic and the version with every number, and say 'not evaluated' for any other
statistic; compute change within one satellite era only (VIIRS-like 1992-2011 | 2012-2024, DMSP-like 1992-2013 |
2014-2024): across the seam, growth() switches a statistic that scales with light to the reharmonized dataset and gives a
95 % interval, and refuses counts, lit shares, the CV and the Gini ({NOT_SCALED}); VIIRS-like 1992 and 2012 are
partial years; zeros are real darkness; cite the dataset. Start with get_findings or get_recommendation for questions
about the project, find_unit for a place, list_statistics for what can be measured, and run_sql (list_tables first) for
anything else."""

mcp = MCPServer("ntl4bolivia", title="NTL4Bolivia night lights", instructions=INSTRUCTIONS, version=__version__,
                website_url="https://quarcs-lab.github.io/ntl4bolivia/ai/")
RO = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
store = Store()
an = Analyst(store)
DOCS = ["readme", "data-guide", "methods", "quality", "claims", "decisions", "changelog", "replication", "primer",
        "exercises", "audit", "license"]
PROJECT_DOCS = {("shared", "readme"): "docs/shared/readme/index.md", ("evaluation", "criteria"): "docs/evaluation/criteria/index.md",
                ("evaluation", "recommendation"): "docs/evaluation/recommendation/index.md",
                ("evaluation", "scorecard"): "docs/evaluation/scorecard/index.md", ("project", "findings"): "findings/index.md"}
DatasetId = Annotated[str, Field(description="Dataset id: viirs-like-original, viirs-like-reharmonized, dmsp-like-original or "
                                             "dmsp-like-reharmonized (see list_datasets)")]
Statistic = Annotated[str, Field(description="Statistic id, e.g. ntl_mean (plain mean, the default), ntl_pw (population-weighted "
                                             "mean), ntl_p90, ntl_sum, share_lit (see list_statistics); only ntl_mean and ntl_pw "
                                             "were evaluated")]
Year = Annotated[int, Field(ge=1992, le=2024)]
UnitRef = Annotated[str, Field(description="geo_id, INE code or exact name")]


def err(e: Exception) -> dict:
    msg = f"missing key {e}" if isinstance(e, KeyError) else str(e)
    return {"error": msg, "version": DATA_VERSION}


def guard(f):
    """Tool errors come back as {'error': ...} so the assistant can correct its call (an exception that escaped would
    reach the client as a bare 'Error executing tool')."""
    @functools.wraps(f)
    def wrap(*a, **k):
        try:
            return f(*a, **k)
        except (AnalysisError, ValueError, KeyError, OSError, DataVersionError, httpx.HTTPError, duckdb.Error) as e:
            return err(e)
    return wrap


# ============================================================================================== data lookup
@mcp.tool(annotations=RO)
@guard
def list_datasets() -> dict:
    """The four datasets: id, title, series, kind, how many statistics, the evaluated ones, and what each is recommended for."""
    D = store.json(API + "datasets.json")
    store.index()
    return {"datasets": D["datasets"], "default": D["default"], "version": DATA_VERSION, "how_to_choose": store.base + "learn/which-dataset/",
            "how_to_cite": D["how_to_cite"], "v1_ids": {k: v["series"] for k, v in D.get("v1", {}).items()}}


@mcp.tool(annotations=RO)
@guard
def list_statistics(dataset: Annotated[str | None, Field(description="A dataset id to list only its statistics (with their columns)")] = None,
                    family: Literal["mean", "pw"] | None = None) -> dict:
    """The zonal statistics: id, label, family (mean = land pixels, pw = people), kind, unit, whether they were evaluated,
    and how the reharmonized datasets treat them (scaled, unchanged, or original only)."""
    S = store.statistics()
    d = store.dataset(dataset) if dataset else None
    cols = {s["id"]: s["column"] for s in d["statistics"]} if d else None
    out = []
    for k, s in S.items():
        if (cols is not None and k not in cols) or (family and s["family"] != family):
            continue
        e = {"id": k, "label": s["label"], "family": s["family"], "kind": s["kind"],
             "unit": s["units"].get(d["series"]) if d else s["units"], "scale": s["scale"], "evaluated": s["evaluated"],
             "reharmonized": s["reharmonized"], "definition": s["definition"]}
        if d:
            e["column"] = cols[k]
        else:
            e["datasets"] = list(s["datasets"])
        out.append(e)
    return {"statistics": out, "n": len(out), **({"dataset": dataset} if dataset else {}), "version": DATA_VERSION,
            "notes": ["Only ntl_mean and ntl_pw were evaluated; every other statistic is descriptive (not evaluated).",
                      "reharmonized: 'scaled' = in the reharmonized datasets as <id>_rh with an era-1 interval; 'unchanged' = a size; "
                      f"'original only' = {NOT_SCALED}, so it cannot be compared across the seam."],
            "sources": [store.base + API + "statistics.json"]}


@mcp.tool(annotations=RO)
@guard
def describe_dataset(dataset: DatasetId) -> dict:
    """One dataset in full: source, eras and seam, its statistics (columns, units, definitions), the interval rule,
    recommended uses, limitations, caveats, evaluation results, files, documents and citation."""
    d = dict(store.dataset(dataset))
    d["statistics"] = [{k: v for k, v in s.items() if k != "definition"} for s in d["statistics"]]
    d.pop("other_columns", None)
    d["evaluation"] = {k: {"series": v["series"], "results_url": v["results_url"], "anomalies": v["anomalies"]} for k, v in d["evaluation"].items()}
    d["note"] = "Definitions: list_statistics(dataset). Full evaluation results: get_scorecard(dataset, statistic)."
    return d


@mcp.tool(annotations=RO)
@guard
def find_unit(query: Annotated[str, Field(description="Part of a name (accents optional), an INE code or a geo_id")],
              max_results: int = 10) -> dict:
    """Search the 343 units. Names shared by several units are listed with their department: pick by geo_id."""
    q = fold(query)
    digits = re.sub(r"\D", "", query)
    out = []
    for u in store.units():
        n = fold(u["name"])
        s = 0
        if query.strip() == u["geo_id"] or (len(digits) >= 5 and u["ine_mun_id"] == digits.zfill(6)):
            s = 100
        elif n == q:
            s = 90
        elif n.startswith(q):
            s = 80
        elif any(w.startswith(q) for w in re.split(r"[\s-]+", n)):
            s = 70
        elif q and q in n:
            s = 50
        elif q and fold(u["dept"]) == q:
            s = 20
        if s:
            out.append((s, u))
    out.sort(key=lambda t: (-t[0], t[1]["name"]))
    return {"query": query, "candidates": [{k: u[k] for k in ("geo_id", "ine_mun_id", "name", "dept", "unit_type", "fifth")}
                                           for _, u in out[:max(1, min(max_results, 50))]], "version": DATA_VERSION}


@mcp.tool(annotations=RO)
@guard
def get_unit(unit: UnitRef, statistic: Statistic = "ntl_mean") -> dict:
    """One unit and one statistic across the four datasets: the last value, the first and last values of each era,
    growth within each era, the rank in the last year, and census benchmarks. Datasets without the statistic say why."""
    return an.unit_summary(unit, statistic)


@mcp.tool(annotations=RO)
@guard
def get_series(unit: UnitRef, dataset: DatasetId, statistic: Statistic = "ntl_mean", start: Year = 1992, end: Year = 2024) -> dict:
    """One unit's yearly values of one statistic in one dataset, with the era of each year and (reharmonized datasets,
    statistics that scale with light) the 95 % interval of the era-1 values."""
    u = an.unit(unit)
    d = store.dataset(dataset)
    st = an.stat(d, statistic)
    rows = store.query("SELECT year, era, value, lo, hi FROM panels WHERE dataset = ? AND statistic = ? AND geo_id = ? "
                       "AND year BETWEEN ? AND ? ORDER BY year", [dataset, statistic, u["geo_id"], start, end])
    for r in rows:
        r["partial_year"] = int(r["year"] in d["partial_years"])
        if r["lo"] is None:
            r.pop("lo")
            r.pop("hi")
    cav = an.caveats_for(d, st, [start, end]) + [
        f"Era 1 and era 2 are different satellites; do not read the step at {d['seam'][0]}-{d['seam'][1]} as growth"
        + (" (the reharmonized values link them; lo and hi carry the link's uncertainty)." if d["kind"] == "reharmonized" else
           " (use growth() for a change across the seam).")]
    return an.envelope({"unit": {k: u[k] for k in ("geo_id", "name", "dept", "fifth")}, "rows": rows}, d, st, cav)


@mcp.tool(annotations=RO)
@guard
def get_cross_section(dataset: DatasetId, year: Year, statistic: Statistic = "ntl_mean", department: str | None = None,
                      top: int | None = None) -> dict:
    """The units in one year for one statistic (optionally one department; optionally only the `top` largest), with
    value, rank and (reharmonized, era 1) the 95 % interval."""
    return an.rank(dataset, year, statistic=statistic, n=top or 343, department=department)


@mcp.tool(annotations=RO)
@guard
def compare_units(units: Annotated[list[str], Field(description="1-20 units (geo_id, INE code or exact name)")],
                  dataset: DatasetId, start: Year, end: Year, statistic: Statistic = "ntl_mean") -> dict:
    """The change of one statistic for several units between two years. Across the seam, a statistic that scales with
    light is computed on the reharmonized dataset with each unit's 95 % interval; counts and shares are refused, with the
    change within each era instead."""
    if not 1 <= len(units) <= 20:
        raise AnalysisError("give 1 to 20 units")
    res = [an.growth(dataset, start, end, statistic=statistic, unit=u) for u in units]
    first = res[0]
    keep = ("dataset", "statistic", "column", "version", "evaluated", "evaluation", "report_as", "unit_of_measure", "sources", "cite")
    out = {"comparisons": [{k: r[k] for k in r if k not in keep + ("caveats", "error")} for r in res]}
    if "error" in first:
        out["error"] = first["error"]
    out.update({k: first[k] for k in keep if k in first})
    out["caveats"] = sorted({c for r in res for c in r["caveats"]})
    return out


# ============================================================================================== findings and documents
@mcp.tool(annotations=RO)
@guard
def get_findings(topic: Literal["evaluation", "light", "problems", "methods"] | None = None) -> dict:
    """The project's main findings (every number re-derived by independent code): which series for what, what the light
    shows within each era, problems found in the data, methods in brief. Each finding names its series as
    <dataset>/<statistic>."""
    F = store.json(API + "findings.json")
    fs = [f for f in F["findings"] if topic is None or f["topic"] == topic]
    return {"topics": F["topics"], "findings": [{k: f[k] for k in ("id", "topic", "title", "statement", "caveats", "datasets", "source_urls")}
                                                for f in fs],
            "version": DATA_VERSION, "sources": [F["page"], store.base + API + "findings.json"],
            "cite": f"NTL4Bolivia {DATA_VERSION} main findings, " + F["page"]}


@mcp.tool(annotations=RO)
@guard
def get_recommendation(purpose: Literal["levels", "growth within an era", "growth across the seam"] | None = None) -> dict:
    """Which series (<dataset>/<statistic>) the common evaluation recommends for each purpose, and the decision trail."""
    ev = store.evaluation()
    recs = [{k: r[k] for k in ("purpose", "scope", "choice", "dataset", "statistic", "reason", "failed", "trail")}
            for r in ev["recommendation"] if purpose is None or r["purpose"].startswith(purpose)]
    return {"recommendation": recs, "frozen": ev["frozen"], "evaluated_series": ev["amendment"]["series"], "version": DATA_VERSION,
            "sources": [ev["documents"]["recommendation"], ev["documents"]["criteria"]],
            "caveats": ["Only ntl_mean and ntl_pw of the four datasets were evaluated (eight series); the recommendation says nothing "
                        "about the other statistics.",
                        "Levels: the eight are statistically tied; the tie-breaker (fewest zeros) decides.",
                        "Across the seam: no series passes the frozen gate."]}


@mcp.tool(annotations=RO)
@guard
def get_scorecard(dataset: Annotated[str | None, Field(description="A dataset id")] = None,
                  statistic: Annotated[Literal["ntl_mean", "ntl_pw"] | None, Field(description="An evaluated statistic")] = None) -> dict:
    """The ten criteria (C1-C10) with their definitions, and the scorecard of the eight evaluated series (or of one
    dataset or one statistic; with both, the series' full results)."""
    ev = store.evaluation()
    if dataset:
        store.dataset(dataset)
    rows = [r for r in ev["scorecard"] if (not dataset or r["dataset"] == dataset) and (not statistic or r["statistic"] == statistic)]
    out = {"criteria": ev["criteria"], "scorecard": rows, "note": ev["scorecard_note"], "version": DATA_VERSION,
           "sources": [ev["documents"]["scorecard"]]}
    if dataset and statistic:
        out["results"] = ev["results"][f"{dataset}/{statistic}"]
    return out


@mcp.tool(annotations=RO)
@guard
def list_documents(dataset: Annotated[str | None, Field(description="A dataset id, or 'shared', 'evaluation' or 'project'")] = None) -> dict:
    """The documents: twelve per dataset (readme, data-guide, methods, quality, ...), the shared files' readme, the
    evaluation's criteria, recommendation and scorecard, and the findings."""
    ids = store.dataset_ids()
    if dataset and dataset not in ids and dataset not in ("shared", "evaluation", "project"):
        store.dataset(dataset)
    docs = []
    for i in ([dataset] if dataset else ids):
        if i in ids:
            docs += [{"dataset": i, "doc": d, "url": store.base + f"docs/{i}/{d}/"} for d in DOCS]
    docs += [{"dataset": a, "doc": b, "url": store.base + p.replace("index.md", "")} for (a, b), p in PROJECT_DOCS.items()
             if not dataset or dataset == a]
    return {"documents": docs, "version": DATA_VERSION}


def doc_path(dataset: str, doc: str) -> str:
    if (dataset, doc) in PROJECT_DOCS:
        return PROJECT_DOCS[(dataset, doc)]
    store.dataset(dataset)
    if doc not in DOCS:
        raise ValueError(f"unknown document '{doc}'; one of: {', '.join(DOCS)}")
    return f"docs/{dataset}/{doc}/index.md"


def sections(md: str) -> list[tuple[str, str]]:
    out, head, buf = [], "", []
    for line in md.splitlines():
        if re.match(r"^#{1,3} ", line):
            if buf:
                out.append((head, "\n".join(buf)))
            head, buf = line.lstrip("# ").strip(), [line]
        else:
            buf.append(line)
    if buf:
        out.append((head, "\n".join(buf)))
    return out


def slug(h: str) -> str:
    s = re.sub(r"[^\w\s-]", "", h.lower().replace("`", ""), flags=re.UNICODE)
    return re.sub(r"\s", "-", s.strip())


@mcp.tool(annotations=RO)
@guard
def read_document(dataset: Annotated[str, Field(description="A dataset id, or 'shared', 'evaluation' or 'project'")],
                  doc: Annotated[str, Field(description="readme, data-guide, methods, quality, ...; criteria, recommendation, scorecard; findings")],
                  section: Annotated[str | None, Field(description="A heading or its number, e.g. '8.1' or 'The seam'")] = None) -> dict:
    """A document as Markdown, whole or one section. Long documents return their table of contents first."""
    p = doc_path(dataset, doc)
    md = store.text(p)
    page = store.base + p.replace("index.md", "")
    secs = sections(md)
    if section:
        f = fold(section)
        hit = [(h, b) for h, b in secs if fold(h).startswith(f) or f in fold(h)]
        if not hit:
            return {"error": f"no section '{section}'", "sections": [h for h, _ in secs if h], "version": DATA_VERSION}
        h, b = hit[0]
        return {"dataset": dataset, "doc": doc, "section": h, "markdown": b, "url": f"{page}#{slug(h)}", "version": DATA_VERSION}
    if len(md) > 40000:
        return {"dataset": dataset, "doc": doc, "note": "Long document: ask for a section.", "sections": [h for h, _ in secs if h],
                "markdown": md[:6000], "url": page, "version": DATA_VERSION}
    return {"dataset": dataset, "doc": doc, "markdown": md, "url": page, "version": DATA_VERSION}


@mcp.tool(annotations=RO)
@guard
def search_documents(query: str, dataset: str | None = None, max_results: int = 8) -> dict:
    """Full-text search of the documents (one dataset's, or all), by section; returns headings, snippets and links."""
    words = [w for w in re.split(r"\W+", fold(query)) if len(w) > 1]
    if not words:
        raise AnalysisError("give a query")
    ids = store.dataset_ids()
    if dataset and dataset not in ids and dataset not in ("shared", "evaluation", "project"):
        store.dataset(dataset)
    targets = [(i, d) for i in ([dataset] if dataset in ids else ids if not dataset else []) for d in DOCS]
    targets += [k for k in PROJECT_DOCS if not dataset or dataset == k[0]]
    hits = []
    for ds, doc in targets:
        p = doc_path(ds, doc)
        try:
            text = store.text(p)
        except FileNotFoundError:
            continue
        for h, b in sections(text):
            t = fold(b)
            score = sum(t.count(w) for w in words) + 3 * sum(fold(h).count(w) for w in words)
            if score and all(w in t for w in words):
                i = t.find(words[0])
                hits.append((score, ds, doc, h, b[max(0, i - 150): i + 250].replace("\n", " "), store.base + p.replace("index.md", "") + f"#{slug(h)}"))
    hits.sort(key=lambda x: -x[0])
    return {"query": query, "results": [{"dataset": d, "doc": doc, "section": h, "snippet": s, "url": u} for _, d, doc, h, s, u in hits[:max(1, min(max_results, 30))]],
            "version": DATA_VERSION}


# ============================================================================================== SQL
@mcp.tool(annotations=RO)
@guard
def list_tables() -> dict:
    """The SQL tables (DuckDB) with their columns and a description of each."""
    out = {}
    for t, desc in TABLES.items():
        cols = store.query(f"DESCRIBE {t}")
        out[t] = {"description": desc, "columns": {c["column_name"]: c["column_type"] for c in cols},
                  "rows": store.query(f"SELECT count(*) AS n FROM {t}")[0]["n"]}
    return {"tables": out, "dialect": "DuckDB SQL", "version": DATA_VERSION,
            "example": "SELECT u.name, p.value FROM panels p JOIN units u USING (geo_id) WHERE p.dataset = 'viirs-like-original' "
                       "AND p.statistic = 'ntl_mean' AND p.year = 2024 ORDER BY p.value DESC LIMIT 10"}


@mcp.tool(annotations=RO)
@guard
def run_sql(query: Annotated[str, Field(description="One read-only DuckDB SELECT (or WITH ... SELECT) statement")],
            max_rows: Annotated[int, Field(ge=1, le=1000)] = 200) -> dict:
    """Run one read-only SQL query on the tables of list_tables. Writes, settings, files and network are refused;
    10-second limit; at most max_rows rows (1000)."""
    stmts = duckdb.extract_statements(query)
    if len(stmts) != 1:
        raise AnalysisError("exactly one statement, please")
    if stmts[0].type != duckdb.StatementType.SELECT:
        raise AnalysisError(f"only SELECT queries are allowed (this is {stmts[0].type.name})")
    cur = store.db.cursor()
    timer = threading.Timer(10.0, cur.interrupt)
    timer.start()
    try:
        cur.execute(query)
        cols = [c[0] for c in cur.description]
        rows = cur.fetchmany(max_rows + 1)
    except duckdb.InterruptException:
        raise AnalysisError("the query took longer than 10 seconds") from None
    except duckdb.Error as e:
        raise AnalysisError(f"SQL error: {e}") from None
    finally:
        timer.cancel()
    return {"columns": cols, "rows": [list(r) for r in rows[:max_rows]], "truncated": len(rows) > max_rows, "version": DATA_VERSION,
            "caveats": ["Name the dataset, the statistic and the version of every number; say 'not evaluated' for any statistic "
                        "other than ntl_mean and ntl_pw.",
                        "Do not compute change across the seam with an original dataset; counts, lit shares, the CV and the Gini "
                        f"cannot be compared across it at all ({NOT_SCALED})."]}


# ============================================================================================== analyses
@mcp.tool(annotations=RO)
@guard
def growth(dataset: DatasetId, start: Year, end: Year, statistic: Statistic = "ntl_mean",
           unit: Annotated[str | None, Field(description="One unit (geo_id, INE code or exact name); omit for an aggregate")] = None,
           department: Annotated[str | None, Field(description="A department for a department aggregate; omit both for Bolivia")] = None) -> dict:
    """The change of one statistic between two years, for one unit or an aggregate (a department, or Bolivia), as a log
    change. Across the seam: a statistic that scales with light is computed on the reharmonized dataset of the same
    series, with a 95 % interval and the evaluation's caveats; a count, share, CV or Gini is refused (a link cannot fix
    it), with the change within each era instead."""
    return an.growth(dataset, start, end, statistic=statistic, unit=unit, department=department)


@mcp.tool(annotations=RO)
@guard
def rank(dataset: DatasetId, year: Year, statistic: Statistic = "ntl_mean", n: int = 10, department: str | None = None,
         order: Literal["desc", "asc"] = "desc",
         start: Annotated[Year | None, Field(description="Set to rank by growth from start to year (within one era)")] = None) -> dict:
    """Rank units by one statistic in one year, or by its growth within one era."""
    return an.rank(dataset, year, statistic=statistic, n=n, department=department, order=order, start=start)


@mcp.tool(annotations=RO)
@guard
def department_summary(dataset: DatasetId, year: Year, statistic: Statistic = "ntl_mean") -> dict:
    """The nine departments and Bolivia in one year for one statistic (each over all its pixels), with the units at 0
    and the unit with the largest value in each department."""
    return an.department_summary(dataset, year, statistic)


@mcp.tool(annotations=RO)
@guard
def correlate_with_benchmark(dataset: DatasetId,
                             benchmark: Literal["elec_rate", "ln_pop_density", "asset_index", "ids"],
                             year: Annotated[int, Field(description="A census year (1992, 2001, 2012, 2024) or an atlas year")],
                             statistic: Statistic = "ntl_mean", within_department: bool = True) -> dict:
    """Rank correlation of a statistic with a census or atlas benchmark across units (within departments by default),
    next to the evaluation's own value for the two evaluated statistics."""
    return an.correlate(dataset, benchmark, year, statistic, within_department)


# ============================================================================================== resources and prompts
@mcp.resource("ntl4bolivia://findings", mime_type="text/markdown")
def findings_resource() -> str:
    """The main findings (FINDINGS.md)."""
    return store.text("findings/index.md")


@mcp.resource("ntl4bolivia://llms-full", mime_type="text/plain")
def llms_full_resource() -> str:
    """Everything in one file: findings, recommendation, scorecard, each dataset's README and caveats."""
    return store.text("llms-full.txt")


@mcp.resource("ntl4bolivia://statistics", mime_type="application/json")
def statistics_resource() -> str:
    """The 37 statistics as JSON (api/v2/statistics.json)."""
    return store.text(API + "statistics.json")


@mcp.resource("ntl4bolivia://docs/{dataset}/{doc}", mime_type="text/markdown")
def doc_resource(dataset: str, doc: str) -> str:
    """A document of a dataset (or of 'shared', 'evaluation', 'project') as Markdown."""
    return store.text(doc_path(dataset, doc))


@mcp.prompt()
def profile_municipality(name: str) -> str:
    """A profile of one municipality across the four datasets."""
    return (f"Write a short profile of the night lights of {name} (Bolivia) with the NTL4Bolivia tools. Use find_unit to get its "
            "geo_id (if the name is shared, ask which department), then get_unit (statistic ntl_mean, then ntl_pw). Report its "
            "level and rank in 2024 in viirs-like-original, its growth within each era in that dataset and in "
            "dmsp-like-original, and, if asked for a change since 1992, use growth() and report the 95 % interval and the "
            "evaluation's caveat. Name the dataset, the statistic and the version with every number, list the caveats, and end "
            "with the citation.")


@mcp.prompt()
def which_dataset(purpose: str) -> str:
    """Advice on which dataset and statistic to use for a purpose."""
    return (f"I want to use NTL4Bolivia night lights for: {purpose}. Call get_recommendation and get_findings('evaluation'), "
            "decide whether this is a level, growth within an era, or growth across the seam, and recommend a dataset and a "
            "statistic with the evaluation's reasons and caveats. Explain the plain mean (ntl_mean) versus the population-weighted "
            "mean (ntl_pw) if it matters; if another statistic fits better (list_statistics), say that it was not evaluated.")


@mcp.prompt()
def explain_for_students(topic: str = "the seam") -> str:
    """An explanation for students, grounded in the project's documents."""
    return (f"Explain '{topic}' in NTL4Bolivia to undergraduate students in plain words, with one concrete number from the data. "
            "Use search_documents and read_document (the PRIMER of each dataset is written for beginners), and get_findings. "
            "Name the dataset and the statistic of every number and link the pages you used.")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
