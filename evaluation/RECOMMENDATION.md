# Recommendation

Produced by `evaluation/run.py` from the decision rules frozen in `evaluation/CRITERIA.md` §4; the full trail of each decision is in `evaluation/results/recommendation.json`.

## Levels (a cross-section in one year)

- **dmsp-like: `dmsp-like-original/ntl_mean`**, decided at step: primary → C7.
- **viirs-like: `viirs-like-original/ntl_mean`**, decided at step: primary → C7.
- **overall: `viirs-like-original/ntl_mean`**, decided at step: primary → C7.

## Growth within an era

- **dmsp-like: `dmsp-like-original/ntl_mean`**, decided at step: primary → C7 → simpler.
- **viirs-like: `viirs-like-original/ntl_mean`**, decided at step: primary → C7.
- overall: not compared (the windows of this criterion differ between the series).

## Growth across the seam

- **dmsp-like: none recommended** (no dataset passes the seam gate: `dmsp-like-original/ntl_mean` C2 power below the gate; `dmsp-like-original/ntl_pw` C2 power below the gate; `dmsp-like-reharmonized/ntl_mean` C2 power below the gate; `dmsp-like-reharmonized/ntl_pw` C2 power below the gate).
- **viirs-like: none recommended** (no dataset passes the seam gate: `viirs-like-original/ntl_mean` fails C1, C2 power below the gate; `viirs-like-original/ntl_pw` fails C1; `viirs-like-reharmonized/ntl_mean` C2 power below the gate; `viirs-like-reharmonized/ntl_pw` fails C1).
- overall: not compared (the windows of this criterion differ between the series).
