import type { Img, Palette } from '../../../../src/art/pixel';
import { compose, flipStamp, line, pin, type Pt, type Stamp } from '../../../../src/art/rig';
import { S, dots, layer, m, st, type HeroRef } from './common';

/**
 * LYRA, wood elf cleric of the Dawnfather: healer and support (heroes.md). From the player's
 * portrait and the original game's sprite: long wavy copper hair, long elf ears, freckles,
 * bronze-gold plate (big layered pauldrons, gorget, vambraces) over grey mail, a white surcoat with
 * the gold sun, a brown belt, a teacup, and the tall sun-headed morningstar. Armored: the heaviest
 * silhouette, the highest Defense and Resilience.
 *
 * Every part is an authored stamp (D-085): a hand-placed grid in her palette, pinned to its joint by
 * its pivot pixel (the two numbers after each grid). The haft is the one straight line. Each layer
 * is outlined on its own, then stacked back to front.
 *
 * APPROVED (D-085): hair A (round 1), face 1 and the slim pauldrons (round 2). She is the quality
 * anchor for the other heroes; what makes her work is written into the style guide (§6).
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

export const LYRA_JOINTS = {
  neck: [31.5, 26] as Pt,
  /** The ear root, beside the temple. */
  earL: [24, 19] as Pt,
  shoulderL: [24, 30] as Pt,
  elbowL: [21.5, 36.5] as Pt,
  wristL: [20.5, 42] as Pt,
  /** Her right hand is raised to hold the teacup in front of her. */
  cupWrist: [24, 39] as Pt,
  waist: [31.5, 44] as Pt,
  hipL: [28.5, 44] as Pt,
  kneeL: [28, 51] as Pt,
  ankleL: [27.5, 56.5] as Pt,
  /** The haft's line through her left hand: the weapon is a part pinned here. */
  haftTop: [45, 16] as Pt,
  haftFoot: [45, 59] as Pt,
  weaponHead: [45.5, 10] as Pt,
};

/** The hair behind her head (round 1's A, approved): a jaw-length bob that falls from under the ears
 * along the face and curls under above the pauldrons. */
const HAIR = st(
  `
  ....HHHHHHHHHhhhhhhhhh...
  ....HHHHHHHHHhhhhhhhhh...
  ....HHHHHHHHHhhhhhhhhh...
  ....HHHHHHHHHhhhhhhhhh...
  ....HHHHHHHHHhhhhhhhhh...
  ....HHHHHHHHHhhhhhhhhh...
  .HHHHHHHHHHHHhhhhhhhhhhhh
  .IHHHHHHHHHHHhhhhhhhhhhhH
  IIHHHHHHHHHHHhhhhhhhhhhhH
  IHHhHHHHHHHHHhhhhhhhhhhhh
  IHHhHHHHHHHHHhhhhhhhhhhhh
  IHhhHHHHHHHHHhhhhhhhhhhhh
  HIhhhHHHHHHHHhhhhhhhhhhhH
  .HIhhhHHHHHHHhhhhhhhhhhHh
  ...HhhhHHHHHHhhhhhhhhhh..
`,
  13,
  14,
);
/** Mail thigh, hip to knee. */
const THIGH_L = st(
  `
  ..CCC..
  .CCCCC.
  CCCCCcc
  CCCCCcc
  CCCCCc.
  CCCCCc.
  CCCCCc.
  CCCCcc.
  CCCCcc.
  CCCCcc.
  CCCCcc.
  .Cccc..
  ..cc...
`,
  4,
  3,
);
/** The right-side parts are their own grids, not mirrors: the light still comes from the top-left. */
const THIGH_R = st(
  `
  ..CCC..
  .CCCCC.
  CCCCCcc
  CCCCCcc
  .CCCCcc
  .CCCCcc
  .CCCCcc
  .CCCCcc
  .CCCCcc
  .CCCCcc
  .CCCCcc
  ..Cccc.
  ...cc..
`,
  4,
  3,
);
/** Plated greave, knee to ankle. */
const GREAVE_L = st(
  `
  ..Zz..
  .ZZzz.
  ZZzzYy
  zZzzYy
  zZzzYy
  ZzzYY.
  ZzzYY.
  zzzYy.
  zzYYy.
  .yyy..
`,
  3,
  2,
);
const GREAVE_R = st(
  `
  ..Zz..
  .ZZzz.
  ZZzzYy
  zzzzYy
  zzzzYy
  .zzzYy
  .zzzYy
  .zzzYy
  .zzYYy
  ..yyy.
`,
  3,
  2,
);
/** Knee cop. */
const KNEE_L = st(
  `
  ZZZz
  ZZzz
  zzYY
`,
  2,
  1,
);
const KNEE_R = st(
  `
  ZZZz
  ZZzz
  zzYY
`,
  2,
  1,
);
/** Sabaton. */
const SABATON_L = st(
  `
  .YzzzY.
  YzZZzzY
  YzzzzYy
  yyyyyyy
`,
  3,
  0,
);
const SABATON_R = st(
  `
  .YzzzY.
  YzZZzzY
  YzzzzYy
  yyyyyyy
`,
  3,
  0,
);
/** Plated skirt (tassets), pinned at the waist. */
const TASSETS = st(
  `
  zzzzzzzzzYYYYyy
  zzzYzzzyzYYYYyy
  zzzYzzzyzYYYYyy
  zzzYzzzyzYYYYyy
  zzzYzzzyzYYYYyy
  ...Y...y....Y..
`,
  8,
  1,
);
/** White surcoat over the breastplate with the Dawnfather's sun, and the belt. */
const SURCOAT = st(
  `
  UUUUUUUUUUTTTTt
  .UUUUUUYUTTTTt.
  .UUUUUUYUTTTTt.
  .UUUUUUYUTTTTt.
  .UUUzzUZUzzTTt.
  .UUUUZZZzzTTTt.
  .UUUUZZZzYTTTt.
  .UYYYZZzzYYYYY.
  .UUUUzzzYYTTTt.
  .UUUzzUYUzzTTt.
  .UUUUUUYUTTTTt.
  .UUUUUUYUTTTTt.
  .UUUUUUYUTTTTt.
  .UUUUUUUUTTTTt.
  .LLLLLLzzLLLLLL
  .LLLLLLzzLLLLLL
`,
  8,
  -2,
);
/** Gorget. */
const GORGET = st(
  `
  .ZZZZZzzzY.
  ZZZZZzzzYYy
  zzzzzzYYYyy
  .yYYYYyyyy.
`,
  6,
  0,
);
/** Mail upper arm, shoulder to elbow. */
const UPPER_ARM_L = st(
  `
  ....CC..
  ...CCCC.
  ..CCCCCc
  ..CCCCcc
  ..CCCcc.
  .CCCCcc.
  .CCCCc..
  .CCCcc..
  CCCCc...
  CCCcc...
  CCccc...
  .ccc....
`,
  5,
  3,
);
const UPPER_ARM_R = st(
  `
  ..CC....
  .CCCC...
  CCCCCc..
  CCCCCc..
  .CCCCc..
  .CCCCCc.
  ..CCCCc.
  ..CCCCc.
  ...CCCCc
  ...CCCCc
  ...CCccc
  ....ccc.
`,
  3,
  3,
);
/** Vambrace, elbow to the raised cup hand. */
const FOREARM_L = st(
  `
  .ZZz...
  ZZZzY..
  zzzzzY.
  zzzzzzY
  .YzzzzY
  ..YzzYy
  ...YYyy
`,
  3,
  3,
);
/** Vambrace, elbow to the haft hand. */
const FOREARM_R = st(
  `
  .ZZz..
  ZZZzY.
  zzzYY.
  zzzzY.
  zzzzY.
  .zzzY.
  .zzzYy
  .zzzYy
  .zzzYy
  ..YYy.
`,
  3,
  3,
);
/**
 * Slim layered pauldron (round 2): two lames, close to the body, lit from the upper left. The shape
 * is symmetric and both domes take the same light, so the right one is the same grid on its own pivot.
 */
const PAULDRON_L = st(
  `
  ..ZZzY..
  .ZZZzzY.
  ZZZzzzYy
  zzzzzYYy
  .zZZzYy.
  .zzzzYy.
  ..YYyy..
`,
  4,
  3,
);
const PAULDRON_R: Stamp = { ...PAULDRON_L, px: 3 };
/** Long elf ear. */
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
/**
 * The face (approved, round 2's face 1): the fringe parted at the centre, tall 2x3 eyes with the
 * catchlight on the lit side of both, a nose shadow, the cheek and jaw shaded away from the light,
 * the freckles below the eyes, a two-pixel mouth.
 */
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
  hHhsSUKSSSSUKShh
  hhhsSKKSSSSKKshh
  .hhSsSSSSsSSssh.
  .hhSSsSSSSSsSsh.
  ..hhSSSSssSSsh..
  ...hhSSSSSSss...
  .......ssss.....
`,
  8,
  16,
);
/** The teacup. */
const TEACUP = st(
  `
  UUUUU.
  UUUUTT
  UTTTT.
`,
  2,
  3,
);
/** Bare hand: the cup hand; the haft hand is its mirror. */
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
/** The sun-headed morningstar (canon gear, Ch8: from Vero and Deft). */
const SUN_HEAD = st(
  `
  ....z....
  ....z....
  ....z....
  YY..z..YY
  .YZZZzzY.
  .ZZZZzYY.
  zZZzZzYyz
  zzzzzYYyz
  .YzYYYyy.
  .YYYYyyY.
  YY..y..YY
  ....z....
  ....z....
  ....z....
`,
  5,
  7,
);
/** A plain flanged mace head: what she carries before the morningstar. */
const MACE_HEAD = st(
  `
  ...U...
  CUUcUCc
  CUUcUCc
  CUUcCCc
  CUUcCcc
  CCCcccc
  Ccccccc
  C..c..c
`,
  4,
  4,
);

function lyraFront(weapon: 'sun' | 'plain'): Img {
  const J = LYRA_JOINTS;
  const R = m; // the mirrored joint on her left (the viewer's right)
  return compose(S, S, [
    layer(OUT, (l) => pin(l, HAIR, J.neck)),
    layer(OUT, (l) => {
      pin(l, THIGH_L, J.hipL);
      pin(l, GREAVE_L, J.kneeL);
      pin(l, KNEE_L, J.kneeL);
      pin(l, SABATON_L, J.ankleL);
      pin(l, THIGH_R, R(J.hipL));
      pin(l, GREAVE_R, R(J.kneeL));
      pin(l, KNEE_R, R(J.kneeL));
      pin(l, SABATON_R, R(J.ankleL));
    }),
    layer(OUT, (l) => pin(l, TASSETS, J.waist)),
    layer(OUT, (l) => pin(l, SURCOAT, J.neck)),
    layer(OUT, (l) => pin(l, GORGET, J.neck)),
    layer(OUT, (l) => {
      pin(l, UPPER_ARM_L, J.shoulderL);
      pin(l, FOREARM_L, J.elbowL);
      pin(l, UPPER_ARM_R, R(J.shoulderL));
      pin(l, FOREARM_R, R(J.elbowL));
      pin(l, flipStamp(HAND), R(J.wristL));
    }),
    layer(OUT, (l) => {
      pin(l, PAULDRON_L, J.shoulderL);
      pin(l, PAULDRON_R, R(J.shoulderL));
    }),
    layer(OUT, (l) => {
      pin(l, EAR_L, J.earL);
      pin(l, flipStamp(EAR_L), R(J.earL));
    }),
    layer(OUT, (l) => pin(l, FACE, J.neck)),
    layer(OUT, (l) => pin(l, TEACUP, J.cupWrist)),
    layer(OUT, (l) => pin(l, HAND, J.cupWrist)),
    // the weapon: the haft (a straight line) with two gold bands, the head, the hand on the haft
    layer(OUT, (l) => {
      line(l, J.haftTop, J.haftFoot, 'L', 2);
      for (const y of [30, 50]) dots(l, [[45, y], [46, y]], 'z', true);
      pin(l, weapon === 'sun' ? SUN_HEAD : MACE_HEAD, J.weaponHead);
      pin(l, flipStamp(HAND), R(J.wristL));
    }),
  ]);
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
  sprite: 'Character Sprites/Lyra South.png',
  notes: {
    kept: [
      'Copper hair, the long elf ears, freckles.',
      'Bronze-gold plate (slim layered pauldrons, gorget, vambraces) over grey mail; the white surcoat with the Dawnfather\'s gold sun; the brown belt.',
      'The teacup, raised in her right hand, and the tall sun-headed morningstar.',
      'Every part is an authored stamp (D-085). Approved: hair A (round 1), face 1 and the slim pauldrons (round 2).',
    ],
    simplified: [
      'Her closed, sipping eyes become calm open eyes: the battle frames need her looking at the fight.',
      'The cup is a few pixels of white; the morningstar\'s head is a sun disc with eight spikes.',
      'Below the waist (not in the portrait) the armour is invented to match: tassets, mail thighs, greaves, sabatons.',
      'Her long hair becomes a jaw-length bob that curls under above the pauldrons (the user\'s pick).',
      'The face takes the old sprite\'s life at our scale: tall dark eyes with a catchlight on the lit side, the jaw shaded away from the light.',
    ],
    dropped: [
      'The braids down the front of her shoulders, and the beefy pauldrons (the user, D-085).',
      'The greenhouse background.',
      'The sun morningstar is canon gear from Chapter 8 (Vero and Deft), so it\'s a part swap: until then she carries a plain flanged mace on the same haft.',
    ],
  },
};
