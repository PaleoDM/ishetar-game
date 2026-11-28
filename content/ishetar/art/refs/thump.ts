import type { Img, Palette } from '../../../../src/art/pixel';
import { blob, capsule, compose, flipStamp, line, pin, slab, type Pt, type RigLayer } from '../../../../src/art/rig';
import { S, SIDES, dots, layer, m, recolor, st, type HeroRef } from './common';

/**
 * THUMP, halfling druid: battlefield control and the party's pathfinder (heroes.md). From the
 * player's portrait: a mop of curly orange hair, pointed ears, rosy cheeks and a big grin, a mantle
 * of layered green leaves over a green tunic, a brown belt, green-striped arm wraps, a living
 * branch staff still in leaf, and a red squirrel on his shoulder. Small and stocky.
 */
export const THUMP_PAL: Palette = {
  K: 0x301820, // ink: skin, hair, wood
  k: 0x102010, // ink: leaves
  h: 0x902810,
  H: 0xd05818,
  I: 0xf09040, // hair, the squirrel
  s: 0xc87058,
  S: 0xf0a880,
  T: 0xf8d0a8, // skin, the squirrel's belly
  r: 0xe07068, // rosy cheeks
  f: 0x204020,
  F: 0x306830,
  g: 0x509038,
  G: 0x88b848, // leaves, tunic
  w: 0x603820,
  W: 0x885830,
  x: 0xb88048, // wood, leather
};
const OUT: Record<string, string> = { f: 'k', F: 'k', g: 'k', G: 'k', '*': 'K' };

export const THUMP_JOINTS = {
  neck: [31.5, 37] as Pt,
  shoulderL: [25, 40] as Pt,
  elbowL: [23, 45] as Pt,
  wristL: [21.5, 48.5] as Pt,
  hipL: [28.5, 50] as Pt,
  kneeL: [28.2, 53.5] as Pt,
  ankleL: [28, 56.5] as Pt,
  staffTop: [21, 15] as Pt,
  staffFoot: [21, 60] as Pt,
  /** The squirrel sits on his left shoulder. */
  perch: [41, 41] as Pt,
};

const HEAD = st(
  `
  ......hH.Hh.hH....
  ...hHhHIHHIHHhHh..
  ..hHIHHIIHHHIHHHh.
  .hHIIHHHHIHHHHIHHh
  .hHHHIHHHHHHIHHHh.
  hHIHHHHHHHHHHHHHHh
  hHHHhHHHHHHhHHHhHh
  .hHhsShHHhsSShHhh.
  ..hsSSSShsSSSSShh.
  ..sSSKSSSSSSKSSs..
  ..sSSKSSSSSSKSSs..
  ..srrSSSSsSSSrrs..
  ..sSSSSSSSSSSSSs..
  ...sSKSSSSSSKSs...
  ...sSSKTTTTKSSs...
  ....ssSKKKKSss....
  ......ssssss......
`,
  9,
  16,
);
const EAR_L = st(
  `
  S...
  sS..
  .sSS
  ..ss
`,
  3,
  2,
);
const HAND = st(
  `
  .sSS.
  sSSSs
  sSSSs
  .sss.
`,
  2,
  0,
);
const FOOT = st(
  `
  ..sSSs.
  .sSSSSs
  sSSSSSs
  sssssss
`,
  3,
  0,
);

/** The red squirrel on his shoulder, sitting up and facing Thump, its bushy tail curled up behind. */
const SQUIRREL = st(
  `
  ......hHH.
  .....hHIIH
  .h..hH..IH
  hHH.hH..IH
  KHHhHH.hIh
  .HTHhH.HIh
  ..HTHhhHIh
  ..HTTHHIIh
  ..hTTHHHh.
  ..hHhHhh..
`,
  3,
  9,
);
function squirrel(): RigLayer {
  return layer('K', (l) => pin(l, SQUIRREL, THUMP_JOINTS.perch));
}

function thumpFront(): Img {
  const J = THUMP_JOINTS;
  const layers: RigLayer[] = [
    // the staff: a living branch, taller than he is, still in leaf
    layer(OUT, (l) => {
      line(l, J.staffTop, J.staffFoot, 'W', 2);
      line(l, [J.staffTop[0], J.staffTop[1] + 4], [J.staffTop[0] - 3, J.staffTop[1] - 1], 'W');
      line(l, [J.staffTop[0] + 1, J.staffTop[1] + 2], [J.staffTop[0] + 4, J.staffTop[1] - 3], 'W');
      for (const [x, y] of [[17, 13], [25, 11], [21, 10], [18, 19], [25, 17]] as Pt[]) blob(l, [{ cx: x, cy: y, rx: 2, ry: 1.4 }], 'Fg');
      recolor(l, 21, 30, 22, 60, { W: 'w' });
    }),
    // short legs in breeches, big bare halfling feet
    layer(OUT, (l) => {
      for (const f of SIDES) {
        capsule(l, f(J.hipL), f(J.kneeL), 2.8, 2.5, 'wWx');
        capsule(l, f(J.kneeL), f(J.ankleL), 2.2, 2.0, 'sS');
        pin(l, FOOT, f(J.ankleL));
      }
    }),
    // tunic and belt
    layer(OUT, (l) => {
      slab(l, [[25, 39], [38, 39], [39.5, 52], [23.5, 52]], 'FgG', { tilt: -0.2 });
      for (let x = 23; x <= 40; x++) {
        l.set(x, 48, 'W');
        l.set(x, 49, 'w');
      }
      dots(l, [[30, 48], [31, 48], [32, 48], [30, 49], [32, 49]], 'x');
    }),
    // arms with striped wraps
    layer(OUT, (l) => {
      SIDES.forEach((f, side) => {
        capsule(l, f(J.shoulderL), f(J.elbowL), 2.4, 2.2, 'FgG');
        capsule(l, f(J.elbowL), f(J.wristL), 2.2, 2.0, 'fFg');
        for (let y = J.elbowL[1] + 1; y < J.wristL[1]; y += 2) recolor(l, 0, y, S - 1, y, { F: 'G', f: 'g' });
        pin(l, side ? flipStamp(HAND) : HAND, f(J.wristL));
      });
    }),
    // the leaf mantle: rows of pointed leaves, dark at the roots and lit at the tips, to the hip
    layer(OUT, (l) => {
      slab(l, [[24.5, 36], [38.5, 36], [43, 45], [20, 45]], 'fFg', { tilt: -0.4 });
      // a ragged hem of leaf points, and points sticking out over the shoulders
      for (let x = 18; x <= 45; x++) {
        const tooth = (x + 1) % 3;
        const cut = tooth === 0 ? 47 : tooth === 1 ? 45 : 44;
        for (let y = 44; y <= 47; y++) if (y <= cut && y >= 44 && x >= 20 + (y - 44) * 0.0 && x <= 43) l.set(x, y, y === cut ? 'G' : l.get(x, 43) === '.' ? '.' : 'F');
        for (let y = cut + 1; y <= 47; y++) l.set(x, y, '.');
      }
      for (const p of [[20, 40], [19, 43], [43, 40], [44, 43]] as Pt[]) dots(l, [p], 'G', true);
      // each leaf: a lit tip pixel over a dark vein
      for (let y = 38; y <= 43; y += 2)
        for (let x = 21 + (y % 4 === 0 ? 2 : 0); x <= 42; x += 4) {
          if (!l.filled(x, y) || !l.filled(x, y + 1)) continue;
          l.set(x, y + 1, 'G');
          l.set(x, y, 'f');
        }
      line(l, [29, 37], [31.5, 40], 'x');
      line(l, [34, 37], [31.5, 40], 'x');
    }),
    layer(OUT, (l) => {
      pin(l, EAR_L, [23.5, 28]);
      pin(l, flipStamp(EAR_L), m([23.5, 28]));
    }),
    layer(OUT, (l) => pin(l, HEAD, J.neck)),
    squirrel(),
  ];
  return compose(S, S, layers);
}

export const THUMP: HeroRef = {
  id: 'thump',
  name: 'Thump',
  key: 'ref-thump',
  title: 'Halfling druid',
  role: 'Battlefield control: sleeps, roots and slows, reshapes the ground, the party scout.',
  palette: THUMP_PAL,
  joints: THUMP_JOINTS,
  draw: thumpFront,
  variants: [],
  source: 'Character Portraits/Thump Portrait.png',
  notes: {
    kept: [
      'The mop of curly orange hair, pointed ears, rosy cheeks and the big grin.',
      'The mantle of layered green leaves over a green tunic, the brown belt, the green-striped arm wraps.',
      'The living branch staff still in leaf, and the red squirrel on his shoulder.',
    ],
    simplified: [
      'Halfling height, about three-quarters of the others, with a big head so his face still reads.',
      'The squirrel is a small stamp sitting up on his left shoulder; the leaves are rows of lit tips over dark veins.',
    ],
    dropped: [
      'The watering can and the garden background.',
      'His feet aren\'t in the portrait: bare halfling feet are an invention, easy to change to boots.',
    ],
  },
};
