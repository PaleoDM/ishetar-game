import { BATTLE_FEET_Y, BATTLE_FRAMES, BATTLE_SPRITE_SIZE, type BattleFrame } from '../../../src/art/keys';
import { Img, blank, img, place, rot90 } from '../../../src/art/pixel';
import { blob, capsule, chain, compose, lighten, pin, poly, wing, type Pt, type RigLayer, type Stamp } from '../../../src/art/rig';
import { F_CLAW, F_EAR_L, F_HORN_L, F_TAIL_TIP, H_FIST, H_OUT, flipStamp } from './refs';

/**
 * BATTLE SHEETS DERIVED FROM THE APPROVED FRONT REFERENCES (refs.ts).
 *
 * One fixed 3/4 angle per character: Wren turned to face RIGHT, the Gloomling turned to face LEFT.
 * Every frame is the same set of parts on the same skeleton:
 *   - the pose places the torso by one root joint; neck, shoulders, hips, wing roots and the tail
 *     base are fixed offsets on the torso, so limbs can only ever leave from those points;
 *   - arms and legs are two-bone IK chains with fixed bone lengths (the pose only says where the
 *     hand / foot goes; the elbow / knee falls out of the solve, always bending the same way);
 *   - head, torso, cowl, hands and feet are the 3/4 versions of the reference stamps.
 * Frames change joint positions only, never anatomy. The Emberling is this exact index data.
 */

/** The rig draws on its old 64x64 canvas (feet on row 60); each finished frame is padded into the 96x96 frame (D-097). */
const S = 64;
const toFrame = (i: Img): Img => place(i, BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE, (BATTLE_SPRITE_SIZE - S) / 2, BATTLE_FEET_Y - 60);
type V = [number, number];
const add = (p: Pt, d: Pt): V => [p[0] + d[0], p[1] + d[1]];
const st = (src: string, px: number, py: number): Stamp => ({ img: img(src), px, py });
const layer = (outline: RigLayer['outline'], draw: (l: Img) => void): RigLayer => {
  const l = blank(S, S);
  draw(l);
  return { img: l, outline };
};

/** Two-bone IK. bend +1 puts the middle joint to the left of a downward limb, -1 to the right. */
function ik(s: Pt, t: Pt, a: number, b: number, bend: 1 | -1): { mid: V; end: V } {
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

/** Rotate a stamp 90 degrees clockwise n times, carrying its pivot. */
function turn(s: Stamp, n: number): Stamp {
  let out = s;
  for (let i = 0; i < n; i++) out = { img: rot90(out.img), px: out.img.h - 1 - out.py, py: out.px };
  return out;
}
const rotPt = (d: Pt, deg: number): V => {
  const r = (deg * Math.PI) / 180;
  return [d[0] * Math.cos(r) - d[1] * Math.sin(r), d[0] * Math.sin(r) + d[1] * Math.cos(r)];
};

// =================================================================== WREN, 3/4 facing right

/** Torso-local joints, relative to the neck point N (the torso's pin). Near = his right side (image left). */
const WJ = {
  shoulderNear: [-5.5, 4] as Pt,
  shoulderFar: [5, 4.5] as Pt,
  hipNear: [-2.5, 17.5] as Pt,
  hipFar: [2.5, 17.5] as Pt,
  capeRoot: [-5, 2] as Pt,
};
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
  return BATTLE_FRAMES.map((f) => toFrame(wrenFrame(WREN[f])));
}

// =================================================================== GLOOMLING, 3/4 facing left

/** Torso-local joints relative to the belly centre T. Near = its left side (image right). */
const GJ = {
  neck: [-1, -9] as Pt,
  shoulderNear: [7, -5] as Pt,
  shoulderFar: [-7.5, -5] as Pt,
  hipNear: [3.5, 7.5] as Pt,
  hipFar: [-4, 7.5] as Pt,
  wingNear: [5, -6] as Pt,
  wingFar: [-4, -7] as Pt,
  tail: [6, 7] as Pt,
};
const G_ARM = { upper: 6.5, lower: 4.5 };
const G_LEG = { thigh: 4.6, shin: 3.4 };
const BODY = 'pPQR';

const G_EYE_FAR = st(
  `
  KK...
  KYKKK
  KYZYK
  KKYYK
  .KyyK
  ..KK.
`,
  0,
  0,
);
const G_EYE_NEAR = st(
  `
  ......KK
  ...KKKYK
  .KKYZYYK
  KYKKYYYK
  KYKKYYyK
  .KyyyyK.
  ..KKKK..
`,
  0,
  0,
);
const G_SHUT_FAR = st(
  `
  KK...
  .KK..
  ..KK.
  .KK..
  KK...
`,
  0,
  0,
);
const G_SHUT_NEAR = st(
  `
  ....KK
  ..KK..
  KK....
  ..KK..
  ....KK
`,
  0,
  0,
);
const G_GRIN = st(
  `
  KK..........K
  .KKKKKKKKKKK.
  ..NN.....NN..
  ...N......N..
`,
  0,
  0,
);
const G_ROAR = st(
  `
  KKKKKKKKKKKKK
  KNmNmmmmmNmNK
  .KmmmmmmmmmK.
  ..KNmmmmmNK..
  ...KKKKKKK...
`,
  0,
  0,
);
const G_OUCH = st(
  `
  .KK.KK.KK.KK.
  K..K..K..K..K
`,
  0,
  0,
);
const G_FOOT = st(
  `
  ...pPPp.
  ..pPQPPp
  pPPQPPPp
  BNBNpppp
`,
  5,
  0,
);
/** Claw stamps for each forearm direction: down, left, up, right. */
const G_CLAWS = [F_CLAW, turn(F_CLAW, 1), turn(F_CLAW, 2), turn(F_CLAW, 3)];
const clawFor = (from: Pt, to: Pt) => {
  const dx = to[0] - from[0];
  const dy = to[1] - from[1];
  if (Math.abs(dy) >= Math.abs(dx)) return dy >= 0 ? G_CLAWS[0] : G_CLAWS[2];
  return dx < 0 ? G_CLAWS[1] : G_CLAWS[3];
};

interface FiendPose {
  T: V;
  head: 'grin' | 'roar' | 'hurt';
  neck?: Pt; // extra head offset (thrust / snap back)
  nearWrist: V;
  farWrist: V;
  nearAnkle: V;
  farAnkle: V;
  wing: number; // degrees, + flaps down
}

const FIEND: Record<BattleFrame, FiendPose> = {
  idle0: { T: [33, 42], head: 'grin', nearWrist: [41, 48], farWrist: [23, 47], nearAnkle: [37, 57], farAnkle: [28, 57], wing: 0 },
  idle1: { T: [33, 43], head: 'grin', nearWrist: [41, 49], farWrist: [23, 48], nearAnkle: [37, 57], farAnkle: [28, 57], wing: 14 },
  attack0: { T: [36, 41], head: 'grin', neck: [1, 0], nearWrist: [46, 30], farWrist: [25, 45], nearAnkle: [39, 57], farAnkle: [30, 57], wing: -16 },
  attack1: { T: [29, 43], head: 'roar', neck: [-1, 1], nearWrist: [12, 40], farWrist: [32, 50], nearAnkle: [34, 57], farAnkle: [25, 57], wing: 18 },
  attack2: { T: [27, 44], head: 'grin', neck: [-1, 1], nearWrist: [16, 53], farWrist: [31, 51], nearAnkle: [32, 57], farAnkle: [23, 57], wing: 6 },
  cast0: { T: [35, 41], head: 'roar', neck: [0, -1], nearWrist: [44, 30], farWrist: [18, 33], nearAnkle: [38, 57], farAnkle: [29, 57], wing: -22 },
  cast1: { T: [30, 43], head: 'roar', neck: [-3, 1], nearWrist: [44, 47], farWrist: [30, 51], nearAnkle: [35, 57], farAnkle: [26, 57], wing: 16 },
  hurt: { T: [37, 41], head: 'hurt', neck: [2, -1], nearWrist: [48, 33], farWrist: [20, 34], nearAnkle: [40, 57], farAnkle: [30, 57], wing: 26 },
};

function fiendHead(l: Img, neck: Pt, kind: FiendPose['head']) {
  const cx = neck[0] - 1;
  const cy = neck[1] - 12;
  blob(l, [
    { cx, cy, rx: 12, ry: 11 },
    { cx: cx - 2, cy: cy + 4.5, rx: 10.5, ry: 8 },
  ], BODY);
  const at = (s: Stamp, x: number, y: number) => pin(l, s, [Math.round(x), Math.round(y)]);
  if (kind === 'hurt') {
    at(G_SHUT_FAR, cx - 10, cy - 2);
    at(G_SHUT_NEAR, cx - 2, cy - 3);
    at(G_OUCH, cx - 11, cy + 7);
  } else {
    at(G_EYE_FAR, cx - 10, cy - 3);
    at(G_EYE_NEAR, cx - 3, cy - 4);
    at(kind === 'roar' ? G_ROAR : G_GRIN, cx - 11, cy + 6);
  }
}

function fiendFrame(p: FiendPose): Img {
  const T = p.T;
  const neck = add(add(T, GJ.neck), p.neck ?? [0, 0]);
  const cx = neck[0] - 1;
  const cy = neck[1] - 12;
  const sN = add(T, GJ.shoulderNear);
  const sF = add(T, GJ.shoulderFar);
  const armN = ik(sN, p.nearWrist, G_ARM.upper, G_ARM.lower, -1);
  const armF = ik(sF, p.farWrist, G_ARM.upper, G_ARM.lower, -1);
  const legN = ik(add(T, GJ.hipNear), p.nearAnkle, G_LEG.thigh, G_LEG.shin, 1);
  const legF = ik(add(T, GJ.hipFar), p.farAnkle, G_LEG.thigh, G_LEG.shin, 1);
  const cols = { membrane: 'w', bone: 'P', boneHi: 'Q', claw: 'B' };
  const wingAt = (root: Pt, wrist: Pt, tips: Pt[], deg: number) =>
    (l: Img) =>
      wing(
        l,
        root,
        add(root, rotPt(wrist, deg)),
        tips.map((t) => add(root, rotPt(t, deg))),
        cols,
      );
  const rootN = add(T, GJ.wingNear);
  const rootF = add(T, GJ.wingFar);
  const tailRoot = add(T, GJ.tail);
  const tailOffsets: Pt[] = [
    [0, 0],
    [6, 5],
    [13, 6],
    [18, 3],
    [20, -2],
    [20, -6],
  ];
  const tail: Pt[] = tailOffsets.map((d) => add(tailRoot, d));

  const arm = (l: Img, s: Pt, a: { mid: V; end: V }) => {
    capsule(l, s, a.mid, 2.5, 2.1, BODY);
    capsule(l, a.mid, a.end, 2.1, 1.9, BODY);
    pin(l, clawFor(a.mid, a.end), a.end);
  };
  const leg = (l: Img, h: Pt, g: { mid: V; end: V }) => {
    capsule(l, h, g.mid, 3.2, 2.7, BODY);
    capsule(l, g.mid, g.end, 2.7, 2.4, BODY);
    pin(l, G_FOOT, g.end);
  };

  const layers: RigLayer[] = [
    layer('K', wingAt(rootF, [-11, -13], [[-17, -3], [-15, 4], [-9, 6]], -p.wing)),
    layer('K', wingAt(rootN, [14, -14], [[20, -4], [18, 5], [11, 8]], p.wing)),
    layer('K', (l) => {
      chain(l, tail, 2.0, 1.1, BODY);
      pin(l, F_TAIL_TIP, tail[tail.length - 1]);
    }),
    layer('K', (l) => arm(l, sF, armF)),
    layer('K', (l) => leg(l, add(T, GJ.hipFar), legF)),
    layer('K', (l) => leg(l, add(T, GJ.hipNear), legN)),
    layer('K', (l) => {
      blob(l, [{ cx: T[0], cy: T[1], rx: 9.5, ry: 9 }], BODY);
      lighten(l, { cx: T[0] - 2.5, cy: T[1] + 3, rx: 6, ry: 5 }, { p: 'P', P: 'Q', Q: 'R' });
    }),
    layer('K', (l) => {
      pin(l, F_HORN_L, [Math.round(cx - 6), Math.round(cy - 8)]);
      pin(l, flipStamp(F_HORN_L), [Math.round(cx + 5), Math.round(cy - 9)]);
      pin(l, flipStamp(F_EAR_L), [Math.round(cx + 11), Math.round(cy)]);
    }),
    layer('K', (l) => fiendHead(l, neck, p.head)),
    layer('K', (l) => arm(l, sN, armN)),
  ];
  return compose(S, S, layers);
}

export function fiendBattleFrames(): Img[] {
  return BATTLE_FRAMES.map((f) => toFrame(fiendFrame(FIEND[f])));
}

