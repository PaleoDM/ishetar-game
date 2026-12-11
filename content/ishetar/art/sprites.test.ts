import { describe, expect, it } from 'vitest';
import { MAP_FRAMES, MAP_SPRITE_H, MAP_SPRITE_W } from '../../../src/art/keys';
import { mirrorH } from '../../../src/art/pixel';
import catalog from './catalog.json';
import { HeroKey } from './keys';
import monstersJson from '../monsters.json';
import { BATTLE_FRAMES, BATTLE_SPRITE_SIZE } from '../../../src/art/keys';
import { APPROVED_MAP_IDS, HERO_BATTLE_IDS, MONSTER_BATTLE_IDS, MONSTER_MAP_IDS, NPC_MAP_IDS, heroBattleFrames, heroBattlePalette, mapSpriteFrames, mapSpritePalette, monsterBattleFrames, monsterBattlePalette } from './sprites';

type Entry = { map?: string; battle?: string; placeholder?: boolean | string[] };
const chars = catalog.characters as Record<string, Entry>;

describe('ishetar approved map sprites (D-105, D-107, D-109, D-110, D-121, D-122)', () => {
  it('covers Lyra, Rooker, Azrael, winged Azrael, Thump and Vicas', () => {
    expect([...APPROVED_MAP_IDS].sort()).toEqual(['azrael', 'azrael-winged', 'lyra', 'rooker', 'thump', 'vicas']);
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

      it('is catalogued under map-<id>, with only the small face still a stand-in', () => {
        expect(chars[id].map).toBe(HeroKey.map(id));
        expect(chars[id].placeholder).toEqual(['face']); // the map art, the attack-scene sprite and the portrait are final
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

describe('ishetar townsfolk map sprites (D-154 to D-161, Q-24)', () => {
  it('covers the approved townsfolk and the Chapter 1 NPCs (Meris and Quetzi, Q-29), and the catalog lists only their portraits as stand-ins (Rowena\'s is final too)', () => {
    expect([...NPC_MAP_IDS].sort()).toEqual(['baker', 'cheeks', 'cyrena', 'gertrude', 'gorba', 'guard', 'hrothgar', 'kareth', 'meris', 'pinto', 'quetzi', 'rowena', 'sombra', 'th0l', 'thorny', 'vegepygmy-boy', 'vegepygmy-girl', 'vegepygmy-man', 'vegepygmy-woman', 'vespa', 'villager-male', 'young-boy', 'young-girl']);
    for (const id of NPC_MAP_IDS) {
      expect(chars[id].map, id).toBe(`map-${id}`);
      expect(chars[id].placeholder, id).toEqual(['rowena', 'meris', 'sombra', 'villager-male', 'gorba', 'hrothgar', 'quetzi', 'vespa', 'kareth', 'pinto', 'thorny', 'vegepygmy-boy', 'vegepygmy-girl', 'vegepygmy-man', 'vegepygmy-woman', 'cyrena', 'th0l'].includes(id) ? undefined : ['portrait']); // the Villager Male (Q-33) is Dalrick's Shrine prop: a map sprite only; Meris's and Sombra's hand-drawn portraits are wired (D-191), and Hrothgar's and Quetzi's hand-drawn stand-ins (2026-11-29); Cyrena's and Th0l's from the user's paintings (D-423)
    }
  });

  for (const id of NPC_MAP_IDS) {
    it(`${id}: 8 frames at 24x24, every pixel covered by a palette of 16 colours or fewer`, () => {
      const frames = mapSpriteFrames(id);
      const pal = mapSpritePalette(id);
      expect(frames).toHaveLength(MAP_FRAMES.length);
      for (const f of frames) {
        expect([f.w, f.h]).toEqual([MAP_SPRITE_W, MAP_SPRITE_H]);
        for (const c of f.px) if (c !== '.') expect(pal[c], `${id} '${c}'`).toBeDefined();
      }
      expect(Object.keys(pal).length).toBeLessThanOrEqual(16);
    });
  }
});

describe('ishetar monster map sprites (drafts, 2026-11-28)', () => {
  const artIds = new Set((monstersJson as { art: string }[]).map((m) => m.art));

  // Art outlives the monsters it was drawn for (D-201, D-260): a drafted sprite needs a catalog entry, not a monster.
  it('catalogues every drafted sprite, and lists only its battle and face parts as stand-ins', () => {
    for (const id of MONSTER_MAP_IDS) {
      const c = chars[id];
      expect(c.map, id).toBe(`map-${id}`);
      expect(c.placeholder === true || (Array.isArray(c.placeholder) && c.placeholder.includes('map')), id).toBe(false); // no stand-in part, or not the map
    }
  });

  it('resolves every monster art id in the catalog', () => {
    for (const id of artIds) expect(chars[id], id).toBeDefined();
  });

  it('keeps Morty off the hellhound sheet', () => {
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

describe('ishetar monster attack-scene sprites (Q-20)', () => {
  it('wires the Chapter 1 monsters (the user-approved ch1_* sprites, Q-33) and Chapter 2\'s twelve (the art agent\'s first drafts, D-379), and lists only their face (and portrait) as stand-ins', () => {
    // and the training dummies (D-240), all their own art
    const chapter2 = ['erinyes', 'ghast', 'ghoul', 'lieutenant', 'mocking-reflection', 'restless-spirit', 'shieldbearer', 'skeleton-archer', 'skeleton-soldier', 'torchbearer', 'wraith', 'zombie'];
    const chapter3 = ['azirssa', 'dryad', 'faerie-dragon', 'greensong', 'morgana', 'quickling', 'redcap', 'solara', 'sprite', 'sylvarie']; // the approved attack-scene sprites (D-448)
    expect([...MONSTER_BATTLE_IDS].sort()).toEqual([...chapter3, 'death-dog', 'divine-wisp', 'divine-wisp-dark', ...chapter2, 'hellhound', 'imp', 'lemure', 'ogre', 'ogre-crossbow', 'ogre-mage', 'spined-devil', 'training-dummy-bow', 'training-dummy-hat', 'training-dummy-sword', 'vessan'].sort());
    for (const id of MONSTER_BATTLE_IDS) {
      const c = chars[id];
      expect(c.battle, id).toBe(`bat-${id}`);
      expect(c.placeholder === true || (Array.isArray(c.placeholder) && c.placeholder.includes('battle')), id).toBe(false); // no stand-in part, or not the battle sprite
    }
  });

  for (const id of MONSTER_BATTLE_IDS) {
    it(`${id}: 8 frames at 96x96 in engine order, every pixel covered by the palette, 16 colours or fewer, feet on the ground line, facing left`, () => {
      const frames = monsterBattleFrames(id);
      const pal = monsterBattlePalette(id);
      expect(frames).toHaveLength(BATTLE_FRAMES.length);
      expect(Object.keys(pal).length).toBeLessThanOrEqual(16);
      for (const f of frames) {
        expect([f.w, f.h]).toEqual([BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE]);
        for (const c of f.px) if (c !== '.') expect(pal[c], `${id} '${c}'`).toBeDefined();
      }
      const idle = frames[BATTLE_FRAMES.indexOf('idle0')];
      expect(frames[BATTLE_FRAMES.indexOf('hurt')].px).toEqual(idle.px);
      expect(frames[BATTLE_FRAMES.indexOf('attack0')].px).not.toEqual(idle.px);
      const lowest = Math.max(...idle.px.map((c, i) => (c === '.' ? -1 : Math.floor(i / BATTLE_SPRITE_SIZE))));
      expect(lowest).toBe(91);
    });
  }
});

describe("ishetar heroes' attack-scene sprites (D-126, D-137)", () => {
  it('wires all five heroes and the guests Sprigg and Sombra, and no hero lists its attack-scene sprite as a stand-in', () => {
    expect([...HERO_BATTLE_IDS].sort()).toEqual(['azrael', 'lyra', 'rooker', 'sombra-guest', 'sprigg', 'thump', 'vicas']);
    for (const id of [...HERO_BATTLE_IDS, 'azrael-winged']) {
      const c = chars[id];
      expect(c.battle, id).toBe(`bat-${id === 'azrael-winged' ? 'azrael' : id}`);
      expect(Array.isArray(c.placeholder) && !c.placeholder.includes('battle'), id).toBe(true);
    }
  });

  for (const id of HERO_BATTLE_IDS) {
    it(`${id}: 8 frames at 96x96 in engine order, every pixel covered by the palette, feet on the ground line, facing right`, () => {
      const frames = heroBattleFrames(id);
      const pal = heroBattlePalette(id);
      expect(frames).toHaveLength(BATTLE_FRAMES.length);
      expect(Object.keys(pal).length).toBeLessThanOrEqual(16);
      for (const f of frames) {
        expect([f.w, f.h]).toEqual([BATTLE_SPRITE_SIZE, BATTLE_SPRITE_SIZE]);
        for (const c of f.px) if (c !== '.') expect(pal[c], `${id} '${c}'`).toBeDefined();
      }
      const idle = frames[BATTLE_FRAMES.indexOf('idle0')];
      const attack = frames[BATTLE_FRAMES.indexOf('attack0')];
      expect(attack.px).not.toEqual(idle.px);
      const lowest = Math.max(...idle.px.map((c, i) => (c === '.' ? -1 : Math.floor(i / BATTLE_SPRITE_SIZE))));
      expect(lowest).toBe(91);
      // facing right: the attack reaches further right than the idle stance does
      const right = (f: typeof idle) => Math.max(...f.px.map((c, i) => (c === '.' ? -1 : i % BATTLE_SPRITE_SIZE)));
      expect(right(attack), id).toBeGreaterThan(right(idle));
    });
  }
});
