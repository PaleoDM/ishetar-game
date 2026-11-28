import Phaser from 'phaser';
import { bands, haze, ridge } from '../../../src/art/paint';
import { Canvas, Img, addSheet, bayer, blank, img, rng, type Palette } from '../../../src/art/pixel';
import { blob, capsule, chain, compose, line, poly, rigLayer, type Pt } from '../../../src/art/rig';
import { TitleKey } from './keys';

/**
 * THE TITLE ART (D-080, D-081), drawn by code like everything else:
 *   title-logo      the "ISHETAR" wordmark, gold chrome with an extruded edge, over a sea-star flourish
 *   title-backdrop  the opening image (storyboard I1): the granite monument of five heroes locked
 *                   against a sea star, high on the misty cliffs at dawn, young Ishetar on the beach below
 *   title-mist      an optional drifting mist layer (256 wide, wraps) for light motion over the backdrop
 * The backdrop is one full 256x224 frame, so a scene can show it as a plain image; the mist layer
 * is extra and the picture is complete without it.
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

// ============================================================================ the backdrop

const SKY = [0x101838, 0x182048, 0x282858, 0x403068, 0x604070, 0x905070, 0xc06870, 0xe89070, 0xf8c088];
const SEA = { deep: 0x182048, mid: 0x203060, lit: 0x384878, glint: 0xf8c888, glint2: 0xf8e8b0, foam: 0xc8c0d0 };
/** Granite for the cliffs and the monument (cool shadows, the dawn on the lit edges), and the cliff-top turf. */
const STONE_PAL: Palette = {
  K: 0x100820,
  a: 0x282038,
  b: 0x403850,
  c: 0x605068,
  d: 0x887888,
  e: 0xc0a8a0, // lit by the dawn
  g: 0x182818,
  G: 0x284030,
  h: 0x486838,
};
const TOWN = { wall: 0x504048, wallLit: 0x806868, roof: 0x682828, roofLit: 0x983830, window: 0xf8d060, tower: 0xc8c0c0, towerShade: 0x787080, band: 0x983038, lamp: 0xf8f0a0 };
const SAND = [0x403848, 0x584858, 0x705860];
const MIST = { body: 0x887898, top: 0xb8a8c0 };
const HORIZON = 118;
const SUN_X = 40;

/** Where a sea-star arm ends: `turn` is the whole star's rotation, `curl` bends each arm a little. */
function armPts(c: Pt, angle: number, len: number, curl: number): Pt[] {
  const pts: Pt[] = [];
  for (let k = 0; k <= 4; k++) {
    const t = k / 4;
    const a = angle + curl * t * t;
    pts.push([c[0] + Math.cos(a) * len * t, c[1] + Math.sin(a) * len * t]);
  }
  return pts;
}

/**
 * The monument: a granite sea star, rearing, with five heroes locked against it on a plinth. Built
 * from the rig like the sprites: the star's arms are tapering chains round a central blob, and each
 * hero is a torso, a head, two legs and two arms on joints, holding spears and a sword up into it.
 */
function monument(): Img {
  const S = 88;
  const ramp = 'bcde';
  const C: Pt = [44, 30];
  const arms = [-82, -10, 62, 134, 206].map((deg, i) => armPts(C, (deg * Math.PI) / 180, 27, i % 2 ? 0.22 : -0.18));
  const PLINTH = 76;
  const figure = (l: Img, x: number, lean: number, hands: [Pt, Pt], weapon?: [Pt, Pt]) => {
    const hip: Pt = [x + lean, PLINTH - 9];
    const neck: Pt = [x + lean * 1.6, PLINTH - 17];
    for (const side of [-1, 1]) capsule(l, [hip[0] + side * 1.2, hip[1]], [x + side * 4, PLINTH - 0.5], 1.9, 1.4, ramp);
    capsule(l, hip, neck, 3.1, 2.9, ramp);
    blob(l, [{ cx: neck[0] + lean * 0.4, cy: neck[1] - 3, rx: 2.5, ry: 2.6 }], ramp);
    capsule(l, [neck[0] - 2.2, neck[1] + 1], hands[0], 1.4, 1.1, ramp);
    capsule(l, [neck[0] + 2.2, neck[1] + 1], hands[1], 1.4, 1.1, ramp);
    if (weapon) line(l, weapon[0], weapon[1], 'd', 1);
  };
  return compose(S, S, [
    rigLayer(S, S, 'K', (l) => {
      for (const a of arms) chain(l, a, 7.2, 2, ramp);
      blob(l, [{ cx: C[0], cy: C[1], rx: 10, ry: 9.5 }], ramp);
      // the hide: a knobbly ridge down every arm, a ring of knobs round the centre
      for (const a of arms)
        for (let k = 1; k < a.length; k++) {
          const [x, y] = a[k];
          const px = Math.round(x);
          const py = Math.round(y);
          if (l.filled(px, py)) l.set(px, py, k % 2 ? 'e' : 'c');
        }
      for (let k = 0; k < 10; k++) {
        const a = (k / 10) * Math.PI * 2;
        const px = Math.round(C[0] + Math.cos(a) * 4.5);
        const py = Math.round(C[1] + Math.sin(a) * 4.5);
        if (l.filled(px, py)) l.set(px, py, a > Math.PI * 0.75 && a < Math.PI * 1.75 ? 'e' : 'c');
      }
    }),
    rigLayer(S, S, 'K', (l) => {
      poly(l, [[10, PLINTH], [78, PLINTH], [80, S], [8, S]], 'c');
      for (let x = 9; x <= 79; x++) l.set(x, PLINTH, 'e');
      for (let y = PLINTH + 1; y < S; y++) for (let x = 64; x <= 80; x++) if (l.filled(x, y)) l.set(x, y, 'b');
      for (let x = 12; x <= 76; x += 8) for (let y = PLINTH + 2; y < S; y++) if (l.get(x, y) === 'c') l.set(x, y, 'b');
    }),
    rigLayer(S, S, 'K', (l) => {
      figure(l, 13, 1.5, [[18, 50], [20, 52]], [[15, 58], [29, 26]]);
      figure(l, 27, 0.5, [[24, 52], [28, 51]]);
      figure(l, 43, 0, [[41, 52], [46, 52]], [[43.5, 54], [43.5, 37]]);
      figure(l, 58, -0.5, [[56, 55], [60, 54]]);
      figure(l, 74, -1.5, [[69, 51], [67, 52]], [[72, 57], [59, 28]]);
    }),
  ]);
}

/** The cliffs: a headland rising from the left, its sheer face dropping to the beach on the right. */
function cliffs(): Img {
  const top = ridge(5, 9);
  const face = ridge(11, 5);
  const m = blank(W, H);
  const edge = (x: number) => (x < 46 ? 166 - x * 0.36 + top(x) * 4 : 149 + top(x) * 3);
  const faceX = (y: number) => 156 + Math.max(0, (y - 150) * 0.22) + face(y * 1.3) * 6;
  for (let y = 0; y < 208; y++) for (let x = 0; x < W; x++) if (y >= edge(x) && x <= faceX(y)) m.set(x, y, 'c');
  const out = m.clone();
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      if (!m.filled(x, y)) continue;
      let depth = 0;
      while (depth < 8 && m.filled(x, y - depth - 1)) depth++;
      const toFace = faceX(y) - x;
      let c: string;
      if (depth === 0) c = 'h';
      else if (depth < 3) c = (x * 3 + y) % 4 ? 'G' : 'h';
      else if (depth < 4) c = 'g';
      else if (toFace < 1.5) c = 'a';
      else if (toFace < 10) c = bayer(x, y) < (10 - toFace) / 10 ? 'a' : 'b';
      else {
        const strata = Math.floor((y + top(x * 0.6) * 7) / 6) % 3;
        c = strata === 1 ? 'c' : 'b';
        if (depth < 8 && x < 120) c = 'd';
        if ((x * 7 + Math.floor(y / 3)) % 29 === 0) c = 'a';
      }
      out.set(x, y, c);
    }
  return out;
}

/** A fog bank: a flat band with a wavy, lighter top and a dithered foot (SNES clouds, not noise). */
function fogBank(c: Canvas, x0: number, x1: number, top: number, thick: number, seed: number): void {
  const n = ridge(seed, 7);
  const n2 = ridge(seed + 1, 11);
  for (let x = x0; x < x1; x++) {
    const t = Math.round(top + (n(x) - 0.5) * 6);
    const b = Math.round(t + thick + (n2(x) - 0.5) * 5);
    for (let y = t; y < b + 3; y++) {
      if (y >= b && bayer(x, y) > (b + 3 - y) / 4) continue;
      c.pixel(x, y, y === t || (y === t + 1 && bayer(x, y) < 0.5) ? MIST.top : MIST.body);
    }
  }
}

function backdropCanvas(): Canvas {
  const c = new Canvas(W, H);
  // sky: night still overhead, dawn on the horizon
  bands(c, 0, W, [0, 22, 40, 56, 70, 82, 94, 104, 112, HORIZON], SKY);
  const r = rng(23);
  for (let i = 0; i < 70; i++) {
    const x = Math.floor(r() * W);
    const y = Math.floor(r() * r() * 70);
    c.pixel(x, y, y < 30 && r() < 0.3 ? 0xf8f8f8 : 0xa8a8d0);
  }
  // far headlands on the horizon, hazy, to the east of the town
  const far = ridge(31, 14);
  for (let x = 168; x < W; x++) {
    const hgt = Math.round(far(x) * 6 + (x - 168) * 0.04);
    for (let y = HORIZON - hgt; y < HORIZON; y++) c.pixel(x, y, y === HORIZON - hgt ? 0xa06878 : 0x785068);
  }
  // the low sun breaking on the horizon in the west: the light the whole scene is lit from
  for (let y = HORIZON - 8; y < HORIZON; y++)
    for (let x = SUN_X - 10; x <= SUN_X + 10; x++) {
      const d = Math.hypot(x + 0.5 - SUN_X, (y + 0.5 - HORIZON) * 1.15);
      if (d < 9) c.pixel(x, y, d < 6.5 ? 0xf8f0c8 : 0xf8d898);
    }
  // the sea, and the sun's road: short level dashes widening toward us
  bands(c, 0, W, [HORIZON, 124, 136, 160, 192], [SEA.lit, SEA.mid, SEA.mid, SEA.deep], 3);
  const g = rng(7);
  for (let y = HORIZON + 1; y < 160; y += 2) {
    const spread = 4 + (y - HORIZON) * 0.7;
    for (let k = 0; k < 3; k++) {
      const x = Math.round(SUN_X + (g() - 0.5) * 2 * spread);
      const len = 2 + Math.floor(g() * 4);
      for (let dx = 0; dx < len; dx++) c.pixel(x + dx, y, k ? SEA.glint : SEA.glint2);
    }
  }
  for (let y = HORIZON + 4; y < 192; y += 3) for (let x = (y * 17) % 23; x < W; x += 21 + (y % 9)) for (let dx = 0; dx < 3; dx++) c.pixel(x + dx, y, SEA.lit);
  // surf and the beach
  for (let y = 192; y < H; y++) for (let x = 0; x < W; x++) c.pixel(x, y, y < 195 ? (bayer(x, y) < 0.5 ? SEA.foam : SEA.lit) : SAND[Math.min(2, Math.floor((y - 195) / 9))]);
  // young Ishetar on the beach, in the cliff's shadow: roofs and lit windows; the lighthouse on its point
  const houses: [number, number, number][] = [[170, 200, 9], [182, 203, 8], [193, 199, 10], [205, 204, 7], [214, 201, 9], [165, 209, 8], [177, 211, 9], [190, 209, 8], [202, 212, 9], [216, 210, 7]];
  for (const [hx, hy, hw] of houses) {
    for (let y = hy; y < hy + 6; y++) for (let x = hx; x < hx + hw; x++) c.pixel(x, y, x < hx + 2 ? TOWN.wallLit : TOWN.wall);
    for (let k = 0; k < 4; k++) for (let x = hx - 1 + k; x < hx + hw + 1 - k; x++) c.pixel(x, hy - 1 - k, x < hx + 3 ? TOWN.roofLit : TOWN.roof);
    c.pixel(hx + 2, hy + 2, TOWN.window);
    if (hw > 8) c.pixel(hx + hw - 3, hy + 2, TOWN.window);
  }
  const LX = 240;
  for (let y = 176; y < 201; y++) {
    const half = 2 + Math.floor((y - 176) / 9);
    for (let x = LX - half; x <= LX + half; x++) c.pixel(x, y, y > 183 && y < 187 ? TOWN.band : x <= LX - half + 1 ? TOWN.tower : x >= LX + half ? TOWN.towerShade : TOWN.tower);
  }
  for (let x = LX - 3; x <= LX + 3; x++) c.pixel(x, 175, TOWN.towerShade);
  for (let y = 171; y < 175; y++) for (let x = LX - 2; x <= LX + 2; x++) c.pixel(x, y, Math.abs(x - LX) < 2 ? TOWN.lamp : TOWN.towerShade);
  for (let x = LX - 3; x <= LX + 3; x++) c.pixel(x, 170, TOWN.roof);
  for (let y = 201; y < 207; y++) for (let x = LX - 9 + (y - 201); x <= LX + 10 - (y - 201) * 0.5; x++) c.pixel(x, y, STONE_PAL.b);
  // the headland and the monument on its crown
  c.put(cliffs(), STONE_PAL, 0, 0, 'cliffs');
  c.put(monument(), STONE_PAL, 72, 66, 'monument');
  // fog banks round the cliff's foot, thinning over the beach
  fogBank(c, 0, 176, 176, 9, 3);
  fogBank(c, 0, 120, 196, 5, 13);
  fogBank(c, 150, W, 194, 2, 21);
  // dark grass framing the bottom corners
  const fg = ridge(44, 6);
  for (let x = 0; x < W; x++) {
    const t = Math.min(x, W - 1 - x);
    const top = H - Math.max(0, 22 - t * 0.35) - fg(x) * 6;
    for (let y = Math.floor(top); y < H; y++) c.pixel(x, y, y === Math.floor(top) ? 0x284030 : 0x101818);
  }
  return c;
}

/** A wrapping strip of mist for the title's light motion (scroll it slowly over the backdrop's cliffs). */
function mistCanvas(): Canvas {
  const c = new Canvas(W, 48);
  haze(c, 0xd0c0d0, { seed: 17, y0: 0, y1: 48, density: 0.32 });
  return c;
}

export function generateTitleArt(scene: Phaser.Scene): void {
  const logo = logoImg();
  const lc = new Canvas(logo.w, logo.h);
  lc.put(logo, LOGO_PAL, 0, 0, TitleKey.logo);
  addSheet(scene, TitleKey.logo, lc, logo.w, logo.h, 1);
  addSheet(scene, TitleKey.backdrop, backdropCanvas(), W, H, 1);
  addSheet(scene, TitleKey.mist, mistCanvas(), W, 48, 1);
}

