import type { Img, Palette } from '../../../../src/art/pixel';
import { blob, capsule, compose, flipStamp, line, lighten, pin, poly, slab, type Pt, type RigLayer } from '../../../../src/art/rig';
import { SIDES, S, dots, layer, lerp, recolor, st, type HeroRef } from './common';

/**
 * VICAS, green dragonborn monk: the party's front-line field medic (heroes.md). From the player's
 * portrait: green scales with a pale chest, a crest of spikes, orange eyes under a heavy brow, a
 * dark olive wrap robe, a rope belt, a leather satchel on a cross strap, bandaged forearms and
 * bare clawed hands. Broad and heavy: the biggest frame in the party, the largest HP pool.
 */
export const VICAS_PAL: Palette = {
  K: 0x102010, // ink: scales and robe
  X: 0x301820, // ink: leather, rope, wraps
  a: 0x285020,
  b: 0x488838,
  c: 0x78b048,
  d: 0xb8d878, // chest and throat scales
  r: 0x283018,
  R: 0x404828,
  q: 0x586038,
  Q: 0x787848, // robe highlight
  l: 0x482818,
  L: 0x784828,
  M: 0xa87040, // leather light, rope
  w: 0x987050,
  W: 0xd8b888, // bandage light, claws
  o: 0xf07020, // eyes
};
const OUT: Record<string, string> = { l: 'X', L: 'X', M: 'X', w: 'X', W: 'X', '*': 'K' };
const SCALE = 'abc';
const ROBE = 'rRqQ';

export const VICAS_JOINTS = {
  neck: [31.5, 27] as Pt,
  shoulderL: [22.5, 31] as Pt,
  elbowL: [19.5, 38.5] as Pt,
  wristL: [18.5, 45.5] as Pt,
  hipL: [27.5, 45] as Pt,
  kneeL: [27, 51.5] as Pt,
  ankleL: [26.5, 56.5] as Pt,
  /** Not drawn: where the Wing Grapple wings sprout (canon S12), kept so the cutaway can add them. */
  wingRootL: [26, 30] as Pt,
};

const HAND_L = st(
  `
  .cbb.
  cbbba
  cbbba
  cbaba
  W.W.W
`,
  2,
  0,
);
const FOOT_L = st(
  `
  .cbbba.
  cbbbbba
  cbabbaa
  W.W.W.W
`,
  3,
  0,
);

function head(): RigLayer[] {
  const spikes = layer('K', (l) => {
    poly(l, [[29.5, 11], [31.5, 1.5], [33.6, 11]], 'b');
    for (const f of SIDES) {
      poly(l, [f([25, 12]), f([23.5, 4.5]), f([29, 10])], 'b');
      poly(l, [f([24.5, 15]), f([18.5, 12.5]), f([25, 18.5])], 'b');
      poly(l, [f([24.5, 20]), f([19.5, 22.5]), f([25.5, 23.5])], 'b');
    }
    // lit edges face up-left
    for (let y = 0; y < S; y++)
      for (let x = 0; x < S; x++) if (l.get(x, y) === 'b' && !l.filled(x - 1, y) && x < 32) l.set(x, y, 'c');
  });
  const skull = layer('K', (l) => {
    blob(l, [
      { cx: 31.5, cy: 14.5, rx: 7, ry: 5.6 },
      { cx: 31.5, cy: 18, rx: 8.4, ry: 4 },
      { cx: 31.5, cy: 23.5, rx: 6.6, ry: 3.2 },
      { cx: 31.5, cy: 21.5, rx: 4.9, ry: 5 },
    ], SCALE);
    // the nose bridge and muzzle top catch the light
    lighten(l, { cx: 31, cy: 19.5, rx: 2.2, ry: 3.2 }, { a: 'b', b: 'c' });
    // heavy brow ridges slanting down to the bridge: a stern, older face
    dots(l, [[24, 15], [25, 15], [26, 15], [27, 15], [28, 16], [29, 16]], 'a');
    dots(l, [[39, 15], [38, 15], [37, 15], [36, 15], [35, 16], [34, 16]], 'a');
    dots(l, [[24, 14], [25, 14], [26, 14], [27, 14], [35, 14], [36, 14]], 'c');
    // orange eyes with dark pupils, set deep under the brow
    dots(l, [[25, 16], [26, 16], [27, 16], [26, 17], [27, 17]], 'o');
    dots(l, [[27, 16]], 'K');
    dots(l, [[36, 16], [37, 16], [38, 16], [36, 17], [37, 17]], 'o');
    dots(l, [[36, 16]], 'K');
    // nostrils, the long mouth line wrapping the muzzle, a pale chin
    dots(l, [[30, 21], [33, 21]], 'K');
    dots(l, [[29, 20], [34, 20]], 'a');
    for (const p of [[25, 22], [26, 23], [27, 24], [28, 25], [29, 25], [30, 25], [31, 25], [32, 25], [33, 25], [34, 25], [35, 25], [36, 24], [37, 23], [38, 22]] as Pt[]) dots(l, [p], 'K');
    recolor(l, 28, 26, 35, 27, { a: 'c', b: 'c', c: 'd' });
  });
  return [spikes, skull];
}

function vicasFront(): Img {
  const J = VICAS_JOINTS;
  const layers: RigLayer[] = [
    // shins and bare clawed feet under the robe's hem
    layer('K', (l) => {
      for (const f of SIDES) {
        capsule(l, f(J.kneeL), f(J.ankleL), 2.5, 2.2, SCALE);
        pin(l, f === SIDES[0] ? FOOT_L : flipStamp(FOOT_L), f(J.ankleL));
      }
    }),
    // the robe's skirt, to mid-shin
    layer(OUT, (l) => {
      slab(l, [[22.5, 44], [40.5, 44], [43, 55.5], [20, 55.5]], ROBE, { tilt: 0.1 });
      line(l, [31, 46], [30, 55], 'r');
      for (let x = 20; x <= 43; x += 3) if (l.filled(x, 55)) l.set(x, 55, 'r');
    }),
    // thick neck: pale throat scales
    layer('K', (l) => {
      capsule(l, [31.5, 23], [31.5, 30], 4.6, 5.2, 'bcd');
    }),
    // the robe's body: broad, with the wrap's V showing the pale chest
    layer(OUT, (l) => {
      slab(l, [[21, 29.5], [42, 29.5], [40.5, 45], [22.5, 45]], ROBE);
      poly(l, [[27.5, 29], [35.5, 29], [31.5, 37.5]], 'd');
      // chest scale rows
      for (const y of [31, 33, 35]) for (let x = 28; x <= 35; x++) if (l.get(x, y) === 'd' && (x + y) % 2 === 0) l.set(x, y, 'c');
      // lapel edges and the wrap's overlap running to the right hip
      line(l, [27, 29.5], [31.5, 38], 'Q');
      line(l, [36, 29.5], [31.8, 37], 'r');
      line(l, [31.5, 38], [39.5, 44.5], 'r');
    }),
    // rope belt with a knot and hanging cords (wearer's right)
    layer(OUT, (l) => {
      for (let x = 22; x <= 41; x++) {
        l.set(x, 44, x % 2 ? 'M' : 'L');
        l.set(x, 45, x % 2 ? 'L' : 'M');
      }
      dots(l, [[26, 43], [27, 43], [26, 46], [27, 46]], 'M', true);
      for (let y = 46; y <= 51; y++) {
        l.set(26, y, y % 2 ? 'M' : 'L');
        l.set(28, y + (y > 49 ? 0 : 0), y % 2 ? 'L' : 'M');
      }
      dots(l, [[26, 52], [28, 50]], 'l', true);
    }),
    // satchel strap from his right shoulder to the bag on his left hip
    layer(OUT, (l) => {
      line(l, [23.5, 30], [38.5, 44], 'L', 2);
      poly(l, [[36.5, 44], [43.5, 44], [43.5, 50.5], [36.5, 50.5]], 'L');
      for (let x = 37; x <= 43; x++) {
        l.set(x, 44, 'M');
        l.set(x, 45, 'M');
        l.set(x, 50, 'l');
      }
      dots(l, [[38, 46], [41, 46]], 'W');
    }),
    // arms: wide robe sleeves to mid-forearm, bandage wraps to the wrist, clawed hands
    layer(OUT, (l) => {
      SIDES.forEach((f, side) => {
        const cuff = lerp(f(J.elbowL), f(J.wristL), 0.35);
        capsule(l, f(J.shoulderL), f(J.elbowL), 3.6, 3.2, ROBE);
        capsule(l, f(J.elbowL), cuff, 3.2, 3.4, ROBE);
        capsule(l, cuff, f(J.wristL), 2.3, 2.1, 'wW');
        for (let y = Math.ceil(cuff[1]) + 1; y < f(J.wristL)[1]; y += 2) recolor(l, 0, y, S - 1, y, { W: 'w' });
        pin(l, side ? flipStamp(HAND_L) : HAND_L, f(J.wristL));
      });
    }),
    ...head(),
  ];
  return compose(S, S, layers);
}

export const VICAS: HeroRef = {
  id: 'vicas',
  name: 'Vicas',
  key: 'ref-vicas',
  title: 'Green dragonborn monk',
  role: 'Frontline off-healer and field medic: touch heals, stuns, grapples, poison.',
  palette: VICAS_PAL,
  joints: VICAS_JOINTS,
  draw: vicasFront,
  variants: [],
  source: 'Character Portraits/Vicas Portrait.png',
  notes: {
    kept: [
      'Green scales with the pale chest in the robe\'s V, the crest of spikes and cheek frills, orange eyes under a heavy brow.',
      'The dark olive wrap robe, the rope belt with its knot and hanging cords, the satchel on its cross strap (the field medic\'s bag).',
      'Bandaged forearms and bare clawed hands; a broad, heavy build, the biggest frame in the party.',
    ],
    simplified: [
      'The snout is seen head-on, so its length reads as a long muzzle with nostrils and a mouth line wrapping round it.',
      'Scale texture is a few rows on the chest; the satchel\'s clasps are two pixels.',
      'The robe stops at mid-shin so his clawed feet show (the portrait is cropped at the knee).',
    ],
    dropped: [
      'No weapon: the portrait has none. Verity\'s Edge, his canon spear, arrives in Chapter 2 as a part swap.',
      'The dragon wings of his Wing Grapple (canon S12) aren\'t in the portrait, so they aren\'t a permanent part; the rig keeps a wing-root joint for that cutaway.',
    ],
  },
};
