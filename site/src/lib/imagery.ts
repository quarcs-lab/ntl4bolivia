// The colour stretch of the satellite frames (scripts/imagery.py writes it into each manifest.json).
// It is a log scale set for each era of a series: from the faintest light the era records (every lit
// pixel is drawn) to about its 95th percentile (the brightest 5 % are white). The legends follow the
// era of the year shown.

export type StretchEra = { from: number; to: number; floor: number; top: number; ticks: number[]; p95?: number; clipped_share?: number };
export type Stretch = { kind: 'log'; units: string; lit: number | null; stops: [number, string][]; eras: StretchEra[] };
export type FrameStretch = Omit<Stretch, 'eras'> & StretchEra;

/** The stretch of the frame for `year`: the shared ramp and units, with that era's floor, top and ticks. */
export function stretchAt(s: Stretch, year: number): FrameStretch {
  const e = s.eras.find((x) => year >= x.from && year <= x.to) ?? s.eras[s.eras.length - 1];
  const { eras: _eras, ...shared } = s;
  return { ...shared, ...e };
}

/** Position of a value on the legend, 0-100 %. */
export const stretchPos = (st: FrameStretch, v: number) => (Math.log(v / st.floor) / Math.log(st.top / st.floor)) * 100;
