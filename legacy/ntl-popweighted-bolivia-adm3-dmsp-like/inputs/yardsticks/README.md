# Yardstick C: the VIIRS-like panel's light, for the switch tests

*`AUDIT.md` is in the pipeline folder (`docs/AUDIT.md` in the data package); `tools/` paths are relative to
the pipeline folder (`code/` in the package).*

**What:** `viirs_like_v31_ntl.csv`, 11,319 rows (343 units × 1992–2024), columns `geo_id`, `ine_mun_id`,
`year`, `ntl_sum`, `ntl_pw_mean`. These are the VIIRS-like panel's total light (nW/cm²/sr × pixels) and
population-weighted mean radiance, version 3.1 (Mendez, 2026; built from Cheng et al.'s 2026 VIIRS-like annual
composites).

**Why:** it is the primary yardstick of the pre-registered test PT2. The VIIRS-like series is continuous
VIIRS across 2013 → 2014, where this panel switches instrument (`AUDIT.md` §1.3). In the 2009–2010
test PT3 it only attributes, because its reconstruction years share the Li and Zhou (2017) DMSP calibration
with this series (`AUDIT.md` §1.7, amendment 1, item 2). By the owner's decision it is never used for a
head-to-head comparison of the two panels (DECISIONS D10).

**Provenance:** the five columns were copied **as text**, unchanged, from the VIIRS-like panel's full CSV twin,
`viirs-like-via-bolivia343-boundaries/ntl_popw_bolivia343_annual_panel_full.csv` in the `gee` repository
(`exports/ntl-popweighted-bolivia-adm3-viirs-like/`), whose SHA-256 is
`89da4e2f9e34d7d86f19166c264ed1295960c662a2abed70753a6acbfc22f8a5` (version 3.1). Re-reading both files as
text reproduces every value. The copy was frozen with the rules: its SHA-256,
`6657ba5b01d8e35b9f42be37989c2eb0313a42cfd44e62e4fa4d545920c0d895`, is recorded in `AUDIT.md` §1.8.

**Yardstick V**, EOG's annual VNL v2, is an Earth Engine table: `../ee_diagnostics/diag_dmsplike_bolivia343_V_vnl.csv`.
