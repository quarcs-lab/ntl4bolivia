"""The MCP server through a real stdio client, against a local copy of the website. Values are checked against the
published panel.csv files, read here with the csv module (independently of the server's DuckDB)."""
import csv
import math

import pytest

pytestmark = pytest.mark.anyio


def panel(site, ds):
    with open(site["dist"] / "data" / ds / "data" / "panel.csv", newline="", encoding="utf-8") as f:
        return {(r["geo_id"], int(r["year"])): r for r in csv.DictReader(f)}


EL_ALTO = "BO-04-17-02"


async def test_tools_listed(mcp_call):
    async with mcp_call.session() as s:
        names = {t.name for t in (await s.list_tools()).tools}
    assert {"list_datasets", "find_unit", "growth", "run_sql", "get_findings", "read_document"} <= names
    assert len(names) == 19


async def test_list_datasets(mcp_call):
    r = await mcp_call("list_datasets")
    assert len(r["datasets"]) == 8 and r["default"] == "viirs-like-original-mean" and r["version"] == "1.0"


async def test_find_unit_accents_and_codes(mcp_call):
    r = await mcp_call("find_unit", query="potosi")
    assert any(c["name"] == "Potosí" for c in r["candidates"])
    r = await mcp_call("find_unit", query="20105")          # INE code with its leading zero dropped
    assert r["candidates"][0]["geo_id"] == EL_ALTO


async def test_series_equals_panel(mcp_call, site):
    ds = "viirs-like-reharmonized-mean"
    r = await mcp_call("get_series", unit=EL_ALTO, dataset=ds)
    P = panel(site, ds)
    assert len(r["rows"]) == 33
    for row in r["rows"]:
        src = P[(EL_ALTO, row["year"])]
        for k, col in (("value", "ntl_mean_rh"), ("lo", "ntl_mean_rh_lo"), ("hi", "ntl_mean_rh_hi")):
            assert math.isclose(row[k], float(src[col]), rel_tol=1e-9), (row["year"], k)
    assert r["dataset"] == ds and r["caveats"] and r["cite"]


async def test_growth_within_an_era(mcp_call, site):
    r = await mcp_call("growth", dataset="viirs-like-original-mean", start=2013, end=2024, unit="El Alto")
    P = panel(site, "viirs-like-original-mean")
    want = math.log(float(P[(EL_ALTO, 2024)]["ntl_mean"]) / float(P[(EL_ALTO, 2013)]["ntl_mean"]))
    assert r["dataset_used"] == "viirs-like-original-mean" and "interval_95" not in r
    assert math.isclose(r["log_change"], want, rel_tol=1e-9)
    assert any("January 2017" in c for c in r["caveats"])


async def test_growth_across_the_seam_switches_to_reharmonized(mcp_call, site):
    r = await mcp_call("growth", dataset="viirs-like-original-mean", start=1993, end=2024, unit=EL_ALTO)
    assert r["dataset_used"] == r["dataset"] == "viirs-like-reharmonized-mean"
    P = panel(site, "viirs-like-reharmonized-mean")
    v24, a = float(P[(EL_ALTO, 2024)]["ntl_mean_rh"]), P[(EL_ALTO, 1993)]
    assert math.isclose(r["log_change"], math.log(v24 / float(a["ntl_mean_rh"])), rel_tol=1e-9)
    lo, hi = math.log(v24 / float(a["ntl_mean_rh_hi"])), math.log(v24 / float(a["ntl_mean_rh_lo"]))
    assert math.isclose(r["interval_95"][0], lo, rel_tol=1e-9) and math.isclose(r["interval_95"][1], hi, rel_tol=1e-9)
    text = " ".join(r["caveats"])
    assert "crosses the viirs-like seam" in text and "recommends no dataset for change across the seam" in text


async def test_aggregate_across_the_seam_has_an_interval(mcp_call):
    r = await mcp_call("growth", dataset="dmsp-like-original-pw", start=1992, end=2024)
    assert r["dataset_used"] == "dmsp-like-reharmonized-pw" and r["scope"] == "Bolivia"
    lo, hi = r["interval_95"]
    assert lo < r["log_change"] < hi
    assert any("power" in c for c in r["caveats"])


async def test_rank_growth_across_the_seam_is_refused(mcp_call):
    r = await mcp_call("rank", dataset="viirs-like-original-mean", year=2024, start=2000)
    assert "error" in r and "seam" in r["error"]


async def test_sql_reads(mcp_call):
    r = await mcp_call("run_sql", query="SELECT count(*) AS n FROM panels")
    assert r["rows"] == [[8 * 343 * 33]]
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
    assert any(x["scope"] == "all eight" and x["choice"] == "viirs-like-original-mean" for x in r["recommendation"])
    r = await mcp_call("get_recommendation", purpose="growth across the seam")
    assert all(x["choice"] is None for x in r["recommendation"] if x["scope"] in ("viirs-like", "dmsp-like"))


async def test_documents(mcp_call):
    r = await mcp_call("read_document", dataset="viirs-like-original-mean", doc="data-guide", section="8.1")
    assert r["section"].startswith("8.1") and "seam" in r["markdown"].lower()
    r = await mcp_call("search_documents", query="January 2017", dataset="dmsp-like-original-mean")
    assert r["results"]


async def test_benchmark_correlation_is_close_to_the_evaluation(mcp_call):
    r = await mcp_call("correlate_with_benchmark", dataset="viirs-like-original-mean", benchmark="elec_rate", year=2012)
    assert r["n"] > 300 and abs(r["rho"] - r["evaluation_C5"]["rho"]) < 0.1


async def test_department_summary(mcp_call):
    r = await mcp_call("department_summary", dataset="viirs-like-original-mean", year=2024)
    assert len(r["departments"]) == 9 and r["departments"][0]["dept"] == "Cochabamba"
