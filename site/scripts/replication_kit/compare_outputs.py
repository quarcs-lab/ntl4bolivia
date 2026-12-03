"""Compare rebuilt outputs with the published ones (run by replicate.sh).

usage: python compare_outputs.py PUBLISHED_DIR KIT_DIR

For each package, every file listed in the published outputs/SHA256SUMS is checked:

  - byte-identical to the published file: reproduced;
  - a panel, dictionary or link table (CSV): same columns and rows, text cells equal and numbers equal
    within a relative difference of 1e-6;
  - a step's JSON: its `results` block equal within the same tolerance (`meta` holds the run time and
    versions, and is not compared);
  - a figure (PNG): reported, not counted (fonts and library versions change the bytes);
  - a corrected image V* (GeoTIFF, not in the kit): compared with its published checksum; a mismatch
    is reported, not counted. Download the published images from the website to compare values.

It ends with REPRODUCED (exit code 0) or NOT REPRODUCED (exit code 1).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

TOL = 1e-6
PACKAGES = ["ntl-reharmonized-bolivia-adm3-viirs-like", "ntl-reharmonized-bolivia-adm3-dmsp-like"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class Diff:
    """The largest relative difference between numbers, and the first mismatch that is not numeric."""

    def __init__(self):
        self.worst, self.where, self.mismatch = 0.0, "", None

    def num(self, a: float, b: float, where: str):
        if math.isnan(a) and math.isnan(b) or a == b:
            return
        if math.isnan(a) or math.isnan(b) or math.isinf(a) or math.isinf(b):
            self.bad(f"{where}: {a} against {b}")
            return
        d = abs(a - b)
        if d <= 1e-12:  # both essentially zero
            return
        rel = d / max(abs(a), abs(b))
        if rel > self.worst:
            self.worst, self.where = rel, where

    def bad(self, msg: str):
        if self.mismatch is None:
            self.mismatch = msg

    @property
    def ok(self) -> bool:
        return self.mismatch is None and self.worst <= TOL


def cmp_json(a, b, d: Diff, where="results"):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None or isinstance(a, str) or isinstance(b, str):
        if a != b:
            d.bad(f"{where}: {a!r} against {b!r}")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
        d.num(float(a), float(b), where)
    elif isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            d.bad(f"{where}: keys differ: {sorted(set(a) ^ set(b))[:5]}")
        for k in set(a) & set(b):
            cmp_json(a[k], b[k], d, f"{where}.{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            d.bad(f"{where}: {len(a)} items against {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            cmp_json(x, y, d, f"{where}[{i}]")
    else:
        d.bad(f"{where}: {type(a).__name__} against {type(b).__name__}")


def to_float(s: str):
    try:
        return float(s)
    except ValueError:
        return None


def cmp_csv(p: Path, q: Path, d: Diff):
    with p.open(newline="", encoding="utf-8") as f, q.open(newline="", encoding="utf-8") as g:
        ra, rb = csv.reader(f), csv.reader(g)
        ha, hb = next(ra), next(rb)
        if ha != hb:
            d.bad(f"columns differ: {sorted(set(ha) ^ set(hb))[:5] or 'order'}")
            return
        n = 0
        for n, (x, y) in enumerate(zip(ra, rb, strict=False), start=1):
            for col, s, t in zip(ha, x, y):
                if s == t:
                    continue
                fs, ft = to_float(s), to_float(t)
                if fs is None or ft is None:
                    d.bad(f"row {n}, {col}: {s!r} against {t!r}")
                else:
                    d.num(fs, ft, f"row {n}, {col}")
        if next(ra, None) is not None or next(rb, None) is not None:
            d.bad(f"row counts differ (after {n} rows)")


def main(published: Path, kit: Path) -> int:
    counted_fail, notes = 0, 0
    for pkg in PACKAGES:
        pub, new = published / pkg, kit / pkg / "outputs"
        listed = [l.split(None, 1) for l in (pub / "SHA256SUMS").read_text().splitlines() if l.strip()]
        print(f"\n== {pkg}: {len(listed)} published outputs")
        stats = {"identical": 0, "within tolerance": 0, "FAILED": 0, "noted": 0}
        for digest, rel in listed:
            rel = rel.strip()
            q = new / rel
            if not q.exists():
                print(f"  FAILED   {rel}: not rebuilt")
                stats["FAILED"] += 1
                continue
            if sha(q) == digest:
                stats["identical"] += 1
                continue
            p = pub / rel
            if q.suffix == ".png":
                print(f"  noted    {rel}: the figure's bytes differ (not counted)")
                stats["noted"] += 1
            elif q.suffix == ".tif":
                print(f"  noted    {rel}: differs from the published checksum (the published image is not in "
                      "the kit; download it from the website to compare values)")
                stats["noted"] += 1
            elif q.suffix in (".json", ".csv") and p.exists():
                d = Diff()
                if q.suffix == ".json":
                    cmp_json(json.loads(p.read_text())["results"], json.loads(q.read_text())["results"], d)
                    what = "results"
                else:
                    cmp_csv(p, q, d)
                    what = "values"
                if d.ok:
                    if q.suffix == ".csv" or d.worst > 0:
                        print(f"  ok       {rel}: {what} within tolerance (largest relative difference "
                              f"{d.worst:.1e}{', at ' + d.where if d.worst else ''})")
                    stats["within tolerance"] += 1
                else:
                    why = d.mismatch or f"largest relative difference {d.worst:.1e} at {d.where}"
                    print(f"  FAILED   {rel}: {why}")
                    stats["FAILED"] += 1
            else:
                print(f"  FAILED   {rel}: differs")
                stats["FAILED"] += 1
        extra = sorted(str(f.relative_to(new)) for f in new.rglob("*") if f.is_file() and f.name not in ("SHA256SUMS", ".DS_Store")
                       and str(f.relative_to(new)) not in {r.strip() for _, r in listed})
        if extra:
            print(f"  noted    {len(extra)} new files not in the published list, e.g. {extra[:3]}")
        print("  " + "; ".join(f"{k} {v}" for k, v in stats.items()) + " (JSON files always differ in their run time)")
        counted_fail += stats["FAILED"]
        notes += stats["noted"]
    print("\nREPRODUCED" if not counted_fail else f"\nNOT REPRODUCED: {counted_fail} files differ beyond the tolerance")
    return 0 if not counted_fail else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
