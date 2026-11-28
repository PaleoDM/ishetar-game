import Phaser from 'phaser';
import { generateFont } from './font';
import { generateFx } from './fx';
import { generateUi } from './uiArt';

/**
 * Generates the engine's own textures at boot: the pixel font, the UI window and cursors, and the
 * shared effects. A campaign's art pack (content/<pack>/art/index.ts `generateArtPack`) draws the rest.
 *   pixel.ts      toolkit (index grids, mirror, palette swap, outlines, sheets)
 *   rig.ts        parts-and-joints rig (capsule limbs, slabs, pinned stamps, bat and feathered wings, chains)
 *   paint.ts      illustration painting (banded skies with dithered seams, ridge noise, haze layers)
 *   palette.ts    master palette ramps
 *   font.ts       6x8 bitmap font (registered as a Phaser bitmap font)
 *   uiArt.ts      window 9-slice, cursors
 *   fx.ts         slash, bolt, burst and aura effects
 *   backdrops.ts  the cutaway ground keys the engine and every pack share
 */
export function generateEngineTextures(scene: Phaser.Scene): void {
  generateFont(scene);
  generateUi(scene);
  generateFx(scene);
}
