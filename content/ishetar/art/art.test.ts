import { describe, expect, it } from 'vitest';
import { BATTLE_SPRITE_SIZE, MAP_SPRITE_H, MAP_SPRITE_W, PORTRAIT_H, PORTRAIT_W, TILE_SIZE } from '../../../src/art/keys';
import type { Img, Palette } from '../../../src/art/pixel';
import catalog from './catalog.json';
import npcsJson from '../npcs.json';
import { BackdropKey, HeroKey, IconKey, IllustrationKey, MonsterKey, OverlayKey, ObjectKey, PortraitKey, TILESET_KEY, TILE_INDEX, TitleKey } from './keys';
import { NPC_IDS, NPC_WALKERS, npcFrames, npcPalette } from './npcs';
import { tileImg } from './tiles';
import { MONSTER_IDS, MONSTER_PALETTES, monsterFrames } from './monsters';
import { APPROVED_PORTRAIT_IDS, ANIMATED_PORTRAIT_IDS, approvedPortraitKey, BUST_H, BUST_W, TIBBETS_BUSTS, TIBBETS_PAL } from './portraits';
import { APPROVED_MAP_IDS, FACE_FROM_MAP, HERO_BATTLE_IDS, MONSTER_BATTLE_IDS, MONSTER_MAP_IDS, NPC_MAP_IDS } from './sprites';
import { heroPlaceholderKeys, placeholderFrames, placeholderPalettes } from './placeholders';
import { HEROES } from './refs';
import { GROUND, S } from './refs/common';
import { MAPLE_PAL, MH, MW, mapleBackdrop, mapleLeaves, mapleShimmer } from './maple';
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

  it('draws the maple backdrop and its motion layers full screen, in one 15-bit palette', () => {
    const colours = new Set(Object.values(MAPLE_PAL));
    expect(colours.size).toBeLessThanOrEqual(50);
    for (const c of colours) expect(is15bit(c), `#${c.toString(16)}`).toBe(true);
    const im = mapleBackdrop();
    expect([im.w, im.h, MW, MH]).toEqual([256, 224, 256, 224]);
    expect(usesOnly(im, MAPLE_PAL)).toEqual([]);
    // one complete frame: no transparent pixel anywhere
    expect(im.px.includes('.')).toBe(false);
    expect(mapleBackdrop().px).toEqual(im.px);
    for (const f of [0, 1] as const) expect(usesOnly(mapleShimmer(f), MAPLE_PAL)).toEqual([]);
    expect(mapleShimmer(0).px).not.toEqual(mapleShimmer(1).px);
    expect(usesOnly(mapleLeaves(), MAPLE_PAL)).toEqual([]);
  });

  it('draws Miss Tibbets as a 64x96 bust in one 16-colour, 15-bit palette', () => {
    expect([BUST_W, BUST_H]).toEqual([64, 96]);
    for (const draw of Object.values(TIBBETS_BUSTS)) {
      const im = draw();
      expect([im.w, im.h]).toEqual([BUST_W, BUST_H]);
      expect(usesOnly(im, TIBBETS_PAL)).toEqual([]);
      expect(draw().px).toEqual(im.px);
    }
    const colours = new Set(Object.values(TIBBETS_PAL));
    expect(colours.size).toBeLessThanOrEqual(16);
    for (const c of colours) expect(is15bit(c), `#${c.toString(16)}`).toBe(true);
  });

  it('registers the ids the menus builder looks up, under the agreed texture keys', () => {
    expect(TitleKey).toMatchObject({ logo: 'title-logo', backdrop: 'title-backdrop' });
    expect(catalog.illustrations).toMatchObject({ 'title-logo': 'title-logo', 'title-backdrop': 'title-backdrop' });
    expect(catalog.characters['miss-tibbets']).toEqual({ portrait: PortraitKey.missTibbets }); // her approved 48x64 portrait (Q-21); the retired bust stays in the gallery
    expect(PortraitKey.missTibbetsBust).toBe('bust-miss-tibbets');
  });

  it('names only textures this pack draws (the tileset comes with Chapter 1)', () => {
    const drawn = new Set<string>([
      ...Object.values(TitleKey),
      ...Object.values(PortraitKey),
      ...HEROES.flatMap((h) => Object.values(heroPlaceholderKeys(h.id))),
      ...APPROVED_MAP_IDS.map((id) => HeroKey.map(id)),
      TILESET_KEY,
      ...Object.values(IllustrationKey),
      ...Object.values(IconKey),
      ...Object.keys(catalog.overlays).map((id) => OverlayKey.of(id)),
      ...Object.values(BackdropKey),
      ...Object.values(ObjectKey),
      ...NPC_IDS.map((id) => HeroKey.portrait(id)),
      ...APPROVED_PORTRAIT_IDS.map((id) => approvedPortraitKey(id)), // generatePortraits draws every approved portrait, monsters' too (Chapter 3's witches, D-423)
      ...NPC_WALKERS.map((id) => MonsterKey.map(id)),
      ...NPC_MAP_IDS.map((id) => MonsterKey.map(id)), // the approved townsfolk, and the Villager Male (Q-33), which has no stand-in
      ...MONSTER_IDS.flatMap((id) => [MonsterKey.map(id), MonsterKey.battle(id), MonsterKey.face(id)]),
      // monsters drawn only from their own art, with no stand-in under them (the training dummies, D-240)
      ...MONSTER_MAP_IDS.map((id) => MonsterKey.map(id)),
      ...MONSTER_BATTLE_IDS.map((id) => MonsterKey.battle(id)),
      ...FACE_FROM_MAP.map((id) => MonsterKey.face(id)),
    ]);
    const named = [
      ...Object.values(catalog.characters as Record<string, Record<string, unknown>>).flatMap((c) =>
        ['map', 'battle', 'face', 'portrait'].map((f) => c[f]).filter((k): k is string => typeof k === 'string'),
      ),
      ...Object.values(catalog.illustrations),
    ];
    for (const k of named) expect(drawn.has(k), k).toBe(true);
  });
});

describe('approved portraits (Q-21, D-205)', () => {
  type Portrait = { id: string; width: number; height: number; format?: string; palette?: Record<string, string>; frames: Record<string, string[]> };
  const all = import.meta.glob<Portrait>('./sprites/*-portrait.json', { eager: true, import: 'default' });
  const files = Object.keys(all).map((k) => k.replace('./sprites/', ''));
  const load = (f: string) => all[`./sprites/${f}`];
  const STILLS = ['lyra', 'azrael', 'rooker', 'thump', 'vicas', 'miss-tibbets', 'rowena', 'sombra', 'meris', 'vessan', 'hrothgar', 'quetzi', 'vespa', 'kareth', 'sprigg', 'pinto', 'greensong', 'azirssa', 'morgana', 'morty', 'cyrena', 'th0l', 'sylvarie', 'solara', 'gorba', 'ambrosia'];

  it('every portrait is exactly 48x64 with a neutral frame, keyed over its palette or full-colour; talking and closed are optional but come as a pair', () => {
    expect(files.map((f) => load(f).id).sort()).toEqual([...APPROVED_PORTRAIT_IDS].sort());
    for (const f of files) {
      const d = load(f);
      expect([d.width, d.height], d.id).toEqual([48, 64]);
      expect(d.frames.neutral, d.id).toBeDefined();
      expect(Object.keys(d.frames).every((k) => ['neutral', 'talking', 'closed'].includes(k)), d.id).toBe(true);
      expect('talking' in d.frames, d.id).toBe('closed' in d.frames);
      for (const rows of Object.values(d.frames)) {
        expect(rows.length, d.id).toBe(64);
        if (d.format === 'rgb') {
          expect(rows.every((r) => /^[0-9a-f]+$/.test(r) && r.length === 48 * 6), d.id).toBe(true);
        } else {
          expect([...new Set(rows.map((r) => r.length))], d.id).toEqual([48]);
          expect([...new Set(rows.join(''))].filter((c) => d.palette?.[c] === undefined), d.id).toEqual([]);
        }
      }
    }
  });

  it('the five heroes and the twenty-one NPCs ship one full-colour still frame (D-205, D-242, D-245, D-423), so no portrait animates', () => {
    for (const id of STILLS) {
      const d = load(`${id}-portrait.json`);
      expect(Object.keys(d.frames), id).toEqual(['neutral']);
      expect(d.format, id).toBe('rgb');
    }
    expect(ANIMATED_PORTRAIT_IDS.some((id) => STILLS.includes(id))).toBe(false);
    expect([...ANIMATED_PORTRAIT_IDS].sort()).toEqual(APPROVED_PORTRAIT_IDS.filter((id) => !STILLS.includes(id)).sort());
  });
});

describe('ishetar placeholder hero art (D-092)', () => {
  const frames = placeholderFrames();
  it('has every map and battle frame, a face and a portrait', () => {
    expect(frames.map).toHaveLength(8);
    expect(frames.battle).toHaveLength(8);
    for (const f of frames.map) expect([f.w, f.h]).toEqual([MAP_SPRITE_W, MAP_SPRITE_H]);
    for (const f of frames.battle) expect([f.w, f.h]).toEqual([BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE]);
    expect([frames.face.w, frames.face.h]).toEqual([16, 16]);
    expect([frames.portrait.w, frames.portrait.h]).toEqual([PORTRAIT_W, PORTRAIT_H]);
  });

  for (const h of HEROES) {
    it(`${h.name} is catalogued as a placeholder with a palette for every pixel`, () => {
      const c = catalog.characters[h.id as keyof typeof catalog.characters] as Record<string, unknown>;
      expect(c, h.id).toBeDefined();
      expect(c.placeholder === true || (Array.isArray(c.placeholder) && !c.placeholder.includes('map'))).toBe(true); // a hero with approved map art lists its other parts
      expect(c).toMatchObject(heroPlaceholderKeys(h.id));
      const pal = placeholderPalettes(h.id);
      for (const im of [...frames.map, frames.face, frames.portrait]) expect(usesOnly(im, pal.map)).toEqual([]);
      for (const im of frames.battle) expect(usesOnly(im, pal.battle)).toEqual([]);
      expect(new Set(Object.values(pal.battle)).size).toBeLessThanOrEqual(16);
      for (const col of Object.values(pal.map)) expect(is15bit(col), `${h.id} #${col.toString(16)}`).toBe(true);
    });
  }

  it('tells the five apart: no two heroes share a battle palette', () => {
    const sigs = HEROES.map((h) => JSON.stringify(placeholderPalettes(h.id).battle));
    expect(new Set(sigs).size).toBe(5);
  });
});

describe('ishetar placeholder tiles, objects and monsters (Q-14, Q-15)', () => {
  it('maps every tile id in the catalog to its own strip index', () => {
    const idx = Object.values(catalog.tiles);
    expect(new Set(idx).size).toBe(idx.length);
    expect(catalog.tiles).toEqual(TILE_INDEX);
    expect(catalog.tilesetKey).toBe(TILESET_KEY);
  });

  it('catalogues every monster as a placeholder with its three textures and a palette that covers the pixels', () => {
    const f = monsterFrames();
    for (const id of MONSTER_IDS) {
      const c = catalog.characters[id as keyof typeof catalog.characters] as Record<string, unknown>;
      expect(c, id).toBeDefined();
      expect(c).toMatchObject({ map: MonsterKey.map(id), battle: MonsterKey.battle(id), face: MonsterKey.face(id) });
      // a monster with a drafted map or attack-scene sprite (sprites.ts) lists its other parts as stand-ins
      const wired = MONSTER_MAP_IDS.includes(id) || MONSTER_BATTLE_IDS.includes(id) || HERO_BATTLE_IDS.includes(id); // Sprigg's battle sprite is a hero's
      const standIns = (['map', 'battle', 'face', 'portrait'] as const).filter((p) => p in c && !(p === 'map' && MONSTER_MAP_IDS.includes(id)) && !(p === 'battle' && (MONSTER_BATTLE_IDS.includes(id) || HERO_BATTLE_IDS.includes(id))) && !(p === 'portrait' && APPROVED_PORTRAIT_IDS.includes(id)));
      expect(c.placeholder, id).toEqual(wired ? standIns : true);
      for (const im of [...f.map, ...f.battle, f.face]) expect(usesOnly(im, MONSTER_PALETTES[id])).toEqual([]);
      for (const col of Object.values(MONSTER_PALETTES[id])) expect(is15bit(col), `${id} #${col.toString(16)}`).toBe(true);
    }
    expect(f.map).toHaveLength(8);
    expect(f.battle).toHaveLength(8);
  });

  it('draws every tile at the Shining Force II size, 24x24 (D-097)', () => {
    for (const name of Object.keys(TILE_INDEX)) {
      const t = tileImg(name as keyof typeof TILE_INDEX);
      expect([t.w, t.h], name).toEqual([TILE_SIZE, TILE_SIZE]);
    }
  });

  it('gives every NPC in npcs.json a placeholder walker and portrait that fit their palette', () => {
    const f = npcFrames();
    expect([f.portrait.w, f.portrait.h]).toEqual([PORTRAIT_W, PORTRAIT_H]);
    for (const n of npcsJson as { id: string; art: string }[]) {
      const c = catalog.characters[n.art as keyof typeof catalog.characters] as Record<string, unknown>;
      expect(c, `${n.id} art ${n.art}`).toBeDefined();
      expect(c.map, n.id).toBeDefined();
      if (!APPROVED_MAP_IDS.includes(n.art) && !NPC_MAP_IDS.includes(n.art) && !MONSTER_MAP_IDS.includes(n.art)) expect(NPC_IDS, n.id).toContain(n.art); // a hero standing in town wears the hero's own approved art; Chapter 2's villagers and Sprigg wear approved map sprites with no stand-in
    }
    for (const id of NPC_IDS) {
      const pal = npcPalette(id);
      for (const im of [...f.map, f.portrait]) expect(usesOnly(im, pal), id).toEqual([]);
      for (const col of Object.values(pal)) expect(is15bit(col), `${id} #${col.toString(16)}`).toBe(true);
    }
    for (const id of NPC_WALKERS) expect(catalog.characters[id as keyof typeof catalog.characters], id).toMatchObject({ map: MonsterKey.map(id), portrait: HeroKey.portrait(id) });
  });
});
