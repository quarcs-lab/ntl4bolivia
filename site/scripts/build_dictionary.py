"""The website's data dictionary (/dictionary/, components/DictionaryView.tsx): run by build_data.py, which passes itself
as B for its helpers, the panels and the checks.

Every column of each dataset's data/panel.csv and data/aggregates.csv, from four sources:

  datasets/<id>/data/variables.csv   position, type, Stata format, units, value labels, the English label and the full
                                     construction note
  pipelines/registry.py (STATS)      a statistic's names (EN/ES), family, kind, view, scale, years, menu and evaluation
  scripts/stats_text.json            a statistic's plain description and caveat (EN/ES)
  scripts/dictionary_text.json       the other columns' plain texts (EN/ES), the groups, the parts of a column name and
                                     the roles of derived columns (_lo, _hi, _rs, _ds, _within, _between)

Writes
  app-data/v3/dict/index.json            the groups, the parts of a name, the datasets, the units (for the examples)
                                         and the panel's columns across the six datasets
  app-data/v3/dict/<id>.json             every column of panel.csv and aggregates.csv, with its texts and facts
  app-data/v3/dict/<id>/dist.json        each numeric panel column's distribution in each year (annual: the 343 units;
                                         monthly: the year's unit-months): quantiles, the shares 0 and missing, and a
                                         16-bin histogram on one grid for all years (log bins for a log-scale statistic)
                                         or the count of each code (a coded column)
  app-data/v3/dict/<id>/agg.json         the aggregates' values: each zone and year (annual); Bolivia, each month (monthly)
  app-data/v3/dict/x/<ine>.json          (annual) a unit's values of the panel columns that unit/<ine>.json does not carry
  app-data/v3/dict/m/<id>/<ine>.json     (monthly) every panel column of the featured units, every month
Checks (the build fails): every column has a group and a name and a plain text in English and Spanish, every part of
its name is known, every text of dictionary_text.json is used; the medians, the examples and the statistics' values
in unit/<ine>.json equal the panels.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
TEXT = json.loads((HERE / "dictionary_text.json").read_text(encoding="utf-8"))
STX = json.loads((HERE / "stats_text.json").read_text(encoding="utf-8"))["stats"]
ROLE = re.compile(r"^(?P<base>.+)_(?P<role>lo|hi|rs|ds)$")
DECOMP = re.compile(r"^(?P<stat>.+)_(?P<role>within|between)(?:_rh)?$")
VIEW_GROUP = {"ntl": "ineq_land", "ntl_pw": "ineq_people", "ntl_lpp": "ineq_lpp", "lpp": "ineq_lpp", "nldi": "ineq_nldi",
              "spatial": "ineq_spatial", "settle": "ineq_settle"}
FILES = {"panel": "data/panel.csv", "aggregates": "data/aggregates.csv"}
NUMERIC = ("integer", "float", "double")
NB = 16


def versions(B) -> dict:
    """The (dataset, file:column) pairs of 1.0 (the targets of v1_columns.sha256) and of 2.1 (v21_columns.sha256)."""
    pat = re.compile(r"datasets/([^/\s]+)/(data/[^:\s]+):(\S+)")
    reg = B.ROOT / "pipelines" / "regression"
    out = {}
    for k, f, pick in (("v1", "v1_columns.sha256", -1), ("v21", "v21_columns.sha256", 0)):
        out[k] = set()
        for line in (reg / f).read_text().splitlines():
            m = pat.findall(line)
            if m:
                out[k].add((m[pick][0], f"{m[pick][1]}:{m[pick][2]}"))
    if not out["v1"] or not out["v21"]:
        B.fail("dictionary: no columns read from pipelines/regression/*_columns.sha256")
    return out


def agg_anchor(B, d) -> str:
    """The anchor of the DATA_GUIDE section on data/aggregates.csv, as the site's documents slug it ("### 7.5
    `data/aggregates.csv`" -> 75-dataaggregatescsv): the expert card links an aggregates column there."""
    for line in (d.folder / "DATA_GUIDE.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{2,4} ([\d.]+) `data/aggregates\.csv`", line)
        if m:
            return m[1].replace(".", "") + "-dataaggregatescsv"
    B.fail(f"dictionary: {d.id}/DATA_GUIDE.md has no section on data/aggregates.csv")


def value_labels(s: str) -> list:
    """'0 = no; 1 = yes' -> [[0, 'no'], [1, 'yes']] (integer codes only)."""
    out = []
    for part in [x.strip() for x in s.split(";") if x.strip()]:
        code, _, lab = part.partition(" = ")
        if not lab or not re.fullmatch(r"-?\d+", code.strip()):
            return []
        out.append([int(code), lab.strip()])
    return out


def resolve(B, d, col: str, statcols: dict):
    """(statistic, role) of a column: 'value' for a statistic's own column, lo/hi/rs/ds for a derived column of a
    reharmonized headline, within/between for a decomposition in aggregates.csv; (None, None) for the other columns."""
    if col in statcols:
        return statcols[col], "value"
    m = ROLE.match(col)
    if m and m["base"] in statcols:
        return statcols[m["base"]], m["role"]
    m = DECOMP.match(col)
    if m and m["stat"] in B.STATS and B.STATS[m["stat"]] in statcols.values():
        return B.STATS[m["stat"]], m["role"]
    return None, None


def group_of(st, role, col: str) -> str:
    if st is None:
        return TEXT["columns"][col]["group"]
    if role in ("within", "between"):
        return "ineq_decomp"
    if role in ("lo", "hi", "rs", "ds"):
        return "rh"
    if st.kind == "inequality":
        return "ineq_tv" if st.id.endswith("_tv") else VIEW_GROUP[st.view]
    if st.kind == "size":
        return "size"
    return "people" if st.family == "pw" else st.kind


def key_of(st, role, col: str) -> str:
    """The row of the across-datasets matrix: a statistic (and its role), or a column named alike in every dataset."""
    if st is not None:
        return st.id if role == "value" else f"{st.id}:{'scale' if role in ('rs', 'ds') else role}"
    return col[:-3] if col.endswith("_rh") else col


def texts(st, role, col: str) -> dict:
    out = {}
    for lang in ("en", "es"):
        if st is None:
            t = TEXT["columns"][col][lang]
            out[lang] = {"name": t["name"], "plain": t["plain"], "caveat": ""}
        else:
            name = st.en[0] if lang == "en" else st.es[0]
            if role == "value":
                out[lang] = {"name": name, "plain": STX[st.id][lang]["desc"], "caveat": STX[st.id][lang]["caveat"]}
            else:
                r = TEXT["roles"][role][lang]
                out[lang] = {"name": r["name"].format(name=name), "plain": r["plain"], "caveat": ""}
    return out


def rh_behaviour(st) -> str:
    """How the reharmonized datasets carry a statistic: unchanged (sizes), scaled by the unit's link (the light
    statistics), recomputed on their own images (inequality), or not at all (the original datasets only)."""
    if st.kind == "size":
        return "unchanged"
    if st.rh:
        return "scaled"
    return "recomputed" if st.shape else "original"


def related(B, d, st, col: str, cols: list[str]) -> list[str]:
    """Columns of the same file to read with this one: the statistic's own column and its derived columns (its interval
    and scale, or its parts within and between units), the log of a headline, its twin with each year's people, the menu
    statistic it restates or the statistics that restate it."""
    base = d.col(st)
    rh = "_rh" if d.rh else ""
    want = [base, f"{base}_lo", f"{base}_hi", f"{base}_rs", f"{base}_ds", f"{st.id}_within{rh}", f"{st.id}_between{rh}", f"ln_{base}"]
    carried = {s.id for s in d.stats()}
    twin = st.id[:-3] if st.id.endswith("_tv") else f"{st.id}_tv"
    if twin in carried:
        want.append(d.col(twin))
    restates = B.REG.MENU_RESTATES
    if restates.get(st.id) in carried:
        want.append(d.col(restates[st.id]))
    want += [d.col(k) for k, v in restates.items() if v == st.id and k in carried]
    have = set(cols)
    return [c for c in dict.fromkeys(want) if c in have and c != col][:8]


def entry(B, d, row: dict, file: str, vers: dict, statcols: dict, cols: list[str]) -> dict:
    col = row["variable"]
    st, role = resolve(B, d, col, statcols)
    if st is None and col not in TEXT["columns"]:
        B.fail(f"dictionary: {d.id} {file}: {col} is neither a statistic nor in dictionary_text.json")
    pair = (d.id, f"{file}:{col}")
    since = "1.0" if pair in vers["v1"] else (B.REG.V21 if d.id in B.MDS else B.REG.V20) if pair in vers["v21"] else B.REG.RELEASE
    e = {"v": col, "pos": int(row["position"]), "type": row["type"], "fmt": row["format"], "units": row["units"],
         "vl": value_labels(row["value_label"]), "label": row["label"], "def": row["definition"],
         "g": group_of(st, role, col), "key": key_of(st, role, col), "since": since, **texts(st, role, col)}
    if st is not None:
        e["stat"], e["role"] = st.id, role
        e["x"] = {"family": "people" if st.family == "pw" else "area", "kind": st.kind, "view": st.view, "scale": st.scale,
                  "unit": st.unit, "evaluated": st.evaluated, "menu": st.menu, "why": B.REG.MENU_DESIGN.get(st.id, ""),
                  "rh": rh_behaviour(st), "years": list(st.years), "source": st.source, "threshold": st.threshold,
                  "limit": STX[st.id]["limit"]}
        rel = related(B, d, st, col, cols)
        if rel:
            e["rel"] = rel
    for p in col.split("_"):
        if p not in TEXT["parts"]:
            B.fail(f"dictionary: {d.id}: the part '{p}' of {col} is not in dictionary_text.json parts")
    if e["g"] not in TEXT["groups"]:
        B.fail(f"dictionary: {d.id}: {col}'s group {e['g']} is not in dictionary_text.json groups")
    for lang in ("en", "es"):
        if not e[lang]["name"] or not e[lang]["plain"]:
            B.fail(f"dictionary: {d.id} {file}: {col} has no {lang} name or plain text")
    return e


def ndig(B, e: dict) -> int:
    return B.digits(B.STATS[e["stat"]]) if "stat" in e else 6


def cell(B, x, e: dict):
    """A cell for JSON: text as it is, integers whole, other numbers to the statistic's significant digits, missing as
    null."""
    if isinstance(x, str):
        return x
    if x is None or pd.isna(x):
        return None
    if e["type"] == "integer":
        return int(round(float(x)))
    return B.sig(x, ndig(B, e))


def series(vals: list):
    """A column of one unit over time: a scalar if it never changes, else the list."""
    return vals[0] if all(v == vals[0] for v in vals) else vals


def dist_of(B, values: np.ndarray, years: np.ndarray, e: dict, ylist: list[int]) -> dict:
    """Per year [n, missing, zero, min, p10, p25, p50, p75, p90, max] (shares as fractions) and either the count of each
    code or a histogram of NB bins on one grid for all years ('z': the zeros, outside a log grid)."""
    v = values.astype(float)
    fin = np.isfinite(v)
    log = e.get("x", {}).get("scale") == "log" and bool((v[fin] >= 0).all())
    out = {"q": {}, "c": {}}
    if e["vl"]:
        out["codes"] = [c for c, _ in e["vl"]]
    else:
        pos = v[fin & (v > 0)] if log else v[fin]
        if pos.size == 0:
            log, lo, hi = False, 0.0, 1.0
        elif log:
            lo, hi = float(np.log10(np.quantile(pos, 0.005))), float(np.log10(pos.max()))
        else:
            lo, hi = float(pos.min()), float(pos.max())
        if hi <= lo:
            hi = lo + 1.0
        out["h"] = {"lo": B.sig(lo, 6), "hi": B.sig(hi, 6), "log": log}
        if log:
            out["z"] = {}
    for y in ylist:
        a = v[years == y]
        f = a[np.isfinite(a)]
        row = [int(a.size), B.sig(1 - f.size / a.size, 3), B.sig(float((f == 0).sum()) / a.size, 3)]
        row += [B.sig(x, 4) for x in [f.min(), *np.quantile(f, [0.1, 0.25, 0.5, 0.75, 0.9]), f.max()]] if f.size else [None] * 7
        out["q"][str(y)] = row
        if e["vl"]:
            out["c"][str(y)] = [int((f == c).sum()) for c in out["codes"]]
        else:
            h = out["h"]
            g = np.log10(f[f > 0]) if h["log"] else f
            cnt, _ = np.histogram(np.clip(g, h["lo"], h["hi"]), bins=NB, range=(h["lo"], h["hi"]))
            out["c"][str(y)] = cnt.astype(int).tolist()
            if h["log"]:
                out["z"][str(y)] = int((f == 0).sum())
    return out


def web(B, units: pd.DataFrame, panels: dict, aggs: dict, mpanels: dict, maggs: dict, sizes: dict) -> None:
    vers = versions(B)
    out = B.APP / "dict"
    allds = {**B.DS, **B.MDS}
    frames = {**{i: (panels[i], aggs[i]) for i in B.DS}, **{i: (mpanels[i], maggs[i]) for i in B.MDS}}
    ines = units.ine_mun_id.to_numpy()
    if set(TEXT["featured_monthly"]) - set(ines):
        B.fail("dictionary: a featured monthly unit is not one of the 343")
    sizes.setdefault("dict/*", 0)
    used, entries, index_ds = set(), {}, []
    for i, d in allds.items():
        monthly = i in B.MDS
        dct = pd.read_csv(d.folder / "data" / "variables.csv", dtype=str).fillna("")
        statcols = {d.col(st): st for st in d.stats()}
        doc = {"id": i, "freq": "monthly" if monthly else "annual"}
        p, a = frames[i]
        for f, path in FILES.items():
            rows = dct[dct.file == path].copy()
            rows["position"] = rows.position.astype(int)
            rows = rows.sort_values("position")
            cols = rows.variable.tolist()
            df = p if f == "panel" else a
            if set(cols) != set(df.columns):  # (their order: build_data.listed_columns; the frames lead with their keys)
                B.fail(f"dictionary: {i} {path}: variables.csv and the file's columns differ")
            doc[f] = [entry(B, d, r, path, vers, statcols, cols) for r in rows.to_dict("records")]
            used |= {c for c in cols if c in TEXT["columns"]}
        entries[i] = doc
        sizes["dict/*"] += B.jdump(doc, out / f"{i}.json")

        # the distributions of the panel's numeric columns, by year (not of the year itself)
        ylist = sorted(int(y) for y in p.year.unique())
        yrs = p.year.to_numpy()
        dist = {"years": ylist, "of": "unit-months" if monthly else "units", "cols": {}}
        for e in doc["panel"]:
            if e["type"] in NUMERIC and e["v"] != "year":
                dist["cols"][e["v"]] = dist_of(B, p[e["v"]].to_numpy(), yrs, e, ylist)
        sizes["dict/*"] += B.jdump(dist, out / i / "dist.json")
        col = d.col("ntl_mean")
        got = dist["cols"][col]["q"][str(ylist[-1])][6]
        want = B.sig(float(np.nanmedian(p.loc[p.year == ylist[-1], col])), 4)
        if got != want:
            B.fail(f"dictionary: {i}: the median of {col} in {ylist[-1]} is {got}, the panel's {want}")

        # the aggregates: every zone and year (annual), or Bolivia every month (monthly)
        num = [e for e in doc["aggregates"] if e["type"] in NUMERIC]
        if monthly:
            bo = a[a.zone == "BO"]
            ag = {"zones": ["BO"], "names": ["Bolivia"], "periods": bo.period.tolist(),
                  "values": {e["v"]: [[cell(B, x, e) for x in bo[e["v"]]]] for e in num}}
        else:
            zones = list(dict.fromkeys(a.zone.astype(str)))
            za = {z: a[a.zone.astype(str) == z] for z in zones}
            if any(za[z].year.tolist() != ylist for z in zones):
                B.fail(f"dictionary: {i}: the aggregates are not every zone in every year, in order")
            ag = {"zones": zones, "names": [za[z]["name"].iloc[0] for z in zones], "years": ylist,
                  "values": {e["v"]: [[cell(B, x, e) for x in za[z][e["v"]]] for z in zones] for e in num}}
        sizes["dict/*"] += B.jdump(ag, out / i / "agg.json")
        index_ds.append({"id": i, "freq": doc["freq"], "kind": d.kind, "series": d.series.key,
                         "base": d.series.base or d.series.key, "unit": d.series.unit_short,
                         "title": {"en": d.title, "es": B.MB.title_es(d) if monthly else B.title_es(d)},
                         "n": {"panel": len(doc["panel"]), "aggregates": len(doc["aggregates"])}, "agg_anchor": agg_anchor(B, d),
                         "from": str(p.period.iloc[0]) if monthly else ylist[0],
                         "to": str(p.period.iloc[-1]) if monthly else ylist[-1]})
    stale = set(TEXT["columns"]) - used
    if stale:
        B.fail(f"dictionary: dictionary_text.json columns that no dataset has: {sorted(stale)}")

    # the panel's columns across the six datasets: one row per statistic, role or column
    mx = {}
    for i, doc in entries.items():
        for e in doc["panel"]:
            r = mx.setdefault(e["key"], {"key": e["key"], "g": e["g"], "en": e["en"]["name"], "es": e["es"]["name"], "cols": {}})
            r["cols"][i] = e["v"]

    # annual examples: a unit's values of the panel columns unit/<ine>.json does not carry (the statistics' own are there)
    T = B.T
    for k, ine in enumerate(ines):
        x = {}
        for i in B.DS:
            sub = panels[i].iloc[k * T:(k + 1) * T]
            if (sub.ine_mun_id != ine).any():
                B.fail(f"dictionary: {i}: the rows of {ine} are not where expected")
            x[i] = {e["v"]: series([cell(B, v, e) for v in sub[e["v"]]]) for e in entries[i]["panel"] if e.get("role") != "value"}
        sizes["dict/*"] += B.jdump(x, out / "x" / f"{ine}.json")
    if B.WRITE:  # spot check: unit/<ine>.json holds each statistic's own column (the _rh one in a reharmonized dataset)
        k = int(np.flatnonzero(ines == "020105")[0])
        uf = json.loads((B.APP / "unit" / "020105.json").read_text())
        for i, d in B.DS.items():
            sub = panels[i].iloc[k * T:(k + 1) * T]
            for st in (B.STATS["ntl_mean"], B.STATS["ntl_pw_gini"], B.STATS["ntl_sum"]):
                if uf["values"][i][st.id] != [B.sig(v, B.digits(st)) for v in sub[d.col(st)]]:
                    B.fail(f"dictionary: {i}: unit/020105.json {st.id} is not the panel's {d.col(st)}")
    # monthly examples: every panel column of the featured units, every month
    for i in B.MDS:
        p = mpanels[i]
        M = len(p) // B.N
        for ine in TEXT["featured_monthly"]:
            k = int(np.flatnonzero(ines == ine)[0])
            sub = p.iloc[k * M:(k + 1) * M]
            if (sub.ine_mun_id != ine).any():
                B.fail(f"dictionary: {i}: the rows of {ine} are not where expected")
            sizes["dict/*"] += B.jdump({e["v"]: series([cell(B, v, e) for v in sub[e["v"]]]) for e in entries[i]["panel"]},
                                       out / "m" / i / f"{ine}.json")

    index = {"version": B.RELEASE, "groups": [{"id": k, **v} for k, v in TEXT["groups"].items()], "parts": TEXT["parts"],
             "start_here": TEXT["start_here"], "datasets": index_ds, "matrix": list(mx.values()),
             "units": [[r.ine_mun_id, r.mun_name, r.dept] for r in units.itertuples()],
             "featured": TEXT["featured_monthly"], "default_unit": "020105", "default_ds": B.DEFAULT["ds"]}
    sizes["dict/*"] += B.jdump(index, out / "index.json")
    n = sum(len(doc["panel"]) + len(doc["aggregates"]) for doc in entries.values())
    print(f"  dictionary: {n} columns of {len(entries)} datasets ({len(mx)} rows across datasets): each with a group, "
          f"English and Spanish texts and known name parts; medians and examples equal the panels")
