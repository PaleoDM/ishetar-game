import Phaser from 'phaser';
import { Img, blank, blit, img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { compose, rigLayer } from '../../../src/art/rig';
import { PortraitKey } from './keys';

/**
 * PORTRAITS. MISS TIBBETS hosts save select (D-081) with a bust, not a sprite (D-085), sized for the
 * left column of that screen: 64x96 native (the column fits a 64-wide image at 1x inside its window).
 * From her reference (Monster Portraits/Miss Tibbets.png): black hair drawn up into a topknot with a
 * blue tie, long loose strands, very long pointed ears angled up and out, a lined, sun-warmed face
 * with pale blue eyes under straight dark brows, a broad nose and a kind, knowing smile, a long
 * lined neck, and a violet wrap robe with pale lapels and a red leaf pin.
 *
 * Bespoke, like the heroes: every part is an authored grid. The face's left half is drawn and the
 * right half is its mirror one step darker (the light is upper left), with the asymmetric details
 * (the smile, the nose's shadow, the pin) placed by hand. Each part is outlined on its own layer.
 * Two versions for round 2: A on a transparent ground; B adds her starry night behind her.
 */
export const TIBBETS_PAL: Palette = {
  K: 0x281820, // ink
  s: 0x784028,
  S: 0xa86840,
  T: 0xd09858,
  U: 0xf0c080, // skin, deepest to lit
  h: 0x101018,
  H: 0x282838,
  i: 0x585878, // black hair and its sheen
  b: 0x4880d0, // the hair tie
  e: 0x78b8f0, // pale blue eyes
  W: 0xf0f0e8, // eye whites, stars
  p: 0x201838,
  P: 0x403060,
  Q: 0x685098,
  q: 0xa088c8, // violet robe, the pale lapels
  r: 0xe05030, // the red leaf pin
};
const OUT = { '*': 'K' } as const;
export const BUST_W = 64;
export const BUST_H = 96;

/** One step darker for the shadowed (right) half of a mirrored grid. */
const SHADE: Record<string, string> = { U: 'T', T: 'S', S: 's', i: 'H', H: 'h', Q: 'P', P: 'p', q: 'Q' };

/**
 * Mirror authored left-half rows into full rows around the centre. Columns within `keep` of the
 * centre are copied as they are (the nose and chin catch the same light on both sides); further
 * out, the copy is one step darker.
 */
function mirrorHalf(rows: string, keep = 0, shade: Readonly<Record<string, string>> = SHADE): string[] {
  return rows
    .trim()
    .split('\n')
    .map((r) => {
      const left = r.trim();
      const n = left.length;
      const right = [...left].reverse().map((c, i) => (n - 1 - i < n - keep ? (shade[c] ?? c) : c));
      return left + right.join('');
    });
}
/** Overwrite single pixels by hand: [x, y, colour] in the grid's own coordinates. */
function touch(rows: string[], list: readonly (readonly [number, number, string])[]): string[] {
  const out = rows.map((r) => [...r]);
  for (const [x, y, c] of list) out[y][x] = c;
  return out.map((r) => r.join(''));
}

// ============================================================================ the parts

/** The head, x 16-47, y 12-56: the hair drawn tight back, the lined face, the features. */
const HEAD_LEFT = `
  ........hhhhhhhh
  ......hhHHHHHHHH
  .....hHHiiHHHHHH
  ....hHiiHHHHHHHH
  ...hHiHHHHHHHHHH
  ..hHiHHHHHHHHHHH
  ..hHiHHHHHHHHHhh
  .hHiHHHHHHHhhhTT
  .hHiHHHHHhhTTUUU
  .hHiHHHHhTTUUUUU
  .hHHHHHhTUUUUUUU
  .hHHHHhTUUUUUUUU
  .hHHHhTUUUUUUUUU
  .hHHhTUUUTSSSTUU
  .hHhTUUUUUUUUUUU
  .hhTUUUTSSSSSTUU
  .hTTUUTSSSSTUUUU
  .hTUUUUUUUUUUUUU
  .TTUUhhhhhhhhUUU
  .TThhUUUUUUUUTUU
  .TTUUUUUUUUUUTUU
  .TTUUKKKKKKUUTUU
  .TTUKWeKeWKUUTUU
  .TTUUSSSSSUUUTUU
  .TSUUUUUUUUUUTUU
  .SUUUUUUUUUUUTUU
  .TTUUUUUUUUUUUTU
  .TTUUUUUUUUUUUTU
  ..TUUUUUUUUUUTUU
  ..TUUUUUUUUUUTUU
  ..TTUUUUUUUUTUUU
  ..TTUUUUUUUTSUUU
  ..TTUUUUUUTSsUUU
  ...TUUUSUUTSSSSS
  ...TUUSUUUUUUUUU
  ...TUSUsUUUUUUUU
  ....TSUUssUUUUUU
  ....TSUUUUssssss
  ....TUSUUUUTTTTT
  .....TUUUUUUSSSS
  .....TTUUUUUUUUU
  ......TTUUUUUUUU
  ........TTUUUUUU
  ..........TTUUUU
  ............TTTT
`;
/**
 * Where the shadow side starts on each row of the head (grid columns, keyframes placed by hand and
 * joined straight): the hair cap and the temple, the cheek under the eye, the jaw. Everything from
 * there to the edge drops one step.
 */
const HEAD_SHADOW: readonly (readonly [number, number])[] = [[0, 22], [16, 25], [25, 26], [34, 24], [40, 21], [44, 19]];
function shadowSide(rows: string[], keys: readonly (readonly [number, number])[]): string[] {
  return rows.map((r, y) => {
    let i = 0;
    while (i < keys.length - 2 && y >= keys[i + 1][0]) i++;
    const [y0, c0] = keys[i];
    const [y1, c1] = keys[i + 1];
    const from = Math.round(c0 + ((c1 - c0) * Math.min(1, Math.max(0, (y - y0) / (y1 - y0)))));
    return [...r].map((c, x) => (x >= from ? (SHADE[c] ?? c) : c)).join('');
  });
}
const HEAD = img(
  touch(shadowSide(mirrorHalf(HEAD_LEFT, 16), HEAD_SHADOW), [
    // the nose's shadow side, and her smile lifting a little higher on her left: a knowing smile
    [17, 28, 'S'],
    [17, 29, 'S'],
    [18, 30, 'S'],
    [19, 31, 'S'],
    [20, 32, 'S'],
    [19, 32, 's'],
    [24, 35, 's'],
    [25, 34, 'S'],
  ]).join('\n'),
);

/** Her long ear, pointing up and out (her right; the left is the mirror, in shade). */
const EAR = img(`
  .U...............
  .UT..............
  ..UT.............
  ..UTT............
  ...UTT...........
  ...UTTT..........
  ....UST..........
  ....UTSS.........
  .....UTST........
  .....UTSTT.......
  ......UTST.......
  ......UTSTT......
  .......UTST......
  .......UTSTT.....
  ........UTST.....
  ........UTSTT....
  .........UTST....
  .........UTSTT...
  ..........UTST...
  ..........UTSTT..
  ...........UTST..
  ...........UTSTT.
  ............UTST.
  ............UTSSS
  ............UTTSS
  ............UTTSS
  ............UTTSS
  .............UTSS
  .............UTTS
  .............UTTS
  ..............UTS
  ..............UTS
  ...............TT
`);
const EAR_SHADE = { U: 'T', T: 'S', S: 's' } as const;

/** The topknot and its blue tie. */
const TOPKNOT = img(`
  ....hhhhhh....
  ..hhHHiiHHhh..
  .hHHiiiHHHHHh.
  .hHiiHHHHHHHh.
  hHHiHHHHHHHHhh
  hHHHHHHHHHHHhh
  hHHHHHHHHHHhhh
  .hHHHHHHHHhhh.
  ..hhHHHHhhhh..
  ...bbbbbbbb...
  ...hbbbbbbh...
`);

/** The long loose strands falling behind her ears to the shoulders (her right; mirrored). */
const STRAND = img(`
  hH...
  hH...
  hHi..
  hHi..
  .hH..
  .hH..
  .hH..
  .hHi.
  .hHi.
  .hH..
  .hH..
  ..hH.
  ..hH.
  ..hH.
  ..hHi
  ..hHi
  ..hH.
  ..hH.
  ...hH
  ...hH
  ...hH
  ...hH
  ...hH
  ...hH
  ....h
  ....h
`);

/** The neck, long and lined, in the head's shadow under the chin. */
const NECK = img(
  mirrorHalf(`
  .TTSssss
  .TTSSsss
  .TUTTSSS
  .TUUTTTT
  .TUUUTTT
  .TUSSUUT
  .TUUUUSU
  .TUUUUUU
  .TUSSSUU
  .TUUUUUU
  .TUUUUSU
  .TUUSSUU
  .TUUUUUU
  .TUUUUUU
  .TTUUUUU
  ..TTUUUU
`, 3).join('\n'),
);

/** The robe: violet, wrapped, with pale lapels in a deep V and folds lit from the upper left. */
const ROBE_LEFT = `
  ....................QQQQqqSTTT
  .................QQQQQPPqqSTTT
  ..............QQQQQPPPPPqqSSTT
  ...........QQQQQPPPPPPPPqqSSTT
  .........QQQQPPPPPPPPPPPPqqSST
  .......QQQQPPPPPPPPPPPPPPqqSSS
  .....QQQQPPPPPPPPPPPPPPPPPqqSS
  ....QQQPPPPPPPPPPPPPPPPPPPqqSs
  ...QQPPPPPPPPpPPPPPPPPPPPPPqqs
  ..QQPPPPPPPPpPPPPPPPPPPPPPPqqs
  .QQPPPPPPPPpPPPPPPPPPPPPPPPPqq
  .QPPPPPPPPpPPPPPPPPPPPPPPPPPqq
  QQPPPPPPPpPPPPPPPPPPPPPPPPPPPq
  QPPPPPPPPpPPPPPPPPPPPPPPPPPPPq
  QPPPPPPPpPPPPPPPPPPPPPPPPPPPPq
  PPPPPPPPpPPPPPPPPPPPPPPPPPPPPP
  PPPPPPPpPPPPPPPPPPPPPPPPPPPPPP
  PPPPPPPpPPPPPPPPPPPPPPPPPPPPPP
  PPPPPPpPPPPPPPPPPPPPPPPPPPPPPP
  PPPPPPpPPPPPPPPPPPPPPPPPPPPPPP
  PPPPPpPPPPPPPPPPPPPPPPPPPPPPPP
  PPPPPpPPPPPPPPPPPPPPPPPPPPPPPP
  PPPPpPPPPPPPPPPPPPPPPPPPPPPPPP
  PPPPpPPPPPPPPPPPPPPPPPPPPPPPPP
  PPPpPPPPPPPPPPPPPPPPPPPPPPPPPP
  PPPpPPPPPPPPPPPPPPPPPPPPPPPPPP
  PPpPPPPPPPPPPPPPPPPPPPPPPPPPPP
  PPpPPPPPPPPPPPPPPPPPPPPPPPPPPP
`;
/** The red leaf pin on her left shoulder (from the reference). */
const PIN = img(`
  ..rr..
  .rrrr.
  rrKrrr
  rrrKrr
  .rrrKr
  ..rrr.
  ...r..
`);

/** The night behind her for version B: deep violet with a few stars, placed by hand. */
function starfield(dst: Img): void {
  for (let y = 0; y < BUST_H; y++) for (let x = 0; x < BUST_W; x++) dst.set(x, y, y < 30 ? 'p' : y < 60 ? 'p' : 'p');
  const stars: readonly (readonly [number, number, string])[] = [
    [6, 4, 'W'], [58, 14, 'W'], [10, 52, 'q'], [54, 44, 'W'], [3, 70, 'q'], [60, 66, 'q'], [48, 6, 'q'], [16, 22, 'q'],
    [56, 28, 'q'], [5, 36, 'W'], [44, 2, 'W'],
  ];
  for (const [x, y, c] of stars) dst.set(x, y, c);
  // two four-point sparkles
  for (const [x, y] of [[8, 14], [52, 56]] as const) {
    dst.set(x, y, 'W');
    for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]] as const) dst.set(x + dx, y + dy, 'q');
  }
}

// ============================================================================ the bust

function bust(night: boolean): Img {
  const W = BUST_W;
  const H = BUST_H;
  const at = (src: Img, x: number, y: number, flip = false) => (l: Img) => blit(l, src, x, y, { flipX: flip });
  // the robe's shadow side: her left shoulder and the fall of the cloth below it, placed by hand
  const robe = img(shadowSide(mirrorHalf(ROBE_LEFT, 30), [[0, 40], [8, 46], [16, 50], [27, 52]]).join('\n'));
  const earR = img(EAR.px.reduce((rows, c, i) => {
    if (i % EAR.w === 0) rows.push('');
    rows[rows.length - 1] += c === '.' ? '.' : (EAR_SHADE as Record<string, string>)[c] ?? c;
    return rows;
  }, [] as string[]).join('\n'));
  const fig = compose(W, H, [
    rigLayer(W, H, OUT, at(STRAND, 14, 44)),
    rigLayer(W, H, OUT, at(STRAND, 45, 44, true)),
    rigLayer(W, H, OUT, at(NECK, 24, 53)),
    rigLayer(W, H, OUT, (l) => {
      blit(l, robe, 2, 68);
      blit(l, PIN, 46, 74);
    }),
    rigLayer(W, H, OUT, at(EAR, 1, 6)),
    rigLayer(W, H, OUT, (l) => blit(l, earR, W - 1 - 1 - (EAR.w - 1), 6, { flipX: true })),
    rigLayer(W, H, OUT, at(HEAD, 16, 12)),
    rigLayer(W, H, OUT, at(TOPKNOT, 25, 1)),
  ]);
  if (!night) return fig;
  const out = blank(W, H);
  starfield(out);
  blit(out, fig, 0, 0);
  return out;
}

export const TIBBETS_BUSTS = { a: () => bust(false), b: () => bust(true) } as const;
/** The round 2 candidates the review page shows beside the bust. */
export const TIBBETS_VARIANTS = [{ key: 'bust-miss-tibbets-b', label: 'B: with her starry night', draw: TIBBETS_BUSTS.b }] as const;

export function generatePortraits(scene: Phaser.Scene): void {
  sheetFromFrames(scene, PortraitKey.missTibbetsBust, [TIBBETS_BUSTS.a()], TIBBETS_PAL, BUST_W, BUST_H);
  for (const v of TIBBETS_VARIANTS) sheetFromFrames(scene, v.key, [v.draw()], TIBBETS_PAL, BUST_W, BUST_H);
}
