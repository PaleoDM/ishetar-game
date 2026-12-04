import Phaser from 'phaser';
import { C } from '../../../src/art/palette';
import { Img, img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { IconKey } from './keys';
import fearIcon from './sprites/fear-icon.json';
import mendingIcon from './sprites/mending-icon.json';
import shieldedIcon from './sprites/shielded-icon.json';
import snaredIcon from './sprites/snared-icon.json';
import sporedIcon from './sprites/spored-icon.json';
import uncannyDodgeIcon from './sprites/uncanny-dodge-icon.json';

/**
 * PLACEHOLDER CONDITION ICONS (D-092 method): copied from the slice (content/slice/art/icons.ts). The five
 * conditions the slice lacks (frail, bear-form, purity, blinking, winged) reuse a slice icon in another palette.
 * 8x8 condition icons (D-043: icon + turn counter).
 */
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

const SLICE_ICONS: Record<'slowed' | 'burning' | 'guarded' | 'held' | 'rooted' | 'asleep' | 'exposed' | 'hidden' | 'poisoned' | 'blessed', Img> = {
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

/** The new conditions: which icon they borrow, and the colours swapped in (letters of ICON_PAL). */
const BORROW: Record<string, { from: keyof typeof SLICE_ICONS; swap: Palette }> = {
  frail: { from: 'exposed', swap: { r: C.steel1, f: C.steel2, y: C.steel3 } },
  'bear-form': { from: 'guarded', swap: { g: C.wood1, G: C.wood2, s: C.wood0, S: C.wood1, W: C.wood3 } },
  purity: { from: 'blessed', swap: { g: C.steel2, G: C.steel3, y: C.ice3, Y: C.ice4 } },
  blinking: { from: 'hidden', swap: { p: C.ice2, P: C.ice4, k: C.ice1 } },
  winged: { from: 'blessed', swap: { g: C.ice3, G: C.ice4, y: C.steel2, Y: C.steel3 } },
};

/**
 * CHAPTER 2'S CONDITION ICONS (first drafts, approved by default, D-379): the art conveyor's tools/art-icons exports, 8x8 keyed grids in
 * ICON_PAL's letters. Each file carries only the colours it uses, over the ink (`o`).
 */
interface IconData {
  id: string;
  size: number;
  palette: Record<string, string>;
  frames: { icon: string[] };
}
export const CHAPTER_2_ICONS: readonly IconData[] = [sporedIcon, mendingIcon, snaredIcon, fearIcon, shieldedIcon, uncannyDodgeIcon];

/** An exported icon's grid and palette. */
export const iconImg = (d: IconData): Img => new Img(8, 8, [...d.frames.icon.join('')]);
export const iconPalette = (d: IconData): Palette => ({ ...ICON_PAL, ...Object.fromEntries(Object.entries(d.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)])) });

export function generateIcons(scene: Phaser.Scene): void {
  for (const d of CHAPTER_2_ICONS) sheetFromFrames(scene, IconKey[d.id as keyof typeof IconKey], [iconImg(d)], iconPalette(d), 8, 8);
  for (const k of Object.keys(SLICE_ICONS) as (keyof typeof SLICE_ICONS)[]) sheetFromFrames(scene, IconKey[k], [SLICE_ICONS[k]], ICON_PAL, 8, 8);
  for (const [id, b] of Object.entries(BORROW)) sheetFromFrames(scene, IconKey[id as keyof typeof IconKey], [SLICE_ICONS[b.from]], { ...ICON_PAL, ...b.swap }, 8, 8);
}
