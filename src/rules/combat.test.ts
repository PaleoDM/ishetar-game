import { afterEach, describe, expect, it } from 'vitest';
import { campaign, getAbility } from '../campaign';
import { abilityDamage, applyCondition, createRng, dice, endTurn, halfDamage, previewAbility, resolveAction, rollDamage, scriptedRng, startNextTurn, validTargets } from './index';
import { constantRng } from './rng';
import { arena, ember, gloom, hero } from './testkit';

const blade = (target: { x: number; y: number }) => ({ type: 'ability', abilityId: 'blade', target }) as const;
const lance = (target: { x: number; y: number }) => ({ type: 'ability', abilityId: 'frost-lance', target }) as const;

describe('attack rolls', () => {
  it('natural 1 always misses, even against Defense 0', () => {
    const g = gloom('g', 4, 4, { defense: 0 });
    const s = arena([hero('wren', 3, 4), g]);
    const r = resolveAction(s, 'wren', blade(g), scriptedRng([1]));
    expect(r.ok).toBe(true);
    expect(r.targets[0].outcome).toBe('miss');
    expect(r.targets[0].roll?.autoMiss).toBe(true);
    expect(g.hp).toBe(14);
    expect(r.targets[0].roll?.text).toContain('NAT 1');
  });

  it('natural 20 crits even against huge Defense, maxing the dice and rolling again', () => {
    const g = gloom('g', 4, 4, { defense: 99, hp: 99, maxHp: 99 });
    const s = arena([hero('wren', 3, 4), g]);
    const r = resolveAction(s, 'wren', blade(g), scriptedRng([20, 3]));
    expect(r.targets[0].outcome).toBe('crit');
    expect(r.targets[0].damage).toBe(8 + 3); // 1d8 maxed + re-roll of 3
    expect(g.hp).toBe(99 - 11);
  });

  it('a crit is always more than the best normal hit', () => {
    for (const lvl of [1, 4, 6]) {
      const spec = abilityDamage(getAbility('blade'), lvl);
      const maxNormal = spec.fixed + spec.count * spec.sides;
      for (let face = 1; face <= spec.sides; face++) {
        const crit = rollDamage(constantRng(face), spec, true).amount;
        expect(crit).toBeGreaterThan(maxNormal);
      }
    }
  });

  it('hits on total >= Defense and misses one below (d20 7 +5 = 12 vs DEF 12)', () => {
    const g = gloom('g', 4, 4);
    const s = arena([hero('wren', 3, 4), g]);
    const hit = resolveAction(s, 'wren', blade(g), scriptedRng([7, 4]));
    expect(hit.targets[0].outcome).toBe('hit');
    expect(hit.targets[0].roll?.text).toBe('d20 7 +5 = 12 vs DEF 12');
    expect(hit.targets[0].damage).toBe(4);
    const g2 = gloom('g2', 4, 4);
    const s2 = arena([hero('wren', 3, 4), g2]);
    const miss = resolveAction(s2, 'wren', blade(g2), scriptedRng([6]));
    expect(miss.targets[0].outcome).toBe('miss');
  });

  it('damage on a hit is at least 1', () => {
    expect(rollDamage(constantRng(1), { fixed: -5, count: 1, sides: 4 }, false).amount).toBe(1);
    expect(halfDamage(1)).toBe(1);
  });

  it('land effect raises the target number (forest +1 Defense, rubble +2)', () => {
    const g = gloom('g', 4, 4);
    const s = arena([hero('wren', 3, 4), g], 12, 9, { '4,4': 'forest' });
    const r = resolveAction(s, 'wren', blade(g), scriptedRng([7])); // 12 vs 13
    expect(r.targets[0].outcome).toBe('miss');
    expect(r.targets[0].roll?.targetNumber).toBe(13);
    const g2 = gloom('g2', 4, 4);
    const s2 = arena([hero('wren', 3, 4), g2], 12, 9, { '4,4': 'rubble' });
    const r2 = resolveAction(s2, 'wren', blade(g2), scriptedRng([8])); // 13 vs 14
    expect(r2.targets[0].roll?.targetNumber).toBe(14);
    expect(r2.targets[0].outcome).toBe('miss');
  });

  it('Guarded adds +2 Defense', () => {
    const wren = hero('wren', 3, 4);
    const g = gloom('g', 4, 4);
    const s = arena([wren, g]);
    applyCondition(wren, 'guarded', 2, false);
    const r = resolveAction(s, 'g', { type: 'ability', abilityId: 'claw', target: wren }, scriptedRng([10, 3])); // 14 vs 14+2
    expect(r.targets[0].roll?.targetNumber).toBe(16);
    expect(r.targets[0].outcome).toBe('miss');
  });
});

describe('saves', () => {
  it('a failed save takes full damage and the rider (Frost Lance Slowed 2)', () => {
    const g = gloom('g', 6, 4);
    const s = arena([hero('wren', 3, 4), g]);
    const r = resolveAction(s, 'wren', lance(g), scriptedRng([11, 4])); // 11+1 = 12 < 13
    const t = r.targets[0];
    expect(t.outcome).toBe('fail');
    expect(t.roll?.text).toBe('SAVE d20 11 +1 = 12 vs MAG 13');
    expect(t.damage).toBe(8);
    expect(g.conditions).toEqual([{ id: 'slowed', turns: 2, magnitude: 0 }]);
    expect(s.units[0].mana).toBe(12 - 3);
  });
  it('a passed save halves damage (rounded down) and cancels Slowed', () => {
    const g = gloom('g', 6, 4);
    const s = arena([hero('wren', 3, 4), g]);
    const r = resolveAction(s, 'wren', lance(g), scriptedRng([12, 3])); // 12+1 = 13 >= 13
    const t = r.targets[0];
    expect(t.outcome).toBe('saved');
    expect(t.damage).toBe(3); // floor(7/2)
    expect(g.conditions).toHaveLength(0);
    expect(t.conditionsCancelled).toContain('slowed');
  });
  it('half damage never drops below 1', () => {
    // Emberling Cinder Spit (2+1d4 = 3 minimum) vs a passing Wren: floor(3/2) = 1
    const wren = hero('wren', 3, 4);
    const e = ember('e', 5, 4);
    const s = arena([wren, e]);
    const r = resolveAction(s, 'e', { type: 'ability', abilityId: 'cinder-spit', target: wren }, scriptedRng([20, 1])); // 20+3 >= 12
    expect(r.targets[0].outcome).toBe('saved');
    expect(r.targets[0].damage).toBe(1);
    // Passing a weak condition shortens it: Burning 2 -> 1
    expect(wren.conditions).toEqual([{ id: 'burning', turns: 1, magnitude: 2 }]);
  });
  it('holy ground adds +1 Resilience to the save', () => {
    const g = gloom('g', 6, 4);
    const s = arena([hero('wren', 3, 4), g], 12, 9, { '6,4': 'holy' });
    const r = resolveAction(s, 'wren', lance(g), scriptedRng([11, 2])); // 11 +1 +1 = 13
    expect(r.targets[0].outcome).toBe('saved');
    expect(r.targets[0].roll?.modifier).toBe(2);
    expect(r.targets[0].roll?.text).toContain('land');
  });
  it('forest does not help a save (Defense only)', () => {
    const g = gloom('g', 6, 4);
    const s = arena([hero('wren', 3, 4), g], 12, 9, { '6,4': 'forest' });
    const r = resolveAction(s, 'wren', lance(g), scriptedRng([11, 2]));
    expect(r.targets[0].outcome).toBe('fail');
  });
});

describe('strong conditions (Held)', () => {
  afterEach(() => {
    delete campaign().abilities['test-hold'];
  });
  const addHold = () => {
    campaign().abilities['test-hold'] = {
      id: 'test-hold',
      name: 'Hold',
      verb: 'debuff',
      shape: 'single',
      range: 3,
      cost: 0,
      roll: 'save',
      target: 'enemy',
      condition: { id: 'held', turns: 1 },
      gates: {},
      afterUse: { userGains: [], userLoses: [] },
      friendlyFire: 'enemies',
      fx: 'bolt',
      description: 'test',
    };
  };
  it('a passed save cancels Held entirely; a failed one applies it', () => {
    addHold();
    const wren = hero('wren', 3, 4, { abilities: ['test-hold'] });
    const g = gloom('g', 5, 4);
    const s = arena([wren, g]);
    const pass = resolveAction(s, 'wren', { type: 'ability', abilityId: 'test-hold', target: g }, scriptedRng([15]));
    expect(pass.targets[0].outcome).toBe('saved');
    expect(g.conditions).toHaveLength(0);
    expect(pass.targets[0].conditionsCancelled).toContain('held');

    const s2 = arena([hero('wren', 3, 4, { abilities: ['test-hold'] }), gloom('g', 5, 4)]);
    const fail = resolveAction(s2, 'wren', { type: 'ability', abilityId: 'test-hold', target: s2.units[1] }, scriptedRng([1]));
    expect(fail.targets[0].outcome).toBe('fail');
    expect(s2.units[1].conditions).toEqual([{ id: 'held', turns: 1, magnitude: 0 }]);
  });
  it('a Held unit loses its turn', () => {
    const wren = hero('wren', 3, 4);
    const g = gloom('g', 8, 4);
    const s = arena([wren, g]);
    applyCondition(g, 'held', 1, false);
    // initiative: gloom rolls high but is Held
    const rng = scriptedRng([5, 20]); // units order: wren, g
    const t1 = startNextTurn(s, rng);
    expect(t1.unitId).toBe('wren');
    const t2 = startNextTurn(s, scriptedRng([5, 20]));
    expect(t2.events.some((e) => e.type === 'held' && e.unitId === 'g')).toBe(false);
    // the gloom (higher total) would have gone first: it was skipped before wren's turn
    expect(t1.events.some((e) => e.type === 'held' && e.unitId === 'g')).toBe(true);
    expect(g.conditions).toHaveLength(0); // ticked off after the skipped turn
    expect(t2.newRound).toBe(true);
  });
});

describe('conditions over time', () => {
  it('Burning hits at turn start for 2 and lasts exactly 2 of the unit\'s turns', () => {
    const wren = hero('wren', 3, 4);
    const g = gloom('g', 9, 8);
    const s = arena([wren, g]);
    applyCondition(wren, 'burning', 2, false);
    const rolls = [20, 1, 20, 1, 20, 1]; // wren always first
    const rng = scriptedRng(rolls);
    const t1 = startNextTurn(s, rng);
    expect(t1.unitId).toBe('wren');
    const burn1 = t1.events.find((e) => e.type === 'dot');
    expect(burn1).toMatchObject({ damage: 2, hpBefore: 26, hpAfter: 24 });
    const t2 = startNextTurn(s, rng); // gloom; wren's turn ends: burning 2 -> 1
    expect(t2.unitId).toBe('g');
    expect(wren.conditions).toEqual([{ id: 'burning', turns: 1, magnitude: 2 }]);
    const t3 = startNextTurn(s, rng); // round 2, wren burns again
    expect(t3.unitId).toBe('wren');
    expect(t3.events.find((e) => e.type === 'dot')).toMatchObject({ damage: 2, hpAfter: 22 });
    const t4 = startNextTurn(s, rng); // wren's 2nd turn ends: expires
    expect(t4.events.some((e) => e.type === 'expired' && e.conditionId === 'burning')).toBe(true);
    expect(wren.conditions).toHaveLength(0);
    const t5 = startNextTurn(s, rng);
    expect(t5.unitId).toBe('wren');
    expect(t5.events.some((e) => e.type === 'dot')).toBe(false);
  });
  it('Burning can knock a unit out and ends the battle if it was the last enemy', () => {
    const wren = hero('wren', 3, 4);
    const g = gloom('g', 9, 8, { hp: 2 });
    const s = arena([wren, g]);
    applyCondition(g, 'burning', 2, false);
    s.contributors.g = ['wren'];
    const t = startNextTurn(s, scriptedRng([1, 20])); // gloom first
    expect(t.events.find((e) => e.type === 'dot')).toMatchObject({ knockedOut: true });
    expect(t.outcome).toBe('victory');
    expect(t.unitId).toBeNull();
  });
  it('a buff cast on your own turn does not lose a tick that same turn (Guard lasts two full turns)', () => {
    const wren = hero('wren', 3, 4);
    const s = arena([wren, gloom('g', 9, 8)]);
    startNextTurn(s, scriptedRng([20, 1]));
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'guard' }, scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(wren.conditions[0]).toMatchObject({ id: 'guarded', turns: 2 });
    endTurn(s);
    expect(wren.conditions[0]).toMatchObject({ id: 'guarded', turns: 2 });
    startNextTurn(s, scriptedRng([])); // g's turn
    startNextTurn(s, scriptedRng([20, 1])); // round 2: wren again
    endTurn(s);
    expect(wren.conditions[0]).toMatchObject({ id: 'guarded', turns: 1 });
  });
});

describe('initiative', () => {
  it('re-rolls every round and orders by d20 + Speed', () => {
    const s = arena([hero('wren', 1, 1), gloom('g', 9, 8)]);
    const a = startNextTurn(s, scriptedRng([10, 15]));
    expect(a.initiative?.map((e) => e.unitId)).toEqual(['g', 'wren']); // 16 vs 12
    expect(a.initiative?.[1].text).toBe('d20 10 +2 = 12');
    expect(a.unitId).toBe('g');
    startNextTurn(s, scriptedRng([]));
    const b = startNextTurn(s, scriptedRng([20, 1])); // new round
    expect(b.round).toBe(2);
    expect(b.initiative?.map((e) => e.unitId)).toEqual(['wren', 'g']);
  });
  it('ties go to higher Speed, then to heroes', () => {
    // gloom speed 1, wren speed 2, ember speed 2 (enemy)
    const s = arena([hero('wren', 1, 1), gloom('g', 9, 8), ember('e', 9, 7)]);
    // wren 10+2 = 12, g 11+1 = 12, e 10+2 = 12 -> speed 2 first (hero wren, then enemy e), then g
    const t = startNextTurn(s, scriptedRng([10, 11, 10]));
    expect(t.initiative?.map((e) => e.unitId)).toEqual(['wren', 'e', 'g']);
  });
  it('a double turn is possible: last this round, first the next', () => {
    const s = arena([hero('wren', 1, 1), gloom('g', 9, 8)]);
    startNextTurn(s, scriptedRng([1, 20])); // g first, wren last
    const second = startNextTurn(s, scriptedRng([]));
    expect(second.unitId).toBe('wren');
    const third = startNextTurn(s, scriptedRng([20, 1])); // round 2: wren first again
    expect(third.unitId).toBe('wren');
  });
});

describe('Flame Cross friendly fire', () => {
  it('previews the cross and includes allies and the caster, not just enemies', () => {
    const wren = hero('wren', 3, 3);
    const lyra = hero('lyra', 4, 4);
    const g = gloom('g', 5, 3);
    const far = gloom('far', 9, 7);
    const s = arena([wren, lyra, g, far]);
    const p = previewAbility(s, 'wren', 'flame-cross', { x: 4, y: 3 });
    expect(p.valid).toBe(true);
    expect(p.tiles).toHaveLength(5);
    expect(p.unitIds.sort()).toEqual(['g', 'lyra', 'wren']);
    expect(p.allyIds.sort()).toEqual(['lyra', 'wren']);
    expect(p.enemyIds).toEqual(['g']);
    // aimed further out it only catches the enemy
    const clean = previewAbility(s, 'wren', 'flame-cross', { x: 6, y: 3 });
    expect(clean.unitIds).toEqual(['g']);
    // out of range is invalid (range 3)
    expect(previewAbility(s, 'wren', 'flame-cross', { x: 7, y: 3 }).valid).toBe(false);
  });
  it('actually burns allies and flags them as friendly fire', () => {
    const wren = hero('wren', 3, 3);
    const lyra = hero('lyra', 4, 4);
    const g = gloom('g', 5, 3);
    const s = arena([wren, lyra, g]);
    // order: wren? preview sorts by distance to aim (4,3): wren 1, g 1, lyra 1 -> ties by id: g, lyra, wren
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'flame-cross', target: { x: 4, y: 3 } }, scriptedRng([1, 2, 1, 2, 1, 2]));
    expect(r.targets.map((t) => t.unitId)).toEqual(['g', 'lyra', 'wren']);
    expect(r.targets.find((t) => t.unitId === 'lyra')?.friendlyFire).toBe(true);
    expect(r.targets.find((t) => t.unitId === 'g')?.friendlyFire).toBe(false);
    expect(lyra.hp).toBeLessThan(26);
    expect(wren.hp).toBeLessThan(26);
    // Frost Lance spares allies
    const lanceAllies = previewAbility(s, 'wren', 'frost-lance', { x: 5, y: 3 });
    expect(lanceAllies.unitIds).toEqual(['g']);
  });
  it('an area action earns once for the action, with MP on top, never over the cap; friendly fire earns nothing', () => {
    const wren = hero('wren', 3, 3);
    const lyra = hero('lyra', 4, 4);
    const g1 = gloom('g1', 5, 3, { level: 3 });
    const g2 = gloom('g2', 4, 2, { level: 3 });
    const s = arena([wren, lyra, g1, g2]);
    // both foes fail their saves (nat 1): the action works (5), Flame Cross costs 5 MP (+10), and the cap is 10
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'flame-cross', target: { x: 4, y: 3 } }, scriptedRng([1, 2, 1, 2, 1, 2, 1, 2]));
    expect(r.xp.map((x) => [x.unitId, x.amount, x.label])).toEqual([['wren', 5, 'hit'], ['wren', 5, 'MP']]);
    expect(r.targets.some((t) => t.friendlyFire)).toBe(true);
  });
});

describe('resolveAction bookkeeping', () => {
  it('rejects illegal actions without changing anything', () => {
    const wren = hero('wren', 3, 4);
    const g = gloom('g', 8, 4);
    const s = arena([wren, g]);
    const far = resolveAction(s, 'wren', blade(g), scriptedRng([]));
    expect(far.ok).toBe(false);
    expect(far.error).toMatch(/range/);
    wren.mana = 1;
    const broke = resolveAction(s, 'wren', lance({ x: 7, y: 4 }), scriptedRng([]));
    expect(broke.ok).toBe(false);
    expect(broke.error).toMatch(/Mana/);
    expect(wren.mana).toBe(1);
  });
  it('enforces one action per turn and the turn owner', () => {
    const s = arena([hero('wren', 3, 4), gloom('g', 4, 4)]);
    startNextTurn(s, scriptedRng([20, 1]));
    expect(resolveAction(s, 'g', { type: 'wait' }, scriptedRng([])).ok).toBe(false);
    expect(resolveAction(s, 'wren', blade({ x: 4, y: 4 }), scriptedRng([2])).ok).toBe(true);
    const again = resolveAction(s, 'wren', blade({ x: 4, y: 4 }), scriptedRng([2]));
    expect(again.ok).toBe(false);
    expect(again.error).toMatch(/already acted/);
  });
  it('validTargets lists legal aim tiles', () => {
    const s = arena([hero('wren', 3, 4), gloom('g', 4, 4), gloom('h', 7, 4)]);
    expect(validTargets(s, 'wren', 'blade')).toEqual([{ x: 4, y: 4 }]);
    const lanceTargets = validTargets(s, 'wren', 'frost-lance');
    expect(lanceTargets).toHaveLength(2);
    expect(validTargets(s, 'wren', 'flame-cross').length).toBeGreaterThan(10);
  });
  it('knocking out the last enemy ends the battle at once with a victory', () => {
    const g = gloom('g', 4, 4, { hp: 1 });
    const s = arena([hero('wren', 3, 4), g]);
    const r = resolveAction(s, 'wren', blade(g), scriptedRng([15, 8]));
    expect(r.knockedOut).toEqual(['g']);
    expect(r.outcome).toBe('victory');
    expect(s.outcome).toBe('victory');
    expect(g.knockedOut).toBe(true);
    expect(r.summary).toContain('Victory');
    expect(resolveAction(s, 'wren', { type: 'wait' }, scriptedRng([])).ok).toBe(false);
  });
  it('defeat when the last hero goes down', () => {
    const wren = hero('wren', 3, 4, { hp: 1 });
    const s = arena([wren, gloom('g', 4, 4)]);
    const r = resolveAction(s, 'g', { type: 'ability', abilityId: 'claw', target: wren }, scriptedRng([20, 2]));
    expect(wren.knockedOut).toBe(true);
    expect(wren.hp).toBe(0);
    expect(r.outcome).toBe('defeat');
  });
  it('knocked-out units can be healed back up with a Potion', () => {
    const wren = hero('wren', 3, 4);
    const lyra = hero('lyra', 4, 4, { hp: 0, knockedOut: true });
    const s = arena([wren, lyra, gloom('g', 9, 7)]);
    s.bag.potion = 1;
    const r = resolveAction(s, 'wren', { type: 'item', itemId: 'potion', targetId: 'lyra' }, scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(lyra.hp).toBe(10);
    expect(lyra.knockedOut).toBe(false);
    expect(r.targets[0].revived).toBe(true);
    expect(s.bag.potion).toBe(0);
  });
  it('seeded rolls reproduce a whole action exactly', () => {
    const run = () => {
      const g = gloom('g', 4, 4);
      const s = arena([hero('wren', 3, 4), g]);
      return resolveAction(s, 'wren', blade(g), createRng(99)).summary;
    };
    expect(run()).toBe(run());
  });
});

describe('items', () => {
  it('Potion heals 10 on self or an adjacent ally, capped at max HP', () => {
    const wren = hero('wren', 3, 4, { hp: 20 });
    const s = arena([wren, gloom('g', 9, 7)]);
    s.bag.potion = 2;
    const r = resolveAction(s, 'wren', { type: 'item', itemId: 'potion' }, scriptedRng([]));
    expect(r.targets[0].healed).toBe(6);
    expect(wren.hp).toBe(26);
    expect(s.bag.potion).toBe(1);
  });
  it('Ether restores 5 Mana; full resources or no stock is refused and keeps the item', () => {
    const wren = hero('wren', 3, 4, { mana: 4 });
    const s = arena([wren, gloom('g', 9, 7)]);
    s.bag.ether = 1;
    expect(resolveAction(s, 'wren', { type: 'item', itemId: 'ether' }, scriptedRng([])).ok).toBe(true);
    expect(wren.mana).toBe(9);
    expect(resolveAction(s, 'wren', { type: 'item', itemId: 'ether' }, scriptedRng([])).ok).toBe(false); // none left
    s.bag.potion = 1;
    const full = resolveAction(s, 'wren', { type: 'item', itemId: 'potion' }, scriptedRng([]));
    expect(full.ok).toBe(false);
    expect(s.bag.potion).toBe(1);
  });
  it('only adjacent allies', () => {
    const s = arena([hero('wren', 3, 4), hero('lyra', 6, 4, { hp: 5 }), gloom('g', 9, 7)]);
    s.bag.potion = 1;
    expect(resolveAction(s, 'wren', { type: 'item', itemId: 'potion', targetId: 'lyra' }, scriptedRng([])).ok).toBe(false);
  });
});

describe('dice data', () => {
  it('Blade scales like a cantrip and never shrinks', () => {
    const avg = (lvl: number) => {
      const d = abilityDamage(getAbility('blade'), lvl);
      return d.fixed + (d.count * (d.sides + 1)) / 2;
    };
    expect(abilityDamage(getAbility('blade'), 3)).toEqual(dice('1d8'));
    for (let l = 2; l <= 7; l++) expect(avg(l)).toBeGreaterThanOrEqual(avg(l - 1));
    expect(avg(7)).toBeGreaterThan(avg(1));
  });
});
