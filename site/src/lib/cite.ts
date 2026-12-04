// Citations: each dataset's own (its README's "Cite" block, carried in meta.json) and the sources'.
import type { DatasetMeta, SeriesMeta } from './data';

/** The dataset's citation as its README gives it, with the licence. */
export const apa = (d: DatasetMeta) => `${d.cite} License CC BY 4.0.`;
export const bibkey = (d: DatasetMeta) => `mendez2026_${d.id.replace(/-/g, '_')}`;
export const bibtex = (d: DatasetMeta, year = 2026) => `@misc{${bibkey(d)},
  author       = {Mendez, Carlos},
  title        = {{NTL4Bolivia}: night lights for {Bolivia}'s 343 municipalities, 1992--2024 [data set {${d.id}}]},
  year         = {${year}},
  note         = {Version ${d.version}. License CC BY 4.0},
  howpublished = {Nagoya University}
}`;
/** The light source of a series, as the dataset's references cite it. */
export const sourceOf = (s: SeriesMeta) => ({ text: s.source, doi: s.doi, url: `https://doi.org/${s.doi}` });
