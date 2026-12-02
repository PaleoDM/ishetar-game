/** The cutaway's outcome carries what a cleanse removed, so its line says so instead of "It has no effect." */
import { beforeAll, expect, it } from 'vitest';
import { applyCondition, createBattleFromUnits, createHeroUnit, createRng, newHeroProgress, resolveAction } from '../../rules';
import { useTestEngine } from '../testing';
import { cutawayFor } from './cutawayBridge';

beforeAll(() => void useTestEngine('ishetar'));

it('Restoration on a poisoned hero names the cured condition (the hellhound den playtest)', () => {
  const lyra = createHeroUnit(newHeroProgress('lyra', 3), { x: 1, y: 1 });
  const az = createHeroUnit(newHeroProgress('azrael', 3), { x: 2, y: 1 });
  const s = createBattleFromUnits({ width: 8, height: 8, units: [lyra, az] });
  applyCondition(az, 'poisoned', 3, false, 2);
  const r = resolveAction(s, lyra.id, { type: 'ability', abilityId: 'restoration', target: { x: 2, y: 1 } }, createRng(1));
  expect(az.conditions).toEqual([]);
  const req = cutawayFor(s, r, r.targets[0]!);
  expect(req?.outcome.conditionsRemoved).toEqual(['Poisoned']);
});
