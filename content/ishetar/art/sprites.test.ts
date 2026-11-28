import { describe, expect, it } from 'vitest';
import { MAP_FRAMES, MAP_SPRITE_H, MAP_SPRITE_W } from '../../../src/art/keys';
import { mirrorH } from '../../../src/art/pixel';
import catalog from './catalog.json';
import { HeroKey } from './keys';
import monstersJson from '../monsters.json';
import { APPROVED_MAP_IDS, MONSTER_MAP_IDS, mapSpriteFrames, mapSpritePalette } from './sprites';

type Entry = { map?: string; battle?: string; placeholder?: boolean | string[] };
const chars = catalog.characters as Record<string, Entry>;

describe('ishetar approved map sprites (D-105, D-107, D-109, D-110)', () => {
  it('covers Lyra, Rooker, Azrael and winged Azrael, and not the drafts (Thump, Vicas)', () => {
    expect([...APPROVED_MAP_IDS].sort()).toEqual(['azrael', 'azrael-winged', 'lyra', 'rooker']);
  });

  for (const id of APPROVED_MAP_IDS) {
    describe(id, () => {
      const frames = mapSpriteFrames(id);
      const pal = mapSpritePalette(id);

      it('has the 8 engine frames at 24x24, every pixel covered by the palette, 16 colours or fewer', () => {
        expect(frames).toHaveLength(MAP_FRAMES.length);
        const used = new Set<string>();
        for (const f of frames) {
          expect([f.w, f.h]).toEqual([MAP_SPRITE_W, MAP_SPRITE_H]);
          for (const c of f.px) if (c !== '.') used.add(c);
        }
        for (const c of used) expect(pal[c], `${id} '${c}'`).toBeDefined();
        expect(Object.keys(pal).length).toBeLessThanOrEqual(16);
      });

      it('keeps the engine frame order: left is the mirror of right, up and down differ, the walk pairs differ', () => {
        const at = (n: (typeof MAP_FRAMES)[number]) => frames[MAP_FRAMES.indexOf(n)];
        expect(at('left0').px).toEqual(mirrorH(at('right0')).px);
        expect(at('left1').px).toEqual(mirrorH(at('right1')).px);
        expect(at('down0').px).not.toEqual(at('up0').px);
        expect(at('down0').px).not.toEqual(at('down1').px);
        expect(at('right0').px).not.toEqual(at('right1').px);
      });

      it('is catalogued under map-<id> with only the map art final', () => {
        expect(chars[id].map).toBe(HeroKey.map(id));
        expect(chars[id].placeholder).toEqual(['battle', 'face', 'portrait']); // the map art is final
      });
    });
  }

  it('winged Azrael is its own character art; it shares his battle, face and portrait for now', () => {
    expect(chars['azrael-winged']).toMatchObject({ map: 'map-azrael-winged', battle: chars.azrael.battle });
    expect(chars['azrael-winged'].map).not.toBe(chars.azrael.map);
  });

  it('faces down at rest, a face in the down frame and none in the up frame (sanity: the two differ in the head rows)', () => {
    const f = mapSpriteFrames('lyra');
    const head = (i: number) => f[i].px.slice(0, 10 * 24).join('');
    expect(head(MAP_FRAMES.indexOf('down0'))).not.toEqual(head(MAP_FRAMES.indexOf('up0')));
  });
});

describe('ishetar monster map sprites (drafts, 2026-11-28)', () => {
  const artIds = new Set((monstersJson as { art: string }[]).map((m) => m.art));

  it('gives every drafted sprite an art id a monster uses, and lists only its battle and face parts as stand-ins', () => {
    for (const id of MONSTER_MAP_IDS) {
      expect(artIds.has(id), id).toBe(true);
      const c = chars[id];
      expect(c.map, id).toBe(`map-${id}`);
      expect(Array.isArray(c.placeholder) && !c.placeholder.includes('map'), id).toBe(true);
    }
  });

  it('resolves every monster art id in the catalog', () => {
    for (const id of artIds) expect(chars[id], id).toBeDefined();
  });

  it('keeps Morty off the hellhound sheet', () => {
    expect((monstersJson as { id: string; art: string }[]).find((m) => m.id === 'morty')?.art).toBe('morty');
    expect(chars.morty.map).toBe('map-morty');
  });

  for (const id of MONSTER_MAP_IDS) {
    it(`${id}: 8 frames at 24x24, every pixel covered by the palette`, () => {
      const frames = mapSpriteFrames(id);
      const pal = mapSpritePalette(id);
      expect(frames).toHaveLength(MAP_FRAMES.length);
      for (const f of frames) {
        expect([f.w, f.h]).toEqual([MAP_SPRITE_W, MAP_SPRITE_H]);
        for (const c of f.px) if (c !== '.') expect(pal[c], `${id} '${c}'`).toBeDefined();
      }
    });
  }
});
