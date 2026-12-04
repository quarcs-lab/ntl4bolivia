"""Ready-made analyses on the panels, with the project's rules built in.

The seam policy: a change between two years in different satellite eras is never computed on an original dataset. The
analysis switches to the reharmonized dataset of the same series and weight, and reports the change with its 95 %
interval and the common evaluation's caveat (no dataset is validated for change across the seam in version 1.0).
  one unit      the interval of the era-1 value (`lo`, `hi` = value x exp(+-1.96 link_sd)) carried to the log change
  an aggregate  sd of the aggregate's log link error = sqrt(common^2 + idiosyncratic^2), where common = the sum over fifths
                of (the fifth's share of the aggregate's era-1 light x its link_common_sd), added in full as DATA_GUIDE §8.1
                says, and idiosyncratic = sqrt(sum over units of (share x sqrt(link_sd^2 - link_common_sd^2))^2)
"""
from __future__ import annotations

import math
from statistics import median

from . import DATA_VERSION
from .data import Store, fold

Z = 1.959963984540054
BENCHMARKS = {
    "elec_rate": "census electrification rate (share of households with electricity)",
    "ln_pop_density": "log census population per km² of area",
    "asset_index": "census household asset index",
    "ids": "SDSN Bolivia index of sustainable development (atlas indicator index_sdg)",
}


class AnalysisError(ValueError):
    pass


class Analyst:
    def __init__(self, store: Store):
        self.s = store

    # ------------------------------------------------------------------------------------------ helpers
    def meta(self, dataset: str) -> dict:
        return self.s.dataset(dataset)

    def era(self, d: dict, year: int) -> int:
        for e in d["eras"]:
            if e["from"] <= year <= e["to"]:
                return e["era"]
        raise AnalysisError(f"year {year} is outside 1992-2024")

    def counterpart(self, d: dict) -> str:
        return f"{d['series']}-reharmonized-{d['weight']}"

    def unit(self, ref: str) -> dict:
        """A unit by geo_id, INE code or exact (accent-insensitive) name; ambiguous or unknown names raise."""
        U = self.s.units()
        r = (ref or "").strip()
        for u in U:
            if r == u["geo_id"] or r.zfill(6) == u["ine_mun_id"]:
                return u
        hits = [u for u in U if fold(u["name"]) == fold(r)]
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            raise AnalysisError(f"'{ref}' names {len(hits)} units: " + "; ".join(f"{u['name']} ({u['dept']}, geo_id {u['geo_id']})" for u in hits)
                                + ". Pass the geo_id.")
        raise AnalysisError(f"no unit '{ref}'; use find_unit to search by part of the name")

    def caveats_for(self, d: dict, years: list[int], used: str | None = None) -> list[str]:
        c = []
        if any(y in d["partial_years"] for y in years):
            c.append(f"{', '.join(str(y) for y in years if y in d['partial_years'])} covers April-December only (a partial year); "
                     "use 1993 or 2013 as an endpoint.")
        lo, hi = min(years), max(years)
        if (used or d["id"]).find("original") >= 0 and lo < 2017 <= hi:
            c.append("The window crosses January 2017, when the VIIRS input changed and dim units stepped up; the original "
                     "datasets do not correct it (use a 2017-2024 dummy or a window that does not cross 2017).")
        return c

    def seam_caveat(self, used: str) -> list[str]:
        ev = self.s.json("api/v1/evaluation.json")
        r = ev["results"][used]
        out = ["The common evaluation recommends no dataset for change across the seam in version 1.0: report the 95 % interval "
               "and say that this use is not validated."]
        fails = [q for q, x in r["C1"]["by_fifth"].items() if x["fails"]]
        if fails:
            out.append(f"{used} fails the seam test C1 in fifth(s) {', '.join(fails)} (1 = darkest): a residual seam remains there.")
        p = r["C2"]["power"]["0.5"]
        if p < 0.8:
            out.append(f"The seam test's power to detect a seam of 0.5 log points is {p:.2f} for {used} (the evaluation requires 0.80): "
                       "a pass does not prove the seam is gone.")
        return out

    def envelope(self, result: dict, dataset: str, caveats: list[str], sources: list[str] | None = None) -> dict:
        d = self.meta(dataset)
        return {**result, "dataset": dataset, "version": DATA_VERSION, "caveats": caveats,
                "sources": (sources or []) + [self.s.base + f"data/{dataset}/", self.s.base + f"docs/{dataset}/data-guide/"],
                "cite": d["cite"]}

    def values(self, dataset: str, years: list[int], geo: str | None = None, dept: str | None = None) -> list[dict]:
        sql = ("SELECT p.geo_id, u.name, u.dept, u.fifth, p.year, p.value, p.lo, p.hi, p.dark FROM panels p JOIN units u USING (geo_id) "
               "WHERE p.dataset = ? AND p.year IN (SELECT unnest(?::INTEGER[]))")
        args: list = [dataset, years]
        if geo:
            sql += " AND p.geo_id = ?"
            args.append(geo)
        if dept:
            sql += " AND lower(u.dept) = lower(?)"
            args.append(dept)
        return self.s.query(sql + " ORDER BY p.geo_id, p.year", args)

    def check_dept(self, dept: str | None) -> str | None:
        if not dept:
            return None
        names = sorted({u["dept"] for u in self.s.units()})
        for n in names:
            if fold(n) == fold(dept):
                return n
        raise AnalysisError(f"unknown department '{dept}'; one of: {', '.join(names)}")

    # ------------------------------------------------------------------------------------------ growth
    def growth(self, dataset: str, start: int, end: int, unit: str | None = None, department: str | None = None) -> dict:
        if start >= end:
            raise AnalysisError("start must be before end")
        d = self.meta(dataset)
        e0, e1 = self.era(d, start), self.era(d, end)
        crosses = e0 != e1
        used = dataset
        caveats: list[str] = []
        switched = None
        if crosses and d["kind"] == "original":
            used = self.counterpart(d)
            switched = (f"{start}-{end} crosses the {d['series']} seam ({d['seam'][0]} to {d['seam'][1]}), so the change is computed on "
                        f"{used} (the reharmonized dataset of the same series and weight), not on {dataset}.")
            caveats.append(switched)
        if crosses:
            caveats += self.seam_caveat(used)
        caveats += self.caveats_for(d, [start, end], used)
        dept = self.check_dept(department)
        if unit:
            u = self.unit(unit)
            rows = {r["year"]: r for r in self.values(used, [start, end], geo=u["geo_id"])}
            a, b = rows[start], rows[end]
            res = {"unit": {"geo_id": u["geo_id"], "name": u["name"], "dept": u["dept"], "fifth": u["fifth"]},
                   "start": start, "end": end, "value_start": a["value"], "value_end": b["value"], "dataset_used": used}
            if not (a["value"] and b["value"] and a["value"] > 0 and b["value"] > 0):
                res["log_change"] = None
                caveats.append("The unit is dark (0) at one end: a log change is not defined. Compare levels, or choose other years.")
            else:
                res["log_change"] = math.log(b["value"] / a["value"])
                res["percent_change"] = 100 * (math.exp(res["log_change"]) - 1)
                if crosses and a["lo"] is not None and a["hi"] is not None and a["lo"] > 0:
                    res["interval_95"] = [math.log(b["value"] / a["hi"]), math.log(b["value"] / a["lo"])]
                    res["interval_method"] = "the era-1 value's 95 % interval (lo, hi), carried to the log change"
                if a.get("dark"):
                    caveats.append("The era-1 source is dark for this unit in the start year; the reharmonized value is 0 times the link.")
            return self.envelope(res, used, caveats)
        # an aggregate
        res = self.aggregate_growth(d, used, start, end, crosses, dept)
        return self.envelope(res, used, caveats + res.pop("_caveats"))

    def weights(self, series: str, weight: str, year: int) -> dict[str, float]:
        col = "n_px" if weight == "mean" else "pop_wp_2024"
        return {r["geo_id"]: r["w"] for r in self.s.query(f"SELECT geo_id, {col} AS w FROM weights WHERE series = ? AND year = ?", [series, year])}

    def aggregate(self, d: dict, used: str, year: int, dept: str | None) -> tuple[float | None, list[dict], dict]:
        w = self.weights(d["series"], d["weight"], year)
        rows = [r for r in self.values(used, [year], dept=dept) if r["value"] is not None]
        num = sum(r["value"] * w[r["geo_id"]] for r in rows)
        den = sum(w[r["geo_id"]] for r in rows)
        return (num / den if den > 0 else None), rows, w

    def aggregate_growth(self, d: dict, used: str, start: int, end: int, crosses: bool, dept: str | None) -> dict:
        a0, r0, w0 = self.aggregate(d, used, start, dept)
        a1, r1, _ = self.aggregate(d, used, end, dept)
        cav: list[str] = []
        res = {"scope": dept or "Bolivia", "start": start, "end": end, "dataset_used": used,
               "aggregate_rule": f"sum(value x weight) / sum(weight), weight = {'land pixels (n_px)' if d['weight'] == 'mean' else 'WorldPop 2024 population'}",
               "aggregate_start": a0, "aggregate_end": a1,
               "log_change": math.log(a1 / a0) if a0 and a1 and a0 > 0 and a1 > 0 else None}
        if res["log_change"] is not None:
            res["percent_change"] = 100 * (math.exp(res["log_change"]) - 1)
        v1 = {r["geo_id"]: r["value"] for r in r1}
        dl = [math.log(v1[r["geo_id"]] / r["value"]) for r in r0 if r["value"] > 0 and v1.get(r["geo_id"], 0) > 0]
        res["units"] = len(r0)
        res["units_lit_both_years"] = len(dl)
        res["median_unit_log_change"] = median(dl) if dl else None
        dark = len(r0) - len(dl)
        if dark:
            cav.append(f"{dark} of {len(r0)} units are dark (0) at one end or both; the median unit change uses the {len(dl)} lit at both ends.")
        if crosses and "reharmonized" in used:
            L = {r["geo_id"]: r for r in self.s.query("SELECT geo_id, link_sd, link_common_sd, fifth FROM links WHERE dataset = ?", [used])}
            tot = sum(r["value"] * w0[r["geo_id"]] for r in r0)
            if tot > 0 and res["log_change"] is not None:
                share = {r["geo_id"]: r["value"] * w0[r["geo_id"]] / tot for r in r0}
                byq: dict[int, float] = {}
                csd: dict[int, float] = {}
                idio = 0.0
                for g, s_ in share.items():
                    q = L[g]["fifth"]
                    byq[q] = byq.get(q, 0) + s_
                    csd[q] = L[g]["link_common_sd"]
                    idio += (s_ * math.sqrt(max(L[g]["link_sd"] ** 2 - L[g]["link_common_sd"] ** 2, 0))) ** 2
                common = sum(byq[q] * csd[q] for q in byq)
                sd = math.sqrt(common ** 2 + idio)
                res["interval_95"] = [res["log_change"] - Z * sd, res["log_change"] + Z * sd]
                res["interval_method"] = ("+-1.96 sd, sd = sqrt(common^2 + idiosyncratic^2): the link_common_sd of each fifth added in full, "
                                          "weighted by the fifth's share of the start-year light, plus the units' own link errors")
        return {**res, "_caveats": cav}

    # ------------------------------------------------------------------------------------------ ranks, departments
    def rank(self, dataset: str, year: int, n: int = 10, department: str | None = None, order: str = "desc",
             start: int | None = None) -> dict:
        d = self.meta(dataset)
        dept = self.check_dept(department)
        n = max(1, min(int(n), 343))
        caveats = self.caveats_for(d, [year] + ([start] if start else []))
        if start is None:
            rows = [r for r in self.values(dataset, [year], dept=dept) if r["value"] is not None]
            rows.sort(key=lambda r: (-r["value"], r["geo_id"]) if order == "desc" else (r["value"], r["geo_id"]))
            out = [{"rank": k + 1, "geo_id": r["geo_id"], "name": r["name"], "dept": r["dept"], "value": r["value"],
                    **({"lo": r["lo"], "hi": r["hi"]} if r["lo"] is not None else {})} for k, r in enumerate(rows[:n])]
            res = {"by": "level", "year": year, "scope": dept or "Bolivia", "order": order, "rows": out, "unit": d["unit"]}
        else:
            if self.era(d, start) != self.era(d, year):
                raise AnalysisError(f"{start}-{year} crosses the seam of {d['series']}: rank growth within one era, or use growth() "
                                    "on a reharmonized dataset for one unit at a time, with its interval.")
            v = {}
            for r in self.values(dataset, [start, year], dept=dept):
                v.setdefault(r["geo_id"], {}).update({r["year"]: r["value"], "name": r["name"], "dept": r["dept"]})
            g = [(k, x) for k, x in v.items() if (x.get(start) or 0) > 0 and (x.get(year) or 0) > 0]
            rows = sorted(((math.log(x[year] / x[start]), k, x) for k, x in g), key=lambda t: (-t[0], t[1]) if order == "desc" else (t[0], t[1]))
            out = [{"rank": i + 1, "geo_id": k, "name": x["name"], "dept": x["dept"], "log_change": lc} for i, (lc, k, x) in enumerate(rows[:n])]
            res = {"by": "growth", "start": start, "end": year, "scope": dept or "Bolivia", "order": order, "rows": out,
                   "units_ranked": len(g), "units_dark_at_an_end": len(v) - len(g)}
        res["note"] = "rank 1 = largest" if order == "desc" else "rank 1 = smallest"
        return self.envelope(res, dataset, caveats)

    def department_summary(self, dataset: str, year: int) -> dict:
        d = self.meta(dataset)
        depts = sorted({u["dept"] for u in self.s.units()})
        out = []
        for dp in depts:
            a, rows, _ = self.aggregate(d, dataset, year, dp)
            best = max(rows, key=lambda r: (r["value"], r["geo_id"])) if rows else None
            out.append({"dept": dp, "units": len(rows), "aggregate": a, "units_dark": sum(1 for r in rows if r["value"] == 0),
                        "brightest_unit": best and {"name": best["name"], "geo_id": best["geo_id"], "value": best["value"]}})
        nat, rows, _ = self.aggregate(d, dataset, year, None)
        out.sort(key=lambda x: -(x["aggregate"] or 0))
        return self.envelope({"year": year, "unit": d["unit"], "national": nat,
                              "aggregate_rule": f"sum(value x weight) / sum(weight), weight = {'land pixels' if d['weight'] == 'mean' else 'WorldPop 2024 population'}",
                              "departments": out}, dataset, self.caveats_for(d, [year]))

    # ------------------------------------------------------------------------------------------ benchmarks
    def correlate(self, dataset: str, benchmark: str, year: int, within_department: bool = True) -> dict:
        if benchmark not in BENCHMARKS:
            raise AnalysisError(f"benchmark must be one of {', '.join(BENCHMARKS)}")
        d = self.meta(dataset)
        if benchmark in ("elec_rate", "ln_pop_density"):
            years = [r["year"] for r in self.s.query("SELECT DISTINCT year FROM census ORDER BY 1")]
            src = ("SELECT c.geo_id, " + ("c.elec_rate" if benchmark == "elec_rate" else "ln(c.pop_census / u.area_km2)")
                   + " AS b FROM census c JOIN units u USING (geo_id) WHERE c.year = ?")
        elif benchmark == "asset_index":
            years = [r["year"] for r in self.s.query("SELECT DISTINCT year FROM census_assets ORDER BY 1")]
            src = "SELECT geo_id, asset_index AS b FROM census_assets WHERE year = ?"
        else:
            years = [r["year"] for r in self.s.query("SELECT DISTINCT year FROM atlas WHERE indicator = 'index_sdg' ORDER BY 1")]
            src = "SELECT geo_id, value AS b FROM atlas WHERE indicator = 'index_sdg' AND year = ?"
        if year not in years:
            raise AnalysisError(f"{benchmark} exists for {', '.join(map(str, years))}")
        B = {r["geo_id"]: r["b"] for r in self.s.query(src, [year]) if r["b"] is not None and math.isfinite(r["b"])}
        rows = [r for r in self.values(dataset, [year]) if r["geo_id"] in B and r["value"] is not None and r["value"] > 0]
        x = _ranks([math.log(r["value"]) for r in rows])
        y = _ranks([B[r["geo_id"]] for r in rows])
        if within_department:
            for arr in (x, y):
                by: dict[str, list[int]] = {}
                for k, r in enumerate(rows):
                    by.setdefault(r["dept"], []).append(k)
                for ks in by.values():
                    m = sum(arr[k] for k in ks) / len(ks)
                    for k in ks:
                        arr[k] -= m
        rho = _pearson(x, y)
        ev = self.s.json("api/v1/evaluation.json")["results"][dataset]["C5"]["rho"].get(f"{benchmark} {year}")
        res = {"benchmark": benchmark, "benchmark_description": BENCHMARKS[benchmark], "year": year,
               "within_department": within_department, "rho": rho, "n": len(rows),
               "method": "Spearman correlation of ln(light) with the benchmark" + (", ranks demeaned within department" if within_department else "")
                         + "; units dark (0) in that year left out"}
        if ev:
            res["evaluation_C5"] = {"rho": ev["rho"], "ci_95": ev["ci"], "n": ev["n"],
                                    "note": "the evaluation's value (partial Spearman within departments, province-cluster bootstrap CI)"}
        cav = self.caveats_for(d, [year])
        cav.append("A correlation across units says that brighter units tend to score higher on the benchmark, not how much.")
        return self.envelope(res, dataset, cav)


def _ranks(v: list[float]) -> list[float]:
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def _pearson(x: list[float], y: list[float]) -> float | None:
    n = len(x)
    if n < 3:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None
