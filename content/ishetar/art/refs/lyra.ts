import type { Img, Palette } from '../../../../src/art/pixel';
import { blob, capsule, chain, compose, flipStamp, line, pin, poly, slab, type Pt, type RigLayer } from '../../../../src/art/rig';
import { S, SIDES, dots, layer, m, recolor, st, type HeroRef } from './common';

/**
 * LYRA, wood elf cleric of the Dawnfather: healer and support (heroes.md). From the player's
 * portrait: long wavy copper hair, long elf ears, freckles, bronze-gold plate (big layered
 * pauldrons, gorget, vambraces) over grey mail, a white surcoat with the gold sun, a brown belt,
 * a teacup, and the tall sun-headed morningstar. Armored: the heaviest silhouette, the highest
 * Defense and Resilience.
 */
export const LYRA_PAL: Palette = {
  K: 0x301820, // ink
  h: 0x802010,
  H: 0xc84818,
  I: 0xf07830, // copper hair
  s: 0xe09070,
  S: 0xf8c8a0, // skin
  y: 0x683018,
  Y: 0xa06828,
  z: 0xd0a040,
  Z: 0xf0e098, // bronze-gold plate, the sun
  t: 0xa8a090,
  T: 0xe0d8c0,
  U: 0xf8f8f0, // white surcoat, teacup
  c: 0x585060,
  C: 0x807888, // mail
  L: 0x784828, // belt, haft
};
const OUT: Record<string, string> = { '*': 'K' };
const GOLD = 'yYzZ';
const HAIR = 'hHI';

export const LYRA_JOINTS = {
  neck: [31.5, 26] as Pt,
  shoulderL: [24, 30] as Pt,
  elbowL: [21.5, 36.5] as Pt,
  wristL: [20.5, 42] as Pt,
  /** Her right hand is raised to hold the teacup in front of her. */
  cupWrist: [24, 39] as Pt,
  hipL: [28.5, 44] as Pt,
  kneeL: [28, 51] as Pt,
  ankleL: [27.5, 56.5] as Pt,
  /** The haft's line through her left hand: the weapon is a part pinned here. */
  haftTop: [45, 16] as Pt,
  haftFoot: [45, 59] as Pt,
};

const FACE = st(
  `
  ....hhhhhhhh....
  ..hhHHIIHHHHhh..
  .hHHIIHHHHHHHHh.
  hHHIIHHHhHHHHHHh
  hHIHHHHhsHHHHHHh
  hHHHHHhsSsHHHHhh
  hHHHHhsSSSsHHHhh
  hHHHhsSSSSSsHHhh
  hHHhsSSSSSSSsHhh
  hHhsSKKSSSSKKShh
  hHhsSKUSSSSUKShh
  hhhsSSSSSSSSSShh
  .hhsSsSSssSSsSh.
  .hhsSSSSSSSSSSh.
  ..hhsSSSssSSSh..
  ...hhsSSSSSSs...
  .......ssss.....
`,
  8,
  16,
);
const EAR_L = st(
  `
  S....
  sS...
  .sSS.
  ..sSS
  ...ss
`,
  4,
  4,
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
const SABATON = st(
  `
  .YzzzY.
  YzZZzzY
  YzzzzYy
  yyyyyyy
`,
  3,
  0,
);

/** The sun-headed morningstar (canon gear, Ch8: from Vero and Deft). */
function sunHead(l: Img, c: Pt): void {
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4 - Math.PI / 2;
    poly(l, [[c[0] + Math.cos(a - 0.35) * 3, c[1] + Math.sin(a - 0.35) * 3], [c[0] + Math.cos(a) * 7, c[1] + Math.sin(a) * 7], [c[0] + Math.cos(a + 0.35) * 3, c[1] + Math.sin(a + 0.35) * 3]], i % 2 ? 'Y' : 'z');
  }
  blob(l, [{ cx: c[0], cy: c[1], rx: 3.6, ry: 3.6 }], GOLD);
  dots(l, [[Math.round(c[0]) - 1, Math.round(c[1]) - 1]], 'Z');
}
/** A plain flanged mace head: what she carries before the morningstar. */
function plainHead(l: Img, c: Pt): void {
  blob(l, [{ cx: c[0], cy: c[1], rx: 3.2, ry: 3.6 }], 'cCU');
  for (const dx of [-3, 0, 3]) line(l, [c[0] + dx, c[1] - 3], [c[0] + dx, c[1] + 3], dx < 0 ? 'C' : 'c');
}

function lyraFront(weapon: 'sun' | 'plain'): Img {
  const J = LYRA_JOINTS;
  const layers: RigLayer[] = [
    // long hair falling behind the shoulders
    layer(OUT, (l) => {
      blob(l, [
        { cx: 31.5, cy: 22, rx: 10, ry: 9 },
        { cx: 31.5, cy: 31, rx: 10.5, ry: 8 },
      ], HAIR);
      for (let y = 30; y < 40; y++) if ((y & 1) === 0) recolor(l, 20, y, 43, y, { I: 'H' });
    }),
    // mail legs, plated greaves, sabatons
    layer(OUT, (l) => {
      for (const f of SIDES) {
        capsule(l, f(J.hipL), f(J.kneeL), 3.1, 2.8, 'cC');
        capsule(l, [f(J.kneeL)[0], J.kneeL[1] + 1], f(J.ankleL), 2.8, 2.5, GOLD);
        blob(l, [{ cx: f(J.kneeL)[0], cy: J.kneeL[1] + 0.5, rx: 2.3, ry: 1.6 }], 'YzZ');
        pin(l, SABATON, f(J.ankleL));
      }
    }),
    // plated skirt (tassets)
    layer(OUT, (l) => {
      slab(l, [[24.5, 43], [38.5, 43], [39.5, 48], [23.5, 48]], GOLD, { tilt: 0.1 });
      line(l, [31.5, 44], [31.5, 48], 'y');
      line(l, [27.5, 44], [27, 48], 'Y');
      line(l, [35.5, 44], [36, 48], 'Y');
    }),
    // white surcoat over the breastplate, with the Dawnfather's sun
    layer(OUT, (l) => {
      slab(l, [[24.5, 28.5], [38.5, 28.5], [38, 44], [25, 44]], 'tTU', { tilt: -0.3 });
      const c: Pt = [31.5, 35];
      for (let i = 0; i < 8; i++) {
        const a = (i * Math.PI) / 4 - Math.PI / 2;
        line(l, [c[0] + Math.cos(a) * 2, c[1] + Math.sin(a) * 2], [c[0] + Math.cos(a) * (i % 2 ? 4 : 5.5), c[1] + Math.sin(a) * (i % 2 ? 4 : 5.5)], i % 2 ? 'z' : 'Y');
      }
      blob(l, [{ cx: c[0], cy: c[1], rx: 2.6, ry: 2.6 }], 'YzZ');
      for (let x = 25; x <= 38; x++) {
        l.set(x, 42, 'L');
        l.set(x, 43, 'L');
      }
      dots(l, [[31, 42], [32, 42], [31, 43], [32, 43]], 'z');
    }),
    // gorget
    layer(OUT, (l) => blob(l, [{ cx: 31.5, cy: 28, rx: 5.5, ry: 2.2 }], GOLD)),
    // arms: mail sleeves, gold vambraces, bare hands; layered pauldrons over the shoulders
    layer(OUT, (l) => {
      SIDES.forEach((f, side) => {
        const wrist = side ? f(J.wristL) : J.cupWrist;
        capsule(l, f(J.shoulderL), f(J.elbowL), 2.6, 2.3, 'cC');
        capsule(l, f(J.elbowL), wrist, 2.5, 2.3, GOLD);
        if (side) pin(l, flipStamp(HAND), wrist);
      });
    }),
    layer(OUT, (l) => {
      for (const f of SIDES) {
        blob(l, [{ cx: f([23, 30.5])[0], cy: 30.5, rx: 4.6, ry: 3.6 }], GOLD);
        blob(l, [{ cx: f([22.5, 33.5])[0], cy: 33.5, rx: 3.6, ry: 2.2 }], GOLD);
      }
    }),
    // head, ears, front locks over the shoulders
    layer(OUT, (l) => {
      pin(l, EAR_L, [24, 19]);
      pin(l, flipStamp(EAR_L), m([24, 19]));
    }),
    layer(OUT, (l) => {
      pin(l, FACE, J.neck);
      dots(l, [[27, 21], [28, 22], [35, 21], [36, 22]], 's');
    }),
    layer(OUT, (l) => {
      const lock: Pt[] = [[24.5, 23], [23.8, 26.5], [24.8, 30], [24, 33.5], [25, 37]];
      for (const f of SIDES) chain(l, lock.map(f), 1.9, 1.2, HAIR);
    }),
    // the teacup, raised in her right hand
    layer(OUT, (l) => {
      const x = Math.round(J.cupWrist[0]);
      const y = Math.round(J.cupWrist[1]);
      for (let dx = -2; dx <= 2; dx++) for (let dy = -3; dy <= -1; dy++) l.set(x + dx, y + dy, dy === -3 ? 'U' : dx === 2 ? 'T' : 'U');
      dots(l, [[x - 1, y - 1], [x, y - 1], [x + 1, y - 1]], 'T', true);
      dots(l, [[x + 3, y - 2]], 'T', true);
    }),
    layer(OUT, (l) => pin(l, HAND, J.cupWrist)),
    // the weapon: haft through her left hand, head above her shoulder
    layer(OUT, (l) => {
      line(l, J.haftTop, J.haftFoot, 'L', 2);
      for (const y of [30, 50]) dots(l, [[45, y], [46, y]], 'z', true);
      (weapon === 'sun' ? sunHead : plainHead)(l, [45.5, 10]);
      const hand = m(J.wristL);
      pin(l, flipStamp(HAND), hand);
    }),
  ];
  return compose(S, S, layers);
}

export const LYRA: HeroRef = {
  id: 'lyra',
  name: 'Lyra',
  key: 'ref-lyra',
  title: 'Wood elf cleric of the Dawnfather',
  role: 'Healer and support: long-reach heals, cleansing, group buffs, a divine burst.',
  palette: LYRA_PAL,
  joints: LYRA_JOINTS,
  draw: () => lyraFront('sun'),
  variants: [{ id: 'early', label: 'before the sun morningstar', draw: () => lyraFront('plain') }],
  source: 'Character Portraits/Lyra Portrait.png',
  notes: {
    kept: [
      'Long wavy copper hair, the long elf ears, freckles.',
      'Bronze-gold plate (big layered pauldrons, gorget, vambraces) over grey mail; the white surcoat with the Dawnfather\'s gold sun; the brown belt.',
      'The teacup, raised in her right hand, and the tall sun-headed morningstar.',
    ],
    simplified: [
      'Her closed, sipping eyes become calm open eyes: the battle frames need her looking at the fight.',
      'The cup is a few pixels of white; the morningstar\'s head is a sun disc with eight spikes.',
      'Below the waist (not in the portrait) the armour is invented to match: tassets, mail thighs, greaves, sabatons.',
    ],
    dropped: [
      'The greenhouse background.',
      'The sun morningstar is canon gear from Chapter 8 (Vero and Deft), so it\'s a part swap: until then she carries a plain flanged mace on the same haft.',
    ],
  },
};

