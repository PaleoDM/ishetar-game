import Phaser from 'phaser';
import { IconKey, UiKey } from './keys';
import { C } from './palette';
import { Canvas, Img, addSheet, blank, img, sheetFromFrames, wrapShift, type Palette } from './pixel';

/** Window frame palette (shared with the UI kit's banded fill). */
export const WIN_PAL: Palette = {
  o: C.winInk,
  w: C.winHi,
  l: C.winLt,
  m: C.winMid,
  d: C.winDeep,
  '0': C.win0,
  '1': C.win1,
  '2': C.win2,
  '3': C.win3,
  '4': C.win4,
  '5': C.win5,
};

/** Fill bands top -> bottom, used for the 9-slice texture and the UI kit's per-window fill. */
export const WIN_BANDS = [C.win0, C.win1, C.win2, C.win3, C.win4, C.win5];
/** Border thickness of the window frame in px (outline + 2 bevel rows + inner shadow). */
export const WIN_BORDER = 4;

/**
 * 24x24 window frame, 8px corners. Rounded outer corner, light bevel on the top/left,
 * darker bevel on the bottom/right, a deep inner line, then the banded blue fill.
 */
function windowImg(): Img {
  const S = 24;
  const out = blank(S, S);
  for (let y = 0; y < S; y++) {
    for (let x = 0; x < S; x++) {
      const cx = Math.min(x, S - 1 - x);
      const cy = Math.min(y, S - 1 - y);
      if (cx + cy < 2) continue; // rounded corner
      if (cx + cy === 2 && cx < 2 && cy < 2) {
        out.set(x, y, 'o');
        continue;
      }
      const ring = Math.min(cx, cy);
      const topOrLeft = ring === cy ? y < S / 2 : x < S / 2;
      let c: string;
      if (ring === 0) c = 'o';
      else if (ring === 1) c = topOrLeft ? 'w' : 'l';
      else if (ring === 2) c = topOrLeft ? 'l' : 'm';
      else if (ring === 3) c = 'd';
      else {
        // fill: lighter at the top, darker at the bottom; the middle 8 rows (the stretched slice)
        // stay a single band so stretching never distorts the pattern.
        c = y < 6 ? '0' : y < 8 ? '1' : y < 16 ? '2' : y < 18 ? '3' : '4';
      }
      out.set(x, y, c);
    }
  }
  return out;
}

const CURSOR_PAL: Palette = { o: C.winInk, w: C.steel3, l: C.steel1, g: C.gold2 };

/** White glove pointing right (FF / Chrono style), 8x8. */
const HAND = img(`
  ........
  .ooo....
  owwwoooo
  owwwwwwo
  owwwwoo.
  owlwwo..
  .ollo...
  ..oo....
`);

/** Grid selection brackets. */
function tileCursorFrame(inset: number): Img {
  const out = blank(16, 16);
  const arm = 5;
  const corner = (fx: boolean, fy: boolean) => {
    const mark = (x: number, y: number, c: string) => out.set(fx ? 15 - x : x, fy ? 15 - y : y, c);
    // outline block then the bright stroke
    for (let i = 0; i < arm + 1; i++) {
      for (let t = 0; t < 3; t++) {
        mark(inset + i, inset + t, 'o');
        mark(inset + t, inset + i, 'o');
      }
    }
    for (let i = 1; i < arm; i++) {
      mark(inset + i, inset + 1, i === 1 ? 'w' : 'g');
      mark(inset + 1, inset + i, i === 1 ? 'w' : 'g');
    }
    mark(inset + 1, inset + 1, 'w');
    mark(inset + 2, inset + 1, 'w');
    mark(inset + 1, inset + 2, 'w');
  };
  corner(false, false);
  corner(true, false);
  corner(false, true);
  corner(true, true);
  return out;
}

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

export function generateUi(scene: Phaser.Scene): void {
  // Window
  const wc = new Canvas(24, 24);
  wc.put(windowImg(), WIN_PAL, 0, 0, 'window');
  addSheet(scene, UiKey.window, wc, 24, 24, 1);

  // Cursor: rest, then nudged 1px toward the item (bob).
  sheetFromFrames(scene, UiKey.cursor, [HAND, wrapShift(HAND, 1, 0)], CURSOR_PAL, 8, 8);

  // Tile cursor: brackets at the corners, then pulled 1px inward.
  sheetFromFrames(scene, UiKey.tileCursor, [tileCursorFrame(0), tileCursorFrame(1)], CURSOR_PAL, 16, 16);

  for (const k of Object.keys(IconKey) as (keyof typeof IconKey)[]) {
    sheetFromFrames(scene, IconKey[k], [ICONS[k]], ICON_PAL, 8, 8);
  }
}
