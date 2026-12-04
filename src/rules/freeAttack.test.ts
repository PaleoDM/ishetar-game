/**
 * THE FREE ATTACK'S DICE (D-048, D-291, D-301, D-369): the free attack in slot 1 gains one die of its own size at level 5 and another at 11,
 * like a 5e cantrip; Azrael's Hidden bonus grows with it; a level-5 monster's free attacks grow the same way; nothing changes below level 5.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { campaign, getAbility } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { abilityDamage, bonusDamageDice, createBattleFromUnits, createHeroUnit, createMonsterUnit, newHeroProgress, resolveAction, scriptedRng } from './index';
import type { Unit } from './types';

beforeAll(() => void useTestCampaign('ishetar'));

const show = (d: { fixed: number; count: number; sides: number }) => `${d.fixed ? `${d.fixed}+` : ''}${d.count}d${d.sides}`;
const dmg = (id: string, level: number) => show(abilityDamage(getAbility(id), level));

describe('the heroes\' free attacks (D-301)', () => {
  const FREE: Record<string, string> = { 'eldritch-blast': 'd10', punch: 'd10', shillelagh: 'd8', 'sacred-flame': 'd6', 'psychic-dagger': 'd6' };

  it('the rule is data: a die at 5 and at 11', () => {
    expect(campaign().tuning.freeAttack).toEqual({ dieAt: [5, 11] });
  });

  for (const [id, die] of Object.entries(FREE)) {
    it(`${id}: 1${die} through level 4, 2${die} at 5 to 10, 3${die} from 11`, () => {
      for (const level of [1, 2, 3, 4]) expect(dmg(id, level), `level ${level}`).toBe(`1${die}`);
      for (const level of [5, 6, 10]) expect(dmg(id, level), `level ${level}`).toBe(`2${die}`);
      for (const level of [11]) expect(dmg(id, level), `level ${level}`).toBe(`3${die}`);
    });
  }

  it('the hero\'s slot-1 ability is the one that grows, and only free attacks do', () => {
    for (const [hero, ability] of Object.entries({ vicas: 'punch', lyra: 'sacred-flame', thump: 'shillelagh', azrael: 'psychic-dagger', rooker: 'eldritch-blast' })) {
      expect(campaign().heroes[hero].learnset[0].abilityId).toBe(ability);
    }
    // a costed damage spell, a heal and a buff stay as written at level 11
    for (const id of ['shatter', 'poison', 'entangle', 'cure-light-wounds', 'barkskin']) {
      const a = getAbility(id);
      if (a.damage) expect(abilityDamage(a, 11), id).toEqual(a.damage);
    }
    expect(getAbility('cure-light-wounds').damage).toBeUndefined();
  });

  it('a level-5 hero rolls the extra die: Eldritch Blast 2d10', () => {
    const rooker = createHeroUnit(newHeroProgress('rooker', 5), { x: 0, y: 0 }, { id: 'rooker', name: 'Rooker' });
    const lemure = createMonsterUnit('lemure', { x: 1, y: 0 }, { id: 'lemure', name: 'lemure' });
    const s = createBattleFromUnits({ width: 6, height: 3, units: [rooker, lemure] });
    // a save spell: d20 (the target's save, low so it fails), then 2d10 = 6 + 9
    const r = resolveAction(s, 'rooker', { type: 'ability', abilityId: 'eldritch-blast', target: { x: 1, y: 0 } }, scriptedRng([1, 6, 9]));
    expect(r.targets[0].damage).toBe(15);
  });
});

describe('Azrael\'s Hidden bonus (D-301)', () => {
  const dagger = () => getAbility('psychic-dagger');
  it('+1d10, then +2d10 at 5, then +3d10 at 11', () => {
    const b = dagger().bonusDamage![0].damage;
    expect(show(bonusDamageDice(dagger(), b, 1))).toBe('1d10');
    expect(show(bonusDamageDice(dagger(), b, 4))).toBe('1d10');
    expect(show(bonusDamageDice(dagger(), b, 5))).toBe('2d10');
    expect(show(bonusDamageDice(dagger(), b, 11))).toBe('3d10');
  });

  const hit = (level: number, rolls: number[]) => {
    const azrael = createHeroUnit(newHeroProgress('azrael', level), { x: 0, y: 0 }, { id: 'azrael', name: 'Azrael' });
    const lemure = createMonsterUnit('lemure', { x: 1, y: 0 }, { id: 'lemure', name: 'lemure' });
    const s = createBattleFromUnits({ width: 6, height: 3, units: [azrael, lemure] });
    resolveAction(s, 'azrael', { type: 'ability', abilityId: 'hide' }, scriptedRng([]));
    return resolveAction(s, 'azrael', { type: 'ability', abilityId: 'psychic-dagger', target: { x: 1, y: 0 } }, scriptedRng(rolls));
  };

  it('level 4 hidden: 1d6 + 1d10 (unchanged from Chapter 1)', () => {
    const r = hit(4, [15, 2, 7]); // d20 hit, 1d6 = 2, 1d10 = 7
    expect(r.targets[0].damage).toBe(9);
  });

  it('level 5 hidden: 2d6 + 2d10', () => {
    const r = hit(5, [15, 2, 3, 7, 4]); // 2d6 = 2 + 3, 2d10 = 7 + 4
    expect(r.targets[0].outcome).toBe('hit');
    expect(r.targets[0].damage).toBe(16);
  });

  it('level 11 hidden: 3d6 + 3d10', () => {
    const r = hit(11, [15, 1, 2, 3, 4, 5, 6]);
    expect(r.targets[0].damage).toBe(21);
  });
});

describe('a level-5 monster\'s free attacks (D-369)', () => {
  it('the Erinyes\' kind: Sword Slash 2d4 to 3d4 and Bow Shot 1d8 to 2d8 at level 5, both free', () => {
    expect(getAbility('sword-slash').cost).toBe(0);
    expect(getAbility('bow-shot').cost).toBe(0);
    expect(dmg('sword-slash', 4)).toBe('2d4');
    expect(dmg('sword-slash', 5)).toBe('3d4');
    expect(dmg('bow-shot', 4)).toBe('1d8');
    expect(dmg('bow-shot', 5)).toBe('2d8');
    expect(dmg('bow-shot', 11)).toBe('3d8');
  });

  it('a level-5 monster rolls the extra die, a level-4 one does not', () => {
    const run = (level: number, rolls: number[]) => {
      const dummy: Unit = createMonsterUnit('training-dummy-sword', { x: 1, y: 0 }, { id: 'd', name: 'd' });
      dummy.level = level;
      const vicas = createHeroUnit(newHeroProgress('vicas', 4), { x: 0, y: 0 }, { id: 'vicas', name: 'Vicas' });
      vicas.defense = 0;
      const s = createBattleFromUnits({ width: 6, height: 3, units: [vicas, dummy] });
      return resolveAction(s, 'd', { type: 'ability', abilityId: 'sword-slash', target: { x: 0, y: 0 } }, scriptedRng(rolls));
    };
    expect(run(4, [19, 2, 3]).targets[0].damage).toBe(5); // 2d4
    expect(run(5, [19, 2, 3, 4]).targets[0].damage).toBe(9); // 3d4
  });

  it('a monster\'s costed or non-damage abilities do not grow, whatever its level', () => {
    expect(dmg('celestial-storm', 11)).toBe(show(getAbility('celestial-storm').damage!));
  });

  it('nothing in Chapter 1 moves: every ability is as written for a unit of level 4 or below', () => {
    for (const a of Object.values(campaign().abilities)) if (a.damage) for (const level of [1, 2, 3, 4]) expect(abilityDamage(a, level), `${a.id} at ${level}`).toEqual(a.damage);
  });
});
