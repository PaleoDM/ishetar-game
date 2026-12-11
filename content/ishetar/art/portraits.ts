import Phaser from 'phaser';
import { Canvas, Img, addSheet, blit, img, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import { compose, rigLayer } from '../../../src/art/rig';
import { HeroKey, PortraitKey } from './keys';
import lyraPortrait from './sprites/lyra-portrait.json';
import azraelPortrait from './sprites/azrael-portrait.json';
import rookerPortrait from './sprites/rooker-portrait.json';
import thumpPortrait from './sprites/thump-portrait.json';
import vicasPortrait from './sprites/vicas-portrait.json';
import rowenaPortrait from './sprites/rowena-portrait.json';
import merisPortrait from './sprites/meris-portrait.json';
import vessanPortrait from './sprites/vessan-portrait.json';
import sombraPortrait from './sprites/sombra-portrait.json';
import hrothgarPortrait from './sprites/hrothgar-portrait.json';
import quetziPortrait from './sprites/quetzi-portrait.json';
import vespaPortrait from './sprites/vespa-portrait.json';
import tibbetsPortrait from './sprites/miss-tibbets-portrait.json';
import karethPortrait from './sprites/kareth-portrait.json';
import spriggPortrait from './sprites/sprigg-portrait.json';
import pintoPortrait from './sprites/pinto-portrait.json';
import greensongPortrait from './sprites/greensong-portrait.json';
import azirssaPortrait from './sprites/azirssa-portrait.json';
import morganaPortrait from './sprites/morgana-portrait.json';
import mortyPortrait from './sprites/morty-portrait.json';
import cyrenaPortrait from './sprites/cyrena-portrait.json';
import th0lPortrait from './sprites/th0l-portrait.json';
import sylvariePortrait from './sprites/sylvarie-portrait.json';
import solaraPortrait from './sprites/solara-portrait.json';
import gorbaPortrait from './sprites/gorba-portrait.json';
import ambrosiaPortrait from './sprites/ambrosia-portrait.json';

/**
 * PORTRAITS. MISS TIBBETS hosts save select (D-081) with a bust, not a sprite (D-085), sized for the
 * left column of that screen: 64x96 native (the column fits a 64-wide image at 1x inside its window),
 * on the window's blue (no ground of its own).
 *
 * THE PORTRAIT CONVENTION (round 3, the PM's direction, agreed by the user for the whole cast): the
 * SNES dialogue bust of Shining Force II and FF6. A three-quarter view with the head turned (hers to
 * the viewer's right, toward the save cards), one warm key light from the upper left, bold simple
 * shadow shapes (the cheekbone, eye socket, smile lines and jaw are shadow shapes, not lines), a
 * five-tone skin ramp, a compressed face, a catchlight in the eyes, a short neck under the collar.
 *
 * From her reference (Monster Portraits/Miss Tibbets.png): black hair drawn back into a topknot with
 * a blue tie, loose strands, very long ears swept back, pale blue eyes under straight dark brows, a
 * long nose, a knowing grin, a violet wrap robe with pale lapels, and a red leaf pin.
 *
 * Every part is an authored grid placed at its origin, and each is outlined on its own layer. Round 3
 * has two heads on the same body: one closer to the reference, one stylized toward Shining Force II.
 */
export const TIBBETS_PAL: Palette = {
  K: 0x281820, // ink
  d: 0x582818,
  s: 0x884830,
  S: 0xb87040,
  T: 0xe0a060,
  U: 0xf8d090, // skin, five tones, deepest to lit
  h: 0x101020,
  H: 0x303050,
  i: 0x686888, // black hair and its sheen
  b: 0x4878d0, // the hair tie
  e: 0x90c8f8, // pale blue eyes, the tie's highlight
  W: 0xf8f8f0, // eye whites, catchlights, teeth
  p: 0x281840,
  P: 0x483070,
  q: 0xa890d0, // violet robe, the pale lapels
  r: 0xe05030, // the red leaf pin
};
const OUT = { '*': 'K' } as const;
export const BUST_W = 64;
export const BUST_H = 96;

// ============================================================================ the parts

/** The loose strands behind her near ear, falling onto the collar; one behind the far side of the neck. */
const STRANDS = img(`
  .HHh........................
  .HHh........................
  .HHh........................
  .iHHh.......................
  ..HHh.......................
  ..HHh.......................
  ..HHh.......................
  .HHh........................
  .HHh......................h.
  HHh.......................h.
  iHh.......................h.
  HHh......................h..
  .HHh.....................h..
  .HHh.....................h..
  ..HHh....................h..
  ..iHh.....................h.
  ..HHh.....................h.
  .HHh.......................h
  .HHh........................
  .HHh........................
  HHh.........................
  HHh.........................
`);
/** Her far ear, foreshortened by the turn and in shade. */
const EAR_FAR = img(`
  .............TS
  ............TSS
  ...........TSS.
  ..........TSsS.
  .........TSsS..
  ........TSsSS..
  .......TSsSS...
  ......TSsSSS...
  .....TSsSSS....
  ....TSsSSSS....
  ...TSsSSSS.....
  ..TSsSSSSS.....
  .TSsSSSSS......
  .TSsSSSS.......
  TSsSSSS........
  TSsSSS.........
  TSsSS..........
  TSsS...........
  TSsS...........
  TSS............
`);
/** The short neck, in the jaw's shade, mostly hidden by the collar. */
const NECK = img(`
  SSSSSSsss
  SSSSSSsss
  TTSSSSsss
  TTSSSSsss
  TTSSSSsss
  TTSSSSsss
  TTSSSSsss
  SSSSSSsss
`);
/** The violet wrap robe: the lit near shoulder, the pale lapels (the near one over the far), the shaded chest, the red leaf pin. */
const ROBE = img(`
  ........................PPPPPPPPPPppppppp.....................
  .....................PPPPqqqqPsssssssqqqqppp..................
  .................PPPPPPPPqqqqPsssssssqqqqpppppp...............
  .............PPPPPPPPPPPPPqqqqPsssssqqqqPPPppppppp............
  ..........PPPPPPPPPPPPPPPPqqqqPsssssqqqqPPPPPppppppp..........
  .......qqqqqqqqqqqPPPPPPPPPqqqqPsssqqqqPPPPPPPPppppppp........
  .....qqqqqqqqqqqPPPPPPPPPPPqqqqPsssqqqqPPPPPPPPPPppppppp......
  ...qqqqqqqqqqqPPPPPPPPPPPPPPqqqqPsqqqqPPPPPPPPPPPPPppppppp....
  ..qqqqqqqqqqqPPPPPPPPPPPPPPPqqqqPPqqqqPPPPPPPPPrrPPPppppppp...
  .qqqqqqqqqqqPPPPPPPPPPPPPPPPPqqqqqqqqPPPPPPPPPrKrrPPPppppppp..
  qqqqqqqqqqqPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPrrrKrrPPPppppppp.
  qqqqqqqqqqqPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPrKrrPPPPPppppppp
  qqqqqqqqqqqPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPPrrPPPPPPppppppp
  PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPrPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPPPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPPPqqqqPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
  PPPPPPPPPPPpPPPPPPPPPpPPPPPPPPPPPPPPPPPPPPPPPpPPPPPPPppppppppp
`);
/** The head, closer to the reference: the hair drawn back, side-lit in five skin tones; the forehead lines, crow's feet and smile lines are a few shadow clusters. */
const HEAD_REAL = img(`
  .........HHHHHHHHH................
  ......HiiiiHHHHHHHHHHH............
  ....HHiiiiHHHHHHHHHHHHHHH.........
  ..HHHHHHHHHiiiiiHHHHHHHHHHH.......
  .HHHHHHHHiiiiiHHHHHHHHHHHHHHH.....
  .HHHHHHHHHHHHHHHiiiiiHHHHHHHHH....
  hhHHHHHHHHHHHHiiiiiHHHHHHHHHHHH...
  hhHHHHHHHHHHHHHHHHHHHiiiiHHHHHHH..
  hhHHHHHHHHHHHHHHHHHiiiiHHhhhhhhhh.
  hhHHHHHHHHHHHHHHHHHhhhTTTTTTTTTTT.
  hhHHHHHHHHHHHHHHhUUUUUUUUUTTTTTSS.
  hhHHHHHHHHHHShUUUUUUUUUUUUUTTTTSSS
  hhHHHHHHHHSTUUUUUUUUUUUUUUUTTTTSSS
  hhHHHHHHHSTUUUUTTTTUUTTTTUTTTTTSSS
  hhHHHHHHSTUUUUUUUUUUUUUUUTTTTTTSSS
  hhHHHHHSTUUUUTTTTUUUTTTUTTTTTTTSSS
  hhHHHHHSTUUUUUUUUUUUUUUTTTTTTTSSSS
  hhHHHHSTUUUHHHHHHHUUUTTTHHHHHHSSSS
  hhHHHHSTTHHTTTTTThhTTTTThTTTTTHSSS
  hhHHHSTTTTTTTTTTTTTTTTTTTTTTTSSSSS
  hhHHHSTTTSSSSSSSSSTTUTTTsssssssSS.
  hhHHHSTssTKKKKKKKKTTUSSTKKKKKSSSS.
  hhHHSTTTsTKWeWKeWSTTUSSTWeKesSSSSS
  hhHHSTTssTTSeeeeSTTTUSSTssssTSSSSS
  .HHHSTTTTTTSSSSSSTTTUSSTTTTTSSSSSS
  .HHHSTTUUUUUUUUTTTTTUSSTTTTTSSSSss
  ..HHSTTUUUUUUUUUTTTTUSSTTTTSSSSss.
  ..HHSTTUUUUUUUUUTTTTUSSTTSSSSSSss.
  ...HSTTTUUUUUUUTTTTTTUUUUSSSSSss..
  .....TTTTUUUUUUTTTTTTTUUUssSSSss..
  .....TTTTTUUUUUUTTTTssSSSSSSSSss..
  ......TSSUUUUUTTTSSTTTTTTTSssss...
  ......TSSSUUUUTSsSTTTTTTTTSSsss...
  .......TSSSSdTsSTTTTTTTTTTSSdss...
  .......TTTTTSddTTTTTTTTTTTddss....
  ........TTTTTTTdddTTTTTdddSSss....
  ........TTTSTTTTTTdddddTTSSss.....
  .........TTTSTTTTTTTTTTTSSSss.....
  ..........TTTTTTTTSSSSSTSSss......
  ...........TTTTTTTUUUUTSSSss......
  ............TTTTTTUUUTTSSSS.......
  .............TTTTTTTTTSSSS........
  ...............TTSSSSSSSS.........
  .................TSSSSS...........
`);
/** The head, stylized toward Shining Force II: the same light and shapes, a clean forehead, the grin open on a glimpse of teeth. */
const HEAD_SF2 = img(`
  .........HHHHHHHHH................
  ......HiiiiHHHHHHHHHHH............
  ....HHiiiiHHHHHHHHHHHHHHH.........
  ..HHHHHHHHHiiiiiHHHHHHHHHHH.......
  .HHHHHHHHiiiiiHHHHHHHHHHHHHHH.....
  .HHHHHHHHHHHHHHHiiiiiHHHHHHHHH....
  hhHHHHHHHHHHHHiiiiiHHHHHHHHHHHH...
  hhHHHHHHHHHHHHHHHHHHHiiiiHHHHHHH..
  hhHHHHHHHHHHHHHHHHHiiiiHHhhhhhhhh.
  hhHHHHHHHHHHHHHHHHHhhhTTTTTTTTTTT.
  hhHHHHHHHHHHHHHHhUUUUUUUUUTTTTTSS.
  hhHHHHHHHHHHShUUUUUUUUUUUUUTTTTSSS
  hhHHHHHHHHSTUUUUUUUUUUUUUUUTTTTSSS
  hhHHHHHHHSTUUUUUUUUUUUUUUUTTTTTSSS
  hhHHHHHHSTUUUUUUUUUUUUUUUTTTTTTSSS
  hhHHHHHSTUUUUUUUUUUUUUUUTTTTTTTSSS
  hhHHHHHSTUUUUUUUUUUUUUUTTTTTTTSSSS
  hhHHHHSTUUUHHHHHHHUUUTTTHHHHHHSSSS
  hhHHHHSTTHHTTTTTThhTTTTThTTTTTHSSS
  hhHHHSTTTTTTTTTTTTTTTTTTTTTTTSSSSS
  hhHHHSTTTSSSSSSSSSTTUTTTsssssssSS.
  hhHHHSTssTKKKKKKKKTTUSSTKKKKKSSSS.
  hhHHSTTTsTKWeWKeWSTTUSSTWeWesSSSSS
  hhHHSTTssTTSeeeeSTTTUSSTssssTSSSSS
  .HHHSTTTTTTSSSSSSTTTUSSTTTTTSSSSSS
  .HHHSTTUUUUUUUUTTTTTUSSTTTTTSSSSss
  ..HHSTTUUUUUUUUUTTTTUSSTTTTSSSSss.
  ..HHSTTUUUUUUUUUTTTTUSSTTSSSSSSss.
  ...HSTTTUUUUUUUTTTTTTUUUUSSSSSss..
  .....TTTTUUUUUUTTTTTTTUUUssSSSss..
  .....TTTTTUUUUUUTTTTssSSSSSSSSss..
  ......TSSUUUUUTTTSSTTTTTTTSssss...
  ......TSSSUUUUTSsSTTTTTTTTSSsss...
  .......TSSSSdTsSTTTTTTTTTTSSdss...
  .......TTTTTSddTTTTTTTTTTTddss....
  ........TTTTTTTdddWWWWWdddSSss....
  ........TTTSTTTTTTdddddTTSSss.....
  .........TTTSTTTTTTTTTTTSSSss.....
  ..........TTTTTTTTSSSSSTSSss......
  ...........TTTTTTTUUUUTSSSss......
  ............TTTTTTUUUTTSSSS.......
  .............TTTTTTTTTSSSS........
  ...............TTSSSSSSSS.........
  .................TSSSSS...........
`);
/** Her near ear, swept back with the turn, lit on its leading edge, the fold in shade. */
const EAR_NEAR = img(`
  US................
  UTS...............
  .UTS..............
  .UTSS.............
  ..UTSS............
  ..UTSTS...........
  ...UTSTS..........
  ...UTSsTS.........
  ....UTSsTS........
  .....UTSsTS.......
  .....UTSsTTS......
  ......UTTSsTS.....
  .......UTTSsTS....
  .......UTTSsTTS...
  ........UTTSsTTS..
  .........UTTSsTTS.
  .........UTTSsTTS.
  ..........UTTSsTS.
  ..........UTTSsTS.
  ...........UTTTSS.
  ...........UTTTSS.
  ...........UTTTSS.
  ............UTTTSs
  ............UTTTSs
  ............UTTTSs
  .............UTTS.
  .............UTTS.
  ..............US..
`);
/** The topknot, off centre at the back of the head, and its blue tie. */
const TOPKNOT = img(`
  ....HHHHHH....
  ..HHiiiHHHHH..
  .HHiiHHHhhhhH.
  HHiiHHHHHHhhhh
  HiiHHHHHHHHhhh
  HHHHHHHHHHhhhh
  HHHHHHHHhhhhhh
  .HHHHhhhhhhhh.
  ..hhhhhhhhhh..
  ...beeebbbbb..
  ....bbbbbbbb..
`);

// ============================================================================ the bust

/** The parts back to front, each at its origin in the 64x96 frame. */
function bust(head: Img): Img {
  const at = (src: Img, x: number, y: number) => rigLayer(BUST_W, BUST_H, OUT, (l) => blit(l, src, x, y));
  return compose(BUST_W, BUST_H, [
    at(STRANDS, 16, 42),
    at(EAR_FAR, 45, 12),
    at(NECK, 29, 53),
    at(ROBE, 1, 56),
    at(head, 13, 12),
    at(EAR_NEAR, 3, 15),
    at(TOPKNOT, 12, 5),
  ]);
}

export const TIBBETS_BUSTS = { real: () => bust(HEAD_REAL), sf2: () => bust(HEAD_SF2) } as const;
/** Round 3: bust-miss-tibbets shows the stylized head until the user picks; the other is a candidate. */
export const TIBBETS_VARIANTS = [{ key: 'bust-miss-tibbets-real', label: 'closer to the reference', draw: TIBBETS_BUSTS.real }] as const;

/**
 * THE APPROVED 48x64 PORTRAITS (Q-21, D-128; all thirteen redone from the user's paintings, D-205 and D-242, 2026-12-01, one full-colour still frame each): the six heroes, Miss Tibbets (D), Rowena, and the hand-drawn Meris, Vessan and Sombra (D-191, Q-33) and stand-ins Hrothgar and Quetzi (PM-approved per the user, 2026-11-29), drawn by tools/art-portrait and exported by
 * tools/art-portrait/export.py into sprites/<id>-portrait.json. Each has a neutral frame, and may have a talking (mouth only) and
 * an eyes-closed frame; the five heroes (D-205, the user's paintings) have the neutral frame alone. The catalog's `portrait` key
 * holds the neutral frame; the dialogue box swaps to `<key>-talk` while a line types and to `<key>-blink` now and then, only for a
 * portrait that has those textures (src/ui/dialogue.ts finds them by those suffixes and shows the still frame when they are missing).
 */
interface PortraitData {
  id: string;
  width: number;
  height: number;
  /** The keyed format's colours (key -> "#rrggbb"); a full-colour portrait has none. */
  palette?: Record<string, string>;
  /** "rgb": each frame row is `width` pixels of 6 hex digits (rrggbb), every colour kept (the five heroes, shrunk from the user's paintings, D-205). Absent: keyed rows over `palette`. */
  format?: string;
  /** `talking` and `closed` are optional (D-205): the five heroes ship one still frame, and a portrait without them is simply never animated. */
  frames: { neutral: string[]; talking?: string[]; closed?: string[] };
}
const PORTRAITS: readonly PortraitData[] = [lyraPortrait, azraelPortrait, rookerPortrait, thumpPortrait, vicasPortrait, tibbetsPortrait, rowenaPortrait, merisPortrait, vessanPortrait, sombraPortrait, hrothgarPortrait, quetziPortrait, vespaPortrait, karethPortrait, spriggPortrait, pintoPortrait, greensongPortrait, azirssaPortrait, morganaPortrait, mortyPortrait, cyrenaPortrait, th0lPortrait, sylvariePortrait, solaraPortrait, gorbaPortrait, ambrosiaPortrait]; // Chapter 3's ten from the user's paintings (D-399, D-423)

/** The art ids whose portrait is the approved one. */
export const APPROVED_PORTRAIT_IDS: readonly string[] = PORTRAITS.map((p) => p.id);

/** The texture key a character's approved portrait is drawn under (the catalog's `portrait`). */
export const approvedPortraitKey = (id: string): string => (id === 'miss-tibbets' ? PortraitKey.missTibbets : HeroKey.portrait(id));

/** The ids whose portrait ships with a talking and a blink frame (the rest are stills). */
export const ANIMATED_PORTRAIT_IDS: readonly string[] = PORTRAITS.filter((p) => p.frames.talking && p.frames.closed).map((p) => p.id);

export const TALK_SUFFIX = '-talk';
export const BLINK_SUFFIX = '-blink';

export function generatePortraits(scene: Phaser.Scene): void {
  // The retired bust (D-085), kept for the review gallery only.
  sheetFromFrames(scene, PortraitKey.missTibbetsBust, [TIBBETS_BUSTS.sf2()], TIBBETS_PAL, BUST_W, BUST_H);
  for (const v of TIBBETS_VARIANTS) sheetFromFrames(scene, v.key, [v.draw()], TIBBETS_PAL, BUST_W, BUST_H);
  for (const p of PORTRAITS) {
    const key = approvedPortraitKey(p.id);
    if (p.format === 'rgb') {
      for (const [suffix, rows] of [['', p.frames.neutral], [TALK_SUFFIX, p.frames.talking], [BLINK_SUFFIX, p.frames.closed]] as const) {
        if (!rows) continue;
        const c = new Canvas(p.width, p.height);
        rows.forEach((row, y) => { for (let x = 0; x < p.width; x++) c.pixel(x, y, parseInt(row.slice(x * 6, x * 6 + 6), 16)); });
        addSheet(scene, key + suffix, c, p.width, p.height);
      }
      continue;
    }
    const pal: Palette = Object.fromEntries(Object.entries(p.palette ?? {}).map(([k, v]) => [k, parseInt(v.slice(1), 16)]));
    const frame = (rows: string[]) => new Img(p.width, p.height, [...rows.join('')]);
    sheetFromFrames(scene, key, [frame(p.frames.neutral)], pal, p.width, p.height);
    if (p.frames.talking) sheetFromFrames(scene, key + TALK_SUFFIX, [frame(p.frames.talking)], pal, p.width, p.height);
    if (p.frames.closed) sheetFromFrames(scene, key + BLINK_SUFFIX, [frame(p.frames.closed)], pal, p.width, p.height);
  }
}
