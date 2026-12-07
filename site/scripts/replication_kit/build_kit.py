"""Build the NTL4Bolivia replication kit (run by site/scripts/build_data.py; or alone: python build_kit.py OUT_DIR).

The kit is the part of the repository that `pipelines/run_all.sh --downstream` reads, laid out as in the
repository, plus replicate.sh, compare_outputs.py and README.md:

  pipelines/      the code, its uv.lock, the inputs (INE tables, SDSN atlas, boundaries), the shipped results of the
                  Earth Engine steps and the 1.0 fingerprints the run checks against (regression/v1_columns.sha256,
                  notebooks/v1_notebooks.sha256, docs/v1_claims.json); not WorldPop (only --ee reads it), not work/
                  or .venv/
  datasets/       the six datasets and _shared/ as published (the run rebuilds them; replicate.sh keeps a copy in
                  published/ first). Not the reharmonized pixel rasters (datasets/<id>/rasters/{mean,pw}/, about
                  100 MB): the run rebuilds them and the comparison checks each against its published SHA-256. Not
                  the monthly panels (data/panel.csv and panel.dta, about 280 MB) nor the monthly Earth Engine
                  reductions (_shared/ee_exports/viirs-like-monthly/, 108 MB): fetch_monthly.py fetches them from
                  the website's compressed downloads and checks them against the SHA256SUMS the kit carries. Nor the
                  yearly WorldPop rasters of 2015-2023 (_shared/rasters/pop2015..2023, about 120 MB; 2.2):
                  fetch_monthly.py fetches them from the repository at the release tag
  evaluation/     the frozen criteria and amendment 1 (criteria.lock, amendments/, lock.py), the code and the
                  published results
  rasters/        the 66 annual source rasters (the original data); of the 393 monthly ones only their SHA256SUMS:
                  fetch_monthly.py fetches them from the repository at the release tag and checks each
  legacy/         the six legacy files the run reads (two legacy panels, two link tables, the step-2017 result, the
                  README, which the release scan reads)
  FINDINGS.md, LICENSE (the kit's README.md takes the place of the repository's)

No step of --downstream needs git or the v1.0 tag: the checks against 1.0 read the fingerprints above, frozen from
the tag (their `freeze` modes need git; the kit never runs them).

The file list is explicit: every file under those trees that .gitignore does not exclude (git check-ignore
--no-index, so it works before a commit), minus the exclusions below. Zip entries carry a fixed time stamp, so the
same files give the same zip. If the zip would pass 90 MB, the data (rasters/, _shared/ee_exports, _shared/rasters)
go into a second zip, -inputs.zip, unzipped into the same folder.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
VERSION = re.search(r"^VERSION = '([^']+)'", (REPO / "pipelines" / "registry.py").read_text(), re.M).group(1)
NAME = f"ntl4bolivia-{VERSION}-replication-kit"
TREES = ["pipelines", "datasets", "evaluation", "rasters"]
SINGLES = [
    "FINDINGS.md",                              # (the repository README is replaced by the kit's own README.md)
    "LICENSE",                                  # CC BY 4.0, for everything in the kit
    "legacy/README.md",
    "legacy/ntl-popweighted-bolivia-adm3-viirs-like/viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_full.csv",
    "legacy/ntl-popweighted-bolivia-adm3-dmsp-like/dmsp-like-via-bolivia343-boundaries/ntl_popw_bolivia343_dmsplike_annual_panel_full.csv",
    "legacy/ntl-reharmonized-bolivia-adm3-viirs-like/outputs/validation/links.csv",
    "legacy/ntl-reharmonized-bolivia-adm3-viirs-like/outputs/validation/s2_step2017.json",
    "legacy/ntl-reharmonized-bolivia-adm3-dmsp-like/outputs/validation/links.csv",
]
EXCLUDE = [
    r"^pipelines/inputs/worldpop/",            # only --ee reads WorldPop (the light-grid weights are in _shared/rasters)
    r"^datasets/(?!_shared/)[^/]+/rasters/.+\.tif$",   # the reharmonized pixel products: rebuilt, checked by checksum
    r"^datasets/viirs-like-monthly-[a-z]+/data/panel\.(csv|dta)$",   # the monthly panels: fetch_monthly.py
    r"^datasets/_shared/ee_exports/viirs-like-monthly/",            # the monthly reductions: fetch_monthly.py
    r"^rasters/viirs-like-monthly/.+\.tif$",                       # the monthly source rasters: fetch_monthly.py
    r"^datasets/_shared/rasters/pop20(1[5-9]|2[0-3])_(15|30)s\.tif$",   # the yearly WorldPop rasters (2.2): fetch_monthly.py
    r"(^|/)\.venv/", r"(^|/)__pycache__/", r"(^|/)node_modules/", r"(^|/)\.DS_Store$",
]
KIT_FILES = ["README.md", "replicate.sh", "compare_outputs.py", "fetch_monthly.py"]
INPUTS = re.compile(r"^(rasters/|datasets/_shared/ee_exports/|datasets/_shared/rasters/)")
LIMIT = 90_000_000
STAMP = (2026, 12, 6, 0, 0, 0)


def manifest() -> list[str]:
    files = []
    for t in TREES:
        for p in sorted((REPO / t).rglob("*")):
            if p.is_file() and not p.is_symlink():
                files.append(p.relative_to(REPO).as_posix())
    files = [f for f in files if not any(re.search(x, f) for x in EXCLUDE)]
    r = subprocess.run(["git", "-C", str(REPO), "check-ignore", "--no-index", "--stdin"], input="\n".join(files),
                       capture_output=True, text=True)
    if r.returncode not in (0, 1):
        sys.exit(f"build_kit: git check-ignore failed: {r.stderr.strip()}")
    ignored = set(r.stdout.split("\n"))
    files = [f for f in files if f not in ignored]
    for s in SINGLES:
        if not (REPO / s).is_file():
            sys.exit(f"build_kit: {s} is missing (the kit needs it)")
    return sorted(set(files) | set(SINGLES))


def entry(z: zipfile.ZipFile, src: Path, arc: str) -> None:
    info = zipfile.ZipInfo(f"{NAME}/{arc}", date_time=STAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (0o100755 if os.access(src, os.X_OK) or arc.endswith(".sh") else 0o100644) << 16
    with src.open("rb") as f:
        z.writestr(info, f.read(), compresslevel=9)


def write_zip(path: Path, files: list[str], kit: bool) -> None:
    with zipfile.ZipFile(path, "w") as z:
        if kit:
            for k in KIT_FILES:
                entry(z, HERE / k, k)
        for f in files:
            entry(z, REPO / f, f)


def build(out: Path) -> list[tuple[Path, str]]:
    """Write the kit into `out`; return (file, kind) pairs: zip(s) and README.md."""
    out.mkdir(parents=True, exist_ok=True)
    files = manifest()
    one = out / f"{NAME}.zip"
    write_zip(one, files, kit=True)
    made = [(one, "kit")]
    if one.stat().st_size > LIMIT:
        data = [f for f in files if INPUTS.match(f)]
        rest = [f for f in files if not INPUTS.match(f)]
        write_zip(one, rest, kit=True)
        two = out / f"{NAME}-inputs.zip"
        write_zip(two, data, kit=False)
        made.append((two, "inputs"))
    shutil.copyfile(HERE / "README.md", out / "README.md")
    made.append((out / "README.md", "readme"))
    for f, _ in made:
        if f.stat().st_size > 95_000_000:
            sys.exit(f"build_kit: {f.name} is over 95 MB")
    n = len(files) + len(KIT_FILES)
    print(f"  replication kit: {n} files, " + ", ".join(f"{f.name} {f.stat().st_size / 1e6:.1f} MB" for f, _ in made))
    return made


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "dist")
