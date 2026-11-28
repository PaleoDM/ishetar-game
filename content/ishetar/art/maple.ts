import { Img, blank, blit, img, remap } from '../../../src/art/pixel';
import { poly, type Pt } from '../../../src/art/rig';

/**
 * THE MAPLE TREE (D-085): the title backdrop, redrawn in the house style from its battle-map
 * reference (`Archive/Ishetar Web Game/Art Assets/Maps/Maple Tree.png`, AI-made, reference only).
 * The great autumn maple, its twisting trunk, the small waterfall from its roots into the lily pond,
 * the mossy stone island, the rocks and the lantern.
 *
 * Bespoke, like the characters: every cluster is an authored stamp (leaf clumps, bark, rocks, moss,
 * lilies, the lantern, the waterfall), and each composition places them by hand, one coordinate at
 * a time. Big flat masses (the water, the banks, the trunk's strands) are polygons whose vertices
 * are placed by hand. No noise and no random scatter.
 *
 * The approved composition (round 1's A, "under the maple") is laid out as the title screen: the logo
 * sits over the canopy's dark underside (about y 46-90), PRESS START over open water (y 160-168) and
 * the credit line over the dark foreground bank (y 206). Light comes from the upper left (§4).
 * Motion is separate layers: falling leaves (wraps both ways) and a two-frame water shimmer.
 */
export const MW = 256;
export const MH = 224;

export const MAPLE_PAL: Readonly<Record<string, number>> = {
  k: 0x181018, // ink
  q: 0x201020, // the deep shade under the canopy
  Q: 0x301828,
  // maple leaves, deepest to brightest (hue runs crimson-purple -> red -> orange -> gold)
  '1': 0x401020,
  '2': 0x701820,
  '3': 0xa02810,
  '4': 0xc84810,
  '5': 0xe87020,
  '6': 0xf8a038,
  '7': 0xf8d058,
  '8': 0xf8f098,
  // bark
  a: 0x281810,
  b: 0x402818,
  c: 0x603820,
  d: 0x885030,
  e: 0xb07040,
  f: 0xd09858,
  // moss and grass (yellow-green, as the reference)
  g: 0x183020,
  G: 0x284828,
  m: 0x406830,
  M: 0x689038,
  n: 0x98b840,
  N: 0xc8d860,
  // stone (warm grey)
  r: 0x302838,
  R: 0x504858,
  s: 0x787078,
  S: 0xa09890,
  T: 0xc8c0b0,
  // water
  w: 0x102030,
  W: 0x183850,
  x: 0x205868,
  X: 0x287880,
  y: 0x40a0a8,
  Y: 0x88d0d0,
  Z: 0xe8f8f8,
  // lilies' flowers
  p: 0xf090b0,
  P: 0xc05080,
  o: 0xf8e0f0,
  // the lantern's light
  L: 0xf8d070,
  j: 0xf8f8d0,
  J: 0xe89038,
};

// ============================================================================ authored stamps

/** Leaf clumps, lit from the upper left: the big one, a medium, a small, a hanging one. */
const CLUMP_L = img(`
  ......7...67....
  ...6.6776.6776..
  ..6677766677665.
  .567777666776654
  5667766566665543
  .56666556665543.
  456655455554433.
  .4555445544333..
  .3445434443332..
  ..34433433322...
  ...322.3322.....
  ....2...2.......
`);
const CLUMP_M = img(`
  ...7..67...
  .66766776..
  5677666765.
  56766576654
  .5665565543
  45554455433
  .344434333.
  ..3332.32..
  ...2...2...
`);
const CLUMP_S = img(`
  ..67...
  .6776..
  567665.
  .56654.
  .45543.
  ..332..
`);
const CLUMP_HANG = img(`
  ..5665.665..
  .566556655 4
  4556655554 3
  .45554455433
  .3445344433.
  ..343.3432..
  ..32..232...
  ...2...2....
  .......2....
`);
const LEAF = { L: CLUMP_L, M: CLUMP_M, S: CLUMP_S, H: CLUMP_HANG } as const;
type LeafKind = keyof typeof LEAF;
/** Darker copies for depth: each step moves every leaf colour one step down its ramp. */
const LEAF_DOWN: Record<string, string> = { '8': '7', '7': '6', '6': '5', '5': '4', '4': '3', '3': '2', '2': '1', '1': 'Q' };
/** The sunlit copy (upper left of the canopy): one step up. */
const LEAF_UP: Record<string, string> = { '7': '8', '6': '7', '5': '6', '4': '5', '3': '4', '2': '3' };
function shaded(src: Img, steps: number): Img {
  let out = src;
  for (let i = 0; i < steps; i++) out = remap(out, LEAF_DOWN);
  return out;
}

/** Rocks: a big boulder, a medium, a small, a flat stepping stone. Top face lit, front face in shade. */
const ROCK_L = img(`
  .....kkkkkkkk.....
  ...kkTTTTTSSSkk...
  ..kTTTTSSSSSSssk..
  .kSTTSSSSSSSsssRk.
  .kSSSSSSssssssRRk.
  kssSSsssssRRRRRRrk
  ksssssssRRRRRRRrrk
  kRsssRRRRRRRrRrrrk
  kRRssRRRRRRrrrrrk.
  .kRRRRRRrrRrrrrk..
  ..kkRRrrrrrrrkk...
  ....kkkkkkkkk.....
`);
const ROCK_M = img(`
  ...kkkkkk...
  .kkTTTSSSkk.
  kTTTSSSSsssk
  kSSSSsssRRRk
  ksssssRRRRrk
  kRssRRRRrrrk
  .kRRRRrrrrk.
  ..kkkkkkkk..
`);
const ROCK_S = img(`
  .kkkkkk.
  kTTSSssk
  kSsssRRk
  kRRRRrrk
  .kkkkkk.
`);
const STEP = img(`
  ..kkkkkkkkkk..
  .kTTTTSSSSssk.
  kSSSSSsssssRRk
  .kRRRRRRRrrrk.
  ..kkkkkkkkkk..
`);
const ROCK = { L: ROCK_L, M: ROCK_M, S: ROCK_S, T: STEP } as const;
type RockKind = keyof typeof ROCK;
/** Rocks in the far shade: the same stones, darker. */
const STONE_DOWN: Record<string, string> = { T: 's', S: 'R', s: 'R', R: 'r', r: 'r' };

/** Moss caps that drape over the top of a rock. */
const MOSS_L = img(`
  ...NNn..Nn.....
  .nNNnnnnnnMM...
  nnMMMnMMMMMMMm.
  MMmMmmMmmMmmmmG
  .mG.mGm.mG.Gm..
  ..G...G...G....
`);
const MOSS_S = img(`
  .NnnN..
  nnMMMn.
  MmMmmMm
  .G.mG.G
`);
/** Grass tufts and flowers on the banks. */
const TUFT = img(`
  ..N...N
  .nN..nM
  MnM.MnM
  mMmMmMm
`);
const TUFT_S = img(`
  .N.n
  nMnM
  mMmm
`);
const FLOWERS = img(`
  .p...o.
  pPp.oPo
  .p.M.o.
  .M.mM..
`);
/** Lily pads, seen at a slant, and a lily flower. */
const PAD_L = img(`
  ..nnN.nn.
  .MnnnnMMm
  mMMMMMMmG
  .GGmmmGG.
`);
const PAD_XL = img(`
  ....nnNNn.nnn...
  ..nnNNnnnnnnMMm.
  .MnnnnMMMMMnMMmG
  mMMMMMMMMmMMmmGG
  .GGmmmmmGGmmGG..
`);
const PAD_S = img(`
  .nNnn.
  MMnnMm
  .GmmG.
`);
const LILY = img(`
  .o.o.
  opPpo
  GpPpG
`);
/** The lantern on its post (the light is the warm halo stamped under it). */
const LANTERN = img(`
  ...kkk...
  ..kcdck..
  .kkkkkkk.
  .kbLLLbk.
  .kLjjjLk.
  .kLjjjLk.
  .kbLLLbk.
  .kkkkkkk.
  ..kbbbk..
  ...kck...
  ...kck...
  ...kck...
  ...kck...
  ..kkckk..
  .kcdddck.
  .kkkkkkk.
`);
const GLOW = img(`
  ...nnNNnn...
  .nnNNJNNNnn.
  nNNJNNNNJNNn
  .nnNNNNNNnn.
`);
/**
 * The small waterfall from the roots: a mossy stone lip, a sheet of vertical streaks (brighter on
 * the lit left), and foam where it meets the pond. Each column's streak pattern is authored and
 * scrolls down one row per frame, which is the shimmer.
 */
const FALL_COLS = ['yYyy', 'YZYY', 'ZZYZ', 'ZYZZ', 'YZZY', 'ZYYZ', 'YYZY', 'yYYy', 'YyyY', 'yyYy', 'Xyyy', 'XXyX'];
function waterfall(frame: number, h = 14): Img {
  const w = FALL_COLS.length;
  const out = blank(w + 10, h + 7);
  const ox = 5;
  // the lip: a mossy stone the water spills over
  const lip = ['....nNNnnNnM....', '..kMnnMMnMMmMk..', '.kSTTSTSSTSsSRk.', 'kRSSssssssssRRrk'];
  lip.forEach((r, y) => { for (let x = 0; x < r.length; x++) if (r[x] !== '.') out.set(x + ox - 2, y, r[x]); });
  for (let y = 0; y < h; y++) {
    out.set(ox - 1, y + 4, 'k');
    out.set(ox + w, y + 4, 'k');
    for (let x = 0; x < w; x++) out.set(ox + x, y + 4, FALL_COLS[x][(y - frame + 400) % 4]);
  }
  // foam and the first ripple ring where it meets the pond
  const foam = ['...ZZYZZZZYZZZZY...', '.YZZZYZZZZZYZZYZZy.', '..yZyYyZyyZyYyZy...', 'XX..XXX......XXX..XX'];
  const off = frame % 2;
  foam.forEach((r, i) => {
    for (let x = 0; x < r.length; x++) if (r[x] !== '.') out.set(Math.min(out.w - 1, x + (i === 1 ? off : 0)), h + 3 + i, r[x]);
  });
  return out;
}

/** Falling leaves for the motion layer. */
const FALLEN = [img(`.6.\n656\n.4.`), img(`56.\n.54`), img(`.7.6\n6665\n.54.`), img(`5.\n45`)];

// ============================================================================ painting helpers

const put = (dst: Img, src: Img, x: number, y: number) => blit(dst, src, x, y);
const fillPoly = (dst: Img, pts: readonly Pt[], c: string) => poly(dst, pts, c);
/** Horizontal runs: [x, y, length, colour], placed by hand (ripples, highlights, edges). */
function runs(dst: Img, list: readonly (readonly [number, number, number, string])[]): void {
  for (const [x, y, n, c] of list) for (let i = 0; i < n; i++) dst.set(x + i, y, c);
}
/** Recolour pixels of one set of chars inside a polygon (light on a bank, a reflection). */
function tint(dst: Img, pts: readonly Pt[], map: Readonly<Record<string, string>>): void {
  const m = poly(blank(dst.w, dst.h), pts, '#');
  for (let i = 0; i < dst.px.length; i++) if (m.px[i] === '#' && map[dst.px[i]]) dst.px[i] = map[dst.px[i]];
}
/** Rocks: [kind, x, y, far?]. */
function rocks(dst: Img, list: readonly (readonly [RockKind, number, number, boolean?])[]): void {
  for (const [k, x, y, far] of list) put(dst, far ? remap(ROCK[k], STONE_DOWN) : ROCK[k], x, y);
}

/**
 * A trunk strand: a twisting band given by hand as rows [y, left x, right x] (keyframes every few
 * rows, joined straight). Shaded across its width like a rope lit from the left: a lit rim, a
 * highlight band, the mid bark, then the shadow side and an ink edge, so overlapping strands read
 * as separate and twisting. `core` strands are the dark wood behind the others.
 */
function strand(dst: Img, keys: readonly (readonly [number, number, number])[], core = false): void {
  for (let i = 0; i + 1 < keys.length; i++) {
    const [y0, l0, r0] = keys[i];
    const [y1, l1, r1] = keys[i + 1];
    for (let y = y0; y < y1 || (i + 2 === keys.length && y === y1); y++) {
      const t = y1 === y0 ? 0 : (y - y0) / (y1 - y0);
      const l = Math.round(l0 + (l1 - l0) * t);
      const r = Math.round(r0 + (r1 - r0) * t);
      for (let x = l; x <= r; x++) {
        const u = r === l ? 0 : (x - l) / (r - l);
        const c = core ? (u < 0.5 ? 'c' : 'b') : x === r ? 'a' : x === l ? 'd' : u < 0.34 ? 'e' : u < 0.56 ? 'd' : u < 0.82 ? 'c' : 'b';
        dst.set(x, y, c);
      }
    }
  }
}
/** Bark details placed by hand on the trunk: a split groove, a short groove, a knot, a lit fleck. */
const BARK = {
  groove: img(`
    .b.
    .ba
    ba.
    b..
    ab.
    .b.
    .a.
  `),
  short: img(`
    b.
    ab
    .b
    .a
  `),
  knot: img(`
    .cbc.
    cbaab
    cbaab
    .cbb.
  `),
  fleck: img(`
    f.
    ef
    .e
  `),
} as const;
function bark(dst: Img, list: readonly (readonly [keyof typeof BARK, number, number])[]): void {
  for (const [k, x, y] of list) blit(dst, BARK[k], x, y, { onlyOver: true });
}

/**
 * A row of leaf clumps, written by hand as "kind+x" items (for example "L-6 M8 S30"), all at one y
 * and one depth. Rows are listed back to front, so later rows overlap earlier ones.
 */
function leafRow(dst: Img, y: number, items: string, darker = 0): void {
  for (const it of items.trim().split(/\s+/)) {
    const k = it[0] as LeafKind;
    const [x, dy = '0', dd] = it.slice(1).split('/');
    const d = dd === undefined ? darker : Number(dd);
    put(dst, d > 0 ? shaded(LEAF[k], d) : d < 0 ? remap(LEAF[k], LEAF_UP) : LEAF[k], Number(x), y + Number(dy));
  }
}
/**
 * A branch: a tapering polygon placed by hand, shaded like the strands but across its thickness:
 * a lit top edge (the light is above), the mid bark, a shadowed underside and an ink edge.
 */
function branch(dst: Img, pts: readonly Pt[]): void {
  const m = poly(blank(dst.w, dst.h), pts, '#');
  for (let x = 0; x < dst.w; x++) {
    let top = -1;
    let bot = -1;
    for (let y = 0; y < dst.h; y++) if (m.get(x, y) === '#') { if (top < 0) top = y; bot = y; }
    if (top < 0) continue;
    for (let y = top; y <= bot; y++) {
      const k = y - top;
      const fromB = bot - y;
      dst.set(x, y, fromB === 0 && bot - top > 2 ? 'a' : k === 0 ? 'e' : k === 1 && bot - top > 4 ? 'e' : fromB <= 1 ? 'b' : k <= (bot - top) / 2 ? 'd' : 'c');
    }
  }
}

// ============================================================================ composition A: under the maple

/** The canopy for A: a solid mass across the top and down both sides, framing the dark shade the logo sits in. */
const CANOPY_A: Pt[] = [
  [0, 0], [256, 0], [256, 124], [240, 120], [228, 108], [220, 92], [214, 72], [204, 54], [188, 42], [164, 36], [128, 38],
  [92, 36], [68, 42], [52, 54], [42, 72], [36, 92], [28, 108], [16, 120], [0, 124],
];

function backdropA(): Img {
  const im = blank(MW, MH);
  fillPoly(im, [[0, 0], [MW, 0], [MW, MH], [0, MH]], 'q');
  // the far rock wall round the pond, in shade
  fillPoly(im, [[0, 116], [48, 122], [90, 128], [128, 130], [166, 128], [208, 122], [256, 116], [256, 156], [0, 156]], 'g');
  rocks(im, [
    ['L', 30, 118, true], ['M', 52, 124, true], ['L', 64, 130, true], ['S', 84, 136, true],
    ['L', 206, 118, true], ['M', 192, 126, true], ['L', 174, 130, true], ['S', 164, 136, true],
  ]);
  put(im, MOSS_L, 30, 116);
  put(im, MOSS_L, 208, 116);
  put(im, MOSS_S, 66, 128);
  put(im, MOSS_S, 178, 128);
  // two great branches leave the trunk and rise into the canopy, tapering
  branch(im, [[114, 96], [104, 82], [90, 70], [72, 62], [56, 54], [44, 44], [38, 46], [48, 58], [66, 68], [84, 76], [98, 88], [106, 102]]);
  branch(im, [[142, 96], [152, 82], [166, 70], [184, 62], [200, 54], [212, 44], [218, 46], [208, 58], [190, 68], [172, 76], [158, 88], [150, 102]]);
  // the twisting trunk: a dark core, two back strands that flare into the roots, two front
  // strands that wind across them
  strand(im, [[36, 114, 142], [70, 112, 144], [100, 106, 150], [120, 98, 158], [134, 88, 168], [146, 74, 184]], true);
  strand(im, [[36, 116, 130], [70, 112, 128], [100, 106, 124], [120, 96, 116], [134, 84, 106], [146, 68, 94]]);
  strand(im, [[36, 126, 141], [70, 128, 144], [100, 132, 150], [120, 140, 160], [134, 150, 172], [146, 162, 188]]);
  strand(im, [[36, 113, 127], [60, 117, 131], [84, 123, 138], [104, 121, 137], [120, 112, 130], [134, 102, 122], [148, 92, 114]]);
  strand(im, [[36, 129, 143], [60, 125, 139], [84, 115, 130], [104, 121, 137], [120, 131, 149], [134, 138, 158], [148, 142, 164]]);
  bark(im, [
    ['groove', 120, 96], ['short', 116, 110], ['knot', 104, 122], ['groove', 94, 130], ['short', 86, 138],
    ['groove', 140, 100], ['short', 144, 114], ['groove', 152, 126], ['short', 160, 136], ['knot', 128, 112],
    ['fleck', 118, 104], ['fleck', 110, 118], ['fleck', 126, 92], ['fleck', 134, 124], ['fleck', 100, 134], ['fleck', 146, 132],
  ]);
  // roots, mossy where they meet the water
  put(im, MOSS_L, 76, 140);
  put(im, MOSS_L, 98, 143);
  put(im, MOSS_S, 112, 142);
  put(im, MOSS_S, 134, 142);
  put(im, MOSS_L, 146, 143);
  put(im, MOSS_L, 166, 140);
  // the waterfall between the roots
  put(im, waterfall(0), FALL[0], FALL[1]);
  // the pond
  const POND: Pt[] = [[24, 152], [60, 148], [100, 152], [128, 156], [158, 152], [196, 148], [232, 152], [244, 168], [232, 192], [190, 202], [128, 206], [66, 202], [24, 192], [12, 170]];
  fillPoly(im, POND, 'x');
  runs(im, [
    [30, 153, 62, 'W'], [166, 153, 62, 'W'], [40, 154, 46, 'W'], [172, 154, 46, 'W'],
    // the trunk's reflection
    [96, 158, 64, 'w'], [100, 160, 56, 'w'], [106, 162, 44, 'w'], [112, 164, 32, 'w'], [118, 166, 20, 'w'],
    // the canopy's reflection, warm dashes
    [32, 158, 8, '3'], [50, 161, 10, '3'], [196, 158, 8, '3'], [212, 161, 10, '3'], [40, 164, 6, '2'], [206, 165, 6, '2'],
    // ripples
    [28, 170, 10, 'X'], [46, 176, 14, 'X'], [24, 184, 12, 'X'], [70, 188, 16, 'X'], [100, 194, 20, 'X'], [150, 196, 18, 'X'],
    [190, 186, 14, 'X'], [214, 176, 12, 'X'], [86, 174, 6, 'y'], [172, 172, 6, 'y'], [60, 194, 6, 'y'], [204, 192, 6, 'y'],
    [118, 155, 20, 'Y'], [112, 156, 8, 'y'], [136, 156, 8, 'y'],
  ]);
  // lily pads and flowers, kept off PRESS START (x 92-164, y 158-170)
  for (const [x, y] of [[40, 168], [62, 178], [34, 186], [84, 196], [206, 170], [222, 184], [176, 194]] as const) put(im, PAD_L, x, y);
  for (const [x, y] of [[54, 173], [78, 185], [198, 180], [148, 191], [102, 187]] as const) put(im, PAD_S, x, y);
  put(im, PAD_XL, 26, 178);
  put(im, PAD_XL, 200, 190);
  put(im, LILY, 64, 175);
  put(im, LILY, 224, 181);
  put(im, LILY, 32, 176);
  put(im, LILY, 206, 188);
  // the mossy stone island, right of the text
  put(im, ROCK_L, 170, 172);
  put(im, ROCK_M, 186, 178);
  put(im, MOSS_L, 168, 170);
  put(im, MOSS_S, 186, 176);
  put(im, FLOWERS, 176, 167);
  // the banks
  fillPoly(im, [[0, 146], [24, 152], [12, 170], [24, 192], [66, 202], [128, 206], [190, 202], [232, 192], [244, 168], [232, 152], [256, 146], [256, MH], [0, MH]], 'm');
  tint(im, [[0, 146], [24, 152], [12, 170], [24, 192], [10, 200], [0, 196]], { m: 'M' });
  tint(im, [[256, 146], [232, 152], [244, 168], [232, 192], [246, 200], [256, 196]], { m: 'M' });
  fillPoly(im, [[0, 206], [60, 208], [128, 212], [196, 208], [256, 206], [256, MH], [0, MH]], 'G');
  fillPoly(im, [[0, 216], [80, 218], [176, 218], [256, 216], [256, MH], [0, MH]], 'g');
  // stones round the rim: big ones at the corners, smaller toward the middle
  rocks(im, [
    ['L', 0, 140], ['M', 22, 146], ['L', -4, 176], ['M', 10, 192], ['S', 30, 196], ['M', 36, 202],
    ['L', 238, 140], ['M', 222, 146], ['L', 242, 176], ['M', 234, 192], ['S', 216, 196], ['M', 208, 202],
    ['T', 14, 204], ['S', 84, 200], ['S', 164, 200],
  ]);
  put(im, MOSS_L, 0, 138);
  put(im, MOSS_L, 240, 138);
  // the lantern on the left bank, with its warm light on the grass
  put(im, GLOW, 22, 157);
  put(im, LANTERN, 24, 144);
  // tufts and flowers on the banks
  for (const [x, y] of [[4, 158], [40, 160], [2, 196], [40, 210], [212, 210], [246, 158], [236, 202]] as const) put(im, TUFT, x, y);
  for (const [x, y] of [[20, 172], [238, 170], [30, 214], [222, 216]] as const) put(im, TUFT_S, x, y);
  put(im, FLOWERS, 8, 168);
  put(im, FLOWERS, 244, 168);
  // the foreground corners: big boulders frame the bottom
  rocks(im, [['L', -6, 208], ['L', 244, 206], ['M', 14, 214], ['M', 230, 214]]);
  // the canopy: a solid shadowed mass, then clumps from the deepest to the sunlit front, placed by
  // hand; the upper left catches the sun and the right side falls into shade
  fillPoly(im, CANOPY_A, '2');
  leafRow(im, 28, 'L58/4 M73/1 L88/6 S104/3 M113/0 L126/5 M141/2 S155/6 L163/1 M178/4 L188/7', 2);
  leafRow(im, 40, 'M46/6 L52/0 S66/9 S186/8 L192/1 M202/6', 2);
  leafRow(im, 58, 'L38/0 M34/14 L204/2 M210/15', 2);
  leafRow(im, 86, 'L30/0 M24/12 L22/22 M212/1 L214/12 M222/24', 2);
  leafRow(im, 14, 'L-6/2/0 L7/-1/0 L21/3/0 L36/0/1 L52/4/1 L67/1/1 L83/5/1 L98/2/1 L112/6/1 L127/1/1 L143/5/1 L158/2/1 L174/6/1 L189/2/2 L205/5/1 L219/1/2 L236/4/2 L250/0/2');
  leafRow(im, 26, 'M50/2 L60/-1 M78/4 L93/0 M110/5 L121/1 M138/3 L150/0 M166/4 L176/1 M192/3', 1);
  leafRow(im, 30, 'L-4/0/0 M10/6/0 L230/2/2 M243/8/2');
  leafRow(im, 44, 'L-6/0/0 L9/5/0 M24/-2/1 M220/0/2 L228/6/2 L245/1/2');
  leafRow(im, 60, 'L-4/0/0 M12/6/1 L22/-1/1 L218/1/2 M232/7/2 L246/-1/2');
  leafRow(im, 74, 'M-2/2/0 L8/0/1 L20/9/1 L218/8/2 L232/1/2 M248/3/2');
  leafRow(im, 90, 'L-6/0/0 M8/4/1 L18/12/1 L220/13/2 M236/4/2 L246/0/2');
  leafRow(im, 104, 'M-2/2/1 L4/10/1 L238/9/2 M250/2/2');
  leafRow(im, -2, 'L-6/0/-1 M9/-1/-1 L17/1/-1 M33/-2/-1 L42/2/-1 S57/4/-1 L63/-1/0 M79/2/0 L88/-3/0 M104/1/0 L112/-2/0 S128/3/0 L134/0/0 M150/2/0 L158/-3/0 M174/1/0 L183/-1/1 S199/3/1 L205/0/1 M221/-2/1 L229/2/1 M245/-1/1 L250/3/1');
  leafRow(im, 8, 'S2/1/-1 M22/3/-1 S44/0/-1 M62/2/0 S86/4/0 M100/0/0 S120/2/0 M140/4/0 S166/1/0 M186/3/1 S210/0/1 M230/2/1');
  leafRow(im, 20, 'H12/0/-1 H40/2/-1 H66/-1/0 H96/3/0 H122/0/0 H150/2/0 H176/-1/0 H204/3/1 H230/1/1');
  leafRow(im, 32, 'H46/2/0 H70/0/0 S86/6/0 H178/1/1 S196/4/1');
  leafRow(im, 24, 'L-8/0/-1 M5/8/-1 M238/9/1 L247/0/1');
  leafRow(im, 38, 'M-4/6/-1 L4/0/0 H18/12/0 H230/10/1 L240/1/1 M250/7/1');
  leafRow(im, 54, 'L-8/0/0 H8/8/0 S26/4/0 S224/6/1 H238/9/1 L248/0/1');
  leafRow(im, 68, 'M-2/4/0 L2/-2/0 H22/10/0 H226/9/1 L242/-1/1 M250/5/1');
  leafRow(im, 84, 'L-6/0/0 H10/6/0 S28/12/0 S218/13/1 H236/7/1 L246/0/1');
  leafRow(im, 100, 'H-2/0/0 M6/6/0 H20/12/0 H224/12/1 M238/7/1 H248/0/1');
  leafRow(im, 114, 'H2/0/0 S14/4/0 S234/5/1 H244/0/1');
  return im;
}

// ============================================================================ the motion layers

/** Falling leaves: a layer that wraps both ways, scrolled down and left by the scene. */
export function mapleLeaves(): Img {
  const im = blank(MW, MH);
  const at: readonly (readonly [number, number, number])[] = [
    [20, 30, 0], [70, 12, 1], [118, 52, 2], [176, 24, 0], [226, 60, 3], [44, 96, 2], [96, 120, 0], [150, 100, 1],
    [208, 132, 2], [30, 160, 3], [80, 184, 1], [136, 150, 3], [184, 196, 0], [240, 176, 1],
  ];
  for (const [x, y, k] of at) put(im, FALLEN[k], x, y);
  return im;
}

/** The water shimmer: glints that trade places between two frames, plus the waterfall's streaks. */
export function mapleShimmer(frame: 0 | 1): Img {
  const im = blank(MW, MH);
  runs(im, GLINTS.filter((_, i) => i % 2 === frame));
  put(im, waterfall(frame + 1), FALL[0], FALL[1]);
  return im;
}
const GLINTS: readonly (readonly [number, number, number, string])[] = [
  [34, 172, 3, 'Y'], [52, 182, 2, 'Y'], [92, 190, 3, 'Y'], [140, 198, 2, 'Y'], [180, 188, 3, 'Y'], [214, 180, 2, 'Y'],
  [28, 178, 2, 'Y'], [60, 168, 3, 'Y'], [110, 196, 2, 'Y'], [162, 194, 3, 'Y'], [200, 172, 2, 'Y'], [226, 174, 3, 'Y'],
];
const FALL: Pt = [117, 135];

/** The title backdrop: composition A, "under the maple", approved by the user as is (round 1). */
export const mapleBackdrop = backdropA;
