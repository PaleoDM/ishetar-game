import { describe, expect, it } from 'vitest';
import { getHero } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { createHeroUnit, grantXp, heroProgressFromUnit, newHeroProgress } from './index';

useSliceCampaign();

describe('hero progress: loadout, gear, rune (5.3.0)', () => {
  it('a new hero has the default loadout and no gear or rune', () => {
    const p = newHeroProgress('wren', 3);
    expect(p).toMatchObject({ equipped: [], gear: null, rune: null });
    const u = createHeroUnit(p, { x: 0, y: 0 });
    expect(u.abilities).toEqual(['blade', 'frost-lance', 'guard', 'flame-cross']);
    expect(u.customLoadout).toBe(false);
    expect(heroProgressFromUnit(u).equipped).toEqual([]);
  });

  it('an equipped list replaces the default and round-trips', () => {
    const p = { ...newHeroProgress('wren', 3), equipped: ['blade', 'flame-cross'] };
    const u = createHeroUnit(p, { x: 0, y: 0 });
    expect(u.abilities).toEqual(['blade', 'flame-cross']);
    expect(u.customLoadout).toBe(true);
    expect(heroProgressFromUnit(u)).toEqual(p);
  });

  it('a chosen loadout keeps its abilities on level-up and takes new ones into open slots', () => {
    const p = { ...newHeroProgress('wren', 2), equipped: ['blade', 'frost-lance'] }; // guard is known, not equipped
    const u = createHeroUnit(p, { x: 0, y: 0 });
    const ups = grantXp(u, 100); // level 3 teaches flame-cross
    expect(ups[0].learned).toEqual(['flame-cross']);
    expect(u.abilities).toEqual(['blade', 'frost-lance', 'flame-cross']);
    expect(heroProgressFromUnit(u).equipped).toEqual(['blade', 'frost-lance', 'flame-cross']);
  });

  it('a full chosen loadout does not take new abilities', () => {
    const p = { ...newHeroProgress('wren', 2), equipped: ['blade', 'frost-lance', 'guard', 'guard'] };
    const u = createHeroUnit(p, { x: 0, y: 0 });
    grantXp(u, 100);
    expect(u.abilities).toEqual(['blade', 'frost-lance', 'guard', 'guard']);
  });

  it('the default loadout still re-equips the first learned on level-up', () => {
    const u = createHeroUnit(newHeroProgress('wren', 2), { x: 0, y: 0 });
    expect(u.abilities).toEqual(['blade', 'frost-lance', 'guard']);
    grantXp(u, 100);
    expect(u.abilities).toEqual(['blade', 'frost-lance', 'guard', 'flame-cross']);
  });

  it('a rune adds its bonus to the stat, now and after level-ups', () => {
    const plain = createHeroUnit(newHeroProgress('wren', 3), { x: 0, y: 0 });
    const runed = createHeroUnit({ ...newHeroProgress('wren', 3), rune: 'rune-of-might' }, { x: 0, y: 0 });
    expect(runed.attack).toBe(plain.attack + 1);
    expect(runed.defense).toBe(plain.defense);
    grantXp(runed, 100);
    expect(runed.attack).toBe(getHero('wren').growth[3].attack + 1);
    expect(heroProgressFromUnit(runed).rune).toBe('rune-of-might');
  });

  it('gear traits join the hero traits, and monsters carry their definition traits', () => {
    const rogue = createHeroUnit({ ...newHeroProgress('test-rogue', 3), gear: 'pathfinder-boots' }, { x: 0, y: 0 });
    expect(rogue.traits.map((t) => t.kind).sort()).toEqual(['extra-action-if-stationary', 'move-cost']);
    expect(heroProgressFromUnit(rogue).gear).toBe('pathfinder-boots');
  });

  it('conditions carry their magnitude in and out of a battle', () => {
    const p = { ...newHeroProgress('wren', 3), conditions: [{ id: 'poisoned', turns: 2, magnitude: 3 }, { id: 'guarded', turns: 1 }] };
    const u = createHeroUnit(p, { x: 0, y: 0 });
    expect(u.conditions).toEqual([
      { id: 'poisoned', turns: 2, magnitude: 3 },
      { id: 'guarded', turns: 1, magnitude: 2 },
    ]);
    expect(heroProgressFromUnit(u).conditions).toEqual([
      { id: 'poisoned', turns: 2, magnitude: 3 },
      { id: 'guarded', turns: 1, magnitude: 2 },
    ]);
  });
});
