"""The NTL4Bolivia MCP server (stdio). Tools in four groups: data lookup, findings and documents, read-only SQL, and
ready-made analyses. Every answer names the dataset and version and carries caveats, sources and a citation.

Run:  ntl4bolivia-mcp            (or: python -m ntl4bolivia_mcp)
"""
from __future__ import annotations

import functools
import math
import re
import threading
from typing import Annotated, Literal

import duckdb
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

from . import DATA_VERSION, __version__
from .analysis import AnalysisError, Analyst
from .data import TABLES, Store, fold

INSTRUCTIONS = f"""NTL4Bolivia {DATA_VERSION}: night lights for Bolivia's 343 municipalities and indigenous territories, 1992-2024,
in eight datasets: series (viirs-like, dmsp-like) x kind (original, reharmonized) x weight (mean = plain mean over land,
pw = population-weighted). Ids look like viirs-like-original-mean. Default: viirs-like-original-mean.
Rules: name the dataset and version with every number; compute change within one satellite era only (VIIRS-like
1992-2011 | 2012-2024, DMSP-like 1992-2013 | 2014-2024) - the growth tool switches to a reharmonized dataset and gives a
95 % interval when a span crosses the seam, and no dataset is validated for that use in 1.0; VIIRS-like 1992 and 2012
are partial years; zeros are real darkness; cite the dataset. Start with get_findings or get_recommendation for
questions about the project, find_unit for a place, and run_sql (list_tables first) for anything else."""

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
DatasetId = Annotated[str, Field(description="Dataset id, e.g. viirs-like-original-mean (see list_datasets)")]
Year = Annotated[int, Field(ge=1992, le=2024)]


def err(e: Exception) -> dict:
    return {"error": str(e), "version": DATA_VERSION}


def guard(f):
    """Tool errors come back as {'error': ...} so the assistant can correct its call."""
    @functools.wraps(f)
    def wrap(*a, **k):
        try:
            return f(*a, **k)
        except (AnalysisError, ValueError, FileNotFoundError, KeyError) as e:
            return err(e)
    return wrap


# ============================================================================================== data lookup
@mcp.tool(annotations=RO)
@guard
def list_datasets() -> dict:
    """The eight datasets: id, title, series, kind, weight, measure, unit, and what each is recommended for."""
    return {"datasets": store.datasets(), "default": "viirs-like-original-mean", "version": DATA_VERSION,
            "how_to_choose": store.base + "learn/which-dataset/"}


@mcp.tool(annotations=RO)
@guard
def describe_dataset(dataset: DatasetId) -> dict:
    """One dataset in full: source, eras and seam, columns, recommended uses, limitations, evaluation results, files,
    documents and citation."""
    d = dict(store.dataset(dataset))
    d.pop("variables", None)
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
def get_unit(unit: Annotated[str, Field(description="geo_id, INE code or exact name")]) -> dict:
    """One unit across the eight datasets: first and last values of each era, growth within each era, rank in 2024,
    census benchmarks and caveats."""
    u = an.unit(unit)
    rows = store.query("SELECT dataset, year, value, lo, hi FROM panels WHERE geo_id = ? ORDER BY dataset, year", [u["geo_id"]])
    by: dict[str, dict[int, dict]] = {}
    for r in rows:
        by.setdefault(r["dataset"], {})[r["year"]] = r
    ends = {"viirs-like": [(1993, 2011), (2013, 2024)], "dmsp-like": [(1992, 2013), (2014, 2024)]}
    out = {}
    for d in store.datasets():
        v = by[d["id"]]
        e = {"measure": d["measure"], "unit": d["unit"], "value_2024": v[2024]["value"]}
        for k, (a, b) in enumerate(ends[d["series"]], 1):
            va, vb = v[a]["value"], v[b]["value"]
            e[f"era{k}"] = {"from": a, "to": b, "value_from": va, "value_to": vb,
                            "log_change": (math.log(vb / va) if va and vb and va > 0 and vb > 0 else None)}
        rk = store.query("SELECT count(*) + 1 AS r FROM panels WHERE dataset = ? AND year = 2024 AND value > ?", [d["id"], v[2024]["value"]])
        e["rank_2024"] = rk[0]["r"]
        out[d["id"]] = e
    census = store.query("SELECT year, pop_census, elec_rate FROM census WHERE geo_id = ? ORDER BY year", [u["geo_id"]])
    return {"unit": u, "datasets": out, "census": census, "version": DATA_VERSION,
            "caveats": ["Growth is within one era only (endpoints 1993/2011 and 2013/2024 for VIIRS-like, 1992/2013 and 2014/2024 "
                        "for DMSP-like). For a change across the seam use growth(), which switches to a reharmonized dataset.",
                        "rank_2024: 1 = brightest of 343 (ties share the better rank)."],
            "sources": [store.base + f"municipality/{u['ine_mun_id']}/", store.base + f"api/v1/units/{u['geo_id']}.json"],
            "cite": "Cite the dataset you use: " + store.base + "cite/"}


@mcp.tool(annotations=RO)
@guard
def get_series(unit: Annotated[str, Field(description="geo_id, INE code or exact name")], dataset: DatasetId,
               start: Year = 1992, end: Year = 2024) -> dict:
    """One unit's yearly values in one dataset (with the 95 % interval for reharmonized era-1 years), era and
    partial-year flags."""
    u = an.unit(unit)
    d = store.dataset(dataset)
    rows = store.query("SELECT year, era, partial_year, value, lo, hi, dark FROM panels WHERE dataset = ? AND geo_id = ? "
                       "AND year BETWEEN ? AND ? ORDER BY year", [dataset, u["geo_id"], start, end])
    if d["kind"] == "original":
        for r in rows:
            for k in ("lo", "hi", "dark"):
                r.pop(k)
    return an.envelope({"unit": {k: u[k] for k in ("geo_id", "name", "dept", "fifth")}, "measure": d["measure"], "unit_of_measure": d["unit"],
                        "rows": rows}, dataset, an.caveats_for(d, [start, end])
                       + [f"Era 1 and era 2 are different satellites; do not read the step at {d['seam'][0]}-{d['seam'][1]} as growth."])


@mcp.tool(annotations=RO)
@guard
def get_cross_section(dataset: DatasetId, year: Year, department: str | None = None, top: int | None = None) -> dict:
    """The units in one year (optionally one department; optionally only the `top` brightest), with value, interval
    and rank."""
    return an.rank(dataset, year, n=top or 343, department=department)


@mcp.tool(annotations=RO)
@guard
def compare_units(units: Annotated[list[str], Field(description="2-20 units (geo_id, INE code or exact name)")],
                  dataset: DatasetId, start: Year, end: Year) -> dict:
    """The change of several units between two years. A span across the seam is computed on the reharmonized
    counterpart, with each unit's 95 % interval."""
    if not 1 <= len(units) <= 20:
        raise AnalysisError("give 1 to 20 units")
    res = [an.growth(dataset, start, end, unit=u) for u in units]
    first = res[0]
    return {"comparisons": [{k: r[k] for k in r if k not in ("cite", "sources", "version", "caveats")} for r in res],
            "dataset": first["dataset"], "version": DATA_VERSION,
            "caveats": sorted({c for r in res for c in r["caveats"]}), "sources": first["sources"], "cite": first["cite"]}


# ============================================================================================== findings and documents
@mcp.tool(annotations=RO)
@guard
def get_findings(topic: Literal["evaluation", "light", "problems", "methods"] | None = None) -> dict:
    """The project's main findings (every number re-derived by independent code): which dataset for what, what the
    light shows within each era, problems found in the data, methods in brief."""
    F = store.json("api/v1/findings.json")
    fs = [f for f in F["findings"] if topic is None or f["topic"] == topic]
    return {"topics": F["topics"], "findings": [{k: f[k] for k in ("id", "topic", "title", "statement", "caveats", "datasets", "source_urls")}
                                                for f in fs],
            "version": DATA_VERSION, "sources": [F["page"], store.base + "api/v1/findings.json"],
            "cite": "NTL4Bolivia 1.0 main findings, " + F["page"]}


@mcp.tool(annotations=RO)
@guard
def get_recommendation(purpose: Literal["levels", "growth within an era", "growth across the seam"] | None = None) -> dict:
    """Which dataset the common evaluation recommends for each purpose, and the decision trail."""
    ev = store.json("api/v1/evaluation.json")
    recs = [r for r in ev["recommendation"] if purpose is None or r["purpose"].startswith(purpose)]
    return {"recommendation": recs, "frozen": ev["frozen"], "version": DATA_VERSION, "sources": [ev["documents"]["recommendation"], ev["documents"]["criteria"]],
            "caveats": ["Levels: the eight are statistically tied; the tie-breaker (fewest zeros) decides.",
                        "Across the seam: no dataset passes the frozen gate in version 1.0."]}


@mcp.tool(annotations=RO)
@guard
def get_scorecard(dataset: DatasetId | None = None) -> dict:
    """The ten criteria (C1-C10) with their definitions, and the scorecard of the eight datasets (or one, with its full results)."""
    ev = store.json("api/v1/evaluation.json")
    out = {"criteria": ev["criteria"], "version": DATA_VERSION, "sources": [ev["documents"]["scorecard"]]}
    if dataset:
        store.dataset(dataset)
        out["results"] = ev["results"][dataset]
        out["scorecard"] = [r for r in ev["scorecard"] if r.get("dataset") == dataset]
    else:
        out["scorecard"] = ev["scorecard"]
    return out


@mcp.tool(annotations=RO)
@guard
def list_documents(dataset: str | None = None) -> dict:
    """The documents: twelve per dataset (readme, data-guide, methods, quality, ...), the shared files' readme, the
    evaluation's criteria, recommendation and scorecard, and the findings."""
    ids = [d["id"] for d in store.datasets()]
    docs = []
    for i in ([dataset] if dataset else ids):
        if i in ids:
            docs += [{"dataset": i, "doc": d, "url": store.base + f"docs/{i}/{d}/"} for d in DOCS]
    if not dataset or dataset in ("shared", "evaluation", "project"):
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
            return {"error": f"no section '{section}'", "sections": [h for h, _ in secs if h]}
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
    ids = [d["id"] for d in store.datasets()]
    targets = [(i, d) for i in ([dataset] if dataset in ids else ids if not dataset else []) for d in DOCS]
    targets += [k for k in PROJECT_DOCS if not dataset or dataset == k[0]]
    hits = []
    for ds, doc in targets:
        p = doc_path(ds, doc)
        for h, b in sections(store.text(p)):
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
            "example": "SELECT u.name, p.value FROM panels p JOIN units u USING (geo_id) WHERE p.dataset = 'viirs-like-original-mean' "
                       "AND p.year = 2024 ORDER BY p.value DESC LIMIT 10"}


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
            "caveats": ["Name the dataset of every number. Do not compute change across the seam with an original dataset."]}


# ============================================================================================== analyses
@mcp.tool(annotations=RO)
@guard
def growth(dataset: DatasetId, start: Year, end: Year,
           unit: Annotated[str | None, Field(description="One unit (geo_id, INE code or exact name); omit for an aggregate")] = None,
           department: Annotated[str | None, Field(description="A department for a department aggregate; omit both for Bolivia")] = None) -> dict:
    """The change of light between two years, for one unit or an aggregate (a department, or Bolivia), as a log
    change. If the span crosses the seam, the change is computed on the reharmonized dataset of the same series and
    weight, with a 95 % interval and the evaluation's caveat."""
    return an.growth(dataset, start, end, unit=unit, department=department)


@mcp.tool(annotations=RO)
@guard
def rank(dataset: DatasetId, year: Year, n: int = 10, department: str | None = None,
         order: Literal["desc", "asc"] = "desc",
         start: Annotated[Year | None, Field(description="Set to rank by growth from start to year (within one era)")] = None) -> dict:
    """Rank units by level in one year, or by growth within one era."""
    return an.rank(dataset, year, n=n, department=department, order=order, start=start)


@mcp.tool(annotations=RO)
@guard
def department_summary(dataset: DatasetId, year: Year) -> dict:
    """Department aggregates in one year (land- or population-weighted), units dark, the brightest unit of each."""
    return an.department_summary(dataset, year)


@mcp.tool(annotations=RO)
@guard
def correlate_with_benchmark(dataset: DatasetId,
                             benchmark: Literal["elec_rate", "ln_pop_density", "asset_index", "ids"],
                             year: Annotated[int, Field(description="A census year (1992, 2001, 2012, 2024) or an atlas year")],
                             within_department: bool = True) -> dict:
    """Rank correlation of light with a census or atlas benchmark across units (within departments by default), next
    to the evaluation's own value."""
    return an.correlate(dataset, benchmark, year, within_department)


# ============================================================================================== resources and prompts
@mcp.resource("ntl4bolivia://findings", mime_type="text/markdown")
def findings_resource() -> str:
    """The main findings (FINDINGS.md)."""
    return store.text("findings/index.md")


@mcp.resource("ntl4bolivia://llms-full", mime_type="text/plain")
def llms_full_resource() -> str:
    """Everything in one file: findings, recommendation, scorecard, each dataset's README and caveats."""
    return store.text("llms-full.txt")


@mcp.resource("ntl4bolivia://docs/{dataset}/{doc}", mime_type="text/markdown")
def doc_resource(dataset: str, doc: str) -> str:
    """A document of a dataset (or of 'shared', 'evaluation', 'project') as Markdown."""
    return store.text(doc_path(dataset, doc))


@mcp.prompt()
def profile_municipality(name: str) -> str:
    """A profile of one municipality across the eight datasets."""
    return (f"Write a short profile of the night lights of {name} (Bolivia) with the NTL4Bolivia tools. Use find_unit to get its "
            "geo_id (if the name is shared, ask which department), then get_unit. Report its 2024 level and rank in "
            "viirs-like-original-mean, its growth within each era in that dataset and in dmsp-like-original-mean, and, if asked "
            "for a change since 1992, use growth() and report the 95 % interval and the evaluation's caveat. Name the dataset and "
            "version with every number, list the caveats, and end with the citation.")


@mcp.prompt()
def which_dataset(purpose: str) -> str:
    """Advice on which of the eight datasets to use for a purpose."""
    return (f"I want to use NTL4Bolivia night lights for: {purpose}. Call get_recommendation and get_findings('evaluation'), "
            "decide whether this is a level, growth within an era, or growth across the seam, and recommend a dataset with the "
            "evaluation's reasons and caveats. Explain the plain mean versus the population-weighted mean if it matters.")


@mcp.prompt()
def explain_for_students(topic: str = "the seam") -> str:
    """An explanation for students, grounded in the project's documents."""
    return (f"Explain '{topic}' in NTL4Bolivia to undergraduate students in plain words, with one concrete number from the data. "
            "Use search_documents and read_document (the PRIMER of viirs-like-original-pw is written for beginners), and "
            "get_findings. Name the dataset of every number and link the pages you used.")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
