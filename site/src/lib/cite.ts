// Citations, from the pipelines' CITATION.cff (title, version, date, licence) and the reharmonized
// packages' READMEs.
import type { DS } from './eras';

export const CITE: Record<DS, { title: string; version: string; year: number; source: string; sourceDoi: string; key: string }> = {
  viirs_rh: { title: "Reharmonized VIIRS-like nighttime lights for Bolivia's 343 municipalities, 1992-2024", version: '1.1.1', year: 2026, key: 'mendez2026viirsrh',
    source: 'Cheng, H., et al. (2026). Earth System Science Data, 18, 3449.', sourceDoi: '10.5194/essd-18-3449-2026' },
  dmsp_rh: { title: "Reharmonized DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992-2024", version: '1.0.1', year: 2026, key: 'mendez2026dmsprh',
    source: 'Chiovelli, G., et al. (2026). The Economic Journal.', sourceDoi: '10.1093/ej/ueaf134' },
  viirs: { title: "Population-weighted nighttime lights for Bolivia's 343 municipalities, 1992-2024", version: '3.1.1', year: 2026, key: 'mendez2026viirslike',
    source: 'Cheng, H., et al. (2026). Earth System Science Data, 18, 3449.', sourceDoi: '10.5194/essd-18-3449-2026' },
  dmsp: { title: "Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992-2024", version: '1.0', year: 2026, key: 'mendez2026dmsplike',
    source: 'Chiovelli, G., et al. (2026). The Economic Journal.', sourceDoi: '10.1093/ej/ueaf134' },
};
export const apa = (ds: DS) => `Mendez, C. (${CITE[ds].year}). ${CITE[ds].title} (Version ${CITE[ds].version}) [Data set]. QuaRCS-lab, Nagoya University. License CC BY 4.0.`;
export const bibtex = (ds: DS) => `@misc{${CITE[ds].key},
  author = {Mendez, Carlos},
  title  = {${CITE[ds].title}},
  year   = {${CITE[ds].year}},
  note   = {Version ${CITE[ds].version}. Data set. License CC BY 4.0},
  howpublished = {QuaRCS-lab, Nagoya University}
}`;
