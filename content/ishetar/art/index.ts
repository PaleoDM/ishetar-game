import Phaser from 'phaser';
import { generateAbilityFx } from './abilityFx';
import { generateBackdrops } from './backdrops';
import { generateObjects } from './objects';
import { generatePlaceholderMonsters } from './monsters';
import { generateIcons } from './icons';
import { generateIllustrations } from './illustrations';
import { generateOverlays } from './overlays';
import { generatePlaceholderNpcs } from './npcs';
import { generatePlaceholderHeroes } from './placeholders';
import { generateCaveMouth, generateHeroBattleSprites, generateKarethPike, generateMapSprites, generatePelorStatue, generateMonsterBattleSprites, generateMonsterMapSprites, generateNpcMapSprites, generateRedValeBackdrops } from './sprites';
import { generatePortraits } from './portraits';
import { generateRefs } from './refs';
import { generateTiles } from './tiles';
import { generateTitleArt } from './title';

/**
 * THE ISHETAR ART PACK: draws this campaign's art from code (D-007, D-058, D-059). The engine calls
 * it after its own textures (src/art/index.ts `generateEngineTextures`); the texture keys the game
 * uses are the ones in catalog.json. Same layout as the slice pack (content/slice/art/):
 *   refs/        the five hero front references (64x64 model sheets, awaiting approval), one file
 *                per hero with its 16-colour palette, joints, parts and translation notes
 *   title.ts     the title logo, the title backdrop and its motion layers (D-080, D-081, D-085)
 *   maple.ts     the maple-tree title backdrop: authored stamps placed by hand, two compositions
 *   tiles.ts     the REAL 24x24 tileset: the artist's tiles/*.json registered as the tile kit (variants, water frames, neighbour edges)
 *   backdrops.ts / objects.ts  PLACEHOLDER backdrops, shrine, sign, offering marker (D-092 method)
 *   monsters.ts  PLACEHOLDER monster art: the slice's Gloomling recoloured, one palette per monster
 *   icons.ts / overlays.ts / illustrations.ts  PLACEHOLDER condition icons, zone overlays and the two Chapter 1 cutscene pictures (Q-17)
 *   npcs.ts      PLACEHOLDER NPC art: the slice's Sage recoloured, one palette per NPC (Q-18)
 *   placeholders.ts  PLACEHOLDER hero art (D-092): Wren's pixels from the slice, recoloured per hero
 *   sprites.ts   the APPROVED hero map sprites (Lyra, Rooker, Azrael, winged Azrael), the drafted monster map sprites and the cave-mouth object, from sprites/*.json, exported by tools/art-map/export.py
 *   portraits.ts dialogue portraits and turn-strip faces (Miss Tibbets so far)
 *   art.test.ts  palettes (16 colours, 15-bit), sizes, the shared floor, the catalog's keys
 *   review.ts    the dev-only review page behind /gallery.html (not part of the game)
 * Battle sheets, map sprites, tiles and backdrops are derived once the references are approved.
 */
export function generateArtPack(scene: Phaser.Scene): void {
  generateRefs(scene);
  generateTitleArt(scene);
  generateTiles(scene);
  generateBackdrops(scene);
  generateRedValeBackdrops(scene); // Chapter 2's five attack-scene backdrops (sprites.ts)
  generateObjects(scene);
  generatePlaceholderHeroes(scene);
  generateMapSprites(scene); // the approved map sprites (sprites.ts) replace the stand-in map sheets
  generatePlaceholderMonsters(scene);
  generateHeroBattleSprites(scene); // the heroes' attack-scene sprites (sprites.ts) replace the stand-in battle sheets (after the stand-in monsters: Sprigg is both)
  generateMonsterMapSprites(scene); // the drafted monster map sprites replace the stand-in map sheets
  generateMonsterBattleSprites(scene); // the drafted monster attack-scene sprites replace the stand-in battle sheets
  generateCaveMouth(scene);
  generatePelorStatue(scene);
  generateKarethPike(scene); // Kareth on his pike, three crow frames (sprites.ts)
  generatePlaceholderNpcs(scene);
  generateNpcMapSprites(scene); // the approved townsfolk map sprites replace the stand-in NPC walkers
  generateIcons(scene);
  generateOverlays(scene);
  generateAbilityFx(scene); // Chapter 2's six ability effects (abilityFx.ts)
  generateIllustrations(scene);
  generatePortraits(scene);
}
