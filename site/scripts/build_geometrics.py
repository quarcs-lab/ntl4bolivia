"""Execute the geometrics notebooks (07-15) and export what the Learn articles show. Run by hand, never in CI:

    cd site && npm run geometrics                 # all nine articles
    cd site && npm run geometrics -- gwr-mgwr     # one or more, by slug

It runs in its own environment (scripts/geometrics/pyproject.toml: geometrics pinned, nbclient). For each article of
scripts/geometrics_articles.json it executes notebooks/<notebook> as published (the website's data, or NTL4B_BASE),
with one hidden cell first (geometrics' dark theme: the site is dark) and one hidden cell last (the export), then writes
  public/geometrics/<slug>/<fig>.json   each Plotly figure the article draws (coordinates rounded to ~10 m)
  src/data/geometrics/<slug>.json       the article's facts (the notebook's last cell) and its tables
Both are committed: the site build only reads them. The executed notebooks stay in scripts/geometrics/work/ (ignored).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

SITE = Path(__file__).resolve().parents[1]
REPO = SITE.parent
REGISTRY = json.loads((SITE / "scripts" / "geometrics_articles.json").read_text())
FIGS = SITE / "public" / "geometrics"
DATA = SITE / "src" / "data" / "geometrics"
WORK = SITE / "scripts" / "geometrics" / "work"
FIG_CAP = 3_000_000  # bytes; the test enforces it too

THEME = 'import geometrics as gm\ngm.set_theme("dark")  # hidden cell (build_geometrics.py): the site is dark'

EXPORT = r'''
# hidden cell (build_geometrics.py): export the article's objects. FIGS/TABLES are expressions over the notebook's
# own variables, from the repository's geometrics_articles.json (no outside input), hence eval.
import json as _json, math as _math
import numpy as _np, pandas as _pd

def _plain(x):
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, _np.ndarray):
        return _plain(x.tolist())
    if isinstance(x, (_np.bool_, bool)):
        return bool(x)
    if isinstance(x, (_np.integer,)):
        return int(x)
    if isinstance(x, (_np.floating, float)):
        return None if not _math.isfinite(float(x)) else float(x)
    if isinstance(x, (_pd.Timestamp,)):
        return str(x)
    return x

def _table(d):
    d = d.reset_index(drop=True) if not isinstance(d.index, _pd.RangeIndex) else d
    return {"columns": [str(c) for c in d.columns], "rows": _plain(d.astype(object).where(d.notna(), None).values.tolist())}

_out = {"figs": {k: _plain(eval(v).to_dict()) for k, v in FIGS.items()},
        "tables": {k: _table(eval(v)) for k, v in TABLES.items()},
        "facts": _plain(facts)}
with open(OUT, "w") as _f:
    _json.dump(_out, _f)
'''


def rounded(x, key=""):
    """Round a figure's numbers: coordinates to 4 decimals (~10 m), everything else to 6 significant digits."""
    if isinstance(x, dict):
        return {k: rounded(v, k) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v, key) for v in x]
    if isinstance(x, float):
        if key in ("coordinates", "lon", "lat"):
            return round(x, 4)
        return float(f"{x:.6g}")
    return x


def _area(ring) -> float:
    return 0.5 * sum(ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1] for i in range(len(ring) - 1))


def wrong_winding(x) -> list[str]:
    """Map features whose outer ring is counter-clockwise: d3-geo (Plotly's maps) fills the globe around them."""
    bad = []
    if isinstance(x, dict):
        if x.get("type") == "Feature":
            g = x.get("geometry") or {}
            polys = [g.get("coordinates", [])] if g.get("type") == "Polygon" else g.get("coordinates", [])
            if g.get("type") in ("Polygon", "MultiPolygon") and any(p and _area(p[0]) > 0 for p in polys):
                bad.append(str(x.get("id")))
            return bad
        for v in x.values():
            bad += wrong_winding(v)
    elif isinstance(x, list):
        for v in x:
            bad += wrong_winding(v)
    return bad


def tidy_figure(fig: dict) -> dict:
    fig = rounded(fig)
    lay = fig.setdefault("layout", {})
    lay.pop("width", None)  # the page sizes the figure
    lay["autosize"] = True
    if "height" not in lay and any(t.get("type") in ("choropleth", "scattergeo") for t in fig.get("data", [])):
        lay["height"] = 640  # Bolivia is taller than wide: a map needs height
    return fig


def cell(x) -> str | float | int | bool | None:
    """A table value as the page shows it."""
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, int):
        return str(x) if abs(x) < 1e4 else f"{x:,}"
    if isinstance(x, float):
        if x == 0:
            return "0"
        if x.is_integer() and abs(x) < 1e4:
            return str(int(x))  # years: 1992, not 1,992
        if x.is_integer() and abs(x) < 1e6:
            return f"{int(x):,}"
        a = abs(x)
        if a < 1e-3:
            return f"{x:.1e}"
        if a >= 1000:
            return f"{x:,.0f}"
        if a >= 100:
            return f"{x:.1f}"
        return f"{x:.3f}"
    return str(x)


def bad_facts(facts: dict) -> list[str]:
    return [k for k, v in facts.items() if v is None or (isinstance(v, float) and not math.isfinite(v))]


def build(article: dict) -> None:
    slug, file = article["slug"], article["notebook"]
    t0 = time.time()
    nb = nbformat.read(REPO / "notebooks" / file, as_version=4)
    out = WORK / f"{slug}.export.json"
    out.unlink(missing_ok=True)
    nb.cells.insert(0, nbformat.v4.new_code_cell(THEME))
    nb.cells.append(nbformat.v4.new_code_cell(
        f"FIGS = {json.dumps(article['figs'])}\nTABLES = {json.dumps(article['tables'])}\nOUT = {json.dumps(str(out))}\n" + EXPORT))
    NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(WORK)}}).execute()
    nbformat.write(nb, WORK / file)
    got = json.loads(out.read_text())

    bad = bad_facts(got["facts"])
    if bad:
        raise SystemExit(f"{slug}: facts without a value: {bad}")
    (FIGS / slug).mkdir(parents=True, exist_ok=True)
    for old in (FIGS / slug).glob("*.json"):
        if old.stem not in got["figs"]:
            old.unlink()
    figs = {}
    for k, fig in got["figs"].items():
        bad = wrong_winding(fig)
        if bad:
            raise SystemExit(f"{slug}/{k}: outer rings wound counter-clockwise (the map would be filled): {bad[:5]}")
        text = json.dumps(tidy_figure(fig), separators=(",", ":"), ensure_ascii=False)
        if len(text) > FIG_CAP:
            raise SystemExit(f"{slug}/{k}: {len(text):,} bytes, over the {FIG_CAP:,} cap")
        (FIGS / slug / f"{k}.json").write_text(text)
        figs[k] = {"bytes": len(text), "height": json.loads(text)["layout"].get("height")}
    tables = {k: {"columns": t["columns"], "rows": [[cell(v) for v in r] for r in t["rows"]]} for k, t in got["tables"].items()}
    DATA.mkdir(parents=True, exist_ok=True)
    record = {"slug": slug, "notebook": file, "geometrics": REGISTRY["geometrics"], "facts": got["facts"],
              "tables": tables, "figs": figs}
    (DATA / f"{slug}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    size = sum(f["bytes"] for f in figs.values())
    print(f"geometrics: {slug}: {len(figs)} figures ({size / 1e6:.1f} MB), {len(tables)} tables, "
          f"{len(got['facts'])} facts, {time.time() - t0:.0f} s")


def main() -> int:
    stale = subprocess.run([sys.executable, str(SITE / "scripts" / "make_notebooks.py"), "--check"])
    if stale.returncode:
        print("geometrics: run make_notebooks.py first (npm run notebooks)")
        return 1
    import geometrics
    if geometrics.__version__ != REGISTRY["geometrics"]:
        print(f"geometrics: installed {geometrics.__version__}, the articles pin {REGISTRY['geometrics']}")
        return 1
    WORK.mkdir(parents=True, exist_ok=True)
    want = sys.argv[1:]
    known = {a["slug"] for a in REGISTRY["articles"]}
    if set(want) - known:
        print("geometrics: unknown slug(s):", sorted(set(want) - known))
        return 1
    print("geometrics: data from", os.environ.get("NTL4B_BASE", "the website"))
    for a in REGISTRY["articles"]:
        if not want or a["slug"] in want:
            build(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
