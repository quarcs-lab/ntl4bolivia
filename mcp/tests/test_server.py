"""The MCP server through a real stdio client, against a local copy of the website. Values are checked against the
published panel.csv and aggregates.csv files, read here with the csv module (independently of the server's DuckDB)."""
import csv
import json
import math

import pytest

pytestmark = pytest.mark.anyio

EL_ALTO = "BO-04-17-02"
LA_PAZ = "BO-04-17-04"       # Nuestra Señora de La Paz
# each dataset's statistics (pipelines/registry.py, release 2.2: the 2.1 ones and the inequality statistics; the CV and the
# Gini now in the reharmonized datasets too)
N_STATS = {"viirs-like-original": 91, "viirs-like-reharmonized": 83, "dmsp-like-original": 99, "dmsp-like-reharmonized": 83}
N_ALL = 99
VERSION = "2.2"
NOT_SCALED = "a link rescales light; it cannot fix counts or shares"
NOT_SHAPE = "an inequality statistic"


def panel(site, ds):
    with open(site["dist"] / "data" / ds / "data" / "panel.csv", newline="", encoding="utf-8") as f:
        return {(r["geo_id"], int(r["year"])): r for r in csv.DictReader(f)}


def aggregates(site, ds):
    with open(site["dist"] / "data" / ds / "data" / "aggregates.csv", newline="", encoding="utf-8") as f:
        return {(r["zone"], int(r["year"])): r for r in csv.DictReader(f)}


def close(a, b):
    """a (the server's number, or None) equals b (a CSV cell, '' when missing)."""
    b = None if b in ("", None) else float(b)
    return a is None and b is None or (a is not None and b is not None and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-15))


def names_the_answer(r, dataset, statistic):
    """Every answer names the dataset, the statistic and the version, and says 'not evaluated' where it applies."""
    assert r["dataset"] == dataset and r["statistic"] == statistic and r["version"] == VERSION, r.get("error")
    assert dataset in r["report_as"] and statistic in r["report_as"] and VERSION in r["report_as"]
    if statistic in ("ntl_mean", "ntl_pw"):
        assert r["evaluated"] is True and "not evaluated" not in r["report_as"]
    else:
        assert r["evaluated"] is False and "not evaluated" in r["report_as"] and "not evaluated" in r["evaluation"]
    assert r["cite"] and r["caveats"] and r["sources"]


async def test_tools_listed(mcp_call):
    async with mcp_call.session() as s:
        tools = {t.name: t for t in (await s.list_tools()).tools}
    assert {"list_datasets", "list_statistics", "find_unit", "growth", "run_sql", "get_findings", "read_document",
            "get_monthly_series", "seasonality", "get_inequality"} <= set(tools)
    assert len(tools) == 23
    for name in ("get_unit", "get_series", "get_cross_section", "compare_units", "growth", "rank", "department_summary",
                 "correlate_with_benchmark", "get_monthly_series", "seasonality"):
        prop = tools[name].input_schema["properties"]["statistic"]
        assert prop["default"] == "ntl_mean", name


async def test_list_datasets(mcp_call):
    r = await mcp_call("list_datasets")
    assert [d["id"] for d in r["datasets"]] == list(N_STATS) or sorted(d["id"] for d in r["datasets"]) == sorted(N_STATS)
    assert {d["id"]: d["statistics"] for d in r["datasets"]} == N_STATS
    assert r["default"] == {"dataset": "viirs-like-original", "statistic": "ntl_mean"} and r["version"] == VERSION
    assert r["v1_ids"]["viirs-like-reharmonized-pw"] == "viirs-like-reharmonized/ntl_pw"


async def test_list_statistics(mcp_call):
    r = await mcp_call("list_statistics")
    assert r["n"] == N_ALL and {s["id"] for s in r["statistics"] if s["evaluated"]} == {"ntl_mean", "ntl_pw"}
    beh = {s["id"]: s["reharmonized"] for s in r["statistics"]}
    assert beh["ntl_p90"] == "scaled" and beh["share_lit"] == beh["pop_share_lit"] == "original only"
    assert beh["ntl_gini"] == beh["ntl_cv"] == beh["ntl_pw_gini"] == beh["sett_zipf"] == "recomputed"
    assert beh["n_px"] == "unchanged"
    view = {s["id"]: s.get("view") for s in r["statistics"]}
    assert view["ntl_gini"] == "ntl" and view["ntl_lpp_theil"] == "ntl_lpp" and view["ntl_mean"] is None
    assert {s["id"]: s.get("years") for s in r["statistics"]}["ntl_pw_gini_tv"] == [2015, 2024]
    r = await mcp_call("list_statistics", dataset="viirs-like-reharmonized")
    cols = {s["id"]: s["column"] for s in r["statistics"]}
    assert r["n"] == 83 and cols["ntl_p90"] == "ntl_p90_rh" and cols["ntl_gini"] == "ntl_gini_rh"
    assert "share_lit" not in cols and "pop_share_lit" not in cols


async def test_describe_dataset_and_v1_ids(mcp_call):
    r = await mcp_call("describe_dataset", dataset="dmsp-like-reharmonized")
    assert len(r["statistics"]) == 83 and r["seam"] == [2013, 2014] and "link_sd" in r["interval"]["rule"]
    assert any(x["id"] == "share_litt" for x in r["statistics_elsewhere"])
    r = await mcp_call("describe_dataset", dataset="viirs-like-original-pw")       # a 1.0 id
    assert "error" in r and "viirs-like-original" in r["error"] and "ntl_pw" in r["error"]


async def test_find_unit_accents_and_codes(mcp_call):
    r = await mcp_call("find_unit", query="potosi")
    assert any(c["name"] == "Potosí" for c in r["candidates"])
    r = await mcp_call("find_unit", query="20105")          # INE code with its leading zero dropped
    assert r["candidates"][0]["geo_id"] == EL_ALTO


async def test_series_equals_panel(mcp_call, site):
    ds = "viirs-like-reharmonized"
    r = await mcp_call("get_series", unit=EL_ALTO, dataset=ds)
    P = panel(site, ds)
    assert len(r["rows"]) == 33
    for row in r["rows"]:
        src = P[(EL_ALTO, row["year"])]
        for k, col in (("value", "ntl_mean_rh"), ("lo", "ntl_mean_rh_lo"), ("hi", "ntl_mean_rh_hi")):
            assert math.isclose(row[k], float(src[col]), rel_tol=1e-9), (row["year"], k)
    names_the_answer(r, ds, "ntl_mean")


@pytest.mark.parametrize("ds,stat,fam", [("viirs-like-reharmonized", "ntl_p90", "mean"), ("dmsp-like-reharmonized", "ntl_pw_p50", "pw")])
async def test_other_scaled_statistics_carry_the_interval_of_their_family(mcp_call, site, ds, stat, fam):
    r = await mcp_call("get_series", unit=LA_PAZ, dataset=ds, statistic=stat)
    P = panel(site, ds)
    era1_end = 2011 if ds.startswith("viirs") else 2013
    for row in r["rows"]:
        src = P[(LA_PAZ, row["year"])]
        v, sd = float(src[f"{stat}_rh"]), float(src[f"link_sd_{fam}"])
        assert math.isclose(row["value"], v, rel_tol=1e-9)
        f = math.exp(1.96 * sd) if row["year"] <= era1_end else 1.0
        assert math.isclose(row["lo"], v / f, rel_tol=1e-9, abs_tol=1e-15) and math.isclose(row["hi"], v * f, rel_tol=1e-9, abs_tol=1e-15)
    names_the_answer(r, ds, stat)
    assert r["column"] == f"{stat}_rh"


async def test_a_statistic_the_dataset_lacks_is_explained(mcp_call):
    r = await mcp_call("get_series", unit=EL_ALTO, dataset="viirs-like-reharmonized", statistic="share_lit")
    assert NOT_SCALED in r["error"] and "viirs-like-original" in r["error"] and "ntl_p90" in r["error"]
    r = await mcp_call("growth", dataset="viirs-like-original", start=2013, end=2024, statistic="share_litt", unit=EL_ALTO)
    assert "only in dmsp-like-original" in r["error"]
    r = await mcp_call("rank", dataset="viirs-like-original", year=2024, statistic="ntl_median")
    assert "unknown statistic" in r["error"] and "ntl_p50" in r["error"]


async def test_growth_within_an_era(mcp_call, site):
    r = await mcp_call("growth", dataset="viirs-like-original", start=2013, end=2024, unit="El Alto")
    P = panel(site, "viirs-like-original")
    want = math.log(float(P[(EL_ALTO, 2024)]["ntl_mean"]) / float(P[(EL_ALTO, 2013)]["ntl_mean"]))
    assert r["dataset_used"] == "viirs-like-original" and "interval_95" not in r
    assert math.isclose(r["log_change"], want, rel_tol=1e-9)
    assert any("January 2017" in c for c in r["caveats"])
    names_the_answer(r, "viirs-like-original", "ntl_mean")


async def test_growth_across_the_seam_switches_to_reharmonized(mcp_call, site):
    r = await mcp_call("growth", dataset="viirs-like-original", start=1993, end=2024, unit=EL_ALTO)
    assert r["dataset_used"] == r["dataset"] == "viirs-like-reharmonized"
    P = panel(site, "viirs-like-reharmonized")
    v24, a = float(P[(EL_ALTO, 2024)]["ntl_mean_rh"]), P[(EL_ALTO, 1993)]
    assert math.isclose(r["log_change"], math.log(v24 / float(a["ntl_mean_rh"])), rel_tol=1e-9)
    lo, hi = math.log(v24 / float(a["ntl_mean_rh_hi"])), math.log(v24 / float(a["ntl_mean_rh_lo"]))
    assert math.isclose(r["interval_95"][0], lo, rel_tol=1e-9) and math.isclose(r["interval_95"][1], hi, rel_tol=1e-9)
    text = " ".join(r["caveats"])
    assert "crosses the viirs-like seam" in text and "recommends no series for change across the seam" in text
    names_the_answer(r, "viirs-like-reharmonized", "ntl_mean")


async def test_a_scaled_statistic_switches_too_and_is_not_evaluated(mcp_call, site):
    r = await mcp_call("growth", dataset="viirs-like-original", start=1993, end=2024, statistic="ntl_max", unit=EL_ALTO)
    assert r["dataset_used"] == "viirs-like-reharmonized" and r["column"] == "ntl_max_rh"
    P = panel(site, "viirs-like-reharmonized")
    lc = math.log(float(P[(EL_ALTO, 2024)]["ntl_max_rh"]) / float(P[(EL_ALTO, 1993)]["ntl_max_rh"]))
    sd = float(P[(EL_ALTO, 1993)]["link_sd_mean"])
    assert math.isclose(r["log_change"], lc, rel_tol=1e-9)
    assert math.isclose(r["interval_95"][0], lc - 1.96 * sd, rel_tol=1e-9) and math.isclose(r["interval_95"][1], lc + 1.96 * sd, rel_tol=1e-9)
    text = " ".join(r["caveats"])
    assert "not tested" in text and "seam check" in text and "unverified" in text     # ntl_max jumps at the seam
    names_the_answer(r, "viirs-like-reharmonized", "ntl_max")


@pytest.mark.parametrize("stat", ["share_lit", "n_px_lit", "ntl_gini", "pop_share_lit", "ntl_lpp_theil"])
async def test_growth_across_the_seam_is_refused_for_counts_shares_and_shapes(mcp_call, site, stat):
    r = await mcp_call("growth", dataset="viirs-like-original", start=2000, end=2020, statistic=stat, unit=EL_ALTO)
    shape = stat in ("ntl_gini", "ntl_lpp_theil")
    assert r["error"].startswith("Refused") and (NOT_SHAPE if shape else NOT_SCALED) in r["error"]
    P = panel(site, "viirs-like-original")
    w = r["within_each_era"]
    assert [(x["start"], x["end"]) for x in w] == [(2000, 2011), (2013, 2020)]
    for x in w:
        a, b = float(P[(EL_ALTO, x["start"])][stat]), float(P[(EL_ALTO, x["end"])][stat])
        assert x["dataset_used"] == "viirs-like-original"
        if a > 0 and b > 0:
            assert math.isclose(x["log_change"], math.log(b / a), rel_tol=1e-9)
    names_the_answer(r, "viirs-like-original", stat)


async def test_inequality_across_the_seam_is_refused_in_a_reharmonized_dataset_too(mcp_call, site):
    """A link does not fix an inequality statistic: across the seam it is refused in every dataset (2.2)."""
    r = await mcp_call("growth", dataset="dmsp-like-reharmonized", start=2005, end=2020, statistic="ntl_pw_gini", unit=EL_ALTO)
    assert r["error"].startswith("Refused") and NOT_SHAPE in r["error"]
    P = panel(site, "dmsp-like-reharmonized")
    w = r["within_each_era"]
    assert [(x["start"], x["end"]) for x in w] == [(2005, 2013), (2014, 2020)]
    for x in w:
        a, b = float(P[(EL_ALTO, x["start"])]["ntl_pw_gini_rh"]), float(P[(EL_ALTO, x["end"])]["ntl_pw_gini_rh"])
        assert x["dataset_used"] == "dmsp-like-reharmonized" and "interval_95" not in x
        assert math.isclose(x["log_change"], math.log(b / a), rel_tol=1e-9)
    names_the_answer(r, "dmsp-like-reharmonized", "ntl_pw_gini")
    r = await mcp_call("rank", dataset="viirs-like-reharmonized", year=2024, statistic="ntl_gini", start=2005)
    assert NOT_SHAPE in r["error"]


async def test_get_inequality(mcp_call, site):
    """A unit's, a department's and Bolivia's inequality statistics by view, against the published CSV files; the parts
    of a zone add up to its value; a reharmonized dataset reads pop_share_lit from the original."""
    u, d, b, rh, bad = [await mcp_call("get_inequality", **a) for a in (
        {"place": EL_ALTO, "dataset": "viirs-like-original", "period": "2024"},
        {"place": "department:La Paz", "dataset": "dmsp-like-original", "period": "2010"},
        {"place": "Bolivia"},
        {"place": LA_PAZ, "dataset": "viirs-like-reharmonized", "period": "2005"},
        {"place": EL_ALTO, "period": "1991"})]
    P = panel(site, "viirs-like-original")[(EL_ALTO, 2024)]
    vals = {s["id"]: s["value"] for v in u["views"] for s in v["statistics"]}
    S = json.loads((site["dist"] / "api" / "v2" / "statistics.json").read_text())["statistics"]
    assert set(vals) == {s["id"] for s in S if s.get("view") and "viirs-like-original" in s["datasets"]}
    assert {"ntl_cv", "ntl_gini", "ntl_pw_gini", "ntl_lpp_top10", "ntl_nldi", "moran_i", "sett_zipf", "ntl_pw_gini_tv"} <= set(vals)
    assert all(close(vals[k], P[k]) for k in vals)
    assert [v["view"] for v in u["views"]] == ["area", "people", "light per person", "people against light", "spatial structure",
                                               "left out", "between settlements", "yearly people"]
    assert u["year"] == 2024 and u["era"] == 2 and u["unit"]["geo_id"] == EL_ALTO and "decomposition" not in u
    assert close(u["context"]["pop_share_lit"], P["pop_share_lit"])
    assert u["evaluated"] is False and u["version"] == VERSION and "not evaluated" in u["report_as"] and u["cite"]
    assert d["zone"]["name"] == "La Paz" and d["zone"]["zone"] == "2" and d["era"] == 1
    A = aggregates(site, "dmsp-like-original")[("2", 2010)]
    for k, x in d["decomposition"].items():
        assert close(x["total"], A[k]) and close(x["within"], A[f"{k}_within"]) and close(x["between"], A[f"{k}_between"])
        assert math.isclose(x["within"] + x["between"], x["total"], rel_tol=1e-6)
    assert set(d["decomposition"]) == {"ntl_theil", "ntl_pw_theil", "ntl_lpp_theil", "ntl_mld_lit", "ntl_pw_mld_lit", "ntl_lpp_mld_lit"}
    assert b["zone"]["zone"] == "BO" and b["year"] == 2024 and b["dataset"] == "viirs-like-original"
    R = panel(site, "viirs-like-reharmonized")[(LA_PAZ, 2005)]
    rv = {s["id"]: (s["column"], s["value"]) for v in rh["views"] for s in v["statistics"]}
    assert rv["ntl_gini"][0] == "ntl_gini_rh" and all(close(v, R[c]) for c, v in rv.values())
    assert close(rh["context"]["pop_share_lit"], panel(site, "viirs-like-original")[(LA_PAZ, 2005)]["pop_share_lit"])
    assert any(c.startswith("Reharmonized") for c in rh["caveats"])
    assert "error" in bad and "1992-2024" in bad["error"]


async def test_aggregate_across_the_seam_has_an_interval(mcp_call, site):
    r = await mcp_call("growth", dataset="dmsp-like-original", start=1992, end=2024, statistic="ntl_pw")
    assert r["dataset_used"] == "dmsp-like-reharmonized" and r["scope"] == "Bolivia"
    A = aggregates(site, "dmsp-like-reharmonized")
    assert math.isclose(r["aggregate_start"], float(A[("BO", 1992)]["ntl_pw_rh"]), rel_tol=1e-9)
    assert math.isclose(r["log_change"], math.log(float(A[("BO", 2024)]["ntl_pw_rh"]) / float(A[("BO", 1992)]["ntl_pw_rh"])), rel_tol=1e-9)
    lo, hi = r["interval_95"]
    assert lo < r["log_change"] < hi
    assert any("power" in c for c in r["caveats"])
    r = await mcp_call("growth", dataset="viirs-like-original", start=1993, end=2024, statistic="ntl_p99", department="La Paz")
    assert r["dataset_used"] == "viirs-like-reharmonized" and r["zone"] == "2" and "interval_95" not in r
    assert any(c.startswith("No interval") for c in r["caveats"])


async def test_rank_growth_across_the_seam_is_refused(mcp_call):
    r = await mcp_call("rank", dataset="viirs-like-original", year=2024, start=2000)
    assert "error" in r and "seam" in r["error"]
    r = await mcp_call("rank", dataset="dmsp-like-original", year=2024, statistic="share_lit", start=2000)
    assert NOT_SCALED in r["error"]


async def test_cross_section_ranks(mcp_call, site):
    r = await mcp_call("get_cross_section", dataset="dmsp-like-original", year=2024, statistic="ntl_sum", top=5)
    P = panel(site, "dmsp-like-original")
    best = sorted(((float(v["ntl_sum"]), g) for (g, y), v in P.items() if y == 2024), reverse=True)[:5]
    assert [x["geo_id"] for x in r["rows"]] == [g for _, g in best]
    names_the_answer(r, "dmsp-like-original", "ntl_sum")


async def test_get_unit_across_the_four_datasets(mcp_call):
    r = await mcp_call("get_unit", unit=EL_ALTO, statistic="ntl_pw")
    assert all(r["datasets"][d]["available"] for d in N_STATS) and r["evaluated"]
    r = await mcp_call("get_unit", unit=EL_ALTO, statistic="share_lit")
    assert not r["datasets"]["viirs-like-reharmonized"]["available"] and NOT_SCALED in r["datasets"]["viirs-like-reharmonized"]["reason"]
    assert r["datasets"]["viirs-like-original"]["era1"]["from"] == 1993 and "not evaluated" in r["evaluation"]


async def test_sql_reads(mcp_call):
    r = await mcp_call("run_sql", query="SELECT count(*) AS n FROM panels")
    assert r["rows"] == [[sum(N_STATS.values()) * 343 * 33]]
    r = await mcp_call("run_sql", query="SELECT count(*) FROM statistics")
    assert r["rows"] == [[N_ALL]]
    r = await mcp_call("run_sql", query="SELECT count(*) FROM decompositions WHERE dataset = 'viirs-like-reharmonized' "
                                        "AND statistic = 'ntl_pw_theil' AND part = 'within'")
    assert r["rows"] == [[10 * 33]]
    r = await mcp_call("run_sql", query="SELECT max(abs(a.value - w.value - b.value) / a.value) FROM aggregates a "
                                        "JOIN decompositions w USING (dataset, zone, year, statistic) JOIN decompositions b "
                                        "USING (dataset, zone, year, statistic) WHERE w.part = 'within' AND b.part = 'between' "
                                        "AND a.value > 0")
    assert r["rows"][0][0] < 1e-5
    r = await mcp_call("run_sql", query="SELECT count(*) FROM aggregates WHERE dataset = 'dmsp-like-original' AND statistic = 'ntl_mean'")
    assert r["rows"] == [[10 * 33]]
    r = await mcp_call("run_sql", query="SELECT * FROM panels", max_rows=5)
    assert len(r["rows"]) == 5 and r["truncated"]


@pytest.mark.parametrize("q", [
    "CREATE TABLE x AS SELECT 1",
    "INSERT INTO units VALUES ('x')",
    "DELETE FROM panels",
    "COPY panels TO 'leak.csv'",
    "SET threads = 1",
    "ATTACH 'other.db'",
    "SELECT 1; SELECT 2",
    "SELECT * FROM read_csv('/etc/hosts')",
    "SELECT * FROM 'https://example.com/x.csv'",
])
async def test_sql_refuses_writes_files_and_network(mcp_call, q):
    r = await mcp_call("run_sql", query=q)
    assert "error" in r, q


async def test_findings_and_recommendation(mcp_call):
    r = await mcp_call("get_findings", topic="evaluation")
    assert [f["id"] for f in r["findings"]] == ["E1", "E2", "E3", "E4"]
    r = await mcp_call("get_recommendation", purpose="levels")
    assert any(x["scope"] == "all eight" and x["choice"] == "viirs-like-original/ntl_mean" and x["statistic"] == "ntl_mean"
               for x in r["recommendation"])
    r = await mcp_call("get_recommendation", purpose="growth across the seam")
    assert all(x["choice"] is None for x in r["recommendation"])
    r = await mcp_call("get_scorecard", dataset="viirs-like-reharmonized", statistic="ntl_pw")
    assert r["results"]["C1"] and all(x["series"] == "viirs-like-reharmonized/ntl_pw" for x in r["scorecard"])


async def test_documents(mcp_call, site):
    if not (site["dist"] / "docs").is_dir():
        pytest.skip("the documents are pages of the built site (site/dist)")
    r = await mcp_call("read_document", dataset="viirs-like-original", doc="data-guide", section="8.1")
    assert r["section"].startswith("8.1") and "seam" in r["markdown"].lower()
    r = await mcp_call("search_documents", query="January 2017", dataset="dmsp-like-original")
    assert r["results"]


async def test_benchmark_correlation_is_close_to_the_evaluation(mcp_call):
    r = await mcp_call("correlate_with_benchmark", dataset="viirs-like-original", benchmark="elec_rate", year=2012)
    assert r["n"] > 300 and abs(r["rho"] - r["evaluation_C5"]["rho"]) < 0.1
    r = await mcp_call("correlate_with_benchmark", dataset="viirs-like-original", benchmark="elec_rate", year=2012, statistic="ntl_p75")
    assert "evaluation_C5" not in r
    names_the_answer(r, "viirs-like-original", "ntl_p75")


async def test_department_summary(mcp_call, site):
    r = await mcp_call("department_summary", dataset="viirs-like-original", year=2024)
    assert len(r["departments"]) == 9 and r["departments"][0]["dept"] == "Cochabamba"
    A = aggregates(site, "viirs-like-original")
    assert math.isclose(r["national"], float(A[("BO", 2024)]["ntl_mean"]), rel_tol=1e-9)
    r = await mcp_call("department_summary", dataset="dmsp-like-reharmonized", year=2005, statistic="ntl_pw_p90")
    vals = [d["value"] for d in r["departments"]]
    assert vals == sorted(vals, reverse=True)
    names_the_answer(r, "dmsp-like-reharmonized", "ntl_pw_p90")


async def test_compare_units_refuses_and_offers_within_eras(mcp_call):
    r = await mcp_call("compare_units", units=[EL_ALTO, LA_PAZ], dataset="dmsp-like-original", start=2000, end=2020, statistic="share_gt63")
    assert NOT_SCALED in r["error"] and len(r["comparisons"]) == 2
    assert all(len(c["within_each_era"]) == 2 for c in r["comparisons"])
    r = await mcp_call("compare_units", units=[EL_ALTO, LA_PAZ], dataset="dmsp-like-original", start=2000, end=2020)
    assert r["dataset"] == "dmsp-like-reharmonized" and all("interval_95" in c for c in r["comparisons"])


async def test_tools_json_describes_every_tool():
    from ntl4bolivia_mcp.describe import describe
    d = await describe()
    assert d["version"] == "2.2.0" and d["data_version"] == VERSION
    assert sum(len(g["tools"]) for g in d["groups"]) == 23
    assert [t["name"] for g in d["groups"] if g["group"] == "monthly datasets" for t in g["tools"]] == ["get_monthly_series", "seasonality"]
    json.dumps(d)
