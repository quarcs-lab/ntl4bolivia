"""Compare the rebuilt NTL4Bolivia outputs with the published ones (run by replicate.sh).

usage: python compare_outputs.py PUBLISHED_DIR KIT_DIR STARTED_FILE

The published outputs are every file listed in each dataset's SHA256SUMS (datasets/<id>/ and datasets/_shared/),
the evaluation's results, scorecard and recommendation, and FINDINGS.md. Each one is:

  - reproduced: rebuilt by the run (written after STARTED_FILE) and byte-identical to the published file;
  - equal in values: a CSV with the same columns and rows, text cells equal and numbers within a relative 1e-9;
    a JSON equal within the same tolerance;
  - time stamps only: panel.dta and codebook.pdf, which carry the time they were written (Stata's check of the
    .dta's values, check_panel_dta.py, runs inside the pipeline); and a SHA256SUMS whose only differing lines
    are theirs;
  - re-rendered, unchanged: a document, dictionary or claims file the run rendered again from the rebuilt results and
    found identical. docs/render.py and docs/variables.py write only the files whose text changes, so these keep their
    time stamps; replicate.sh runs both again with --check before this comparison;
  - kept: an input the run reads and does not rebuild (_shared/ee_exports, _shared/rasters, _shared/membership,
    _shared/boundaries) and, without Stata, panel.dta and codebook.pdf; compared with the published checksum;
  - not rebuilt, different or missing: the run did not reproduce it.

It ends with REPRODUCED (exit code 0) when nothing is not rebuilt, different or missing, else NOT REPRODUCED (exit 1).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

TOL = 1e-9
STAMPED = ("data/panel.dta", "data/codebook.pdf")
INPUTS = ("ee_exports/", "rasters/", "membership/", "boundaries/")
RENDERED = (".md", ".cff", ".bib", "variables.csv", "validation/claims.json")
EVAL = ["RECOMMENDATION.md", "scorecard.csv", "scorecard.md", "results/recommendation.json"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def close(a, b, where="") -> str | None:
    """None if equal within TOL, else where they first differ."""
    if isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            return f"{where}: keys {sorted(set(a) ^ set(b))[:3]}"
        return next((r for k in a if (r := close(a[k], b[k], f"{where}.{k}"))), None)
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return f"{where}: length {len(a)} against {len(b)}"
        return next((r for i, (x, y) in enumerate(zip(a, b)) if (r := close(x, y, f"{where}[{i}]"))), None)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if a == b or (math.isnan(a) and math.isnan(b)) or abs(a - b) <= TOL * max(abs(a), abs(b), 1e-300):
            return None
        return f"{where}: {a} against {b}"
    return None if a == b else f"{where}: {str(a)[:40]} against {str(b)[:40]}"


def num(s: str):
    try:
        return float(s)
    except ValueError:
        return s


def compare_csv(a: Path, b: Path) -> str | None:
    with a.open(newline="", encoding="utf-8") as f, b.open(newline="", encoding="utf-8") as g:
        ra, rb = list(csv.reader(f)), list(csv.reader(g))
    if not ra or not rb or ra[0] != rb[0]:
        return "columns differ"
    if len(ra) != len(rb):
        return f"{len(ra) - 1} rows against {len(rb) - 1}"
    for i, (x, y) in enumerate(zip(ra[1:], rb[1:]), start=2):
        r = close([num(v) for v in x], [num(v) for v in y], f"row {i}")
        if r:
            return r
    return None


def expected(pub: Path) -> dict[str, str | None]:
    """Published path (kit-relative) -> its published SHA-256 (None: compare with the published copy)."""
    out: dict[str, str | None] = {}
    for sums in sorted(pub.glob("datasets/*/SHA256SUMS")):
        folder = sums.parent.relative_to(pub).as_posix()
        out[f"{folder}/SHA256SUMS"] = None
        for line in sums.read_text().splitlines():
            h, _, rel = line.partition("  ")
            out[f"{folder}/{rel}"] = h
    for rel in EVAL + sorted(p.relative_to(pub / "evaluation").as_posix() for p in (pub / "evaluation" / "results").glob("*.json")):
        out[f"evaluation/{rel}"] = None
    out["FINDINGS.md"] = None
    return out


def main() -> int:
    pub, kit, started = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]).stat().st_mtime
    groups: dict[str, list[str]] = {k: [] for k in ("reproduced", "rendered", "values", "stamps", "kept", "not rebuilt", "different", "missing")}
    notes: dict[str, str] = {}
    exp = expected(pub)
    for rel, h in exp.items():
        new, old = kit / rel, pub / rel
        if not new.is_file():
            groups["missing"].append(rel)
            continue
        same = sha(new) == h if h else (old.is_file() and sha(new) == sha(old))
        if new.stat().st_mtime < started:
            if not same:
                groups["different"].append(rel)
                notes[rel] = "not rewritten by the run, yet not the published file"
            elif rel.split("/", 2)[-1].startswith(INPUTS) or rel.endswith(STAMPED):
                groups["kept"].append(rel)
            elif rel.endswith(RENDERED):
                groups["rendered"].append(rel)
            else:
                groups["not rebuilt"].append(rel)
            continue
        if same:
            groups["reproduced"].append(rel)
        elif rel.endswith(STAMPED):
            groups["stamps"].append(rel)
        elif rel.endswith("SHA256SUMS") and old.is_file():
            a, b = set(old.read_text().splitlines()), set(new.read_text().splitlines())
            if all(line.endswith(STAMPED) for line in a ^ b):
                groups["stamps"].append(rel)
            else:
                groups["different"].append(rel)
                notes[rel] = f"lines differ: {sorted(x.split('  ')[-1] for x in a ^ b if not x.endswith(STAMPED))[:4]}"
        elif old.is_file() and rel.endswith(".csv"):
            r = compare_csv(old, new)
            (groups["values"] if r is None else groups["different"]).append(rel)
            if r:
                notes[rel] = r
        elif old.is_file() and rel.endswith(".json"):
            r = close(json.loads(old.read_text()), json.loads(new.read_text()))
            (groups["values"] if r is None else groups["different"]).append(rel)
            if r:
                notes[rel] = r
        else:
            groups["different"].append(rel)
            notes[rel] = "bytes differ" + ("" if old.is_file() else " from the published SHA-256")
    print(f"\n== {len(exp)} published files compared")
    labels = {"reproduced": "byte-identical, rebuilt by the run",
              "rendered": "re-rendered by the run and unchanged (documents, dictionaries, claims)",
              "values": "equal in values (CSV/JSON, 1e-9)",
              "stamps": "time stamps only (panel.dta, codebook.pdf and their SHA256SUMS lines)",
              "kept": "inputs, not rebuilt, equal to the published files (and the Stata files without Stata)",
              "not rebuilt": "NOT REBUILT", "different": "DIFFERENT", "missing": "MISSING"}
    for k, label in labels.items():
        print(f"  {len(groups[k]):5d}  {label}")
    for k in ("not rebuilt", "different", "missing"):
        for r in groups[k][:40]:
            print(f"  {k}: {r}" + (f" ({notes[r]})" if r in notes else ""))
    ok = not groups["not rebuilt"] and not groups["different"] and not groups["missing"]
    print("\nREPRODUCED" if ok else "\nNOT REPRODUCED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
