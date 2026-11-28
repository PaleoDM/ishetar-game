import Phaser from 'phaser';
import { MAP_SPRITE_H, MAP_SPRITE_W, PORTRAIT_H, PORTRAIT_W } from '../../../src/art/keys';
import { C } from '../../../src/art/palette';
import { Img, blank, blit, crop, img, outline, sheetFromFrames, swapPalette, type Palette } from '../../../src/art/pixel';
import { HeroKey, MonsterKey } from './keys';
import { assemble, toPortrait } from './placeholders';

/**
 * PLACEHOLDER NPC ART (D-092 method, Q-18). Every NPC in content/ishetar/npcs.json wears the slice's Sage
 * (the old robed figure, a 24x24 map walker and a 48x64 portrait), recoloured: one set of pixel data, one
 * palette per NPC. The pixel data below is COPIED from content/slice/art/{mapSprites,portraits}.ts, because a
 * campaign's pack never imports another campaign's code. Final NPC art replaces these by id in catalog.json
 * (every character here is flagged `placeholder: true`).
 *
 * Index letters are the Sage's: K ink | k r R Q robe | s S skin | b B W beard or hair | w x y staff | g G gold | e cool ink.
 */

const OLD_W = 16;
const SAGE_OUTLINE: Record<string, string> = { '*': 'K' };

/** The Sage's own palette; every NPC swaps part of it. */
const BASE: Palette = {
  K: C.inkWarm, k: C.robe0, r: C.robe1, R: C.robe2, Q: C.robe3, s: C.skin1, S: C.skin2,
  b: C.beard0, B: C.beard1, W: C.beard2, w: C.wood1, x: C.wood2, y: C.wood3, g: C.gold1, G: C.gold2, e: C.inkCool,
};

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

const SAGE_LARGE = img(`
  ..........kkkkkkkk............
  ........kkrRRRRRRrkk..........
  .......krRRQQQRRRRRrk.........
  ......krRQQQRRRRRRRRrk........
  .....krRQQRRRRRRRRRRRrk.......
  .....krRQRRRRRRRRRRRRRrk......
  ....krRQRRRrrrrrrrrRRRRrk.....
  ....krRRRrrsSSSSSSsrrRRRrk....
  ....krRRrsSSSSSSSSSSsrRRRk....
  ...krRRrsSSSSSSSSSSSSsrRRrk...
  ...krRRrsBBBWWSSSWWBBBsrRRk...
  ...krRrsSSWWWBSSSBWWWSSsrRk...
  ...krRrsSSeeSSSSSSeeSSSSrRk...
  ...krRrsSSSSSSsSSSSSSSSSrRk...
  ...krRrsSSSSSSSsSSSSSSSsrRk...
  ...krRrbBSSSSSsSsSSSSSBbrRk...
  ...krRrBWBBSSssssSSBBWBrRRk...
  ...krRrBWWWBBBBBBBBWWWWBrRk...
  ...krRrBWWWWWWWWWWWWWWWBrRk...
  ...krRrbBWWWWWWWWWWWWWBbrRk...
  ..krRRrbBWWWWWWWWWWWWBbrRRrk..
  ..krRRrrbBWWWWWWWWWWBbrrRRrk..
  ..krRRRrbBBWWWWWWWWBBbrRRRrk..
  .krRRRRrrbBBWWWWWWBBbrrRRRRrk.
  .krRRRRRrrbBBWWWWBBbrrRRRRRrk.
  krRRRRRRRrrbBWWWWBbrrRRRRRRRrk
  krRRRRRRRRrbbBWWBbbrRRRRRRRRrk
  krRRRRRRRRRrbBBBBbrRRRRRRRRRrk
  krRRRRgRRRRRrbbbbrRRRRRgRRRRrk
  krRRRRRRRRRRRrrrrRRRRRRRRRRRrk
`);


// ---------------------------------------------------------------- the NPCs (palettes)

type Ramp3 = readonly [number, number, number];
interface NpcLook {
  robe: readonly [number, number, number, number];
  skin: readonly [number, number];
  hair: Ramp3;
  trim?: readonly [number, number];
}
/** 15-bit: every channel a multiple of 8. */
const q = (c: number) => c & 0xf8f8f8;

/** Robe, skin and hair or fur per NPC: told apart at a glance in the town and in dialogue. */
export const NPC_LOOKS: Readonly<Record<string, NpcLook>> = {
  meris: { robe: [0x401c40, 0x683068, 0x9858a0, 0xc890d0], skin: [0xa86848, 0xd09068], hair: [0x201018, 0x402830, 0x684050] },
  talene: { robe: [0x284028, 0x486848, 0x70986c, 0xa0c890], skin: [0xb87850, 0xe0a070], hair: [0x483018, 0x784828, 0xa87040] },
  kivan: { robe: [0x182860, 0x2848a0, 0x5078d0, 0x88a8f0], skin: [0xa86848, 0xd09068], hair: [0x101018, 0x282838, 0x483848] },
  ellie: { robe: [0xa89890, 0xd8c8c0, 0xf0e0d8, 0xf8f0f0], skin: [0xe0a888, 0xf8d0b0], hair: [0xc8a040, 0xf0d060, 0xf8f0a0], trim: [0xe8b830, 0xf8e070] },
  gertrude: { robe: [0x502018, 0x803828, 0xb05840, 0xd88868], skin: [0xc07858, 0xe8a078], hair: [0x707078, 0xa0a0a8, 0xd8d8e0] },
  sombra: { robe: [0x202060, 0x383898, 0x5858c8, 0x9090f0], skin: [0xc89040, 0xf0c868], hair: [0x503010, 0x805820, 0xc08838] },
  hrothgar: { robe: [0x383848, 0x585870, 0x8890a8, 0xc0c8d8], skin: [0xb86848, 0xe09870], hair: [0x903018, 0xc85828, 0xf09048], trim: [0xa87820, 0xe8c040] },
  vespa: { robe: [0x907028, 0xc8a040, 0xf0d070, 0xf8f0b8], skin: [0xd09070, 0xf8c8a0], hair: [0x808090, 0xb8b8c8, 0xf0f0f8] },
  'minor-key': { robe: [0x104848, 0x208078, 0x40b0a0, 0x88e0d0], skin: [0xa8c0a0, 0xd8f0d0], hair: [0x502070, 0x8040b0, 0xc080f0] },
  'major-chord': { robe: [0x301850, 0x583088, 0x8858c0, 0xb890f0], skin: [0xa8c0a0, 0xd8f0d0], hair: [0x808098, 0xb0b0c8, 0xe8e8f8] },
  quetzi: { robe: [0x106058, 0x20a090, 0x58d0b8, 0xb0f0e0], skin: [0xc89830, 0xf0d060], hair: [0x207868, 0x40b098, 0x88e0c8], trim: [0xe8b830, 0xf8e070] },
  dalrick: { robe: [0x504030, 0x786848, 0xa09068, 0xc8b898], skin: [0xa86848, 0xd09068], hair: [0x302010, 0x503820, 0x785830] },
  bran: { robe: [0x384048, 0x586870, 0x809098, 0xb0c0c8], skin: [0xb07850, 0xe0a070], hair: [0x181818, 0x383838, 0x606060] },
  jora: { robe: [0x603018, 0x985828, 0xc88840, 0xf0b868], skin: [0x906040, 0xc08860], hair: [0x201010, 0x482018, 0x703828] },
  mickell: { robe: [0x184818, 0x307830, 0x58a850, 0x98d888], skin: [0xb87850, 0xe0a070], hair: [0x483018, 0x785028, 0xa88040] },
  rowena: { robe: [0x303878, 0x5058b8, 0x8090e8, 0xc0d0f8], skin: [0xd09878, 0xf8c8a0], hair: [0xa08020, 0xd8b038, 0xf8e080], trim: [0xe8b830, 0xf8e070] },
  // Chapter 2 (stand-ins). Sprigg is also a guest hero: his map, battle and face art come from monsters.ts, so he gets no walker here, only the portrait.
  pinto: { robe: [0x483020, 0x806040, 0xb89060, 0xe0c088], skin: [0xc08060, 0xf0b890], hair: [0x302018, 0x504030, 0x786048], trim: [0xa87820, 0xe8c040] },
  sprigg: { robe: [0x404838, 0x607058, 0x90a088, 0xc8d8c0], skin: [0x808070, 0xb8b8a8], hair: [0xa8a8a0, 0xd8d8d0, 0xf8f8f0], trim: [0x806038, 0xc09860] },
  kareth: { robe: [0x303038, 0x585868, 0x8890a0, 0xc0c8d8], skin: [0xa87858, 0xd8a880], hair: [0x585860, 0x909098, 0xc8c8d0], trim: [0xa87820, 0xe8c040] },
  sproutling: { robe: [0x405030, 0x688050, 0x98b878, 0xd0e8b0], skin: [0x909880, 0xc8d0b8], hair: [0x586038, 0x88984c, 0xc0d078] },
  // Chapter 3 (stand-ins). Sombra's guest-hero look (battle, map and face) lives in monsters.ts as 'sombra-guest'.
  saeth: { robe: [0x202028, 0x403848, 0x706880, 0xb0a8c8], skin: [0xb88868, 0xe8b890], hair: [0x181010, 0x302020, 0x504040], trim: [0xe8e8f0, 0xf8f8f8] },
  cheeks: { robe: [0x603018, 0x984828, 0xc87840, 0xf0b070], skin: [0x985830, 0xd09058], hair: [0x783818, 0xb87038, 0xf0b870], trim: [0xa83020, 0xe86050] },
  azirsa: { robe: [0x805010, 0xc08820, 0xf0c040, 0xf8f0a0], skin: [0xd09878, 0xf8d0b0], hair: [0xa05010, 0xe08828, 0xf8c868], trim: [0xf8f8f8, 0xf8f8c0] },
  ambrosia: { robe: [0x284818, 0x488030, 0x80b850, 0xc8f090], skin: [0x907040, 0xc8a068], hair: [0x385818, 0x608828, 0xa0c050], trim: [0xe8b830, 0xf8e070] },
  th0l: { robe: [0x181028, 0x302048, 0x504078, 0x8878b0], skin: [0x484860, 0x787898], hair: [0x888898, 0xc0c0d0, 0xf0f0f8], trim: [0x802020, 0xd04040] },
  cyrena: { robe: [0x105058, 0x208890, 0x50c0c8, 0xa8f0f0], skin: [0x80b8b0, 0xb8f0e0], hair: [0x207058, 0x40a888, 0x88e0c0], trim: [0xf8f8f8, 0xf8f8f8] },
  // Chapter 4 (stand-ins): the freed founders, and the cook and the painter as the guests knew them.
  sylvari: { robe: [0x203848, 0x386888, 0x68a0c0, 0xb8e0f0], skin: [0xa88868, 0xe0b890], hair: [0x586870, 0x90a8b0, 0xd0e0e8], trim: [0xe8e8f0, 0xf8f8f8] },
  solara: { robe: [0x583810, 0x985820, 0xd89038, 0xf8d880], skin: [0xa88060, 0xe0b088], hair: [0x704018, 0xb87830, 0xf0b858], trim: [0xf8f8f8, 0xf8f0c0] },
  'greensong-npc': { robe: [0x183828, 0x306850, 0x58a078, 0xa0e0b8], skin: [0xb89878, 0xe8c8a0], hair: [0x585860, 0x909098, 0xd0d0d8], trim: [0xf8f8f8, 0xf8f8f8] },
  'morgana-npc': { robe: [0x481838, 0x783068, 0xb860a0, 0xf0a8d8], skin: [0xb88868, 0xf0c0a0], hair: [0x201018, 0x482838, 0x784858], trim: [0xe8c050, 0xf8f090] },
  // Chapter 5 (stand-ins): Joy restored, then Emberspost's court, its three healers, the stables and the mine.
  joy: { robe: [0x583820, 0x906038, 0xc89058, 0xf0c888], skin: [0xa88060, 0xe0b088], hair: [0x483018, 0x785830, 0xb08850], trim: [0xe84068, 0xf8a0b0] },
  hiccup: { robe: [0x201830, 0x403868, 0x6858a0, 0xa098d8], skin: [0xb88868, 0xf0c098], hair: [0xa0a0b0, 0xd8d8e0, 0xf8f8f8], trim: [0xe8c830, 0xf8f088] },
  duchess: { robe: [0x601828, 0xa03048, 0xd86080, 0xf8a8c0], skin: [0xa87860, 0xe0b090], hair: [0x201018, 0x482838, 0x784868], trim: [0xe8c050, 0xf8f090] },
  simbon: { robe: [0x183060, 0x2850a8, 0x5088e0, 0x98c0f8], skin: [0xa86848, 0xd89870], hair: [0x302010, 0x584020, 0x887048], trim: [0xe8c050, 0xf8f090] },
  kirin: { robe: [0x205040, 0x388868, 0x60c098, 0xa8f0d0], skin: [0xa87858, 0xe0b088], hair: [0x181818, 0x383838, 0x606060], trim: [0xe8c050, 0xf8f090] },
  xona: { robe: [0x282848, 0x484880, 0x7878c0, 0xb8b8f0], skin: [0x688858, 0x98b878], hair: [0x181820, 0x383848, 0x586068], trim: [0xd8d8f0, 0xf8f8f8] },
  assam: { robe: [0x704010, 0xb87020, 0xf0a838, 0xf8d878], skin: [0xa07858, 0xd8a880], hair: [0x582818, 0x884830, 0xb88060], trim: [0xf8f8f8, 0xf8f8c8] },
  'noble-lad': { robe: [0x482060, 0x7040a0, 0xa070d8, 0xd8b0f8], skin: [0xb88868, 0xf0c098], hair: [0x403018, 0x786030, 0xb89850], trim: [0xe8c050, 0xf8f090] },
  'noble-lass': { robe: [0x802848, 0xc04878, 0xf080b0, 0xf8c0d8], skin: [0xb88868, 0xf0c098], hair: [0x302010, 0x604828, 0x987848], trim: [0xe8c050, 0xf8f090] },
  stablemaster: { robe: [0x483818, 0x786028, 0xa89048, 0xd8c880], skin: [0xa87858, 0xe0b088], hair: [0x483018, 0x785830, 0xa89060], trim: [0x886038, 0xc89860] },
  'one-eye': { robe: [0x302828, 0x585050, 0x888080, 0xc0b8b8], skin: [0x888080, 0xc0b8b8], hair: [0x302828, 0x585050, 0x888080], trim: [0xf8d030, 0xf8f090] },
  uzoma: { robe: [0x483020, 0x785038, 0xa88060, 0xd8b898], skin: [0xa87050, 0xd89878], hair: [0x783018, 0xb05828, 0xe08840], trim: [0xe8b830, 0xf8e070] },
  vero: { robe: [0x384828, 0x587040, 0x88a868, 0xc0d8a0], skin: [0xa87858, 0xe0b090], hair: [0x201810, 0x483828, 0x786048], trim: [0xf8f8f8, 0xf8f8c8] },
  // Chapter 6 (stand-ins): the mourning palace and the sky-ship.
  handmaiden: { robe: [0x181820, 0x383848, 0x585870, 0x9090a8], skin: [0xb88868, 0xf0c098], hair: [0x302010, 0x584020, 0x887048], trim: [0xf8f8f8, 0xf8f8f8] },
  alba: { robe: [0x183048, 0x305880, 0x5090c0, 0xa0d0f0], skin: [0xa87858, 0xe0b088], hair: [0x483018, 0x785830, 0xb08850], trim: [0xe8c050, 0xf8f090] },
  // Chapter 7 (stand-ins): the sky-ship's guards and the Firewatch survivors.
  dagas: { robe: [0x103848, 0x207890, 0x40b0c0, 0x90e0e8], skin: [0x4890a0, 0x88d0d8], hair: [0x103040, 0x205870, 0x3888a0], trim: [0xe8c050, 0xf8f090] },
  uthe: { robe: [0x143840, 0x288080, 0x48b8a0, 0xa0e8d0], skin: [0x50a098, 0x90d8c8], hair: [0x103830, 0x206858, 0x389880], trim: [0xe8c050, 0xf8f090] },
  deft: { robe: [0x201830, 0x403860, 0x6858a0, 0xa898e0], skin: [0xa87858, 0xe0b090], hair: [0x101018, 0x282838, 0x484860], trim: [0x8060d0, 0xc8b0f8] },
  tallos: { robe: [0x384058, 0x607090, 0x90a0c0, 0xd0d8e8], skin: [0xa07050, 0xd89870], hair: [0x302818, 0x584830, 0x887858], trim: [0xf8d030, 0xf8f090] },
  janore: { robe: [0x384058, 0x607090, 0x90a0c0, 0xd0d8e8], skin: [0xb89878, 0xe8c8a0], hair: [0x888078, 0xc0b8b0, 0xf0e8e8], trim: [0xf8d030, 0xf8f090] },
  archais: { robe: [0x302048, 0x584088, 0x8868c0, 0xc0a8f0], skin: [0xa87858, 0xe0b088], hair: [0x585058, 0x909098, 0xd0d0d8], trim: [0x60d0e0, 0xb0f0f8] },
  // Chapter 8 (stand-ins): winter in Ishetar.
  banshee: { robe: [0x303850, 0x586890, 0x88a0c8, 0xc8e0f8], skin: [0x98a8c0, 0xd0e0f0], hair: [0x6078a0, 0xa0c0e0, 0xe0f0f8], trim: [0xa0f0f8, 0xe0f8f8] },
  amaq: { robe: [0x184038, 0x308870, 0x58c0a0, 0xa8f0d0], skin: [0x60a890, 0x98d8c0], hair: [0x205048, 0x409078, 0x60c0a0], trim: [0xe8c050, 0xf8f090] },
  'swift-quick': { robe: [0x402818, 0x805830, 0xc09050, 0xf0d090], skin: [0xa87858, 0xe0b088], hair: [0x683018, 0xb06830, 0xf0b060], trim: [0x60d060, 0xb0f0a0] },
  babs: { robe: [0x303848, 0x506888, 0x80a0c0, 0xc0d8f0], skin: [0xb88868, 0xf0c098], hair: [0x585058, 0x909098, 0xd0d0d8], trim: [0xe8e8e8, 0xf8f8f8] },
  'blink-dogs': { robe: [0x202850, 0x405098, 0x6880d8, 0xa8c0f8], skin: [0x6070a8, 0xa0b0e0], hair: [0x303878, 0x5868b8, 0x90a0f0], trim: [0xf8f8b0, 0xf8f8f8] },
  bucephalus: { robe: [0x201818, 0x403030, 0x685050, 0xa08888], skin: [0xc8c0a8, 0xf0e8d0], hair: [0x302828, 0x504040, 0x706060], trim: [0xf8a030, 0xf8e080] },
  dullahan: { robe: [0x181820, 0x383848, 0x585870, 0x9090a8], skin: [0xa0a098, 0xd0d0c8], hair: [0x282830, 0x484850, 0x686870], trim: [0xf84830, 0xf8a080] },
  // Chapter 9 (stand-ins): the Turquoise Timber Trust and Manor Harsk.
  oakum: { robe: [0x483818, 0x806030, 0xc09858, 0xf0d898], skin: [0xb08850, 0xe8c080], hair: [0x583810, 0x906020, 0xd09040], trim: [0xf8e060, 0xf8f8b0] },
  'trust-guard': { robe: [0x183830, 0x306858, 0x58a088, 0x98d8c0], skin: [0xa07858, 0xd8a880], hair: [0x302818, 0x504030, 0x706048], trim: [0xf8c040, 0xf8f090] },
  midwife: { robe: [0x584030, 0x987858, 0xc8a880, 0xf0d8b8], skin: [0xb08868, 0xe8c098], hair: [0x585058, 0x909098, 0xd0d0d8], trim: [0xe8e8e8, 0xf8f8f8] },
  'ekkorai-logger': { robe: [0x384828, 0x607848, 0x98b070, 0xd0e0a0], skin: [0x906840, 0xc89868], hair: [0x402810, 0x684020, 0x986830], trim: [0xe8c050, 0xf8f090] },
  'empire-loyalist': { robe: [0x401818, 0x803030, 0xc05858, 0xf09898], skin: [0xa07858, 0xd8a880], hair: [0x282828, 0x484848, 0x686868], trim: [0xf8d030, 0xf8f090] },
  tolvane: { robe: [0x183830, 0x306858, 0x58a088, 0xa0e0c8], skin: [0xa88060, 0xe0b890], hair: [0x403020, 0x706040, 0xa09060], trim: [0xf8c040, 0xf8f090] },
  verlaine: { robe: [0x282038, 0x504868, 0x8880a8, 0xc8c0e0], skin: [0xb89878, 0xe8c8a0], hair: [0xc0b898, 0xe0d8b8, 0xf8f0d8], trim: [0xf0e8a0, 0xf8f8d8] },
  malaki: { robe: [0x381820, 0x683040, 0xa05868, 0xe098a8], skin: [0x884868, 0xc088a0], hair: [0x181018, 0x302030, 0x504050], trim: [0xf8d030, 0xf8f090] },
  drev: { robe: [0x202838, 0x405068, 0x6880a0, 0xa8c0d8], skin: [0xa88060, 0xe0b890], hair: [0x383028, 0x585048, 0x888070], trim: [0xc0c0c8, 0xf8f8f8] },
  kess: { robe: [0x303820, 0x587040, 0x88a860, 0xc0d890], skin: [0xa07050, 0xd89870], hair: [0x502010, 0x803820, 0xb86030], trim: [0xe85030, 0xf8a080] },
  udo: { robe: [0x483018, 0x886038, 0xc89860, 0xf0d098], skin: [0x987050, 0xc89870], hair: [0x302018, 0x504030, 0x706048], trim: [0xe8c050, 0xf8f090] },
  isla: { robe: [0x602028, 0xa04058, 0xd878a0, 0xf8b8d0], skin: [0xa88060, 0xe0b890], hair: [0x302010, 0x503820, 0x806040], trim: [0xf8d030, 0xf8f090] },
  lisel: { robe: [0x204860, 0x4088b0, 0x78c0e0, 0xb8e8f8], skin: [0xa88060, 0xe0b890], hair: [0x503820, 0x806040, 0xb09060], trim: [0xf8f8f8, 0xf8f8f8] },
  haven: { robe: [0x384828, 0x607848, 0x98b070, 0xd0e0a0], skin: [0xa88060, 0xe0b890], hair: [0x302010, 0x503820, 0x806040], trim: [0xe8c050, 0xf8f090] },
  rekka: { robe: [0x483858, 0x786890, 0xa898c0, 0xd8d0e8], skin: [0xa88060, 0xe0b890], hair: [0x303030, 0x585858, 0x888888], trim: [0xe8e8e8, 0xf8f8f8] },
  feldunost: { robe: [0x584830, 0x907858, 0xc8b088, 0xf0e0b8], skin: [0x987858, 0xc8a880], hair: [0x402818, 0x684830, 0x907048], trim: [0xe8c050, 0xf8f090] },
  callista: { robe: [0x301838, 0x603080, 0xa058c0, 0xe0a0f0], skin: [0x908070, 0xc0b0a0], hair: [0x201020, 0x403040, 0x605060], trim: [0xf8d030, 0xf8f090] },
  'kato-acolyte': { robe: [0x684830, 0xb08848, 0xe8c070, 0xf8f0b0], skin: [0xb08868, 0xe8c098], hair: [0x502810, 0x806030, 0xb09040], trim: [0xf8f060, 0xf8f8c0] },
  // Chapter 10 (stand-ins): the siege and the finale.
  'sallow-talk': { robe: [0x102810, 0x285020, 0x509038, 0x98d070], skin: [0x987050, 0xc89870], hair: [0x585028, 0x908840, 0xd8d080], trim: [0xf88020, 0xf8d060] },
  juggernaut: { robe: [0x181810, 0x384020, 0x687840, 0xa8c070], skin: [0x586038, 0x90a060], hair: [0x203010, 0x405820, 0x709040], trim: [0xf8d030, 0xf8f090] },
  militia: { robe: [0x303840, 0x586878, 0x88a0b8, 0xc0d8e8], skin: [0xa07858, 0xd8a880], hair: [0x302818, 0x504030, 0x706048], trim: [0xd0d0d8, 0xf8f8f8] },
  // The start town's people (Q-22, stand-ins): the original's Baker, Town Guard, Young Boy and Young Girl.
  baker: { robe: [0x504020, 0x887848, 0xc8b078, 0xf0e0b0], skin: [0xb87850, 0xe0a070], hair: [0x483018, 0x785028, 0xa88040], trim: [0xe8e8e0, 0xf8f8f0] },
  guard: { robe: [0x202848, 0x384880, 0x6080b8, 0xa0c0f0], skin: [0xa87858, 0xd8a880], hair: [0x302818, 0x504030, 0x706048], trim: [0xa8a8b0, 0xe0e0e8] },
  'young-boy': { robe: [0x304018, 0x587030, 0x88a858, 0xc0e090], skin: [0xb87850, 0xe0a070], hair: [0x503018, 0x805028, 0xb08040] },
  'young-girl': { robe: [0x602840, 0xa04870, 0xd880a8, 0xf8c0d8], skin: [0xb88060, 0xe8b088], hair: [0x302010, 0x503820, 0x806040] },
  // Vessan and the ogre are monsters on the map; in dialogue they speak through these portraits.
  vessan: { robe: [0x585028, 0x889058, 0xc0b878, 0xf0e8b0], skin: [0xb0b080, 0xe0e0b0], hair: [0x908860, 0xd8d0a8, 0xf8f0d8], trim: [0x60c040, 0xa8f070] },
  ogre: { robe: [0x504030, 0x887858, 0xc8b890, 0xe8d8b8], skin: [0x985830, 0xc88850], hair: [0x302010, 0x504030, 0x706048], trim: [0xe03020, 0xf88060] },
};
/** The NPCs that get a map walker too (the monsters keep their own). */
export const NPC_WALKERS: readonly string[] = Object.keys(NPC_LOOKS).filter((id) => id !== 'vessan' && id !== 'ogre' && id !== 'sprigg');
export const NPC_IDS: readonly string[] = Object.keys(NPC_LOOKS);

export const npcPalette = (id: string): Palette => {
  const l = NPC_LOOKS[id];
  const sw: Record<string, number> = {
    k: l.robe[0], r: l.robe[1], R: l.robe[2], Q: l.robe[3], s: l.skin[0], S: l.skin[1], b: l.hair[0], B: l.hair[1], W: l.hair[2],
  };
  if (l.trim) Object.assign(sw, { g: l.trim[0], G: l.trim[1] });
  const pal = swapPalette(BASE, sw);
  return Object.fromEntries(Object.entries(pal).map(([k, v]) => [k, q(v)]));
};

/** The Sage's frames as index data (identical for every NPC; only the palette differs). */
export const npcFrames = () => ({ map: sageFrames(), portrait: toPortrait(crop(outline(SAGE_LARGE, 'K'), 0, 0, 32, 32)) });

export function generatePlaceholderNpcs(scene: Phaser.Scene): void {
  const f = npcFrames();
  for (const id of NPC_IDS) {
    const p = npcPalette(id);
    if (NPC_WALKERS.includes(id)) sheetFromFrames(scene, MonsterKey.map(id), f.map, p, MAP_SPRITE_W, MAP_SPRITE_H);
    sheetFromFrames(scene, HeroKey.portrait(id), [f.portrait], p, PORTRAIT_W, PORTRAIT_H);
  }
}
