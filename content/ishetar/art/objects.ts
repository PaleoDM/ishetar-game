import Phaser from 'phaser';
import { C } from '../../../src/art/palette';
import { Img, img, resample, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { ObjectKey } from './keys';

/**
 * PLACEHOLDER OBJECTS: the shrine and the sign are copied from the slice (content/slice/art/portraits.ts;
 * D-092 method). The offering marker (a cairn with a gold spark) is a new stand-in for the roadside markers.
 * The town's objects (Q-23) are real art, read from tiles/objects/*.json (below).
 */

export const OBJ_PAL: Palette = {
  o: C.stone0,
  A: C.holy0,
  B: C.holy1,
  D: C.holy2,
  E: C.holy3,
  F: C.holy4,
  l: C.gold0,
  L: C.gold1,
  M: C.gold2,
  N: C.gold3,
  v: C.wood0,
  w: C.wood1,
  x: C.wood2,
  y: C.wood3,
  z: C.wood4,
  k: C.inkWarm,
  g: C.grass0,
};

/** The Dawnfather shrine: a pale stone pillar crowned with a gold sun disc. 16x32. */
const SHRINE = img(`
  .......NN.......
  ..N....MM....N..
  ...N.llllll.N...
  ....lNNNMMMl....
  ...lNNNNMMMLl...
  ...lNNNMMMMLl...
  NNNlNNMMMMMLlMMM
  ...lNMMMMMLLl...
  ...lMMMMMLLLl...
  ...NlMMLLLLlN...
  ..N..llllll..N..
  .....ooooooo....
  ...ooFFFFFEDoo..
  ..oBBBBBBBBBAAo.
  ....oFEEDBBo....
  ....oFEDDBBo....
  ....oFEEDBAo....
  ....oFLMMLBo....
  ....oFEDDBBo....
  ....oFEEDBAo....
  ....oFEDDBBo....
  ....oFEEDBAo....
  ....oFEDDBBo....
  ...oFFEEEDBBo...
  ..oFEEEEEEDBBo..
  ..oBBBBBBBBAAo..
  .oFFEEEEEEDDBBo.
  .oEEEEEEEEDDBAo.
  .oBBBBBBBBBBAAo.
  ooFEEEEEEEEDDBoo
  oAAAAAAAAAAAAAAo
  .gggggggggggggg.
`);

/** Wooden signpost. 16x16. */
const SIGN = img(`
  ................
  .kkkkkkkkkkkkkk.
  kzzyyyyyyyyyyyxk
  kyxvvxxvxvvxxxwk
  kyxxxxxxxxxxxxwk
  kyxvvvxxvvxvxxwk
  kyxxxxxxxxxxxxwk
  kxwwwwwwwwwwwwvk
  .kkkkkyxwkkkkkk.
  .....kyxwk......
  .....kyxwk......
  .....kyxwk......
  .....kyxvk......
  ....gkyxwkg.....
  ...ggkkkkkgg....
  ................
`);

/** A roadside offering marker: a small cairn of stones with a gold spark above it. 16x16. */
const OFFERING = img(`
  ................
  ................
  .......M........
  ......MNM.......
  .......M........
  ......kkkk......
  .....koBBok.....
  .....koBBDk.....
  ....kooBBDDk....
  ...kkooBBBDDkk..
  ..koBBBBBDDDDok.
  ..koBBBDDDDDDok.
  ..kooooooooooook
  ..gggggggggggg..
  ...gg......gg...
  ................
`);

/**
 * THE TOWN'S OBJECTS (Q-23): the well, the boats, the hanging signs, Pelor's sun, Rowena's banner, the forge chimney
 * and the props, drawn by tools/art-tiles/objects.py and exported to tiles/objects/<id>.json. Each file is a whole
 * sheet (its key, size, palette and keyed rows, '.' transparent); this registers them as they are.
 */
export interface TownObjectJson {
  id: string;
  key: string;
  width: number;
  height: number;
  palette: Record<string, string>;
  rows: string[];
}
const townObjectFiles = import.meta.glob<TownObjectJson>('./tiles/objects/*.json', { eager: true, import: 'default' });
export const TOWN_OBJECTS: readonly TownObjectJson[] = Object.values(townObjectFiles);

export function townObjectImg(o: TownObjectJson): Img {
  if (o.rows.length !== o.height || o.rows.some((r) => r.length !== o.width)) throw new Error(`[art] tiles/objects/${o.id}.json is not ${o.width}x${o.height}`);
  return new Img(o.width, o.height, [...o.rows.join('')]);
}

export const townObjectPalette = (o: TownObjectJson): Palette => Object.fromEntries(Object.entries(o.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));

export function generateObjects(scene: Phaser.Scene): void {
  sheetFromFrames(scene, ObjectKey.shrine, [resample(SHRINE, 24, 48)], OBJ_PAL, 24, 48);
  sheetFromFrames(scene, ObjectKey.sign, [resample(SIGN, 24, 24)], OBJ_PAL, 24, 24);
  sheetFromFrames(scene, ObjectKey.offering, [resample(OFFERING, 24, 24)], OBJ_PAL, 24, 24);
  for (const o of TOWN_OBJECTS) sheetFromFrames(scene, o.key, [townObjectImg(o)], townObjectPalette(o), o.width, o.height);
}
