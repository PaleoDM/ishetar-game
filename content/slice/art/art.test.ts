import { describe, expect, it } from 'vitest';
import { FxKey } from '../../../src/art/keys';
import { ICONS, ICON_PAL } from './icons';
import { BackdropKey, IconKey, ObjectKey, OverlayKey, TILE_COUNT, TILE_INDEX } from './keys';
import { OVERLAY_PAL, thorns } from './overlays';

describe('slice art pack keys', () => {
  it('names every condition icon the engine and the slice campaign use', () => {
    for (const id of ['slowed', 'burning', 'guarded', 'held', 'rooted', 'asleep', 'exposed', 'hidden', 'poisoned', 'blessed']) {
      expect(IconKey).toHaveProperty(id);
    }
  });

  it('has unique texture keys within each group', () => {
    const groups: Record<string, string[]> = {
      icons: Object.values(IconKey),
      overlays: Object.values(OverlayKey),
      fx: Object.values(FxKey),
      backdrops: Object.values(BackdropKey),
      objects: Object.values(ObjectKey),
    };
    for (const [, keys] of Object.entries(groups)) expect(new Set(keys).size).toBe(keys.length);
  });

  it('indexes tiles densely from 0', () => {
    const values = Object.values(TILE_INDEX).sort((a, b) => a - b);
    expect(values).toEqual(Array.from({ length: TILE_COUNT }, (_, i) => i));
  });
});

describe('generated UI art', () => {
  it('draws an 8x8 image for every icon key, using only palette letters', () => {
    for (const id of Object.keys(IconKey) as (keyof typeof IconKey)[]) {
      const im = ICONS[id];
      expect([im.w, im.h], id).toEqual([8, 8]);
      for (const c of im.px) if (c !== '.') expect(ICON_PAL[c], `${id} uses "${c}"`).toBeDefined();
      expect(im.px.some((c) => c !== '.'), id).toBe(true);
    }
  });

  it('draws the thorn overlay at 16x16, sparse, deterministically', () => {
    const a = thorns();
    expect([a.w, a.h]).toEqual([16, 16]);
    const filled = a.px.filter((c) => c !== '.').length;
    expect(filled).toBeGreaterThan(20);
    expect(filled).toBeLessThan(16 * 16 * 0.5);
    for (const c of a.px) if (c !== '.') expect(OVERLAY_PAL[c]).toBeDefined();
    expect(thorns().px).toEqual(a.px);
    expect(OverlayKey.thorns).toBe('overlay-thorns');
  });
});
