import Phaser from 'phaser';
import { Img, blank, img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { blob, capsule, chain, compose, lighten, mirrorPt, pin, poly, wing, type Pt, type RigLayer, type Stamp } from '../../../src/art/rig';
import { EMBER_PAL, FIEND_PAL, HERO_BATTLE_PAL } from './mapSprites';

/**
 * FRONT-FACING REFERENCES (model sheets), 64x64, built entirely from the rig: named joints,
 * capsule limbs between joints, authored stamps pinned to joints. These fix anatomy,
 * proportions, silhouette and palette; the 3/4 battle frames get derived from the same
 * joints and parts once the design is approved.
 */
export const RefKey = { hero: 'ref-hero', gloomling: 'ref-gloomling', emberling: 'ref-emberling' } as const;

const S = 64;
const AXIS = 31.5; // vertical symmetry axis for front views
const m = (p: Pt) => mirrorPt(p, AXIS);
const st = (src: string, px: number, py: number): Stamp => ({ img: img(src), px, py });
export const flipStamp = (s: Stamp): Stamp => {
  const out = blank(s.img.w, s.img.h);
  for (let y = 0; y < s.img.h; y++) for (let x = 0; x < s.img.w; x++) out.set(s.img.w - 1 - x, y, s.img.get(x, y));
  return { img: out, px: s.img.w - 1 - s.px, py: s.py };
};
const layer = (outline: RigLayer['outline'], draw: (l: Img) => void): RigLayer => {
  const l = blank(S, S);
  draw(l);
  return { img: l, outline };
};

// =============================================================== GLOOMLING (front reference)

/** Joint map. Left side given; the right side is the mirror. */
export const FIEND_JOINTS = {
  neck: [31.5, 33] as Pt,
  shoulderL: [23, 37] as Pt,
  elbowL: [19.5, 42.5] as Pt,
  wristL: [19, 47] as Pt,
  hipL: [27, 49.5] as Pt,
  kneeL: [26, 54] as Pt,
  ankleL: [25.5, 57] as Pt,
  wingRootL: [26, 35] as Pt,
  wingWristL: [11, 20] as Pt,
  wingTipsL: [
    [3, 29],
    [6, 37],
    [14, 41],
  ] as Pt[],
  hornL: [25, 13] as Pt,
  earL: [20, 21] as Pt,
  tail: [
    [35, 50],
    [41, 56],
    [48, 57],
    [54, 54],
    [57, 49],
    [57, 45],
  ] as Pt[],
};

const F_EYE_L = st(
  `
  KK......
  KYKKK...
  KYYZYKKK
  KYYKYYYK
  KYYKYYyK
  .KyyyyK.
  ..KKKK..
`,
  0,
  0,
);
const F_MOUTH = st(
  `
  KK............KK
  .KKKKKKKKKKKKKK.
  ...NN......NN...
  ....N......N....
`,
  0,
  0,
);
export const F_HORN_L = st(
  `
  N.....
  BN....
  BB....
  bBB...
  .bBB..
  .bbBB.
  ..bbBB
`,
  4,
  6,
);
export const F_EAR_L = st(
  `
  P......
  QP.....
  QQP....
  .QwPP..
  .QwwPP.
  ..QwPPp
  ...PPp.
`,
  6,
  4,
);
export const F_CLAW = st(
  `
  .pPQPp.
  pPQQQPp
  .pPPPp.
  .B.B.B.
  .N.N.N.
`,
  3,
  0,
);
const F_FOOT = st(
  `
  ..pPPp..
  .pPQQPp.
  pPQPPPPp
  BNpBNpBN
`,
  3,
  0,
);
export const F_TAIL_TIP = st(
  `
  ..Q..
  .QRQ.
  QQPQp
  .pPp.
  ..p..
`,
  2,
  4,
);

function gloomlingFront(): Img {
  const J = FIEND_JOINTS;
  const BODY = 'pPQR';
  const wingCols = { membrane: 'w', bone: 'P', boneHi: 'Q', claw: 'B' };
  const layers: RigLayer[] = [
    // wings sit behind everything, rooted at the shoulder blades
    layer('K', (l) => {
      wing(l, J.wingRootL, J.wingWristL, J.wingTipsL, wingCols);
      wing(l, m(J.wingRootL), m(J.wingWristL), J.wingTipsL.map(m), wingCols);
    }),
    // tail from the base of the spine, curling out to the right
    layer('K', (l) => {
      chain(l, J.tail, 2.0, 1.1, BODY);
      pin(l, F_TAIL_TIP, J.tail[J.tail.length - 1]);
    }),
    // legs: hip -> knee -> ankle, clawed feet
    layer('K', (l) => {
      for (const side of [0, 1]) {
        const f = side ? m : (p: Pt) => p;
        capsule(l, f(J.hipL), f(J.kneeL), 3.2, 2.7, BODY);
        capsule(l, f(J.kneeL), f(J.ankleL), 2.7, 2.4, BODY);
        pin(l, F_FOOT, f(J.ankleL));
      }
    }),
    // torso: round pot belly
    layer('K', (l) => {
      blob(l, [{ cx: 31.5, cy: 42, rx: 10, ry: 9 }], BODY);
      lighten(l, { cx: 30.5, cy: 45, rx: 6.5, ry: 5 }, { p: 'P', P: 'Q', Q: 'R' });
    }),
    // ears and horns sit behind the head outline
    layer('K', (l) => {
      pin(l, F_EAR_L, J.earL);
      pin(l, flipStamp(F_EAR_L), m(J.earL));
      pin(l, F_HORN_L, J.hornL);
      pin(l, flipStamp(F_HORN_L), m(J.hornL));
    }),
    // head: big round cranium with full cheeks, features stamped
    layer('K', (l) => {
      blob(l, [
        { cx: 31.5, cy: 21, rx: 12.5, ry: 11 },
        { cx: 31.5, cy: 25.5, rx: 11, ry: 8 },
      ], BODY);
      pin(l, F_EYE_L, [21, 17]);
      pin(l, flipStamp(F_EYE_L), [35, 17]);
      pin(l, F_MOUTH, [24, 27]);
    }),
    // arms: shoulder -> elbow -> wrist, claws pinned at the wrist; drawn over the torso
    layer('K', (l) => {
      for (const side of [0, 1]) {
        const f = side ? m : (p: Pt) => p;
        capsule(l, f(J.shoulderL), f(J.elbowL), 2.5, 2.1, BODY);
        capsule(l, f(J.elbowL), f(J.wristL), 2.1, 1.9, BODY);
        pin(l, side ? flipStamp(F_CLAW) : F_CLAW, f(J.wristL));
      }
    }),
  ];
  return compose(S, S, layers);
}

// =============================================================== WREN (front reference)

export const HERO_JOINTS = {
  neck: [31.5, 26] as Pt,
  shoulderL: [24, 30] as Pt,
  elbowL: [21.5, 36.5] as Pt,
  wristL: [20.5, 42] as Pt,
  hipL: [28.5, 44] as Pt,
  kneeL: [27.5, 51] as Pt,
  ankleL: [27, 56.5] as Pt,
};

export const H_OUT: Record<string, string> = { c: 'k', C: 'k', D: 'k', g: 'k', G: 'k', W: 'k', k: 'k', '*': 'K' };

const H_HEAD = st(
  `
  .....hh..hh.....
  ...hhHHhhHHhh...
  ..hHHiiHHHiHHh..
  .hHHiiHHHiHHHHh.
  .hHiHHHHiHHHHHh.
  hHHHHHHHHHHHHHHh
  hHHHhHHHHHHhHHHh
  hHHhsHHhHHHshHHh
  hHhsSShsSSsSShHh
  hHsSkkSSSSkkSsHh
  hHsSWDSSSSDWSsHh
  hhsSkkSSSSkkSshh
  .hsSSSSssSSSSsh.
  .hsSSSSSSSSSSsh.
  ..hsSSSssSSSsh..
  ...ssSSSSSSss...
  .....ssssss.....
`,
  8,
  16,
);
const H_COWL = st(
  `
  .......cCCDDDDCCc.......
  .....cCDDDDCCCCCCc......
  ...ccCDDCCcsssscCCCcc...
  ..cCDDCCCCCcssccCCCCCc..
  .cCDDCCCCCCCccCCCCCCCCc.
  cCDDCCCCCCCCCCCCCCCCCCCc
  cCDCCCcCCCCCCCCCcCCCCCcc
  .ccccc.cccccccccc.ccccc.
`,
  12,
  2,
);
const H_TORSO = st(
  `
  ......ssss......
  ....LLssssLL....
  ...mLLLssLLLLl..
  ..mmLLLLLLLLLLl.
  ..mLLLmLLLLLLLl.
  ..mLLLLLllLLLLl.
  ..mLLLLLllLLLLl.
  ..LLLLLLllLLLLl.
  ..LLLLLLllLLLLl.
  ..lLLLLLllLLLll.
  ...lLLLLllLLLl..
  ...llLLLLLLLll..
  ..lLLLLLLLLLLLl.
  ..lllllllGWlllll
  ..lLmLlLLLlLmLl.
  ..lLLLlLLLlLLLl.
  ..lLLllLLLllLLl.
  ...ll..lll..ll..
`,
  8,
  0,
);
// Baldric: a strap from the left shoulder across the chest to the right hip, with a stud.
for (let t = 0; t <= 10; t++) {
  const x = 13 - t;
  const y = 2 + t;
  if (H_TORSO.img.filled(x, y)) H_TORSO.img.set(x, y, 'l');
  if (H_TORSO.img.filled(x - 1, y)) H_TORSO.img.set(x - 1, y, 'm');
}
H_TORSO.img.set(8, 7, 'G');
H_TORSO.img.set(7, 7, 'W');

export const H_FIST = st(
  `
  .sSS.
  sSSTs
  sSSSs
  .sss.
`,
  2,
  0,
);
const H_BOOT = st(
  `
  .lLLml.
  lLLLmLl
  lLmmLLl
  lllllll
`,
  3,
  0,
);
const H_SWORD_DOWN = st(
  `
  ..m..
  ..l..
  ..L..
  ggggg
  .WGg.
  .WGg.
  .WGg.
  .WGg.
  .WGg.
  .WGg.
  .WGg.
  .WGg.
  .WGg.
  .WGg.
  ..W..
`,
  2,
  2,
);

function wrenFront(): Img {
  const J = HERO_JOINTS;
  const layers: RigLayer[] = [
    // cape hangs from the shoulders behind everything, seen at the sides and between the legs
    layer(H_OUT, (l) => {
      poly(l, [
        [21, 28],
        [42, 28],
        [48, 53],
        [15, 53],
      ], 'C');
      for (let y = 0; y < S; y++)
        for (let x = 0; x < S; x++) {
          if (l.get(x, y) !== 'C') continue;
          const leftEdge = l.get(x - 2, y) === '.';
          const rightEdge = l.get(x + 2, y) === '.';
          if (leftEdge) l.set(x, y, 'D');
          else if (rightEdge) l.set(x, y, 'c');
          else if (x > 27 && x < 36 && y > 42) l.set(x, y, 'c'); // inner lining in shadow
          else if ((x === 19 && y > 36) || (x === 44 && y > 36)) l.set(x, y, 'c'); // folds
          if (y === 52 && x % 4 === 0) l.set(x, y, '.'); // scalloped hem
        }
    }),
    // legs: hip -> knee in dark teal trousers, knee -> ankle in boots
    layer(H_OUT, (l) => {
      for (const side of [0, 1]) {
        const f = side ? m : (p: Pt) => p;
        capsule(l, f(J.hipL), f(J.kneeL), 3.1, 2.7, 'kcC');
      }
    }),
    layer(H_OUT, (l) => {
      for (const side of [0, 1]) {
        const f = side ? m : (p: Pt) => p;
        capsule(l, f([J.kneeL[0], J.kneeL[1] + 1]), f(J.ankleL), 2.8, 2.5, 'lLm');
        pin(l, H_BOOT, f(J.ankleL));
      }
    }),
    // torso: leather jerkin with centre lacing, belt, tassets
    layer(H_OUT, (l) => pin(l, H_TORSO, J.neck)),
    // sword held point-down in the right hand (viewer's left), outside the leg
    layer(H_OUT, (l) => pin(l, H_SWORD_DOWN, [J.wristL[0], J.wristL[1] + 1])),
    // arms: teal sleeves to the elbow, leather bracers to the wrist, fists
    layer(H_OUT, (l) => {
      for (const side of [0, 1]) {
        const f = side ? m : (p: Pt) => p;
        const wr = f(J.wristL);
        const cuff: Pt = [f(J.elbowL)[0] + (wr[0] - f(J.elbowL)[0]) * 0.6, J.elbowL[1] + (J.wristL[1] - J.elbowL[1]) * 0.6];
        capsule(l, f(J.shoulderL), f(J.elbowL), 2.5, 2.2, 'cCD');
        capsule(l, f(J.elbowL), cuff, 2.2, 2.1, 'cCD');
        capsule(l, cuff, wr, 2.2, 2.0, 'lLm');
        pin(l, H_FIST, wr);
      }
    }),
    // hood bunched into a cowl over the shoulders (covers the shoulder joints)
    layer(H_OUT, (l) => pin(l, H_COWL, J.neck)),
    // head
    layer(H_OUT, (l) => pin(l, H_HEAD, J.neck)),
  ];
  return compose(S, S, layers);
}

export function generateRefs(scene: Phaser.Scene): void {
  const fiend = gloomlingFront();
  sheetFromFrames(scene, RefKey.gloomling, [fiend], FIEND_PAL, S, S);
  sheetFromFrames(scene, RefKey.emberling, [fiend], EMBER_PAL, S, S);
  sheetFromFrames(scene, RefKey.hero, [wrenFront()], HERO_BATTLE_PAL as Palette, S, S);
}

