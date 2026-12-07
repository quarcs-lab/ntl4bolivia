// Citations: each dataset's own (its README's "Cite" block, carried in meta.json) and the sources'.
import type { SeriesMeta } from './data';
/** What a citation needs of a dataset (annual or monthly). */
type Citable = { id: string; version: string; cite: string };

/** The project's Zenodo concept DOI (all versions; it resolves to the latest), as the end of every README citation gives it. */
export const doiOf = (d: Citable) => d.cite.match(/https:\/\/doi\.org\/(\S+)$/)?.[1] ?? '';
/** The dataset's citation as its README gives it, ending with the DOI. */
export const apa = (d: Citable) => d.cite;
export const bibkey = (d: Citable) => `mendez2026_${d.id.replace(/-/g, '_')}`;
export const bibtex = (d: Citable, year = 2026) => `@misc{${bibkey(d)},
  author       = {Mendez, Carlos},
  title        = {{NTL4Bolivia}: night lights for {Bolivia}'s 343 municipalities, 1992--2024 [data set {${d.id}}]},
  year         = {${year}},
  note         = {Version ${d.version}. License CC BY 4.0},
  howpublished = {Nagoya University},
  doi          = {${doiOf(d)}}
}`;
/** The light source of a series, as the dataset's references cite it. */
export const sourceOf = (s: SeriesMeta) => ({ text: s.source, doi: s.doi, url: `https://doi.org/${s.doi}` });
