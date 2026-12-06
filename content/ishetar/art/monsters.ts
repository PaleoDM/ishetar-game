import Phaser from 'phaser';
import { BATTLE_FRAMES, BATTLE_SPRITE_SIZE, MAP_SPRITE_H, MAP_SPRITE_W, type BattleFrame } from '../../../src/art/keys';
import { Img, blank, crop, img, outline, rot90, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { blob, capsule, chain, compose, lighten, pin, wing, type Pt, type RigLayer, type Stamp } from '../../../src/art/rig';
import { MonsterKey } from './keys';
import { add, assemble, ik, layer, S, st, toBattleFrame, type V } from './placeholders';

/**
 * PLACEHOLDER MONSTER ART (D-092 method). Every Ishetar monster wears the slice's Gloomling (the small
 * horned fiend), recoloured: one set of pixel data, one palette per monster, exactly how the slice makes
 * the Emberling. The pixel data and rig below are COPIED from content/slice/art/{mapSprites,battleRig,
 * refs,portraits}.ts, because a campaign's pack never imports another campaign's code. Final monster art
 * replaces these by id in catalog.json (every character here is flagged `placeholder: true`).
 *
 * Index letters are the Gloomling's: K ink | p P Q R body | w wing | y Y Z eyes | b B N horn and claw | m maw.
 */

const flipStamp = (s: Stamp): Stamp => {
  const out = blank(s.img.w, s.img.h);
  for (let y = 0; y < s.img.h; y++) for (let x = 0; x < s.img.w; x++) out.set(s.img.w - 1 - x, y, s.img.get(x, y));
  return { img: out, px: s.img.w - 1 - s.px, py: s.py };
};
const F_HORN_L = st(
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
const F_EAR_L = st(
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
const F_CLAW = st(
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
const F_TAIL_TIP = st(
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


// ---------------------------------------------------------------- map frames (16x24)

const FIEND_DOWN_A = img(`
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  ..PQRRQQQQPP..
  .PQRQQQQQQQPp.
  wPQYYZQQZYYPpw
  wPQYKYQQYKYPpw
  wwPQYYQQYYQppw
  .wpPQmNmmNmppw
  ..wpPQmmmmPpw.
  ..BpPQQQQPPpB.
  ..NBpPPPPPpBN.
  ....ppPPpp....
  ....B.pp.B....
  ...B......B...
`);
const FIEND_DOWN_B = img(`
  ..............
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  w.PQRRQQQQPP.w
  wPQRQQQQQQQPpw
  wPQYYZQQZYYPpw
  .PQYKYQQYKYPp.
  ..PQYYQQYYQpp.
  ..pPQmNmmNmpp.
  ..BpPQmmmmPpB.
  ..NBpPQQQQPBN.
  ....ppPPpp....
  .....B.pB.....
  ....B....B....
`);
const FIEND_UP_A = img(`
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  ..PQRRQQQQPP..
  Q.PQQQQQQQPp.Q
  QQ.PQQQQQPp.QQ
  wQQ.pPPPPp.QQw
  wwQwQpPPpQwQww
  wwQwwQPPQwwQww
  .wQwwPQQPwwQw.
  ..w.pPQQPp.w..
  ....pPPPPp....
  .....pPPp.....
  ....B.pp.B....
  ...B...pp.B...
`);
const FIEND_UP_B = img(`
  ..............
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  ..PQRRQQQQPP..
  ..PQQQQQQQPp..
  QQ.PQQQQQPp.QQ
  wQQQpPPPPpQQQw
  wwwQQpPPpQQwww
  .wwwwQPPQwwww.
  ..w.wPQQPw.w..
  ....pPQQPp....
  .....pPPp.....
  .....B.pB.....
  ....B..pp.B...
`);
// Side view (facing right): the near wing is pinned at the shoulder blade and flaps between
// raised and swept back, with a light leading-edge bone so it never melts into the body.
const FIEND_RIGHT_A = img(`
  ..............
  ..............
  ..............
  Q.............
  QP...b........
  QwP..Bb...b...
  QwwP..Bb.bB...
  QwPwP.PPPbB...
  QwPwwPQRRQQP..
  pwPwPQRQQQQQP.
  .pwPPQQQQQYYZP
  ..pPPQQQQQYKYP
  ..pPQQQQQYYQPp
  ..pPPQQQQmNmNp
  ...pPPQQQQmmP.
  ...ppPQQQQPPB.
  .p.ppPPPPPPBN.
  pP.pp.ppPp....
  .p.....B.B....
  ......B...B...
`);
const FIEND_RIGHT_B = img(`
  ..............
  ..............
  ..............
  ..............
  ..............
  .....b........
  .....Bb...b...
  ......Bb.bB...
  QQQP..PPPbB...
  wwwPPPQRRQQP..
  pwPwPQRQQQQQP.
  .pwPPQQQQQYYZP
  ..pPPQQQQQYKYP
  ..pPQQQQQYYQPp
  ..pPPQQQQmNmNp
  ...pPPQQQQmmP.
  ...ppPQQQQPPB.
  .p.ppPPPPPPBN.
  pP.pp.ppPp....
  .p....B..B....
`);

function fiendFrames(): Img[] {
  const f = (i: Img) => crop(outline(i, 'K'), 0, -2, 16, MAP_SPRITE_H);
  return assemble({
    down: [f(FIEND_DOWN_A), f(FIEND_DOWN_B)],
    up: [f(FIEND_UP_A), f(FIEND_UP_B)],
    right: [f(FIEND_RIGHT_A), f(FIEND_RIGHT_B)],
  });
}


// ---------------------------------------------------------------- battle frames (64x64, facing left)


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
  return BATTLE_FRAMES.map((f) => toBattleFrame(fiendFrame(FIEND[f])));
}



// ---------------------------------------------------------------- 16x16 face

const FIEND_MINI = img(`
  .N.........N..
  .BN.......NB..
  ..bB.RQQ..Bb..
  ...bRQQQQPb...
  ..RQQQQQQQPp..
  .RQKKKQQKKKKPp
  .QKYZKQKYYZKPp
  .QKKYKQKKYYKPp
  .QQKKQQQKKKKPp
  .QQQQQQQQQQPPp
  .QKNKKKKKNKPPp
  ..PPNPPPPNPpp.
  ...pppppppp...
`);

// ---------------------------------------------------------------- the eight monsters (palettes)

const pal = (o: Record<string, number>): Palette => o;

/**
 * One palette per monster art id. Colours are 15-bit. Chosen to read at a glance on the grid: lemures
 * mud-grey, imps red, spined devils violet with pale spines, death dogs ash grey, hellhounds ember
 * orange on black, divine wisps white-gold, Vessan rotted celestial gold-green, ogres tan.
 */
export const MONSTER_PALETTES: Readonly<Record<string, Palette>> = {
  lemure: pal({ K: 0x201810, p: 0x504030, P: 0x786048, Q: 0xa08868, R: 0xc8b090, w: 0x483828, y: 0xd8c880, Y: 0xf0e8b0, Z: 0xf8f8f8, b: 0x403028, B: 0x685848, N: 0x988878, m: 0x302018 }),
  imp: pal({ K: 0x200810, p: 0x701018, P: 0xa81820, Q: 0xd83830, R: 0xf87060, w: 0x481018, y: 0xf8d020, Y: 0xf8f080, Z: 0xf8f8f8, b: 0x401018, B: 0x782028, N: 0xc87060, m: 0xf8c040 }),
  'spined-devil': pal({ K: 0x100818, p: 0x382050, P: 0x583878, Q: 0x7858a0, R: 0xa088c8, w: 0x281838, y: 0xe03020, Y: 0xf88060, Z: 0xf8f8f8, b: 0x786858, B: 0xc8b8a0, N: 0xf0e8d8, m: 0x601020 }),
  'death-dog': pal({ K: 0x181820, p: 0x383840, P: 0x585860, Q: 0x808088, R: 0xa8a8b0, w: 0x303038, y: 0xe8c020, Y: 0xf8e870, Z: 0xf8f8f8, b: 0x585048, B: 0x988878, N: 0xe0d8c8, m: 0x501818 }),
  hellhound: pal({ K: 0x180808, p: 0x401810, P: 0x802810, Q: 0xd05818, R: 0xf8a030, w: 0x601808, y: 0xf8c020, Y: 0xf8e870, Z: 0xf8f8f8, b: 0x302018, B: 0x584038, N: 0xc89038, m: 0xf8d060 }),
  morty: pal({ K: 0x180808, p: 0x401810, P: 0x802810, Q: 0xd05818, R: 0xf8a030, w: 0x601808, y: 0xf8c020, Y: 0xf8e870, Z: 0xf8f8f8, b: 0x302018, B: 0x584038, N: 0xc89038, m: 0xf8d060 }),
  'divine-wisp': pal({ K: 0x886838, p: 0xc8b868, P: 0xf0e098, Q: 0xf8f0c8, R: 0xf8f8f8, w: 0xe0f0f8, y: 0x8898f8, Y: 0xc8d8f8, Z: 0xf8f8f8, b: 0xd0c080, B: 0xf0e0a0, N: 0xf8f8f0, m: 0xf8e070 }),
  'divine-wisp-dark': pal({ K: 0x886838, p: 0xc8b868, P: 0xf0e098, Q: 0xf8f0c8, R: 0xf8f8f8, w: 0xe0f0f8, y: 0x8898f8, Y: 0xc8d8f8, Z: 0xf8f8f8, b: 0xd0c080, B: 0xf0e0a0, N: 0xf8f8f0, m: 0xf8e070 }),
  vessan: pal({ K: 0x201820, p: 0x586038, P: 0x889058, Q: 0xc0b878, R: 0xf0e8b0, w: 0xa8a878, y: 0x60c040, Y: 0xa8f070, Z: 0xf8f8f8, b: 0x908860, B: 0xd8d0a8, N: 0xf8f0d8, m: 0x405020 }),
  ogre: pal({ K: 0x201008, p: 0x683820, P: 0x985830, Q: 0xc08850, R: 0xe8b888, w: 0x402818, y: 0xe03020, Y: 0xf88060, Z: 0xf8f8f8, b: 0x504030, B: 0x887858, N: 0xc8b890, m: 0x401810 }),
  'ogre-mage': pal({ K: 0x201008, p: 0x683820, P: 0x985830, Q: 0xc08850, R: 0xe8b888, w: 0x402818, y: 0xe03020, Y: 0xf88060, Z: 0xf8f8f8, b: 0x504030, B: 0x887858, N: 0xc8b890, m: 0x401810 }),
  'ogre-crossbow': pal({ K: 0x201008, p: 0x683820, P: 0x985830, Q: 0xc08850, R: 0xe8b888, w: 0x402818, y: 0xe03020, Y: 0xf88060, Z: 0xf8f8f8, b: 0x504030, B: 0x887858, N: 0xc8b890, m: 0x401810 }),
  // Chapter 2 (stand-ins): starspawn violet-black with cold green eyes, the dead grey-green, the lieutenant ember-black, Sprigg a mushroom-grey elder.
  grue: pal({ K: 0x100820, p: 0x302048, P: 0x504078, Q: 0x7868a8, R: 0xa898d0, w: 0x201838, y: 0x60f0a0, Y: 0xb0f8d0, Z: 0xf8f8f8, b: 0x484060, B: 0x8880a8, N: 0xd0c8e8, m: 0x401030 }),
  mangler: pal({ K: 0x080818, p: 0x201840, P: 0x382870, Q: 0x5848a0, R: 0x8878d0, w: 0x181030, y: 0x40e080, Y: 0xa0f8c0, Z: 0xf8f8f8, b: 0x383050, B: 0x786890, N: 0xc8c0e0, m: 0x300828 }),
  'star-seer': pal({ K: 0x100830, p: 0x401868, P: 0x6830a0, Q: 0x9858d0, R: 0xc890f8, w: 0x301048, y: 0x80f8f0, Y: 0xc8f8f8, Z: 0xf8f8f8, b: 0x504078, B: 0x9078c0, N: 0xe0d0f8, m: 0x601868 }),
  ghoul: pal({ K: 0x101810, p: 0x303828, P: 0x506048, Q: 0x789068, R: 0xa8c098, w: 0x283020, y: 0xe8e060, Y: 0xf8f8a8, Z: 0xf8f8f8, b: 0x504838, B: 0x908068, N: 0xd8d0b8, m: 0x301818 }),
  ghast: pal({ K: 0x101818, p: 0x203038, P: 0x385860, Q: 0x589098, R: 0x88c0c8, w: 0x182830, y: 0xf88060, Y: 0xf8c0a0, Z: 0xf8f8f8, b: 0x484038, B: 0x887860, N: 0xd0c8b0, m: 0x301018 }),
  lieutenant: pal({ K: 0x100808, p: 0x302018, P: 0x584030, Q: 0x907858, R: 0xd0b890, w: 0x401810, y: 0xf87820, Y: 0xf8d060, Z: 0xf8f8f8, b: 0x582010, B: 0xc85018, N: 0xf8a030, m: 0xf8e070 }),
  sprigg: pal({ K: 0x181810, p: 0x484840, P: 0x707068, Q: 0xa0a098, R: 0xd0d0c8, w: 0x383830, y: 0xf0d868, Y: 0xf8f0b0, Z: 0xf8f8f8, b: 0x806038, B: 0xb89058, N: 0xe0c088, m: 0x302018 }),
  // Chapter 2's twelve (D-364 to D-378): their map and attack-scene sprites are the art agent's exports (sprites.ts); only the turn-strip face is still a stand-in, in the dead's colours, the spirits' pale blues and the Erinyes' crimson.
  'skeleton-soldier': pal({ K: 0x181818, p: 0x585048, P: 0x908878, Q: 0xc8c0a8, R: 0xf0e8d0, w: 0x383028, y: 0xf84020, Y: 0xf8a080, Z: 0xf8f8f8, b: 0x504838, B: 0x888068, N: 0xd8d0b8, m: 0x201010 }),
  'skeleton-archer': pal({ K: 0x181818, p: 0x585048, P: 0x908878, Q: 0xc8c0a8, R: 0xf0e8d0, w: 0x383028, y: 0xf8d020, Y: 0xf8f090, Z: 0xf8f8f8, b: 0x604828, B: 0x988050, N: 0xd8d0b8, m: 0x201010 }),
  zombie: pal({ K: 0x101810, p: 0x303820, P: 0x506038, Q: 0x789058, R: 0xa8c088, w: 0x283018, y: 0xe8e060, Y: 0xf8f8a8, Z: 0xf8f8f8, b: 0x504030, B: 0x887858, N: 0xc8b890, m: 0x401818 }),
  'restless-spirit': pal({ K: 0x101828, p: 0x305068, P: 0x5890b0, Q: 0x90c8e0, R: 0xd0f0f8, w: 0x204058, y: 0xf8f8f8, Y: 0xf8f8d0, Z: 0xf8f8f8, b: 0x4878a0, B: 0x88b8d8, N: 0xe0f0f8, m: 0x182840 }),
  'mocking-reflection': pal({ K: 0x180828, p: 0x484860, P: 0x7878a0, Q: 0xa8a8d0, R: 0xe0e0f8, w: 0x303050, y: 0xc860f8, Y: 0xe8b0f8, Z: 0xf8f8f8, b: 0x585880, B: 0x9090b8, N: 0xd8d8f0, m: 0x201030 }),
  wraith: pal({ K: 0x080810, p: 0x202030, P: 0x383850, Q: 0x585878, R: 0x8888a8, w: 0x181828, y: 0x80f8d0, Y: 0xc8f8e8, Z: 0xf8f8f8, b: 0x303040, B: 0x505068, N: 0x9090a8, m: 0x100818 }),
  shieldbearer: pal({ K: 0x181818, p: 0x484850, P: 0x707880, Q: 0xa0a8b0, R: 0xd0d8e0, w: 0x303038, y: 0xf84020, Y: 0xf8a080, Z: 0xf8f8f8, b: 0x504838, B: 0x988858, N: 0xd8c890, m: 0x201010 }),
  torchbearer: pal({ K: 0x181010, p: 0x483828, P: 0x786048, Q: 0xa89070, R: 0xd8c098, w: 0x302018, y: 0xf88020, Y: 0xf8d060, Z: 0xf8f8f8, b: 0x582810, B: 0xc85018, N: 0xf8a030, m: 0x301010 }),
  erinyes: pal({ K: 0x200810, p: 0x601020, P: 0xa01830, Q: 0xd03850, R: 0xf88080, w: 0x401018, y: 0xf8d020, Y: 0xf8f080, Z: 0xf8f8f8, b: 0x402028, B: 0x783040, N: 0xd89090, m: 0xf8c040 }),
  // Chapter 3 (stand-ins): crocodiles river-green, snakes olive with a gold eye, the cursed founders stone-grey (medusa) and tarnished gold (lamia), satyrs russet, Sombra's guest look tabaxi amber.
  'giant-crocodile': pal({ K: 0x101808, p: 0x203818, P: 0x386030, Q: 0x589048, R: 0x90c078, w: 0x182810, y: 0xf8d020, Y: 0xf8f080, Z: 0xf8f8f8, b: 0x504828, B: 0x988850, N: 0xe0d8a8, m: 0x401810 }),
  'giant-snake': pal({ K: 0x181808, p: 0x484818, P: 0x707028, Q: 0xa0a040, R: 0xd0d078, w: 0x303010, y: 0xf8c020, Y: 0xf8f080, Z: 0xf8f8f8, b: 0x584830, B: 0xa08858, N: 0xe8d8a0, m: 0x601818 }),
  'cursed-sylvari': pal({ K: 0x181820, p: 0x383840, P: 0x606068, Q: 0x9090a0, R: 0xc8c8d8, w: 0x282830, y: 0x60f080, Y: 0xb0f8c0, Z: 0xf8f8f8, b: 0x485840, B: 0x78a068, N: 0xc0e0a8, m: 0x301830 }),
  'cursed-solara': pal({ K: 0x201808, p: 0x584010, P: 0x907020, Q: 0xc8a038, R: 0xf0d070, w: 0x403008, y: 0xf8f8f8, Y: 0xf8f8c0, Z: 0xf8f8f8, b: 0x604030, B: 0xa07858, N: 0xe8c8a8, m: 0x601818 }),
  satyr: pal({ K: 0x201008, p: 0x582810, P: 0x904820, Q: 0xc07840, R: 0xe8a870, w: 0x401808, y: 0xe8d040, Y: 0xf8f090, Z: 0xf8f8f8, b: 0x383028, B: 0x686050, N: 0xd8c8a8, m: 0x301010 }),
  'sombra-guest': pal({ K: 0x181030, p: 0x383898, P: 0x5858c8, Q: 0x9090f0, R: 0xc0c0f8, w: 0x202060, y: 0xf0c868, Y: 0xf8e8a8, Z: 0xf8f8f8, b: 0x805820, B: 0xc08838, N: 0xf0d8a0, m: 0x402010 }),
  // Chapter 3 (face stand-ins only; their map and attack-scene sprites are the approved ones): the witches' faces borrow the older stand-ins' colours, the new creatures get their own.
  sylvarie: pal({ K: 0x181820, p: 0x383840, P: 0x606068, Q: 0x9090a0, R: 0xc8c8d8, w: 0x282830, y: 0x60f080, Y: 0xb0f8c0, Z: 0xf8f8f8, b: 0x485840, B: 0x78a068, N: 0xc0e0a8, m: 0x301830 }),
  solara: pal({ K: 0x201808, p: 0x584010, P: 0x907020, Q: 0xc8a038, R: 0xf0d070, w: 0x403008, y: 0xf8f8f8, Y: 0xf8f8c0, Z: 0xf8f8f8, b: 0x604030, B: 0xa07858, N: 0xe8c8a8, m: 0x601818 }),
  azirssa: pal({ K: 0x201808, p: 0x604818, P: 0xa07828, Q: 0xd8b040, R: 0xf8e888, w: 0x483010, y: 0xf8f8f8, Y: 0xf8f8c8, Z: 0xf8f8f8, b: 0x805028, B: 0xc09050, N: 0xf0d8a0, m: 0x601818 }),
  morgana: pal({ K: 0x201020, p: 0x502048, P: 0x883878, Q: 0xc060b0, R: 0xf0a0e0, w: 0x381030, y: 0xf8f0a0, Y: 0xf8f8d8, Z: 0xf8f8f8, b: 0x583050, B: 0x987088, N: 0xe0c8d8, m: 0x301018 }),
  redcap: pal({ K: 0x201008, p: 0x601810, P: 0xa02818, Q: 0xd04828, R: 0xf08060, w: 0x401008, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x383030, B: 0x686060, N: 0xd8b898, m: 0x301010 }),
  sprite: pal({ K: 0x101820, p: 0x204838, P: 0x388868, Q: 0x60c898, R: 0xa8f0c8, w: 0x183028, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x486030, B: 0x88a050, N: 0xf0d8b0, m: 0x402018 }),
  dryad: pal({ K: 0x101808, p: 0x284018, P: 0x487030, Q: 0x70a850, R: 0xa8d890, w: 0x183010, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x504028, B: 0x887048, N: 0xe0d0a0, m: 0x401810 }),
  'faerie-dragon': pal({ K: 0x201008, p: 0x702010, P: 0xb04018, Q: 0xe07038, R: 0xf8b878, w: 0x501808, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x683010, B: 0xb86030, N: 0xf0b078, m: 0x401008 }),
  quickling: pal({ K: 0x181018, p: 0x403048, P: 0x685878, Q: 0x9888a8, R: 0xc8b8d8, w: 0x282030, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x504838, B: 0x908068, N: 0xd8c8a8, m: 0x301820 }),
  // Chapter 4 (stand-ins): the coven in night-purple (Greensong), sun-gold (Azirsa) and rose (Morgana), the gargoyle slate, the hyena tawny.
  greensong: pal({ K: 0x101820, p: 0x203838, P: 0x386058, Q: 0x58a088, R: 0x98d8b8, w: 0x182828, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x584830, B: 0xa08858, N: 0xe0d0a0, m: 0x401828 }),
  'azirsa-hag': pal({ K: 0x201808, p: 0x604818, P: 0xa07828, Q: 0xd8b040, R: 0xf8e888, w: 0x483010, y: 0xf8f8f8, Y: 0xf8f8c8, Z: 0xf8f8f8, b: 0x805028, B: 0xc09050, N: 0xf0d8a0, m: 0x601818 }),
  'morgana-hag': pal({ K: 0x201020, p: 0x502048, P: 0x883878, Q: 0xc060b0, R: 0xf0a0e0, w: 0x381030, y: 0xf8f0a0, Y: 0xf8f8d8, Z: 0xf8f8f8, b: 0x583050, B: 0x987088, N: 0xe0c8d8, m: 0x301018 }),
  gargoyle: pal({ K: 0x181820, p: 0x383840, P: 0x585868, Q: 0x808098, R: 0xb0b0c8, w: 0x282838, y: 0xf84020, Y: 0xf8a080, Z: 0xf8f8f8, b: 0x303038, B: 0x606070, N: 0xa0a0b8, m: 0x201018 }),
  hyena: pal({ K: 0x201808, p: 0x584018, P: 0x907030, Q: 0xc8a050, R: 0xf0d088, w: 0x403010, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x382818, B: 0x685030, N: 0xd8c8a0, m: 0x601818 }),
  // Chapter 5 (stand-ins): Emberspost's garden and mine. Rowena in her guest armour, the ethereal and the elemental in their elements.
  'rowena-guest': pal({ K: 0x181830, p: 0x303878, P: 0x5058b8, Q: 0x8090e8, R: 0xc0d0f8, w: 0x202860, y: 0xf8e870, Y: 0xf8f8b8, Z: 0xf8f8f8, b: 0x806018, B: 0xd8b038, N: 0xf8c8a0, m: 0x402018 }),
  'ethereal-scorpion': pal({ K: 0x101828, p: 0x203858, P: 0x3860a0, Q: 0x70a0e0, R: 0xb8e0f8, w: 0x182848, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x284870, B: 0x6890c0, N: 0xc0e0f8, m: 0x182040 }),
  'invisible-stalker': pal({ K: 0x182020, p: 0x385048, P: 0x588078, Q: 0x90c0b8, R: 0xd0f0e8, w: 0x283838, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x486860, B: 0x88b0a8, N: 0xe0f8f0, m: 0x203030 }),
  'elemental-warrior': pal({ K: 0x201008, p: 0x702008, P: 0xb83810, Q: 0xf87020, R: 0xf8c050, w: 0x501808, y: 0xf8f8a0, Y: 0xf8f8d8, Z: 0xf8f8f8, b: 0x383030, B: 0x686060, N: 0xa09898, m: 0x301008 }),
  'earth-elemental-knight': pal({ K: 0x181010, p: 0x403828, P: 0x686048, Q: 0x988868, R: 0xc8c098, w: 0x302818, y: 0xf8c840, Y: 0xf8f090, Z: 0xf8f8f8, b: 0x504838, B: 0x807860, N: 0xb0a888, m: 0x201808 }),
  auromvax: pal({ K: 0x201808, p: 0x786010, P: 0xb89020, Q: 0xf0c838, R: 0xf8f090, w: 0x584808, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x906820, B: 0xd8a838, N: 0xf8e088, m: 0x502808 }),
  'fire-mephit': pal({ K: 0x201008, p: 0x881808, P: 0xd03010, Q: 0xf87038, R: 0xf8c070, w: 0x601008, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x683010, B: 0xb86030, N: 0xf0b078, m: 0x401008 }),
  // Chapter 6 (stand-ins): the Seven Eyes and Assam's devils.
  'seven-eyes-assassin': pal({ K: 0x181018, p: 0x302838, P: 0x504860, Q: 0x807898, R: 0xb8b0d0, w: 0x201828, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x403850, B: 0x706888, N: 0xc0b8d8, m: 0x281828 }),
  'seven-eyes-crossbow': pal({ K: 0x101818, p: 0x203840, P: 0x386068, Q: 0x6098a0, R: 0xa0d0d8, w: 0x182830, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x305058, B: 0x5888a0, N: 0xb0e0e8, m: 0x182028 }),
  'seven-eyes-hexer': pal({ K: 0x100830, p: 0x281868, P: 0x4838a8, Q: 0x7868e0, R: 0xb8b0f8, w: 0x180848, y: 0xf8f8c0, Y: 0xf8f8f0, Z: 0xf8f8f8, b: 0x383078, B: 0x6860b8, N: 0xd0c8f8, m: 0x201040 }),
  'father-assam': pal({ K: 0x201008, p: 0x801810, P: 0xc83018, Q: 0xf87028, R: 0xf8c860, w: 0x580808, y: 0xf8f860, Y: 0xf8f8b8, Z: 0xf8f8f8, b: 0xa07018, B: 0xe0b838, N: 0xf8d8a0, m: 0x401008 }),
  'brimstone-lemure': pal({ K: 0x201008, p: 0x584028, P: 0x887048, Q: 0xb8a070, R: 0xe0d0a0, w: 0x403018, y: 0xf8a020, Y: 0xf8e060, Z: 0xf8f8f8, b: 0x704828, B: 0xa87850, N: 0xd8b890, m: 0x381808 }),
  'pit-imp': pal({ K: 0x200810, p: 0x781828, P: 0xb02840, Q: 0xe85068, R: 0xf8a0b0, w: 0x500818, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x602030, B: 0x984058, N: 0xf0b0b8, m: 0x381018 }),
  // Chapter 7 (stand-ins): the drowned dead, the courtyard's growths and the island's beasts.
  'assassin-vine': pal({ K: 0x102008, p: 0x204818, P: 0x388028, Q: 0x60b040, R: 0xa8e078, w: 0x183810, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x504020, B: 0x887040, N: 0xc0a870, m: 0x301008 }),
  'corpse-flower': pal({ K: 0x201018, p: 0x602048, P: 0x983070, Q: 0xd060a0, R: 0xf8a8d0, w: 0x401030, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x385020, B: 0x688840, N: 0xa8c070, m: 0x300818 }),
  'drowned-trooper': pal({ K: 0x081820, p: 0x204050, P: 0x386880, Q: 0x6098b0, R: 0xa8d0e0, w: 0x183040, y: 0xa0f8f0, Y: 0xe0f8f8, Z: 0xf8f8f8, b: 0x486068, B: 0x7890a0, N: 0xb8d0d8, m: 0x102028 }),
  'drowned-assassin': pal({ K: 0x081018, p: 0x183038, P: 0x285868, Q: 0x488898, R: 0x88c0d0, w: 0x102830, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x385058, B: 0x608088, N: 0xa0c0c8, m: 0x101820 }),
  'drowned-master': pal({ K: 0x080818, p: 0x182860, P: 0x2848a0, Q: 0x5078d8, R: 0xa0c0f8, w: 0x101840, y: 0x90f8e8, Y: 0xe0f8f8, Z: 0xf8f8f8, b: 0x404868, B: 0x7080a0, N: 0xc0c8e0, m: 0x081020 }),
  'undead-tyrannosaur': pal({ K: 0x101810, p: 0x384830, P: 0x587048, Q: 0x88a068, R: 0xc0d098, w: 0x283820, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0xa89878, B: 0xd8c8a0, N: 0xf0e8c8, m: 0x401818 }),
  peryton: pal({ K: 0x181008, p: 0x584020, P: 0x886030, Q: 0xb89050, R: 0xe8c880, w: 0x483018, y: 0xf8f8f8, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x706040, B: 0xa89868, N: 0xd8d0a8, m: 0x401810 }),
  // Chapter 8 (stand-ins): the guests, the maggots and the Training Pit's constructs.
  'deft-guest': pal({ K: 0x181018, p: 0x302048, P: 0x584088, Q: 0x8868c8, R: 0xc0a8f8, w: 0x201830, y: 0xc090f8, Y: 0xe8d0f8, Z: 0xf8f8f8, b: 0x181820, B: 0x383848, N: 0xe0b890, m: 0x302018 }),
  'hrothgar-guest': pal({ K: 0x181010, p: 0x504028, P: 0x806840, Q: 0xb89860, R: 0xe8d098, w: 0x383028, y: 0xf0d868, Y: 0xf8f0b0, Z: 0xf8f8f8, b: 0x909090, B: 0xc8c8c8, N: 0xe8b890, m: 0x302018 }),
  'eldritch-maggot': pal({ K: 0x180820, p: 0x483058, P: 0x785890, Q: 0xb090d0, R: 0xe0c8f8, w: 0x302040, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x584868, B: 0x887098, N: 0xc8b0d8, m: 0x201030 }),
  'maggot-spitter': pal({ K: 0x101818, p: 0x304048, P: 0x508088, Q: 0x78b8b8, R: 0xb0e8e0, w: 0x203038, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x485860, B: 0x788890, N: 0xb0c8d0, m: 0x102028 }),
  'swarm-maggot': pal({ K: 0x201010, p: 0x683030, P: 0xa05050, Q: 0xd88080, R: 0xf8c0b8, w: 0x482020, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x785050, B: 0xa88080, N: 0xd8b8b0, m: 0x301010 }),
  'brood-maggot': pal({ K: 0x181008, p: 0x585018, P: 0x888828, Q: 0xb8b848, R: 0xe8e890, w: 0x383010, y: 0xf8f860, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x686038, B: 0x989060, N: 0xc8c090, m: 0x282008 }),
  'construct-puncher': pal({ K: 0x181010, p: 0x484038, P: 0x787060, Q: 0xa8a090, R: 0xd8d0c0, w: 0x302820, y: 0xf8b840, Y: 0xf8e098, Z: 0xf8f8f8, b: 0x685848, B: 0x988870, N: 0xc8b898, m: 0x282018 }),
  'construct-archer': pal({ K: 0x101018, p: 0x303848, P: 0x506878, Q: 0x7898b0, R: 0xb0d0e0, w: 0x202830, y: 0x60e0f8, Y: 0xb8f0f8, Z: 0xf8f8f8, b: 0x485058, B: 0x788890, N: 0xb0c0c8, m: 0x182028 }),
  'construct-bomb': pal({ K: 0x201008, p: 0x602818, P: 0xa04828, Q: 0xd87848, R: 0xf8b890, w: 0x401810, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x805838, B: 0xb08858, N: 0xe0b888, m: 0x301008 }),
  // Chapter 9 (stand-ins): Drev, the cellar, Harsk and the logging road.
  'drev-guest': pal({ K: 0x101820, p: 0x203050, P: 0x385078, Q: 0x6088b0, R: 0xa8c8e8, w: 0x182030, y: 0xe0e0f0, Y: 0xf8f8f8, Z: 0xf8f8f8, b: 0x707880, B: 0xa0a8b0, N: 0xe0b890, m: 0x302018 }),
  'druid-shaman': pal({ K: 0x101810, p: 0x284018, P: 0x487030, Q: 0x78a850, R: 0xb8e090, w: 0x182810, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x584020, B: 0x907048, N: 0xd0b890, m: 0x302010 }),
  'chain-devil': pal({ K: 0x180808, p: 0x501818, P: 0x883030, Q: 0xc05050, R: 0xf09090, w: 0x300808, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x484850, B: 0x808090, N: 0xc0c0d0, m: 0x200808 }),
  'trust-sellsword': pal({ K: 0x101818, p: 0x203830, P: 0x386058, Q: 0x609888, R: 0xa0d0c0, w: 0x182820, y: 0xf8d040, Y: 0xf8f090, Z: 0xf8f8f8, b: 0x585048, B: 0x908878, N: 0xd0a880, m: 0x302018 }),
  'goliath-soldier': pal({ K: 0x181010, p: 0x483828, P: 0x786048, Q: 0xa89070, R: 0xd8c8a0, w: 0x302018, y: 0xf8d040, Y: 0xf8f090, Z: 0xf8f8f8, b: 0x707078, B: 0xa8a8b0, N: 0xb09888, m: 0x281810 }),
  'callista-vohn': pal({ K: 0x180818, p: 0x401848, P: 0x703078, Q: 0xa860b0, R: 0xe0a8f0, w: 0x280830, y: 0xf8d040, Y: 0xf8f090, Z: 0xf8f8f8, b: 0x786870, B: 0xb0a0a8, N: 0xb8a898, m: 0x281020 }),
  'corrupted-wolf': pal({ K: 0x101018, p: 0x303040, P: 0x505870, Q: 0x8088a8, R: 0xc0c8e0, w: 0x202030, y: 0xf84848, Y: 0xf8a0a0, Z: 0xf8f8f8, b: 0x484858, B: 0x787890, N: 0xb0b0c8, m: 0x401020 }),
  'corrupted-boar': pal({ K: 0x181008, p: 0x483020, P: 0x785038, Q: 0xa87850, R: 0xd8b088, w: 0x302010, y: 0xf84848, Y: 0xf8a0a0, Z: 0xf8f8f8, b: 0x706050, B: 0xa89880, N: 0xe0d0b0, m: 0x401810 }),
  'corrupted-bear': pal({ K: 0x100808, p: 0x302018, P: 0x584030, Q: 0x886850, R: 0xb89878, w: 0x201810, y: 0xf84848, Y: 0xf8a0a0, Z: 0xf8f8f8, b: 0x585048, B: 0x888078, N: 0xc8c0a8, m: 0x401010 }),
  // Chapter 10 (stand-ins): the gate, the roots and Sallow.
  'trust-captain': pal({ K: 0x101818, p: 0x183030, P: 0x285850, Q: 0x509080, R: 0x90d0b8, w: 0x102020, y: 0xf8e060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x706858, B: 0xa89880, N: 0xd8b890, m: 0x302018 }),
  'awakened-tree': pal({ K: 0x100808, p: 0x382818, P: 0x685030, Q: 0x907848, R: 0xc0a870, w: 0x183818, y: 0xf8b830, Y: 0xf8e090, Z: 0xf8f8f8, b: 0x486828, B: 0x78a050, N: 0xb0d080, m: 0x281808 }),
  'root-lasher': pal({ K: 0x081008, p: 0x184018, P: 0x387018, Q: 0x68a838, R: 0xa8e068, w: 0x082810, y: 0xf8f860, Y: 0xf8f8b8, Z: 0xf8f8f8, b: 0x584020, B: 0x886838, N: 0xc0a068, m: 0x203008 }),
  'thorn-bloom': pal({ K: 0x180818, p: 0x602048, P: 0xa03878, Q: 0xd868a8, R: 0xf8b0d8, w: 0x284018, y: 0xf8f060, Y: 0xf8f8b0, Z: 0xf8f8f8, b: 0x386028, B: 0x68a048, N: 0xb0e078, m: 0x401030 }),
  sallow: pal({ K: 0x081008, p: 0x183818, P: 0x306830, Q: 0x58a048, R: 0xa0d878, w: 0x102810, y: 0xf88020, Y: 0xf8d060, Z: 0xf8f8f8, b: 0x806038, B: 0xb89050, N: 0xe8c880, m: 0x301808 }),
};
export const MONSTER_IDS = Object.keys(MONSTER_PALETTES);

/** The Gloomling's frames as index data (identical for every monster; only the palette differs). */
export const monsterFrames = () => {
  const mini = blank(16, 16);
  const o = outline(FIEND_MINI, 'K');
  for (let y = 0; y < o.h; y++) for (let x = 0; x < o.w; x++) mini.set(x, y + 1, o.get(x, y));
  return { map: fiendFrames(), battle: fiendBattleFrames(), face: mini };
};

export function generatePlaceholderMonsters(scene: Phaser.Scene): void {
  const f = monsterFrames();
  for (const [id, p] of Object.entries(MONSTER_PALETTES)) {
    sheetFromFrames(scene, MonsterKey.map(id), f.map, p, MAP_SPRITE_W, MAP_SPRITE_H);
    sheetFromFrames(scene, MonsterKey.battle(id), f.battle, p, BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE);
    sheetFromFrames(scene, MonsterKey.face(id), [f.face], p, 16, 16);
  }
}
