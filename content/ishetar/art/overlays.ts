import Phaser from 'phaser';
import { OverlayKey } from './keys';
import { C } from '../../../src/art/palette';
import { TILE_SIZE } from '../../../src/art/keys';
import { Img, blank, resample, rng, sheetFromFrames, type Palette } from '../../../src/art/pixel';
import spiritGuardiansOverlayData from './sprites/spirit-guardians-overlay.json';
import sleetOverlayData from './sprites/sleet-overlay.json';

/**
 * PLACEHOLDER ZONE OVERLAYS (D-092 method): the slice's thorn tufts (content/slice/art/overlays.ts), recoloured per zone.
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

const ZONE_PALS: Record<string, Palette> = {
  thorns: OVERLAY_PAL,
  darkness: { o: 0x100818, a: 0x201030, A: 0x382050, B: 0x503878, t: 0x786098 },
  'hunger-of-hadar': { o: 0x080818, a: 0x183048, A: 0x286890, B: 0x58a0d0, t: 0xb0e0f8 },
  dawn: { o: 0xa87820, a: 0xd8a830, A: 0xf0d060, B: 0xf8e898, t: 0xf8f8e0 },
  'black-tentacles': { o: 0x180830, a: 0x402068, A: 0x683898, B: 0x9060c8, t: 0xc8a0f0 },
};

/**
 * SPIRIT GUARDIANS' OVERLAY (D-289, first draft approved by default, D-379): two small gold spirits circling on each square of the aura,
 * a 24x24 drawing exported by tools/art-fx. The export has two frames; the zone draws the first (one still tile, like every overlay).
 */
export const spiritGuardiansOverlay = (): { img: Img; pal: Palette } => ({
  img: new Img(TILE_SIZE, TILE_SIZE, [...spiritGuardiansOverlayData.frames['0'].join('')]),
  pal: Object.fromEntries(Object.entries(spiritGuardiansOverlayData.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)])),
});

/** SLEET'S OVERLAY (D-460, approved D-448): shards of ice from a patch of rime on each square of the cross, drawn by tools/art-fx/ch3_fx.py (first frame, one still tile). */
export const sleetOverlay = (): { img: Img; pal: Palette } => ({
  img: new Img(TILE_SIZE, TILE_SIZE, [...sleetOverlayData.frames['0'].join('')]),
  pal: Object.fromEntries(Object.entries(sleetOverlayData.palette).map(([k, v]) => [k, parseInt(v.slice(1), 16)])),
});

export function generateOverlays(scene: Phaser.Scene): void {
  const sl = sleetOverlay();
  sheetFromFrames(scene, OverlayKey.of('sleet'), [sl.img], sl.pal, TILE_SIZE, TILE_SIZE);
  const sg = spiritGuardiansOverlay();
  sheetFromFrames(scene, OverlayKey.of('spirit-guardians'), [sg.img], sg.pal, TILE_SIZE, TILE_SIZE);
  const t = resample(thorns(), TILE_SIZE, TILE_SIZE);
  for (const [id, pal] of Object.entries(ZONE_PALS)) sheetFromFrames(scene, OverlayKey.of(id), [t], pal, TILE_SIZE, TILE_SIZE);
}
