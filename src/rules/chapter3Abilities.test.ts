/**
 * CHAPTER 3'S NEW ABILITIES (piece 5): Sombra's four (D-461, D-462), Sleet (D-460) and the Quickling's Steady Hands (D-439, D-459).
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { getAbility, getHero, getMonster, getZone } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { abilityDamage, createBattleFromUnits, createHeroUnit, createMonsterUnit, learnedAbilities, newHeroProgress, resolveAction, scriptedRng, statShift, allowedActions } from './index';
import type { Unit } from './types';

beforeAll(() => void useTestCampaign('ishetar'));

const sombra = (x: number, y: number): Unit => createHeroUnit(newHeroProgress('sombra', 5), { x, y }, { id: 'sombra', name: 'Sombra' });
const mob = (id: string, x: number, y: number, abilities: string[], mana = 0): Unit => {
  const u = createMonsterUnit('lemure', { x, y }, { id, name: id });
  u.abilities = abilities;
  u.mana = u.maxMana = mana;
  u.hp = u.maxHp = 90;
  return u;
};

describe('Sombra (D-461, D-462)', () => {
  it('is a level-5 guest with her locked stats and four abilities in learning order', () => {
    const h = getHero('sombra');
    expect(h.guest).toBe(true);
    const u = sombra(0, 0);
    expect([u.maxHp, u.maxMana, u.attack, u.defense, u.magic, u.resilience, u.speed]).toEqual([25, 18, 4, 13, 15, 6, 2]);
    expect(learnedAbilities(h, 5)).toEqual(['magic-missile', 'protective-ward', 'lightning-storm', 'aegis']);
    expect(['magic-missile', 'protective-ward', 'lightning-storm', 'aegis'].map((a) => getAbility(a).cost)).toEqual([0, 3, 10, 5]);
  });

  it('Magic Missile never rolls: 2d4, 3d4 at level 5, always a hit', () => {
    expect(getAbility('magic-missile').roll).toBe('none');
    expect(String(abilityDamage(getAbility('magic-missile'), 5).count) + 'd' + abilityDamage(getAbility('magic-missile'), 5).sides).toBe('3d4');
    const s = createBattleFromUnits({ width: 8, height: 4, units: [sombra(1, 1), mob('g', 3, 1, ['scratch'])] });
    const r = resolveAction(s, 'sombra', { type: 'ability', abilityId: 'magic-missile', target: { x: 3, y: 1 } }, scriptedRng([1, 1, 1]));
    expect(r.ok).toBe(true);
    expect(r.targets[0].damage).toBe(3);
  });

  it('Protective Ward is +2 Resilience for 1d4+2 turns', () => {
    const a = sombra(1, 1);
    const s = createBattleFromUnits({ width: 8, height: 4, units: [a, mob('g', 6, 3, ['scratch'])] });
    const before = statShift(a, 'resilience');
    const r = resolveAction(s, 'sombra', { type: 'ability', abilityId: 'protective-ward', target: { x: 1, y: 1 } }, scriptedRng([1]));
    expect(r.ok).toBe(true);
    expect(statShift(a, 'resilience')).toBe(before + 2);
  });

  it('Aegis cancels the next enemy ability against its holder, and only that one', () => {
    const a = sombra(1, 1);
    const g = mob('g', 3, 1, ['fire-spit', 'arcane-bolt'], 20);
    const s = createBattleFromUnits({ width: 8, height: 4, units: [a, g] });
    expect(resolveAction(s, 'sombra', { type: 'ability', abilityId: 'aegis', target: { x: 1, y: 1 } }, scriptedRng([1])).ok).toBe(true);
    expect(a.conditions.some((c) => c.id === 'aegis')).toBe(true);
    const hp = a.hp;
    const r1 = resolveAction(s, 'g', { type: 'ability', abilityId: 'arcane-bolt', target: { x: 1, y: 1 } }, scriptedRng([1, 1, 1]));
    expect(r1.ok).toBe(true);
    expect(a.hp).toBe(hp);
    expect(a.conditions.some((c) => c.id === 'aegis')).toBe(false);
    resolveAction(s, 'g', { type: 'ability', abilityId: 'arcane-bolt', target: { x: 1, y: 1 } }, scriptedRng([20, 6, 6, 6]));
    expect(a.hp).toBeLessThan(hp);
  });

  it('Lightning Storm is Celestial Storm reskinned', () => {
    const a = getAbility('lightning-storm');
    const c = getAbility('celestial-storm');
    expect({ ...a, id: '', name: '', fx: '', description: '' }).toEqual({ ...c, id: '', name: '', fx: '', description: '' });
  });
});

describe('Sleet (D-460) and the Quickling (D-439, D-459)', () => {
  it('Sleet is Entangle with an ice name and overlay, the same numbers', () => {
    const s = getAbility('sleet');
    const e = getAbility('entangle');
    expect([s.cost, s.range, s.shape, s.damage, s.roll, s.zone?.turns]).toEqual([e.cost, e.range, e.shape, e.damage, e.roll, e.zone?.turns]);
    const z = getZone('sleet');
    const ez = getZone('entangle');
    expect([z.extraMoveCost, z.damageOnEnter, z.damageAtTurnStart, z.save]).toEqual([ez.extraMoveCost, ez.damageOnEnter, ez.damageAtTurnStart, ez.save]);
    expect(z.overlay).toBe('sleet');
  });

  it('a Quickling acts twice on a turn it does not move', () => {
    const q = createMonsterUnit('quickling', { x: 0, y: 0 }, { id: 'q', name: 'Quickling' });
    expect(getMonster('quickling').abilities).toEqual(['scratch', 'expose-weakness']);
    expect(allowedActions(q, false)).toBe(2);
    expect(allowedActions(q, true)).toBe(1);
  });

  it('every witch fights in one form with Vessan\'s extra turn and the boss flag', () => {
    for (const id of ['sylvarie', 'solara', 'greensong', 'azirssa', 'morgana']) {
      const m = getMonster(id);
      expect(m.boss).toBe(true);
      expect(m.level).toBe(6);
      expect(m.traits).toEqual([{ kind: 'extra-turn', slots: 1 }]);
    }
  });
});
