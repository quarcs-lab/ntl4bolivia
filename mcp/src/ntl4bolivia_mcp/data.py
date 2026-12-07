"""Where the data comes from: the NTL4Bolivia website (its JSON API at api/v2/ and the dataset CSVs), downloaded on
first use, checked against the published SHA-256 checksums, cached on disk, and loaded into an in-memory DuckDB database.
The four annual datasets make the SQL database (read-only to SQL); each monthly dataset (2.1) is loaded into a second,
private database only when a monthly tool first asks for it (its panel is read from the cached panel.csv.gz).

Environment:
  NTL4B_BASE    the website's base URL (default https://quarcs-lab.github.io/ntl4bolivia/); a local preview works too
  NTL4B_CACHE   the cache folder (default ~/.cache/ntl4bolivia, or $XDG_CACHE_HOME/ntl4bolivia)
"""
from __future__ import annotations

import gzip
import hashlib
import json
import logging
import os
import re
import threading
import unicodedata
from pathlib import Path

import duckdb
import httpx

from . import DATA_VERSION, __version__

BASE = os.environ.get("NTL4B_BASE", "https://quarcs-lab.github.io/ntl4bolivia/").rstrip("/") + "/"
CACHE = Path(os.environ.get("NTL4B_CACHE") or Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "ntl4bolivia")
logging.getLogger("httpx").setLevel(logging.WARNING)   # stdout is the MCP channel; keep stderr quiet too
API = "api/v2/"
SHARED = {"census": "shared/bolivia343_census_benchmarks.csv", "assets": "shared/bolivia343_census_assets.csv",
          "atlas": "shared/bolivia343_sdsn_atlas_benchmarks.csv", "census_annual": "shared/bolivia343_population_annual_census.csv"}
Z = 1.96          # the panels' 95 % factor: lo, hi = value x exp(-/+ 1.96 link_sd)
KEYS = "types={'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR'}"     # text keys (an INE code keeps its leading zero)
ZONE = "types={'zone': 'VARCHAR'}"
ANOM = "types={'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR', 'window': 'VARCHAR', 'context_tag': 'VARCHAR', 'detail': 'VARCHAR'}"
TEXT = {"geo_id", "ine_mun_id", "period", "mun_name", "dept", "level", "zone", "name"}    # the monthly files' text columns
SHARES = ("obs_none_light_share", "fire_light_share", "obs_none_share", "fire_share")     # clouds and fires, by month


class DataVersionError(RuntimeError):
    """The website serves another version of NTL4Bolivia than this server reads."""


def url(path: str) -> str:
    return BASE + path.lstrip("/")


def fold(s: str) -> str:
    """Lower case without accents: 'Potosí' -> 'potosi'."""
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c)).lower().strip()


def ident(name: str) -> str:
    """A column name as a quoted SQL identifier."""
    return '"' + name.replace('"', '""') + '"'


class Store:
    """The downloaded files and the database. Thread-safe lazy loading; one instance per server."""

    def __init__(self, base: str = BASE, cache: Path = CACHE):
        self.base = base.rstrip("/") + "/"
        self.cache = Path(cache) / DATA_VERSION
        self._lock = threading.Lock()
        self._catalog_lock = threading.Lock()
        self._json: dict[str, object] = {}
        self._db: duckdb.DuckDBPyConnection | None = None
        self._catalog: dict[str, dict] | None = None
        self._build = ""          # SHA-256 of the website's data/catalog.json: which build the cached JSON and documents are from
        self._mlock = threading.Lock()
        self._mdb: duckdb.DuckDBPyConnection | None = None     # the monthly datasets, loaded one by one on first use
        self._mcols: dict[str, tuple[set[str], set[str]]] = {}  # monthly dataset -> (panel columns, aggregates columns)
        self.client = httpx.Client(timeout=120, follow_redirects=True, headers={"User-Agent": f"ntl4bolivia-mcp/{__version__}"})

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

    def current(self, path: str) -> Path:
        """A JSON file or document (no published checksum): from the cache if it was fetched from the website's current
        build (data/catalog.json changes with every build), else downloaded again; the cached copy when offline."""
        self.catalog()
        dest = self.cache / path
        stamp = dest.with_name(dest.name + ".build")
        if dest.exists() and stamp.exists() and stamp.read_text() == self._build:
            return dest
        try:
            p = self.fetch(path, refresh=True)
        except httpx.TransportError:
            if dest.exists():
                return dest
            raise
        stamp.write_text(self._build)
        return p

    def json(self, path: str):
        if path not in self._json:
            self._json[path] = json.loads(self.current(path).read_text(encoding="utf-8"))
        return self._json[path]

    def text(self, path: str) -> str:
        return self.current(path).read_text(encoding="utf-8")

    def check_version(self, served) -> None:
        if str(served) != DATA_VERSION:
            raise DataVersionError(
                f"The website {self.base} serves NTL4Bolivia {served}; this MCP server ({__version__}) reads {DATA_VERSION}. "
                f"Install the server that matches the website: see {self.base}ai/ (its wheel is under {self.base}mcp/).")

    def catalog(self) -> dict[str, dict]:
        """data/catalog.json, fetched once per process (the cached copy when offline): the version check, the
        checksums of the data files, and the build stamp of the cached JSON and documents."""
        with self._catalog_lock:
            if self._catalog is None:
                self._catalog = self._read_catalog()
        return self._catalog

    def _read_catalog(self) -> dict[str, dict]:
        path = "data/catalog.json"
        try:
            raw = self.fetch(path, refresh=True).read_bytes()
        except httpx.TransportError:
            if not (self.cache / path).exists():
                raise
            raw = (self.cache / path).read_bytes()
        c = json.loads(raw)
        self.check_version(c.get("version"))
        self._build = hashlib.sha256(raw).hexdigest()
        return {f["path"]: f for f in c["files"]}

    def data_file(self, rel: str) -> Path:
        """A file of the download catalogue (path relative to /data/), checked against its SHA-256."""
        e = self.catalog().get(rel)
        if e is None:
            raise FileNotFoundError(f"data/{rel} is not in the catalogue")
        return self.fetch(f"data/{rel}", e["sha256"])

    # ------------------------------------------------------------------------------------------ metadata
    def index(self) -> dict:
        ix = self.json(API + "index.json")
        self.check_version(ix.get("version"))
        return ix

    def datasets(self) -> list[dict]:
        self.index()
        return self.json(API + "datasets.json")["datasets"]

    def dataset_ids(self) -> list[str]:
        return [d["id"] for d in self.datasets()]

    def monthly(self) -> list[dict]:
        """The monthly datasets (2.1), one line each (datasets.json 'monthly')."""
        self.index()
        return self.json(API + "datasets.json").get("monthly", [])

    def monthly_ids(self) -> list[str]:
        return [d["id"] for d in self.monthly()]

    def is_monthly(self, i: str | None) -> bool:
        return bool(i) and i in self.monthly_ids()

    def dataset(self, i: str) -> dict:
        """An annual dataset (the tools for years). A monthly id is refused with the tools that read it."""
        ids = self.dataset_ids()
        if i not in ids:
            for m in self.monthly():
                if m["id"] == i:
                    raise ValueError(
                        f"'{i}' is a monthly dataset (NTL4Bolivia {m.get('version', DATA_VERSION)}); this tool reads the annual "
                        f"datasets only ({', '.join(ids)}). For its months use get_monthly_series(dataset='{i}', unit=..., "
                        f"statistic=...) or seasonality(dataset='{i}', unit=..., statistic=...); describe_dataset, list_statistics "
                        f"and the document tools read it too. Its annual counterpart is {m.get('annual_dataset')}.")
            v1 = self.json(API + "datasets.json").get("v1", {})
            if i in v1:
                m = v1[i]
                raise ValueError(f"'{i}' is a dataset id of NTL4Bolivia 1.0. In {DATA_VERSION} it is the statistic {m['stat']} "
                                 f"of the dataset {m['dataset']}: pass dataset='{m['dataset']}', statistic='{m['stat']}'.")
            mids = self.monthly_ids()
            raise ValueError(f"unknown dataset '{i}'; one of: {', '.join(ids)}"
                             + (f" (annual), or {', '.join(mids)} (monthly: get_monthly_series, seasonality)" if mids else ""))
        return self.json(f"{API}datasets/{i}.json")

    def monthly_dataset(self, i: str) -> dict:
        """A monthly dataset (the monthly tools). An annual id is refused with its monthly counterpart."""
        mids = self.monthly_ids()
        if i not in mids:
            if i in self.dataset_ids():
                twin = [m["id"] for m in self.monthly() if m.get("annual_dataset") == i]
                raise ValueError(f"'{i}' is an annual dataset; the monthly tools read {', '.join(mids)}"
                                 + (f" (its monthly counterpart is {twin[0]})" if twin else "")
                                 + ". For its years use get_series, growth, rank and the other annual tools.")
            raise ValueError(f"unknown monthly dataset '{i}'; one of: {', '.join(mids)} (list_datasets lists every dataset)")
        return self.json(f"{API}datasets/{i}.json")

    def any_dataset(self, i: str) -> dict:
        """An annual or a monthly dataset (describe_dataset, list_statistics, the documents)."""
        return self.monthly_dataset(i) if self.is_monthly(i) else self.dataset(i)

    def statistics(self) -> dict[str, dict]:
        return {s["id"]: s for s in self.json(API + "statistics.json")["statistics"]}

    def units(self) -> list[dict]:
        return self.json(API + "units.json")["units"]

    def evaluation(self) -> dict:
        return self.json(API + "evaluation.json")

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
        ds = [self.dataset(d["id"]) for d in self.datasets()]
        S = self.statistics()
        q = lambda p: "'" + str(p).replace("'", "''") + "'"  # noqa: E731

        con.execute("CREATE TABLE statistics (statistic VARCHAR, family VARCHAR, kind VARCHAR, unit VARCHAR, scale VARCHAR, "
                    "reharmonized VARCHAR, evaluated BOOLEAN, menu BOOLEAN, label VARCHAR, definition VARCHAR, view VARCHAR, "
                    "first_year INTEGER, last_year INTEGER)")
        con.executemany("INSERT INTO statistics VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        [(s["id"], s["family"], s["kind"], s["unit"], s["scale"], s["reharmonized"], s["evaluated"], s["menu"],
                          s["label"], s["definition"], s.get("view"), s["years"][0], s["years"][1]) for s in S.values()])
        con.execute("CREATE TABLE datasets (dataset VARCHAR, series VARCHAR, kind VARCHAR, title VARCHAR, era1_start INTEGER, "
                    "era1_end INTEGER, era2_start INTEGER, era2_end INTEGER, seam_start INTEGER, seam_end INTEGER, light_unit VARCHAR)")
        con.executemany("INSERT INTO datasets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        [(d["id"], d["series"], d["kind"], d["title"], d["eras"][0]["from"], d["eras"][0]["to"], d["eras"][1]["from"],
                          d["eras"][1]["to"], d["seam"][0], d["seam"][1], d["unit"]) for d in ds])
        con.execute("CREATE TABLE dataset_statistics (dataset VARCHAR, statistic VARCHAR, \"column\" VARCHAR, unit VARCHAR)")
        con.executemany("INSERT INTO dataset_statistics VALUES (?, ?, ?, ?)",
                        [(d["id"], s["id"], s["column"], S[s["id"]]["units"].get(d["series"])) for d in ds for s in d["statistics"]])

        con.execute("CREATE TABLE panels (dataset VARCHAR, geo_id VARCHAR, year INTEGER, era INTEGER, statistic VARCHAR, "
                    "value DOUBLE, lo DOUBLE, hi DOUBLE)")
        con.execute("CREATE TABLE aggregates (dataset VARCHAR, level VARCHAR, zone VARCHAR, name VARCHAR, year INTEGER, "
                    "statistic VARCHAR, value DOUBLE)")
        con.execute("CREATE TABLE decompositions (dataset VARCHAR, level VARCHAR, zone VARCHAR, name VARCHAR, year INTEGER, "
                    "statistic VARCHAR, part VARCHAR, value DOUBLE)")
        con.execute("CREATE TABLE flags (dataset VARCHAR, geo_id VARCHAR, year INTEGER, flag VARCHAR, value INTEGER)")
        con.execute("CREATE TABLE links (dataset VARCHAR, geo_id VARCHAR, family VARCHAR, link_ln DOUBLE, link_sd DOUBLE, "
                    "link_common_sd DOUBLE, identified INTEGER, fifth INTEGER)")
        con.execute("CREATE TABLE anomalies (dataset VARCHAR, statistic VARCHAR, geo_id VARCHAR, year INTEGER, era VARCHAR, "
                    "\"window\" VARCHAR, anomaly_type VARCHAR, score DOUBLE, effect DOUBLE, context_tag VARCHAR, corroboration INTEGER, "
                    "detail VARCHAR)")
        for d in ds:
            i, rh = d["id"], d["kind"] == "reharmonized"
            p = self.data_file(f"{i}/data/panel.csv")
            con.execute(f"CREATE TEMP TABLE raw AS SELECT * FROM read_csv({q(p)}, header=true, {KEYS})")
            cols = {r[0] for r in con.execute("DESCRIBE raw").fetchall()}
            parts = []
            for s in d["statistics"]:
                st, col = S[s["id"]], s["column"]
                v = f"{ident(col)}::DOUBLE"
                if rh and st["reharmonized"] == "scaled":
                    if f"{col}_lo" in cols:     # the headlines: the panel's own bounds
                        lo, hi = f"{ident(col + '_lo')}::DOUBLE", f"{ident(col + '_hi')}::DOUBLE"
                    else:                       # any other scaled statistic: the same rule
                        sd = ident(f"link_sd_{st['family']}")
                        lo = f"CASE WHEN era = 1 THEN {v} * exp(-{Z} * {sd}) ELSE {v} END"
                        hi = f"CASE WHEN era = 1 THEN {v} * exp({Z} * {sd}) ELSE {v} END"
                else:
                    lo = hi = "NULL::DOUBLE"
                parts.append(f"SELECT '{i}', geo_id, year::INTEGER, era::INTEGER, '{s['id']}', {v}, {lo}, {hi} FROM raw")
            con.execute("INSERT INTO panels " + " UNION ALL ".join(parts))
            flags = sorted(c for c in cols if c.startswith("flag_"))
            if flags:
                con.execute("INSERT INTO flags " + " UNION ALL ".join(
                    f"SELECT '{i}', geo_id, year::INTEGER, '{f}', {ident(f)}::INTEGER FROM raw" for f in flags))
            if rh:
                con.execute("INSERT INTO links " + " UNION ALL ".join(
                    f"SELECT '{i}', geo_id, '{f}', link_ln_{f}, link_sd_{f}, link_common_sd_{f}, link_identified_{f}::INTEGER, "
                    f"fifth::INTEGER FROM raw WHERE year = (SELECT min(year) FROM raw)" for f in ("mean", "pw")))
            con.execute("DROP TABLE raw")
            a = self.data_file(f"{i}/data/aggregates.csv")
            con.execute(f"CREATE TEMP TABLE raw AS SELECT * FROM read_csv({q(a)}, header=true, {ZONE})")
            con.execute("INSERT INTO aggregates " + " UNION ALL ".join(
                f"SELECT '{i}', level, zone, name, year::INTEGER, '{s['id']}', {ident(s['column'])}::DOUBLE FROM raw"
                for s in d["statistics"]))
            parts = [(c, m.group(1), m.group(2)) for c in (r[0] for r in con.execute("DESCRIBE raw").fetchall())
                     if (m := re.fullmatch(r"(.+)_(within|between)(?:_rh)?", c))]
            if parts:      # release 2.2: the Theil T and MLD of the lit of each view, within and between units
                con.execute("INSERT INTO decompositions " + " UNION ALL ".join(
                    f"SELECT '{i}', level, zone, name, year::INTEGER, '{st}', '{part}', {ident(c)}::DOUBLE FROM raw"
                    for c, st, part in parts))
            con.execute("DROP TABLE raw")
            an = self.data_file(f"{i}/validation/anomalies.csv")
            con.execute(f"INSERT INTO anomalies SELECT '{i}', statistic, geo_id, year::INTEGER, era, \"window\", anomaly_type, score, "
                        f"effect, context_tag, corroboration::INTEGER, detail FROM read_csv({q(an)}, header=true, {ANOM})")
        U = self.units()
        con.execute("CREATE TABLE units (geo_id VARCHAR, ine_mun_id VARCHAR, name VARCHAR, name_ascii VARCHAR, dept VARCHAR, dept_code INTEGER, "
                    "unit_type VARCHAR, area_km2 DOUBLE, province VARCHAR, fifth INTEGER)")
        con.executemany("INSERT INTO units VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        [(u["geo_id"], u["ine_mun_id"], u["name"], u["name_ascii"], u["dept"], u["dept_code"], u["unit_type"],
                          u["area_km2"], u["province"], u["fifth"]) for u in U])
        c, a, t, pa = (self.data_file(SHARED[k]) for k in ("census", "assets", "atlas", "census_annual"))
        con.execute(f"CREATE TABLE census AS SELECT geo_id, census_year::INTEGER AS year, pop_census, elec_rate, elec_grid_rate "
                    f"FROM read_csv({q(c)}, header=true, {KEYS})")
        con.execute(f"CREATE TABLE census_assets AS SELECT geo_id, census_year::INTEGER AS year, asset_index, electricity, internet, fridge, tv, computer "
                    f"FROM read_csv({q(a)}, header=true, {KEYS})")
        con.execute(f"CREATE TABLE census_annual AS SELECT geo_id, year::INTEGER AS year, pop_census::DOUBLE AS pop_census "
                    f"FROM read_csv({q(pa)}, header=true, {KEYS})")
        con.execute(f"CREATE TABLE atlas AS SELECT geo_id, indicator, title, atlas_year::INTEGER AS year, value::DOUBLE AS value, sdg, expected_sign "
                    f"FROM read_csv({q(t)}, header=true, types={{'geo_id': 'VARCHAR', 'ine_mun_id': 'VARCHAR', 'ref_period': 'VARCHAR'}})")
        n = con.execute("SELECT count(*) FROM panels").fetchone()[0]
        want = sum(len(d["statistics"]) for d in ds) * 343 * 33
        if n != want:
            raise RuntimeError(f"panels: {n} rows, expected {want}")
        # from here on the database is read-only to SQL: no files, no network, no settings changes
        con.execute("SET enable_external_access = false")
        con.execute("SET lock_configuration = true")
        return con

    def query(self, sql: str, params: list | None = None) -> list[dict]:
        cur = self.db.cursor()
        cur.execute(sql, params or [])
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]

    # ------------------------------------------------------------------------------------------ the monthly database
    @staticmethod
    def monthly_table(i: str) -> tuple[str, str]:
        """The (panel, aggregates) table names of a monthly dataset in the monthly database."""
        t = i.replace("-", "_")
        return t, t + "__aggregates"

    def monthly_columns(self, i: str) -> tuple[set[str], set[str]]:
        """Load the monthly dataset i on first use (download, checksum, DuckDB) and return its (panel, aggregates) columns."""
        d = self.monthly_dataset(i)
        with self._mlock:
            if i not in self._mcols:
                if self._mdb is None:
                    self._mdb = duckdb.connect(":memory:")
                    self._mdb.execute("SET threads TO 2")
                self._mcols[i] = self._load_monthly(self._mdb, d)
        return self._mcols[i]

    def _load_monthly(self, con: duckdb.DuckDBPyConnection, d: dict) -> tuple[set[str], set[str]]:
        """The monthly panel (data/panel.csv.gz, read by DuckDB as it is cached) and its aggregates, each file checked
        against data/catalog.json. Kept: the keys, every statistic, the headline bounds, the links' sd, the flags and
        the cloud and fire shares."""
        i = d["id"]
        q = lambda p: "'" + str(p).replace("'", "''") + "'"  # noqa: E731
        tp, ta = self.monthly_table(i)
        stats = [s["column"] for s in d["statistics"]]
        out = []
        for rel, table, keys in ((f"{i}/data/panel.csv.gz", tp, ["geo_id", "year", "month", "period", "era"]),
                                 (f"{i}/data/aggregates.csv", ta, ["level", "zone", "name", "year", "month", "period", "era"])):
            p = self.data_file(rel)
            with (gzip.open(p, "rt", encoding="utf-8") if rel.endswith(".gz") else open(p, encoding="utf-8")) as f:
                head = f.readline().strip().split(",")
            want = set(keys) | set(stats) | {f"{c}_{e}" for c in stats for e in ("lo", "hi")} | set(SHARES) \
                | {"link_sd_mean", "link_sd_pw"} | {c for c in head if c.startswith("flag_")} \
                | {c for c in head if re.fullmatch(r".+_(within|between)(_rh)?", c)}     # 2.2: the Theil parts of the zones
            keep = [c for c in head if c in want]
            missing = [c for c in keys + stats if c not in head]
            if missing:
                raise RuntimeError(f"data/{rel}: no column(s) {', '.join(missing)}")
            types = "{" + ", ".join(f"{q(c)}: '{'VARCHAR' if c in TEXT else 'DOUBLE'}'" for c in head) + "}"
            sel = ", ".join(f"{ident(c)}::INTEGER AS {ident(c)}" if c in ("year", "month", "era") or c.startswith("flag_")
                            else ident(c) for c in keep)
            con.execute(f"CREATE TABLE {table} AS SELECT {sel} FROM read_csv({q(p)}, header=true, types={types})")
            out.append(set(keep))
        n, k = con.execute(f"SELECT count(*), count(DISTINCT period) FROM {tp}").fetchone()
        na = con.execute(f"SELECT count(*) FROM {ta}").fetchone()[0]
        if n != d["rows"] or k != d["n_periods"] or na != 10 * d["n_periods"]:
            raise RuntimeError(f"{i}: {n} rows and {k} months in the panel, {na} rows in the aggregates; expected "
                               f"{d['rows']}, {d['n_periods']} and {10 * d['n_periods']}")
        return out[0], out[1]

    def mquery(self, sql: str, params: list | None = None) -> list[dict]:
        """A query on the monthly database (the server's own fixed queries; no SQL from the client reaches it)."""
        if self._mdb is None:
            raise RuntimeError("no monthly dataset is loaded")
        cur = self._mdb.cursor()
        cur.execute(sql, params or [])
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


TABLES = {
    "panels": "Long: one row per dataset, unit, year and statistic (the four annual datasets x 343 units x 33 years x each dataset's "
              "statistics): dataset, geo_id, year, era, statistic, value, lo and hi (reharmonized datasets, statistics that scale "
              "with light: the 95 % interval, value x exp(-/+1.96 link_sd of the statistic's family) in era 1, the value in era 2; "
              "NULL elsewhere). Always filter on dataset AND statistic.",
    "aggregates": "Long: the 9 departments (level 'dept', zone = INE code '1'-'9') and Bolivia (level 'nation', zone 'BO') x 33 "
                  "years x each dataset's statistics: dataset, level, zone, name, year, statistic, value. Each value is the statistic "
                  "over all the zone's member pixels.",
    "decompositions": "Release 2.2: the Theil T and the MLD of the lit of each view (statistic ntl_theil, ntl_pw_theil, ntl_lpp_theil, "
                      "ntl_mld_lit, ntl_pw_mld_lit, ntl_lpp_mld_lit) of the 9 departments and Bolivia, split into the part within "
                      "the units and the part between them: dataset, level, zone, name, year, statistic, part ('within' or "
                      "'between'), value. within + between = the zone's value in aggregates.",
    "statistics": "Every statistic: statistic, family (mean = land pixels, pw = people), kind (level, spread, extent, size, "
                  "inequality), unit, scale, reharmonized ('scaled', 'unchanged', 'recomputed', 'original only'), evaluated, menu, "
                  "label, definition, view (the inequality statistics' view: ntl, ntl_pw, ntl_lpp, nldi, spatial, lpp, settle), "
                  "first_year, last_year.",
    "dataset_statistics": "Which statistics each dataset carries: dataset, statistic, column (in its data/panel.csv), unit.",
    "datasets": "The four annual datasets: dataset, series, kind, title, era1_start, era1_end, era2_start, era2_end, seam_start, seam_end, light_unit.",
    "links": "Reharmonized datasets: each unit's two links (family mean, pw): link_ln, link_sd, link_common_sd, identified, fifth.",
    "flags": "Long: the panels' flags by dataset, unit and year: flag_mask_change, flag_light_pc10 (original datasets), "
             "flag_rh_dark_mean, flag_rh_dark_pw (reharmonized: 1 = the era-1 source is 0, so the value is 0 x link).",
    "anomalies": "The anomaly flags of the two evaluated statistics (validation/anomalies.csv): dataset, statistic, geo_id, year, era, "
                 "window, anomaly_type, score, effect, context_tag, corroboration, detail.",
    "units": "The 343 units: geo_id, ine_mun_id, name, name_ascii, dept, dept_code, unit_type, area_km2, province, fifth (1 = darkest).",
    "census": "Census benchmarks by unit and census year (1992, 2001, 2012, 2024): pop_census, elec_rate, elec_grid_rate.",
    "census_assets": "Census household assets by unit and census year: asset_index, electricity, internet, fridge, tv, computer.",
    "census_annual": "Census population by unit and year, interpolated between censuses: geo_id, year, pop_census.",
    "atlas": "SDSN Bolivia atlas indicators, long: geo_id, indicator, title, year, value, sdg, expected_sign (index_sdg is the IDS).",
}
