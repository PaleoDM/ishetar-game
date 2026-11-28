import { Canvas, bayer, rng } from './pixel';

/**
 * ILLUSTRATION PAINTING HELPERS (backdrops, the title, the D-075 cutscenes). Everything stays in
 * the house style: flat colour bands with short ordered-dither seams (as SNES skies did), never
 * smooth gradients, and silhouettes from deterministic noise so every boot paints the same picture.
 * Characters and props in an illustration are rig parts (rig.ts) painted on with Canvas.put.
 */

/** Banded vertical fill: colors[i] covers rows stops[i]..stops[i+1], dithered seams `seam` rows tall. */
export function bands(c: Canvas, x0: number, x1: number, stops: readonly number[], colors: readonly number[], seam = 3): void {
  for (let y = stops[0]; y < stops[stops.length - 1]; y++) {
    let i = 0;
    while (i < stops.length - 2 && y >= stops[i + 1]) i++;
    const next = Math.min(colors.length - 1, i + 1);
    const into = stops[i + 1] - y;
    for (let x = x0; x < x1; x++) {
      let col = colors[i];
      if (into <= seam && next !== i && bayer(x, y) < 1 - (into - 0.5) / seam) col = colors[next];
      c.pixel(x, y, col);
    }
  }
}

/** Smooth 1D value noise in 0..1 (cliff tops, ridges, shorelines). */
export function ridge(seed: number, scale: number, octaves = 3): (x: number) => number {
  const r = rng(seed);
  const pts = Array.from({ length: 64 }, () => r());
  const at = (i: number) => pts[((i % 64) + 64) % 64];
  return (x: number) => {
    let v = 0;
    let amp = 1;
    let f = 1 / scale;
    let tot = 0;
    for (let o = 0; o < octaves; o++) {
      const p = x * f;
      const i = Math.floor(p);
      const t = p - i;
      const s = t * t * (3 - 2 * t);
      v += (at(i + o * 7) * (1 - s) + at(i + 1 + o * 7) * s) * amp;
      tot += amp;
      amp *= 0.5;
      f *= 2;
    }
    return v / tot;
  };
}

/** Ordered-dither choice between two colours: `t` 0 is all `a`, 1 is all `b`. */
export const dither = (x: number, y: number, a: number, b: number, t: number): number => (bayer(x, y) < t ? b : a);

/**
 * A haze layer for light motion (mist, smoke, fog): horizontal wisps of flat `color` with
 * dithered ends, thickest along the middle of the y0..y1 band. The wisps follow a few waves with
 * whole-number frequencies across the canvas, so the layer wraps horizontally and a scene can
 * scroll it as a tile sprite. `density` (0..1) is roughly how much of the band is covered.
 * Transparent pixels stay unpainted.
 */
export function haze(c: Canvas, color: number, opts: { seed: number; y0: number; y1: number; density?: number }): void {
  const r = rng(opts.seed);
  const waves = [1, 2, 3, 5, 7].map((k, i) => ({ k, phase: r() * Math.PI * 2, amp: 0.5 / (i + 1), drift: (r() - 0.5) * 1.4 }));
  const density = opts.density ?? 0.5;
  const mid = (opts.y0 + opts.y1) / 2;
  const half = (opts.y1 - opts.y0) / 2 || 1;
  const EDGE = 0.14;
  for (let y = opts.y0; y < opts.y1; y++)
    for (let x = 0; x < c.w; x++) {
      let v = 0;
      for (const w of waves) v += w.amp * Math.sin(((x / c.w) * w.k + (y / half) * w.drift * 0.25) * Math.PI * 2 + w.phase);
      const band = Math.max(0, 1 - Math.abs(y + 0.5 - mid) / half);
      const p = band * (0.55 + v * 0.45) - (1 - density);
      if (p > 0 || (p > -EDGE && bayer(x, y) < 1 + p / EDGE)) c.pixel(x, y, color);
    }
}
