import Phaser from 'phaser';
import { BATTLE_SPRITE_SIZE } from '../../../src/art/keys';
import { sheetFromFrames } from '../../../src/art/pixel';
import { generateBackdrops } from './backdrops';
import { fiendBattleFrames, heroBattleFrames } from './battleRig';
import { generateIcons } from './icons';
import { BattleSpriteKey } from './keys';
import { EMBER_PAL, FIEND_PAL, HERO_BATTLE_PAL, generateMapSprites } from './mapSprites';
import { generateOverlays } from './overlays';
import { generateObjects, generatePortraits } from './portraits';
import { generateRefs } from './refs';
import { generateTiles } from './tiles';

/**
 * THE SLICE ART PACK: draws this campaign's characters, objects, tiles, backdrops, portraits, icons and
 * overlays from code (D-007, D-058, D-059). The engine calls it after its own textures
 * (src/art/index.ts `generateEngineTextures`); the texture keys are the ones in catalog.json.
 *   mapSprites.ts  16x24 walkers (+ the fiend / ember palettes)
 *   refs.ts        approved front-facing 64x64 references (model sheets)
 *   battleRig.ts   64x64 cutaway sheets derived from the references at one 3/4 angle
 *   portraits.ts   faces + shrine and sign
 *   tiles.ts / backdrops.ts / icons.ts / overlays.ts
 */
export function generateArtPack(scene: Phaser.Scene): void {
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
  generateIcons(scene);
  generateOverlays(scene);
  generateRefs(scene);
}
