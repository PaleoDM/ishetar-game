import type { Img, Palette } from '../../../../src/art/pixel';
import { blob, capsule, compose, featherWing, flipStamp, line, pin, slab, type Pt, type RigLayer } from '../../../../src/art/rig';
import { S, SIDES, dots, layer, lerp, m, recolor, st, type HeroRef } from './common';

/**
 * AZRAEL, aasimar rogue (soulknife): the glass cannon (heroes.md). From the player's portrait: spiky
 * bright-blue hair, red eyes, pale skin, dark segmented armour under a dark hooded cloak, a brown
 * belt with a gold buckle, a psychic blade of cyan light in one hand and a glow in the other, and
 * wings of radiant cyan feathers. Slim and light: the lowest HP, the highest Speed.
 */
export const AZRAEL_PAL: Palette = {
  K: 0x101828, // ink
  a: 0x202030,
  A: 0x384050,
  b: 0x586078,
  B: 0x8890a8, // armour and cloak
  h: 0x1830a0,
  H: 0x2858d8, // hair (its light is the glow's G)
  g: 0x2878c8,
  G: 0x50b8f0,
  j: 0x98e8f8,
  J: 0xf0f8f8, // radiant glow: wings, blade, highlights
  s: 0xd89070,
  S: 0xf8c8a0,
  e: 0xe02030, // eyes
  L: 0x784828, // belt
  Y: 0xe8b830, // buckle
};
const OUT: Record<string, string> = { g: 'g', G: 'g', j: 'g', J: 'g', '*': 'K' };
const ARMOR = 'aAbB';
const CLOAK = 'aAb';
const GLOW = 'gGjJ';

export const AZRAEL_JOINTS = {
  neck: [31.5, 26] as Pt,
  shoulderL: [24.5, 30] as Pt,
  elbowL: [22, 36.5] as Pt,
  wristL: [21, 42] as Pt,
  hipL: [28.5, 44] as Pt,
  kneeL: [28, 51] as Pt,
  ankleL: [27.5, 56.5] as Pt,
  wingRootL: [27, 30] as Pt,
  wingWristL: [13, 14] as Pt,
  /** Feather tips, from the wrist outward and down to the root. */
  wingTipsL: [
    [4, 4],
    [1, 9],
    [0, 14.5],
    [0.5, 20],
    [2, 25.5],
    [4.5, 30.5],
    [8, 35],
    [12.5, 38.5],
    [18, 40.5],
  ] as Pt[],
};

const HEAD = st(
  `
  ...G...H..G.....
  ..GH..HH.GH..H..
  .hHHGHHHHHHGHh..
  hHHHHHGHHHHHHHh.
  hHGHHHHHHHHHHHHh
  hHHHHHHHHHHHHHHh
  hHHhHHHHHHHhHHhh
  hHhSHHhSHHhSHhHh
  hhsSSShSSSShSShh
  .hsSKKSSSSKKSsh.
  .hsSeJSSSSJeSsh.
  ..sSSSSSSSSSSs..
  ..sSSSSSsSSSSs..
  ..sSSSSSSSSSSs..
  ...sSSSssSSSs...
  ....ssSSSSss....
  ......ssss......
`,
  8,
  16,
);
const FIST = st(
  `
  .sSS.
  sSSSs
  sSSSs
  .sss.
`,
  2,
  0,
);
const BOOT = st(
  `
  .AbBbA.
  AbBBbbA
  AbbbbAa
  aaaaaaa
`,
  3,
  0,
);

function wings(): RigLayer {
  const J = AZRAEL_JOINTS;
  return layer('g', (l) => {
    for (const f of SIDES) featherWing(l, f(J.wingRootL), f(J.wingWristL), J.wingTipsL.map(f), { edge: 'J', covert: 'J', mid: 'j', flight: 'G', line: 'g', bands: [1.8, 4.2] });
    // loose sparks of light off the trailing edge
    for (const p of [[2, 31], [6, 38], [12, 42], [0, 23]] as Pt[]) for (const f of SIDES) dots(l, [f(p)], 'J', true);
  });
}

function azraelFront(withWings: boolean): Img {
  const J = AZRAEL_JOINTS;
  const layers: RigLayer[] = [
    ...(withWings ? [wings()] : []),
    // cloak hanging from the shoulders behind the body, flaring to the calves
    layer(OUT, (l) => {
      slab(l, [[22.5, 28], [40.5, 28], [46, 56], [17, 56]], CLOAK, { tilt: 0.2 });
      for (let x = 17; x <= 46; x++) if ((x * 7) % 5 < 2) for (let y = 54; y <= 56; y++) if (y > 54 + ((x * 3) % 3)) l.set(x, y, '.');
    }),
    // dark leggings, knee plates, armoured boots
    layer(OUT, (l) => {
      for (const f of SIDES) {
        capsule(l, f(J.hipL), f(J.kneeL), 3.0, 2.6, 'aAb');
        capsule(l, f(J.kneeL), f(J.ankleL), 2.6, 2.4, 'aAb');
        blob(l, [{ cx: f(J.kneeL)[0], cy: J.kneeL[1], rx: 2.2, ry: 1.8 }], 'AbB');
        pin(l, BOOT, f(J.ankleL));
      }
    }),
    // segmented armour torso and belt
    layer(OUT, (l) => {
      slab(l, [[25, 29], [38, 29], [37, 44], [26, 44]], ARMOR, { tilt: -0.35 });
      // two chest plates, then the banded plates over the stomach
      for (const y of [35, 38]) recolor(l, 26, y, 37, y, { B: 'A', b: 'a', A: 'a' });
      line(l, [31.5, 30], [31.5, 41], 'a');
      dots(l, [[27, 31], [28, 31], [29, 31], [34, 31], [35, 31]], 'B');
      for (let x = 25; x <= 38; x++) {
        l.set(x, 42, 'L');
        l.set(x, 43, 'L');
      }
      dots(l, [[31, 42], [32, 42], [31, 43], [32, 43]], 'Y');
    }),
    // arms: dark sleeves, plated bracers, pale fists; pauldrons over the shoulder joints
    layer(OUT, (l) => {
      SIDES.forEach((f, side) => {
        const cuff = lerp(f(J.elbowL), f(J.wristL), 0.2);
        capsule(l, f(J.shoulderL), f(J.elbowL), 2.5, 2.2, 'aAb');
        capsule(l, cuff, f(J.wristL), 2.3, 2.1, 'AbB');
        capsule(l, f(J.elbowL), cuff, 2.2, 2.3, 'aAb');
        pin(l, side ? flipStamp(FIST) : FIST, f(J.wristL));
        blob(l, [{ cx: f(J.shoulderL)[0], cy: J.shoulderL[1] - 0.5, rx: 3.2, ry: 2.6 }], 'AbB');
      });
    }),
    // hood down, bunched into a collar
    layer(OUT, (l) => {
      blob(l, [
        { cx: 31.5, cy: 27.5, rx: 8.5, ry: 2.6 },
        { cx: 31.5, cy: 26.5, rx: 6, ry: 2.4 },
      ], CLOAK);
    }),
    layer(OUT, (l) => pin(l, HEAD, J.neck)),
    // the psychic blade (his left hand) and a gathering glow (his right)
    layer('g', (l) => {
      const hand = m(J.wristL);
      capsule(l, [hand[0] + 1, hand[1] + 2], [hand[0] + 7, hand[1] + 14], 1.6, 0.6, GLOW);
      dots(l, [[hand[0] + 4, hand[1] + 6], [hand[0] + 6, hand[1] + 11]], 'J');
      dots(l, [[hand[0] + 8, hand[1] + 9], [hand[0] + 9, hand[1] + 15]], 'G', true);
      const glow = J.wristL;
      blob(l, [{ cx: glow[0] - 0.5, cy: glow[1] + 3, rx: 2.2, ry: 2.2 }], 'GjJ');
      dots(l, [[glow[0] - 4, glow[1] + 1], [glow[0] + 1, glow[1] + 6]], 'j', true);
    }),
  ];
  return compose(S, S, layers);
}

export const AZRAEL: HeroRef = {
  id: 'azrael',
  name: 'Azrael',
  key: 'ref-azrael',
  title: 'Aasimar rogue (soulknife)',
  role: 'Glass cannon: high sustained damage, the lowest HP and Resilience, no resource.',
  palette: AZRAEL_PAL,
  joints: AZRAEL_JOINTS,
  draw: () => azraelFront(true),
  variants: [{ id: 'early', label: 'before Wings of Dawn', draw: () => azraelFront(false) }],
  source: 'Character Portraits/Azrael Portrait.png',
  notes: {
    kept: [
      'Spiky bright-blue hair, red eyes, pale skin.',
      'The dark segmented armour, pauldrons and knee plates; the dark cloak with its hood down; the brown belt and gold buckle.',
      'The cyan psychic blade in his left hand, the glow in his right, and the radiant feathered wings.',
    ],
    simplified: [
      'The flying, reaching pose becomes the standard front stance, feet down, blade held point-down.',
      'The wings are raised and spread inside the 64px frame, outlined in glow instead of ink, with loose sparks for the portrait\'s wisps.',
      'The armour segments are two chest plates and two stomach bands.',
    ],
    dropped: [
      'The wings are canon from level 6 (Wings of Dawn, after the Raven Queen), so they are a separate part: "before Wings of Dawn" is his look until then.',
    ],
  },
};

