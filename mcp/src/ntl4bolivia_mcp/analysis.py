"""Ready-made analyses on the annual panels, for any statistic of any annual dataset, with the project's rules built in
(the monthly datasets have their own: monthly.py).

The seam policy, statistic by statistic. A change between two years in different satellite eras is never computed on
an original dataset:
  - a statistic that scales with light (statistics.json: reharmonized = 'scaled') switches to the reharmonized dataset
    of the same series ({series}-reharmonized, the same statistic), and the change comes with a 95 % interval and the
    evaluation's caveats (or, for a statistic other than ntl_mean and ntl_pw, the caveat that it was not evaluated):
      one unit      the interval of the era-1 value (value x exp(-/+1.96 link_sd of the statistic's family)), carried
                    to the log change
      an aggregate  for the additive statistics (ntl_mean, ntl_pw, ntl_sum, ntl_pc_census): sd of the aggregate's log
                    link error = sqrt(common^2 + idiosyncratic^2), where common = the sum over fifths of (the fifth's
                    share of the aggregate's era-1 light x its link_common_sd), added in full as DATA_GUIDE §8.1 says,
                    and idiosyncratic = sqrt(sum over units of (share x sqrt(link_sd^2 - link_common_sd^2))^2); for the
                    other statistics no interval (the zone's value is computed from its pixels, not from its units)
  - a statistic that does not scale (counts, lit shares, pop_share_lit, ntl_pw_tv) is refused: a link rescales light; it
    cannot fix counts or shares. So is an inequality statistic (reharmonized = 'recomputed': the CV, the Gini and the
    statistics of release 2.2), in every dataset: a change of satellite changes how light is spread among pixels, and no
    link undoes it. The answer gives the change within each era instead.
  - a size (n_px, n_px_all, pop_wp_2024) is not light: the seam does not apply to it.
Every answer names the dataset, the statistic and the dataset's version (every dataset is 2.2 in release 2.2),
and says 'not evaluated' for any statistic other than ntl_mean and ntl_pw.
"""
from __future__ import annotations

import math
from statistics import median

from . import DATA_VERSION
from .data import Z, Store, fold

NOT_SCALED = "a link rescales light; it cannot fix counts or shares"
NOT_SHAPE = ("an inequality statistic: a change of satellite changes how light is spread among pixels, and no link undoes "
             "that (INEQUALITY.md)")
NOT_EVALUATED = ("not evaluated: the common evaluation judged only ntl_mean and ntl_pw of each dataset; report {stat} as a "
                 "descriptive statistic")
ADDITIVE = {"ntl_mean": "n_px", "ntl_pw": "pop_wp_2024", "ntl_sum": None, "ntl_pc_census": "pop_census"}
BENCHMARKS = {
    "elec_rate": "census electrification rate (share of households with electricity)",
    "ln_pop_density": "log census population per km² of area",
    "asset_index": "census household asset index",
    "ids": "SDSN Bolivia index of sustainable development (atlas indicator index_sdg)",
}
DROP = ("cite", "sources", "version", "caveats", "report_as", "evaluation", "evaluated", "unit_of_measure", "column")


class AnalysisError(ValueError):
    pass


def dedup(xs: list[str]) -> list[str]:
    out = []
    for x in xs:
        if x and x not in out:
            out.append(x)
    return out


class Analyst:
    def __init__(self, store: Store):
        self.s = store

    # ------------------------------------------------------------------------------------------ helpers
    def meta(self, dataset: str) -> dict:
        return self.s.dataset(dataset)

    def annual_version(self) -> str:
        """The version of the annual datasets, as their own lines say (2.0 in release 2.1, when their data did not change)."""
        vs = {d.get("version") for d in self.s.datasets()} - {None}
        return vs.pop() if len(vs) == 1 else DATA_VERSION

    def stat(self, d: dict, statistic: str) -> dict:
        """The statistic (statistics.json) with its column in dataset d, or an error that lists d's statistics."""
        S = self.s.statistics()
        have = {x["id"]: x for x in d["statistics"]}
        if statistic in have:
            return {**S[statistic], "column": have[statistic]["column"], "unit_text": S[statistic]["units"].get(d["series"])}
        ids = ", ".join(have)
        if statistic in S:
            st = S[statistic]
            where = ", ".join(st["datasets"])
            if st["reharmonized"] == "original only" and d["kind"] == "reharmonized":
                why = (f"{statistic} does not scale with light ({NOT_SCALED}), so only the original datasets carry it ({where}); "
                       "use it there, within one era.")
            else:
                why = f"{statistic} is only in {where}."
            raise AnalysisError(f"{d['id']} has no statistic '{statistic}': {why} The statistics of {d['id']}: {ids}.")
        raise AnalysisError(f"unknown statistic '{statistic}'. The statistics of {d['id']}: {ids} (list_statistics describes them).")

    def era(self, d: dict, year: int) -> int:
        for e in d["eras"]:
            if e["from"] <= year <= e["to"]:
                return e["era"]
        raise AnalysisError(f"year {year} is outside 1992-2024")

    def check_years(self, st: dict, years: list[int]) -> None:
        a, b = st["years"]
        bad = [y for y in years if y is not None and not a <= y <= b]
        if bad:
            raise AnalysisError(f"{st['id']} exists for {a}-{b} only (asked: {', '.join(map(str, bad))})")

    def counterpart(self, d: dict) -> str:
        return f"{d['series']}-reharmonized"

    def windows(self, d: dict, st: dict) -> list[tuple[int, int]]:
        """The within-era windows of a series between full years (VIIRS-like 1993-2011 and 2013-2024; DMSP-like 1992-2013
        and 2014-2024), clipped to the years of the statistic; None where the statistic has no such window."""
        a, b = st["years"]
        e1, e2 = d["eras"]
        first = e1["from"] + 1 if e1["from"] in d["partial_years"] else e1["from"]
        out = []
        for lo, hi in ((first, d["seam"][0]), (d["seam"][1], e2["to"])):
            lo, hi = max(lo, a), min(hi, b)
            out.append((lo, hi) if lo < hi else None)
        return out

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

    def check_dept(self, dept: str | None) -> tuple[str, str] | None:
        """(department name, zone code) or None."""
        if not dept:
            return None
        names = {u["dept"]: str(u["dept_code"]) for u in self.s.units()}
        for n, code in names.items():
            if fold(n) == fold(dept) or dept.strip() == code:
                return n, code
        raise AnalysisError(f"unknown department '{dept}'; one of: {', '.join(sorted(names))}")

    def caveats_for(self, d: dict, st: dict, years: list[int]) -> list[str]:
        c = []
        years = [y for y in years if y is not None]
        part = [y for y in years if y in d["partial_years"]]
        if part:
            c.append(f"{', '.join(map(str, part))} covers April-December only (a partial year); use 1993 or 2013 as an endpoint.")
        lo, hi = min(years), max(years)
        if st["kind"] != "size" and lo < 2017 <= hi:
            if d["kind"] == "original":
                c.append("The window crosses January 2017, when the VIIRS input changed and dim units stepped up; the original "
                         "datasets do not correct it (use a 2017-2024 dummy or a window that does not cross 2017).")
            else:
                c.append("The window crosses January 2017, when the VIIRS input changed; this dataset corrects the step, but the "
                         "correction is an estimate.")
        if st.get("caveat"):
            c.append(f"{st['id']}: {st['caveat']}")
        if not st["evaluated"]:
            c.append(NOT_EVALUATED.format(stat=st["id"]).capitalize() + ".")
        return c

    def seam_caveats(self, used: dict, st: dict) -> list[str]:
        out = []
        if st["evaluated"]:
            lab = f"{used['id']}/{st['id']}"
            r = self.s.evaluation()["results"][lab]
            out.append("The common evaluation recommends no series for change across the seam: report the 95 % interval and say "
                       "that this use is not validated.")
            fails = [q for q, x in r["C1"]["by_fifth"].items() if x["fails"]]
            if fails:
                out.append(f"{lab} fails the seam test C1 in fifth(s) {', '.join(fails)} (1 = darkest): a residual seam remains there.")
            p = r["C2"]["power"]["0.5"]
            if p < 0.8:
                out.append(f"The seam test's power to detect a seam of 0.5 log points is {p:.2f} for {lab} (the evaluation requires "
                           "0.80): a pass does not prove the seam is gone.")
        else:
            head = "ntl_mean" if st["family"] == "mean" else "ntl_pw"
            out.append(f"{st['id']} is not evaluated: it is multiplied by its family's link, fitted on {head}, and its continuity "
                       "across the seam was not tested (QUALITY.md: the other statistics are linked, not tested).")
            chk = (st.get("seam_check") or {}).get(used["series"], {}).get("reharmonized")
            if chk:
                z, p = chk.get("z"), chk.get("rank_p")
                txt = (f"Descriptive seam check (DATA_GUIDE §8.8): in {used['id']} the median unit's change of {st['id']} across the "
                       f"seam is {chk.get('seam_median_change')} log points, z = {z} among the ordinary windows (rank p = {p}).")
                if p is not None and p <= 0.05:
                    txt += " It changes across the seam more than in ordinary windows: treat its change across the seam as unverified."
                out.append(txt)
        return out

    def envelope(self, result: dict, d: dict, st: dict, caveats: list[str], sources: list[str] | None = None) -> dict:
        col = next((x["column"] for x in d["statistics"] if x["id"] == st["id"]), st["id"])
        version = d.get("version", DATA_VERSION)      # the dataset's own version (an annual dataset was 2.0 in release 2.1)
        out = {**result, "dataset": d["id"], "statistic": st["id"], "column": col, "version": version,
               "unit_of_measure": st["units"].get(d["series"]), "evaluated": st["evaluated"]}
        if not st["evaluated"]:
            out["evaluation"] = NOT_EVALUATED.format(stat=st["id"])
        out["report_as"] = (f"{d['id']}, statistic {st['id']} (column {col}), NTL4Bolivia {version}"
                            + ("" if st["evaluated"] else "; not evaluated"))
        out["caveats"] = dedup(caveats)
        out["sources"] = (sources or []) + [self.s.base + f"data/{d['id']}/", self.s.base + f"docs/{d['id']}/data-guide/"]
        out["cite"] = d["cite"]
        return out

    def values(self, dataset: str, statistic: str, years: list[int], geo: str | None = None, dept: str | None = None) -> list[dict]:
        sql = ("SELECT p.geo_id, u.name, u.dept, u.fifth, p.year, p.era, p.value, p.lo, p.hi FROM panels p JOIN units u USING (geo_id) "
               "WHERE p.dataset = ? AND p.statistic = ? AND p.year IN (SELECT unnest(?::INTEGER[]))")
        args: list = [dataset, statistic, years]
        if geo:
            sql += " AND p.geo_id = ?"
            args.append(geo)
        if dept:
            sql += " AND u.dept = ?"
            args.append(dept)
        return self.s.query(sql + " ORDER BY p.geo_id, p.year", args)

    # ------------------------------------------------------------------------------------------ growth
    def growth(self, dataset: str, start: int, end: int, statistic: str = "ntl_mean", unit: str | None = None,
               department: str | None = None) -> dict:
        if start >= end:
            raise AnalysisError("start must be before end")
        d = self.meta(dataset)
        st = self.stat(d, statistic)
        self.check_years(st, [start, end])
        crosses = self.era(d, start) != self.era(d, end)
        used = d
        caveats: list[str] = []
        if crosses and st["kind"] == "size":
            caveats.append(f"{statistic} is a size, not light: the seam does not apply to it.")
        elif crosses and st["reharmonized"] == "recomputed":
            return self.refuse(d, st, start, end, unit, department)
        elif crosses:
            if d["kind"] == "original":
                if st["reharmonized"] != "scaled":
                    return self.refuse(d, st, start, end, unit, department)
                used = self.meta(self.counterpart(d))
                st = self.stat(used, statistic)
                caveats.append(f"{start}-{end} crosses the {d['series']} seam ({d['seam'][0]} to {d['seam'][1]}), so the change of "
                               f"{statistic} is computed on {used['id']} (the reharmonized dataset of the same series, column "
                               f"{st['column']}), not on {dataset}.")
            caveats += self.seam_caveats(used, st)
        caveats += self.caveats_for(used, st, [start, end])
        dept = self.check_dept(department)
        interval = crosses and used["kind"] == "reharmonized" and st["reharmonized"] == "scaled"
        if unit:
            u = self.unit(unit)
            rows = {r["year"]: r for r in self.values(used["id"], statistic, [start, end], geo=u["geo_id"])}
            a, b = rows[start], rows[end]
            res = {"unit": {"geo_id": u["geo_id"], "name": u["name"], "dept": u["dept"], "fifth": u["fifth"]},
                   "start": start, "end": end, "value_start": a["value"], "value_end": b["value"], "dataset_used": used["id"]}
            if a["value"] is not None and b["value"] is not None:
                res["difference"] = b["value"] - a["value"]
            if not (a["value"] and b["value"] and a["value"] > 0 and b["value"] > 0):
                res["log_change"] = None
                caveats.append("The value is 0 or missing at one end: a log change is not defined. Compare levels, or choose other years.")
                if interval and a["value"] == 0:
                    caveats.append("In era 1 a reharmonized value of 0 is 0 x link: the era-1 source is dark there.")
            else:
                res["log_change"] = math.log(b["value"] / a["value"])
                res["percent_change"] = 100 * (math.exp(res["log_change"]) - 1)
                if interval and a["lo"] is not None and a["hi"] is not None and a["lo"] > 0:
                    res["interval_95"] = [math.log(b["value"] / a["hi"]), math.log(b["value"] / a["lo"])]
                    res["interval_method"] = (f"the era-1 value's 95 % interval (value x exp(-/+1.96 link_sd_{st['family']})), "
                                              "carried to the log change")
            if st["scale"] == "linear":
                caveats.append(f"{statistic} is on a linear scale (a share or a ratio): its difference is often easier to read than its log change.")
            return self.envelope(res, used, st, caveats)
        res = self.aggregate_growth(used, st, start, end, interval, dept)
        return self.envelope(res, used, st, caveats + res.pop("_caveats"))

    def refuse(self, d: dict, st: dict, start: int, end: int, unit: str | None, department: str | None) -> dict:
        a, b = d["seam"]
        parts = [(s0, s1) for s0, s1 in ((start, a), (b, end)) if s0 < s1]
        within = []
        for s0, s1 in parts:
            r = self.growth(d["id"], s0, s1, st["id"], unit=unit, department=department)
            within.append({k: v for k, v in r.items() if k not in DROP})
            within[-1]["caveats"] = [c for c in r["caveats"] if not c.startswith(st["id"] + ":") and not c.startswith("Not evaluated")]
        why = (f"{st['id']} is {NOT_SHAPE}" if st["reharmonized"] == "recomputed" else
               f"{st['id']} has no reharmonized counterpart: {NOT_SCALED}")
        msg = (f"Refused: {start}-{end} crosses the {d['series']} seam ({a} to {b}), and {why}. "
               + ("Its change within each era is in within_each_era." if within else "Choose a window inside one era."))
        cav = [f"Do not join the two eras of {st['id']}: era 1 and era 2 come from different satellites, and {st['id']} "
               "(a count, a share above a threshold, or a shape of the light) changes with the satellite."]
        cav += self.caveats_for(d, st, [start, end])
        out = self.envelope({"error": msg, "start": start, "end": end, "within_each_era": within}, d, st, cav)
        return out

    def zone_values(self, dataset: str, statistic: str, year: int) -> dict[str, float]:
        return {r["zone"]: r["value"] for r in self.s.query(
            "SELECT zone, value FROM aggregates WHERE dataset = ? AND statistic = ? AND year = ?", [dataset, statistic, year])}

    def weights(self, dataset: str, col: str | None, year: int) -> dict[str, float]:
        if col is None:
            return {u["geo_id"]: 1.0 for u in self.s.units()}
        if col == "pop_census":
            rows = self.s.query("SELECT geo_id, pop_census AS w FROM census_annual WHERE year = ?", [year])
        else:
            rows = self.s.query("SELECT geo_id, value AS w FROM panels WHERE dataset = ? AND statistic = ? AND year = ?", [dataset, col, year])
        return {r["geo_id"]: r["w"] or 0.0 for r in rows}

    def aggregate_growth(self, used: dict, st: dict, start: int, end: int, interval: bool, dept: tuple | None) -> dict:
        zone = dept[1] if dept else "BO"
        a0 = self.zone_values(used["id"], st["id"], start).get(zone)
        a1 = self.zone_values(used["id"], st["id"], end).get(zone)
        cav: list[str] = []
        res = {"scope": dept[0] if dept else "Bolivia", "zone": zone, "start": start, "end": end, "dataset_used": used["id"],
               "aggregate_rule": "the statistic over all the zone's member pixels (data/aggregates.csv)",
               "aggregate_start": a0, "aggregate_end": a1,
               "log_change": math.log(a1 / a0) if a0 and a1 and a0 > 0 and a1 > 0 else None}
        if a0 is not None and a1 is not None:
            res["difference"] = a1 - a0
        else:
            cav.append(f"data/aggregates.csv has no value of {st['id']} for {res['scope']} in {start} or {end}; the units' values are "
                       "summarised below.")
        if res["log_change"] is not None:
            res["percent_change"] = 100 * (math.exp(res["log_change"]) - 1)
        r0 = [r for r in self.values(used["id"], st["id"], [start], dept=dept[0] if dept else None) if r["value"] is not None]
        r1 = {r["geo_id"]: r["value"] for r in self.values(used["id"], st["id"], [end], dept=dept[0] if dept else None)}
        dl = [math.log(r1[r["geo_id"]] / r["value"]) for r in r0 if r["value"] > 0 and (r1.get(r["geo_id"]) or 0) > 0]
        res["units"] = len(r0)
        res["units_positive_both_years"] = len(dl)
        res["median_unit_log_change"] = median(dl) if dl else None
        if len(r0) - len(dl):
            cav.append(f"{len(r0) - len(dl)} of {len(r0)} units are 0 or missing at one end or both; the median unit change uses the "
                       f"{len(dl)} positive at both ends.")
        if interval and res["log_change"] is not None:
            if st["id"] in ADDITIVE:
                w0 = self.weights(used["id"], ADDITIVE[st["id"]], start)
                L = {r["geo_id"]: r for r in self.s.query("SELECT geo_id, link_sd, link_common_sd, fifth FROM links WHERE dataset = ? "
                                                          "AND family = ?", [used["id"], st["family"]])}
                tot = sum(r["value"] * w0.get(r["geo_id"], 0) for r in r0)
                if tot > 0:
                    byq: dict[int, float] = {}
                    csd: dict[int, float] = {}
                    idio = 0.0
                    for r in r0:
                        g = r["geo_id"]
                        s_ = r["value"] * w0.get(g, 0) / tot
                        q = L[g]["fifth"]
                        byq[q] = byq.get(q, 0) + s_
                        csd[q] = L[g]["link_common_sd"]
                        idio += (s_ * math.sqrt(max(L[g]["link_sd"] ** 2 - L[g]["link_common_sd"] ** 2, 0))) ** 2
                    common = sum(byq[q] * csd[q] for q in byq)
                    sd = math.sqrt(common ** 2 + idio)
                    res["interval_95"] = [res["log_change"] - Z * sd, res["log_change"] + Z * sd]
                    res["interval_method"] = (f"+-1.96 sd, sd = sqrt(common^2 + idiosyncratic^2): the link_common_sd_{st['family']} of "
                                              "each fifth added in full, weighted by the fifth's share of the start-year light, plus "
                                              "the units' own link errors")
            else:
                cav.append(f"No interval: the aggregate of {st['id']} is computed from all the zone's pixels, not as an average of its "
                           f"units, so the units' link errors cannot be combined simply. The link error does not average out below "
                           f"link_common_sd_{st['family']} (QUALITY.md, aggregates): treat this change across the seam as unverified.")
        return {**res, "_caveats": cav}

    # ------------------------------------------------------------------------------------------ ranks, departments, units
    def rank(self, dataset: str, year: int, statistic: str = "ntl_mean", n: int = 10, department: str | None = None,
             order: str = "desc", start: int | None = None) -> dict:
        d = self.meta(dataset)
        st = self.stat(d, statistic)
        self.check_years(st, [year, start])
        dept = self.check_dept(department)
        n = max(1, min(int(n), 343))
        caveats = self.caveats_for(d, st, [year] + ([start] if start else []))
        if start is None:
            rows = [r for r in self.values(dataset, statistic, [year], dept=dept[0] if dept else None) if r["value"] is not None]
            rows.sort(key=lambda r: (-r["value"], r["geo_id"]) if order == "desc" else (r["value"], r["geo_id"]))
            out = [{"rank": k + 1, "geo_id": r["geo_id"], "name": r["name"], "dept": r["dept"], "value": r["value"],
                    **({"lo": r["lo"], "hi": r["hi"]} if r["lo"] is not None and r["era"] == 1 else {})} for k, r in enumerate(rows[:n])]
            res = {"by": "level", "year": year, "scope": dept[0] if dept else "Bolivia", "order": order, "rows": out,
                   "units_with_a_value": len(rows)}
            if any("lo" in r for r in out):
                caveats.append("lo, hi: the era-1 95 % interval of each value; ranks that overlap are not distinguishable.")
        else:
            if start >= year:
                raise AnalysisError("start must be before year")
            if st["kind"] != "size" and self.era(d, start) != self.era(d, year):
                if st["reharmonized"] == "scaled":
                    raise AnalysisError(f"{start}-{year} crosses the {d['series']} seam: rank {statistic} by growth within one era, or use "
                                        f"growth() on {self.counterpart(d)} for one unit at a time, with its interval.")
                why = NOT_SHAPE if st["reharmonized"] == "recomputed" else NOT_SCALED
                raise AnalysisError(f"{start}-{year} crosses the {d['series']} seam, and {statistic} cannot be compared across it "
                                    f"({why}): rank its growth within one era.")
            v: dict[str, dict] = {}
            for r in self.values(dataset, statistic, [start, year], dept=dept[0] if dept else None):
                v.setdefault(r["geo_id"], {}).update({r["year"]: r["value"], "name": r["name"], "dept": r["dept"]})
            g = [(k, x) for k, x in v.items() if (x.get(start) or 0) > 0 and (x.get(year) or 0) > 0]
            rows = sorted(((math.log(x[year] / x[start]), k, x) for k, x in g), key=lambda t: (-t[0], t[1]) if order == "desc" else (t[0], t[1]))
            out = [{"rank": i + 1, "geo_id": k, "name": x["name"], "dept": x["dept"], "log_change": lc} for i, (lc, k, x) in enumerate(rows[:n])]
            res = {"by": "growth", "start": start, "end": year, "scope": dept[0] if dept else "Bolivia", "order": order, "rows": out,
                   "units_ranked": len(g), "units_zero_or_missing_at_an_end": len(v) - len(g)}
        res["note"] = "rank 1 = largest" if order == "desc" else "rank 1 = smallest"
        return self.envelope(res, d, st, caveats)

    def department_summary(self, dataset: str, year: int, statistic: str = "ntl_mean") -> dict:
        d = self.meta(dataset)
        st = self.stat(d, statistic)
        self.check_years(st, [year])
        Z_ = {r["zone"]: r for r in self.s.query("SELECT zone, level, name, value FROM aggregates WHERE dataset = ? AND statistic = ? "
                                                 "AND year = ?", [dataset, statistic, year])}
        rows = self.values(dataset, statistic, [year])
        out = []
        for zone, z in Z_.items():
            if zone == "BO":
                continue
            ur = [r for r in rows if r["dept"] == z["name"] and r["value"] is not None]
            best = max(ur, key=lambda r: (r["value"], r["geo_id"])) if ur else None
            out.append({"dept": z["name"], "zone": zone, "value": z["value"], "units": len(ur), "units_zero": sum(1 for r in ur if r["value"] == 0),
                        "brightest_unit": best and {"name": best["name"], "geo_id": best["geo_id"], "value": best["value"]}})
        out.sort(key=lambda x: -(x["value"] if x["value"] is not None else -math.inf))
        return self.envelope({"year": year, "national": Z_.get("BO", {}).get("value"),
                              "aggregate_rule": "the statistic over all the zone's member pixels (data/aggregates.csv); for the plain and "
                                                "PW means, the average of the units weighted by n_px and by pop_wp_2024",
                              "departments": out, "brightest_unit_note": "brightest_unit: the unit with the largest value of the statistic"},
                             d, st, self.caveats_for(d, st, [year]))

    def unit_summary(self, unit: str, statistic: str = "ntl_mean") -> dict:
        u = self.unit(unit)
        S = self.s.statistics()
        if statistic not in S:
            raise AnalysisError(f"unknown statistic '{statistic}'; one of: {', '.join(S)}")
        st = S[statistic]
        out = {}
        for line in self.s.datasets():
            d = self.meta(line["id"])
            try:
                std = self.stat(d, statistic)
            except AnalysisError as e:
                out[d["id"]] = {"available": False, "reason": str(e).split(" The statistics of")[0]}
                continue
            v = {r["year"]: r for r in self.values(d["id"], statistic, list(range(1992, 2025)), geo=u["geo_id"])}
            last = st["years"][1]
            e = {"available": True, "column": std["column"], "unit_of_measure": std["unit_text"], f"value_{last}": v[last]["value"]}
            for k, w in enumerate(self.windows(d, st), 1):
                if w is None:
                    e[f"era{k}"] = None
                    continue
                a, b = w
                va, vb = v[a]["value"], v[b]["value"]
                e[f"era{k}"] = {"from": a, "to": b, "value_from": va, "value_to": vb,
                                "log_change": (math.log(vb / va) if va and vb and va > 0 and vb > 0 else None)}
            if v[last]["value"] is not None:
                rk = self.s.query("SELECT count(*) + 1 AS r FROM panels WHERE dataset = ? AND statistic = ? AND year = ? AND value > ?",
                                  [d["id"], statistic, last, v[last]["value"]])
                e[f"rank_{last}"] = rk[0]["r"]
            out[d["id"]] = e
        census = self.s.query("SELECT year, pop_census, elec_rate FROM census WHERE geo_id = ? ORDER BY year", [u["geo_id"]])
        version = self.annual_version()
        cav = ["Growth is within one era only (endpoints 1993/2011 and 2013/2024 for VIIRS-like, 1992/2013 and 2014/2024 for "
               "DMSP-like). For a change across the seam use growth(), which switches to the reharmonized dataset for a statistic "
               "that scales with light and refuses one that does not.",
               f"rank_{st['years'][1]}: 1 = largest of 343 (ties share the better rank)."]
        if st.get("caveat"):
            cav.append(f"{statistic}: {st['caveat']}")
        if not st["evaluated"]:
            cav.append(NOT_EVALUATED.format(stat=statistic).capitalize() + ".")
        return {"unit": u, "statistic": statistic, "label": st["label"], "evaluated": st["evaluated"],
                **({} if st["evaluated"] else {"evaluation": NOT_EVALUATED.format(stat=statistic)}),
                "datasets": out, "census": census, "version": version, "caveats": cav,
                "report_as": f"<dataset>, statistic {statistic}, NTL4Bolivia {version}" + ("" if st["evaluated"] else "; not evaluated"),
                "sources": [self.s.base + f"municipality/{u['ine_mun_id']}/", self.s.base + f"api/v2/units/{u['geo_id']}.json"],
                "cite": "Cite the dataset you use (each dataset's 'cite' in describe_dataset): " + self.s.base + "cite/"}

    # ------------------------------------------------------------------------------------------ benchmarks
    def correlate(self, dataset: str, benchmark: str, year: int, statistic: str = "ntl_mean", within_department: bool = True) -> dict:
        if benchmark not in BENCHMARKS:
            raise AnalysisError(f"benchmark must be one of {', '.join(BENCHMARKS)}")
        d = self.meta(dataset)
        st = self.stat(d, statistic)
        self.check_years(st, [year])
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
        log = st["scale"] == "log"
        rows = [r for r in self.values(dataset, statistic, [year]) if r["geo_id"] in B and r["value"] is not None
                and (r["value"] > 0 or not log)]
        x = _ranks([r["value"] for r in rows])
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
        res = {"benchmark": benchmark, "benchmark_description": BENCHMARKS[benchmark], "year": year,
               "within_department": within_department, "rho": rho, "n": len(rows),
               "method": f"Spearman correlation of {statistic} with the benchmark"
                         + (", ranks demeaned within department" if within_department else "")
                         + ("; units at 0 in that year left out (as a log would)" if log else "")}
        cav = self.caveats_for(d, st, [year])
        if st["evaluated"]:
            ev = self.s.evaluation()["results"][f"{dataset}/{statistic}"]["C5"]["rho"].get(f"{benchmark} {year}")
            if ev:
                res["evaluation_C5"] = {"rho": ev["rho"], "ci_95": ev["ci"], "n": ev["n"],
                                        "note": "the evaluation's value (partial Spearman within departments, province-cluster bootstrap CI)"}
        else:
            cav.append(f"No evaluation value to compare: {statistic} was not evaluated (only ntl_mean and ntl_pw were).")
        cav.append("A correlation across units says that higher units tend to score higher on the benchmark, not how much.")
        return self.envelope(res, d, st, cav)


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
