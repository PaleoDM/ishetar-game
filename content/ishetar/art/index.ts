import Phaser from 'phaser';
import { generatePlaceholderHeroes } from './placeholders';
import { generatePortraits } from './portraits';
import { generateRefs } from './refs';
import { generateTitleArt } from './title';

/**
 * THE ISHETAR ART PACK: draws this campaign's art from code (D-007, D-058, D-059). The engine calls
 * it after its own textures (src/art/index.ts `generateEngineTextures`); the texture keys the game
 * uses are the ones in catalog.json. Same layout as the slice pack (content/slice/art/):
 *   refs/        the five hero front references (64x64 model sheets, awaiting approval), one file
 *                per hero with its 16-colour palette, joints, parts and translation notes
 *   title.ts     the title logo, the title backdrop and its motion layers (D-080, D-081, D-085)
 *   maple.ts     the maple-tree title backdrop: authored stamps placed by hand, two compositions
 *   placeholders.ts  PLACEHOLDER hero art (D-092): Wren's pixels from the slice, recoloured per hero
 *   portraits.ts dialogue portraits and turn-strip faces (Miss Tibbets so far)
 *   art.test.ts  palettes (16 colours, 15-bit), sizes, the shared floor, the catalog's keys
 *   review.ts    the dev-only review page behind /gallery.html (not part of the game)
 * Battle sheets, map sprites, tiles and backdrops are derived once the references are approved.
 */
export function generateArtPack(scene: Phaser.Scene): void {
  generateRefs(scene);
  generateTitleArt(scene);
  generatePlaceholderHeroes(scene);
  generatePortraits(scene);
}
