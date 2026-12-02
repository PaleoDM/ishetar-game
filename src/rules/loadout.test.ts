import { describe, expect, it } from 'vitest';
import { getHero } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { assignSlot, createHeroUnit, freeAttackOf, grantXp, heroProgressFromUnit, heroSlots, newHeroProgress, slotChoices, slotCountOf } from './index';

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
    const plain = createHeroUnit(newHeroProgress('wren', 3), { x: 0, y: 0 });
    const charmed = createHeroUnit({ ...newHeroProgress('wren', 3), gear: 'stillfoot-charm' }, { x: 0, y: 0 });
    expect(charmed.traits.map((t) => t.kind).sort()).toEqual([...plain.traits.map((t) => t.kind), 'extra-action-if-stationary'].sort());
    expect(heroProgressFromUnit(charmed).gear).toBe('stillfoot-charm');
  });

  it("a save's conditions come into a battle with their magnitude, and none go out of it (D-251)", () => {
    const p = { ...newHeroProgress('wren', 3), conditions: [{ id: 'poisoned', turns: 2, magnitude: 3 }, { id: 'guarded', turns: 1 }] };
    const u = createHeroUnit(p, { x: 0, y: 0 });
    expect(u.conditions).toEqual([
      { id: 'poisoned', turns: 2, magnitude: 3 },
      { id: 'guarded', turns: 1, magnitude: 2 },
    ]);
    expect(heroProgressFromUnit(u).conditions).toEqual([]);
  });
});

describe('ability slots: the relearner rules (D-047, D-048)', () => {
  // Wren knows four abilities at level 3. Give the definition two more so there is something to swap in.
  const wide = () => ({ ...getHero('wren'), learnset: [...getHero('wren').learnset, { level: 3, abilityId: 'claw' }, { level: 3, abilityId: 'cinder-spit' }] });
  const progress = (equipped: string[] = []) => ({ ...newHeroProgress('wren', 3), equipped });

  it('slot 1 is the first learned ability, the slots fill in order, and a hero has no more slots than abilities', () => {
    expect(freeAttackOf(wide(), 3)).toBe('blade');
    expect(heroSlots(wide(), progress())).toEqual(['blade', 'frost-lance', 'guard', 'flame-cross']);
    expect(slotCountOf(wide(), 3)).toBe(4);
    expect(slotCountOf(getHero('wren'), 1)).toBe(2);
    expect(heroSlots(wide(), { ...progress(), equipped: ['blade', 'claw'] })).toEqual(['blade', 'claw']);
  });

  it('slot 1 never changes and the free attack is never a choice', () => {
    expect(slotChoices(wide(), progress(), 0)).toEqual([]);
    expect(assignSlot(wide(), progress(), 0, 'claw')).toBeNull();
    expect(slotChoices(wide(), progress(), 1)).not.toContain('blade');
    expect(assignSlot(wide(), progress(), 1, 'blade')).toBeNull();
  });

  it('a learned ability replaces what the slot held; one not learned, or a slot the hero lacks, is refused', () => {
    const next = assignSlot(wide(), progress(), 1, 'claw');
    expect(next).toEqual(['blade', 'claw', 'guard', 'flame-cross']);
    expect(assignSlot(wide(), progress(), 1, 'no-such-spell')).toBeNull();
    expect(assignSlot(wide(), progress(), 4, 'claw')).toBeNull();
    expect(assignSlot(wide(), { ...newHeroProgress('wren', 1) }, 3, 'guard')).toBeNull(); // level 1 has 2 slots
  });

  it('an ability already in another slot trades places with this one', () => {
    expect(assignSlot(wide(), progress(), 1, 'flame-cross')).toEqual(['blade', 'flame-cross', 'guard', 'frost-lance']);
  });

  it('every slot offers the learned abilities except the free attack and what it already holds', () => {
    expect(slotChoices(wide(), progress(), 2)).toEqual(['frost-lance', 'flame-cross', 'claw', 'cinder-spit']);
  });

  it('an empty slot takes only an ability that is not equipped yet', () => {
    const short = progress(['blade', 'guard']);
    expect(slotChoices(wide(), short, 2)).toEqual(['frost-lance', 'flame-cross', 'claw', 'cinder-spit']);
    expect(assignSlot(wide(), short, 2, 'claw')).toEqual(['blade', 'guard', 'claw']);
    expect(assignSlot(wide(), short, 2, 'guard')).toBeNull();
  });

  it('a chosen list is what the battle unit fights with, and it survives the round trip', () => {
    const chosen = progress(assignSlot(getHero('wren'), progress(), 3, 'guard') ?? []);
    expect(chosen.equipped).toEqual(['blade', 'frost-lance', 'flame-cross', 'guard']); // guard was in slot 3, so slots 3 and 4 trade
    const u = createHeroUnit({ ...progress(), equipped: ['blade', 'flame-cross', 'guard', 'frost-lance'] }, { x: 0, y: 0 });
    expect(u.abilities).toEqual(['blade', 'flame-cross', 'guard', 'frost-lance']);
    expect(heroProgressFromUnit(u).equipped).toEqual(u.abilities);
  });
});
