"""The API's monthly datasets (NTL4Bolivia 2.1), written by api.py's V2 after the annual endpoints, from the same
panels build_data.py checked (build_monthly_data.py).

public/api/v2/
    datasets/<monthly id>.json                  one monthly dataset: eras, seam and step by month, statistics and
                                                columns, flags, the seam check's verdict, limitations, caveats, files
                                                (the panel compressed), documents, citation
    datasets/<monthly id>/aggregates.json       the 9 departments and Bolivia x 393 months: every statistic of the menu,
                                                the share of light unobserved and in fire pixels, and (2.2) the parts
                                                within and between units of each view's Theil T
    datasets/<monthly id>/units/<geo_id>.json   one unit, 393 months: the two headline statistics (and, reharmonized,
                                                their 95 % bounds and the links), the flags and the shares of light
                                                unobserved and in fire pixels

datasets.json, statistics.json, index.json and the annual units/<geo_id>.json point to them; datasets.json keeps the four
annual datasets under 'datasets' (a 2.0 client reads that list) and lists the monthly ones under 'monthly'. Every
other statistic of a unit-month is in the panel (data/<id>/data/panel.csv.gz, the repository's panel.csv gzipped).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

FLAGS = ["flag_obs_gap", "flag_fire", "flag_repeat_months", "flag_viirs_2012"]
SHARES = ["obs_none_light_share", "fire_light_share"]
CAVEATS = {
    "seam": "The months join two eras at {a} | {b} (era 1, {e1}: reconstructed from DMSP; era 2: VIIRS). The frozen seam check "
            "(evaluation amendment 2, MONTHLY.md) found a seam in both headline statistics, so do not compute a change across it "
            "with the original monthly dataset; the reharmonized one ({rh}) removes most of the darkest units' seam but leaves "
            "a downward seam in the second to fourth fifths of brightness. The common evaluation recommends no series for growth "
            "across the seam.",
    "seam_rh": "Era 1 ({e1}, January-March 2012 included) is linked to era 2 unit by unit by links re-fit on the yearly means of "
               "the months; a downward seam remains in the second to fourth fifths of brightness (QUALITY.md). Any change across "
               "{a} | {b} carries the link's uncertainty (report the 95 % interval) and that residual; the common evaluation "
               "recommends no series for growth across the seam.",
    "step": "The VIIRS input changed in January 2017 and dim units step up; this dataset does not correct it: avoid a 12-month "
            "change that crosses January 2017, or add a dummy for 2017-2024.",
    "step_rh": "The January 2017 step is reduced by the offset c0 (estimated on the yearly means) but not removed in the dim fifths "
               "of units: keep a dummy for 2017-2024 in dim units.",
    "seasons": "Months have seasons: compare a month with the same calendar month (a 12-month change), and fit any seasonal "
               "adjustment on one era at a time; the reconstructed era's seasons differ from VIIRS's.",
    "clouds": "Where VIIRS had no cloud-free view of a pixel in a month (mostly December-March), the source holds 0 there: "
              "flag_obs_gap = 1 marks unit-months with more than 10 % of their usual light unobserved (from April 2012).",
    "fires": "The source screens no fires: flag_fire = 1 marks unit-months with more than 10 % of their light on pixels with a "
             "MODIS active fire (from November 2000; most in August-October).",
    "repeat": "flag_repeat_months = 1 marks reconstructed months whose image of the unit repeats another month of the same year.",
    "viirs_2012": "flag_viirs_2012 = 1 marks the first VIIRS months (April-December 2012), which sit 0.09-0.20 log points below the "
                  "VIIRS era's trend in every fifth, in the source itself.",
    "annual": "The months do not average to the annual dataset ({annual}): the source calibrated its annual composites on their "
              "own. Do not join the two into one series.",
    "benchmarks": "The monthly datasets were judged at the seam only (evaluation amendment 2), not against the census and atlas "
                  "benchmarks, which are annual.",
    "zeros": "Zeros are real (no detected light, or clouds: see flag_obs_gap), not missing; a log drops them.",
    "pw": "The people statistics weight by WorldPop 2024 in every month: they move with light only.",
}
INEQ_CAVEAT = ("The inequality statistics (a core set of the annual datasets', 6 significant digits; INEQUALITY.md) describe how "
               "light is spread inside a unit, not income; months with clouds or fires (the flags) can be noisy, and a change of "
               "satellite changes them, so compare them within one era.")


def build_monthly(v: "V2") -> dict:
    """Write the monthly endpoints; return what the annual files link to: {'lines', 'columns', 'endpoints'}."""
    from api import API, CITE_RULE, NOT_SCALED, ADDITIVE, Z, PARTS_RULE, combine, dataset_docs, listed, num, url, zone_parts
    c = v.ctx
    MDS, P = c["MDS"], c["MONTHS"]
    N, M = v.N, len(P)
    mp, ma = c["mpanels"], c["maggs"]
    menu = [k for k, st in v.STATS.items() if st.menu]
    decision = json.loads((v.EVAL / "results" / "monthly" / "decision.json").read_text())
    G = {str(int(z)): (v.units.dept_code == z).to_numpy() for z in sorted(v.units.dept_code.unique())}
    G["BO"] = np.ones(N, bool)

    def cube(i, col):
        return mp[i][col].to_numpy(float).reshape(N, M)

    lines, columns = [], {}
    for i, d in MDS.items():
        s = d.series
        df, a = mp[i], ma[i]
        stats = d.stats()
        heads = {h: d.col(h) for h in v.EVALUATED}
        eras = [{"era": k + 1, "from": e[0], "to": e[1], "source": n} for k, (e, n) in enumerate(zip((s.era1, s.era2), s.era_names))]
        line = {"id": i, "title": d.title, "series": s.key, "base_series": s.stats_key, "kind": d.kind, "version": d.version,
                "frequency": "monthly", "statistics": len(stats), "headline_columns": heads, "unit": s.unit,
                "eras": " | ".join(f"{e['from']}-{e['to']}" for e in eras), "annual_dataset": d.annual.id,
                "url": url(f"data/{i}/"), "api": url(f"{API}datasets/{i}.json"),
                "panel_csv_gz": url(f"data/{i}/data/panel.csv.gz"), "aggregates_csv": url(f"data/{i}/data/aggregates.csv")}
        lines.append(line)
        for st in stats:
            columns.setdefault(st.id, {})[i] = d.col(st)
        dct = pd.read_csv(d.folder / "data" / "variables.csv", dtype=str).fillna("")
        pdct = dct[dct.file == "data/panel.csv"].set_index("variable")
        statlist = []
        for st in stats:
            col = d.col(st)
            r = pdct.loc[col]
            e = {"id": st.id, "column": col, "label": r.label, "units": r.units or None, "family": st.family, "kind": st.kind,
                 "scale": st.scale, "menu": st.menu, "definition": r.definition}
            if st.view:
                e["view"] = st.view
            if d.rh and st.rh and st.kind != "size":
                e["interval"] = (f"{col}_lo, {col}_hi" if st.id in v.EVALUATED
                                 else f"value x exp(-/+1.96 link_sd_{st.family}) in era 1; lo = hi = value in era 2")
            statlist.append(e)
        scols = {d.col(st) for st in stats}
        flags = [{"name": f, "label": pdct.loc[f].label, "definition": pdct.loc[f].definition} for f in FLAGS + SHARES + ["obs_none_share", "fire_share"]]
        other = [{"name": x, "label": r.label, "units": r.units or None} for x, r in pdct.iterrows()
                 if x not in scols and x not in {f["name"] for f in flags}]
        pub = sorted(set(listed(d.folder)) | {"SHA256SUMS"})
        served = [{"data/panel.csv": "data/panel.csv.gz", "data/panel.dta": "data/panel.dta.zip"}.get(r, r) for r in pub]
        groups: dict[str, list] = {}
        for r in served:
            groups.setdefault(r.split("/")[0] if "/" in r else "documents", []).append({"path": r, "url": url(f"data/{i}/{r}")})
        groups["maps"] = [{"path": f"maps/{d.stem}{x}", "url": url(f"data/{i}/maps/{d.stem}{x}")} for x in ("_wide.csv", "_wide.gpkg")]
        main = {"panel_csv_gz": url(f"data/{i}/data/panel.csv.gz"), "panel_dta_zip": url(f"data/{i}/data/panel.dta.zip"),
                "aggregates_csv": url(f"data/{i}/data/aggregates.csv"), "variables_csv": url(f"data/{i}/data/variables.csv"),
                "codebook_pdf": url(f"data/{i}/data/codebook.pdf"), "citation_cff": url(f"data/{i}/CITATION.cff"),
                "sha256sums": url(f"data/{i}/SHA256SUMS")}
        if d.rh:
            main["links_csv"] = url(f"data/{i}/data/links.csv")
        mm = c["mmeta"]["datasets"][i]
        lim = [{"code": x["code"], "title": x["title"], "url": url(f"docs/{i}/quality/#{x['code']}")} for x in mm["limits"]]
        fmt = dict(a=s.seam[0], b=s.seam[1], e1=f"{s.era1[0]} to {s.era1[1]}", rh=d.twin.id, annual=d.annual.id)
        cav = [CAVEATS["seam_rh" if d.rh else "seam"].format(**fmt), CAVEATS["step_rh" if d.rh else "step"], CAVEATS["seasons"],
               CAVEATS["clouds"], CAVEATS["fires"], CAVEATS["repeat"], CAVEATS["viirs_2012"], CAVEATS["annual"].format(**fmt),
               CAVEATS["benchmarks"], CAVEATS["zeros"], CAVEATS["pw"]]
        if d.rh:
            cav.insert(1, "Here are the statistics that scale with light (linked), the sizes (unchanged) and the inequality "
                       "statistics (recomputed on this dataset's images, no interval): " + NOT_SCALED + ", so the counts and lit "
                       "shares are only in the original monthly dataset.")
        cav.append(INEQ_CAVEAT)
        cite = mm["cite"]
        doc = {
            **line,
            "description": (f"{d.title}: {len(stats)} zonal statistics per unit and month for Bolivia's 343 municipalities and "
                            f"indigenous territories, {P[0]} to {P[-1]} ({M} months). Source series: Cheng et al.'s monthly "
                            f"VIIRS-like images ({s.source}, doi:{s.doi}), on the grid, masks, people weights and statistics of "
                            f"{d.annual.id}." + (" Era 1 is linked to era 2 unit by unit, by two links per unit re-fit on the yearly "
                                                  "means of the months." if d.rh else "")),
            "source": {"series": s.label, "authors": s.source, "doi": s.doi, "pixel": s.pixel, "grid": s.grid, "unit": s.unit,
                       "earth_engine_asset": f"projects/ee-carlosmendez777/assets/{s.asset}"},
            "eras": eras, "seam": list(s.seam), "step_2017": {"period": s.phases[2][0], "corrected": "reduced, not removed" if d.rh else False},
            "viirs_2012": list(v.REG.VIIRS_2012),
            "keys": {"unit": "geo_id", "time": "period (YYYY-MM)", "also": ["year", "month", "ine_mun_id", "mun_name", "dept"],
                     "stata": "ym = ym(year, month), %tm; xtset mun_id ym"},
            "rows": int(len(df)), "units": N, "periods": [P[0], P[-1]], "n_periods": M,
            "statistics": statlist, "menu": [k for k in menu if k in {st.id for st in stats}], "flags": flags, "other_columns": other,
            "statistics_elsewhere": [] if not d.rh else [
                {"id": st.id, "in": d.twin.id, "why": v.rh_behaviour(st)[1]} for st in d.twin.stats() if st not in stats],
            "interval": None if not d.rh else {
                "rule": "In era 1 every scaled statistic carries the link's uncertainty: its 95 % interval is value x exp(-/+1.96 "
                        "link_sd_<family>); the panel gives it for the two headlines (<column>_lo, <column>_hi). In era 2, lo = hi = value.",
                "headline_columns": {h: [f"{d.col(h)}_lo", f"{d.col(h)}_hi"] for h in v.EVALUATED}},
            "evaluation": {"amendment": 2, "scope": "the seam only (M1 the 12-month change by fifth, M2 power, M3 the month of the seam; "
                                                    "M4 the January 2017 step and M5 annual consistency, descriptive)",
                           "verdict": decision, "page": url("docs/evaluation/monthly/"), "markdown": url("data/evaluation/MONTHLY.md"),
                           "criteria": url("docs/evaluation/criteria/")},
            "limitations": lim, "caveats": cav,
            "files": {"main": main, "by_folder": groups, "catalog": url("data/catalog.json"),
                      "note": "The panel is served compressed: panel.csv.gz and panel.dta.zip unzip to the repository's data/panel.csv "
                              "and data/panel.dta (SHA256SUMS lists them unzipped). The monthly source rasters are in the "
                              "repository (rasters/viirs-like-monthly/) and the Earth Engine asset, not on the site."},
            "documents": dataset_docs(i),
            "notebooks": {"monthly": url(f"data/{i}/notebooks/monthly.html"), "inequality": url(f"data/{i}/notebooks/inequality.html")},
            "page": url("monthly/"),
            "inequality": {"statistics": sum(st.kind == "inequality" or bool(st.shape) for st in stats),
                           "views": sorted({st.view for st in stats if st.view}),
                           "document": url(f"docs/{i}/inequality/"),
                           "parts": url(f"{API}datasets/{i}/aggregates.json") + " (parts)",
                           "notebook": url(f"data/{i}/notebooks/inequality.html")},
            "endpoints": {"aggregates": url(f"{API}datasets/{i}/aggregates.json"), "unit": url(f"{API}datasets/{i}/units/{{geo_id}}.json")},
            "cite": cite, "how_to_cite": (f"Name the dataset, the statistic and the version with every number (for example: {i}, ntl_mean, "
                            f"NTL4Bolivia {d.version}), and cite the dataset (its 'cite') and its source series. The monthly "
                            "datasets are not evaluated against benchmarks (only amendment 2's seam check ran on them): say so."), "license": "CC BY 4.0",
        }
        v.w(f"datasets/{i}.json", doc)

        # aggregates
        zones = []
        for z, zr in a.groupby("zone", sort=False):
            zones.append({"zone": z, "level": zr.level.iloc[0], "name": zr.name.iloc[0], "units": int(G[z].sum()),
                          "values": {st.id: [num(x, v.digits(st)) for x in zr[d.col(st)]] for st in stats if st.id in menu},
                          "shares": {k: [num(x, 4) for x in zr[k]] for k in SHARES},
                          "parts": zone_parts(zr)})
        agg = {"dataset": i, "version": d.version, "periods": P, "statistics": [st.id for st in stats if st.id in menu],
               "columns": {st.id: d.col(st) for st in stats if st.id in menu},
               "units_of_measure": {st.id: v.unit_of(st, s.stats_key) for st in stats if st.id in menu},
               "rule": "Each value is the statistic over all the member pixels of the zone that month, computed directly; for the plain "
                       "and PW means it equals the average of the units weighted by n_px and by pop_wp_2024. Every statistic: "
                       "data/aggregates.csv.",
               "parts_rule": PARTS_RULE.replace("Theil T and the mean log deviation of the lit (MLD) of each view",
                                                "Theil T of each view (the monthly core set has no MLD of the lit)"),
               "zones": zones, "source": url(f"data/{i}/data/aggregates.csv"), "cite": cite}
        if d.rh:
            e1 = np.array([t <= s.era1[1] for t in P])
            W = {"n_px": cube(i, "n_px"), "pop_wp_2024": cube(i, "pop_wp_2024")}
            env = {}
            for st_id, (rule, wcol) in ADDITIVE.items():
                if st_id == "ntl_pc_census":
                    continue
                st = v.STATS[st_id]
                c3, sd = cube(i, d.col(st)), cube(i, f"link_sd_{st.family}")
                for b, sgn in (("lo", -1), ("hi", 1)):
                    cb = np.where(e1[None, :], c3 * np.exp(sgn * Z * sd), c3)
                    for z, rows in G.items():
                        env.setdefault(z, {}).setdefault(st_id, {})[b] = [num(x, v.digits(st)) for x in combine(rule, cb, W[wcol] if wcol else None, rows)]
            agg["envelope"] = {"statistics": [k for k in ADDITIVE if k != "ntl_pc_census"], "zones": env,
                               "note": "Era 1: every unit at the end of its 95 % interval, combined by the zone's rule: an envelope, "
                                       "wider than a 95 % interval of the aggregate."}
        v.w(f"datasets/{i}/aggregates.json", agg)

        # units
        hc = {h: cube(i, d.col(h)) for h in v.EVALUATED}
        bnd = {h: (cube(i, f"{d.col(h)}_lo"), cube(i, f"{d.col(h)}_hi")) for h in v.EVALUATED} if d.rh else {}
        fl = {f: cube(i, f) for f in FLAGS}
        sh = {k: cube(i, k) for k in SHARES}
        first = df[df.period == P[0]].reset_index(drop=True)
        for k, u in enumerate(v.units.itertuples()):
            e = {"unit": {"geo_id": u.geo_id, "ine_mun_id": u.ine_mun_id, "name": u.mun_name, "dept": u.dept, "fifth": int(u.fifth),
                          "page": url(f"municipality/{u.ine_mun_id}/")},
                 "dataset": i, "version": d.version, "periods": P, "seam": list(s.seam), "step_2017": s.phases[2][0],
                 "statistics": {h: [num(x) for x in hc[h][k]] for h in v.EVALUATED},
                 "columns": {h: d.col(h) for h in v.EVALUATED},
                 "flags": {f: np.flatnonzero(fl[f][k] == 1).tolist() for f in FLAGS},
                 "flags_note": "Indices into 'periods' of the months where the flag is 1.",
                 "shares": {kk: [num(x, 4) for x in sh[kk][k]] for kk in SHARES},
                 "annual": url(f"{API}units/{u.geo_id}.json"), "page": url(f"monthly/?u={u.ine_mun_id}"),
                 "all_statistics": url(f"data/{i}/data/panel.csv.gz"), "how_to_cite": doc["how_to_cite"]}
            if d.rh:
                L = first.iloc[k]
                e["interval"] = {"rule": "era 1: value x exp(-/+1.96 link.<family>.sd); era 2: lo = hi = value",
                                 **{h: {"lo": [num(x) for x in bnd[h][0][k]], "hi": [num(x) for x in bnd[h][1][k]]} for h in v.EVALUATED}}
                e["link"] = {f: {"ln": num(L[f"link_ln_{f}"]), "sd": num(L[f"link_sd_{f}"]), "common_sd": num(L[f"link_common_sd_{f}"]),
                                 "identified": int(L[f"link_identified_{f}"])} for f in v.HEADLINE}
            v.w(f"datasets/{i}/units/{u.geo_id}.json", e)

    endpoints = [
        ("datasets/{monthly_id}.json", "One monthly dataset (2.1; inequality statistics since 2.2): eras, seam and January 2017 step by month, its statistics and columns, "
                                       "the flags, the seam check's verdict, limitations, caveats, files (the panel compressed), documents."),
        ("datasets/{monthly_id}/aggregates.json", "The 9 departments and Bolivia x 393 months: the menu statistics, the shares of "
                                                  "light unobserved and in fire pixels, and the parts within and between units "
                                                  "of each view's Theil T."),
        ("datasets/{monthly_id}/units/{geo_id}.json", "One unit, 393 months: the two headline statistics (reharmonized: their 95 % bounds "
                                                      "and the links), the flags, the shares of light unobserved and in fire pixels."),
    ]
    return {"lines": lines, "columns": columns, "endpoints": endpoints, "ids": list(MDS), "periods": P}
