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
 * Two compositions for round 1 (`a` and `b`), both laid out as the title screen: the logo sits over
 * the canopy's dark underside (about y 46-90), PRESS START over open water (y 160-168) and the credit
 * line over the dark foreground bank (y 206). Light comes from the upper left (style guide §4).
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
  put(im, waterfall(0), FALL_A[0], FALL_A[1]);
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

// ============================================================================ composition B: across the pond

/**
 * The canopy for B: the tree stands on the left bank, so its crown spreads from the upper left,
 * hangs low down the left side and lifts away to the right, opening the far bank and its cave.
 */
const CANOPY_B: Pt[] = [
  [0, 0], [256, 0], [256, 88], [246, 84], [238, 70], [228, 54], [208, 42], [176, 34], [140, 34], [108, 38],
  [86, 44], [64, 54], [46, 70], [36, 94], [28, 118], [16, 134], [0, 140],
];

function backdropB(): Img {
  const im = blank(MW, MH);
  fillPoly(im, [[0, 0], [MW, 0], [MW, MH], [0, MH]], 'q');
  // the far bank: a rock wall with the dark cave mouth, in shade
  fillPoly(im, [[70, 132], [110, 124], [150, 108], [190, 98], [230, 94], [256, 96], [256, 156], [70, 156]], 'r');
  fillPoly(im, [[70, 140], [120, 136], [180, 138], [256, 134], [256, 156], [70, 156]], 'g');
  fillPoly(im, [[194, 138], [196, 120], [202, 110], [212, 106], [222, 110], [228, 120], [230, 138]], 'w');
  runs(im, [[204, 109, 16, 'r'], [200, 112, 4, 'r'], [222, 112, 4, 'r'], [198, 116, 3, 'r'], [226, 116, 3, 'r']]);
  rocks(im, [
    ['L', 140, 106, true], ['M', 156, 102, true], ['L', 168, 98, true], ['M', 182, 96, true], ['L', 230, 94, true], ['M', 244, 96, true],
    ['L', 124, 114, true], ['M', 144, 116, true], ['L', 158, 112, true], ['M', 176, 108, true], ['L', 238, 106, true],
    ['L', 106, 124, true], ['M', 124, 126, true], ['L', 140, 124, true], ['M', 158, 122, true], ['L', 172, 120, true], ['M', 186, 118, true],
    ['M', 232, 120, true], ['L', 240, 126, true], ['S', 92, 132, true], ['M', 150, 132, true], ['L', 166, 130, true], ['S', 186, 132, true], ['M', 230, 134, true],
  ]);
  put(im, MOSS_L, 140, 106);
  put(im, MOSS_L, 176, 98);
  put(im, MOSS_L, 232, 96);
  put(im, MOSS_S, 160, 102);
  put(im, MOSS_S, 120, 118);
  put(im, MOSS_S, 240, 132);
  put(im, MOSS_L, 194, 104);
  // the great branch sweeps right under the crown
  branch(im, [[78, 62], [96, 46], [124, 34], [160, 26], [196, 22], [226, 20], [226, 26], [196, 30], [162, 34], [128, 42], [102, 54], [86, 72]]);
  // the twisting trunk on the left bank, leaning out over the water
  strand(im, [[20, 50, 82], [60, 46, 84], [100, 40, 86], [124, 30, 92], [138, 18, 100], [148, 4, 116]], true);
  strand(im, [[20, 52, 66], [60, 48, 64], [100, 42, 60], [124, 32, 52], [138, 20, 42], [148, 4, 30]]);
  strand(im, [[20, 66, 82], [60, 68, 84], [100, 70, 86], [124, 74, 94], [138, 82, 104], [148, 94, 118]]);
  strand(im, [[20, 50, 64], [44, 54, 68], [70, 62, 78], [96, 58, 74], [118, 48, 66], [134, 40, 60], [148, 34, 56]]);
  strand(im, [[20, 66, 80], [44, 62, 76], [70, 52, 68], [96, 60, 76], [118, 66, 84], [134, 70, 90], [148, 70, 92]]);
  bark(im, [
    ['groove', 58, 70], ['short', 56, 86], ['knot', 46, 104], ['groove', 40, 118], ['short', 30, 134],
    ['groove', 76, 74], ['short', 78, 92], ['groove', 82, 108], ['short', 90, 126], ['knot', 66, 90],
    ['fleck', 54, 78], ['fleck', 50, 96], ['fleck', 62, 64], ['fleck', 70, 112], ['fleck', 42, 128], ['fleck', 84, 132],
  ]);
  put(im, MOSS_L, 8, 140);
  put(im, MOSS_L, 30, 143);
  put(im, MOSS_S, 54, 144);
  put(im, MOSS_L, 74, 143);
  put(im, MOSS_L, 96, 140);
  put(im, waterfall(0), FALL_B[0], FALL_B[1]);
  // the pond, wider: it runs from the roots across to the far bank
  const POND: Pt[] = [[60, 150], [100, 152], [140, 150], [180, 150], [220, 152], [250, 158], [252, 182], [236, 198], [196, 204], [140, 206], [86, 204], [44, 196], [20, 180], [26, 160]];
  fillPoly(im, POND, 'x');
  runs(im, [
    [64, 153, 182, 'W'], [80, 154, 150, 'W'], [30, 158, 30, 'W'],
    // the trunk's and the cave's reflections
    [34, 160, 60, 'w'], [38, 162, 52, 'w'], [44, 164, 40, 'w'], [50, 166, 28, 'w'], [196, 156, 32, 'w'], [200, 158, 24, 'w'], [204, 160, 16, 'w'],
    // the canopy's reflection, warm dashes
    [44, 170, 8, '3'], [30, 176, 10, '3'], [62, 174, 6, '2'], [112, 156, 10, '3'], [140, 157, 8, '2'],
    // ripples
    [100, 176, 12, 'X'], [36, 186, 14, 'X'], [64, 192, 16, 'X'], [100, 196, 20, 'X'], [150, 198, 18, 'X'], [196, 194, 14, 'X'],
    [226, 184, 12, 'X'], [170, 180, 10, 'X'], [80, 182, 6, 'y'], [180, 188, 6, 'y'], [128, 192, 6, 'y'], [216, 176, 6, 'y'],
    [100, 155, 18, 'Y'], [96, 156, 6, 'y'], [116, 156, 6, 'y'],
  ]);
  // lily pads and flowers, kept off PRESS START (x 92-164, y 158-170)
  for (const [x, y] of [[40, 180], [62, 186], [28, 170], [170, 186], [226, 170], [236, 188], [120, 196]] as const) put(im, PAD_L, x, y);
  for (const [x, y] of [[56, 178], [84, 192], [214, 186], [150, 190], [190, 196]] as const) put(im, PAD_S, x, y);
  put(im, PAD_XL, 30, 188);
  put(im, PAD_XL, 210, 176);
  put(im, LILY, 64, 183);
  put(im, LILY, 228, 167);
  put(im, LILY, 172, 183);
  put(im, LILY, 36, 186);
  // the mossy stone island, right of the text
  put(im, ROCK_L, 178, 160);
  put(im, ROCK_M, 194, 166);
  put(im, ROCK_S, 172, 168);
  put(im, MOSS_L, 176, 158);
  put(im, MOSS_S, 194, 164);
  put(im, FLOWERS, 184, 155);
  // the banks
  fillPoly(im, [[0, 146], [60, 150], [26, 160], [20, 180], [44, 196], [86, 204], [140, 206], [196, 204], [236, 198], [252, 182], [250, 158], [256, 156], [256, MH], [0, MH]], 'm');
  tint(im, [[0, 146], [60, 150], [26, 160], [20, 180], [8, 196], [0, 196]], { m: 'M' });
  fillPoly(im, [[0, 206], [60, 208], [128, 212], [196, 208], [256, 206], [256, MH], [0, MH]], 'G');
  fillPoly(im, [[0, 216], [80, 218], [176, 218], [256, 216], [256, MH], [0, MH]], 'g');
  rocks(im, [
    ['L', 0, 156], ['M', 8, 176], ['S', 24, 190], ['M', 36, 198], ['S', 238, 152], ['M', 244, 168], ['L', 240, 190], ['M', 222, 198],
    ['T', 10, 204], ['S', 74, 200], ['S', 212, 202],
  ]);
  put(im, MOSS_S, 2, 154);
  // the lantern on the near right bank, its warm light on the grass
  put(im, GLOW, 224, 203);
  put(im, LANTERN, 226, 190);
  for (const [x, y] of [[6, 166], [2, 198], [40, 210], [212, 212], [250, 200]] as const) put(im, TUFT, x, y);
  for (const [x, y] of [[14, 186], [30, 214], [222, 216]] as const) put(im, TUFT_S, x, y);
  put(im, FLOWERS, 12, 194);
  put(im, FLOWERS, 246, 208);
  rocks(im, [['L', -6, 208], ['M', 12, 214], ['L', 244, 212]]);
  // the crown: deep clumps, then the mid layer, then the sunlit front; the left side hangs low
  // but leaves the trunk clear, the right side lifts away over the cave
  fillPoly(im, CANOPY_B, '2');
  leafRow(im, 26, 'L100/6 M116/2 L130/7 S146/3 M154/0 L168/5 M184/2 S198/6 L206/1 M222/6', 2);
  leafRow(im, 40, 'M70/6 L76/0 S90/6 M214/2 L224/8 M236/14 L240/24', 2);
  leafRow(im, 60, 'L44/0 M40/16 L28/30 M20/48', 2);
  leafRow(im, 14, 'L-6/2/0 L7/-1/0 L21/3/0 L36/0/0 L52/4/0 L67/1/1 L83/5/1 L98/2/1 L112/6/1 L127/1/1 L143/5/1 L158/2/1 L174/6/1 L189/2/1 L205/5/2 L219/1/2 L236/4/2 L250/0/2');
  leafRow(im, 26, 'M74/4 L86/-1 M102/3 L116/0 M132/4 L144/1 M160/3 L172/0 M188/4 L200/1 M216/5 L228/2 M242/8', 1);
  leafRow(im, 36, 'L-4/0/0 M10/6/0 L22/0/0 M38/4/0 L50/0/1 M62/4/1 L230/6/2 M244/2/2 L246/14/2');
  leafRow(im, 50, 'L-6/0/0 L9/5/0 M24/-2/0 L32/2/1 M44/6/1 L236/6/2 M248/14/2 L244/24/2');
  leafRow(im, 66, 'L-4/0/0 M12/6/0 L20/-1/1 M32/4/1');
  leafRow(im, 82, 'M-2/2/0 L6/0/0 L16/6/1 M26/2/1');
  leafRow(im, 98, 'L-6/0/0 M6/4/0 L14/2/1 M24/4/1');
  leafRow(im, 114, 'M-2/2/0 L2/8/0 M14/4/1');
  leafRow(im, -2, 'L-6/0/-1 M9/-1/-1 L17/1/-1 M33/-2/-1 L42/2/-1 S57/4/-1 L63/-1/-1 M79/2/0 L88/-3/0 M104/1/0 L112/-2/0 S128/3/0 L134/0/0 M150/2/0 L158/-3/0 M174/1/0 L183/-1/0 S199/3/1 L205/0/1 M221/-2/1 L229/2/1 M245/-1/1 L250/3/1');
  leafRow(im, 8, 'S2/1/-1 M22/3/-1 S44/0/-1 M62/2/-1 S86/4/0 M100/0/0 S120/2/0 M140/4/0 S166/1/0 M186/3/0 S210/0/1 M230/2/1');
  leafRow(im, 20, 'H12/0/-1 H40/2/-1 H66/-1/0 H96/3/0 H124/0/0 H150/2/0 H178/-1/0 H206/3/1 H232/1/1');
  leafRow(im, 30, 'H76/6/0 H104/2/0 S122/8/0 H180/2/0 S198/6/1 H218/8/1');
  leafRow(im, 24, 'L-8/0/-1 M5/8/-1 L18/4/-1 M30/10/-1');
  leafRow(im, 40, 'M-4/6/-1 L4/0/-1 L16/8/-1 H30/14/0 H52/10/0 H236/16/1 M246/22/1');
  leafRow(im, 56, 'L-8/0/-1 H6/8/0 L14/2/0 S30/10/0 H40/14/0 H240/18/1 L248/8/1');
  leafRow(im, 72, 'M-2/4/-1 L2/-2/0 S16/10/0 H24/12/0');
  leafRow(im, 88, 'L-6/0/0 H6/6/0 S20/10/0');
  leafRow(im, 104, 'H-2/0/0 M4/6/0 H14/12/0');
  leafRow(im, 120, 'L-6/0/0 H2/6/0 S12/8/0');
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
export function mapleShimmer(version: 'a' | 'b', frame: 0 | 1): Img {
  const im = blank(MW, MH);
  const glints = version === 'a' ? GLINTS_A : GLINTS_B;
  runs(im, glints.filter((_, i) => i % 2 === frame));
  const fall = version === 'a' ? FALL_A : FALL_B;
  put(im, waterfall(frame + 1), fall[0], fall[1]);
  return im;
}
const GLINTS_A: readonly (readonly [number, number, number, string])[] = [
  [34, 172, 3, 'Y'], [52, 182, 2, 'Y'], [92, 190, 3, 'Y'], [140, 198, 2, 'Y'], [180, 188, 3, 'Y'], [214, 180, 2, 'Y'],
  [28, 178, 2, 'Y'], [60, 168, 3, 'Y'], [110, 196, 2, 'Y'], [162, 194, 3, 'Y'], [200, 172, 2, 'Y'], [226, 174, 3, 'Y'],
];
const GLINTS_B: readonly (readonly [number, number, number, string])[] = [
  [40, 190, 3, 'Y'], [70, 196, 2, 'Y'], [110, 200, 3, 'Y'], [160, 202, 2, 'Y'], [206, 198, 3, 'Y'], [236, 178, 2, 'Y'],
  [34, 182, 2, 'Y'], [92, 186, 3, 'Y'], [136, 200, 2, 'Y'], [186, 192, 3, 'Y'], [218, 182, 2, 'Y'], [242, 194, 3, 'Y'],
];
const FALL_A: Pt = [117, 135];
const FALL_B: Pt = [91, 133];

export const MAPLE_BACKDROPS = { a: backdropA, b: backdropB } as const;
