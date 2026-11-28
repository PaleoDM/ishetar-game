import Phaser from 'phaser';
import { Canvas, Img, addSheet, blank, img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import defenders from './sprites/title-defenders.json';
import { compose, poly, type Pt } from '../../../src/art/rig';
import { TitleKey } from './keys';
import { MAPLE_PAL, mapleBackdrop, mapleLeaves, mapleShimmer } from './maple';

/**
 * THE TITLE ART (D-080, D-081, D-085), drawn by code like everything else:
 *   title-logo        the "ISHETAR" wordmark, gold chrome with an extruded edge, over a star flourish
 *   title-backdrop    the user's own "Defenders of Ishetar" art, fitted to 256x224 (sprites/title-defenders.json, D-134)
 *   maple-backdrop    the great maple over its lily pond (maple.ts), "under the maple" (approved, round 1): the opening's picture (D-138)
 *   maple-leaves      falling leaves: a 256x224 layer that wraps both ways (scroll it down and left)
 *   maple-shimmer     the water shimmer and the waterfall: two frames, swapped about every 400 ms
 * Wiring the motion into TitleScene is the front-door item Q-11.
 * The backdrop is one full 256x224 frame, so a scene can show it as a plain image; the motion layers
 * are extra and the picture is complete without them. (The sea-star monument is retired, D-085.)
 */
const W = 256;
const H = 224;

// ============================================================================ the logo

export const LOGO_PAL: Palette = {
  o: 0x101030, // outline
  x: 0x502810, // extruded edge
  X: 0x804018,
  y: 0x683018,
  Y: 0xa86820,
  z: 0xe8b030,
  Z: 0xf8e888,
  W: 0xf8f8f0,
};
const CAP = 22;

type Glyph = { w: number; mask: Img };
function glyph(w: number, draw: (m: Img, r: (x: number, y: number, w: number, h: number) => void) => void): Glyph {
  const mask = blank(w, CAP);
  const r = (x: number, y: number, rw: number, rh: number) => {
    for (let yy = y; yy < y + rh; yy++) for (let xx = x; xx < x + rw; xx++) mask.set(xx, yy, '#');
  };
  draw(mask, r);
  return { w, mask };
}
const clear = (m: Img, pts: readonly Pt[]) => {
  const hole = poly(blank(m.w, m.h), pts, '#');
  for (let i = 0; i < m.px.length; i++) if (hole.px[i] === '#') m.px[i] = '.';
};

const GLYPHS: Record<string, Glyph> = {
  I: glyph(10, (_, r) => {
    r(3, 0, 4, CAP);
    r(0, 0, 10, 2);
    r(0, 20, 10, 2);
    r(1, 2, 8, 1);
    r(1, 19, 8, 1);
  }),
  S: {
    w: 17,
    mask: img(`
      ......#######....
      ...############..
      ..#####....######
      .#####.......####
      .####.........###
      .####..........##
      .#####...........
      ..#######........
      ...###########...
      .....###########.
      ........#########
      ............#####
      .............####
      ..............###
      ##............###
      ###...........###
      ####.........####
      #####.......####.
      .######....#####.
      ..#############..
      ....#########....
      .................
    `),
  },
  H: glyph(21, (_, r) => {
    r(3, 0, 4, CAP);
    r(14, 0, 4, CAP);
    for (const x of [0, 11]) {
      r(x, 0, 10, 2);
      r(x, 20, 10, 2);
      r(x + 1, 2, 8, 1);
      r(x + 1, 19, 8, 1);
    }
    r(7, 10, 7, 3);
  }),
  E: glyph(17, (_, r) => {
    r(3, 0, 4, CAP);
    r(0, 0, 17, 3);
    r(14, 0, 3, 6);
    r(7, 10, 6, 3);
    r(11, 8, 2, 7);
    r(0, 19, 17, 3);
    r(14, 16, 3, 6);
    r(1, 3, 8, 1);
    r(1, 18, 8, 1);
  }),
  T: glyph(20, (_, r) => {
    r(0, 0, 20, 3);
    r(0, 0, 3, 6);
    r(17, 0, 3, 6);
    r(8, 0, 4, CAP);
    r(5, 20, 10, 2);
    r(6, 19, 8, 1);
  }),
  A: glyph(22, (m, r) => {
    poly(m, [[8, 0], [14, 0], [21.6, 20], [0.4, 20]], '#');
    clear(m, [[11, 5.5], [14.2, 12], [7.8, 12]]);
    clear(m, [[7.2, 15], [14.8, 15], [16.8, 20.5], [5.2, 20.5]]);
    r(0, 20, 8, 2);
    r(14, 20, 8, 2);
  }),
  R: glyph(19, (m, r) => {
    r(3, 0, 4, CAP);
    r(0, 0, 12, 3);
    r(3, 10, 9, 3);
    for (let y = 0; y < 13; y++)
      for (let x = 9; x < 19; x++) {
        const o = ((x + 0.5 - 11) / 7) ** 2 + ((y + 0.5 - 6.5) / 6.5) ** 2;
        const i = ((x + 0.5 - 11) / 3) ** 2 + ((y + 0.5 - 6.5) / 3.3) ** 2;
        if (o <= 1 && i > 1) m.set(x, y, '#');
      }
    poly(m, [[9, 12], [13.6, 12], [19, 20], [14.4, 20]], '#');
    r(0, 20, 10, 2);
    r(13, 20, 6, 2);
  }),
};

/** Gold chrome by row: bright top, a dark horizon line, a reflected band, dark at the foot. */
const CHROME = 'ZZZzzzzzzYYyZZzzzzYYYY';

function wordmark(text: string, spacing = 3): Img {
  const width = [...text].reduce((w, ch) => w + GLYPHS[ch].w, 0) + spacing * (text.length - 1);
  const mask = blank(width, CAP);
  let x = 0;
  for (const ch of text) {
    const g = GLYPHS[ch];
    for (let y = 0; y < CAP; y++) for (let gx = 0; gx < g.w; gx++) if (g.mask.get(gx, y) === '#') mask.set(x + gx, y, '#');
    x += g.w + spacing;
  }
  return mask;
}

/** A five-armed sea star (the monument's motif), filled with `c`. */
function seaStar(m: Img, cx: number, cy: number, r: number, inner: number, c: string, turn = 0): void {
  const pts: Pt[] = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + turn + (i * Math.PI) / 5;
    const rr = i % 2 ? inner : r;
    pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]);
  }
  poly(m, pts, c);
}

export function logoImg(): Img {
  const mask = wordmark('ISHETAR');
  const EXT = 3; // the extruded edge's depth
  const pad = 3;
  const w = mask.w + pad * 2;
  const h = CAP + EXT + pad * 2 + 13;
  const face = blank(w, h);
  const ext = blank(w, h);
  for (let y = 0; y < CAP; y++)
    for (let x = 0; x < mask.w; x++) {
      if (mask.get(x, y) !== '#') continue;
      const fx = x + pad;
      const fy = y + pad;
      let c = CHROME[y];
      if (mask.get(x, y - 1) !== '#') c = 'W';
      else if (mask.get(x - 1, y) !== '#' && c !== 'y') c = 'Z';
      else if (mask.get(x + 1, y) !== '#' || mask.get(x, y + 1) !== '#') c = 'Y';
      face.set(fx, fy, c);
      for (let d = 1; d <= EXT; d++) ext.set(fx, fy + d, d === 1 ? 'X' : 'x');
    }
  // the flourish: a rule with a sea star at its centre
  const fy = pad + CAP + EXT + 6;
  const cx = Math.floor(w / 2);
  const rule = blank(w, h);
  for (let x = pad + 8; x < w - pad - 8; x++) if (Math.abs(x + 0.5 - cx) > 9) rule.set(x, fy, x % 2 ? 'z' : 'Y');
  for (const side of [-1, 1]) {
    rule.set(cx + side * 9, fy, 'Z');
    rule.set(pad + 7 + (side > 0 ? w - 2 * pad - 15 : 0), fy, 'Z');
  }
  seaStar(rule, cx + 0.5, fy + 0.5, 6.5, 2.7, 'z');
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (rule.get(x, y) === 'z' && rule.get(x, y - 1) === '.' && y < fy) rule.set(x, y, 'Z');
  rule.set(cx, fy, 'Y');
  const out = compose(w, h, [
    { img: ext, outline: null },
    { img: rule, outline: 'o' },
    { img: face, outline: null },
  ]);
  // one outline round the face and its extrusion together
  const solid = blank(w, h);
  for (let i = 0; i < out.px.length; i++) if (ext.px[i] !== '.' || face.px[i] !== '.') solid.px[i] = '#';
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++)
      if (!solid.filled(x, y) && (solid.filled(x - 1, y) || solid.filled(x + 1, y) || solid.filled(x, y - 1) || solid.filled(x, y + 1))) out.set(x, y, 'o');
  // a glint on the I and the T
  for (const [gx, gy] of [[pad + 1, pad], [pad + 2, pad - 1]] as Pt[]) out.set(gx, gy, 'W');
  return out;
}

// ============================================================================ the backdrop (maple.ts)

/** Paint an index image with the maple palette into a canvas the size of the screen. */
function mapleCanvas(im: Img, frames = 1, draw?: (c: Canvas) => void): Canvas {
  const c = new Canvas(W * frames, H);
  if (draw) draw(c);
  else c.put(im, MAPLE_PAL, 0, 0, 'maple');
  return c;
}

export function generateTitleArt(scene: Phaser.Scene): void {
  const logo = logoImg();
  const lc = new Canvas(logo.w, logo.h);
  lc.put(logo, LOGO_PAL, 0, 0, TitleKey.logo);
  addSheet(scene, TitleKey.logo, lc, logo.w, logo.h, 1);
  // The title is the user's own art (D-134), exported by tools/art-title/export.py; the maple moved to the opening (D-138).
  const dp: Palette = Object.fromEntries(Object.entries(defenders.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));
  sheetFromFrames(scene, TitleKey.backdrop, [new Img(W, H, [...defenders.rows.join('')])], dp, W, H);
  addSheet(scene, TitleKey.maple, mapleCanvas(mapleBackdrop()), W, H, 1);
  addSheet(scene, TitleKey.leaves, mapleCanvas(mapleLeaves()), W, H, 1);
  addSheet(scene, TitleKey.shimmer, mapleCanvas(blank(1, 1), 2, (c) => {
    c.put(mapleShimmer(0), MAPLE_PAL, 0, 0, TitleKey.shimmer);
    c.put(mapleShimmer(1), MAPLE_PAL, W, 0, TitleKey.shimmer);
  }), W, H, 2);
}
