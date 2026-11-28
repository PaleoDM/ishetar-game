import Phaser from 'phaser';
import { Img, crop, outline, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { blob, capsule, compose, poly, rigLayer, slab, type Pt } from '../../../src/art/rig';
import { PortraitKey } from './keys';

/**
 * PORTRAITS: 32x32 dialogue faces and 16x16 minis, in the slice's portrait style (a coloured
 * outline, no background, lit from the top-left). Built from rig blobs with the features stamped
 * on, so they share the sprites' shading.
 *
 * MISS TIBBETS hosts the save select (D-081). From her reference (Monster Portraits/Miss Tibbets.png):
 * black hair drawn up into a topknot with a blue tie, long pointed ears, a lined, sun-warmed face
 * with pale blue eyes and a kind, knowing smile, and a purple robe.
 */
export const TIBBETS_PAL: Palette = {
  K: 0x281820, // ink
  h: 0x101018,
  H: 0x282838,
  i: 0x505068, // black hair and its sheen
  b: 0x4878c8, // hair tie
  s: 0xa06840,
  S: 0xd0a060,
  T: 0xf0c888, // skin
  e: 0x68b0f0, // eyes
  W: 0xf0f0e8,
  m: 0x884030, // mouth, lines
  p: 0x402858,
  P: 0x684090,
  Q: 0x9868c0, // robe
};
const SKIN = 'sST';
const HAIR = 'hHi';
const ROBE = 'pPQ';
const mir = (p: Pt, axis: number): Pt => [axis * 2 - p[0], p[1]];
const put = (l: Img, pts: readonly Pt[], c: string) => {
  for (const [x, y] of pts) l.set(Math.round(x), Math.round(y), c);
};

function tibbetsLarge(): Img {
  const A = 15.5;
  const S = 32;
  const out = compose(S, S, [
    // hair drawn tight to the topknot; loose strands fall behind the ears to the shoulders
    rigLayer(S, S, null, (l) => {
      for (const x of [8.5, 22.5]) capsule(l, [x, 13], [x + (x < A ? -1.5 : 1.5), 27], 2, 1.5, 'hH');
    }),
    rigLayer(S, S, null, (l) => {
      slab(l, [[5, 27], [26, 27], [30, 33], [1, 33]], ROBE, { tilt: -0.4 });
      capsule(l, [A, 22], [A, 28], 3, 3.4, 'sS');
      poly(l, [[12.5, 26.5], [18.5, 26.5], [15.5, 31]], 'S');
      put(l, [[12, 27], [13, 28], [14, 29], [15, 30], [19, 27], [18, 28], [17, 29], [16, 30]], 'Q');
    }),
    // long pointed ears, angled up and out
    rigLayer(S, S, null, (l) => {
      for (const f of [(p: Pt) => p, (p: Pt) => mir(p, A)]) {
        poly(l, [f([9, 14.5]), f([1.5, 7]), f([9.5, 19])], 'S');
        put(l, [f([7, 14]), f([5, 12]), f([6, 13]), f([7, 15]), f([8, 16])], 's');
      }
    }),
    // the face, lined and warm
    rigLayer(S, S, null, (l) => {
      blob(l, [
        { cx: A, cy: 16.5, rx: 6.8, ry: 7.8 },
        { cx: A, cy: 20.5, rx: 5.4, ry: 4.6 },
      ], SKIN);
      put(l, [[12, 12], [13, 12], [15, 12], [16, 12], [18, 12]], 's'); // forehead lines
      put(l, [[10, 14], [11, 14], [12, 14], [13, 14], [18, 14], [19, 14], [20, 14], [21, 14]], 'H'); // brows
      put(l, [[11, 15], [12, 15], [13, 15], [18, 15], [19, 15], [20, 15]], 'K'); // upper lids
      put(l, [[11, 16], [19, 16]], 'W');
      put(l, [[12, 16], [20, 16]], 'e');
      put(l, [[13, 16], [18, 16]], 'K');
      put(l, [[9, 16], [22, 16], [10, 17], [21, 17]], 's'); // crow's feet
      put(l, [[16, 17], [16, 18], [15, 19], [17, 19]], 's'); // nose
      put(l, [[11, 19], [11, 20], [20, 19], [20, 20]], 's'); // smile lines
      put(l, [[12, 20], [19, 20], [13, 21], [14, 21], [15, 21], [16, 21], [17, 21], [18, 21]], 'm'); // smile
      put(l, [[14, 22], [15, 22], [16, 22], [17, 22]], 'T');
    }),
    // hair drawn back over the crown, the topknot and its tie
    rigLayer(S, S, null, (l) => {
      blob(l, [{ cx: A, cy: 10, rx: 7.8, ry: 4.4 }], HAIR);
      for (let y = 11; y < S; y++) for (let x = 0; x < S; x++) if (y > 11 || (x > 11 && x < 20)) if (l.get(x, y) !== '.') l.set(x, y, '.');
      put(l, [[11, 9], [12, 8], [14, 7], [17, 7], [19, 8]], 'i');
      blob(l, [{ cx: A, cy: 3.6, rx: 3.8, ry: 3.2 }], HAIR);
      for (let x = 12; x <= 19; x++) l.set(x, 6, 'b');
    }),
  ]);
  return crop(outline(out, 'K'), 0, 0, S, S);
}

function tibbetsMini(): Img {
  const A = 7.5;
  const S = 16;
  const out = compose(S, S, [
    rigLayer(S, S, null, (l) => {
      for (const x of [4, 11]) capsule(l, [x, 7], [x + (x < A ? -0.5 : 0.5), 13], 1.1, 0.9, 'hH');
      slab(l, [[3, 13], [12, 13], [14, 16], [1, 16]], ROBE, { tilt: -0.4 });
      poly(l, [[6, 13], [9, 13], [7.5, 15.5]], 'S');
    }),
    rigLayer(S, S, null, (l) => {
      for (const f of [(p: Pt) => p, (p: Pt) => mir(p, A)]) poly(l, [f([4, 7.5]), f([0.5, 4]), f([4.5, 10])], 'S');
    }),
    rigLayer(S, S, null, (l) => {
      blob(l, [{ cx: A, cy: 8.5, rx: 3.8, ry: 4.2 }], SKIN);
      put(l, [[5, 8], [9, 8]], 'e');
      put(l, [[5, 7], [6, 7], [9, 7], [10, 7]], 'K');
      put(l, [[6, 11], [7, 11], [8, 11], [9, 11]], 'm');
    }),
    rigLayer(S, S, null, (l) => {
      blob(l, [{ cx: A, cy: 5.5, rx: 4.2, ry: 2.4 }], HAIR);
      for (let y = 6; y < S; y++) for (let x = 0; x < S; x++) if (l.get(x, y) !== '.' && (y > 6 || (x > 4 && x < 11))) l.set(x, y, '.');
      blob(l, [{ cx: A, cy: 2, rx: 2.2, ry: 1.8 }], HAIR);
      for (let x = 6; x <= 9; x++) l.set(x, 3, 'b');
    }),
  ]);
  return crop(outline(out, 'K'), 0, 0, S, S);
}

export function generatePortraits(scene: Phaser.Scene): void {
  sheetFromFrames(scene, PortraitKey.missTibbetsLarge, [tibbetsLarge()], TIBBETS_PAL, 32, 32);
  sheetFromFrames(scene, PortraitKey.missTibbets, [tibbetsMini()], TIBBETS_PAL, 16, 16);
}

export const PORTRAIT_IMGS = { tibbetsLarge, tibbetsMini };
