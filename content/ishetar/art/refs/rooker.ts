import type { Img, Palette } from '../../../../src/art/pixel';
import { blob, capsule, compose, flipStamp, line, pin, poly, slab, type Pt, type RigLayer } from '../../../../src/art/rig';
import { S, SIDES, dots, layer, recolor, st, type HeroRef } from './common';

/**
 * ROOKER, old human warlock and sorcerer: ranged damage, the party's area burst (heroes.md). From
 * the player's portrait: a tall floppy blue wizard hat with gold stars, long grey hair and a long
 * beard, wide staring eyes over dark bags, a gaunt pale face, a navy robe strewn with gold stars,
 * and long bony fingers with yellowed nails and rings. Thin and fragile: the lowest Defense.
 */
export const ROOKER_PAL: Palette = {
  K: 0x080818, // ink
  r: 0x182048,
  R: 0x283880,
  q: 0x3858a8,
  Q: 0x6088c8, // robe and hat
  y: 0xc89028,
  Y: 0xf8e070, // stars, nails, rings
  n: 0x707088,
  b: 0xa8a0b8,
  B: 0xd8d8e0,
  W: 0xf8f8f8, // hair, beard, eye whites
  o: 0x806878, // eye bags, deep skin shadow
  p: 0xc0a098,
  P: 0xe8c8b8, // pale skin
  e: 0x40c070, // ring gem
};
const OUT: Record<string, string> = { '*': 'K' };
const ROBE = 'rRq';
const HAT = 'RqQ';
const HAIR = 'nbBW';

export const ROOKER_JOINTS = {
  neck: [31.5, 28] as Pt,
  shoulderL: [25.5, 31] as Pt,
  elbowL: [23, 37] as Pt,
  wristL: [22, 43] as Pt,
  hipL: [29, 45] as Pt,
  kneeL: [28.5, 51] as Pt,
  ankleL: [28, 56.5] as Pt,
  /** The hat's crown and its drooping tip. */
  hatTip: [44, 3] as Pt,
};

const FACE = st(
  `
  .nbbbbbbbbbbbbn.
  nbPPPPPPPPPPPPbn
  nbBBBBpPPpBBBBbn
  nbpWWWpPPpWWWpbn
  nbpWKWpPPpWKWpbn
  nbpoooPPPPooopbn
  nbbpPPPpPPPPpbbn
  nbbppPPpPPPppbbn
  nbBbpPPpppPpbBbn
  .nbBBbBpPBbBBbn.
  .nbBBbbKKKbBBbn.
  .nbBBBBBBBBBBbn.
`,
  8,
  9,
);
const HAND = st(
  `
  .pPP.
  pPPPp
  pPpPp
  p.p.p
  p.p.p
  y.y.y
`,
  2,
  0,
);
const SHOE = st(
  `
  ..rRRr..
  .rRqqRr.
  rrrrrrrr
`,
  4,
  0,
);

function hat(): RigLayer {
  const J = ROOKER_JOINTS;
  return layer(OUT, (l) => {
    // cone, bending to his left at the tip
    slab(l, [[24.5, 16], [38.5, 16], [37, 9], [40, 4], J.hatTip, [37.5, 6], [33, 9], [27, 13]], HAT, { tilt: -0.5 });
    // brim
    blob(l, [{ cx: 31.5, cy: 16.5, rx: 13.5, ry: 2.6 }], HAT);
    recolor(l, 17, 17, 46, 19, { Q: 'q', q: 'R' });
    // stars
    for (const [x, y] of [[29, 12], [35, 10], [33, 15], [27, 16], [40, 6], [22, 17]] as Pt[]) dots(l, [[x, y]], 'Y');
    for (const [x, y] of [[29, 12], [35, 10]] as Pt[]) dots(l, [[x - 1, y], [x + 1, y], [x, y - 1], [x, y + 1]], 'y');
  });
}

function rookerFront(): Img {
  const J = ROOKER_JOINTS;
  const layers: RigLayer[] = [
    // long grey hair down his back and past his shoulders
    layer(OUT, (l) => {
      blob(l, [{ cx: 31.5, cy: 27, rx: 9.5, ry: 9 }], HAIR);
      for (let x = 22; x <= 41; x += 2) recolor(l, x, 20, x, 36, { W: 'B', B: 'b' });
    }),
    layer(OUT, (l) => {
      for (const f of SIDES) pin(l, SHOE, [f(J.ankleL)[0], 57]);
    }),
    // the robe, floor length, strewn with gold stars
    layer(OUT, (l) => {
      slab(l, [[25, 30], [38, 30], [42.5, 58], [20.5, 58]], ROBE, { tilt: -0.1 });
      line(l, [31.5, 44], [31.5, 58], 'r');
      for (const [x, y] of [[24, 50], [37, 47], [28, 55], [40, 55], [33, 52], [26, 41], [38, 38]] as Pt[]) dots(l, [[x, y]], 'Y');
      for (let x = 21; x <= 42; x++) if (l.filled(x, 57)) l.set(x, 57, 'r');
    }),
    // bell sleeves, bony hands with long nails and rings
    layer(OUT, (l) => {
      SIDES.forEach((f, side) => {
        capsule(l, f(J.shoulderL), f(J.elbowL), 2.6, 2.6, ROBE);
        capsule(l, f(J.elbowL), [f(J.wristL)[0], J.wristL[1] - 1], 2.8, 3.8, ROBE);
        pin(l, side ? flipStamp(HAND) : HAND, f(J.wristL));
      });
      dots(l, [[21, 45]], 'Y');
      dots(l, [[42, 45]], 'e');
    }),
    // the long beard over the chest
    layer(OUT, (l) => {
      poly(l, [[26, 26], [37, 26], [36, 36], [33.5, 44], [31.5, 46], [29.5, 44], [27, 36]], 'B');
      for (const x of [28, 30, 33, 35]) line(l, [x, 29], [x + (x < 31.5 ? 1 : -1), 43], 'b');
      for (const x of [29, 34]) line(l, [x, 27], [x, 34], 'W');
      recolor(l, 32, 27, 37, 46, { W: 'B', B: 'b' });
    }),
    layer(OUT, (l) => pin(l, FACE, J.neck)),
    hat(),
  ];
  return compose(S, S, layers);
}

export const ROOKER: HeroRef = {
  id: 'rooker',
  name: 'Rooker',
  key: 'ref-rooker',
  title: 'Old human warlock and sorcerer',
  role: 'Ranged damage: the area damage and best burst, some control on the side.',
  palette: ROOKER_PAL,
  joints: ROOKER_JOINTS,
  draw: rookerFront,
  variants: [],
  source: 'Character Portraits/Rooker Portrait.png',
  notes: {
    kept: [
      'The tall floppy blue hat with gold stars and its drooping tip.',
      'Long grey hair and the long beard; wide staring eyes over dark bags; the gaunt pale face.',
      'The navy robe strewn with gold stars; long bony fingers with yellowed nails and rings (one gold, one green gem).',
    ],
    simplified: [
      'The stare is two small whites with dark pupils and a shadow row beneath.',
      'The hands hang at his sides with the fingers spread, instead of the portrait\'s raised hands.',
      'Hat and robe are two steps of one blue, so the hat stands out against the darker robe.',
    ],
    dropped: [
      'The figures and the library behind him.',
      'No staff (the portrait has none; his spells come from his hands). The mimic prosthetic arm is canon from Chapter 8, a later part swap.',
    ],
  },
};

