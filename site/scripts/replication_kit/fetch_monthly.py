"""Fetch the large files into the replication kit (run by replicate.sh before anything else): the monthly datasets'
and, since 2.2, the yearly WorldPop rasters.

The kit carries the checksums of every file but not these files, which would not fit its zips:

  rasters/viirs-like-monthly/*.tif                 the 393 monthly source rasters (about 280 MB), from the repository
                                                   at the release tag (they are not on the website)
  datasets/_shared/ee_exports/viirs-like-monthly/  the cached Earth Engine reductions of every month, their statistics
                                                   and flags (1,179 files), from the website's ee_exports_monthly.zip
  datasets/viirs-like-monthly-*/data/panel.csv     the published monthly panels (CSV and Stata), from the website's
  datasets/viirs-like-monthly-*/data/panel.dta     compressed downloads (panel.csv.gz, panel.dta.zip)
  datasets/_shared/rasters/pop{2015..2023}_*.tif   WorldPop of each year on the light grids (18 files, about 120 MB),
                                                   read by the yearly-people statistics (_tv), from the repository at
                                                   the release tag (they are not on the website)

Every file is checked against the SHA256SUMS the kit carries (rasters/viirs-like-monthly/SHA256SUMS,
datasets/_shared/SHA256SUMS, datasets/<id>/SHA256SUMS) before it is kept; a file already present and matching is not
fetched again. Standard library only.

    python3 fetch_monthly.py                  (NTL4B_SITE and NTL4B_REPO_RAW override the two sources)
"""
from __future__ import annotations

import gzip
import hashlib
import io
import os
import re
import sys
import time
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = "v2.2"
SITE = os.environ.get("NTL4B_SITE", "https://quarcs-lab.github.io/ntl4bolivia/").rstrip("/") + "/"
RAW = os.environ.get("NTL4B_REPO_RAW", f"https://raw.githubusercontent.com/quarcs-lab/ntl4bolivia/{TAG}/").rstrip("/") + "/"
MONTHLY = ["viirs-like-monthly-original", "viirs-like-monthly-reharmonized"]
EE = "ee_exports/viirs-like-monthly/"
POP = re.compile(r"rasters/pop20(1[5-9]|2[0-3])_(15|30)s\.tif")


def sums(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text().splitlines():
        if line.strip():
            d, name = line.split(None, 1)
            out[name.strip()] = d
    return out


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def ok(path: Path, digest: str) -> bool:
    return path.is_file() and sha(path.read_bytes()) == digest


def get(url: str) -> bytes:
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ntl4bolivia-replication-kit"})
            with urllib.request.urlopen(req, timeout=300) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 (network errors of every kind: retried, then reported)
            if attempt == 3:
                sys.exit(f"fetch_monthly: could not fetch {url}: {e}")
            time.sleep(5 * (attempt + 1))


def keep(path: Path, data: bytes, digest: str, what: str) -> None:
    if sha(data) != digest:
        sys.exit(f"fetch_monthly: {what} does not match its SHA-256 in the kit")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def rasters() -> int:
    folder = HERE / "rasters" / "viirs-like-monthly"
    S = {k: v for k, v in sums(folder / "SHA256SUMS").items() if k.endswith(".tif")}
    todo = [k for k, d in S.items() if not ok(folder / k, d)]

    def one(k):
        keep(folder / k, get(f"{RAW}rasters/viirs-like-monthly/{k}"), S[k], f"rasters/viirs-like-monthly/{k}")

    with ThreadPoolExecutor(8) as ex:
        list(ex.map(one, todo))
    return len(todo)


def ee_exports() -> int:
    shared = HERE / "datasets" / "_shared"
    S = {k: v for k, v in sums(shared / "SHA256SUMS").items() if k.startswith(EE)}
    todo = [k for k, d in S.items() if not ok(shared / k, d)]
    if todo:
        with zipfile.ZipFile(io.BytesIO(get(f"{SITE}data/shared/ee_exports_monthly.zip"))) as z:
            names = set(z.namelist())
            for k in todo:
                if k not in names:
                    sys.exit(f"fetch_monthly: {k} is not in ee_exports_monthly.zip")
                keep(shared / k, z.read(k), S[k], f"datasets/_shared/{k}")
    return len(todo)


def yearly_pop() -> int:
    shared = HERE / "datasets" / "_shared"
    S = {k: v for k, v in sums(shared / "SHA256SUMS").items() if POP.fullmatch(k)}
    if len(S) != 18:
        sys.exit(f"fetch_monthly: the kit's datasets/_shared/SHA256SUMS lists {len(S)} yearly WorldPop rasters, not 18")
    todo = [k for k, d in S.items() if not ok(shared / k, d)]

    def one(k):
        keep(shared / k, get(f"{RAW}datasets/_shared/{k}"), S[k], f"datasets/_shared/{k}")

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, todo))
    return len(todo)


def panels() -> int:
    n = 0
    for i in MONTHLY:
        folder = HERE / "datasets" / i
        S = sums(folder / "SHA256SUMS")
        for rel, served in (("data/panel.csv", "data/panel.csv.gz"), ("data/panel.dta", "data/panel.dta.zip")):
            if ok(folder / rel, S[rel]):
                continue
            raw = get(f"{SITE}data/{i}/{served}")
            data = gzip.decompress(raw) if served.endswith(".gz") else zipfile.ZipFile(io.BytesIO(raw)).read("panel.dta")
            keep(folder / rel, data, S[rel], f"datasets/{i}/{rel}")
            n += 1
    return n


if __name__ == "__main__":
    t0 = time.time()
    a, b, c, e = rasters(), ee_exports(), panels(), yearly_pop()
    print(f"== the large inputs: {a} monthly rasters, {b} Earth Engine files, {c} monthly panels and {e} yearly WorldPop "
          f"rasters fetched and checked ({time.time() - t0:.0f} s); the rest were already here")
