import { CLEAR, Img, blank, blit, type Ellipse } from './pixel';

/**
 * PARTS-AND-JOINTS RIG.
 *
 * A character is a set of named joints (shoulder, elbow, wrist, hip, knee, ankle, wing root...)
 * and parts that hang between or on them:
 *   - limb segments: tapered capsules from joint A to joint B, shaded as cylinders lit from the
 *     top-left in flat palette bands (so an arm always starts exactly at the shoulder joint);
 *   - stamps: authored sprites (head, torso, hands, feet) pinned to a joint by a pivot pixel;
 *   - wings: a bone from the root to the wrist, finger bones to the tips, scalloped membrane;
 *   - chains: a tail as a run of joints with a tapering radius and a tip stamp.
 * Every part is drawn to its own layer and outlined on its own (coloured outline per material),
 * then layers are stacked back to front. A pose = joint positions + which stamp variants.
 */

export type Pt = readonly [number, number];
export type OutlineMap = Readonly<Record<string, string>>;

const LIGHT = (() => {
  const l = [-0.5, -0.62, 0.6];
  const n = Math.hypot(l[0], l[1], l[2]);
  return [l[0] / n, l[1] / n, l[2] / n];
})();

const band = (i: number, ramp: string, th: readonly number[]) => {
  let idx = 0;
  for (let t = 0; t < th.length; t++) if (i > th[t]) idx = t + 1;
  return ramp[Math.min(ramp.length - 1, idx)];
};
const thresholdsFor = (ramp: string) => (ramp.length >= 4 ? [0.0, 0.42, 0.8] : ramp.length === 3 ? [0.12, 0.6] : [0.3]);

/** One drawable layer: a full-frame image plus how to outline it. */
export interface RigLayer {
  img: Img;
  outline: OutlineMap | string | null;
}

/** Tapered capsule from a to b, radius ra -> rb, cylinder-shaded with `ramp` (dark -> light). */
export function capsule(dst: Img, a: Pt, b: Pt, ra: number, rb: number, ramp: string): Img {
  const th = thresholdsFor(ramp);
  const [ax, ay] = a;
  const [bx, by] = b;
  const vx = bx - ax;
  const vy = by - ay;
  const len2 = vx * vx + vy * vy || 1;
  const r = Math.max(ra, rb);
  const x0 = Math.floor(Math.min(ax, bx) - r - 1);
  const x1 = Math.ceil(Math.max(ax, bx) + r + 1);
  const y0 = Math.floor(Math.min(ay, by) - r - 1);
  const y1 = Math.ceil(Math.max(ay, by) + r + 1);
  for (let y = y0; y <= y1; y++)
    for (let x = x0; x <= x1; x++) {
      const px = x + 0.5;
      const py = y + 0.5;
      let t = ((px - ax) * vx + (py - ay) * vy) / len2;
      t = Math.max(0, Math.min(1, t));
      const cx = ax + vx * t;
      const cy = ay + vy * t;
      const rad = ra + (rb - ra) * t;
      const dx = (px - cx) / rad;
      const dy = (py - cy) / rad;
      const d2 = dx * dx + dy * dy;
      if (d2 > 1) continue;
      const nz = Math.sqrt(1 - d2);
      dst.set(x, y, band(dx * LIGHT[0] + dy * LIGHT[1] + nz * LIGHT[2], ramp, th));
    }
  return dst;
}

/** Union of ellipses shaded as one rounded form (head, belly, torso masses). */
export function blob(dst: Img, shapes: readonly Ellipse[], ramp: string, thresholds?: readonly number[]): Img {
  const th = thresholds ?? thresholdsFor(ramp);
  for (let y = 0; y < dst.h; y++)
    for (let x = 0; x < dst.w; x++) {
      let best = -1;
      let n = [0, 0, 0];
      for (const e of shapes) {
        const dx = (x + 0.5 - e.cx) / e.rx;
        const dy = (y + 0.5 - e.cy) / e.ry;
        const d2 = dx * dx + dy * dy;
        if (d2 > 1) continue;
        const nz = Math.sqrt(1 - d2);
        if (nz > best) {
          best = nz;
          n = [dx, dy, nz];
        }
      }
      if (best >= 0) dst.set(x, y, band(n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2], ramp, th));
    }
  return dst;
}

/** Recolour pixels inside an ellipse one step up a ramp (e.g. a lighter belly patch). */
export function lighten(dst: Img, e: Ellipse, map: Readonly<Record<string, string>>): Img {
  for (let y = 0; y < dst.h; y++)
    for (let x = 0; x < dst.w; x++) {
      const dx = (x + 0.5 - e.cx) / e.rx;
      const dy = (y + 0.5 - e.cy) / e.ry;
      const c = dst.get(x, y);
      if (dx * dx + dy * dy <= 1 && map[c]) dst.set(x, y, map[c]);
    }
  return dst;
}

/** A stamp is an authored sprite with a pivot pixel that gets pinned to a joint. */
export interface Stamp {
  img: Img;
  px: number;
  py: number;
}
export function pin(dst: Img, s: Stamp, at: Pt, flipX = false): Img {
  const px = flipX ? s.img.w - 1 - s.px : s.px;
  blit(dst, s.img, Math.round(at[0]) - px, Math.round(at[1]) - s.py, { flipX });
  return dst;
}

/** Thick 1-2px bone line (wing fingers). */
export function line(dst: Img, a: Pt, b: Pt, c: string, thick = 1): Img {
  const steps = Math.ceil(Math.max(Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]))) * 2 + 1;
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const x = Math.floor(a[0] + (b[0] - a[0]) * t);
    const y = Math.floor(a[1] + (b[1] - a[1]) * t);
    dst.set(x, y, c);
    if (thick > 1) dst.set(x + 1, y, c);
  }
  return dst;
}

/** Fill a polygon (even-odd) with one char. */
export function poly(dst: Img, pts: readonly Pt[], c: string): Img {
  for (let y = 0; y < dst.h; y++) {
    const py = y + 0.5;
    const xs: number[] = [];
    for (let i = 0; i < pts.length; i++) {
      const [x1, y1] = pts[i];
      const [x2, y2] = pts[(i + 1) % pts.length];
      if ((y1 <= py && y2 > py) || (y2 <= py && y1 > py)) xs.push(x1 + ((py - y1) / (y2 - y1)) * (x2 - x1));
    }
    xs.sort((a, b) => a - b);
    for (let k = 0; k + 1 < xs.length; k += 2) for (let x = Math.ceil(xs[k] - 0.5); x <= Math.floor(xs[k + 1] - 0.5); x++) dst.set(x, y, c);
  }
  return dst;
}

/**
 * Bat wing: an arm bone root -> wrist, fingers wrist -> each tip, membrane between, with a
 * scalloped trailing edge (a circular bite between neighbouring tips).
 */
export function wing(dst: Img, root: Pt, wrist: Pt, tips: readonly Pt[], cols: { membrane: string; bone: string; boneHi: string; claw: string }): Img {
  const m = blank(dst.w, dst.h);
  poly(m, [root, wrist, ...tips], cols.membrane);
  // scallops: bite out a circle between each pair of tips (and between the last tip and the root)
  const edges: [Pt, Pt][] = [];
  for (let i = 0; i + 1 < tips.length; i++) edges.push([tips[i], tips[i + 1]]);
  edges.push([tips[tips.length - 1], root]);
  for (const [a, b] of edges) {
    const mx = (a[0] + b[0]) / 2;
    const my = (a[1] + b[1]) / 2;
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    // push the bite centre outward (away from the wrist) so it eats into the edge
    const ox = mx - wrist[0];
    const oy = my - wrist[1];
    const ol = Math.hypot(ox, oy) || 1;
    const r = len * 0.42;
    const cx = mx + (ox / ol) * r * 0.55;
    const cy = my + (oy / ol) * r * 0.55;
    for (let y = 0; y < m.h; y++) for (let x = 0; x < m.w; x++) if (Math.hypot(x + 0.5 - cx, y + 0.5 - cy) < r) m.set(x, y, CLEAR);
  }
  blit(dst, m, 0, 0);
  line(dst, root, wrist, cols.boneHi, 2);
  for (const t of tips) line(dst, wrist, t, cols.bone, 1);
  dst.set(Math.round(wrist[0]), Math.round(wrist[1]) - 1, cols.claw);
  dst.set(Math.round(wrist[0]) - 1, Math.round(wrist[1]) - 2, cols.claw);
  return dst;
}

/** Tail: capsules along a chain of joints with a tapering radius. */
export function chain(dst: Img, pts: readonly Pt[], r0: number, r1: number, ramp: string): Img {
  for (let i = 0; i + 1 < pts.length; i++) {
    const ta = i / (pts.length - 1);
    const tb = (i + 1) / (pts.length - 1);
    capsule(dst, pts[i], pts[i + 1], r0 + (r1 - r0) * ta, r0 + (r1 - r0) * tb, ramp);
  }
  return dst;
}

/** Add a 1px outline around a layer without changing its size. */
export function outlineLayer(src: Img, map: OutlineMap | string): Img {
  const out = src.clone();
  const pick = (c: string) => (typeof map === 'string' ? map : (map[c] ?? map['*'] ?? 'K'));
  for (let y = 0; y < src.h; y++)
    for (let x = 0; x < src.w; x++) {
      if (src.filled(x, y)) continue;
      const n = [src.get(x, y - 1), src.get(x - 1, y), src.get(x + 1, y), src.get(x, y + 1)].find((c) => c !== CLEAR);
      if (n) out.set(x, y, pick(n));
    }
  return out;
}

/** Stack layers back to front, outlining each on its own. */
export function compose(w: number, h: number, layers: readonly RigLayer[]): Img {
  const out = blank(w, h);
  for (const l of layers) blit(out, l.outline ? outlineLayer(l.img, l.outline) : l.img, 0, 0);
  return out;
}

/** Mirror a joint across a vertical axis (for symmetric front-view rigs). */
export const mirrorPt = (p: Pt, axis: number): Pt => [axis * 2 - p[0], p[1]];

// ---------------------------------------------------------------------------------------------
// Additions for the campaign packs (hero references, D-059). Existing parts above are unchanged.
// ---------------------------------------------------------------------------------------------

/**
 * Polygon shaded as an upright cylinder, row by row (torsos, robes, skirts, cloaks): each row's
 * span is a half-cylinder lit from the top-left, so the light side and the shadow side band the
 * same way capsules do. `tilt` leans every normal up (negative) or down, which moves the bands.
 */
export function slab(dst: Img, pts: readonly Pt[], ramp: string, opts: { tilt?: number; thresholds?: readonly number[] } = {}): Img {
  const th = opts.thresholds ?? thresholdsFor(ramp);
  const ny = opts.tilt ?? -0.25;
  const s = Math.sqrt(1 - ny * ny);
  const mask = poly(blank(dst.w, dst.h), pts, 'x');
  for (let y = 0; y < mask.h; y++) {
    let x0 = -1;
    let x1 = -1;
    for (let x = 0; x < mask.w; x++)
      if (mask.filled(x, y)) {
        if (x0 < 0) x0 = x;
        x1 = x;
      }
    if (x0 < 0) continue;
    const mid = (x0 + x1 + 1) / 2;
    const half = (x1 - x0 + 1) / 2;
    for (let x = x0; x <= x1; x++) {
      if (!mask.filled(x, y)) continue;
      const nx = Math.max(-1, Math.min(1, (x + 0.5 - mid) / half));
      const nz = Math.sqrt(Math.max(0, 1 - nx * nx));
      dst.set(x, y, band(nx * s * LIGHT[0] + ny * LIGHT[1] + nz * s * LIGHT[2], ramp, th));
    }
  }
  return dst;
}

/** Mirror a stamp left-right, carrying its pivot (the right-side twin of a left-side part). */
export function flipStamp(s: Stamp): Stamp {
  const out = blank(s.img.w, s.img.h);
  for (let y = 0; y < s.img.h; y++) for (let x = 0; x < s.img.w; x++) out.set(s.img.w - 1 - x, y, s.img.get(x, y));
  return { img: out, px: s.img.w - 1 - s.px, py: s.py };
}

/** A full-frame layer drawn by `draw` and outlined on its own when composed. */
export function rigLayer(w: number, h: number, outline: RigLayer['outline'], draw: (l: Img) => void): RigLayer {
  const l = blank(w, h);
  draw(l);
  return { img: l, outline };
}

/**
 * Feathered wing (angels, birds, griffons): the arm bone root -> wrist, the hand to the first tip,
 * and a fan of feathers to the remaining tips (listed from the wrist outward, ending near the
 * root). Filled like the bat wing, but the trailing edge is notched between feathers instead of
 * scalloped, a line runs down each feather, and the fill bands by distance from the leading edge:
 * `cols.covert` (the small feathers along the arm), `cols.mid`, then `cols.flight` (the long
 * outer feathers), with `cols.line` between feathers and `cols.edge` on the leading edge.
 * `cols.bands` sets the two band distances in pixels (default 2.6 and 6.5).
 */
export function featherWing(
  dst: Img,
  root: Pt,
  wrist: Pt,
  tips: readonly Pt[],
  cols: { edge: string; covert: string; mid: string; flight: string; line: string; bands?: readonly [number, number] },
): Img {
  const [covertD, midD] = cols.bands ?? [2.6, 6.5];
  const w = blank(dst.w, dst.h);
  poly(w, [root, wrist, ...tips], cols.flight);
  // small notches between neighbouring feather tips
  for (let i = 0; i + 1 < tips.length; i++) {
    const [a, b] = [tips[i], tips[i + 1]];
    const mx = (a[0] + b[0]) / 2;
    const my = (a[1] + b[1]) / 2;
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const ox = mx - wrist[0];
    const oy = my - wrist[1];
    const ol = Math.hypot(ox, oy) || 1;
    const r = len * 0.34;
    const cx = mx + (ox / ol) * r * 0.5;
    const cy = my + (oy / ol) * r * 0.5;
    for (let y = 0; y < w.h; y++) for (let x = 0; x < w.w; x++) if (Math.hypot(x + 0.5 - cx, y + 0.5 - cy) < r) w.set(x, y, CLEAR);
  }
  // bands by distance from the leading edge (root -> wrist -> first tip)
  const seg = (px: number, py: number, a: Pt, b: Pt) => {
    const vx = b[0] - a[0];
    const vy = b[1] - a[1];
    const t = Math.max(0, Math.min(1, ((px - a[0]) * vx + (py - a[1]) * vy) / (vx * vx + vy * vy || 1)));
    return Math.hypot(px - a[0] - vx * t, py - a[1] - vy * t);
  };
  for (let y = 0; y < w.h; y++)
    for (let x = 0; x < w.w; x++) {
      if (!w.filled(x, y)) continue;
      const d = Math.min(seg(x + 0.5, y + 0.5, root, wrist), seg(x + 0.5, y + 0.5, wrist, tips[0]));
      w.set(x, y, d < covertD ? cols.covert : d < midD ? cols.mid : cols.flight);
    }
  // a line down each feather, from the arm to the notch beside its tip
  const n = tips.length;
  for (let i = 1; i < n; i++) {
    const t = 1 - i / (n - 1);
    const base: Pt = [root[0] + (wrist[0] - root[0]) * t, root[1] + (wrist[1] - root[1]) * t];
    const end: Pt = [(tips[i - 1][0] + tips[i][0]) / 2, (tips[i - 1][1] + tips[i][1]) / 2];
    const start: Pt = [base[0] + (end[0] - base[0]) * 0.42, base[1] + (end[1] - base[1]) * 0.42];
    const steps = Math.ceil(Math.hypot(end[0] - start[0], end[1] - start[1]) * 2);
    for (let k = 0; k <= steps; k++) {
      const x = Math.floor(start[0] + ((end[0] - start[0]) * k) / steps);
      const y = Math.floor(start[1] + ((end[1] - start[1]) * k) / steps);
      if (w.filled(x, y)) w.set(x, y, cols.line);
    }
  }
  line(w, root, wrist, cols.edge, 2);
  line(w, wrist, tips[0], cols.edge, 1);
  blit(dst, w, 0, 0);
  return dst;
}
