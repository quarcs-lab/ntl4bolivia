# Validation and anomaly notebooks

Two notebooks for each of the eight datasets. Both are descriptive companions of the common evaluation in
`evaluation/`; neither makes a recommendation.

| builder | writes, in `datasets/<id>/` |
|---|---|
| `build_validation.py` | `notebooks/validation.ipynb`, `notebooks/validation.html` |
| `build_anomaly.py` | `notebooks/anomalies.ipynb`, `notebooks/anomalies.html`, `validation/anomalies.csv` |

Both write their headline numbers to `validation/notebook_summary.json`, under `validation` and `anomalies`.

The inequality notebook of each of the six datasets (2.2) is built by `build_inequality.py` (text:
`inequality_text.py`): `notebooks/inequality.ipynb` and `.html`, with its numbers in its own file,
`validation/inequality_summary.json`. `build_overview.py`'s statistics notebook leaves the inequality statistics to it.

## Commands

Run from `pipelines/`:

```sh
unset VIRTUAL_ENV
uv run python notebooks/build_validation.py --dataset viirs-like-original-pw   # one dataset
uv run python notebooks/build_validation.py --all                              # the eight, in registry order
uv run python notebooks/build_anomaly.py --dataset dmsp-like-reharmonized-mean
uv run python notebooks/build_anomaly.py --all
```

Run the two builders one after the other, not at the same time: both update `notebook_summary.json`.

Each notebook takes about 12 s (validation) or 50 s (anomalies) to execute. The builders need no network access,
and the notebooks find the repository from their own folder.

## How a notebook is made

1. The builder lays out the cells. The code cells call `nbstats.py`; each markdown cell is a placeholder.
2. The notebook is executed in `datasets/<id>/notebooks/`. Its last cell writes `notebook_summary.json`.
3. The builder renders the markdown from that file (`validation_text.py`, `anomaly_text.py`), so no number in the
   text is typed by hand.
4. It writes the `.ipynb` and exports the `.html` with nbconvert.
5. It checks that no output carries an absolute path or an e-mail address.

Random draws are seeded (`nbstats.SEED`), so a re-run reproduces every number.

| file | role |
|---|---|
| `nbstats.py` | the statistics: OLS with province-clustered and Conley errors, partial r with a province bootstrap, Holm and BH, the wild-cluster bootstrap, unit trends (Prais–Winsten, bias-corrected AR(1), fixed-b), Moran's I and LISA, the break search |
| `nbbuild.py` | building, executing, filling and exporting a notebook; the output checks |
| `build_validation.py`, `validation_text.py` | the validation notebook and its text |
| `build_anomaly.py`, `anomaly_text.py` | the anomaly notebook and its text |

The notebooks are ported from the legacy builders in `legacy/ntl-popweighted-bolivia-adm3-{viirs,dmsp}-like/tools/`.
`nbstats.py` lists what changed after `AUDIT_2026-12.md` (F10, F33, F34, F59, F60, F61). The break search is an
exact penalised segmentation that finds the optimum PELT finds, so `ruptures` is not needed. `giddy`,
`mapclassify` and `seaborn` are not used.

## `anomalies.csv`

One row per flag of the dataset's own measure:

| column | meaning |
|---|---|
| `geo_id`, `ine_mun_id`, `mun_name`, `dept` | the unit |
| `measure` | the dataset's own measure |
| `year`, `era`, `window` | when the flag falls, and the window the detector searched |
| `anomaly_type` | spike, dip, level shift, trend change, LISA HL/LH (after a 5 % FDR), or change out of line with neighbours |
| `score` | a robust z; for LISA, the local I |
| `effect` | the move in log(x + ε) |
| `context_tag` | what else might explain the flag; `candidate` when nothing does |
| `corroboration` | how many of four series of the same light (the measure, light per census person, mean lit light, lit share) flag the unit within a year |
| `detail` | how the flag was found, and which auxiliaries agree |
