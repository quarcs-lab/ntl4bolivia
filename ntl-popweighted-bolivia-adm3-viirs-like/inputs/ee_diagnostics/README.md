# Earth Engine diagnostic tables of the v3.0 audit (exported 2026-12-02)

**What:** the unit-year (or unit-month) tables on which every decision of the v3.0 audit was taken
(`AUDIT.md` §6.4–6.5). They are inputs, not deliverables: no value of the panel is read from them, but
`tools/build_light_diagnostics.py` builds `bolivia343_light_diagnostics.csv` from them,
`tools/build_seam_bridge.py` reads D6, the validation notebook reads D3, D4 and D8, and the claims
register (`verify_bolivia343_claims.py`, claims A6-…) recomputes every audit decision from them.

**How they were made:** `tools/ee_diagnostics_bolivia343.js` in the Earth Engine Code Editor (Cloud
project `ee-carlosmendez777`), each export task started with the owner's approval, written to Drive
folder `gee` and copied here unchanged. Every reduction is pinned to a Projection with no metre scale:
the light grid is `viirs_like_annual`'s own 15″ grid; the sub-grid and the native population grid are
WorldPop R2025A's own 3″ grid. Each sum is coverage-weighted at unit borders. Keys: `geo_id`,
`ine_mun_id` (text, leading zero), and `year` (or `ym`, `YYYY-MM`).

**Regression checks:** D1 and D4 carry the v2.1 panel's own light-grid chain, and reproduce its
`ntl_sum`, `n_px_lit_w` and `ntl_pw_mean` (claim A6-18).

| table | rows | content | columns |
|---|---|---|---|
| `diag_v3_bolivia343_D1_annual.csv` | 11,319 | the annual composite, all positive light and at or below ten thresholds `T` = 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.75, 1 nW/cm²/sr (index `k` = 0…9) | `s_all`, `n_all`, `pw_all` (light, lit pixel-equivalents, WorldPop-2024-weighted light, all positive light); `s_le{k}`, `n_le{k}`, `pw_le{k}` (the same for light at or below `T[k]`) |
| `diag_v3_bolivia343_D2_monthly.csv` | 11,319 | per-pixel statistics of the authors' monthly images within each year (B0, P2c) | `n_months`; `s_mmean`, `s_mmed`, `s_mmeannz`, `s_mmednz` (light of the pixel-wise mean, median, mean and median over non-zero months); `n_mmed_lit`; `pw_mmed`, `pw_mmean`; `zero_persist`, `n_persist` (zero months in, and number of, pixels lit in ≥ 6 of the year's months); `zero_anylit`, `n_anylit` (the same for pixels lit in any month) |
| `diag_v3_bolivia343_D3_fire.csv` | 4,459 | VIIRS years 2012–2024: night fires from NASA VNP14A1 v002 (FireMask ≥ 7 and QA bit 4 = 0, i.e. night), dilated one light pixel | `n_months`; `n_fire_px`, `fire_pxmonths` (fire pixels and pixel-months); `s_firemonths` (light in fire pixel-months / months); `s_excess` (M3: each fire pixel-month's excess over the pixel's median of its non-fire months, / months); `s_m3` (the annual light minus the excess); `pw_excess`, `pw_m3`; `s_eph_firepx` (mean − median of the months in fire pixels); `vnl_avg`, `vnl_avg_masked`, `vnl_med`, `vnl_med_masked` (EOG VNL annual, `NOAA/VIIRS/DNB/ANNUAL_V21`/`_V22`, on EOG's own grid; 0 in 2012, which has no VNL image) |
| `diag_v3_bolivia343_D4_pwnative_{1992_2002,2003_2013,2014_2024}.csv` | 11,319 | the weighted mean on WorldPop's native grid, light read by nearest neighbour (three tasks) | `w24`, `w20`, `w15`, `wtv`, `wghs` (weight totals: WorldPop 2024, 2020, 2015, the year's own raster for 2015–2024, GHS-POP 2020); `pw24`, `pw20`, `pw15`, `pwtv`, `pwghs` (weighted light); `pw24_t025`, `pw24_t050` (with light above 0.25 / 0.5 nW only); `wlight24`, `pwlight24` (the v2.1 light-grid chain) |
| `diag_v3_bolivia343_D5_unitmonth.csv` | 134,799 | every unit's light in every month, April 1992 – December 2024 | `ym`; `s_m` (light); `n_lit_m`, `n_zero_m` (lit and zero pixel-equivalents); `pw_m` (WorldPop-2024-weighted light) |
| `diag_v3_bolivia343_D6_dmsplike.csv` | 11,662 | Chiovelli et al.'s (2026) harmonized DMSP-like series `dmsp_like_econ` (their Zenodo `bloomtopcode_fix`), 1992–2025, on its own 30″ grid (digital numbers, not radiance) | `dl_sum` (sum of DN), `dl_pos` (pixel-equivalents with DN > 0), `dl_area_km2` |
| `diag_v3_bolivia343_D6_gaia.csv` | 343 | GAIA v10 impervious surface (`Tsinghua/FROM-GLC/GAIA/v10`), on its own ~30 m grid | `gaia_hist`: JSON histogram of `change_year_index` (1 = 2018 … 34 = 1985 or earlier) in pixel-equivalents |
| `diag_v3_bolivia343_D8_nonresidential.csv` | 11,319 | light on light-grid pixels with no residents: GHS-POP R2023A (`JRC/GHSL/P2023A/GHS_POP`, nearest 5-year epoch, −200 nodata masked, moved to the light grid by a conserving density round trip), fewer than 0.5 persons per pixel | `ghs_epoch`; `s_all`; `s_nores_ghs`, `n_nores_ghs` (light and lit pixel-equivalents with no GHS-POP residents); `s_nores_wp24` (the same under the WorldPop 2024 weight); `n_lit_px` |

D7 (the partition per unit and for the union, PR5) was **cancelled** on 2026-12-02 after more than two
hours of running with almost no computation (185 EECU-s), while it held up the delivery tasks behind it.
PR5 had already been decided on the print-only probe P12b, and the delivered panel itself measures the
partition for every unit (claim A6-17). So no D7 table exists.

## SHA-256

```
ee1e15b225f6b3bb0593b79c99f362cd8967d35dd6d89d0d76a38842d08a5915  diag_v3_bolivia343_D1_annual.csv
104dfd7d69c46e305f7d0b773239d1138ddae0217bd46e53eb73ff3cea44670a  diag_v3_bolivia343_D2_monthly.csv
a3bacd648f8113ef03e60f68b936b0d8592a886a11b3acef1a4832b6b624b1e8  diag_v3_bolivia343_D3_fire.csv
3b6d4400154b285d34548d27e640d606959f9e2403d763f7dae6e84407af5202  diag_v3_bolivia343_D4_pwnative_1992_2002.csv
cdc7629aac65ead22cf8794e3a448b9949da531a630309821695a15f17c15c08  diag_v3_bolivia343_D4_pwnative_2003_2013.csv
51ef3e1b43d70fa3eaba20715f4d2cd79f74d29904e20dffc920c90084b6a876  diag_v3_bolivia343_D4_pwnative_2014_2024.csv
5d595356b9e7e6858bd45b2bc7973833455b05e1cd23004cfaf4ff7563129a06  diag_v3_bolivia343_D5_unitmonth.csv
e5dfa7d98d1ca0df20fa196941ca381649112f9e2081492bf7c32c764602c1c4  diag_v3_bolivia343_D6_dmsplike.csv
a55c87f1b7d2c1289adeb623b4290b254b8c096a09b830a806cad5eae0f761cc  diag_v3_bolivia343_D6_gaia.csv
b30dd58fd77f86c8b95fd11b60dbf6a3735900b7070751d83cd4c22925e5cd87  diag_v3_bolivia343_D8_nonresidential.csv
```
