"""The monthly datasets (2.1; version 2.2) through a real stdio client: the listings, the refusals between annual and monthly tools,
get_monthly_series and seasonality. Values are checked against the published panel.csv.gz, aggregates.csv and
aggregates.json, read here with the gzip, csv and json modules (independently of the server's DuckDB)."""
import csv
import functools
import gzip
import json
import math
from statistics import median

import pytest

pytestmark = pytest.mark.anyio

MO, MR = "viirs-like-monthly-original", "viirs-like-monthly-reharmonized"
N_STATS = {MO: 39, MR: 32}      # 2.2: the 2.1 statistics and 10 inequality statistics (and, reharmonized, the CV and Gini)
VERSION = "2.2"
EL_ALTO = "BO-04-17-02"
LA_PAZ = "BO-04-17-04"
FLAGS = ("flag_obs_gap", "flag_fire", "flag_repeat_months", "flag_viirs_2012")


@functools.lru_cache(maxsize=8)
def mpanel(dist, ds, geo):
    """One unit's months of a monthly panel: {period: row}."""
    with gzip.open(dist / "data" / ds / "data" / "panel.csv.gz", "rt", newline="", encoding="utf-8") as f:
        return {r["period"]: r for r in csv.DictReader(f) if r["geo_id"] == geo}


@functools.lru_cache(maxsize=8)
def maggregates(dist, ds, zone):
    with open(dist / "data" / ds / "data" / "aggregates.csv", newline="", encoding="utf-8") as f:
        return {r["period"]: r for r in csv.DictReader(f) if r["zone"] == zone}


def num(x):
    return None if x in ("", None) else float(x)


def close(a, b):
    return a is None and b is None or math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-15)


def names_the_monthly_answer(r, dataset, statistic):
    """A monthly answer names the dataset, the statistic and its version, says 'not evaluated', and gives the seam check."""
    assert r["dataset"] == dataset and r["statistic"] == statistic and r["version"] == VERSION, r.get("error")
    assert r["frequency"] == "monthly" and r["evaluated"] is False
    assert r["report_as"] == f"{dataset}, statistic {statistic} (column {r['column']}), NTL4Bolivia {VERSION}; not evaluated"
    assert "not evaluated" in r["evaluation"] and "amendment 2" in r["evaluation"]
    assert r["seam_check"]["amendment"] == 2 and r["seam_check"]["missed"] and r["seam_check"]["reharmonize"] is True
    assert f"version {VERSION}" in r["cite"] and r["sources"]
    assert any(c.startswith("Not evaluated") for c in r["caveats"])


async def many(mcp_call, calls):
    """Several calls in one server session (the monthly panel is loaded once)."""
    out = []
    async with mcp_call.session() as s:
        for name, args in calls:
            res = await s.call_tool(name, args)
            out.append(json.loads("".join(c.text for c in res.content if getattr(c, "type", "") == "text")))
    return out


# ---------------------------------------------------------------------------------------------- listings
async def test_listings_include_the_monthly_datasets(mcp_call):
    ds, de, st, sa, sc = await many(mcp_call, [
        ("list_datasets", {}), ("describe_dataset", {"dataset": MR}), ("list_statistics", {"dataset": MR}),
        ("list_statistics", {}), ("get_scorecard", {"dataset": MO})])
    m = {d["id"]: d for d in ds["monthly_datasets"]}
    assert {k: v["statistics"] for k, v in m.items()} == N_STATS
    assert all(d["frequency"] == "monthly" and d["version"] == VERSION for d in m.values())
    assert all(d["frequency"] == "annual" and d["version"] == VERSION for d in ds["datasets"])
    assert m[MO]["annual_dataset"] == "viirs-like-original" and "get_monthly_series" in ds["frequencies"]

    assert de["frequency"] == "monthly" and de["seam"] == ["2012-03", "2012-04"] and de["periods"] == ["1992-04", "2024-12"]
    assert de["step_2017"]["period"] == "2017-01" and de["evaluation"]["amendment"] == 2
    assert len(de["statistics"]) == 32 and "definition" not in de["statistics"][0] and "get_monthly_series" in de["note"]
    assert set(FLAGS) <= {f["name"] for f in de["flags"]}

    assert st["n"] == 32 and st["frequency"] == "monthly" and st["version"] == VERSION
    assert not any(s["evaluated"] for s in st["statistics"])
    cols = {s["id"]: s["column"] for s in st["statistics"]}
    assert cols["ntl_p90"] == "ntl_p90_rh" and "share_lit" not in cols and cols["ntl_lpp_top10"] == "ntl_lpp_top10_rh"

    s = {x["id"]: x for x in sa["statistics"]}
    assert sa["n"] == 99 and set(s["ntl_mean"]["monthly_datasets"]) == {MO, MR} and s["share_lit"]["monthly_datasets"] == [MO]
    assert s["share_litt"]["monthly_datasets"] == []

    assert sc["evaluated"] is False and sc["scorecard"] == [] and sc["seam_check"]["amendment"] == 2


async def test_findings_and_documents_of_the_monthly_datasets(mcp_call):
    f, ld, rd, ev = await many(mcp_call, [
        ("get_findings", {"topic": "monthly"}), ("list_documents", {"dataset": MO}),
        ("read_document", {"dataset": MO, "doc": "data-guide", "section": "8.1"}),
        ("read_document", {"dataset": "evaluation", "doc": "monthly"})])
    assert [x["id"] for x in f["findings"]] == ["N1", "N2", "N3", "N4"]
    assert len(ld["documents"]) == 13 and all(d["dataset"] == MO for d in ld["documents"])
    assert rd["section"].startswith("8.1") and "season" in rd["markdown"].lower(), rd
    assert "seam" in ev["markdown"].lower(), ev


# ---------------------------------------------------------------------------------------------- annual and monthly ids
@pytest.mark.parametrize("tool,args", [
    ("get_series", {"unit": EL_ALTO}),
    ("get_cross_section", {"year": 2020}),
    ("growth", {"start": 2013, "end": 2020}),
    ("rank", {"year": 2020}),
    ("department_summary", {"year": 2020}),
    ("correlate_with_benchmark", {"benchmark": "elec_rate", "year": 2012}),
    ("compare_units", {"units": [EL_ALTO], "start": 2013, "end": 2020}),
])
async def test_annual_tools_refuse_a_monthly_id(mcp_call, tool, args):
    r = await mcp_call(tool, dataset=MO, **args)
    assert "is a monthly dataset" in r["error"] and "get_monthly_series" in r["error"] and "seasonality" in r["error"], r


async def test_monthly_tools_refuse_an_annual_id(mcp_call):
    a, b = await many(mcp_call, [("get_monthly_series", {"dataset": "viirs-like-original", "unit": EL_ALTO}),
                                 ("seasonality", {"dataset": "dmsp-like-original", "unit": EL_ALTO})])
    assert "is an annual dataset" in a["error"] and MO in a["error"] and "get_series" in a["error"]
    assert "is an annual dataset" in b["error"]


# ---------------------------------------------------------------------------------------------- get_monthly_series
async def test_monthly_series_equals_the_panel(mcp_call, site):
    r = await mcp_call("get_monthly_series", dataset=MR, unit="El Alto")
    P = mpanel(site["dist"], MR, EL_ALTO)
    assert r["unit"]["geo_id"] == EL_ALTO and (r["start"], r["end"]) == ("1992-04", "2024-12")
    assert len(r["rows"]) == len(P) == 393
    counts = {}
    for row in r["rows"]:
        src = P[row["period"]]
        assert row["era"] == int(src["era"]) == (1 if row["period"] <= "2012-03" else 2)
        assert close(row["value"], num(src["ntl_mean_rh"])), row
        if row["era"] == 1:
            assert close(row["lo"], num(src["ntl_mean_rh_lo"])) and close(row["hi"], num(src["ntl_mean_rh_hi"])), row
        else:
            assert "lo" not in row and "hi" not in row
        want = [f for f in FLAGS + ("flag_rh_dark_mean",) if src[f] == "1"]
        assert sorted(row.get("flags", [])) == sorted(want), row
        for f in want:
            counts[f] = counts.get(f, 0) + 1
    assert r["summary"]["flagged_months"] == counts and counts["flag_viirs_2012"] == 9
    names_the_monthly_answer(r, MR, "ntl_mean")
    text = " ".join(r["caveats"])
    for w in ("2012-03 | 2012-04", "not validated", "January 2017", "does not remove it", "flag_obs_gap", "flag_fire",
              "flag_repeat_months", "flag_viirs_2012", "same calendar month", "viirs-like-reharmonized"):
        assert w in text, w


@pytest.mark.parametrize("stat,fam", [("ntl_p90", "mean"), ("ntl_pw_p50", "pw")])
async def test_other_scaled_statistics_carry_the_interval_of_their_family(mcp_call, site, stat, fam):
    r = await mcp_call("get_monthly_series", dataset=MR, unit=LA_PAZ, statistic=stat, start="2011-01", end="2013-12")
    P = mpanel(site["dist"], MR, LA_PAZ)
    assert [x["period"] for x in r["rows"]] == sorted(p for p in P if "2011-01" <= p <= "2013-12") and len(r["rows"]) == 36
    for row in r["rows"]:
        src = P[row["period"]]
        v, sd = num(src[f"{stat}_rh"]), num(src[f"link_sd_{fam}"])
        assert close(row["value"], v)
        if row["era"] == 1:
            assert close(row["lo"], v * math.exp(-1.96 * sd)) and close(row["hi"], v * math.exp(1.96 * sd))
        else:
            assert "lo" not in row
    assert r["column"] == f"{stat}_rh" and f"link_sd_{fam}" in r["interval"]
    names_the_monthly_answer(r, MR, stat)


async def test_original_series_in_a_window_of_era_2(mcp_call, site):
    r = await mcp_call("get_monthly_series", dataset=MO, unit="20105", statistic="share_lit", start="2013", end="2014")
    P = mpanel(site["dist"], MO, EL_ALTO)
    assert r["unit"]["geo_id"] == EL_ALTO and (r["start"], r["end"]) == ("2013-01", "2014-12") and len(r["rows"]) == 24
    for row in r["rows"]:
        assert close(row["value"], num(P[row["period"]]["share_lit"])) and "lo" not in row and row["era"] == 2
    names_the_monthly_answer(r, MO, "share_lit")
    text = " ".join(r["caveats"])
    assert not any("crosses the seam" in c for c in r["caveats"])                          # within era 2
    assert "The window crosses January 2017" not in text and "flag_repeat_months" not in text and "flag_obs_gap" in text


async def test_original_series_across_the_seam_says_not_to_read_it(mcp_call):
    r = await mcp_call("get_monthly_series", dataset=MO, unit=EL_ALTO, start="2011-06", end="2012-06")
    text = " ".join(r["caveats"])
    assert "Do not read change across it" in text and MR in text and "M1, M3" in text
    assert all("lo" not in x for x in r["rows"])


async def test_bolivia_and_the_departments(mcp_call, site):
    bo, lp, sc, ambiguous, pt = await many(mcp_call, [
        ("get_monthly_series", {"dataset": MR, "unit": "Bolivia", "start": "2011-01", "end": "2013-12"}),
        ("get_monthly_series", {"dataset": MO, "unit": "department:La Paz", "statistic": "ntl_gini", "start": "2020-01",
                                "end": "2020-12"}),
        ("get_monthly_series", {"dataset": MO, "unit": "Santa Cruz", "start": "2020-01", "end": "2020-03"}),
        ("get_monthly_series", {"dataset": MO, "unit": "Cochabamba"}),
        ("get_monthly_series", {"dataset": MR, "unit": "department:5", "statistic": "ntl_p90", "start": "2011-01", "end": "2011-12"})])
    A = maggregates(site["dist"], MR, "BO")
    J = json.loads((site["dist"] / "api" / "v2" / "datasets" / MR / "aggregates.json").read_text(encoding="utf-8"))
    env = J["envelope"]["zones"]["BO"]["ntl_mean"]
    assert bo["zone"] == {"zone": "BO", "level": "nation", "name": "Bolivia"} and len(bo["rows"]) == 36
    for row in bo["rows"]:
        assert close(row["value"], num(A[row["period"]]["ntl_mean_rh"]))
        if row["era"] == 1:
            i = J["periods"].index(row["period"])
            assert (row["lo"], row["hi"]) == (env["lo"][i], env["hi"][i]) and row["lo"] < row["value"] < row["hi"]
        else:
            assert "lo" not in row
        assert row.get("flags", []) == (["flag_viirs_2012"] if "2012-04" <= row["period"] <= "2012-12" else [])
    assert "envelope" in bo["interval"]
    names_the_monthly_answer(bo, MR, "ntl_mean")

    L = maggregates(site["dist"], MO, "2")
    assert lp["zone"]["name"] == "La Paz" and lp["zone"]["zone"] == "2" and len(lp["rows"]) == 12
    for row in lp["rows"]:
        assert close(row["value"], num(L[row["period"]]["ntl_gini"]))
        assert close(row["obs_none_light_share"], num(L[row["period"]]["obs_none_light_share"]))
        assert close(row["fire_light_share"], num(L[row["period"]]["fire_light_share"]))
    names_the_monthly_answer(lp, MO, "ntl_gini")

    assert sc["zone"]["name"] == "Santa Cruz" and sc["zone"]["zone"] == "7"                # no unit is named "Santa Cruz"
    assert "names a unit and a department" in ambiguous["error"] and "department:Cochabamba" in ambiguous["error"]
    assert pt["zone"]["name"] == "Potosí" and all("lo" not in x for x in pt["rows"])
    assert any(c.startswith("No interval") for c in pt["caveats"])


async def test_a_statistic_the_monthly_dataset_lacks_is_explained(mcp_call):
    a, b, c = await many(mcp_call, [("get_monthly_series", {"dataset": MR, "unit": EL_ALTO, "statistic": "share_lit"}),
                                    ("get_monthly_series", {"dataset": MO, "unit": EL_ALTO, "statistic": "share_litt"}),
                                    ("get_monthly_series", {"dataset": MO, "unit": EL_ALTO, "start": "2013-13"})])
    assert f"only in {MO}" in a["error"] and "cannot fix counts or shares" in a["error"] and "ntl_p90" in a["error"]
    assert "annual datasets only" in b["error"] and "dmsp-like-original" in b["error"]
    assert "01-12" in c["error"]


# ---------------------------------------------------------------------------------------------- seasonality
def profile(rows, years, linear=False):
    """The median across years of each month over (or minus) its year's 12-month mean."""
    per = {m: [] for m in range(1, 13)}
    used = []
    for y in years:
        vals = [rows[f"{y}-{m:02d}"] for m in range(1, 13)]
        mean = sum(vals) / 12
        if not linear and mean <= 0:
            continue
        used.append(y)
        for m, v in enumerate(vals, 1):
            per[m].append(v - mean if linear else v / mean)
    return used, [median(per[m]) for m in range(1, 13)]


async def test_seasonality_of_a_unit(mcp_call, site):
    r = await mcp_call("seasonality", dataset=MR, unit=EL_ALTO)
    P = mpanel(site["dist"], MR, EL_ALTO)
    vals = {p: num(x["ntl_mean_rh"]) for p, x in P.items()}
    assert [e["era"] for e in r["eras"]] == [1, 2]
    for e, years in zip(r["eras"], (range(1993, 2012), range(2013, 2025))):
        used, want = profile(vals, years)
        assert e["years_used"] == used == list(years) and e["full_years"] == [years[0], years[-1]]
        got = [x["value"] for x in e["profile"]]
        assert all(math.isclose(a, b, rel_tol=1e-9) for a, b in zip(got, want)) and len(got) == 12
        assert e["peak"]["value"] == max(got) and e["trough"]["value"] == min(got)
        for x in e["profile"]:
            n = sum(1 for y in used if P[f"{y}-{x['month']:02d}"]["flag_obs_gap"] == "1")
            assert x.get("flagged_years", {}).get("flag_obs_gap", 0) == n
    assert "ratio" in r["method"] or "over its year" in r["measure"]
    names_the_monthly_answer(r, MR, "ntl_mean")
    assert any("own profile" in c for c in r["caveats"]) and any("January 2017" in c for c in r["caveats"])


async def test_seasonality_of_a_share_is_a_difference(mcp_call, site):
    r = await mcp_call("seasonality", dataset=MO, unit="Bolivia", statistic="share_lit")
    A = maggregates(site["dist"], MO, "BO")
    vals = {p: num(x["share_lit"]) for p, x in A.items()}
    for e, years in zip(r["eras"], (range(1993, 2012), range(2013, 2025))):
        used, want = profile(vals, years, linear=True)
        assert e["years_used"] == used
        assert all(math.isclose(x["value"], w, rel_tol=1e-9, abs_tol=1e-15) for x, w in zip(e["profile"], want))
        assert "median_fire_light_share" in e["profile"][7]                                # August: fires
    assert "minus" in r["measure"]
    names_the_monthly_answer(r, MO, "share_lit")


async def test_seasonality_of_bolivia_is_close_to_the_data_guide(mcp_call):
    """DATA_GUIDE §8.1 of the reharmonized dataset averages each month's ratio over the era's full years; the tool takes
    the median, so the two differ a little."""
    guide = {1: [0.94, 0.96, 0.93, 0.98, 0.94, 0.97, 0.99, 1.06, 1.07, 1.08, 1.04, 1.03],
             2: [0.88, 0.89, 0.89, 0.99, 1.02, 1.04, 1.07, 1.10, 1.06, 1.05, 1.04, 0.97]}
    r = await mcp_call("seasonality", dataset=MR, unit="Bolivia")
    for e in r["eras"]:
        assert all(abs(x["value"] - g) < 0.06 for x, g in zip(e["profile"], guide[e["era"]])), e["profile"]
    e2 = r["eras"][1]
    assert e2["trough"]["month"] in ("January", "February", "March") and e2["peak"]["month"] in ("July", "August", "September")


async def test_seasonality_refuses_a_size(mcp_call):
    r = await mcp_call("seasonality", dataset=MO, unit=EL_ALTO, statistic="n_px")
    assert "no seasons" in r["error"]


# ---------------------------------------------------------------------------------------------- inequality (2.2)
async def test_get_inequality_of_a_month(mcp_call, site):
    """A unit's monthly inequality statistics (reharmonized: the _rh columns) and Bolivia's Theil parts, against the
    published panel.csv.gz and aggregates.csv."""
    u, z = await many(mcp_call, [("get_inequality", {"place": EL_ALTO, "dataset": MR, "period": "2020-06"}),
                                 ("get_inequality", {"place": "Bolivia", "dataset": MO, "period": "2010-01"})])
    P = mpanel(site["dist"], MR, EL_ALTO)["2020-06"]
    vals = {s["column"]: s["value"] for v in u["views"] for s in v["statistics"]}
    assert len(vals) == 12 and "ntl_gini_rh" in vals and "ntl_lpp_top10_rh" in vals
    assert all(close(x, num(P[c])) for c, x in vals.items())
    assert u["period"] == "2020-06" and u["era"] == 2 and u["frequency"] == "monthly" and u["version"] == VERSION
    assert close(u["context"]["pop_share_lit"], num(mpanel(site["dist"], MO, EL_ALTO)["2020-06"]["pop_share_lit"]))
    A = maggregates(site["dist"], MO, "BO")["2010-01"]
    assert set(z["decomposition"]) == {"ntl_theil", "ntl_pw_theil", "ntl_lpp_theil"} and z["era"] == 1
    for k, x in z["decomposition"].items():
        assert close(x["total"], num(A[k])) and close(x["within"], num(A[f"{k}_within"])) and close(x["between"], num(A[f"{k}_between"]))
    assert any(c.startswith("Monthly") for c in z["caveats"]) and "not evaluated" in z["report_as"]
