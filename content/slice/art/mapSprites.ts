import Phaser from 'phaser';
import { MAP_FRAMES, MAP_SPRITE_H, MAP_SPRITE_W, type MapFrame } from '../../../src/art/keys';
import { MapSpriteKey } from './keys';
import { C } from '../../../src/art/palette';
import { Img, blank, blit, crop, img, mirrorH, outline, place, sheetFromFrames, swapPalette, type Palette } from '../../../src/art/pixel';

/**
 * Overworld / grid sprites, 16x24, frame order MAP_FRAMES (down, up, left, right x 2 steps).
 * Authored as a 14x22 interior; the coloured outline is added automatically, so every frame
 * gets the same clean silhouette. Left is the mirror of right.
 */

// ---------------------------------------------------------------- shared character palette

/** Wren: same index letters as the battle sprite. */
export const HERO_PAL: Palette = {
  K: C.inkWarm,
  k: C.inkCool,
  h: C.hair0,
  H: C.hair1,
  i: C.hair2,
  s: C.skin1,
  S: C.skin2,
  T: C.skin3,
  c: C.teal0,
  C: C.teal1,
  D: C.teal2,
  E: C.teal3,
  l: C.leather0,
  L: C.leather1,
  m: C.leather2,
  g: C.steel0,
  G: C.steel2,
  W: C.steel3,
};
/** Wren's cutaway palette: exactly 16 colours (dark hair and dark leather share one). */
export const HERO_BATTLE_PAL: Palette = {
  K: C.inkWarm,
  k: C.inkCool,
  h: 0x58201a,
  l: 0x58201a,
  H: C.hair1,
  i: C.hair2,
  s: C.skin1,
  S: C.skin2,
  T: C.skin3,
  c: C.teal0,
  C: C.teal1,
  D: C.teal2,
  L: C.leather1,
  m: C.leather2,
  g: C.steel1,
  G: C.steel2,
  W: C.steel3,
};
export const HERO_OUTLINE: Record<string, string> = { c: 'k', C: 'k', D: 'k', E: 'k', g: 'k', G: 'k', W: 'k', k: 'k', '*': 'K' };

/** Gloomling base palette. Emberling is this exact pixel data with EMBER_PAL. */
export const FIEND_PAL: Palette = {
  K: C.inkPurple,
  p: C.fiend0,
  P: C.fiend1,
  Q: C.fiend2,
  R: C.fiend3,
  w: C.fiendWing,
  y: C.eye0,
  Y: C.eye1,
  Z: C.eye2,
  b: C.bone0,
  B: C.bone1,
  N: C.bone2,
  m: C.maw,
};
export const EMBER_PAL: Palette = swapPalette(FIEND_PAL, {
  K: C.emberInk,
  p: C.ember0,
  P: C.ember1,
  Q: C.ember2,
  R: C.ember3,
  w: C.emberWing,
  y: C.gold2,
  Y: C.eye2,
  Z: 0xffffff,
  b: 0x302028,
  B: 0x584048,
  N: 0x988088,
  m: C.gold3,
});

export const SAGE_PAL: Palette = {
  K: C.inkWarm,
  k: C.robe0,
  r: C.robe1,
  R: C.robe2,
  Q: C.robe3,
  s: C.skin1,
  S: C.skin2,
  b: C.beard0,
  B: C.beard1,
  W: C.beard2,
  w: C.wood1,
  x: C.wood2,
  y: C.wood3,
  g: C.gold1,
  G: C.gold2,
  e: C.inkCool,
};
const SAGE_OUTLINE: Record<string, string> = { '*': 'K' };

// ---------------------------------------------------------------- helpers

type Dir = 'down' | 'up' | 'right';

/** Build a 16x24 frame from a 14x22 interior (upper rows) plus a legs strip. */
function frame(upper: Img, legs: Img | null, map: Record<string, string> | string, dy = 0): Img {
  const inner = blank(14, 22);
  blit(inner, upper, 0, dy);
  if (legs) blit(inner, legs, 0, 22 - legs.h);
  const out = outline(inner, map);
  return crop(out, 0, 0, OLD_W, MAP_SPRITE_H);
}

/** The walkers are authored 16 wide; the frames are Shining Force II's 24x24 (D-097), so each is centred in one. */
const OLD_W = 16;
const toFrame = (i: Img): Img => place(i, MAP_SPRITE_W, MAP_SPRITE_H, (MAP_SPRITE_W - OLD_W) / 2, MAP_SPRITE_H - i.h);

function assemble(dirs: Record<Dir, [Img, Img]>): Img[] {
  const by: Record<MapFrame, Img> = {
    down0: dirs.down[0],
    down1: dirs.down[1],
    up0: dirs.up[0],
    up1: dirs.up[1],
    right0: dirs.right[0],
    right1: dirs.right[1],
    left0: mirrorH(dirs.right[0]),
    left1: mirrorH(dirs.right[1]),
  };
  return MAP_FRAMES.map((f) => toFrame(by[f]));
}

// ---------------------------------------------------------------- Wren

const HERO_DOWN = img(`
  ..............
  ..............
  ....hhhhhh....
  ...hHHiiHHh...
  ..hHHiiHHHHh..
  .hHHiHHHHHHHh.
  .hHHHHHHHHHHh.
  .hHHhHHHHhHHh.
  .hHssHssHssHh.
  .hHSkSSSSkSHh.
  .hHSkSSSSkSHh.
  ..hsSSSSSSsh..
  ...cDsSSscC...
  ..cDECssCCCc..
  ..cDCmLLmCCc..
  .cDCClLLlCCCc.
  .cDCClLLlCCcc.
  .SCCcllGlcCcS.
`);
const HERO_DOWN_LEGS_A = img(`
  ..ccclLLlccg..
  ....Ll..Ll....
  ...lLl..lLl...
  ...lll........
`);
const HERO_UP = img(`
  ..............
  ..............
  ....hhhhhh....
  ...hHHiiHHh...
  ..hHHiiHHHHh..
  .hHHiHHHHHHHh.
  .hHHHHHhHHHHh.
  .hHhHHHhHHhHh.
  .hHhHHhHHHhHh.
  .hHhHHhHHHhHh.
  .hhHhHhHHhHhh.
  ..hhHhHhHhhh..
  ...cDhhhhCc...
  ..cDECCCCCCc..
  ..cDDCCcCCCc..
  .cDCCCCcCCCCc.
  .cDCCCcCCcCcc.
  .SCCCCcCCcCcS.
`);
const HERO_UP_LEGS_A = img(`
  ..ccccccccccc.
  ....Ll..Ll....
  ...lLl..lLl...
  ...lll........
`);
// Side view (facing right), built from parts at fixed places on the 14x22 skeleton:
// head at the top, torso + near arm under it, the cloak hanging from the back of the hood down
// past the knees BEHIND the legs (so it reads as a cloak, not a hump), and the legs.
const R_HEAD = img(`
  ...hhhhhh.....
  ..hHHiiHHh....
  .hHHiiHHHHh...
  .hHiHHHHHHHh..
  hHHHHHHHHHHHh.
  hHHHHHHHhHHHHh
  hHHHHHhssHssS.
  hHHHHhSSSSkSS.
  hhHHHhSSSSkSS.
  .hhHHhsSSSSSs.
`);
const R_TORSO = {
  // near arm swung forward / back for the 2-step walk
  fwd: img(`
    ....cCcsSSs...
    ...cDDCLLLl...
    ...cDCCLLLL...
    ...cCCDCLLL...
    ....cCCmSSL...
    ....lLlllGl...
  `),
  back: img(`
    ....cCcsSSs...
    ...cDDCLLLl...
    ...cDCCLLLL...
    ..SCDCCLLLL...
    ..SmCcLLLLl...
    ....lLlllGl...
  `),
};
const R_CLOAK = {
  stride: img(`
    ..cc..........
    .cDC..........
    .cDC..........
    cDDC..........
    cDCC..........
    cDCCc.........
    cDCCc.........
    cDCCc.........
    .cDCc.........
    ..cc..........
  `),
  pass: img(`
    ..cc..........
    .cDC..........
    .cDC..........
    .cDCC.........
    cDDCC.........
    cDCCC.........
    cDCCc.........
    .cDCc.........
    .cDCc.........
    ..ccc.........
  `),
};
const R_LEGS = {
  stride: img(`
    ....lLlLl.g...
    ...lLl..lLl...
    ..lLl....lLl..
    ..lll....llll.
  `),
  pass: img(`
    ....lLlLl.g...
    .....lLLl.....
    .....lLLl.....
    .....lllll....
  `),
};

function heroSide(step: 0 | 1): Img {
  const inner = blank(14, 22);
  blit(inner, step ? R_CLOAK.pass : R_CLOAK.stride, 0, 12);
  blit(inner, step ? R_LEGS.pass : R_LEGS.stride, 0, 18);
  blit(inner, step ? R_TORSO.back : R_TORSO.fwd, 0, 12);
  blit(inner, R_HEAD, 0, 2);
  return crop(outline(inner, HERO_OUTLINE), 0, 0, OLD_W, MAP_SPRITE_H);
}

function hero(): Img[] {
  const m = HERO_OUTLINE;
  const legsB = (a: Img) => mirrorH(a);
  return assemble({
    down: [frame(HERO_DOWN, HERO_DOWN_LEGS_A, m), frame(HERO_DOWN, legsB(HERO_DOWN_LEGS_A), m)],
    up: [frame(HERO_UP, HERO_UP_LEGS_A, m), frame(HERO_UP, legsB(HERO_UP_LEGS_A), m)],
    right: [heroSide(0), heroSide(1)],
  });
}

// ---------------------------------------------------------------- Gloomling (hovering imp)

const FIEND_DOWN_A = img(`
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  ..PQRRQQQQPP..
  .PQRQQQQQQQPp.
  wPQYYZQQZYYPpw
  wPQYKYQQYKYPpw
  wwPQYYQQYYQppw
  .wpPQmNmmNmppw
  ..wpPQmmmmPpw.
  ..BpPQQQQPPpB.
  ..NBpPPPPPpBN.
  ....ppPPpp....
  ....B.pp.B....
  ...B......B...
`);
const FIEND_DOWN_B = img(`
  ..............
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  w.PQRRQQQQPP.w
  wPQRQQQQQQQPpw
  wPQYYZQQZYYPpw
  .PQYKYQQYKYPp.
  ..PQYYQQYYQpp.
  ..pPQmNmmNmpp.
  ..BpPQmmmmPpB.
  ..NBpPQQQQPBN.
  ....ppPPpp....
  .....B.pB.....
  ....B....B....
`);
const FIEND_UP_A = img(`
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  ..PQRRQQQQPP..
  Q.PQQQQQQQPp.Q
  QQ.PQQQQQPp.QQ
  wQQ.pPPPPp.QQw
  wwQwQpPPpQwQww
  wwQwwQPPQwwQww
  .wQwwPQQPwwQw.
  ..w.pPQQPp.w..
  ....pPPPPp....
  .....pPPp.....
  ....B.pp.B....
  ...B...pp.B...
`);
const FIEND_UP_B = img(`
  ..............
  ..............
  ..............
  ..............
  ..............
  ..b........b..
  ..Bb......bB..
  ...Bb....bB...
  ...bPPPPPPb...
  ..PQRRQQQQPP..
  ..PQQQQQQQPp..
  QQ.PQQQQQPp.QQ
  wQQQpPPPPpQQQw
  wwwQQpPPpQQwww
  .wwwwQPPQwwww.
  ..w.wPQQPw.w..
  ....pPQQPp....
  .....pPPp.....
  .....B.pB.....
  ....B..pp.B...
`);
// Side view (facing right): the near wing is pinned at the shoulder blade and flaps between
// raised and swept back, with a light leading-edge bone so it never melts into the body.
const FIEND_RIGHT_A = img(`
  ..............
  ..............
  ..............
  Q.............
  QP...b........
  QwP..Bb...b...
  QwwP..Bb.bB...
  QwPwP.PPPbB...
  QwPwwPQRRQQP..
  pwPwPQRQQQQQP.
  .pwPPQQQQQYYZP
  ..pPPQQQQQYKYP
  ..pPQQQQQYYQPp
  ..pPPQQQQmNmNp
  ...pPPQQQQmmP.
  ...ppPQQQQPPB.
  .p.ppPPPPPPBN.
  pP.pp.ppPp....
  .p.....B.B....
  ......B...B...
`);
const FIEND_RIGHT_B = img(`
  ..............
  ..............
  ..............
  ..............
  ..............
  .....b........
  .....Bb...b...
  ......Bb.bB...
  QQQP..PPPbB...
  wwwPPPQRRQQP..
  pwPwPQRQQQQQP.
  .pwPPQQQQQYYZP
  ..pPPQQQQQYKYP
  ..pPQQQQQYYQPp
  ..pPPQQQQmNmNp
  ...pPPQQQQmmP.
  ...ppPQQQQPPB.
  .p.ppPPPPPPBN.
  pP.pp.ppPp....
  .p....B..B....
`);

function fiendFrames(): Img[] {
  const f = (i: Img) => crop(outline(i, 'K'), 0, -2, OLD_W, MAP_SPRITE_H);
  return assemble({
    down: [f(FIEND_DOWN_A), f(FIEND_DOWN_B)],
    up: [f(FIEND_UP_A), f(FIEND_UP_B)],
    right: [f(FIEND_RIGHT_A), f(FIEND_RIGHT_B)],
  });
}

// ---------------------------------------------------------------- Sage (old robed figure, staff)

const SAGE_DOWN = img(`
  ............G.
  ...........GgG
  ....kkkk....g.
  ...krRRrk...x.
  ..krRQQRrk..x.
  ..rRQRRRRr..x.
  .krRrrrrRrk.x.
  .krrSSSSrrk.x.
  .krbsSSsbrk.x.
  .krWBSSBWrkSx.
  ..rBWWWWBrSyx.
  ..kBWBBWBkrwx.
  .krRBWWBRrrkx.
  .krRRBWBRRrkx.
  .krRRRBRRRrkx.
  .krRRRRRRrrkx.
  krRRRgrRRRrkx.
  krRRRRrRRRrrx.
  krrRRRrRRRrrw.
  .kkrrrrrrrkkw.
  ..SS....SS..w.
  ..kk....kk....
`);
const SAGE_UP = img(`
  ............G.
  ...........GgG
  ....kkkk....g.
  ...krRRrk...x.
  ..krRQQRrk..x.
  ..rRQRRRRr..x.
  .krRRRRRRrk.x.
  .krRRRRRRrk.x.
  .krRRRRRRrk.x.
  .krRRRRRRrkSx.
  ..rRRRRRRrSyx.
  ..krRRRRrkrwx.
  .krRRRRRRrrkx.
  .krRRRRRRRrkx.
  .krRRRrRRRrkx.
  .krRRRrRRrrkx.
  krRRRRrRRRrkx.
  krRRRRrRRRrrx.
  krrRRRrRRRrrw.
  .kkrrrrrrrkkw.
  ..kk....kk..w.
  ..kk....kk....
`);
const SAGE_RIGHT = img(`
  ............G.
  ...........GgG
  ...kkkk.....g.
  ..krRRrk....x.
  .krRQQRrk...x.
  .rRQRRRRrk..x.
  krRRRrrSSk..x.
  krRRrSSsSs..x.
  krRRrSSSeS..x.
  krRRrbBSSS..x.
  .krRrBWWBWS.x.
  .krRrBWWWBS.x.
  .krRRrBWWWBSy.
  .krRRRrBWWBrw.
  .krRRRRrBBRrx.
  .krRRRRRRRrkx.
  krRRRRgRRRrkx.
  krRRRRRRRRrkx.
  krrRRRRRRrrkw.
  .kkrrrrrrkk.w.
  ...SS...SS..w.
  ...kk...kk....
`);

function sageFrames(): Img[] {
  const f = (i: Img, step: boolean) => {
    const inner = blank(14, 22);
    blit(inner, crop(i, 0, 0, 14, 20), 0, step ? 1 : 0);
    // feet: he shuffles, one foot then the other peeking under the robe
    const feet = step ? img(['..SS........', '..kk........']) : img(['........SS..', '........kk..']);
    blit(inner, feet, i === SAGE_RIGHT ? 1 : 0, 20);
    return crop(outline(inner, SAGE_OUTLINE), 0, 0, OLD_W, MAP_SPRITE_H);
  };
  return assemble({
    down: [f(SAGE_DOWN, false), f(SAGE_DOWN, true)],
    up: [f(SAGE_UP, false), f(SAGE_UP, true)],
    right: [f(SAGE_RIGHT, false), f(SAGE_RIGHT, true)],
  });
}

export function generateMapSprites(scene: Phaser.Scene): void {
  sheetFromFrames(scene, MapSpriteKey.hero, hero(), HERO_PAL, MAP_SPRITE_W, MAP_SPRITE_H);
  const fiend = fiendFrames();
  sheetFromFrames(scene, MapSpriteKey.gloomling, fiend, FIEND_PAL, MAP_SPRITE_W, MAP_SPRITE_H);
  // Palette swap: identical index data, different colours (design requirement).
  sheetFromFrames(scene, MapSpriteKey.emberling, fiend, EMBER_PAL, MAP_SPRITE_W, MAP_SPRITE_H);
  sheetFromFrames(scene, MapSpriteKey.sage, sageFrames(), SAGE_PAL, MAP_SPRITE_W, MAP_SPRITE_H);
}

/** Raw index frames (MAP_FRAMES order) for previews and tooling. */
export const mapSpriteFrames = () => ({ hero: hero(), fiend: fiendFrames(), sage: sageFrames() });
