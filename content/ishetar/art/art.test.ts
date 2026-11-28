import { describe, expect, it } from 'vitest';
import type { Img, Palette } from '../../../src/art/pixel';
import catalog from './catalog.json';
import { PortraitKey, TitleKey } from './keys';
import { PORTRAIT_IMGS, TIBBETS_PAL } from './portraits';
import { HEROES } from './refs';
import { GROUND, S } from './refs/common';
import { MAPLE_BACKDROPS, MAPLE_PAL, MH, MW, mapleLeaves, mapleShimmer } from './maple';
import { LOGO_PAL, logoImg } from './title';

/** Every pixel is a palette letter or transparent. */
const usesOnly = (im: Img, pal: Palette) => [...new Set(im.px)].filter((c) => c !== '.' && pal[c] === undefined);
/** SNES-style colour: 15-bit, every channel a multiple of 8. */
const is15bit = (c: number) => [16, 8, 0].every((sh) => ((c >> sh) & 255) % 8 === 0);
const lowestRow = (im: Img) => {
  for (let y = im.h - 1; y >= 0; y--) for (let x = 0; x < im.w; x++) if (im.get(x, y) !== '.') return y;
  return -1;
};

describe('ishetar hero references', () => {
  it('has the five heroes, each with a unique texture key', () => {
    expect(HEROES.map((h) => h.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker']);
    const keys = HEROES.flatMap((h) => [h.key, ...h.variants.map((v) => `${h.key}-${v.id}`)]);
    expect(new Set(keys).size).toBe(keys.length);
  });

  for (const h of HEROES) {
    describe(h.name, () => {
      const drawings = [h.draw(), ...h.variants.map((v) => v.draw())];

      it('is 64x64, drawn only in its palette, deterministically', () => {
        for (const im of drawings) {
          expect([im.w, im.h]).toEqual([S, S]);
          expect(usesOnly(im, h.palette)).toEqual([]);
        }
        expect(h.draw().px).toEqual(drawings[0].px);
      });

      it('keeps a 16-colour, 15-bit sprite palette', () => {
        const colours = new Set(Object.values(h.palette));
        expect(colours.size).toBeLessThanOrEqual(16);
        for (const c of colours) expect(is15bit(c), `${h.id} #${c.toString(16)}`).toBe(true);
      });

      it('stands on the shared floor', () => {
        for (const im of drawings) expect(Math.abs(lowestRow(im) - GROUND)).toBeLessThanOrEqual(1);
      });

      it('names its joints and has translation notes for the review', () => {
        for (const j of ['neck', 'shoulderL', 'elbowL', 'wristL', 'hipL', 'kneeL', 'ankleL']) expect(h.joints[j], `${h.id}.${j}`).toBeDefined();
        expect(h.notes.kept.length).toBeGreaterThan(0);
        expect(h.notes.simplified.length).toBeGreaterThan(0);
        expect(h.source).toMatch(/^Character Portraits\/.+\.png$/);
      });
    });
  }
});

describe('ishetar title art and portraits', () => {
  it('draws the logo inside the screen width, in its palette', () => {
    const logo = logoImg();
    expect(logo.w).toBeLessThanOrEqual(256);
    expect(logo.h).toBeLessThanOrEqual(64);
    expect(usesOnly(logo, LOGO_PAL)).toEqual([]);
    for (const c of Object.values(LOGO_PAL)) expect(is15bit(c)).toBe(true);
  });

  it('draws both maple compositions and their motion layers full screen, in one 15-bit palette', () => {
    const colours = new Set(Object.values(MAPLE_PAL));
    expect(colours.size).toBeLessThanOrEqual(50);
    for (const c of colours) expect(is15bit(c), `#${c.toString(16)}`).toBe(true);
    for (const v of ['a', 'b'] as const) {
      const im = MAPLE_BACKDROPS[v]();
      expect([im.w, im.h]).toEqual([MW, MH]);
      expect([MW, MH]).toEqual([256, 224]);
      expect(usesOnly(im, MAPLE_PAL)).toEqual([]);
      // one complete frame: no transparent pixel anywhere
      expect(im.px.includes('.')).toBe(false);
      expect(MAPLE_BACKDROPS[v]().px).toEqual(im.px);
      for (const f of [0, 1] as const) expect(usesOnly(mapleShimmer(v, f), MAPLE_PAL)).toEqual([]);
    }
    expect(MAPLE_BACKDROPS.a().px).not.toEqual(MAPLE_BACKDROPS.b().px);
    expect(usesOnly(mapleLeaves(), MAPLE_PAL)).toEqual([]);
  });

  it('draws Miss Tibbets at 32x32 and 16x16 in one 16-colour palette', () => {
    const lg = PORTRAIT_IMGS.tibbetsLarge();
    const mini = PORTRAIT_IMGS.tibbetsMini();
    expect([lg.w, lg.h, mini.w, mini.h]).toEqual([32, 32, 16, 16]);
    expect(usesOnly(lg, TIBBETS_PAL)).toEqual([]);
    expect(usesOnly(mini, TIBBETS_PAL)).toEqual([]);
    expect(new Set(Object.values(TIBBETS_PAL)).size).toBeLessThanOrEqual(16);
  });

  it('registers the ids the menus builder looks up, under the agreed texture keys', () => {
    expect(TitleKey).toMatchObject({ logo: 'title-logo', backdrop: 'title-backdrop' });
    expect(catalog.illustrations).toMatchObject({ 'title-logo': 'title-logo', 'title-backdrop': 'title-backdrop' });
    expect(catalog.characters['miss-tibbets']).toEqual({ face: PortraitKey.missTibbets, portrait: PortraitKey.missTibbetsLarge });
    expect([PortraitKey.missTibbets, PortraitKey.missTibbetsLarge]).toEqual(['face-miss-tibbets', 'face-miss-tibbets-lg']);
  });

  it('names only textures this pack draws (the tileset comes with Chapter 1)', () => {
    const drawn = new Set<string>([...Object.values(TitleKey), ...Object.values(PortraitKey)]);
    const named = [
      ...Object.values(catalog.characters).flatMap((c) => Object.values(c)),
      ...Object.values(catalog.illustrations),
    ];
    for (const k of named) expect(drawn.has(k), k).toBe(true);
  });
});
