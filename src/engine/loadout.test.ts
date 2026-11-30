import { beforeEach, describe, expect, it } from 'vitest';
import { equip, gearHolder, offers, poolCount, unequip } from './loadout';
import { gearEffects, runeEffect, traitText } from './loadoutText';
import { abilityCard, abilitySummary } from './ui/abilityText';
import { session } from './session';
import { useTestEngine } from './testing';
import { campaign, getAbility, getGear, getRune } from '../campaign';
import { newHeroProgress } from '../rules';

beforeEach(() => {
  useTestEngine();
  session.party = [newHeroProgress('wren', 3), newHeroProgress('test-rogue', 3)];
  session.gear = ['pathfinder-boots', 'amulet-of-purity'];
  session.runes = ['rune-of-might', 'rune-of-might', 'rune-of-warding'];
});

const wren = () => session.party[0];
const rogue = () => session.party[1];

describe('the blacksmith: gear', () => {
  it('equips from the pool and the piece leaves the pool', () => {
    expect(equip(session, 'wren', 'gear', 'pathfinder-boots')).toEqual({ ok: true, returned: null, tookFrom: null });
    expect(wren().gear).toBe('pathfinder-boots');
    expect(session.gear).toEqual(['amulet-of-purity']);
  });

  it('swapping a piece sends the old one back to the pool', () => {
    equip(session, 'wren', 'gear', 'pathfinder-boots');
    const r = equip(session, 'wren', 'gear', 'amulet-of-purity');
    expect(r).toEqual({ ok: true, returned: 'pathfinder-boots', tookFrom: null });
    expect(wren().gear).toBe('amulet-of-purity');
    expect(session.gear).toEqual(['pathfinder-boots']);
  });

  it('unequips back to the pool, and says so when there is nothing to take off', () => {
    equip(session, 'wren', 'gear', 'pathfinder-boots');
    expect(unequip(session, 'wren', 'gear')).toBe('pathfinder-boots');
    expect(wren().gear).toBeNull();
    expect(session.gear).toContain('pathfinder-boots');
    expect(unequip(session, 'wren', 'gear')).toBeNull();
  });

  it('gear is unique: equipping what another hero holds moves it, and the pool is untouched', () => {
    equip(session, 'test-rogue', 'gear', 'pathfinder-boots');
    expect(gearHolder(session, 'pathfinder-boots')?.id).toBe('test-rogue');
    const r = equip(session, 'wren', 'gear', 'pathfinder-boots');
    expect(r).toEqual({ ok: true, returned: null, tookFrom: 'test-rogue' });
    expect(rogue().gear).toBeNull();
    expect(wren().gear).toBe('pathfinder-boots');
    expect(session.gear).toEqual(['amulet-of-purity']);
    expect(session.party.filter((h) => h.gear === 'pathfinder-boots')).toHaveLength(1);
  });

  it('refuses gear nobody owns, an unknown hero, and what the hero already wears', () => {
    expect(equip(session, 'wren', 'gear', 'keen-edge').ok).toBe(false);
    expect(equip(session, 'nobody', 'gear', 'pathfinder-boots').ok).toBe(false);
    equip(session, 'wren', 'gear', 'pathfinder-boots');
    expect(equip(session, 'wren', 'gear', 'pathfinder-boots').ok).toBe(false);
    expect(session.gear).toEqual(['amulet-of-purity']);
  });

  it('offers the pool first, then what other heroes hold, never the hero\'s own piece', () => {
    equip(session, 'test-rogue', 'gear', 'amulet-of-purity');
    expect(offers(session, 'wren', 'gear')).toEqual([
      { id: 'pathfinder-boots', heldBy: null },
      { id: 'amulet-of-purity', heldBy: 'test-rogue' },
    ]);
    expect(offers(session, 'test-rogue', 'gear')).toEqual([{ id: 'pathfinder-boots', heldBy: null }]);
  });
});

describe('the blacksmith: runes', () => {
  it('equips from the pool, one copy at a time', () => {
    expect(poolCount(session, 'rune', 'rune-of-might')).toBe(2);
    expect(equip(session, 'wren', 'rune', 'rune-of-might').ok).toBe(true);
    expect(wren().rune).toBe('rune-of-might');
    expect(poolCount(session, 'rune', 'rune-of-might')).toBe(1);
  });

  it('a second hero takes the other copy; the first rune is never stolen', () => {
    equip(session, 'wren', 'rune', 'rune-of-warding');
    expect(equip(session, 'test-rogue', 'rune', 'rune-of-warding').ok).toBe(false);
    expect(wren().rune).toBe('rune-of-warding');
  });

  it('swapping returns the old rune; copies of one rune are one offer', () => {
    equip(session, 'wren', 'rune', 'rune-of-might');
    expect(offers(session, 'wren', 'rune')).toEqual([{ id: 'rune-of-warding', heldBy: null }]); // the spare Might is the same rune: no use offering it
    const r = equip(session, 'wren', 'rune', 'rune-of-warding');
    expect(r.returned).toBe('rune-of-might');
    expect(session.runes.sort()).toEqual(['rune-of-might', 'rune-of-might']);
    expect(unequip(session, 'wren', 'rune')).toBe('rune-of-warding');
    expect(session.runes).toHaveLength(3);
  });
});

describe('what the windows say', () => {
  it('describes every trait kind in plain words', () => {
    expect(gearEffects(getGear('pathfinder-boots'))).toEqual(['Rough ground costs 1 to enter']);
    expect(gearEffects(getGear('amulet-of-purity'))).toEqual(['Immune: Poisoned']);
    expect(traitText({ kind: 'crit-range', min: 19 })).toBe('Crits on 19-20');
    expect(traitText({ kind: 'extra-turn', slots: 1 })).toBe('1 extra turn each round');
    expect(traitText({ kind: 'extra-action-if-stationary', actions: 1 })).toBe("+1 action on a turn you don't move");
    expect(runeEffect(getRune('rune-of-might'))).toBe('+1 Attack');
  });

  it('shows an ability\'s cost and reach (the shared ability card)', () => {
    const c = campaign();
    expect(abilitySummary(getAbility('blade'), c, { pool: 'Mana' }).cost).toBe('Free');
    expect(abilitySummary(getAbility('frost-lance'), c, { pool: 'Mana' }).cost).toBe('3 Mana');
    expect(abilitySummary(getAbility('frost-lance'), c).cost).toBe('3 MP');
    const rows = Object.fromEntries(abilityCard(getAbility('frost-lance'), c).rows.map((r) => [r.key, r.value]));
    expect(rows).toMatchObject({ target: 'One enemy', range: '4' });
  });
});
