# Scorecard

Criteria: `evaluation/CRITERIA.md` (frozen 2026-12-04); every number: `evaluation/results/`.

| dataset | C1 seam passes | C2 power δ=0.5 | C3 ρ (S) | C4 ρ (W) | C5 ρ (L) | C6 ρ | C7 zero/missing | C8 beats persistence | C9 ≥ 0.90 all fifths | C10 ρ |
|---|---|---|---|---|---|---|---|---|---|---|
| `dmsp-like-original/ntl_mean` | True | 0.1 | 0.195098 | 0.149033 | 0.675489 | 0.683325 | 0.440498 | n/a | n/a | n/a |
| `viirs-like-original/ntl_mean` | False | 0.76 | -0.00226146 | 0.019336 | 0.64742 | 0.683325 | 0.0372824 | n/a | n/a | n/a |
| `dmsp-like-original/ntl_pw` | True | 0.1 | 0.212455 | 0.130573 | 0.627444 | 0.593569 | 0.444651 | n/a | n/a | n/a |
| `viirs-like-original/ntl_pw` | False | 1 | 0.0632938 | 0.0208472 | 0.619113 | 0.593569 | 0.0601643 | n/a | n/a | n/a |
| `dmsp-like-reharmonized/ntl_mean` | True | 0.1 | 0.198212 | 0.149033 | 0.663607 | 0.669269 | 0.440498 | True | True | 0.0320688 |
| `viirs-like-reharmonized/ntl_mean` | True | 0.64 | 0.0254444 | 0.019336 | 0.654419 | 0.669269 | 0.0374591 | True | True | 0.0798384 |
| `dmsp-like-reharmonized/ntl_pw` | True | 0.1 | 0.191673 | 0.130573 | 0.622722 | 0.532366 | 0.444651 | True | True | -0.0140322 |
| `viirs-like-reharmonized/ntl_pw` | False | 1 | 0.0496285 | 0.0208472 | 0.612683 | 0.532366 | 0.0604294 | True | True | 0.0405385 |
