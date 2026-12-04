"""2.0 links against the legacy packages' links (checkpoint 2): identified units, median link and median
interval s.d. (total, with the common error) by the common fifths, per series and measure. Legacy
total light (S) is compared with the 2.0 plain mean (within a year N cancels in the log link).
Writes results/compare_legacy.json."""
import numpy as np
import pandas as pd

from common import REPO, WORK, record
from registry import SHARED

LEG = {'viirs-like': REPO / 'legacy' / 'ntl-reharmonized-bolivia-adm3-viirs-like' / 'outputs' / 'validation' / 'links.csv',
       'dmsp-like': REPO / 'legacy' / 'ntl-reharmonized-bolivia-adm3-dmsp-like' / 'outputs' / 'validation' / 'links.csv'}
COLS = {'viirs-like': {'mean': ('ln_L', 'sd', 'ln_L_hat'), 'pw': ('pw_ln_L', 'pw_sd', 'pw_ln_L_hat')},
        'dmsp-like': {'mean': ('S_ln_L', 'S_sd', 'S_ln_L_hat'), 'pw': ('PW_ln_L', 'PW_sd', 'PW_ln_L_hat')}}


def main():
    U = pd.read_csv(SHARED / 'units.csv', dtype={'geo_id': str})[['geo_id', 'fifth']]
    out = {}
    for s, tag in (('viirs-like', 'viirs_like'), ('dmsp-like', 'dmsp_like')):
        if not (WORK / f'{tag}_links.csv').exists():
            continue
        N = pd.read_csv(WORK / f'{tag}_links.csv', dtype={'geo_id': str})
        L = pd.read_csv(LEG[s], dtype={'geo_id': str}).merge(U, on='geo_id')
        out[s] = {}
        for k, (cl, cs, ch) in COLS[s].items():
            n = N[N.measure == k]
            row = {}
            for q in range(1, 6):
                a, b = n[n.fifth == q], L[L.fifth == q]
                row[q] = dict(identified=dict(new=int(a.identified.sum()), legacy=int(b[ch].notna().sum())),
                              median_ln_L=dict(new=float(a.ln_L.median()), legacy=float(b[cl].median())),
                              median_sd=dict(new=float(a.sd.median()), legacy=float(b[cs].median())))
            m = n[['geo_id', 'ln_L', 'ln_L_hat', 'identified']].merge(
                L[['geo_id', cl, ch]].rename(columns={cl: 'leg', ch: 'leg_hat'}), on='geo_id')
            b = m[(m.identified == 1) & m.leg_hat.notna()]
            out[s][k] = dict(by_fifth=row, corr_ln_L_new_legacy=float(np.corrcoef(m.ln_L, m.leg)[0, 1]),
                             median_abs_diff_ln_L=float((m.ln_L - m.leg).abs().median()),
                             identified_in_both=int(len(b)),
                             corr_raw_ln_L_hat_identified_in_both=float(np.corrcoef(b.ln_L_hat, b.leg_hat)[0, 1]))
            print(s, k)
            print(pd.DataFrame({q: {'id new': v['identified']['new'], 'id leg': v['identified']['legacy'],
                                    'lnL new': round(v['median_ln_L']['new'], 3), 'lnL leg': round(v['median_ln_L']['legacy'], 3),
                                    'sd new': round(v['median_sd']['new'], 3), 'sd leg': round(v['median_sd']['legacy'], 3)}
                                for q, v in row.items()}).T.to_string(), '\n  corr posterior (all units)', round(out[s][k]['corr_ln_L_new_legacy'], 3),
                  '| corr raw, identified in both', round(out[s][k]['corr_raw_ln_L_hat_identified_in_both'], 3), out[s][k]['identified_in_both'])
    record('compare_legacy', out)


if __name__ == '__main__':
    main()
