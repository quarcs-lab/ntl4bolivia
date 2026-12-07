"""NTL4Bolivia 2.1: the monthly datasets' part of the website's data build (run by build_data.py, which passes
itself as B for its helpers and checks).

Reads datasets/viirs-like-monthly-{original,reharmonized}/ (pipelines/registry.py MDS), never editing them, and

  checks   their SHA256SUMS (strict); each panel is 343 units x 393 months on units.csv's keys and each
           aggregates file 10 zones x 393 months; the dictionaries list the columns in order; the identities that
           tie the files together (total = mean x pixels; the pixels and the people weight equal the annual
           dataset's of the same year; the reharmonized era 1 = original x exp(link of the family) for every
           scaled statistic, January-March 2012 included, and = the original's for every inequality statistic (2.2);
           the headline intervals; the departments' and Bolivia's
           values of the additive statistics against their units)
  writes   app-data/v3/monthly.json                 periods, eras, seam and step, the flags, the two datasets
           app-data/v3/ds/<id>/stat/<stat>.json     the menu statistics: 343 x 393 values (4 significant digits)
                                                    and the percentiles of each month
           app-data/v3/ds/<id>/agg.json             the menu statistics of the 9 departments and Bolivia, every
                                                    month, and Bolivia's and each department's light unobserved
                                                    and in fire pixels; for the reharmonized dataset the envelope
                                                    of the additive statistics (lo, hi)
           app-data/v3/ds/<id>/flags.json           the months each unit is flagged, per flag (sparse)
           app-data/v3/ds/<id>/link.json            (reharmonized) each unit's two links
  and the downloads (public/data/<id>/): every file of the dataset, the panel as panel.csv.gz and panel.dta.zip
  (each checked, decompressed, against the dataset's SHA256SUMS), and maps/ (wide CSV and GeoPackage of the two
  headline statistics, one column per month). The monthly Earth Engine reductions (_shared/ee_exports/
  viirs-like-monthly/, 1,179 files) are served as one zip (build_data.py). The monthly source rasters are not on the
  site: the repository and the Earth Engine asset hold them.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import zipfile

import geopandas as gpd
import numpy as np
import pandas as pd


def periods(B):
    return B.REG.MONTHS


def check_sums(B):
    return {i: B.check_sums(d.folder, strict=True) for i, d in B.MDS.items()}


# ------------------------------------------------------------------------------------------------ reading
def read_panel(B, d, units):
    P, M = periods(B), len(periods(B))
    p = d.folder / "data" / "panel.csv"
    header = pd.read_csv(p, nrows=0).columns.tolist()
    df = pd.read_csv(p, dtype=B.KEYS, low_memory=False)
    if len(df) != B.N * M or set(df.geo_id) != set(units.geo_id) or sorted(df.period.unique()) != P:
        B.fail(f"{d.id}/data/panel.csv: not a balanced 343 x {M} panel on the units of units.csv")
    if not (df.period == df.year.astype(str) + "-" + df.month.map("{:02d}".format)).all():
        B.fail(f"{d.id}: period is not year-month")
    idx = pd.MultiIndex.from_product([units.geo_id, P], names=["geo_id", "period"])
    df = df.set_index(["geo_id", "period"]).reindex(idx).reset_index()
    missing = [d.col(s) for s in d.stats() if d.col(s) not in df]
    if missing:
        B.fail(f"{d.id}: statistics of the registry missing from the panel: {missing}")
    if B.listed_columns(d, "data/panel.csv") != header:
        B.fail(f"{d.id}: variables.csv does not list the panel's columns in order")
    ids = df[df.period == P[-1]].set_index("geo_id")[["ine_mun_id", "mun_name", "dept"]]
    if not ids.equals(units.set_index("geo_id")[["ine_mun_id", "mun_name", "dept"]]):
        B.fail(f"{d.id}: unit keys or names differ from units.csv")
    return df


def read_aggregates(B, d, units):
    P, M = periods(B), len(periods(B))
    p = d.folder / "data" / "aggregates.csv"
    a = pd.read_csv(p, dtype=B.KEYS)
    zones = [str(int(c)) for c in sorted(units.dept_code.unique())] + ["BO"]
    if len(a) != len(zones) * M or set(a.zone) != set(zones) or sorted(a.period.unique()) != P:
        B.fail(f"{d.id}/data/aggregates.csv: expected 9 departments and Bolivia x {M} months")
    if B.listed_columns(d, "data/aggregates.csv") != pd.read_csv(p, nrows=0).columns.tolist():
        B.fail(f"{d.id}: variables.csv does not list the aggregates' columns in order")
    idx = pd.MultiIndex.from_product([zones, P], names=["zone", "period"])
    return a.set_index(["zone", "period"]).reindex(idx).reset_index()


def mcube(B, df, col):
    return df[col].to_numpy(dtype=float).reshape(B.N, len(periods(B)))


def mzcube(B, a, col):
    return a[col].to_numpy(dtype=float).reshape(-1, len(periods(B)))


# ------------------------------------------------------------------------------------------------ checks
def identities(B, units, panels, aggs, annual_panels, popc):
    """The identities of the monthly files (B.check fails the build on the first that does not hold)."""
    P = periods(B)
    G = B.groups(units)
    yidx = np.array([B.YEARS.index(int(t[:4])) for t in P])
    o, r = B.MDS["viirs-like-monthly-original"], B.MDS["viirs-like-monthly-reharmonized"]
    po, pr = panels[o.id], panels[r.id]
    ann = annual_panels[o.annual.id]
    check = B.check
    check(f"{o.id} ntl_sum = ntl_mean x n_px", B.close(po.ntl_sum, po.ntl_mean * po.n_px).all())
    for c in ("n_px", "n_px_all", "pop_wp_2024"):
        check(f"{o.id} {c} = {o.annual.id}'s of the same year", bool((mcube(B, po, c) == B.cube(ann, c)[:, yidx]).all()))
        check(f"{c} identical in both monthly datasets", bool((po[c].to_numpy() == pr[c].to_numpy()).all()))
    e1 = (po.period <= o.series.era1[1]).to_numpy()
    scaled = [st for st in r.stats() if st.kind != "size" and not st.shape]
    bad = [st.id for st in scaled if not B.close(pr[r.col(st)][e1], po[st.id][e1] * np.exp(pr[f"link_ln_{st.family}"][e1])).all()]
    check(f"{r.id} era 1 (to 2012-03) = original x exp(link of the family), {len(scaled)} statistics", not bad, str(bad) if bad else "")
    # 2.2: an inequality statistic ignores scale, so in era 1 it equals the original's; both files write the new ones to
    # 6 significant digits, so they may differ by one unit in the 6th digit (relative 1e-5)
    shape = [st for st in r.stats() if st.shape]

    def same6(a, b) -> bool:
        a, b = np.asarray(a, float), np.asarray(b, float)
        return bool(((np.isnan(a) & np.isnan(b)) | (np.abs(a - b) <= 1e-5 * np.maximum(np.abs(a), np.abs(b)))).all())
    bad = [st.id for st in shape if not same6(pr[r.col(st)][e1], po[st.id][e1])]
    check(f"{r.id} era 1 (to 2012-03): each inequality statistic = the original's (to 6 digits), {len(shape)} statistics",
          not bad, str(bad) if bad else "")
    for w, h in B.HEADLINE.items():
        v, lo, hi, sd = pr[r.col(h)], pr[f"{r.col(h)}_lo"], pr[f"{r.col(h)}_hi"], pr[f"link_sd_{w}"]
        check(f"{r.id} {h}: lo <= value <= hi", bool(((lo <= v + 1e-12) & (v <= hi + 1e-12)).all()))
        ok = B.close(lo[e1], v[e1] * np.exp(-1.96 * sd[e1]), 1e-12).all() and B.close(hi[e1], v[e1] * np.exp(1.96 * sd[e1]), 1e-12).all() \
            and bool((lo[~e1] == v[~e1]).all() and (hi[~e1] == v[~e1]).all())
        check(f"{r.id} {h}: interval = value x exp(-/+1.96 link_sd_{w}) in era 1, the value in era 2", ok)
    W = {"n_px": mcube(B, po, "n_px"), "pop_wp_2024": mcube(B, po, "pop_wp_2024"),
         "pop_census": B.cube(popc, "pop_census")[:, yidx]}
    for d in (o, r):
        a, p = aggs[d.id], panels[d.id]
        for st_id, (rule, wcol) in B.ADDITIVE.items():
            col = d.col(st_id)
            got = np.vstack([B.combine(rule, mcube(B, p, col), W[wcol] if wcol else None, rows) for rows in G.values()])
            check(f"{d.id} departments and Bolivia: {col} from the units ({rule})", B.close(got, mzcube(B, a, col), 1e-9).all())
    return W


# ------------------------------------------------------------------------------------------------ web data
FLAGS = ["flag_obs_gap", "flag_fire", "flag_repeat_months", "flag_viirs_2012"]
SHARES = ["obs_none_light_share", "fire_light_share"]


def title_es(d):
    return f"VIIRS-like mensual, {'original' if d.kind == 'original' else 'rearmonizado'}"


def cite(B, d):
    text = (d.folder / "README.md").read_text(encoding="utf-8")
    block = text.split("## Cite", 1)[1].strip().split("\n\n", 1)[0]
    s = " ".join(l.lstrip("> ").strip() for l in block.splitlines())
    s = B.re.sub(r"[*`]", "", s)
    if d.id not in s or d.version not in s or not s.endswith(f"https://doi.org/{B.REG.DOI}"):
        B.fail(f"{d.id} README: the citation does not name the dataset and version, or does not end with the DOI")
    return s


def limits(B, d):
    text = (d.folder / "QUALITY.md").read_text(encoding="utf-8")
    out = [{"code": c, "title": t.strip()} for c, t in B.re.findall(r"^\*\*(L\d{2})\. ([^*]+?)\.?\*\*", text, flags=B.re.M)]
    if len(out) < 10:
        B.fail(f"{d.id} QUALITY.md: expected at least 10 limitations, found {len(out)}")
    return out


def menu(B):
    J = B.json.loads((B.ROOT / "pipelines" / "originals" / "results" / "stats_menu_monthly.json").read_text())
    m = J["menu"]
    annual = [k for k, st in B.STATS.items() if st.menu and "monthly" in st.freqs]
    if m != annual:
        B.fail("the monthly menu differs from the annual menu less the annual-only statistics (DECISIONS D35, D47)")
    return m


def web(B, units, panels, aggs, W, sizes):
    P = periods(B)
    M = len(P)
    G = B.groups(units)
    zone_codes = list(G)
    MENU = menu(B)
    S = B.MSERIES["viirs-like-monthly"]
    out = {
        "version": B.REG.RELEASE, "periods": P, "years": B.YEARS, "order": list(B.MDS),
        "default": {"ds": "viirs-like-monthly-original", "stat": B.REG.DEFAULT_STAT},
        "seam": list(S.seam), "step": S.phases[2][0], "viirs2012": list(B.REG.VIIRS_2012),
        "eras": [{"id": k + 1, "from": e[0], "to": e[1], "en": n, "es": B.ERA_ES[n]}
                 for k, (e, n) in enumerate(zip((S.era1, S.era2), S.era_names))],
        "full_years": {"1": [1993, 2011], "2": [2013, 2024]},
        "flags": FLAGS, "menu": MENU, "datasets": {},
    }

    def domain(a):
        v = a[np.isfinite(a)]
        pos = v[v > 0]
        return {"min": B.sig(v.min()) if v.size else None, "max": B.sig(v.max()) if v.size else None,
                "p005": B.sig(np.quantile(pos, 0.005)) if pos.size else None,
                "p995": B.sig(np.quantile(pos, 0.995)) if pos.size else None,
                "eps_auto": B.sig(0.1 * float(np.median(pos))) if pos.size else None,
                "q9": [B.sig(float(q)) for q in np.quantile(pos, [k / 9 for k in range(1, 9)])] if pos.size else None}

    def bands(a, n):
        q = np.nanpercentile(a, [10, 25, 50, 75, 90], axis=0)
        return {f"p{k}": [B.sig(x, n) for x in q[j]] for j, k in enumerate((10, 25, 50, 75, 90))}

    for i, d in B.MDS.items():
        df, a = panels[i], aggs[i]
        dct = B.dictionary(d.folder, "data/panel.csv")
        key = B.APP / "ds" / i
        stats = [st for st in d.stats() if st.id in MENU]
        vars_meta = {}
        agg = {"stats": [st.id for st in stats], "zones": zone_codes, "v": {}, "lo": {}, "hi": {}, "shares": {}}
        for st in stats:
            col = d.col(st)
            c3 = mcube(B, df, col)
            r = dct.loc[col]
            vars_meta[st.id] = {"col": col, "label": r.label, "units": r.units, "definition": r.definition[:700], **domain(c3)}
            n = B.digits(st)
            sizes.setdefault("ds/<monthly>/stat/*", 0)
            sizes["ds/<monthly>/stat/*"] += B.jdump({"stat": st.id, "col": col, "data": B.jcube(c3, n), "bands": bands(c3, n)},
                                                    key / "stat" / f"{st.id}.json")
            z = mzcube(B, a, col)
            agg["v"][st.id] = {zc: [B.sig(x, n) for x in z[k]] for k, zc in enumerate(zone_codes)}
            if d.rh and st.id in B.ADDITIVE:
                rule, wcol = B.ADDITIVE[st.id]
                sd = mcube(B, df, f"link_sd_{st.family}")
                e1 = np.array([t <= S.era1[1] for t in P])
                for b, sgn in (("lo", -1), ("hi", 1)):
                    cb = np.where(e1[None, :], c3 * np.exp(sgn * 1.96 * sd), c3)
                    env = np.vstack([B.combine(rule, cb, W[wcol] if wcol else None, rows) for rows in G.values()])
                    agg[b][st.id] = {zc: [B.sig(x, n) for x in env[k]] for k, zc in enumerate(zone_codes)}
        for c in SHARES:
            z = mzcube(B, a, c)
            agg["shares"][c] = {zc: [B.sig(x, 3) for x in z[k]] for k, zc in enumerate(zone_codes)}
        sizes[f"ds/{i}/agg.json"] = B.jdump(agg, key / "agg.json")
        fl = {}
        for f in FLAGS:
            c = mcube(B, df, f)
            if not np.isin(c[np.isfinite(c)], (0, 1)).all():
                B.fail(f"{i}: {f} is not 0/1")
            fl[f] = [np.flatnonzero(row == 1).tolist() for row in c]
        sizes[f"ds/{i}/flags.json"] = B.jdump({"flags": FLAGS, "units": fl}, key / "flags.json")
        if d.rh:
            first = df[df.period == P[0]]
            link = {"era1": list(S.era1)}
            for w in B.HEADLINE:
                link[w] = {"ln": [B.sig(x, 6) for x in first[f"link_ln_{w}"]], "sd": [B.sig(x, 4) for x in first[f"link_sd_{w}"]],
                           "csd": [B.sig(x, 4) for x in first[f"link_common_sd_{w}"]], "id": [int(x) for x in first[f"link_identified_{w}"]]}
                for c in (f"link_ln_{w}", f"link_sd_{w}"):
                    if not (mcube(B, df, c) == mcube(B, df, c)[:, :1]).all():
                        B.fail(f"{i}: {c} varies over the months")
            sizes[f"ds/{i}/link.json"] = B.jdump(link, key / "link.json")
        out["datasets"][i] = {
            "id": i, "kind": d.kind, "order": d.order, "version": d.version, "stem": d.stem,
            "title": {"en": d.title, "es": title_es(d)}, "annual": d.annual.id, "twin": d.twin.id,
            "stats": [st.id for st in stats], "all_stats": [st.id for st in d.stats()], "vars": vars_meta,
            "limits": limits(B, d), "cite": cite(B, d), "rows": int(len(df)),
            "flag_counts": {f: int(sum(len(x) for x in fl[f])) for f in FLAGS},
        }
    sizes["monthly.json"] = B.jdump(out, B.APP / "monthly.json")
    return out


# ------------------------------------------------------------------------------------------------ downloads
TITLES = {
    "data/panel.csv.gz": ("data", "Panel: 343 units x 393 months, every statistic and flag (CSV, gzip; unzipped = the repository's data/panel.csv)",
                          "Panel: 343 unidades x 393 meses, cada estadístico y señal (CSV, gzip; descomprimido = data/panel.csv del repositorio)"),
    "data/panel.dta.zip": ("data", "Panel (Stata 14+, labelled, xtset mun_id ym; ZIP)", "Panel (Stata 14+, con etiquetas, xtset mun_id ym; ZIP)"),
    "data/aggregates.csv": ("data", "The 9 departments and Bolivia x 393 months, every statistic (CSV)",
                            "Los 9 departamentos y Bolivia x 393 meses, cada estadístico (CSV)"),
    "notebooks/monthly.html": ("notebooks", "Executed notebook: the months, the seasons, clouds and fires, the seam (HTML)",
                               "Cuaderno ejecutado: los meses, las estaciones, nubes e incendios, la costura (HTML)"),
    "notebooks/monthly.ipynb": ("notebooks", "Executed notebook: the months, the seasons, clouds and fires, the seam (Jupyter)",
                                "Cuaderno ejecutado: los meses, las estaciones, nubes e incendios, la costura (Jupyter)"),
    "validation/notebook_summary.json": ("validation", "The numbers the notebook's text quotes (JSON)", "Las cifras que cita el texto del cuaderno (JSON)"),
    "SHA256SUMS": ("license", "Checksums of every file of the repository's folder (SHA-256; panel.csv and panel.dta as unzipped)",
                   "Sumas de verificación de cada archivo de la carpeta del repositorio (SHA-256; panel.csv y panel.dta descomprimidos)"),
}
COMPRESSED = {"data/panel.csv": "data/panel.csv.gz", "data/panel.dta": "data/panel.dta.zip"}


def title(B, rel):
    if rel in TITLES:
        return TITLES[rel]
    if rel in B.DOC_TITLES:
        g, en, es = B.DOC_TITLES[rel]
        return g, en.replace("33 years", "393 months"), es.replace("33 años", "393 meses")
    B.fail(f"monthly: no title for {rel}")


def compressed(B, src, rel, out, digest):
    """data/panel.csv -> .csv.gz (gzip, no name or time in the header) or data/panel.dta -> .dta.zip (fixed date); the
    decompressed bytes must equal the repository's (SHA256SUMS)."""
    raw = src.read_bytes()
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix == ".gz":
        with open(out, "wb") as f, gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0, compresslevel=9) as g:
            g.write(raw)
        back = gzip.decompress(out.read_bytes())
    else:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            info = zipfile.ZipInfo(src.name, date_time=B.ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, raw)
        with zipfile.ZipFile(out) as z:
            back = z.read(src.name)
    if hashlib.sha256(back).hexdigest() != digest:
        B.fail(f"{rel}: the compressed copy does not decompress to the repository's file")


def downloads(B, catalog, units, panels, aggs, geo, msums):
    P = periods(B)
    dept_geo = geo.dissolve(by="dept_code", as_index=False)[["dept_code", "dept", "geometry"]]
    for i, d in B.MDS.items():
        out = B.DATA_OUT / i
        for rel, dg in msums[i].items():
            if rel in COMPRESSED:
                dst = out / COMPRESSED[rel]
                compressed(B, d.folder / rel, rel, dst, dg)
                g, en, es = title(B, COMPRESSED[rel])
                B.add(catalog, dst, i, g, en, es)
                continue
            dst = out / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            B.shutil.copyfile(d.folder / rel, dst)
            got = B.sha256(dst)
            if got != dg:
                B.fail(f"{i}/{rel}: the copy differs from SHA256SUMS")
            g, en, es = title(B, rel)
            B.add(catalog, dst, i, g, en, es, *B.table_shape(dst), sha=got)
        dst = out / "SHA256SUMS"
        B.shutil.copyfile(d.folder / "SHA256SUMS", dst)
        g, en, es = title(B, "SHA256SUMS")
        B.add(catalog, dst, i, g, en, es)

        df, a = panels[i], aggs[i]
        heads = [d.col(h) for h in B.EVALUATED]
        tag = [t.replace("-", "") for t in P]                       # ntl_mean_199204: a column name Stata and R accept
        w = units[["geo_id", "ine_mun_id", "mun_name", "dept", "dept_code", "unit_type", "fifth"]].reset_index(drop=True)
        block = {f"{c}_{t}": mcube(B, df, c)[:, j] for c in heads for j, t in enumerate(tag)}
        w = pd.concat([w, pd.DataFrame(block)], axis=1)
        maps = out / "maps"
        maps.mkdir(parents=True, exist_ok=True)
        f = maps / f"{d.stem}_wide.csv"
        w.to_csv(f, index=False)
        what = " and ".join(heads)
        B.add(catalog, f, i, "maps", f"Wide, one row per unit: {what} x 393 months, columns <statistic>_YYYYMM (CSV)",
              f"Ancha, una fila por unidad: {' y '.join(heads)} x 393 meses, columnas <estadístico>_AAAAMM (CSV)", len(w), w.shape[1])
        mun = gpd.GeoDataFrame(w.merge(geo[["geo_id", "geometry"]], on="geo_id", validate="1:1"), geometry="geometry", crs=geo.crs)
        dz = a[a.zone != "BO"]
        dept = pd.DataFrame([{"dept_code": int(z), **{f"{c}_{t}": v for c in heads for t, v in zip(tag, g_[c])}}
                             for z, g_ in dz.groupby("zone", sort=False)])
        dept = gpd.GeoDataFrame(dept.merge(dept_geo, on="dept_code", validate="1:1"), geometry="geometry", crs=geo.crs)
        f = maps / f"{d.stem}_wide.gpkg"
        mun.to_file(f, layer="municipalities", driver="GPKG")
        dept.to_file(f, layer="departments", driver="GPKG", mode="a")
        B.add(catalog, f, i, "maps", "Wide, ready to map: municipalities and departments, the two headline statistics by month (GeoPackage)",
              "Ancha, lista para mapear: municipios y departamentos, los dos estadísticos principales por mes (GeoPackage)", B.N, mun.shape[1] - 1)
