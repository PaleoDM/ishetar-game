import Phaser from 'phaser';
import { OverlayKey } from './keys';
import { C } from '../../../src/art/palette';
import { TILE_SIZE } from '../../../src/art/keys';
import { Img, blank, resample, rng, sheetFromFrames, type Palette } from '../../../src/art/pixel';

/**
 * Zone overlays: 16x16 images drawn over a battle tile while a terrain zone lies on it. They are
 * sparse on purpose, so the tile underneath stays readable. Deterministic (seeded) like all art.
 */

export const OVERLAY_PAL: Palette = {
  o: C.leaf0,
  a: C.leaf2,
  A: C.leaf3,
  B: C.leaf4,
  t: C.bone2,
};

/** Thorn tufts (Spike Growth style): clumps of three upright spikes with pale tips, gaps between. */
export function thorns(): Img {
  const out = blank(16, 16);
  const r = rng(7);
  const bases: [number, number][] = [
    [3, 15],
    [11, 15],
    [7, 10],
    [13, 8],
    [2, 7],
    [8, 4],
  ];
  for (const [bx, by] of bases) {
    for (let k = -1; k <= 1; k++) {
      const x = bx + k * 2;
      const h = (k === 0 ? 4 : 2) + Math.floor(r() * 2);
      for (let i = 0; i < h; i++) {
        const y = by - i;
        out.set(x, y, i === h - 1 ? 't' : k === 0 ? 'B' : 'A');
        if (i < h - 1) {
          out.set(x + 1, y, 'o');
          out.set(x - 1, y, 'a');
        }
      }
      out.set(x, by, 'a');
    }
    out.set(bx - 1, by, 'o');
    out.set(bx + 1, by, 'o');
  }
  return out;
}

export function generateOverlays(scene: Phaser.Scene): void {
  sheetFromFrames(scene, OverlayKey.thorns, [resample(thorns(), TILE_SIZE, TILE_SIZE)], OVERLAY_PAL, TILE_SIZE, TILE_SIZE);
}
