# Replication guide: VIIRS-like, reharmonized, population-weighted mean (NTL4Bolivia 1.0)

`viirs-like-reharmonized-pw` · NTL4Bolivia 1.0 · [README](README.md) · [DATA_GUIDE](DATA_GUIDE.md) · [METHODS](METHODS.md) · [QUALITY](QUALITY.md) · [CLAIMS](CLAIMS.md) · [DECISIONS](DECISIONS.md) · [CHANGELOG](CHANGELOG.md) · **REPLICATION** · [PRIMER](PRIMER.md) · [EXERCISES](EXERCISES.md) · [AUDIT](AUDIT.md)

## 1. Levels at a glance

| level | what it reproduces | needs | time |
|---|---|---|---|
| R0 | the files are the ones released | `shasum` | seconds |
| R1 | every number in the documents | Python (uv) | a minute |
| R2 | everything after Earth Engine: panels, links, rasters, Stata file, documents, notebooks, evaluation | Python (uv), Stata for the `.dta` | hours (the emulator) |
| R3 | the Earth Engine reductions and exports | an Earth Engine account with access to the project's assets | hours (batch queue) |

## 2. Software

- Python ≥ 3.12 with [uv](https://docs.astral.sh/uv/); the exact versions are locked in `pipelines/uv.lock`.
- Stata 14 or later for `panel.dta` and `codebook.pdf` only (the wrapper finds `stata-se` / `stata-mp`, or `$STATA`).
- For R3: the `earthengine-api` (in the lock) and Node 18+ for the JavaScript twin.

## 3. Commands

From the repository root:

```sh
# R0: integrity
cd datasets/viirs-like-reharmonized-pw && shasum -a 256 -c SHA256SUMS && cd ../..

# R1: the claims (re-derives every number of the documents from the shipped files)
cd pipelines && uv run python docs/verify_claims.py viirs-like-reharmonized-pw

# R2: everything after Earth Engine, from datasets/_shared/ee_exports (no credentials; Stata optional)
./run_all.sh --downstream
git status --short ../datasets ../evaluation   # expected: panel.dta, codebook.pdf (time stamps), SHA256SUMS

# R3: Earth Engine (needs `earthengine authenticate`)
./run_all.sh --ee
```

The reharmonization runs within R2: `cd pipelines/reharmonize && uv run python run_viirs.py` (the
emulator and backtests take the most time; their stage cache in `pipelines/work/` lets `--links-only` rerun the link
step), then `uv run python rasters.py` for the pixel products and their check against the panel. On a fresh clone the
regression gate (`reharmonize/gate.py`: the ported code with the legacy options reproduces the legacy links) is skipped,
because it needs the legacy packages' aggregation weights, which git does not keep (`legacy/<package>/run_all.sh`
rebuilds them); the shipped `pipelines/reharmonize/results/gate.json` records its pass.

## 4. What to expect

- Panels: identical CSV bytes (values are written with fixed precision; 15 significant digits for the reharmonized
  columns).
- Links and pixel products (COGs): identical bytes. The emulators are deterministic: fixed seeds, and the
  DMSP-like emulator's trees are added in a fixed order.
- Earth Engine: the cached reductions are compared with fresh ones value by value (tolerance 1e-9, relative); the
  JavaScript twin must reproduce the Python results within 1e-12 (relative; the largest difference in the shipped run
  is 4.6e-16).
- The Stata file and the codebook PDF differ in their time stamps only (the PDF prints the time on each page);
  `check_panel_dta.py` compares the Stata file's values.
- Notebooks: executed afresh, with identical bytes (fixed seeds; cells numbered; each cell's printed output kept as
  one block).

## 5. Where things are

| what | where |
|---|---|
| the dataset registry | `pipelines/registry.py` |
| Earth Engine (Python, JavaScript) | `pipelines/ee/` |
| the original datasets | `pipelines/originals/assemble.py` |
| the reharmonization | `pipelines/reharmonize/` (results in `pipelines/reharmonize/results/`) |
| the variable dictionary | `pipelines/docs/variables.yaml` |
| the documents | `pipelines/docs/templates/`, `facts.py`, `render.py`, `verify_claims.py` |
| the Stata file | `pipelines/stata/` |
| the notebooks | `pipelines/notebooks/` |
| the evaluation | `evaluation/` |
