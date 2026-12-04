# `legacy/`: the earlier NTL4Bolivia packages (archived)

These four packages preceded NTL4Bolivia 1.0. They were moved here unchanged (`git mv`) when the project was rebuilt
around eight datasets ([`../README.md`](../README.md)); they are kept for reference and for the reproducibility of
work that used them. They are not part of the website and are not maintained.

| folder | what it was | version |
|---|---|---|
| [`ntl-popweighted-bolivia-adm3-viirs-like/`](ntl-popweighted-bolivia-adm3-viirs-like/) | the original VIIRS-like panel: total light and a population-weighted mean (Earth Engine Code Editor pipeline) | 3.1.1 |
| [`ntl-popweighted-bolivia-adm3-dmsp-like/`](ntl-popweighted-bolivia-adm3-dmsp-like/) | the original DMSP-like panel, the same design | 1.0 |
| [`ntl-reharmonized-bolivia-adm3-viirs-like/`](ntl-reharmonized-bolivia-adm3-viirs-like/) | the reharmonized VIIRS-like package: total light and PW mean, pre-registered tests | 1.1.1 |
| [`ntl-reharmonized-bolivia-adm3-dmsp-like/`](ntl-reharmonized-bolivia-adm3-dmsp-like/) | the reharmonized DMSP-like package | 1.0.1 |

`rasters` is a symbolic link to `../rasters`, so that the reharmonized packages' scripts, which read the source images
from `<repository>/rasters`, still run from here.

## What replaced them

- The original panels' population-weighted means correspond to `viirs-like-original-pw` and `dmsp-like-original-pw`;
  their total light is `ntl_sum` in `datasets/_shared/<series>_auxiliaries.csv`. The membership rule, the weights and
  the land mask changed; each new dataset's CHANGELOG.md measures the difference.
- The reharmonized packages are replaced by the four reharmonized datasets, which link each dataset's own measure and
  adopt the audit's recommendations R1–R7.
- The pre-registered test batteries are replaced by one common evaluation of the eight datasets (`evaluation/`).

The audit of these packages is [`../AUDIT_2026-12.md`](../AUDIT_2026-12.md); its proposed patches (Appendix A) were applied
in the new pipeline, not here. The legacy packages' own documents describe them as they were.
