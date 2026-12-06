"""The monthly datasets (NTL4Bolivia 2.1): one place's months of one statistic, and its seasonal profile within each era.

The place is a unit (geo_id, INE code or exact name, matched as the annual tools match one), a department or Bolivia
(their rows of data/aggregates.csv: the statistic over all the zone's member pixels that month).

The rules built in (each dataset's JSON and DATA_GUIDE):
  - two eras: era 1 1992-04..2012-03 (reconstructed from DMSP), era 2 2012-04..2024-12 (VIIRS); the seam falls between
    2012-03 and 2012-04. The original dataset failed amendment 2's seam check, so a change across it is not read there;
    the reharmonized dataset links era 1 to era 2 unit by unit and gives each era-1 value a 95 % interval:
    the headlines' own bounds (<column>_lo, _hi), and for any other scaled statistic value x exp(-/+1.96 link_sd of
    its family). A department or Bolivia gets the published envelope (aggregates.json) for ntl_mean, ntl_pw and
    ntl_sum: every unit at the end of its interval, wider than a 95 % interval of the aggregate.
  - the VIIRS input changed in January 2017 (the reharmonized dataset reduces the step, does not remove it);
  - flags: flag_obs_gap (clouds read as darkness), flag_fire (fires not screened), flag_repeat_months (a reconstructed
    month repeating another of its year), flag_viirs_2012 (April-December 2012 sit low);
  - seasons are read within one era, over its full years (era 1 1993-2011, era 2 2013-2024): for each calendar month the
    median across years of the month's value over the year's 12-month mean (the difference, for the lit shares and the
    Gini, whose scale is linear);
  - the monthly datasets were not evaluated against the benchmarks: only amendment 2's seam check ran on them.
"""
from __future__ import annotations

import re
from statistics import median

from .analysis import AnalysisError, Analyst, dedup
from .data import API, Z, Store, fold, ident

NOT_EVALUATED = ("not evaluated: the monthly datasets were judged at the seam only (evaluation amendment 2), not against the "
                 "census and atlas benchmarks; report {stat} as a descriptive statistic")
UNIT_FLAGS = ("flag_obs_gap", "flag_fire", "flag_repeat_months", "flag_viirs_2012")
ZONE_SHARES = ("obs_none_light_share", "fire_light_share")
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]
NATION = {"bolivia", "bo", "nation", "national", "nacional"}
DEPT = re.compile(r"^\s*(?:dept|department|departamento)\s*[:.]?\s*(?:of\s+|de\s+)?(.+)$", re.I)
PERIOD = re.compile(r"^\s*(\d{4})(?:-(\d{1,2}))?\s*$")
FIRE_FROM = "2000-11"          # FIRMS: fire shares and flag_fire exist from November 2000
VIIRS_2012 = ("2012-04", "2012-12")


def ym(p: str) -> tuple[int, int]:
    y, m = p.split("-")
    return int(y), int(m)


def overlaps(p0: str, p1: str, a: str, b: str) -> bool:
    return p0 <= b and a <= p1


class Monthly:
    def __init__(self, store: Store, analyst: Analyst):
        self.s = store
        self.a = analyst

    # ------------------------------------------------------------------------------------------ helpers
    def stat(self, d: dict, statistic: str) -> dict:
        """The statistic as dataset d has it (column, unit, family, kind, scale), merged with statistics.json; or an error
        that says where it is and lists d's statistics."""
        S = self.s.statistics()
        have = {x["id"]: x for x in d["statistics"]}
        if statistic in have:
            x = have[statistic]
            return {**S.get(statistic, {}), **x, "evaluated": False}
        ids = ", ".join(have)
        if statistic in S:
            elsewhere = {e["id"]: e for e in d.get("statistics_elsewhere", [])}
            if statistic in elsewhere:
                e = elsewhere[statistic]
                why = f"{statistic} is only in {e['in']}. {e['why']}"
            elif S[statistic].get("monthly_datasets"):
                why = f"{statistic} is only in {', '.join(S[statistic]['monthly_datasets'])}."
            else:
                why = f"{statistic} is in the annual datasets only ({', '.join(S[statistic]['datasets'])})."
            raise AnalysisError(f"{d['id']} has no statistic '{statistic}': {why} The statistics of {d['id']}: {ids}.")
        raise AnalysisError(f"unknown statistic '{statistic}'. The statistics of {d['id']}: {ids} (list_statistics describes them).")

    def place(self, ref: str) -> dict:
        """A unit (as the annual tools match one), a department ('department:<name or INE code>', or its name when no
        unit shares it) or Bolivia."""
        r = (ref or "").strip()
        if not r:
            raise AnalysisError("give a unit (geo_id, INE code or name), a department or 'Bolivia'")
        if fold(r) in NATION:
            return {"kind": "zone", "zone": "BO", "level": "nation", "name": "Bolivia"}
        m = DEPT.match(r)
        if m:
            name, code = self.a.check_dept(m.group(1).strip())
            return {"kind": "zone", "zone": code, "level": "dept", "name": name}
        U = self.s.units()
        for u in U:
            if r == u["geo_id"] or r.zfill(6) == u["ine_mun_id"]:
                return {"kind": "unit", "unit": u}
        depts = {u["dept"]: str(u["dept_code"]) for u in U}
        dept = next(((n, c) for n, c in depts.items() if fold(n) == fold(r)), None)
        units = [u for u in U if fold(u["name"]) == fold(r)]
        if dept and units:
            raise AnalysisError(f"'{ref}' names a unit and a department: pass unit='{units[0]['geo_id']}' for the unit "
                                f"({units[0]['name']}, {units[0]['dept']}) or unit='department:{dept[0]}' for the department.")
        if dept:
            return {"kind": "zone", "zone": dept[1], "level": "dept", "name": dept[0]}
        try:
            return {"kind": "unit", "unit": self.a.unit(r)}
        except AnalysisError as e:
            if "Pass the geo_id" in str(e):
                raise
            raise AnalysisError(f"no unit or department '{ref}'; use find_unit to search by part of the name, "
                                f"'department:<name>' for a department ({', '.join(sorted(depts))}) or 'Bolivia'") from None

    def window(self, d: dict, start: str | None, end: str | None) -> tuple[str, str]:
        """The months asked (YYYY-MM, or a year YYYY: its January for start, its December for end), clipped to the panel."""
        first, last = d["periods"]

        def parse(x: str | None, default: str, is_end: bool) -> str:
            if x is None or not str(x).strip():
                return default
            m = PERIOD.match(str(x))
            if not m:
                raise AnalysisError(f"'{x}' is not a month: give YYYY-MM (or a year, YYYY), within {first} ... {last}")
            mo = int(m.group(2)) if m.group(2) else (12 if is_end else 1)
            if not 1 <= mo <= 12:
                raise AnalysisError(f"'{x}': the month must be 01-12")
            return f"{int(m.group(1)):04d}-{mo:02d}"

        p0, p1 = max(parse(start, first, False), first), min(parse(end, last, True), last)
        if p0 > p1:
            raise AnalysisError(f"no months between {start or first} and {end or last}: the panel runs {first} ... {last}, "
                                "and start must not be after end")
        return p0, p1

    def era_of(self, d: dict, p: str) -> int:
        for e in d["eras"]:
            if e["from"] <= p <= e["to"]:
                return e["era"]
        raise AnalysisError(f"{p} is outside {d['periods'][0]} ... {d['periods'][1]}")

    @staticmethod
    def full_years(e: dict) -> list[int]:
        """The calendar years whose twelve months all lie in era e."""
        (y0, m0), (y1, m1) = ym(e["from"]), ym(e["to"])
        return list(range(y0 if m0 == 1 else y0 + 1, (y1 if m1 == 12 else y1 - 1) + 1))

    def scope(self, pl: dict) -> dict:
        if pl["kind"] == "unit":
            u = pl["unit"]
            return {"unit": {k: u[k] for k in ("geo_id", "ine_mun_id", "name", "dept", "fifth")}}
        return {"zone": {"zone": pl["zone"], "level": pl["level"], "name": pl["name"]}}

    def sources(self, d: dict, pl: dict) -> list[str]:
        b = self.s.base
        if pl["kind"] == "unit":
            return [b + f"{API}datasets/{d['id']}/units/{pl['unit']['geo_id']}.json", b + f"data/{d['id']}/data/panel.csv.gz"]
        return [b + f"{API}datasets/{d['id']}/aggregates.json", b + f"data/{d['id']}/data/aggregates.csv"]

    def envelope(self, result: dict, d: dict, st: dict, caveats: list[str], sources: list[str]) -> dict:
        col = st["column"]
        ev = d.get("evaluation") or {}
        verdict = ev.get("verdict") or {}
        out = {**result, "dataset": d["id"], "frequency": "monthly", "statistic": st["id"], "column": col,
               "version": d["version"], "unit_of_measure": st.get("units"), "evaluated": False,
               "evaluation": NOT_EVALUATED.format(stat=st["id"]),
               "seam_check": {"amendment": ev.get("amendment"), "scope": ev.get("scope"), "missed": verdict.get("missed"),
                              "reharmonize": verdict.get("reharmonize"), "page": ev.get("page")},
               "report_as": f"{d['id']}, statistic {st['id']} (column {col}), NTL4Bolivia {d['version']}; not evaluated",
               "caveats": dedup(caveats),
               "sources": sources + [self.s.base + f"data/{d['id']}/", self.s.base + f"docs/{d['id']}/data-guide/"],
               "cite": d["cite"]}
        return out

    def interval_kind(self, d: dict, st: dict, pl: dict) -> str | None:
        """'unit' (a 95 % interval), 'envelope' (a zone's published envelope) or None."""
        if d["kind"] != "reharmonized" or st.get("reharmonized") != "scaled":
            return None
        if pl["kind"] == "unit":
            return "unit"
        env = self.zone_envelope(d)
        return "envelope" if st["id"] in env.get("statistics", []) else None

    def zone_envelope(self, d: dict) -> dict:
        return self.s.json(f"{API}datasets/{d['id']}/aggregates.json").get("envelope") or {}

    # ------------------------------------------------------------------------------------------ caveats
    def caveats(self, d: dict, st: dict, p0: str, p1: str, pl: dict, rows: list[dict] | None = None) -> list[str]:
        c: list[str] = []
        s0, s1 = d["seam"]
        rh = d["kind"] == "reharmonized"
        size = st.get("kind") == "size"
        unit = pl["kind"] == "unit"
        crosses = p0 <= s0 and p1 >= s1
        if crosses and size:
            c.append(f"{st['id']} is a size (pixels or people), not light: the seam does not apply to it.")
        elif crosses and not rh:
            missed = "; ".join((d.get("evaluation") or {}).get("verdict", {}).get("missed") or [])
            twin = next((m["id"] for m in self.s.monthly() if m["kind"] == "reharmonized" and m["series"] == d["series"]), None)
            c.append(f"The window crosses the seam ({s0} | {s1}): era 1 is reconstructed from DMSP, era 2 is VIIRS, and "
                     f"evaluation amendment 2 found a seam in this dataset (missed: {missed}). Do not read change across it "
                     f"here; {twin or 'the reharmonized monthly dataset'} links the two eras, with a 95 % interval in era 1.")
        elif crosses:
            c.append(f"The window crosses the seam ({s0} | {s1}). Era 1 is linked to era 2 unit by unit, by links re-fit on "
                     "the yearly means of the months; a downward seam remains in the second to fourth fifths of brightness "
                     "(DATA_GUIDE §8.2), and the common evaluation recommends no series for change across the seam: report "
                     "the interval and say that this use is not validated.")
        k = self.interval_kind(d, st, pl)
        if k == "unit" and p0 <= s0:
            c.append(f"lo, hi: the 95 % interval of each era-1 value, value x exp(-/+1.96 link_sd_{st['family']}) (the link's "
                     "uncertainty); era-2 values have none.")
        elif k == "envelope" and p0 <= s0:
            c.append("lo, hi of a department or Bolivia: the published envelope, every unit at the end of its 95 % interval "
                     "combined by the zone's rule; wider than a 95 % interval of the aggregate.")
        elif rh and not unit and st.get("reharmonized") == "scaled" and p0 <= s0:
            c.append(f"No interval for the zone's {st['id']}: its value is computed from all the zone's pixels, so the units' "
                     "link errors cannot be combined simply. Treat its change across the seam as unverified.")
        if not size and p0 < d["step_2017"]["period"] <= p1:
            if rh:
                c.append("The window crosses January 2017, when the VIIRS input changed; this dataset reduces the step but does "
                         "not remove it in the dim fifths: keep a dummy for 2017-2024 in dim units.")
            else:
                c.append("The window crosses January 2017, when the VIIRS input changed and dim units stepped up; this dataset "
                         "does not correct it: avoid a 12-month change across it, or add a dummy for 2017-2024.")
        if overlaps(p0, p1, *VIIRS_2012):
            c.append("April-December 2012 (flag_viirs_2012) are the first VIIRS months and sit 0.09-0.20 log points below the "
                     "VIIRS era's trend in every fifth, in the source itself: do not use them as base months.")
        if p1 >= s1:
            c.append("Clouds read as darkness: where VIIRS had no cloud-free view of a pixel the source holds 0, so a cloudy "
                     "month (mostly December-March) reads darker than it was. "
                     + ("flag_obs_gap = 1: more than 10 % of the unit's usual light was unobserved (from 2012-04)." if unit else
                        "obs_none_light_share: the share of the zone's usual light unobserved that month (from 2012-04)."))
        if p1 >= FIRE_FROM:
            c.append("Fires are not screened: light on burning pixels counts as light (mostly July-October). "
                     + ("flag_fire = 1: more than 10 % of the month's light fell on pixels with an active fire (FIRMS, from "
                        "2000-11)." if unit else "fire_light_share: the share of the zone's light that month on pixels with "
                        "an active fire (FIRMS, from 2000-11)."))
        if p0 <= s0:
            c.append("Era-1 months are reconstructed from DMSP-OLS months by a model"
                     + ("; flag_repeat_months = 1 marks a month whose image of the unit repeats another month of the same year "
                        "(its month-to-month change was not observed)." if unit else "."))
        c.append("Months have seasons: compare a month with the same calendar month (a 12-month change), not with the month "
                 "before, and read seasons within one era (seasonality).")
        c.append(f"The months do not average to the annual dataset ({d.get('annual_dataset')}): the source calibrated its "
                 "annual composites on their own. Do not join the two into one series.")
        if not unit:
            c.append(f"{pl['name']}: the statistic over all the zone's member pixels that month (data/aggregates.csv), not an "
                     "average of its units' rows.")
        if rows is not None and any(r.get("value") == 0 for r in rows):
            c.append("Zeros are real (no detected light, or clouds: see flag_obs_gap), not missing; a log drops them."
                     + (f" In era 1 a reharmonized 0 is 0 x link: the era-1 source is dark there (flag_rh_dark_{st['family']})."
                        if rh and unit and st.get("reharmonized") == "scaled" else ""))
        if st.get("caveat"):
            c.append(f"{st['id']}: {st['caveat']}")
        c.append(NOT_EVALUATED.format(stat=st["id"]).capitalize() + ".")
        return c

    # ------------------------------------------------------------------------------------------ the series
    def rows(self, d: dict, st: dict, pl: dict, p0: str, p1: str, bounds: bool = True) -> list[dict]:
        """The months of one place: period, year, month, era, value, and lo/hi (era 1, reharmonized), flags or shares."""
        pcols, acols = self.s.monthly_columns(d["id"])
        tp, ta = self.s.monthly_table(d["id"])
        col = st["column"]
        v = ident(col)
        kind = self.interval_kind(d, st, pl) if bounds else None
        if pl["kind"] == "unit":
            lo = hi = "NULL::DOUBLE"
            if kind == "unit":
                if f"{col}_lo" in pcols and f"{col}_hi" in pcols:
                    lo, hi = f"CASE WHEN era = 1 THEN {ident(col + '_lo')} END", f"CASE WHEN era = 1 THEN {ident(col + '_hi')} END"
                else:
                    sd = ident(f"link_sd_{st['family']}")
                    lo, hi = f"CASE WHEN era = 1 THEN {v} * exp(-{Z} * {sd}) END", f"CASE WHEN era = 1 THEN {v} * exp({Z} * {sd}) END"
            flags = [f for f in UNIT_FLAGS if f in pcols]
            dark = f"flag_rh_dark_{st['family']}"
            if d["kind"] == "reharmonized" and st.get("reharmonized") == "scaled" and dark in pcols:
                flags.append(dark)
            sql = (f"SELECT period, year, month, era, {v} AS value, {lo} AS lo, {hi} AS hi"
                   + "".join(f", {ident(f)}" for f in flags)
                   + f" FROM {tp} WHERE geo_id = ? AND period BETWEEN ? AND ? ORDER BY period")
            out = self.s.mquery(sql, [pl["unit"]["geo_id"], p0, p1])
            for r in out:
                r["flags"] = [f for f in flags if r.pop(f) == 1]
            return out
        shares = [c for c in ZONE_SHARES if c in acols]
        sql = (f"SELECT period, year, month, era, {v} AS value" + "".join(f", {ident(c)}" for c in shares)
               + f" FROM {ta} WHERE zone = ? AND period BETWEEN ? AND ? ORDER BY period")
        out = self.s.mquery(sql, [pl["zone"], p0, p1])
        env = {}
        if kind == "envelope":
            agg = self.s.json(f"{API}datasets/{d['id']}/aggregates.json")
            e = agg["envelope"]["zones"][pl["zone"]][st["id"]]
            env = {p: (lo, hi) for p, lo, hi in zip(agg["periods"], e["lo"], e["hi"])}
        for r in out:
            r["lo"], r["hi"] = env.get(r["period"], (None, None)) if r["era"] == 1 else (None, None)
            r["flags"] = ["flag_viirs_2012"] if VIIRS_2012[0] <= r["period"] <= VIIRS_2012[1] else []
        return out

    def series(self, dataset: str, unit: str, statistic: str = "ntl_mean", start: str | None = None,
               end: str | None = None) -> dict:
        d = self.s.monthly_dataset(dataset)
        st = self.stat(d, statistic)
        p0, p1 = self.window(d, start, end)
        pl = self.place(unit)
        rows = self.rows(d, st, pl, p0, p1)
        out = []
        counts: dict[str, int] = {}
        for r in rows:
            e = {"period": r["period"], "era": r["era"], "value": r["value"]}
            if r.get("lo") is not None:
                e["lo"], e["hi"] = r["lo"], r["hi"]
            for c in ZONE_SHARES:
                if r.get(c) is not None:
                    e[c] = r[c]
            if r["flags"]:
                e["flags"] = r["flags"]
                for f in r["flags"]:
                    counts[f] = counts.get(f, 0) + 1
            out.append(e)
        k = self.interval_kind(d, st, pl)
        res = {**self.scope(pl), "start": p0, "end": p1, "seam": f"{d['seam'][0]} | {d['seam'][1]}",
               "eras": [{k_: e[k_] for k_ in ("era", "from", "to", "source")} for e in d["eras"]],
               "rows": out,
               "summary": {"months": len(out), "months_with_a_value": sum(1 for r in out if r["value"] is not None),
                           "zero_months": sum(1 for r in out if r["value"] == 0), "flagged_months": counts}}
        if k == "unit":
            res["interval"] = (f"lo, hi (era 1 only): the 95 % interval of the value, value x exp(-/+1.96 link_sd_{st['family']})"
                               + (" (the panel's own bounds)" if st["column"] + "_lo" in self.s.monthly_columns(d["id"])[0] else ""))
        elif k == "envelope":
            res["interval"] = ("lo, hi (era 1 only): the published envelope of the zone (aggregates.json), every unit at the end of "
                               "its 95 % interval; wider than a 95 % interval of the aggregate")
        res["flags_note"] = ("flags: the month's flags that are 1 (flag_obs_gap clouds, flag_fire fires, flag_repeat_months a "
                             "repeated reconstructed month, flag_viirs_2012 the first VIIRS months"
                             + (", flag_rh_dark_<family> the era-1 source is 0)" if d["kind"] == "reharmonized" else ")")
                             + ("" if pl["kind"] == "unit" else "; a department or Bolivia has no unit flags: its rows carry "
                                "obs_none_light_share and fire_light_share instead"))
        return self.envelope(res, d, st, self.caveats(d, st, p0, p1, pl, out), self.sources(d, pl))

    # ------------------------------------------------------------------------------------------ seasons
    def seasonality(self, dataset: str, unit: str, statistic: str = "ntl_mean") -> dict:
        d = self.s.monthly_dataset(dataset)
        st = self.stat(d, statistic)
        if st.get("kind") == "size":
            raise AnalysisError(f"{statistic} is a size (pixels or people), not light: it has no seasons. Choose a statistic of "
                                f"light, e.g. ntl_mean or ntl_pw.")
        pl = self.place(unit)
        linear = st.get("scale") == "linear"
        rows = self.rows(d, st, pl, *d["periods"], bounds=False)
        by: dict[int, dict[int, dict]] = {}
        for r in rows:
            by.setdefault(r["year"], {})[r["month"]] = r
        eras = []
        for e in d["eras"]:
            years = self.full_years(e)
            per_month: dict[int, list[float]] = {m: [] for m in range(1, 13)}
            used, skipped = [], {}
            for y in years:
                ms = by.get(y, {})
                vals = [ms.get(m, {}).get("value") for m in range(1, 13)]
                if any(v is None for v in vals):
                    skipped[str(y)] = "a month has no value"
                    continue
                mean = sum(vals) / 12
                if not linear and mean <= 0:
                    skipped[str(y)] = "the year's 12-month mean is 0"
                    continue
                for m, v in enumerate(vals, 1):
                    per_month[m].append(v - mean if linear else v / mean)
                used.append(y)
            prof = []
            for m in range(1, 13):
                x = {"month": m, "name": MONTHS[m - 1], "value": median(per_month[m]) if used else None}
                if used and pl["kind"] == "unit":
                    fl = {f: sum(1 for y in used if f in by[y][m]["flags"]) for f in ("flag_obs_gap", "flag_fire", "flag_repeat_months")}
                    fl = {f: n for f, n in fl.items() if n}
                    if fl:
                        x["flagged_years"] = fl
                elif used:
                    for c in ZONE_SHARES:
                        sh = [by[y][m].get(c) for y in used if by[y][m].get(c) is not None]
                        if sh:
                            x[f"median_{c}"] = median(sh)
                prof.append(x)
            era = {"era": e["era"], "source": e["source"], "full_years": [years[0], years[-1]] if years else None,
                   "years_used": used, "n_years": len(used)}
            if skipped:
                era["years_skipped"] = skipped
            era["profile"] = prof
            if used:
                hi_ = max(prof, key=lambda x: x["value"])
                lo_ = min(prof, key=lambda x: x["value"])
                era["peak"] = {"month": hi_["name"], "value": hi_["value"]}
                era["trough"] = {"month": lo_["name"], "value": lo_["value"]}
            eras.append(era)
        res = {**self.scope(pl),
               "measure": ("each month's value minus its year's 12-month mean, in the statistic's unit (0 = an average month)"
                           if linear else "each month's value over its year's 12-month mean (1 = an average month)"),
               "method": ("For each era, over its full calendar years only, each month is set against its own year's 12-month "
                          "mean (" + ("difference: " + st["id"] + " is a share or a Gini, on a linear scale" if linear else
                                      "ratio") + "); a month's profile value is the median of that across the years used. "
                          "A year with a month missing" + ("" if linear else " or a 12-month mean of 0") + " is left out."),
               "eras": eras}
        cav = ["Each era has its own profile: era 1 comes from DMSP-OLS months through a model (a flatter cycle, peaking later), "
               "era 2 from VIIRS. Do not mix the two, or carry a seasonal adjustment fitted on one era to the other "
               "(DATA_GUIDE §8.1).",
               "Only full calendar years count: 1992 (from April) and 2012 (the seam falls in it, and April-December 2012, "
               "flag_viirs_2012, sit low) are left out.",
               "Part of era 2's cycle is not light on the ground: clouds hide light in the wet months (December-March) and fires "
               "add light in the dry months (July-October). "
               + ("flagged_years counts, per calendar month, the years used whose month has flag_obs_gap, flag_fire or "
                  "flag_repeat_months = 1." if pl["kind"] == "unit" else
                  "median_obs_none_light_share and median_fire_light_share give, per calendar month, the median share of the "
                  "zone's light unobserved and on fire pixels over the years used."),
               "In era 1, flag_repeat_months marks reconstructed months that repeat another month of the same year: there the "
               "month-to-month pattern was not observed.",
               "The VIIRS input changed in January 2017, between two years, so the step does not move a year against its own "
               "mean; but in dim units its offset flattens the ratios of the years from 2017 on"
               + (" (this dataset reduces the step, does not remove it)." if d["kind"] == "reharmonized" else
                  " (this dataset does not correct it)."),
               f"The months do not average to the annual dataset ({d.get('annual_dataset')}).",
               NOT_EVALUATED.format(stat=st["id"]).capitalize() + "."]
        if pl["kind"] != "unit":
            cav.append(f"{pl['name']}: the statistic over all the zone's member pixels each month (data/aggregates.csv).")
        if any(e.get("years_skipped") for e in eras):
            cav.append("years_skipped lists the full years left out and why.")
        if st.get("caveat"):
            cav.append(f"{st['id']}: {st['caveat']}")
        return self.envelope(res, d, st, cav, self.sources(d, pl))
