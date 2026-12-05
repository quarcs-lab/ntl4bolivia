"""Compare the rebuilt NTL4Bolivia 2.0 outputs with the published ones (run by replicate.sh).

usage: python compare_outputs.py PUBLISHED_DIR KIT_DIR STARTED_FILE

The published outputs are every file listed in each SHA256SUMS of the four datasets and of datasets/_shared/
(the reharmonized pixel rasters included), the evaluation's results (results/<dataset>/<statistic>.json and
recommendation.json), scorecard and recommendation, FINDINGS.md, and the pipeline's recorded results
(pipelines/**/results/*.json). Each one is:

  - reproduced: rebuilt by the run (written after STARTED_FILE) and byte-identical to the published file;
  - equal in values: a CSV with the same columns and rows, text cells equal and numbers within a relative 1e-9;
    a JSON equal within the same tolerance;
  - time stamps only: panel.dta and codebook.pdf, which carry the time they were written (Stata's check of the
    .dta's values, check_panel_dta.py, runs inside the pipeline); a SHA256SUMS whose only differing lines are
    theirs; and a pipeline result whose only difference is its `written_utc`;
  - re-rendered, unchanged: a document, dictionary or claims file the run rendered again from the rebuilt results and
    found identical. docs/render.py and docs/variables.py write only the files whose text changes, so these keep their
    time stamps; replicate.sh runs both again with --check before this comparison. Likewise datasets/_shared/units.csv:
    its fifths are frozen since 1.0, so originals/assemble.py recomputes them and stops if they differ, never rewriting
    the file;
  - kept: an input the run reads and does not rebuild (_shared/ee_exports, _shared/rasters, _shared/membership,
    _shared/boundaries), the recorded result of a step --downstream does not repeat (the Earth Engine probes and
    checks, the regression gate without the legacy pixel arrays) and, without Stata, panel.dta and codebook.pdf;
    compared with the published file;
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
INPUTS = tuple(f"datasets/_shared/{d}/" for d in ("ee_exports", "rasters", "membership", "boundaries"))
STAMP_KEYS = ("written_utc",)                  # the time a pipeline result was written
RENDERED = (".md", ".cff", ".bib", "variables.csv", "validation/claims.json", "docs/results/findings.json",
            "datasets/_shared/units.csv")   # written only when they change (units.csv: recomputed and compared)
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


def unstamped(o):
    """A JSON value without its time stamps."""
    if isinstance(o, dict):
        return {k: unstamped(v) for k, v in o.items() if k not in STAMP_KEYS}
    if isinstance(o, list):
        return [unstamped(v) for v in o]
    return o


def results(root: Path) -> list[str]:
    """The pipeline's recorded results under `root` (kit-relative paths)."""
    return sorted(p.relative_to(root).as_posix() for p in (root / "pipelines").glob("**/results/*.json")
                  if not {".venv", "work"} & set(p.relative_to(root).parts))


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
    for rel in EVAL + sorted(p.relative_to(pub / "evaluation").as_posix() for p in (pub / "evaluation" / "results").rglob("*.json")):
        out[f"evaluation/{rel}"] = None
    out["FINDINGS.md"] = None
    for rel in results(pub):
        out[rel] = None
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
            elif rel.endswith(RENDERED):
                groups["rendered"].append(rel)
            elif rel.startswith(INPUTS) or rel.endswith(STAMPED) or rel.startswith("pipelines/"):
                groups["kept"].append(rel)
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
            a, b = json.loads(old.read_text()), json.loads(new.read_text())
            r = close(unstamped(a), unstamped(b))
            if r is None:
                groups["values" if close(a, b) is None else "stamps"].append(rel)
            else:
                groups["different"].append(rel)
                notes[rel] = r
        else:
            groups["different"].append(rel)
            notes[rel] = "bytes differ" + ("" if old.is_file() else " from the published SHA-256")
    print(f"\n== {len(exp)} published files compared")
    labels = {"reproduced": "byte-identical, rebuilt by the run",
              "rendered": "re-derived by the run and unchanged (documents, dictionaries, claims, units.csv)",
              "values": "equal in values (CSV/JSON, 1e-9)",
              "stamps": "time stamps only (panel.dta, codebook.pdf, their SHA256SUMS lines; written_utc of results)",
              "kept": "inputs and results of steps not repeated, equal to the published files (and Stata's without Stata)",
              "not rebuilt": "NOT REBUILT", "different": "DIFFERENT", "missing": "MISSING"}
    for k, label in labels.items():
        print(f"  {len(groups[k]):5d}  {label}")
    kept = [r for r in groups["kept"] if r.startswith("pipelines/")]
    if kept:
        print("  results of steps --downstream does not repeat, kept as published: " + ", ".join(Path(r).name for r in kept))
    for k in ("not rebuilt", "different", "missing"):
        for r in groups[k][:40]:
            print(f"  {k}: {r}" + (f" ({notes[r]})" if r in notes else ""))
    ok = not groups["not rebuilt"] and not groups["different"] and not groups["missing"]
    print("\nREPRODUCED" if ok else "\nNOT REPRODUCED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
