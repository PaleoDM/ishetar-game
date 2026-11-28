import Phaser from 'phaser';
import { TILE_SIZE } from '../../../src/art/keys';

/** The tiles are authored 16x16; the tileset is Shining Force II's 24x24 (D-097), so each is resampled once at the end. */
const OLD = 16;
import { TILESET_KEY, TILE_INDEX, type TileName } from './keys';
import { C } from '../../../src/art/palette';
import { Canvas, Img, addSheet, blank, blit, img, resample, wrapShift, type Palette } from '../../../src/art/pixel';

/** One palette for the whole tileset strip (each tile uses well under 16 of these). */
export const TILE_PAL: Palette = {
  // grass
  a: C.grass0,
  b: C.grass1,
  c: C.grass2,
  d: C.grass3,
  e: C.grass4,
  f: C.grass5,
  // flowers
  W: C.steel3,
  Y: C.gold2,
  R: C.red2,
  P: C.fiend3,
  // dirt
  '1': C.dirt0,
  '2': C.dirt1,
  '3': C.dirt2,
  '4': C.dirt3,
  '5': C.dirt4,
  // foliage
  q: C.leaf0,
  r: C.leaf1,
  s: C.leaf2,
  t: C.leaf3,
  u: C.leaf4,
  // wood
  v: C.wood0,
  w: C.wood1,
  x: C.wood2,
  y: C.wood3,
  z: C.wood4,
  // grey stone
  A: C.stone0,
  B: C.stone1,
  D: C.stone2,
  E: C.stone3,
  F: C.stone4,
  // holy stone + gold
  G: C.holy0,
  H: C.holy1,
  I: C.holy2,
  J: C.holy3,
  K: C.holy4,
  L: C.gold1,
  M: C.gold2,
  N: C.gold3,
  // water
  '6': C.water0,
  '7': C.water1,
  '8': C.water2,
  '9': C.water3,
  '0': C.water4,
  '+': C.water5,
};

const fill = (c: string) => {
  const t = blank(OLD, OLD);
  t.px.fill(c);
  return t;
};
const stamp = (t: Img, s: Img, pts: [number, number][]) => {
  for (const [x, y] of pts) blit(t, s, x, y);
  return t;
};

// Small grass marks: a dark "v" with a lit blade tip.
const TUFT = img(`
  d..
  b.b
  .b.
`);
const TUFT_LIT = img(`
  .e.
  dbd
  .b.
`);

function grass(): Img {
  const t = fill('c');
  stamp(t, TUFT, [
    [1, 2],
    [9, 1],
    [12, 6],
    [4, 7],
    [1, 11],
    [9, 11],
  ]);
  stamp(t, TUFT_LIT, [[13, 12]]);
  t.set(6, 2, 'd');
  t.set(14, 9, 'd');
  t.set(5, 14, 'd');
  t.set(7, 10, 'b');
  return t;
}

function grassFlowers(): Img {
  const t = fill('c');
  stamp(t, TUFT, [
    [10, 2],
    [2, 9],
    [12, 11],
  ]);
  const white = img(`
    .W.
    WYW
    .Wb
  `);
  const red = img(`
    .R.
    RYR
    .Rb
  `);
  stamp(t, white, [
    [2, 2],
    [8, 11],
  ]);
  stamp(t, red, [[11, 6]]);
  stamp(t, img(['Y', 'b']), [
    [6, 6],
    [14, 1],
    [4, 13],
  ]);
  t.set(7, 6, 'd');
  return t;
}

function path(): Img {
  return img(`
    3333333333333333
    3343333332333333
    3333333333333433
    3332333333333333
    3333333545333333
    3333333442333233
    3433333323333333
    3333333333333333
    3333233333333343
    3333333333333333
    3333333333433333
    3354333333333333
    3342333233333233
    3333333333333333
    3333343333333333
    3233333333333333
  `);
}

function forest(): Img {
  // Dense low brush: darker undergrowth with leafy clumps that wrap across the tile edges,
  // so a patch reads as one continuous thicket instead of a grid of separate bushes.
  const t = fill('b');
  const put = (x: number, y: number, c: string) => t.set((x + 32) % 16, (y + 32) % 16, c);
  const clump = img(`
    .tut.
    tuutt
    stsss
    .rqr.
  `);
  const small = img(`
    tu.
    sts
    .r.
  `);
  const at = (s: Img, x0: number, y0: number) => {
    for (let y = 0; y < s.h; y++) for (let x = 0; x < s.w; x++) if (s.get(x, y) !== '.') put(x0 + x, y0 + y, s.get(x, y));
  };
  // grass showing through
  for (const [x, y] of [[3, 3], [11, 0], [8, 8], [0, 12], [14, 6], [6, 14]] as [number, number][]) {
    put(x, y, 'c');
    put(x + 1, y, 'c');
    put(x, y + 1, 'd');
  }
  for (const [x, y] of [[0, 0], [7, 2], [12, 4], [3, 7], [10, 10], [15, 11], [5, 12]] as [number, number][]) at(clump, x, y);
  for (const [x, y] of [[13, 0], [9, 6], [1, 4], [13, 14]] as [number, number][]) at(small, x, y);
  return t;
}

function rubble(): Img {
  // Broken masonry: two cut blocks, a cracked slab and loose chips in trampled dirt.
  return img(`
    cccccccccccccccc
    ccc2cccccccccbcc
    ccAAAAAcccccbcbc
    cAFFEEDAcccccccc
    cAEDDDBA2ccccccc
    cAADBBAA2cc3cccc
    cc2AAA222c323ccc
    ccc222cccc232ccc
    ccccccccccAAAAcc
    ccc3ccccAAFEEDAc
    cc343cccAEDDDBAc
    ccc3cccc2ADDBBA2
    cccccccc22AAAA22
    cbcbcAAAcc2222cc
    ccbccAEA2ccccccc
    ccccc2AA2ccccccc
  `);
}

function holy(): Img {
  // Pale flagstone with a faint engraved sun: pale-gold ring, rays cut as shallow grooves.
  return img(`
    KKKKKKKKKKKKKKKJ
    KJJJJJJJJJJJJJJH
    KJJJJJJIJJJJJJJH
    KJJIJJJJJJJIJJJH
    KJJJIJJNNJJIJJJH
    KJJJJJNKKNJJJJJH
    KJJJJNKJJKNJJJJH
    KJIJJNKJJKNJJIJH
    KJJJJNKJJKNJJJJH
    KJJJJJNKKNJJJJJH
    KJJJIJJNNJJIJJJH
    KJJIJJJJJJJJIJJH
    KJJJJJJIJJJJJJJH
    KJJJJJJJJJJJJJJH
    KJJJJJJJJJJJJIJH
    JHHHHHHHHHHHHHHI
  `);
}

const WATER_A = img(`
  8888888888888888
  8888888888888888
  8889900988888888
  8888777788888888
  8888888888888888
  8888888888888888
  8888888888990098
  8888888888877778
  8888888888888888
  8888888888888888
  0988888888888899
  7788888888888887
  8888888888888888
  8888888+88888888
  8888888888888888
  8888888888888888
`);

function water(frame: 0 | 1): Img {
  const a = cropTile(WATER_A);
  if (frame === 0) return a;
  // Frame B: the crests drift two pixels east and the glint moves (cyclic, so still seamless).
  const b = wrapShift(a, 2, 0);
  for (let i = 0; i < b.px.length; i++) if (b.px[i] === '+') b.px[i] = '8';
  b.set(3, 6, '+');
  b.set(12, 15, '0');
  return b;
}

function cropTile(src: Img): Img {
  const t = blank(OLD, OLD);
  for (let y = 0; y < OLD; y++) for (let x = 0; x < OLD; x++) t.set(x, y, src.get(x, y) === '.' ? '8' : src.get(x, y));
  return t;
}

function tree(): Img {
  return img(`
    cccccqqqqqqccccc
    cccqqtuuttsqqccc
    ccqtuuuttttssqcc
    cqtuuttttstssrqc
    cqtuttttsttssrqc
    qsttttssttssrsrq
    qstttsrrsssrssrq
    qrsttsssssrrssrq
    qrssssrssssssrrq
    qqrsssrrssrrrrqq
    cqrrssrrrrsrrrqc
    caqqrrrqqrrrqqac
    ccaaqqvxwwqqaacc
    cccbaavxwvaabccc
    ccccbbvxwvbbcccc
    ccccccavvaaccccc
  `);
}

function rock(): Img {
  return img(`
    cccccccccccccccc
    cccccAAAAAAccccc
    cccAAFFEEEDAAccc
    ccAFFEEEEDDDDAcc
    cAFEEEEDDDDDBDAc
    cAEEEDDDDDDBDBAc
    AEEEDDDDDBBDBBBA
    AEEDDDDDDBDBBBBA
    ADDDDBDDBBBBBBBA
    ADDDDDBBBBBBBBAA
    ADDDBBBBBBBBBBAa
    cABBBBBBBBBBBAAa
    caAAABBBBBAAAaac
    ccaaaAAAAAAaaacc
    cccbaaaaaaaabccc
    cccccbbbbbbccccc
  `);
}

function bridge(): Img {
  // Walked east-west across a north-south river: planks run vertically, rails top and bottom.
  return img(`
    vvvvvvvvvvvvvvvv
    zzyzzzzyzzzzzyzz
    yxyyyxyyyyxyyyxy
    wwvwwwwwvwwwwwwv
    vyxxwvyxxwvyxxwv
    vyxxwvyxxwvyxxwv
    vyxwwvyxxwvyxwwv
    vyxxwvyxwwvyxxwv
    vyxxwvyxxwvyxxwv
    vyxwwvyxxwvywxwv
    vyxxwvyxxwvyxxwv
    vxxxwvxxxwvxxxwv
    vvvvvvvvvvvvvvvv
    zzyzzzzyzzzzzyzz
    xxwxxxwxxxxwxxxw
    vvvvvvvvvvvvvvvv
  `);
}

function shrineFloor(): Img {
  // Staggered stone blocks; the second course is offset half a block and wraps, so it tiles.
  const t = fill('E');
  const block = (bx: number, by: number) => {
    for (let y = 0; y < 8; y++) {
      for (let x = 0; x < 8; x++) {
        const px = (bx + x + 16) % 16;
        const py = by + y;
        let c = 'E';
        if (x === 7 || y === 7) c = 'B';
        else if (y === 0 || x === 0) c = 'F';
        else if (x === 6 || y === 6) c = 'D';
        t.set(px, py, c);
      }
    }
  };
  block(0, 0);
  block(8, 0);
  block(4, 8);
  block(12, 8);
  t.set(3, 3, 'D');
  t.set(11, 2, 'D');
  t.set(13, 4, 'F');
  t.set(7, 11, 'D');
  t.set(1, 12, 'D');
  return t;
}

const BUILDERS: Record<TileName, () => Img> = {
  grass,
  grassFlowers,
  path,
  forest,
  rubble,
  holy,
  water0: () => water(0),
  water1: () => water(1),
  tree,
  rock,
  bridge,
  shrineFloor,
};

/** Each tile alone (for the gallery's tiling previews). */
export function tileImg(name: TileName): Img {
  return resample(cropTile16(BUILDERS[name]()), TILE_SIZE, TILE_SIZE);
}

function cropTile16(src: Img): Img {
  const t = blank(OLD, OLD);
  for (let y = 0; y < OLD; y++) for (let x = 0; x < OLD; x++) t.set(x, y, src.get(x, y));
  return t;
}

export function generateTiles(scene: Phaser.Scene): void {
  const names = Object.keys(TILE_INDEX) as TileName[];
  const c = new Canvas(TILE_SIZE * names.length, TILE_SIZE);
  for (const n of names) c.put(tileImg(n), TILE_PAL, TILE_INDEX[n] * TILE_SIZE, 0, `tile:${n}`);
  addSheet(scene, TILESET_KEY, c, TILE_SIZE, TILE_SIZE, names.length);
}
