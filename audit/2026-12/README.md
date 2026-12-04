# Audit 2026-12: code, results and register

This folder holds the independent checks behind [`AUDIT_2026-12.md`](../../AUDIT_2026-12.md). Each
script re-implements a step from the method text. None imports the packages' own `harmonize/` code,
so agreement with a package is evidence, not a tautology. Each writes one JSON file to `results/`.

## Contents

| file | what it checks | report section |
|---|---|---|
| `lib.py` | shared loaders; reads the repository tree in `AUDIT_ROOT` (default: this repository) | – |
| `emu_viirs.py` | independent re-implementation of the VIIRS-like emulator (METHODS §5.2), used by `a2` and `a5` | 5 |
| `a1_intervals.py` | A-1, A-4, A-8: interval calibration on held-out emulator errors (both packages); what B′ does across the seam; units whose link is not identified | 5, 6 |
| `a2_backtest_viirs.py` | A-2: placebo-seam backtest of the published VIIRS-like intervals, 14 held-out origins, whole chain rerun | 5 |
| `a3_shrinkage.py` | A-3: the empirical-Bayes link model re-implemented; τ² by fifth (REML, moments, robust) | 5, 6 |
| `a5_repair2009.py` | A-5: the VIIRS-like emulator with the DMSP-like package's repaired 2009 | 5 |
| `a6_fifths_rtm.py` | A-6: is the seam pattern an artefact of forming fifths in 2011 (regression to the mean)? | 5 |
| `a7_ee_vcm.py` | A-7 (Earth Engine): does the 2014 change of VIIRS configuration bias the DMSP-like link? | 6, App. B |
| `a7b_ee_vcm_identity.py` | A-7b (Earth Engine): vcmcfg against vcmslcfg monthly composites, Bolivia and Scandinavia | 6, App. B |
| `b2b3_link_errors.py` | B-2, B-3: spatial correlation and common components of link errors; link against census change and VIIRS growth (anchor noise) | 5, 6 |
| `b4_benchmark.py` | B-4: the VIIRS-like census benchmark: Holm, province-cluster bootstrap, link-free comparators, permutation | 5 |
| `b5_range_tests.py` | B-5: false-alarm rate and power of the VIIRS-like seam range tests | 5 |
| `d1_trend_size.py` | D-3: size of the original panels' unit-trend test (pooled AR(1), T = 12) | 7 |
| `v_r1_blur.py` | re-verification of reviewer R1's F5: the emulator's dark bin and the FFT threshold | 5 |
| `v_r1_misc.py` | re-verification of R1's F3, F8, F9, F10: LC-1 by task, CM-1 uncertainty, grouping year, 2017-spanning windows | 5 |
| `v_r2_links.py` | re-verification of reviewer R2's F1, F2 (DMSP-like): links on near-zero totals; growth of sums | 6 |
| `check_doc_numbers.py` | C-3: every number the audit wrote into the package documents, against the result key it comes from | 9 |
| `findings.csv` | the register: 61 findings, with file:line, lens, severity, source, verification status, evidence, disposition and outcome | 4–8 |
| `reviewers/R1.md` … `R4.md` | the four independent reviewer reports, verbatim except for shortened scratch paths | App. C |
| `results/` | the JSON output of every script (and `a7_ee_vcm_units.csv`) | – |

## Running

The environment is locked (`pyproject.toml`, `uv.lock`; Python 3.14):

```sh
cd audit/2026-12
uv sync
```

The audited packages now sit, unchanged, in `legacy/` (NTL4Bolivia 2.0); `lib.py` finds them
there or, for an older checkout, at the root. Most checks read intermediate files from each package's
`work/` folder, which is not in the repository. Rebuild both packages first, VIIRS-like then DMSP-like (about 13 minutes in all):

```sh
(cd ../../legacy/ntl-reharmonized-bolivia-adm3-viirs-like && ./run_all.sh)
(cd ../../legacy/ntl-reharmonized-bolivia-adm3-dmsp-like && ./run_all.sh)
```

Then, from this folder:

```sh
for s in a1_intervals a2_backtest_viirs a3_shrinkage a5_repair2009 a6_fifths_rtm b2b3_link_errors \
         b4_benchmark b5_range_tests d1_trend_size v_r1_blur v_r1_misc v_r2_links; do
  uv run python $s.py || break
done
uv run python check_doc_numbers.py        # exit 0: every keyed number matches its source
```

- `a2_backtest_viirs.py` is the slowest: it reruns the emulator for each of 14 held-out origins.
- `v_r1_misc.py` needs the VIIRS-like package's `inputs/cheng_monthly/`.
- `a7_ee_vcm.py` and `a7b_ee_vcm_identity.py` need Earth Engine credentials and a Cloud project.
  They run computations only (`getInfo`), no export task:

  ```sh
  uv run --with earthengine-api python a7_ee_vcm.py
  ```

To audit another commit, point `AUDIT_ROOT` at a checkout of it and `AUDIT_OUT` at a new folder.
Bootstrap and permutation draws use the seed 20261202. The DMSP-like emulator runs `ExtraTrees` with
`n_jobs=-1`, so its last digits can vary between machines; the checks compare within tolerances.
