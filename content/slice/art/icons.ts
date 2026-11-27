import Phaser from 'phaser';
import { C } from '../../../src/art/palette';
import { Img, img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { IconKey } from './keys';

/** 8x8 condition icons (D-043: icon + turn counter), drawn in the slice pack's style. */
export const ICON_PAL: Palette = {
  o: C.inkDeep,
  // fire
  r: C.fire1,
  f: C.fire2,
  y: C.fire3,
  Y: C.fire4,
  // ice / slowed
  b: C.ice1,
  B: C.ice2,
  i: C.ice3,
  I: C.ice4,
  // shield / guarded
  g: C.gold1,
  G: C.gold2,
  s: C.steel1,
  S: C.steel2,
  W: C.steel3,
  d: C.steel0,
  // held (chains)
  p: C.fiend2,
  P: C.fiend3,
  k: C.fiend0,
  // rooted / poisoned (foliage), wood
  a: C.leaf3,
  A: C.leaf4,
  w: C.wood1,
  x: C.wood2,
};

export const ICONS: Record<keyof typeof IconKey, Img> = {
  // Hourglass, frost-blue frame, gold sand: time slows.
  slowed: img(`
    oooooooo
    obBBBBbo
    .oyYYyo.
    ..oYyo..
    ..oiIo..
    .oiyyio.
    obYYYYbo
    oooooooo
  `),
  burning: img(`
    ....o...
    ...oro..
    ..orfro.
    .orffro.
    .orfyfro
    orfyYyro
    orfYYyfo
    .oooooo.
  `),
  guarded: img(`
    oooooooo
    oGGGGGgo
    oGSWSsgo
    oGSSSsgo
    .oGSsgo.
    .oGSsgo.
    ..oGgo..
    ...oo...
  `),
  // Padlock: bound, skips its turn.
  held: img(`
    ..oooo..
    .oSddSo.
    .oS..So.
    oooooooo
    oGGGGGgo
    oGGooGgo
    ogggogGo
    oooooooo
  `),
  // Sprout held by roots: can't move.
  rooted: img(`
    ...oo...
    ..oAao..
    ...oao..
    .o.oao.o
    oxooxoxo
    owxxxxwo
    .owwwwo.
    ..oooo..
  `),
  // A blue Z: asleep.
  asleep: img(`
    .oooooo.
    .oIIIIo.
    .ooooBo.
    ...oBo..
    ..oBo...
    .oBooo..
    .oBBBBo.
    .oooooo.
  `),
  // Bullseye: exposed to attack.
  exposed: img(`
    ..oooo..
    .orrrro.
    orfYYfro
    orYooYro
    orYooYro
    orfYYfro
    .orrrro.
    ..oooo..
  `),
  // Hooded figure with bright eyes: unseen.
  hidden: img(`
    ..oooo..
    .opPPpo.
    opPPPPpo
    opoYYopo
    opPPPPpo
    opPPPPpo
    .opkkpo.
    ..oooo..
  `),
  // Droplet: poisoned.
  poisoned: img(`
    ...oo...
    ..oAao..
    ..oAao..
    .oAAaao.
    oAAAaaao
    oAAaaaao
    .oaaaao.
    ..oooo..
  `),
  // Star: blessed.
  blessed: img(`
    ...oo...
    ..oGGo..
    oooGgooo
    oGGGGGgo
    .oGGGgo.
    .oGggGo.
    oGgooGgo
    .oo..oo.
  `),
};

export function generateIcons(scene: Phaser.Scene): void {
  for (const k of Object.keys(IconKey) as (keyof typeof IconKey)[]) {
    sheetFromFrames(scene, IconKey[k], [ICONS[k]], ICON_PAL, 8, 8);
  }
}
