// Citations, from the pipelines' CITATION.cff (title, version, date, licence).
export const CITE = {
  viirs: { title: "Population-weighted nighttime lights for Bolivia's 343 municipalities, 1992-2024", version: '3.1.1', year: 2026,
    source: 'Cheng, H., et al. (2026). Earth System Science Data, 18, 3449.', sourceDoi: '10.5194/essd-18-3449-2026' },
  dmsp: { title: "Population-weighted DMSP-like nighttime lights for Bolivia's 343 municipalities, 1992-2024", version: '1.0', year: 2026,
    source: 'Chiovelli, G., et al. (2026). The Economic Journal.', sourceDoi: '10.1093/ej/ueaf134' },
} as const;
export const apa = (ds: 'viirs' | 'dmsp') => `Mendez, C. (${CITE[ds].year}). ${CITE[ds].title} (Version ${CITE[ds].version}) [Data set]. QuaRCS-lab, Nagoya University. License CC BY 4.0.`;
export const bibtex = (ds: 'viirs' | 'dmsp') => `@misc{mendez2026${ds === 'viirs' ? 'viirslike' : 'dmsplike'},
  author = {Mendez, Carlos},
  title  = {${CITE[ds].title.replace(/'/g, "'")}},
  year   = {${CITE[ds].year}},
  note   = {Version ${CITE[ds].version}. Data set. License CC BY 4.0},
  howpublished = {QuaRCS-lab, Nagoya University}
}`;
