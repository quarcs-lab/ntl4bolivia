#!/usr/bin/env python
"""Clean the Bolivia 343 territorial-unit boundaries for zonal statistics in Google Earth Engine.

Source: SDSN Bolivia (2025), "Límites Municipales Bolivia 2025" (see Ficha-Limites-municipales.pdf),
stored here as bolivia343.geojson. The source file is never modified.

Steps (numbers and reasoning are in QA_REPORT.md):
  1. Fill the tiny unassigned gaps (< 1 km²) between neighbouring units. Each gap goes to the
     neighbour sharing the longest border. Lakes and salt flats (Salar de Uyuni, Lake Poopó,
     Lake Uru Uru) are large gaps and are deliberately left unassigned.
  2. Move land-locked fragments (< 1 ha, mostly bordered by other units) to the neighbour sharing
     the longest border. Real islands (Lake Titicaca, Salar de Uyuni, ...) are kept.
  3. Densify long straight edges (a vertex at least every 0.01°, ~1.1 km). GEE may read edges as
     geodesic while GIS software draws them straight in lon/lat; on 100+ km edges the two differ by
     up to ~100 m. Short edges make both readings agree.
  4. Round to a 1e-6° grid (the source resolution), orient rings per RFC 7946, add attributes.
  5. Build an area-weighted crosswalk to ../bolivia339/bolivia339.geojson.
  6. Write GeoJSON, a zipped Shapefile and the crosswalk CSV, then re-read them and run all checks.

Usage (Python env with geopandas >= 0.14, shapely >= 2.0, pyogrio):
    python clean_bolivia343.py           # build all outputs, then run the checks
    python clean_bolivia343.py --check   # only re-run the checks on the outputs on disk
"""

import argparse
import math
import re
import tempfile
import unicodedata
import zipfile
from difflib import SequenceMatcher
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from pyproj import Geod
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry.polygon import orient

HERE = Path(__file__).resolve().parent
SRC = HERE / "bolivia343.geojson"
REF339 = HERE.parent / "bolivia339" / "bolivia339.geojson"
OUT_GEOJSON = HERE / "bolivia343_clean.geojson"
OUT_SHPZIP = HERE / "bolivia343_clean_shp.zip"
OUT_XWALK = HERE / "bolivia343_to_bolivia339_crosswalk.csv"
SHP_LAYER = "bolivia343_clean"

EA_CRS = "ESRI:102033"  # South America Albers Equal Area Conic; used only to measure areas
GRID_DECIMALS = 6  # output coordinate precision (1e-6 deg ~ 0.1 m), same as the source
DENSIFY_DEG = 0.01  # maximum edge length after densification (~1.1 km)
GAP_MAX_KM2 = 1.0  # unassigned interior gaps smaller than this are digitizing slivers
FRAG_MAX_KM2 = 0.01  # 1 ha
FRAG_MIN_SHARED = 0.5  # share of a fragment's perimeter that touches other units
EDGE_EPS_DEG = 1e-7  # tolerance (~1 cm) when measuring shared borders
XWALK_MIN_SHARE = 0.20  # non-main overlaps must cover >= 20% of one of the two units

DEPARTMENTS = {
    "01": "Chuquisaca", "02": "Cochabamba", "03": "Beni", "04": "La Paz", "05": "Oruro",
    "06": "Pando", "07": "Potosí", "08": "Santa Cruz", "09": "Tarija",
}

# What the artifact rules find in the 2025 source. The script stops if the source changes.
EXPECTED_WATER_GAPS = 3  # Salar de Uyuni, Lake Poopó, Lake Uru Uru
EXPECTED_SLIVER_GAPS = 2
EXPECTED_FRAGMENT_OWNERS = {"BO-07-04-02"}  # Ocurí

# Units created after the 339-municipality era, so bolivia339 has no code for them. Codes are
# the official INE codes of the Censo de Población y Vivienda 2024 (REDATAM, level
# "Municipio/TIOC"); see QA_REPORT.md for the source.
NEW_UNIT_CODES = {
    "BO-02-12-04": "031304",  # TIOC-Raqaypampa (from Mizque)
    "BO-07-04-05": "050405",  # San Pedro de Macha (from Colquechaca)
    "BO-07-02-04": "051204",  # TIOC-Jatun Ayllu Yura (from Tomave)
    "BO-03-09-01": "080901",  # TIOC-Territorio Indígena Multiétnico (from San Ignacio de Moxos, Santa Ana)
}
# Same municipality, different name in bolivia339 (capital town or spelling variant).
NAME_ALIASES_339 = {
    "BO-01-04-03": "Muyupampa",  # Villa Vaca Guzmán (capital: Muyupampa)
    "BO-02-03-01": "Independencia",  # Ayopaya (capital: Independencia)
    "BO-02-11-02": "Toko",  # Toco
    "BO-02-13-04": "Cuchumuela",  # Villa Gualberto Villarroel (capital: Cuchumuela)
    "BO-04-05-06": "Puerto Carabuco",  # Puerto Mayor de Carabuco
}
# Official INE list of the 343 municipios/TIOCs (CPV 2024): source of ine_mun_id.
INE_CODES = HERE / "ine_cpv2024_municipio_tioc_codes.csv"
INE_DEPT_CODE = {  # first 2 digits of the INE code (differs from the geo_id department order)
    "Chuquisaca": "01", "La Paz": "02", "Cochabamba": "03", "Oruro": "04", "Potosí": "05",
    "Tarija": "06", "Santa Cruz": "07", "Beni": "08", "Pando": "09",
}
# Units whose bolivia339 mun_id differs from the INE 2024 code of the same unit. ine_mun_id
# always follows INE 2024. See QA_REPORT.md.
EXPECTED_339_CODE_DIFFS = {
    # Codes swapped between same-named units of different departments in bolivia339
    # (the code's department prefix contradicts the polygon's department).
    "BO-03-01-01", "BO-08-10-04",  # San Javier (Beni) / San Javier (Santa Cruz)
    "BO-03-02-04", "BO-06-01-02",  # Santa Rosa (Beni) / Santa Rosa (Pando)
    "BO-08-07-02", "BO-09-05-01",  # El Puente (Santa Cruz) / El Puente (Tarija)
    # Different numbering inside the same province.
    "BO-04-19-02", "BO-04-19-03", "BO-04-19-04", "BO-04-19-06",  # Omasuyos, La Paz
    "BO-08-10-03", "BO-08-10-05", "BO-08-10-06",  # Ñuflo de Chávez, Santa Cruz
}

GEOD = Geod(ellps="WGS84")


# ----------------------------------------------------------------------------- geometry helpers
def polygons_of(geom):
    """All non-empty Polygon parts of any geometry (lines and points are dropped)."""
    if geom is None or geom.is_empty:
        return []
    if geom.geom_type == "Polygon":
        return [geom]
    if hasattr(geom, "geoms"):
        return [p for g in geom.geoms for p in polygons_of(g)]
    return []


def to_polygonal(geom_or_parts):
    parts = geom_or_parts if isinstance(geom_or_parts, list) else polygons_of(geom_or_parts)
    return parts[0] if len(parts) == 1 else MultiPolygon(parts)


def ea_area_km2(geoms):
    return gpd.GeoSeries(list(geoms), crs=4326).to_crs(EA_CRS).area.to_numpy() / 1e6


def interior_gaps(geoms):
    """Unassigned holes in the coverage (water bodies, slivers), with any islands removed."""
    union = shapely.union_all(np.asarray(geoms))
    gaps = []
    for poly in polygons_of(union):
        for ring in poly.interiors:
            gaps.append(to_polygonal(Polygon(ring).difference(union)))
    return gaps


def shared_length(a, b):
    """Length of a's boundary that lies on b (within ~1 cm), in degrees."""
    return a.boundary.intersection(b.buffer(EDGE_EPS_DEG)).length


def densify_coords(coords, max_len):
    """Insert points along segments longer than max_len.

    Each segment is interpolated from its lexicographically smaller endpoint, so a border shared
    by two units (traversed in opposite directions) gets bit-identical new points on both sides.
    """
    coords = np.asarray(coords, dtype=float)
    out = [coords[:1]]
    for a, b in zip(coords[:-1], coords[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d > max_len:
            n = math.ceil(d / max_len)
            forward = (a[0], a[1]) <= (b[0], b[1])
            lo, hi = (a, b) if forward else (b, a)
            pts = lo + (hi - lo) * (np.arange(1, n)[:, None] / n)
            out.append(pts if forward else pts[::-1])
        out.append(b[None, :])
    return np.vstack(out)


def densify(geom, max_len=DENSIFY_DEG):
    polys = [
        Polygon(densify_coords(p.exterior.coords, max_len),
                [densify_coords(r.coords, max_len) for r in p.interiors])
        for p in polygons_of(geom)
    ]
    return to_polygonal(polys)


def round_and_orient(geom):
    rounded = shapely.transform(geom, lambda c: np.round(c, GRID_DECIMALS))
    return to_polygonal([orient(p, sign=1.0) for p in polygons_of(rounded)])  # CCW exteriors


def finalize(geoms):
    """Steps shared by the cleaned file and the check baseline: densify, round, orient."""
    return [round_and_orient(densify(g)) for g in geoms]


# ----------------------------------------------------------------------------- text helpers
def ascii_name(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace('"', "").replace("'", "")
    return re.sub(r"\s+", " ", s).strip()


def norm_name(s):
    s = re.sub(r"\(.*?\)", " ", ascii_name(s).lower())
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def names_match(a, b):
    a, b = norm_name(a), norm_name(b)
    return a == b or a in b or b in a or SequenceMatcher(None, a, b).ratio() >= 0.8


def unit_type(name):
    if name.startswith("TIOC-"):
        return "tioc"
    if "Autonomía" in name:
        return "indigenous_autonomy"
    return "municipality"


# ----------------------------------------------------------------------------- cleaning steps
def load_source():
    gdf = gpd.read_file(SRC).sort_values("geo_id").reset_index(drop=True)
    assert gdf.crs.to_epsg() == 4326, gdf.crs
    assert len(gdf) == 343 and gdf.geo_id.is_unique, "expected 343 unique geo_id"
    assert gdf.is_valid.all() and not gdf.is_empty.any(), "source has invalid/empty geometries"
    return gdf[["geo_id", "name", "geometry"]]


def fill_sliver_gaps(geoms, ids, log):
    gaps = interior_gaps(geoms)
    areas = ea_area_km2(gaps)
    water = [(g, a) for g, a in zip(gaps, areas) if a >= GAP_MAX_KM2]
    slivers = [(g, a) for g, a in zip(gaps, areas) if a < GAP_MAX_KM2]
    assert len(water) == EXPECTED_WATER_GAPS, f"water gaps: {len(water)}"
    assert len(slivers) == EXPECTED_SLIVER_GAPS, f"sliver gaps: {len(slivers)}"
    tree = shapely.STRtree(geoms)
    for gap, area in slivers:
        cand = tree.query(gap.buffer(EDGE_EPS_DEG), predicate="intersects")
        lengths = {int(i): shared_length(gap, geoms[i]) for i in cand}
        best = max(lengths, key=lengths.get)
        geoms[best] = to_polygonal(shapely.union_all([geoms[best], gap]))
        pt = gap.representative_point()
        log.append({
            "change": "sliver gap filled", "area_m2": round(area * 1e6, 1),
            "lon": round(pt.x, 5), "lat": round(pt.y, 5),
            "assigned_to": ids[best],
            "neighbours": ", ".join(ids[i] for i in sorted(lengths)),
        })
    return geoms


def fragment_candidates(geoms):
    """(owner index, part) for small non-main parts mostly bordered by other units."""
    tree = shapely.STRtree(geoms)
    found = []
    for i, g in enumerate(geoms):
        parts = polygons_of(g)
        if len(parts) < 2:
            continue
        areas = ea_area_km2(parts)
        main = int(np.argmax(areas))
        for k, (part, area) in enumerate(zip(parts, areas)):
            if k == main or area >= FRAG_MAX_KM2:
                continue
            others = [j for j in tree.query(part.buffer(EDGE_EPS_DEG), predicate="intersects") if j != i]
            shared = {int(j): shared_length(part, geoms[j]) for j in others}
            frac = sum(shared.values()) / part.boundary.length
            if frac > FRAG_MIN_SHARED:
                found.append((i, part, area, shared))
    return found


def move_fragments(geoms, ids, log):
    found = fragment_candidates(geoms)
    owners = {ids[i] for i, *_ in found}
    assert owners == EXPECTED_FRAGMENT_OWNERS, f"fragment owners: {owners}"
    for i, part, area, shared in found:
        best = max(shared, key=shared.get)
        geoms[i] = to_polygonal([p for p in polygons_of(geoms[i]) if not p.equals(part)])
        geoms[best] = to_polygonal(shapely.union_all([geoms[best], part]))
        pt = part.representative_point()
        log.append({
            "change": "fragment moved", "area_m2": round(area * 1e6, 1),
            "lon": round(pt.x, 5), "lat": round(pt.y, 5),
            "assigned_to": ids[best], "neighbours": f"from {ids[i]}",
        })
    return geoms


def build_crosswalk(clean):
    ref = gpd.read_file(REF339)[["mun_id", "mun", "dep", "geometry"]]
    ref["geometry"] = [to_polygonal(g) for g in ref.make_valid()]
    a = clean[["geo_id", "name", "dept", "geometry"]].to_crs(EA_CRS)
    b = ref.to_crs(EA_CRS)
    a["area_343"] = a.area / 1e6
    b["area_339"] = b.area / 1e6
    ov = gpd.overlay(a, b, how="intersection", keep_geom_type=True)
    ov["overlap_km2"] = ov.area / 1e6
    ov = pd.DataFrame(ov.drop(columns="geometry"))
    ov = ov[ov.overlap_km2 > 0].copy()
    ov["raw_share_343"] = ov.overlap_km2 / ov.area_343
    ov["raw_share_339"] = ov.overlap_km2 / ov.area_339
    ov["dominant_343"] = ov.overlap_km2 == ov.groupby("geo_id").overlap_km2.transform("max")
    ov["dominant_339"] = ov.overlap_km2 == ov.groupby("mun_id").overlap_km2.transform("max")
    keep = (ov.dominant_343 | ov.dominant_339
            | (ov.raw_share_343 >= XWALK_MIN_SHARE) | (ov.raw_share_339 >= XWALK_MIN_SHARE))
    dropped, xw = ov[~keep].copy(), ov[keep].copy()
    xw["w_343"] = xw.overlap_km2 / xw.groupby("geo_id").overlap_km2.transform("sum")
    xw["w_339"] = xw.overlap_km2 / xw.groupby("mun_id").overlap_km2.transform("sum")
    xw = xw.rename(columns={"name": "name_343", "dept": "dept_343", "mun_id": "mun_id_339",
                            "mun": "mun_339", "dep": "dep_339"})
    cols = ["geo_id", "name_343", "dept_343", "mun_id_339", "mun_339", "dep_339", "overlap_km2",
            "raw_share_343", "raw_share_339", "w_343", "w_339", "dominant_343", "dominant_339"]
    xw = xw[cols].sort_values(["geo_id", "overlap_km2"], ascending=[True, False])
    for c in ["overlap_km2"]:
        xw[c] = xw[c].round(4)
    for c in ["raw_share_343", "raw_share_339", "w_343", "w_339"]:
        xw[c] = xw[c].round(6)
    return xw.reset_index(drop=True), dropped, ov, ref


def check_ine_codes(geo_ids, names, codes):
    """Every code must exist in the official INE 2024 list, once, under a matching name."""
    ine = pd.read_csv(INE_CODES, dtype=str).set_index("cod_ine_6").nombre_municipio_tioc
    assert len(ine) == 343 and ine.index.is_unique
    assert sorted(codes) == sorted(ine.index), "codes differ from the INE 2024 list"
    bad = [(g, n, c, ine[c]) for g, n, c in zip(geo_ids, names, codes) if not names_match(n, ine[c])]
    assert not bad, f"names disagree with INE 2024: {bad}"


def match_ine_codes(clean):
    """INE 2024 code for each unit: exact department + name match, then a unique fuzzy match."""
    ine = pd.read_csv(INE_CODES, dtype=str)
    ine["dep"] = ine.cod_ine_6.str[:2]
    ine["key"] = ine.nombre_municipio_tioc.map(lambda s: ascii_name(s).lower())
    codes, pending = {}, []
    for gid, name, dept in zip(clean.geo_id, clean.name, clean.dept):
        hit = ine[(ine.dep == INE_DEPT_CODE[dept]) & (ine.key == ascii_name(name).lower())]
        if len(hit) == 1:
            codes[gid] = hit.cod_ine_6.iat[0]
            ine = ine.drop(hit.index)
        else:
            pending.append((gid, name, dept))
    fuzzy = []
    for gid, name, dept in pending:
        same_dep = ine[ine.dep == INE_DEPT_CODE[dept]]
        hit = same_dep[same_dep.nombre_municipio_tioc.map(lambda s: names_match(name, s))]
        assert len(hit) == 1, f"no unique INE match for {gid} {name}: {hit.to_dict('records')}"
        codes[gid] = hit.cod_ine_6.iat[0]
        fuzzy.append((gid, name, hit.nombre_municipio_tioc.iat[0]))
        ine = ine.drop(hit.index)
    assert ine.empty and len(codes) == 343
    # geo_id provinces and INE provinces must correspond one-to-one.
    prov = pd.DataFrame({"g": [g[:8] for g in codes], "i": [c[:4] for c in codes.values()]})
    assert (prov.groupby("g").i.nunique() == 1).all() and (prov.groupby("i").g.nunique() == 1).all()
    return codes, fuzzy


def assign_codes(clean, xw):
    """ine_mun_id = official 6-digit INE 2024 code (dep+prov+mun).

    Cross-checked against bolivia339: each existing unit's main bolivia339 match must carry the
    same name, and its mun_id must equal the INE code except for EXPECTED_339_CODE_DIFFS.
    """
    codes, fuzzy = match_ine_codes(clean)
    dom = xw[xw.dominant_343].set_index("geo_id")
    mismatches, diffs = [], []
    for gid, name in zip(clean.geo_id, clean.name):
        row = dom.loc[gid]
        if gid in NEW_UNIT_CODES:
            assert not names_match(name, row.mun_339), f"{gid} unexpectedly matches {row.mun_339}"
            assert codes[gid] == NEW_UNIT_CODES[gid], (gid, codes[gid])
            continue
        if not names_match(name, row.mun_339) and NAME_ALIASES_339.get(gid) != row.mun_339:
            mismatches.append((gid, name, row.mun_339))
        code339 = f"{int(row.mun_id_339):06d}"
        if code339 != codes[gid]:
            diffs.append((gid, name, code339, codes[gid]))
    assert not mismatches, f"unexpected name mismatches: {mismatches}"
    assert {d[0] for d in diffs} == EXPECTED_339_CODE_DIFFS, diffs
    used = dom.drop(index=list(NEW_UNIT_CODES)).mun_id_339
    assert used.is_unique and len(used) == 339, "each bolivia339 unit must be matched exactly once"
    check_ine_codes(clean.geo_id, clean.name, [codes[g] for g in clean.geo_id])
    # Department from geo_id must agree with the bolivia339 department of the main match.
    for gid, dept in zip(clean.geo_id, clean.dept):
        assert norm_name(dept) == norm_name(dom.loc[gid].dep_339), (gid, dept, dom.loc[gid].dep_339)
    print("INE names matched by suffix-insensitive rule:", fuzzy)
    print("bolivia339 mun_id != INE 2024 code (geo_id, name, 339 code, INE code):")
    for d in diffs:
        print("  ", d)
    return codes


def build():
    src = load_source()
    ids = src.geo_id.tolist()
    geoms = list(src.geometry)
    log = []
    geoms = fill_sliver_gaps(geoms, ids, log)
    geoms = move_fragments(geoms, ids, log)
    geoms = finalize(geoms)

    clean = gpd.GeoDataFrame(
        {"geo_id": src.geo_id, "name": src.name,
         "name_ascii": src.name.map(ascii_name),
         "dept": src.geo_id.str[3:5].map(DEPARTMENTS),
         "unit_type": src.name.map(unit_type)},
        geometry=geoms, crs=4326)
    assert clean.dept.notna().all()
    assert clean.is_valid.all(), clean[~clean.is_valid].geo_id.tolist()

    xw, dropped, _, _ = build_crosswalk(clean)
    codes = assign_codes(clean, xw)
    clean["ine_mun_id"] = clean.geo_id.map(codes)
    clean["area_km2"] = ea_area_km2(clean.geometry).round(3)
    clean = clean[["geo_id", "name", "name_ascii", "dept", "unit_type", "ine_mun_id", "area_km2",
                   "geometry"]]

    # --- write outputs
    OUT_GEOJSON.unlink(missing_ok=True)
    clean.to_file(OUT_GEOJSON, driver="GeoJSON", engine="pyogrio",
                  layer_options={"RFC7946": "YES", "COORDINATE_PRECISION": str(GRID_DECIMALS)})
    with tempfile.TemporaryDirectory() as tmp:
        shp = Path(tmp) / f"{SHP_LAYER}.shp"
        clean.to_file(shp, driver="ESRI Shapefile", engine="pyogrio", encoding="UTF-8")
        with zipfile.ZipFile(OUT_SHPZIP, "w", zipfile.ZIP_DEFLATED) as zf:
            for ext in (".shp", ".shx", ".dbf", ".prj", ".cpg"):
                f = shp.with_suffix(ext)
                assert f.exists(), f"missing {f.name}"
                zf.write(f, f.name)
    xw.to_csv(OUT_XWALK, index=False, encoding="utf-8")

    print("Changes:")
    for row in log:
        print("  ", row)
    big_dropped = dropped[(dropped.raw_share_343 >= 0.005) | (dropped.raw_share_339 >= 0.005)]
    print(f"Crosswalk: {len(xw)} rows kept, {len(dropped)} boundary-noise rows dropped "
          f"({len(big_dropped)} of them >= 0.5% of a unit). Largest dropped:")
    print(big_dropped.sort_values("raw_share_343", ascending=False).head(10)[
        ["geo_id", "name", "mun_id", "mun", "overlap_km2", "raw_share_343", "raw_share_339"]]
        .round(4).to_string(index=False))
    split = xw[xw.groupby("mun_id_339").geo_id.transform("count") > 1]
    print("bolivia339 units split across several 343 units:")
    print(split[["mun_id_339", "mun_339", "geo_id", "name_343", "w_339"]].to_string(index=False))


# ----------------------------------------------------------------------------- checks
def ring_signed_area(coords):
    c = np.asarray(coords)
    return 0.5 * np.sum(c[:-1, 0] * c[1:, 1] - c[1:, 0] * c[:-1, 1])


def check_geometry(gdf, label):
    assert len(gdf) == 343 and gdf.geo_id.is_unique, f"{label}: ids"
    assert gdf.is_valid.all(), f"{label}: invalid {gdf[~gdf.is_valid].geo_id.tolist()}"
    assert not gdf.is_empty.any(), f"{label}: empty geometries"
    assert set(gdf.geom_type) <= {"Polygon", "MultiPolygon"}, f"{label}: {set(gdf.geom_type)}"


def check(verbose=True):
    def ok(msg):
        if verbose:
            print("  OK ", msg)

    print("Checks on files re-read from disk:")
    src = load_source()
    gj = gpd.read_file(OUT_GEOJSON, engine="pyogrio").sort_values("geo_id").reset_index(drop=True)
    shp = gpd.read_file(f"/vsizip/{OUT_SHPZIP}/{SHP_LAYER}.shp", engine="pyogrio")
    shp = shp.sort_values("geo_id").reset_index(drop=True)
    xw = pd.read_csv(OUT_XWALK, dtype={"mun_id_339": str})

    check_geometry(gj, "geojson")
    check_geometry(shp, "shapefile")
    ok("343 features, unique geo_id, all valid, non-empty, Polygon/MultiPolygon only (both files)")
    assert gj.crs.to_epsg() == 4326 and shp.crs.to_epsg() == 4326
    ok("both files in EPSG:4326")

    # Attributes
    expected_cols = ["geo_id", "name", "name_ascii", "dept", "unit_type", "ine_mun_id", "area_km2"]
    assert [c for c in gj.columns if c != "geometry"] == expected_cols, list(gj.columns)
    assert [c for c in shp.columns if c != "geometry"] == expected_cols, list(shp.columns)
    assert (gj.name == src.name).all() and (gj.geo_id == src.geo_id).all()
    for c in ["geo_id", "name", "name_ascii", "dept", "unit_type"]:
        assert (gj[c] == shp[c]).all(), f"attribute {c} differs between GeoJSON and Shapefile"
    assert gj.name_ascii.map(lambda s: s.isascii()).all()
    with zipfile.ZipFile(OUT_SHPZIP) as zf:
        cpg = zf.read(f"{SHP_LAYER}.cpg").decode().strip()
    assert cpg.upper() in {"UTF-8", "UTF8"}, cpg
    ok(f"attributes {expected_cols}; accented names identical in GeoJSON and Shapefile (.cpg={cpg})")
    assert (gj.ine_mun_id == shp.ine_mun_id).all()
    assert gj.ine_mun_id.str.fullmatch(r"\d{6}").all()
    check_ine_codes(gj.geo_id, gj.name, gj.ine_mun_id)
    ok("ine_mun_id: 343 unique 6-digit codes, all matching the official INE 2024 list and names")

    # Shapefile geometry equals GeoJSON geometry
    same = shapely.equals_exact(shapely.normalize(gj.geometry.values),
                                shapely.normalize(shp.geometry.values), tolerance=1e-9)
    assert same.all(), gj.geo_id[~same].tolist()
    ok("Shapefile geometries identical to GeoJSON geometries")

    # RFC 7946 ring orientation in the GeoJSON text
    import json
    with open(OUT_GEOJSON, encoding="utf-8") as f:
        raw = json.load(f)
    assert "crs" not in raw
    for feat in raw["features"]:
        geom = feat["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        for rings in polys:
            assert ring_signed_area(rings[0]) > 0, feat["properties"]["geo_id"]
            assert all(ring_signed_area(r) < 0 for r in rings[1:]), feat["properties"]["geo_id"]
    ok("GeoJSON follows RFC 7946 (counter-clockwise exteriors, no crs member)")

    # Overlaps
    g = gj.geometry.values
    tree = shapely.STRtree(g)
    i, j = tree.query(g, predicate="intersects")
    m = i < j
    inter = shapely.intersection(g[i[m]], g[j[m]])
    inter_area = ea_area_km2([to_polygonal(x) if polygons_of(x) else Polygon() for x in inter]) * 1e6
    assert np.nanmax(np.nan_to_num(inter_area)) <= 1.0, f"overlap {np.nanmax(inter_area)} m2"
    ok(f"no overlaps between neighbours ({m.sum()} touching pairs, max overlap "
       f"{np.nanmax(np.nan_to_num(inter_area)):.2e} m²)")

    # Gaps: only the three water bodies remain, with the same area as in the source
    gaps_new = ea_area_km2(interior_gaps(g))
    gaps_src = ea_area_km2(interior_gaps(finalize(src.geometry)))
    big_src = np.sort(gaps_src[gaps_src >= GAP_MAX_KM2])[::-1]
    assert len(gaps_new) == EXPECTED_WATER_GAPS, f"gaps left: {np.sort(gaps_new)}"
    assert np.allclose(np.sort(gaps_new)[::-1], big_src, rtol=1e-3)
    ok("only 3 unassigned gaps remain (water bodies): "
       + ", ".join(f"{x:,.1f} km²" for x in np.sort(gaps_new)[::-1]))

    # Untouched units are bit-identical to the source after the shared densify/round step
    base = finalize(src.geometry)
    changed = [gid for gid, a, b in zip(gj.geo_id, g, base) if not shapely.equals_exact(a, b, 0)]
    area_diff = dict(zip(gj.geo_id, (ea_area_km2(g) - ea_area_km2(base)) * 1e6))
    ok(f"only {len(changed)} units changed by the fixes: "
       + ", ".join(f"{c} ({area_diff[c]:+,.1f} m²)" for c in changed))
    assert 1 <= len(changed) <= 2 * EXPECTED_SLIVER_GAPS + 2 * len(EXPECTED_FRAGMENT_OWNERS)
    total_new, total_base = ea_area_km2(g).sum(), ea_area_km2(base).sum()
    ok(f"total land area {total_new:,.3f} km² (source {total_base:,.3f} km², "
       f"diff {(total_new - total_base) * 1e6:+,.1f} m²)")
    assert abs(total_new - total_base) < 0.05

    # No land-locked fragments left
    assert not fragment_candidates(list(g)), "land-locked fragments remain"
    n_parts = sum(len(polygons_of(x)) for x in g)
    ok(f"no land-locked fragments < 1 ha remain ({n_parts - 343} island/detached parts kept)")

    # Edge lengths
    max_deg, max_m = 0.0, 0.0
    for geom in g:
        for p in polygons_of(geom):
            for ring in [p.exterior, *p.interiors]:
                c = np.asarray(ring.coords)
                d = np.hypot(*(c[1:] - c[:-1]).T)
                k = int(np.argmax(d))
                max_deg = max(max_deg, d[k])
                max_m = max(max_m, GEOD.inv(c[k, 0], c[k, 1], c[k + 1, 0], c[k + 1, 1])[2])
    assert max_deg <= DENSIFY_DEG + 2e-6, max_deg
    n_vert = int(shapely.get_num_coordinates(g).sum())
    ok(f"longest edge {max_m:,.0f} m ({max_deg:.6f}°); {n_vert:,} vertices, "
       f"max {int(shapely.get_num_coordinates(g).max()):,} per feature")

    # Crosswalk
    assert set(xw.geo_id) == set(gj.geo_id)
    ref_ids = set(gpd.read_file(REF339, columns=["mun_id"], ignore_geometry=True).mun_id.astype(str))
    assert set(xw.mun_id_339) == ref_ids and len(ref_ids) == 339
    assert np.allclose(xw.groupby("geo_id").w_343.sum(), 1, atol=1e-5)
    assert np.allclose(xw.groupby("mun_id_339").w_339.sum(), 1, atol=1e-5)
    split = xw.groupby("mun_id_339").geo_id.nunique()
    split_parents = set(split[split > 1].index)
    assert split_parents == {"31301", "50401", "51202", "80501", "80401"}, split_parents
    ok(f"crosswalk: {len(xw)} rows, all 343 and 339 ids present, weights sum to 1 on both sides; "
       f"split parents {sorted(split_parents)}")
    print("All checks passed.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="only run the checks on existing outputs")
    args = ap.parse_args()
    if not args.check:
        build()
    check()
