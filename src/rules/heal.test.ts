/**
 * Heals that grow with the healer (D-253): Cure Light Wounds is Lyra's level in d8s plus her Resilience, Healing Hands Vicas's
 * level in d4s plus his. Run on content/ishetar.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { abilityHeal, getAbility } from '../campaign';
import { useTestCampaign } from '../campaign/testing';
import { createBattleFromUnits, createHeroUnit, newHeroProgress, resolveAction, scriptedRng } from './index';

beforeAll(() => void useTestCampaign('ishetar'));

describe('heals grow with the healer (D-253)', () => {
  it("Cure Light Wounds: Lyra's level in d8s + her Resilience (5); Healing Hands: Vicas's level in d4s + his (3)", () => {
    const cases = [
      ['lyra', 'cure-light-wounds', 8, 5],
      ['vicas', 'healing-hands', 4, 3],
    ] as const;
    for (const [hero, ability, sides, res] of cases) {
      for (const level of [1, 2, 3, 4]) {
        const u = createHeroUnit(newHeroProgress(hero, level), { x: 0, y: 0 });
        expect(abilityHeal(getAbility(ability), u.level, u), `${ability} at level ${level}`).toEqual({ count: level, sides, fixed: res });
      }
    }
  });

  it('rolls that way in battle: Lyra at level 3 rolling three 1s heals 3 + 5', () => {
    const lyra = createHeroUnit(newHeroProgress('lyra', 3), { x: 1, y: 1 });
    const vicas = Object.assign(createHeroUnit(newHeroProgress('vicas', 3), { x: 2, y: 1 }), { hp: 1 });
    const s = createBattleFromUnits({ width: 5, height: 5, units: [lyra, vicas] });
    const r = resolveAction(s, lyra.id, { type: 'ability', abilityId: 'cure-light-wounds', target: { x: 2, y: 1 } }, scriptedRng([1, 1, 1]));
    expect(r.ok).toBe(true);
    expect(vicas.hp).toBe(1 + 3 + 5);
  });

  it("other heals are as written: the divine wisp's Cure Light Wounds is the original's 2d6", () => {
    expect(abilityHeal(getAbility('wisp-cure-light-wounds'), 7, { resilience: 9 })).toEqual({ count: 2, sides: 6, fixed: 0 });
  });
});
