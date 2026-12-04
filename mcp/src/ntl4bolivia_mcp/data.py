"""Where the data comes from: the NTL4Bolivia website (its JSON API and the dataset CSVs), downloaded on first use,
checked against the published SHA-256 checksums, cached on disk, and loaded into an in-memory DuckDB database.

Environment:
  NTL4B_BASE    the website's base URL (default https://quarcs-lab.github.io/ntl4bolivia/); a local preview works too
  NTL4B_CACHE   the cache folder (default ~/.cache/ntl4bolivia, or $XDG_CACHE_HOME/ntl4bolivia)
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import threading
import unicodedata
from pathlib import Path

import duckdb
import httpx

from . import DATA_VERSION

BASE = os.environ.get("NTL4B_BASE", "https://quarcs-lab.github.io/ntl4bolivia/").rstrip("/") + "/"
CACHE = Path(os.environ.get("NTL4B_CACHE") or Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "ntl4bolivia")
logging.getLogger("httpx").setLevel(logging.WARNING)   # stdout is the MCP channel; keep stderr quiet too
SERIES = ("viirs-like", "dmsp-like")
SHARED = {"census": "shared/bolivia343_census_benchmarks.csv", "assets": "shared/bolivia343_census_assets.csv",
          "atlas": "shared/bolivia343_sdsn_atlas_benchmarks.csv",
          "aux_viirs-like": "shared/viirs-like_auxiliaries.csv", "aux_dmsp-like": "shared/dmsp-like_auxiliaries.csv"}


def url(path: str) -> str:
    return BASE + path.lstrip("/")


def fold(s: str) -> str:
    """Lower case without accents: 'Potosí' -> 'potosi'."""
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()


class Store:
    """The downloaded files and the database. Thread-safe lazy loading; one instance per server."""

    def __init__(self, base: str = BASE, cache: Path = CACHE):
        self.base = base.rstrip("/") + "/"
        self.cache = Path(cache) / DATA_VERSION
        self._lock = threading.Lock()
        self._json: dict[str, object] = {}
        self._db: duckdb.DuckDBPyConnection | None = None
        self._catalog: dict[str, dict] | None = None
        self.client = httpx.Client(timeout=120, follow_redirects=True, headers={"User-Agent": "ntl4bolivia-mcp/1.0"})

    # ------------------------------------------------------------------------------------------ files
    def fetch(self, path: str, sha256: str | None = None, refresh: bool = False) -> Path:
        """The file at `path` under the site's base, from the cache or downloaded (and checked when a checksum is given)."""
        dest = self.cache / path
        if dest.exists() and not refresh:
            if sha256 is None or self._sha(dest) == sha256:
                return dest
        r = self.client.get(self.base + path)
        if r.status_code != 200:
            raise FileNotFoundError(f"{self.base + path}: HTTP {r.status_code}")
        if sha256 is not None and hashlib.sha256(r.content).hexdigest() != sha256:
            raise ValueError(f"{path}: the download does not match the published SHA-256")
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".part")
        tmp.write_bytes(r.content)
        tmp.replace(dest)
        return dest

    @staticmethod
    def _sha(p: Path) -> str:
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        return h.hexdigest()

    def json(self, path: str):
        if path not in self._json:
            self._json[path] = json.loads(self.fetch(path).read_text(encoding="utf-8"))
        return self._json[path]

    def text(self, path: str) -> str:
        return self.fetch(path).read_text(encoding="utf-8")

    def catalog(self) -> dict[str, dict]:
        if self._catalog is None:
            c = json.loads(self.fetch("data/catalog.json", refresh=True).read_text(encoding="utf-8"))
            if c.get("version") != DATA_VERSION:
                raise RuntimeError(f"the website serves NTL4Bolivia {c.get('version')}; this server reads {DATA_VERSION}. "
                                   "Install the server version that matches the website.")
            self._catalog = {f["path"]: f for f in c["files"]}
        return self._catalog

    def data_file(self, rel: str) -> Path:
        """A file of the download catalogue (path relative to /data/), checked against its SHA-256."""
        e = self.catalog().get(rel)
        if e is None:
            raise FileNotFoundError(f"data/{rel} is not in the catalogue")
        return self.fetch(f"data/{rel}", e["sha256"])

    # ------------------------------------------------------------------------------------------ metadata
    def datasets(self) -> list[dict]:
        return self.json("api/v1/datasets.json")["datasets"]

    def dataset(self, i: str) -> dict:
        ids = [d["id"] for d in self.datasets()]
        if i not in ids:
            raise ValueError(f"unknown dataset '{i}'; one of: {', '.join(ids)}")
        return self.json(f"api/v1/datasets/{i}.json")

    def units(self) -> list[dict]:
        return self.json("api/v1/units.json")["units"]

    # ------------------------------------------------------------------------------------------ database
    @property
    def db(self) -> duckdb.DuckDBPyConnection:
        with self._lock:
            if self._db is None:
                self._db = self._load()
            return self._db

    def _load(self) -> duckdb.DuckDBPyConnection:
        con = duckdb.connect(":memory:")
        con.execute("SET threads TO 2")
        ds = self.datasets()
        q = lambda p: str(p).replace("'", "''")  # noqa: E731
        parts = []
        for d in ds:
            p = self.data_file(f"{d['id']}/data/panel.csv")
            m = d["measure"]
            rh = d["kind"] == "reharmonized"
            lohi = f"{m}_lo AS lo, {m}_hi AS hi, flag_rh_dark AS dark" if rh else "NULL::DOUBLE AS lo, NULL::DOUBLE AS hi, NULL::INTEGER AS dark"
            part = "partial_year" if d["series"] == "viirs-like" else "0"
            parts.append(f"SELECT '{d['id']}' AS dataset, '{d['series']}' AS series, '{d['kind']}' AS kind, '{d['weight']}' AS weight, "
                         f"geo_id, year::INTEGER AS year, era::INTEGER AS era, {part}::INTEGER AS partial_year, {m}::DOUBLE AS value, {lohi} "
                         f"FROM read_csv('{q(p)}', header=true, all_varchar=false, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR'}})")
        con.execute("CREATE TABLE panels AS " + " UNION ALL ".join(parts))
        links = []
        for d in ds:
            if d["kind"] == "reharmonized":
                p = self.data_file(f"{d['id']}/data/panel.csv")
                links.append(f"SELECT DISTINCT '{d['id']}' AS dataset, geo_id, link_ln, link_sd, link_common_sd, link_identified::INTEGER AS identified, fifth::INTEGER AS fifth "
                             f"FROM read_csv('{q(p)}', header=true, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR'}})")
        con.execute("CREATE TABLE links AS " + " UNION ALL ".join(links))
        w = []
        for s in SERIES:
            pm = self.data_file(f"{s}-original-mean/data/panel.csv")
            pp = self.data_file(f"{s}-original-pw/data/panel.csv")
            w.append(f"SELECT '{s}' AS series, a.geo_id, a.year::INTEGER AS year, a.n_px::DOUBLE AS n_px, b.pop_wp_2024::DOUBLE AS pop_wp_2024 "
                     f"FROM read_csv('{q(pm)}', header=true, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR'}}) a "
                     f"JOIN read_csv('{q(pp)}', header=true, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR'}}) b USING (geo_id, year)")
        con.execute("CREATE TABLE weights AS " + " UNION ALL ".join(w))
        U = self.units()
        con.execute("CREATE TABLE units (geo_id VARCHAR, ine_mun_id VARCHAR, name VARCHAR, name_ascii VARCHAR, dept VARCHAR, dept_code INTEGER, "
                    "unit_type VARCHAR, area_km2 DOUBLE, province VARCHAR, fifth INTEGER)")
        con.executemany("INSERT INTO units VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        [(u["geo_id"], u["ine_mun_id"], u["name"], u["name_ascii"], u["dept"], u["dept_code"], u["unit_type"],
                          u["area_km2"], u["province"], u["fifth"]) for u in U])
        aux = []
        for s in SERIES:
            p = self.data_file(SHARED[f"aux_{s}"])
            aux.append(f"SELECT '{s}' AS series, geo_id, year::INTEGER AS year, ntl_sum, ntl_pc_census, share_lit, ntl_mean_lit, pop_census, flag_light_pc10 "
                       f"FROM read_csv('{q(p)}', header=true, types={{'geo_id': 'VARCHAR'}})")
        con.execute("CREATE TABLE auxiliaries AS " + " UNION ALL ".join(aux))
        c, a, t = (self.data_file(SHARED[k]) for k in ("census", "assets", "atlas"))
        con.execute(f"CREATE TABLE census AS SELECT geo_id, census_year::INTEGER AS year, pop_census, elec_rate, elec_grid_rate "
                    f"FROM read_csv('{q(c)}', header=true, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR'}})")
        con.execute(f"CREATE TABLE census_assets AS SELECT geo_id, census_year::INTEGER AS year, asset_index, electricity, internet, fridge, tv, computer "
                    f"FROM read_csv('{q(a)}', header=true, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR'}})")
        con.execute(f"CREATE TABLE atlas AS SELECT geo_id, indicator, title, atlas_year::INTEGER AS year, value::DOUBLE AS value, sdg, expected_sign "
                    f"FROM read_csv('{q(t)}', header=true, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR', 'ref_period': 'VARCHAR'}})")
        n = con.execute("SELECT count(*) FROM panels").fetchone()[0]
        if n != len(ds) * 343 * 33:
            raise RuntimeError(f"panels: {n} rows, expected {len(ds) * 343 * 33}")
        # from here on the database is read-only to SQL: no files, no network, no settings changes
        con.execute("SET enable_external_access = false")
        con.execute("SET lock_configuration = true")
        return con

    def query(self, sql: str, params: list | None = None) -> list[dict]:
        cur = self.db.cursor()
        cur.execute(sql, params or [])
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


TABLES = {
    "panels": "One row per dataset, unit and year (8 x 343 x 33): dataset, series, kind, weight, geo_id, year, era, partial_year, "
              "value (the dataset's measure), lo and hi (95 % interval, reharmonized datasets, era 1), dark (1 = dark era-1 source).",
    "links": "Reharmonized datasets: the unit's link (link_ln, link_sd, link_common_sd), whether it was identified, and its fifth.",
    "weights": "Aggregation weights by series, unit and year: n_px (land pixels, plain mean) and pop_wp_2024 (WorldPop 2024, PW mean).",
    "units": "The 343 units: geo_id, ine_mun_id, name, name_ascii, dept, dept_code, unit_type, area_km2, province, fifth (1 = darkest).",
    "auxiliaries": "Series-wide auxiliaries by series, unit and year: ntl_sum (total light), ntl_pc_census, share_lit, ntl_mean_lit, "
                   "pop_census (annual, interpolated between censuses), flag_light_pc10.",
    "census": "Census benchmarks by unit and census year (1992, 2001, 2012, 2024): pop_census, elec_rate, elec_grid_rate.",
    "census_assets": "Census household assets by unit and census year: asset_index, electricity, internet, fridge, tv, computer.",
    "atlas": "SDSN Bolivia atlas indicators, long: geo_id, indicator, title, year, value, sdg, expected_sign (index_sdg is the IDS).",
}
