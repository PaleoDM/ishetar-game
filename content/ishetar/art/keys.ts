/**
 * THE ISHETAR ART PACK's texture keys (content/ishetar/art/index.ts). The game names art by id
 * through catalog.json; these are the keys behind those ids. Engine-level keys and frame orders
 * (map and battle frames, UI, fx, font) are in src/art/keys.ts.
 */

/** Title art (D-080, D-081). The menus builder's title scene looks these keys up directly. */
export const TitleKey = {
  logo: 'title-logo', // the ISHETAR wordmark (about 160x44)
  backdrop: 'title-backdrop', // 256x224, one frame: the user's "Defenders of Ishetar" art, fitted with black bars (D-134)
  maple: 'maple-backdrop', // 256x224, one frame: the great maple over its pond (D-085); the opening's picture (D-138)
  leaves: 'maple-leaves', // 256x224, wraps both ways: falling leaves
  shimmer: 'maple-shimmer', // 256x224, two frames: the water shimmer and the waterfall
} as const;

/** Portraits. Miss Tibbets hosts save select with a bust (D-085); her 16 and 32 px faces are retired. */
export const PortraitKey = {
  missTibbetsBust: 'bust-miss-tibbets',
  /** Her approved 48x64 portrait (D-128), neutral; `-talk` and `-blink` frames sit beside it. */
  missTibbets: 'portrait-miss-tibbets',
} as const;

/**
 * Placeholder hero art (D-092, placeholders.ts): the map sheet, the battle sheet, the 16 px face and
 * the 32 px portrait for each hero id. Final art replaces them by id in catalog.json.
 */
export const HeroKey = {
  map: (id: string) => `map-${id}`,
  battle: (id: string) => `bat-${id}`,
  face: (id: string) => `face-${id}`,
  portrait: (id: string) => `face-${id}-lg`,
} as const;

/** Tileset: one texture, a horizontal strip of 24x24 tiles in TILE_INDEX order (tiles.ts: variant 1 of each, no edges). The maps are drawn from the tile kit, not from this strip. */
export const TILESET_KEY = 'tileset';
export const TILE_INDEX = {
  grass: 0,
  grassFlowers: 1,
  path: 2,
  forest: 3,
  rubble: 4,
  holy: 5,
  water0: 6,
  water1: 7,
  tree: 8,
  rock: 9,
  bridge: 10,
  shrineFloor: 11,
  cobble: 12,
  wall: 13,
  roof: 14,
  door: 15,
  floor: 16,
  caveFloor: 17,
  caveWall: 18,
  // the town (Q-23, tools/art-tiles/town.py)
  sand: 19,
  shallows0: 20,
  shallows1: 21,
  dock: 22,
  soil: 23,
  wheat: 24,
  crops: 25,
  fence: 26,
  plaza: 27,
  plazaNW: 28,
  plazaNE: 29,
  plazaSW: 30,
  plazaSE: 31,
  rampart: 32,
  gateArch: 33,
  thatch: 34,
  slate: 35,
  shingle: 36,
  roofHoly: 37,
  timber: 38,
  plank: 39,
  marble: 40,
  doorTimber: 41,
  doorPlank: 42,
  doorHoly: 43,
  doorRampart: 44,
  // the world map (D-188, tools/art-tiles/coast.py)
  shore: 45,
  shoreRock: 46,
  ridge: 47,
  highland: 48,
  hills: 49,
  townNW: 50,
  townNE: 51,
  townSW: 52,
  townSE: 53,
  fortNW: 54,
  fortNE: 55,
  fortSW: 56,
  fortSE: 57,
  mapleNW: 58,
  mapleNE: 59,
  mapleSW: 60,
  mapleSE: 61,
  // the Chapter 1 battle maps (Q-36, tools/art-tiles/battle.py)
  wallWalk: 62,
  towerTop: 63,
  pines: 64,
  undergrowth: 65,
  logW: 66,
  logE: 67,
  dais: 68,
  stepsH: 69,
  stepsV: 70,
  ruinWall: 71,
  denFloor: 72,
  denRocks: 73,
  denWall: 74,
  denFire: 75,
  canopy: 76,
  mapleBole00: 77,
  mapleBole10: 78,
  mapleBole20: 79,
  mapleBole30: 80,
  mapleBole01: 81,
  mapleBole11: 82,
  mapleBole21: 83,
  mapleBole31: 84,
  roots: 85,
  spring: 86,
  pond: 87,
  mossRocks: 88,
  // Phase 6 (tools/art-tiles/maple.py and battle.py): the Chapter 1 battle maps drawn up to their paintings
  canopyShade: 89,
  mapleHem00: 90,
  mapleHem01: 91,
  mapleHem02: 92,
  mapleHem03: 93,
  mapleHem04: 94,
  mapleHem05: 95,
  mapleHem06: 96,
  mapleHem07: 97,
  mapleHem08: 98,
  mapleHem09: 99,
  mapleHem14: 100,
  mapleHem15: 101,
  mapleHem16: 102,
  mapleHem17: 103,
  mapleHem18: 104,
  mapleHem19: 105,
  mapleHem20: 106,
  mapleHem21: 107,
  mapleHem22: 108,
  mapleHem23: 109,
  mapleHang06: 110,
  mapleHang16: 111,
  mapleHang17: 112,
  mapleRoots09: 113,
  mapleRoots12: 114,
  mapleRoots13: 115,
  mapleRocks: 116,
  mapleLantern: 117,
  mapleStones: 118,
  mapleMeadow: 119,
  mapleFlowers: 120,
  fieldGrass: 121,
  fieldTree: 122,
  denArch06: 123,
  denArch07: 124,
  denArch08: 125,
  denArch09: 126,
  denArchW: 127,
  denArchE: 128,
  sea0: 129,
  sea1: 130,
  boulders: 131,
  // note 52 (tools/art-tiles/battle.py): Quetzi's Shrine's rocky cliff-top, drawn for its grass, flowers and ridge
  cliffGround: 132,
  cliffScrub: 133,
  cliffRock: 134,
  cliffBrush: 135,
  // note 47 (tools/art-tiles/coast.py): the den's cave mouth on the world map, one square cut into a hill
  denMouth: 136,
  // D-240 (tools/art-tiles/arena.py): the training arena's hay bale and the fence round its edge
  hayBale: 137,
  fenceRingA: 138,
  fenceRingB: 139,
  // Chapter 2's Red Vale (tools/art-tiles/redvale*.py; D-292, D-322, D-331, D-339), wired with export.py --wire-ch2
  valeGrass: 140,
  valeWeeds: 141,
  valeScrub: 142,
  valeForest: 143,
  valeRidge: 144,
  deadTree: 145,
  rustBog0: 146,
  rustBog1: 147,
  rustBogGear0: 148,
  rustBogGear1: 149,
  bogFord: 150,
  villageNW: 151,
  villageNE: 152,
  villageSW: 153,
  villageSE: 154,
  stillPool0: 155,
  stillPool1: 156,
  rustStreak: 157,
  rustStreakNE: 158,
  rustStreakSW: 159,
  fieldShield: 160,
  fieldSword: 161,
  warBannerTop: 162,
  warBanner: 163,
  valeRock: 164,
  hollowTorch0: 165,
  hollowTorch1: 166,
  farmGableNW: 167,
  farmGableNE: 168,
  farmGableSW: 169,
  farmGableSE: 170,
  farmWall: 171,
  farmRubble: 172,
  farmFence: 173,
  pikeMound: 174,
  fieldLances: 175,
} as const;
export type TileName = keyof typeof TILE_INDEX;

/** Cutaway backdrops, 256x112 (backdrops.ts, placeholder copies of the slice's). */
export const BackdropKey = { field: 'bg-field', forest: 'bg-forest', cliff: 'bg-cliff' } as const;
/** The cliff backdrop's ground strip (the field's and forest's are the engine's shared CutGroundKey). */
export const CLIFF_GROUND_KEY = 'bg-cliff-ground';

/** Static overworld objects (objects.ts: the placeholders, and the town's objects from tiles/objects/*.json). */
export const ObjectKey = {
  shrine: 'obj-shrine', sign: 'obj-sign', offering: 'obj-offering', 'cave-mouth': 'obj-cave-mouth', 'pelor-statue': 'obj-pelor-statue',
  // the town's objects (Q-23): tools/art-tiles/objects.py, exported to tiles/objects/*.json, registered in objects.ts
  anvil: 'obj-anvil', banner: 'obj-banner', barrels: 'obj-barrels', boat: 'obj-boat', chimney: 'obj-chimney', nets: 'obj-nets', 'sign-bakery': 'obj-sign-bakery', 'sign-library': 'obj-sign-library', 'sign-smithy': 'obj-sign-smithy', 'sign-tavern': 'obj-sign-tavern', 'sun-emblem': 'obj-sun-emblem', well: 'obj-well',
  // the world map's signpost (D-188): tools/art-tiles/coast.py, exported with the town's
  signpost: 'obj-signpost',
  // Quetzi's shrine on the world map (Q-36): tools/art-tiles/coast.py, exported with the town's
  'quetzi-ruins': 'obj-quetzi-ruins',
  // Chapter 2's Red Vale overworld (D-292, D-344): the three sites, Kareth on his pike (the tall version) and Pinto's wagon
  'helm-faced-pool': 'obj-helm-faced-pool', 'braided-spear': 'obj-braided-spear', 'breached-hollow': 'obj-breached-hollow', 'kareth-pike': 'obj-kareth-pike', 'pinto-wagon': 'obj-pinto-wagon', 'kareth-varn-pike': 'obj-kareth-varn-pike', 'kareth-varn-pike-release': 'obj-kareth-varn-pike-release', 'kareth-varn-crows-scatter': 'obj-kareth-varn-crows-scatter',
  // Vegepygmy Village (D-347, D-357, D-333): the huts, caps, toadstools, stalls, fungal horn, compost pit and Melora's shrine
  'hut-dome-a': 'obj-hut-dome-a', 'hut-dome-b': 'obj-hut-dome-b', 'hut-toad': 'obj-hut-toad', 'hut-truffle': 'obj-hut-truffle', 'hut-sprigg': 'obj-hut-sprigg', 'cap-tall': 'obj-cap-tall', 'cap-low': 'obj-cap-low', 'toadstool-a': 'obj-toadstool-a', 'toadstool-b': 'obj-toadstool-b', 'toadstool-c': 'obj-toadstool-c', 'compost-pit': 'obj-compost-pit', 'stall-a': 'obj-stall-a', 'stall-b': 'obj-stall-b', 'fungal-horn': 'obj-fungal-horn', 'anvil-vegepygmy': 'obj-anvil-vegepygmy', 'melora-shrine-cradle': 'obj-melora-shrine-cradle',
} as const;

/** Placeholder monster art (monsters.ts): map-<id>, bat-<id>, face-<id> per monster art id. */
export const MonsterKey = {
  map: (id: string) => `map-${id}`,
  battle: (id: string) => `bat-${id}`,
  face: (id: string) => `face-${id}`,
} as const;

/** Condition icons (icons.ts, placeholder): icon-<condition id>. */
export const IconKey = {
  slowed: 'icon-slowed', burning: 'icon-burning', guarded: 'icon-guarded', held: 'icon-held', rooted: 'icon-rooted', asleep: 'icon-asleep',
  exposed: 'icon-exposed', hidden: 'icon-hidden', poisoned: 'icon-poisoned', blessed: 'icon-blessed',
  frail: 'icon-frail', 'bear-form': 'icon-bear-form', purity: 'icon-purity', blinking: 'icon-blinking', winged: 'icon-winged',
  // Chapter 2's six (sprites/<id>-icon.json, from tools/art-icons)
  spored: 'icon-spored', mending: 'icon-mending', snared: 'icon-snared', fear: 'icon-fear', shielded: 'icon-shielded', 'uncanny-dodge': 'icon-uncanny-dodge',
} as const;

/** Zone overlays (overlays.ts, placeholder): overlay-<zone id>, one tile (24x24). */
export const OverlayKey = { of: (id: string) => `overlay-${id}` } as const;

/** Cutscene illustrations (illustrations.ts, placeholder): the sea-star monument and the harbor cart. */
export const IllustrationKey = { monument: 'ill-monument-sea-star', harbor: 'ill-harbor-meat-cart' } as const;
