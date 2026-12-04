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

it('a buff that only places a zone (Spirit Guardians) is headed by the zone and plays its own effect', () => {
  const lyra = createHeroUnit(newHeroProgress('lyra', 5), { x: 3, y: 3 });
  const s = createBattleFromUnits({ width: 8, height: 8, units: [lyra] });
  const r = resolveAction(s, lyra.id, { type: 'ability', abilityId: 'spirit-guardians' }, createRng(1));
  expect(r.zonePlaced).toBeDefined();
  const req = cutawayFor(s, r, r.targets[0]!);
  expect(req?.ability.kind).toBe('support');
  expect(req?.outcome.resultText).toBe('SPIRIT GUARDIANS');
  expect(req?.outcome.zoneText).toMatch(/^Spirit Guardians covers the ground for \d+ turns?\.$/); // the box does not say "no effect"
  expect(req?.ability.fx).toEqual({ key: 'fx-spirit-guardians', size: 48 });
});

it('every other buff and heal is as it was: no effect, and the condition names the headline', () => {
  const pair = () => createBattleFromUnits({ width: 8, height: 8, units: [createHeroUnit(newHeroProgress('lyra', 3), { x: 1, y: 1 }), createHeroUnit(newHeroProgress('thump', 3), { x: 2, y: 1 })] });
  const a = pair();
  a.units[1].hp = 3;
  const heal = resolveAction(a, 'lyra', { type: 'ability', abilityId: 'cure-light-wounds', target: { x: 2, y: 1 } }, createRng(1));
  expect(cutawayFor(a, heal, heal.targets[0]!)?.ability.fx).toBeNull();
  const b = pair();
  const bark = resolveAction(b, 'thump', { type: 'ability', abilityId: 'barkskin', target: { x: 1, y: 1 } }, createRng(1));
  const req = cutawayFor(b, bark, bark.targets[0]!);
  expect(req?.ability.fx).toBeNull();
  expect(req?.outcome.resultText).toBe('BARKSKIN');
});
