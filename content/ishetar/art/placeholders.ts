import Phaser from 'phaser';
import { BATTLE_FEET_Y, BATTLE_FRAMES, BATTLE_SPRITE_SIZE, MAP_FRAMES, MAP_SPRITE_H, MAP_SPRITE_W, PORTRAIT_H, PORTRAIT_W, type BattleFrame, type MapFrame } from '../../../src/art/keys';
import { Img, blank, blit, crop, img, mirrorH, outline, place, resample, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { capsule, compose, pin, poly, type Pt, type RigLayer, type Stamp } from '../../../src/art/rig';
import { HeroKey } from './keys';
import { HEROES } from './refs';
import { APPROVED_MAP_IDS } from './sprites';

/**
 * PLACEHOLDER HERO ART (D-092). Every Ishetar hero is drawn here as the slice's approved Wren,
 * recoloured from the hero's reference palette (refs/<hero>.ts), so the game can be built and played
 * while the real art is made. Final art replaces these by id in catalog.json: no code changes.
 *
 * PLACEHOLDER, COPIED FROM THE SLICE: the pixel data and rig below are copied verbatim from
 * content/slice/art/{mapSprites,battleRig,portraits,refs}.ts, because a campaign's pack never imports
 * another campaign's code (swap test, architecture.md section 1). They are not Ishetar designs.
 *
 * Index letters are Wren's. Per hero, a palette maps them to colours (see PLACEHOLDER_HEROES):
 *   K k ink  |  h H i hair  |  s S T skin  |  c C D E outfit  |  l L m leather  |  g G W metal
 */

// ---------------------------------------------------------------- recolour (the per-hero palettes)

/** The 32x32 placeholder face becomes a 48x64 portrait (D-098): scaled 1.5x and set on the bottom of the frame, headroom above. */
export const toPortrait = (face: Img): Img => place(resample(face, PORTRAIT_W, (face.h * PORTRAIT_W) / face.w), PORTRAIT_W, PORTRAIT_H, 0, PORTRAIT_H - (face.h * PORTRAIT_W) / face.w);

/** What a hero's colours are, taken from the reference palette: each ramp runs dark to light. */
interface Recolour {
  ink: number;
  ink2: number;
  hair: readonly [number, number, number];
  skin: readonly [number, number, number];
  outfit: readonly [number, number, number, number];
  leather: readonly [number, number, number];
  metal: readonly [number, number, number];
}

/** Wren's 16-colour battle palette (dark hair and dark leather share one), and the 18-colour map palette. */
function palettes(r: Recolour): { map: Palette; battle: Palette } {
  const battle: Palette = {
    K: r.ink,
    k: r.ink2,
    h: r.hair[0],
    l: r.hair[0],
    H: r.hair[1],
    i: r.hair[2],
    s: r.skin[0],
    S: r.skin[1],
    T: r.skin[2],
    c: r.outfit[0],
    C: r.outfit[1],
    D: r.outfit[2],
    L: r.leather[1],
    m: r.leather[2],
    g: r.metal[0],
    G: r.metal[1],
    W: r.metal[2],
  };
  const map: Palette = { ...battle, l: r.leather[0], E: r.outfit[3], g: r.metal[0] };
  return { map, battle };
}

const HERO_OUTLINE: Record<string, string> = { c: 'k', C: 'k', D: 'k', E: 'k', g: 'k', G: 'k', W: 'k', k: 'k', '*': 'K' };

// ---------------------------------------------------------------- helpers

export type Dir = 'down' | 'up' | 'right';

/** Build a 16x24 frame from a 14x22 interior (upper rows) plus a legs strip. */
function frame(upper: Img, legs: Img | null, map: Record<string, string> | string, dy = 0): Img {
  const inner = blank(14, 22);
  blit(inner, upper, 0, dy);
  if (legs) blit(inner, legs, 0, 22 - legs.h);
  const out = outline(inner, map);
  return crop(out, 0, 0, OLD_W, MAP_SPRITE_H);
}

/** The walkers are authored 16 wide; the frames are Shining Force II's 24x24 (D-097), so each is centred in one. */
const OLD_W = 16;
const toFrame = (i: Img): Img => place(i, MAP_SPRITE_W, MAP_SPRITE_H, (MAP_SPRITE_W - OLD_W) / 2, MAP_SPRITE_H - i.h);

export function assemble(dirs: Record<Dir, [Img, Img]>): Img[] {
  const by: Record<MapFrame, Img> = {
    down0: dirs.down[0],
    down1: dirs.down[1],
    up0: dirs.up[0],
    up1: dirs.up[1],
    right0: dirs.right[0],
    right1: dirs.right[1],
    left0: mirrorH(dirs.right[0]),
    left1: mirrorH(dirs.right[1]),
  };
  return MAP_FRAMES.map((f) => toFrame(by[f]));
}

// ---------------------------------------------------------------- Wren

const HERO_DOWN = img(`
  ..............
  ..............
  ....hhhhhh....
  ...hHHiiHHh...
  ..hHHiiHHHHh..
  .hHHiHHHHHHHh.
  .hHHHHHHHHHHh.
  .hHHhHHHHhHHh.
  .hHssHssHssHh.
  .hHSkSSSSkSHh.
  .hHSkSSSSkSHh.
  ..hsSSSSSSsh..
  ...cDsSSscC...
  ..cDECssCCCc..
  ..cDCmLLmCCc..
  .cDCClLLlCCCc.
  .cDCClLLlCCcc.
  .SCCcllGlcCcS.
`);
const HERO_DOWN_LEGS_A = img(`
  ..ccclLLlccg..
  ....Ll..Ll....
  ...lLl..lLl...
  ...lll........
`);
const HERO_UP = img(`
  ..............
  ..............
  ....hhhhhh....
  ...hHHiiHHh...
  ..hHHiiHHHHh..
  .hHHiHHHHHHHh.
  .hHHHHHhHHHHh.
  .hHhHHHhHHhHh.
  .hHhHHhHHHhHh.
  .hHhHHhHHHhHh.
  .hhHhHhHHhHhh.
  ..hhHhHhHhhh..
  ...cDhhhhCc...
  ..cDECCCCCCc..
  ..cDDCCcCCCc..
  .cDCCCCcCCCCc.
  .cDCCCcCCcCcc.
  .SCCCCcCCcCcS.
`);
const HERO_UP_LEGS_A = img(`
  ..ccccccccccc.
  ....Ll..Ll....
  ...lLl..lLl...
  ...lll........
`);
// Side view (facing right), built from parts at fixed places on the 14x22 skeleton:
// head at the top, torso + near arm under it, the cloak hanging from the back of the hood down
// past the knees BEHIND the legs (so it reads as a cloak, not a hump), and the legs.
const R_HEAD = img(`
  ...hhhhhh.....
  ..hHHiiHHh....
  .hHHiiHHHHh...
  .hHiHHHHHHHh..
  hHHHHHHHHHHHh.
  hHHHHHHHhHHHHh
  hHHHHHhssHssS.
  hHHHHhSSSSkSS.
  hhHHHhSSSSkSS.
  .hhHHhsSSSSSs.
`);
const R_TORSO = {
  // near arm swung forward / back for the 2-step walk
  fwd: img(`
    ....cCcsSSs...
    ...cDDCLLLl...
    ...cDCCLLLL...
    ...cCCDCLLL...
    ....cCCmSSL...
    ....lLlllGl...
  `),
  back: img(`
    ....cCcsSSs...
    ...cDDCLLLl...
    ...cDCCLLLL...
    ..SCDCCLLLL...
    ..SmCcLLLLl...
    ....lLlllGl...
  `),
};
const R_CLOAK = {
  stride: img(`
    ..cc..........
    .cDC..........
    .cDC..........
    cDDC..........
    cDCC..........
    cDCCc.........
    cDCCc.........
    cDCCc.........
    .cDCc.........
    ..cc..........
  `),
  pass: img(`
    ..cc..........
    .cDC..........
    .cDC..........
    .cDCC.........
    cDDCC.........
    cDCCC.........
    cDCCc.........
    .cDCc.........
    .cDCc.........
    ..ccc.........
  `),
};
const R_LEGS = {
  stride: img(`
    ....lLlLl.g...
    ...lLl..lLl...
    ..lLl....lLl..
    ..lll....llll.
  `),
  pass: img(`
    ....lLlLl.g...
    .....lLLl.....
    .....lLLl.....
    .....lllll....
  `),
};

function heroSide(step: 0 | 1): Img {
  const inner = blank(14, 22);
  blit(inner, step ? R_CLOAK.pass : R_CLOAK.stride, 0, 12);
  blit(inner, step ? R_LEGS.pass : R_LEGS.stride, 0, 18);
  blit(inner, step ? R_TORSO.back : R_TORSO.fwd, 0, 12);
  blit(inner, R_HEAD, 0, 2);
  return crop(outline(inner, HERO_OUTLINE), 0, 0, OLD_W, MAP_SPRITE_H);
}

function hero(): Img[] {
  const m = HERO_OUTLINE;
  const legsB = (a: Img) => mirrorH(a);
  return assemble({
    down: [frame(HERO_DOWN, HERO_DOWN_LEGS_A, m), frame(HERO_DOWN, legsB(HERO_DOWN_LEGS_A), m)],
    up: [frame(HERO_UP, HERO_UP_LEGS_A, m), frame(HERO_UP, legsB(HERO_UP_LEGS_A), m)],
    right: [heroSide(0), heroSide(1)],
  });
}

// ---------------------------------------------------------------- Wren, battle (3/4 facing right)

/** The rig draws on its old 64x64 canvas (feet on row 60); each finished frame is padded into the 96x96 frame (D-097). */
export const S = 64;
export const toBattleFrame = (i: Img): Img => place(i, BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE, (BATTLE_SPRITE_SIZE - S) / 2, BATTLE_FEET_Y - 60);
export type V = [number, number];
export const add = (p: Pt, d: Pt): V => [p[0] + d[0], p[1] + d[1]];
export const st = (src: string, px: number, py: number): Stamp => ({ img: img(src), px, py });
export const layer = (outline: RigLayer['outline'], draw: (l: Img) => void): RigLayer => {
  const l = blank(S, S);
  draw(l);
  return { img: l, outline };
};

/** Two-bone IK. bend +1 puts the middle joint to the left of a downward limb, -1 to the right. */
export function ik(s: Pt, t: Pt, a: number, b: number, bend: 1 | -1): { mid: V; end: V } {
  const dx = t[0] - s[0];
  const dy = t[1] - s[1];
  const d0 = Math.hypot(dx, dy) || 0.001;
  const ux = dx / d0;
  const uy = dy / d0;
  const d = Math.min(Math.max(d0, Math.abs(a - b) + 0.5), a + b - 0.05);
  const cosA = (a * a + d * d - b * b) / (2 * a * d);
  const A = Math.acos(Math.max(-1, Math.min(1, cosA))) * bend;
  const ca = Math.cos(A);
  const sa = Math.sin(A);
  return { mid: [s[0] + a * (ux * ca - uy * sa), s[1] + a * (ux * sa + uy * ca)], end: [s[0] + ux * d, s[1] + uy * d] };
}

const WJ = {
  shoulderNear: [-5.5, 4] as Pt,
  shoulderFar: [5, 4.5] as Pt,
  hipNear: [-2.5, 17.5] as Pt,
  hipFar: [2.5, 17.5] as Pt,
  capeRoot: [-5, 2] as Pt,
};
const H_OUT: Record<string, string> = { c: 'k', C: 'k', D: 'k', g: 'k', G: 'k', W: 'k', k: 'k', '*': 'K' };
const H_FIST = st(
  `
  .sSS.
  sSSTs
  sSSSs
  .sss.
`,
  2,
  0,
);

const W_ARM = { upper: 7, lower: 6 };
const W_LEG = { thigh: 7.5, shin: 7 };

const W_HEAD = st(
  `
  ....hh..hh......
  ..hhiHhhHihh....
  .hHHiiHHHiHHh...
  hHHiiHHHiHHHHh..
  hHiHHHHiHHHHHHh.
  hHHHHHHHHHHHHHh.
  hHHHHhHHHHHhHHHh
  hHHHhHsHHHsHHhHh
  hHHhsSsSSSsSShh.
  hHhsSkkSSSSkkSs.
  hHhsSWDSSSDkSSs.
  hhhsSkkSSSSkkSS.
  .hhsSSSSSSSsSSS.
  .hhssSSSSSSSSs..
  ..hhsSSSSKKSSs..
  ...hhsSSSSSSs...
  .......ssss.....
`,
  8,
  16,
);
const W_HEAD_HURT = st(
  `
  ....hh..hh......
  ..hhiHhhHihh....
  .hHHiiHHHiHHh...
  hHHiiHHHiHHHHh..
  hHiHHHHiHHHHHHh.
  hHHHHHHHHHHHHHh.
  hHHHHhHHHHHhHHHh
  hHHHhHsHHHsHHhHh
  hHHhsSsSSSsSShh.
  hHhsSkSSSSSkSSs.
  hHhsSSkSSSkSSSs.
  hhhsSkSSSSSkSSS.
  .hhsSSSSSSSsSSS.
  .hhssSSSShKSSs..
  ..hhsSSSShKSSs..
  ...hhsSSSSSSs...
  .......ssss.....
`,
  8,
  16,
);
const W_COWL = st(
  `
  ...cCCDDCc........
  .cCDDDCCCCc.......
  cCDDCCCCCCcsssc...
  cDDCCCCCCCcssccCc.
  cDCCCCCCCCCccCCCCc
  cCCCCCCCCCCCCCCCCc
  ccCCcCCCCCCCcCCCcc
  .cccccccccccccccc.
`,
  12,
  2,
);
const W_TORSO = (() => {
  const t = st(
    `
    ......ssss....
    ....LLssssL...
    ...mLLLssLLLl.
    ..mmLLLLLLLLl.
    ..mLLLLLLLLLl.
    ..mLLLLLLlLLl.
    ..mLLLLLLlLLl.
    ..LLLLLLLlLLl.
    ..LLLLLLLlLLl.
    ..lLLLLLLlLll.
    ...lLLLLLlLl..
    ...llLLLLLLl..
    ..lLLLLLLLLLl.
    ..lllllllGWll.
    ..lLmLlLLLlLl.
    ..lLLLlLLLlLl.
    ..lLLllLLLlll.
    ...ll..lll.l..
  `,
    7,
    0,
  );
  // baldric: from the far (left) shoulder down across the chest to the near hip, with a stud
  for (let i = 0; i <= 10; i++) {
    const x = 12 - i;
    const y = 2 + i;
    if (t.img.filled(x, y)) t.img.set(x, y, 'l');
    if (t.img.filled(x - 1, y)) t.img.set(x - 1, y, 'm');
  }
  t.img.set(7, 7, 'G');
  t.img.set(6, 7, 'W');
  return t;
})();
const W_BOOT = st(
  `
  .lLLml..
  lLLLmLl.
  lLmmLLLl
  llllllll
`,
  3,
  0,
);
const W_FIST: Stamp = { ...H_FIST, py: 1 };
const W_PALM_UP = st(
  `
  S.S.S
  SSSSS
  sSSSs
  .sSs.
`,
  2,
  3,
);
const W_PALM_FWD = st(
  `
  ...S
  .SSS
  sSSs
  .SSS
  ...S
`,
  0,
  2,
);
const W_SPARK = st(
  `
  ..W..
  ..W..
  WWWWW
  ..W..
  ..W..
`,
  2,
  2,
);

/** The short blade along one of the 8 clean directions, grip at `grip`. */
function sword(l: Img, grip: Pt, dir: Pt, len = 13) {
  const [dx, dy] = dir;
  const g: V = [Math.round(grip[0]), Math.round(grip[1])];
  const P = (i: number, o: Pt = [0, 0]): V => [g[0] + dx * i + o[0], g[1] + dy * i + o[1]];
  const set = (p: V, c: string) => l.set(p[0], p[1], c);
  // the two sides of the blade: for diagonals use the axis neighbours so the blade stays solid
  let sideA: Pt;
  let sideB: Pt;
  if (dx !== 0 && dy !== 0) {
    sideA = [dx, 0];
    sideB = [0, dy];
  } else {
    sideA = [-dy, dx];
    sideB = [dy, -dx];
  }
  const litFirst = sideA[1] < sideB[1] || (sideA[1] === sideB[1] && sideA[0] < sideB[0]);
  const lit = litFirst ? sideA : sideB;
  const dark = litFirst ? sideB : sideA;
  set(P(-2), 'm');
  set(P(-1), 'l');
  set(P(0), 'L');
  const perp: Pt = dx !== 0 && dy !== 0 ? [dx, -dy] : [-dy, dx];
  for (let k = -2; k <= 2; k++) set([g[0] + dx + perp[0] * k, g[1] + dy + perp[1] * k], 'g');
  for (let i = 2; i < len; i++) {
    set(P(i), i === len - 1 ? 'W' : 'G');
    if (i < len - 1) {
      set(P(i, lit), 'W');
      set(P(i, dark), 'g');
    }
  }
}

/** Swing trail around the shoulder: two flat tones, thin tail, thick at the blade. */
function smear(l: Img, c: Pt, r: number, fromDeg: number, toDeg: number) {
  const a0 = (fromDeg * Math.PI) / 180;
  const a1 = (toDeg * Math.PI) / 180;
  for (let y = 0; y < S; y++)
    for (let x = 0; x < S; x++) {
      const dx = x + 0.5 - c[0];
      const dy = y + 0.5 - c[1];
      const a = Math.atan2(dy, dx);
      if (a < a0 || a > a1) continue;
      const t = (a - a0) / (a1 - a0);
      const d = Math.hypot(dx, dy);
      const inner = r - (1 + t * 4.5);
      if (d > r || d < inner) continue;
      if (l.filled(x, y)) continue;
      l.set(x, y, d > r - 1.3 ? 'W' : t > 0.5 ? 'G' : 'g');
    }
}

/** The cape hangs from the back of the cowl and streams back by `flow` pixels at the hem. */
function cape(l: Img, root: Pt, flow: number) {
  const [rx, ry] = [Math.round(root[0]), Math.round(root[1])];
  const hem = ry + 23;
  poly(l, [
    [rx, ry],
    [rx + 10, ry],
    [rx + 11, hem],
    [rx - 8 - flow, hem - Math.round(flow / 3)],
  ], 'C');
  for (let y = 0; y < S; y++)
    for (let x = 0; x < S; x++) {
      if (l.get(x, y) !== 'C') continue;
      if (l.get(x - 2, y) === '.') l.set(x, y, 'D');
      else if (l.get(x - 3, y) === '.') l.set(x, y, 'D');
    }
  // two folds fanning from the shoulders to the hem
  const folds: [Pt, Pt][] = [
    [
      [rx + 3, ry + 3],
      [rx - 3 - flow * 0.6, hem - 1],
    ],
    [
      [rx + 7, ry + 4],
      [rx + 4 - flow * 0.3, hem - 1],
    ],
  ];
  for (const [a, b] of folds) {
    const n = Math.ceil(Math.abs(b[1] - a[1]));
    for (let i = 0; i <= n; i++) {
      const x = Math.round(a[0] + ((b[0] - a[0]) * i) / n);
      const y = Math.round(a[1] + ((b[1] - a[1]) * i) / n);
      if (l.filled(x, y)) l.set(x, y, 'c');
    }
  }
  // scalloped hem
  for (let x = 0; x < S; x++) {
    for (let y = hem - 4; y <= hem; y++) {
      if (!l.filled(x, y) || l.filled(x, y + 1)) continue;
      if ((x + Math.floor(flow)) % 4 === 0) l.set(x, y, '.');
      else l.set(x, y, 'c');
    }
  }
}

interface WrenPose {
  N: V; // neck / torso pin
  hurt?: boolean;
  head?: Pt; // head offset from the neck (snap back on a hit)
  nearWrist: V;
  farWrist: V;
  nearAnkle: V;
  farAnkle: V;
  sword: Pt; // blade direction
  farHand: 'fist' | 'up' | 'fwd';
  flow: number;
  smear?: boolean;
  spark?: V;
}

const WREN: Record<BattleFrame, WrenPose> = {
  idle0: { N: [30, 26], nearWrist: [34, 38], farWrist: [37, 41], nearAnkle: [24, 57], farAnkle: [37, 57], sword: [1, -1], farHand: 'fist', flow: 0 },
  idle1: { N: [30, 27], nearWrist: [34, 39], farWrist: [37, 42], nearAnkle: [24, 57], farAnkle: [37, 57], sword: [1, -1], farHand: 'fist', flow: 1 },
  attack0: { N: [27, 26], nearWrist: [17, 20], farWrist: [37, 38], nearAnkle: [22, 57], farAnkle: [36, 57], sword: [-1, -1], farHand: 'fist', flow: 2 },
  attack1: { N: [36, 29], nearWrist: [48, 31], farWrist: [38, 45], nearAnkle: [23, 57], farAnkle: [46, 57], sword: [1, 0], farHand: 'fist', flow: 6, smear: true },
  attack2: { N: [37, 31], nearWrist: [46, 46], farWrist: [38, 46], nearAnkle: [23, 57], farAnkle: [46, 57], sword: [1, 1], farHand: 'fist', flow: 6 },
  cast0: { N: [29, 26], nearWrist: [21, 41], farWrist: [40, 15], nearAnkle: [24, 57], farAnkle: [36, 57], sword: [-1, 1], farHand: 'up', flow: 1, spark: [42, 9] },
  cast1: { N: [30, 26], nearWrist: [22, 41], farWrist: [53, 30], nearAnkle: [24, 57], farAnkle: [38, 57], sword: [-1, 1], farHand: 'fwd', flow: 2, spark: [54, 30] },
  hurt: { N: [25, 28], hurt: true, head: [-2, 1], nearWrist: [13, 41], farWrist: [35, 24], nearAnkle: [20, 57], farAnkle: [35, 55], sword: [-1, 1], farHand: 'fist', flow: 4 },
};

function wrenFrame(p: WrenPose): Img {
  const N = p.N;
  const sN = add(N, WJ.shoulderNear);
  const sF = add(N, WJ.shoulderFar);
  const hN = add(N, WJ.hipNear);
  const hF = add(N, WJ.hipFar);
  const armN = ik(sN, p.nearWrist, W_ARM.upper, W_ARM.lower, 1);
  const armF = ik(sF, p.farWrist, W_ARM.upper, W_ARM.lower, 1);
  const legN = ik(hN, p.nearAnkle, W_LEG.thigh, W_LEG.shin, -1);
  const legF = ik(hF, p.farAnkle, W_LEG.thigh, W_LEG.shin, -1);

  const arm = (l: Img, s: Pt, a: { mid: V; end: V }) => {
    const cuff: V = [a.mid[0] + (a.end[0] - a.mid[0]) * 0.55, a.mid[1] + (a.end[1] - a.mid[1]) * 0.55];
    capsule(l, s, a.mid, 2.5, 2.2, 'cCD');
    capsule(l, a.mid, cuff, 2.2, 2.1, 'cCD');
    capsule(l, cuff, a.end, 2.2, 2.0, 'lLm');
  };
  const leg = (l: Img, h: Pt, g: { mid: V; end: V }) => {
    capsule(l, h, g.mid, 3.1, 2.7, 'kcC');
    const top: V = [g.mid[0] + (g.end[0] - g.mid[0]) * 0.15, g.mid[1] + (g.end[1] - g.mid[1]) * 0.15];
    capsule(l, top, g.end, 2.8, 2.5, 'lLm');
    pin(l, W_BOOT, g.end);
  };

  const layers: RigLayer[] = [
    layer(H_OUT, (l) => cape(l, add(N, WJ.capeRoot), p.flow)),
    // far side: arm and leg behind the torso
    layer(H_OUT, (l) => {
      arm(l, sF, armF);
      pin(l, p.farHand === 'up' ? W_PALM_UP : p.farHand === 'fwd' ? W_PALM_FWD : W_FIST, armF.end);
    }),
    layer(H_OUT, (l) => leg(l, hF, legF)),
    layer(H_OUT, (l) => leg(l, hN, legN)),
    layer(H_OUT, (l) => pin(l, W_TORSO, N)),
    layer(H_OUT, (l) => pin(l, W_COWL, N)),
    p.smear ? layer(null, (l) => smear(l, sN, 21, -125, -6)) : null,
    layer(H_OUT, (l) => pin(l, p.hurt ? W_HEAD_HURT : W_HEAD, add(N, p.head ?? [0, 0]))),
    // near side: sword arm in front of everything, blade, then the fist over the grip
    layer(H_OUT, (l) => arm(l, sN, armN)),
    layer('k', (l) => sword(l, armN.end, p.sword)),
    layer(H_OUT, (l) => pin(l, W_FIST, armN.end)),
    p.spark ? layer('D', (l) => pin(l, W_SPARK, p.spark!)) : null,
  ].filter((x): x is RigLayer => !!x);
  return compose(S, S, layers);
}

export function heroBattleFrames(): Img[] {
  return BATTLE_FRAMES.map((f) => wrenFrame(WREN[f]));
}

// ---------------------------------------------------------------- faces (16x16 mini, 32x32 portrait)

const FACE_OUT: Record<string, string> = { c: 'k', C: 'k', D: 'k', E: 'k', '*': 'K' };
const framed = (src: Img, size: number, map: Record<string, string> | string, dx = 0, dy = 0) => {
  const o = outline(src, map);
  const out = blank(size, size);
  blit(out, o, dx, dy);
  return out;
};

const HERO_MINI = img(`
  ....hhhhhh....
  ..hhHHiiHHhh..
  .hHHiiHHHHHHh.
  .hHiHHHHHHHHh.
  hHHHHHHHHHHHHh
  hHHhHHhHHhHHHh
  hHHsSShSShSHHh
  hHSSkSSSSkSSHh
  hHSSkSSSSkSSHh
  .hSSSSSSSSSSh.
  .hsSSSssSSSsh.
  ..cDsSSSSscc..
  .cDDCssssCCCc.
  cDDCCCLLCCCCcc
`);


const HERO_LARGE = img(`
  ...........hhh..hhh...........
  .........hhHHHhhHHHh..........
  .......hhHHiiHHHHHHHhh........
  ......hHHHiiiHHHHHHHHHh.......
  .....hHHHiiHHHHHHHHHHHHh......
  ....hHHHiiHHHHHHHHHHHHHHh.....
  ....hHHHiHHHHHHHHHHHHHHHHh....
  ...hHHHHHHHHHHHHHHHHHHHHHh....
  ...hHHHHHHHHhHHHHHhHHHHHHHh...
  ...hHHHHHHHhHHHHHhHHHHHhHHh...
  ..hHHHHHHHhsHHHHhsSHHHHhsHHh..
  ..hHHHHHHhsSsHHhsSSSHHhsSSHh..
  ..hHHHHHhsSSSShsSSSSSSsSSSSh..
  ..hHHHHHsSSSSSSSSSSSSSSSSSSh..
  ..hHHHHsSSKKKKSSSSSKKKSSSSh...
  ..hHHHsSSKWWDkKSSSSWDkKSSSh...
  ..hHHHsSSKWDckKSSSSDckKSSSh...
  ..hHHhsSSSKkkKSSSSSKkKSSSh....
  ..hHHhsSTSSSSSSSSSsSSSSSSs....
  ..hHHhsSTSSSSSSSSsSSSSSSh.....
  ..hHHhhsSSSSSSSSSSSSSSSSh.....
  ...hHHhsSSSSSsKKKsSSSSSs......
  ...hhHhhsSSSSSSSSSSSSss.......
  ....hhhhssSSSSSSSSSss.........
  .......cCssssSSSsssCc.........
  .....ccCDCCssssssCCDCc........
  ...ccCDDDCCCcsssCCCDDDCc......
  ..cCDDDCCCCCCcLLcCCCCDDCCc....
  .cCDDCCCCCCCcLLmLcCCCCCDCCc...
  cCDDCCCCCCCcLLLmLLcCCCCCCCCc..
`);

// ---------------------------------------------------------------- the five heroes

/**
 * Each hero's colours, from the reference palettes in refs/ (hair, skin, outfit), chosen so the five are
 * told apart at a glance: Vicas green, Azrael blue and dark armour, Lyra white and gold, Thump leaf
 * green and orange, Rooker night blue with white hair.
 */
const RECOLOUR: Record<string, Recolour> = {
  vicas: {
    ink: 0x102010, ink2: 0x102010,
    hair: [0x285020, 0x488838, 0x78b048], // the crest
    skin: [0x488838, 0x78b048, 0xb8d878], // scales, pale chest
    outfit: [0x283018, 0x404828, 0x586038, 0x787848], // olive wrap robe
    leather: [0x482818, 0x784828, 0xa87040],
    metal: [0x987050, 0xd8b888, 0xf8f8f8], // bandages and claws
  },
  azrael: {
    ink: 0x101828, ink2: 0x101828,
    hair: [0x1830a0, 0x2858d8, 0x50b8f0],
    skin: [0xd89070, 0xf8c8a0, 0xf8c8a0],
    outfit: [0x202030, 0x384050, 0x586078, 0x8890a8], // dark armour and cloak
    leather: [0x784828, 0x784828, 0xe8b830],
    metal: [0x2878c8, 0x50b8f0, 0xf0f8f8], // the radiant glow
  },
  lyra: {
    ink: 0x301820, ink2: 0x301820,
    hair: [0x802010, 0xc84818, 0xf07830],
    skin: [0xe09070, 0xf8c8a0, 0xf8c8a0],
    outfit: [0xa8a090, 0xe0d8c0, 0xf8f8f0, 0xf8f8f0], // white surcoat
    leather: [0x683018, 0xa06828, 0xd0a040],
    metal: [0xd0a040, 0xf0e098, 0xf8f8f0], // bronze-gold plate
  },
  thump: {
    ink: 0x301820, ink2: 0x102010,
    hair: [0x902810, 0xd05818, 0xf09040],
    skin: [0xc87058, 0xf0a880, 0xf8d0a8],
    outfit: [0x204020, 0x306830, 0x509038, 0x88b848], // leaf tunic
    leather: [0x603820, 0x885830, 0xb88048],
    metal: [0x603820, 0x885830, 0xb88048], // wood
  },
  rooker: {
    ink: 0x080818, ink2: 0x080818,
    hair: [0xa8a0b8, 0xd8d8e0, 0xf8f8f8], // white hair and beard
    skin: [0x806878, 0xc0a098, 0xe8c8b8],
    outfit: [0x182048, 0x283880, 0x3858a8, 0x6088c8], // night-blue robe
    leather: [0x806878, 0xc89028, 0xf8e070],
    metal: [0x707088, 0xa8a0b8, 0xd8d8e0],
  },
};

/** Texture keys for one hero: map-<id>, bat-<id>, face-<id>, face-<id>-lg. */
export const heroPlaceholderKeys = (id: string) => ({
  map: HeroKey.map(id),
  battle: HeroKey.battle(id),
  face: HeroKey.face(id),
  portrait: HeroKey.portrait(id),
});

/** Wren's frames as index data (identical for every hero; only the palette differs). */
export const placeholderFrames = () => ({
  map: hero(),
  battle: BATTLE_FRAMES.map((f) => toBattleFrame(wrenFrame(WREN[f]))),
  face: framed(HERO_MINI, 16, FACE_OUT),
  portrait: toPortrait(framed(HERO_LARGE, 32, FACE_OUT)),
});

export const placeholderPalettes = (id: string) => palettes(RECOLOUR[id]);

export function generatePlaceholderHeroes(scene: Phaser.Scene): void {
  const frames = placeholderFrames();
  for (const h of HEROES) {
    const k = heroPlaceholderKeys(h.id);
    const pal = placeholderPalettes(h.id);
    if (!APPROVED_MAP_IDS.includes(h.id)) sheetFromFrames(scene, k.map, frames.map, pal.map, MAP_SPRITE_W, MAP_SPRITE_H);
    sheetFromFrames(scene, k.battle, frames.battle, pal.battle, BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE);
    sheetFromFrames(scene, k.face, [frames.face], pal.map, 16, 16);
    sheetFromFrames(scene, k.portrait, [frames.portrait], pal.map, PORTRAIT_W, PORTRAIT_H);
  }
}
