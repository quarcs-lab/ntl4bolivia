"""get_inequality (release 2.2): the inequality statistics of a unit, a department or Bolivia in one year (an annual
dataset) or month (a monthly one), grouped by view, with the share of people in lit pixels to read them with, and for a
zone the Theil T and the MLD of the lit split into the parts within and between its units.

The statistics are those statistics.json gives a view (the CV and the Gini of 2.0 in the area view, and every statistic
of kind 'inequality'). The annual values come from the panels and aggregates tables, the parts from the decompositions
table (data.py); the monthly ones from the monthly tables, which keep the parts too.
"""
from __future__ import annotations

from .analysis import AnalysisError, dedup
from .data import ident

VIEWS = [  # (name, view key of statistics.json, what the observations are)
    ("area", "ntl", "the unit's land pixels, each once; a dark pixel counts as 0"),
    ("people", "ntl_pw", "the pixels with people, each weighted by its people: the light people live under"),
    ("light per person", "ntl_lpp", "the pixels with people, each weighted by its people; the value is the pixel's light "
                                    "divided among its residents"),
    ("people against light", "nldi", "the Night Light Development Index (Elvidge et al. 2012): the Lorenz curve of people "
                                     "against light over the pixels with people or light; 0 = light where the people are"),
    ("spatial structure", "spatial", "the lit land pixels: connected clusters, the brightest cluster's share of light and "
                                     "people, and Moran's I of light over the land"),
    ("left out", "lpp", "the share of the light in pixels with no people, which the light-per-person view leaves out"),
    ("between settlements", "settle", "the unit's settlements (its clusters of lit land), each once by its light, or by "
                                      "light per person weighted by their people; the Zipf exponent of their light (5 or more)"),
]
TV_VIEW = ("yearly people", "the people-weighted statistics again, with WorldPop of the same year instead of 2024's "
                            "(2015-2024 only; equal to the fixed-weight ones in 2024)")
TOTALS = ["ntl_theil", "ntl_pw_theil", "ntl_lpp_theil", "ntl_mld_lit", "ntl_pw_mld_lit", "ntl_lpp_mld_lit"]
PART = ("_within", "_between", "_within_rh", "_between_rh")


class Inequality:
    def __init__(self, store, analyst, monthly):
        self.s, self.a, self.m = store, analyst, monthly

    def get(self, place: str, dataset: str = "viirs-like-original", period: str | int | None = None) -> dict:
        pl = self.m.place(place)
        mon = self.s.is_monthly(dataset)
        d = self.s.monthly_dataset(dataset) if mon else self.s.dataset(dataset)
        S = self.s.statistics()
        mine = [x for x in d["statistics"] if S.get(x["id"], {}).get("view")]
        if not mine:
            raise AnalysisError(f"{dataset} has no inequality statistics (they are in release 2.2 and later)")
        t = self.period(d, mon, period)
        col = {x["id"]: x["column"] for x in mine}
        rh = d["kind"] == "reharmonized"
        vals, parts, lit = self.read(d, mon, pl, t, mine)

        tv = [x for x in mine if x["id"].endswith("_tv")]
        groups = [(name, obs, [x for x in mine if S[x["id"]]["view"] == key and x not in tv]) for name, key, obs in VIEWS]
        groups.append((TV_VIEW[0], TV_VIEW[1], tv))
        views = [{"view": name, "observations": obs, "statistics": [
            {"id": x["id"], "column": x["column"], "label": S[x["id"]]["label"], "value": vals.get(x["id"])} for x in ss]}
            for name, obs, ss in groups if ss]
        lit_from = d["id"].replace("-reharmonized", "-original")
        out = {**self.m.scope(pl), "dataset": d["id"], "frequency": "monthly" if mon else "annual",
               ("period" if mon else "year"): t, "era": self.m.era_of(d, t) if mon else self.a.era(d, t), "views": views,
               "context": {"pop_share_lit": lit, "note": "the share of the people in lit pixels"
                           + (f", from {lit_from} (a link does not change which pixels are lit)" if rh else "")}}
        if pl["kind"] == "zone":
            out["decomposition"] = {k: {"total": vals.get(k), "within": parts.get(f"{k}_within"),
                                        "between": parts.get(f"{k}_between"), "column": col[k]}
                                    for k in TOTALS if k in col and f"{k}_within" in parts}
            out["decomposition_rule"] = ("total = within + between, up to rounding (Shorrocks 1980). Theil T: within = the sum "
                                         "over the zone's units of each unit's share of the light (or of the people-weighted "
                                         "light) times its own Theil T. MLD of the lit: the same with each unit's share of the "
                                         "lit weight.")
        version = d.get("version")
        out["version"] = version
        out["evaluated"] = False
        out["report_as"] = f"{d['id']}, inequality statistics (INEQUALITY.md), NTL4Bolivia {version}; not evaluated"
        out["caveats"] = dedup(self.caveats(d, mon, pl, lit, rh, t))
        out["sources"] = [self.s.base + f"docs/{d['id']}/inequality/", self.s.base + f"data/{d['id']}/"]
        out["cite"] = d["cite"]
        return out

    # ------------------------------------------------------------------------------------------ helpers
    @staticmethod
    def period(d: dict, mon: bool, period) -> str | int:
        if mon:
            first, last = d["periods"]
            p = str(period or last)
            if len(p) != 7 or not first <= p <= last:
                raise AnalysisError(f"{d['id']}: no month '{p}'; give YYYY-MM within {first} ... {last}")
            return p
        y = int(period or 2024)
        if not 1992 <= y <= 2024:
            raise AnalysisError("give a year 1992-2024")
        return y

    def read(self, d: dict, mon: bool, pl: dict, t, mine: list[dict]):
        """The place's values in period t: {statistic: value}, {decomposition_part: value} and pop_share_lit."""
        lit_ds = d["id"].replace("-reharmonized", "-original")   # a link does not change which pixels are lit
        unit = pl["kind"] == "unit"
        key = pl["unit"]["geo_id"] if unit else pl["zone"]
        if mon:
            _, acols = self.s.monthly_columns(d["id"])
            tp, ta = self.s.monthly_table(d["id"])
            cols = [x["column"] for x in mine] + ([] if unit else sorted(c for c in acols if c.endswith(PART)))
            r = self.s.mquery(f"SELECT {', '.join(ident(c) for c in cols)} FROM {tp if unit else ta} "
                              f"WHERE {'geo_id' if unit else 'zone'} = ? AND period = ?", [key, t])
            r = r[0] if r else {}
            vals = {x["id"]: r.get(x["column"]) for x in mine}
            parts = {k.removesuffix("_rh"): v for k, v in r.items() if k.endswith(PART)}
            self.s.monthly_columns(lit_ds)
            lp, la = self.s.monthly_table(lit_ds)
            lr = self.s.mquery(f"SELECT pop_share_lit FROM {lp if unit else la} WHERE {'geo_id' if unit else 'zone'} = ? "
                               "AND period = ?", [key, t])
            return vals, parts, (lr[0]["pop_share_lit"] if lr else None)
        ids = [x["id"] for x in mine]
        table, by = ("panels", "geo_id") if unit else ("aggregates", "zone")
        q = (f"SELECT statistic, value FROM {table} WHERE dataset = ? AND {by} = ? AND year = ? "
             "AND list_contains(?::VARCHAR[], statistic)")
        vals = {r["statistic"]: r["value"] for r in self.s.query(q, [d["id"], key, t, ids])}
        parts = {} if unit else {f"{r['statistic']}_{r['part']}": r["value"] for r in self.s.query(
            "SELECT statistic, part, value FROM decompositions WHERE dataset = ? AND zone = ? AND year = ?", [d["id"], key, t])}
        lr = self.s.query(f"SELECT value FROM {table} WHERE dataset = ? AND {by} = ? AND year = ? AND statistic = 'pop_share_lit'",
                          [lit_ds, key, t])
        return vals, parts, (lr[0]["value"] if lr else None)

    @staticmethod
    def caveats(d: dict, mon: bool, pl: dict, lit, rh: bool, t) -> list[str]:
        c = ["Not evaluated: the inequality statistics describe how light is spread over the pixels and people, not income "
             "(INEQUALITY.md, QUALITY.md).",
             "Where many people live in dark pixels, the full people and light-per-person indices mostly measure who has light: "
             "read them with pop_share_lit, or use the _lit ones (inequality among the lit).",
             "Inequality inside a pixel is invisible, so every index depends on the pixel size; the people are WorldPop's 2024 "
             "estimate in every period (the yearly-people statistics, 2015-2024, use each year's).",
             f"Compare periods within one era only: a change of satellite changes how light is spread among pixels, which no link "
             f"undoes (seam {d['seam'][0]} | {d['seam'][1]})."]
        if lit is not None and lit < 0.5:
            c.append(f"Here only {lit:.0%} of the people live in lit pixels: the full people and light-per-person indices are "
                     "mostly that margin.")
        if pl["kind"] == "zone":
            c.append("A zone's index is computed over all its member pixels, not averaged over its units.")
        if rh:
            c.append("Reharmonized: computed on this dataset's own images (area and spatial: the mean-link image; people, light per "
                     "person, NLDI: the PW-link image), with the lit pixels read from the source image; it equals the original "
                     "dataset's value wherever the image is the source times one factor per unit.")
        if mon:
            c.append("Monthly: a core set of the inequality statistics, written to 6 significant digits; months with clouds or "
                     "fires (the flags; get_monthly_series) can be noisy.")
        elif t in d.get("partial_years", []):
            c.append(f"{t} covers April-December only (a partial year).")
        return c
