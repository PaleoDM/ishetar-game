import Phaser from 'phaser';
import { BATTLE_SPRITE_SIZE, BattleSpriteKey } from './keys';
import { generateFont } from './font';
import { generateUi } from './uiArt';
import { generateTiles } from './tiles';
import { EMBER_PAL, FIEND_PAL, HERO_BATTLE_PAL, generateMapSprites } from './mapSprites';
import { fiendBattleFrames, heroBattleFrames } from './battleRig';
import { generateObjects, generatePortraits } from './portraits';
import { generateBackdrops } from './backdrops';
import { generateOverlays } from './overlays';
import { generateFx } from './fx';
import { sheetFromFrames } from './pixel';
import { generateRefs } from './refs';

/**
 * Generates every texture in the art contract (keys.ts) from code at boot. No image files.
 * Each asset group lives in its own module:
 *   pixel.ts      toolkit (index grids, mirror, palette swap, outlines, sheets)
 *   palette.ts    master palette ramps
 *   font.ts       6x8 bitmap font (registered as a Phaser bitmap font)
 *   uiArt.ts      window 9-slice, cursors, condition icons
 *   tiles.ts      tileset strip
 *   mapSprites.ts 16x24 walkers (+ the fiend / ember palettes)
 *   rig.ts        parts-and-joints rig (capsule limbs, pinned stamps, wings, chains)
 *   refs.ts       approved front-facing 64x64 references (model sheets)
 *   battleRig.ts  64x64 cutaway sheets derived from the references at one 3/4 angle
 *   portraits.ts  faces + shrine and sign
 *   backdrops.ts / fx.ts / overlays.ts
 */
export function generateAllTextures(scene: Phaser.Scene): void {
  generateFont(scene);
  generateUi(scene);
  generateTiles(scene);
  generateMapSprites(scene);
  sheetFromFrames(scene, BattleSpriteKey.hero, heroBattleFrames(), HERO_BATTLE_PAL, BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE);
  const fiend = fiendBattleFrames();
  sheetFromFrames(scene, BattleSpriteKey.gloomling, fiend, FIEND_PAL, BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE);
  // Emberling: the same pixel data as the Gloomling, palette-swapped (design requirement).
  sheetFromFrames(scene, BattleSpriteKey.emberling, fiend, EMBER_PAL, BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE);
  generatePortraits(scene);
  generateObjects(scene);
  generateBackdrops(scene);
  generateFx(scene);
  generateOverlays(scene);
  generateRefs(scene);
}
