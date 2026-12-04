// Data colours, checked with the dataviz validator (reports in site/DESIGN.md §6). Map ramps are checked
// against the map background #071417; categorical sets against the card surface #0b1e22.
/** Sequential "night" ramp, 9 steps, dark → light (ordinal checks: monotone L, ΔL ≥ 0.06, first step 2.14:1). */
export const NIGHT = ['#6e2e87', '#a02c78', '#c83852', '#e05533', '#ea7a09', '#eca004', '#ecc13d', '#f0de72', '#faf6af'];
/** Observed dark (value exactly 0): a solid, distinct from the ramp and from the page. */
export const DARK0 = '#1d3236';
/** Not defined (e.g. brightness of lit areas with no lit pixel): drawn as a hatch over this base. */
export const UNDEF = '#0e2125';
/** Diverging, for change maps: decline (teal) ← neutral grey → growth (amber); each half passes the ordinal checks. */
export const DIVERGING = ['#7fe3d6', '#3fa9a0', '#2a7a74', '#454d4f', '#93692c', '#c9953f', '#f1dcae'];
/** Dataset identity (categorical, validated together with the accent: CVD ΔE ≥ 8.3, normal ≥ 21.9). */
export const SERIES = { 'viirs-like': '#d98a26', 'dmsp-like': '#27aa9c' } as const;
/** A dataset's colour is its series'; in charts that show several datasets of one series, the original ones are
 *  drawn solid and the reharmonized ones dashed, the plain mean thin and the PW mean thick. */
export const dsColor = (ds: string) => (ds.startsWith('viirs-like') ? SERIES['viirs-like'] : SERIES['dmsp-like']);
export const dsDash = (ds: string) => (ds.includes('-reharmonized-') ? '5 3' : undefined);
export const dsWidth = (ds: string) => (ds.endsWith('-pw') ? 2.4 : 1.5);
/** Recessive grey, for a second dataset drawn behind the selected one. */
export const ORIGINAL = '#8fa6a3';
export const ACCENT = '#dc4a63';
/** Compare slots (selected unit = slot 0). */
export const COMPARE = ['#dc4a63', '#338ced', '#d28e05', '#9887ef', '#0aac23']; // validated: CVD ΔE ≥ 10, normal ≥ 15
export const INK = { 1: '#f2f7f6', 2: '#a9bebb', 3: '#87a09d' };
export const GRID = 'rgba(255,255,255,0.08)';
