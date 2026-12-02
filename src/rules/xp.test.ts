/**
 * XP and levelling as D-207 and systems-spec 1 say: what an action earns, the cap, the kill bonus, the party moving together (D-249),
 * no XP from far-below foes, and levels paid out after the battle (D-208). Run on the slice test campaign.
 */
import { afterEach, describe, expect, it } from 'vitest';
import { tuning } from '../campaign';
import { useSliceCampaign, withTuning } from '../campaign/testing';
import { concludeBattle, isAhead, resolveAction, scriptedRng } from './index';
import { arena, boss, floatRng, gloom, hero } from './testkit';
import type { Action } from './types';

afterEach(() => void useSliceCampaign());

const blade = (t: { x: number; y: number }): Action => ({ type: 'ability', abilityId: 'blade', target: t });
const label = (r: { xp: { unitId: string; amount: number; label: string }[] }, id = 'wren') => r.xp.filter((x) => x.unitId === id).map((x) => `+${x.amount} ${x.label}`);

describe('what one action earns', () => {
  it('a hit earns 5, a miss earns 3, and a crit earns no more than a hit', () => {
    const run = (roll: number) => {
      const g = gloom('g', 4, 4, { hp: 60, maxHp: 60 });
      return resolveAction(arena([hero('wren', 3, 4), g]), 'wren', blade(g), scriptedRng([roll, 2]));
    };
    expect(label(run(15))).toEqual(['+5 hit']);
    expect(label(run(20))).toEqual(['+5 hit']);
    expect(label(run(2))).toEqual(['+3 miss']);
  });

  it('a spell earns 5 on a failed save and 3 when resisted, plus 2 per MP spent either way, up to 10', () => {
    const lance = (roll: number) => {
      const g = gloom('g', 7, 4, { hp: 60, maxHp: 60 });
      return resolveAction(arena([hero('wren', 3, 4), g]), 'wren', { type: 'ability', abilityId: 'frost-lance', target: g }, scriptedRng([roll, 2]));
    };
    expect(label(lance(1))).toEqual(['+5 hit', '+5 MP']); // 5 + 6 = 11: the cap trims the MP bonus to 5
    expect(label(lance(20))).toEqual(['+3 resisted', '+6 MP']); // 3 + 6 = 9
  });

  it('an area ability earns 3 for every extra target it affects, and the cap trims the area bonus first', () => {
    withTuning({ xp: { ...tuning().xp, action: { ...tuning().xp.action, perPoint: 0 } } });
    const go = (n: number) => {
      const foes = [gloom('a', 5, 3), gloom('b', 4, 2), gloom('d', 4, 4)].slice(0, n);
      const s = arena([hero('wren', 3, 3, { mana: 20, maxMana: 20, abilities: ['flame-cross'] }), ...foes]);
      const dice = foes.flatMap(() => [1, 2]);
      return resolveAction(s, 'wren', { type: 'ability', abilityId: 'flame-cross', target: { x: 4, y: 3 } }, scriptedRng(dice));
    };
    expect(label(go(1))).toEqual(['+5 hit']); // one foe in the cross: no extra target
    expect(label(go(2))).toEqual(['+5 hit', '+3 area']);
    expect(label(go(3))).toEqual(['+5 hit', '+5 area']); // 5 + 3x2 = 11, capped
  });

  it('an action that did nothing earns nothing: a heal on a hero at full HP is refused, a buff that does not take pays nothing', () => {
    const w = hero('wren', 3, 4, { abilities: ['guard'] });
    const s = arena([w, gloom('g', 9, 8)]);
    const first = resolveAction(s, 'wren', { type: 'ability', abilityId: 'guard' }, scriptedRng([]));
    expect(label(first)).toEqual(['+5 buff', '+4 MP']);
    const again = resolveAction(s, 'wren', { type: 'ability', abilityId: 'guard' }, scriptedRng([]));
    expect(again.xp).toEqual([]);
  });

  it('a healing potion is a heal that works: 5, no MP', () => {
    const w = hero('wren', 3, 4, { hp: 10 });
    const s = arena([w, gloom('g', 9, 8)]);
    s.bag.potion = 1;
    const r = resolveAction(s, 'wren', { type: 'item', itemId: 'potion' }, scriptedRng([]));
    expect(label(r)).toEqual(['+5 heal']);
  });

  it('a hero never earns from friendly fire', () => {
    const wren = hero('wren', 3, 3, { abilities: ['flame-cross'] });
    const lyra = hero('lyra', 4, 3);
    const g = gloom('g', 5, 3, { hp: 60, maxHp: 60 });
    const r = resolveAction(arena([wren, lyra, g]), 'wren', { type: 'ability', abilityId: 'flame-cross', target: { x: 4, y: 3 } }, scriptedRng([1, 2, 1, 2, 1, 2]));
    expect(r.xp.every((x) => x.unitId === 'wren')).toBe(true);
  });

  it('enemies earn no XP', () => {
    const e = gloom('g', 4, 4);
    const r = resolveAction(arena([hero('wren', 3, 4), e]), 'g', { type: 'ability', abilityId: 'claw', target: { x: 3, y: 4 } }, scriptedRng([15, 2]));
    expect(r.xp).toEqual([]);
  });
});

describe('the kill bonus', () => {
  it('every hero who helped earns 5, not split, and the final blow earns nothing extra', () => {
    const wren = hero('wren', 3, 4, { level: 2 });
    const lyra = hero('lyra', 5, 4, { level: 2 });
    const g = gloom('g', 4, 4, { hp: 5 });
    const s = arena([wren, lyra, g]);
    resolveAction(s, 'wren', blade(g), scriptedRng([15, 3]));
    const r = resolveAction(s, 'lyra', blade(g), scriptedRng([15, 4]));
    expect(r.knockedOut).toEqual(['g']);
    expect(label(r, 'lyra')).toEqual(['+5 hit', '+5 kill']);
    expect(r.xp.filter((x) => x.reason === 'kill').map((k) => [k.unitId, k.amount])).toEqual([['wren', 5], ['lyra', 5]]);
  });

  it('a boss pays 20', () => {
    const b = boss('b', 4, 4, { hp: 1 });
    const r = resolveAction(arena([hero('wren', 3, 4), b]), 'wren', blade(b), scriptedRng([15, 2]));
    expect(r.xp.find((x) => x.reason === 'kill')).toMatchObject({ amount: 20, label: 'kill' });
  });

  it('a debuff counts as helping even with no damage', () => {
    const wren = hero('wren', 3, 4, { level: 2 });
    const lyra = hero('lyra', 5, 4, { level: 2 });
    const g = gloom('g', 4, 4, { hp: 12 });
    const s = arena([wren, lyra, g]);
    resolveAction(s, 'wren', { type: 'ability', abilityId: 'frost-lance', target: g }, scriptedRng([1, 1]));
    g.hp = 1;
    const r = resolveAction(s, 'lyra', blade(g), scriptedRng([15, 2]));
    expect(r.xp.filter((x) => x.reason === 'kill').map((k) => k.unitId).sort()).toEqual(['lyra', 'wren']);
  });

  it('healing a hero who helped, this round, makes you a helper; an earlier round does not', () => {
    const run = (healRound: number) => {
      const wren = hero('wren', 3, 4, { level: 2, hp: 10 });
      const lyra = hero('lyra', 3, 5, { level: 2 });
      const g = gloom('g', 4, 4, { hp: 3 });
      const s = arena([wren, lyra, g]);
      s.bag.potion = 1;
      s.round = healRound;
      resolveAction(s, 'lyra', { type: 'item', itemId: 'potion', targetId: 'wren' }, scriptedRng([]));
      s.round = 2;
      return resolveAction(s, 'wren', blade(g), scriptedRng([15, 4]));
    };
    expect(run(2).xp.filter((x) => x.reason === 'kill').map((k) => k.unitId).sort()).toEqual(['lyra', 'wren']);
    expect(run(1).xp.filter((x) => x.reason === 'kill').map((k) => k.unitId)).toEqual(['wren']);
  });
});

describe('the party moves together, in steps (D-249)', () => {
  it('less than half a level ahead earns in full and is not marked (the playtest: 73 to the lowest hero\'s 50 at level 2)', () => {
    const low = hero('lyra', 3, 5, { level: 2, xp: 50 });
    const ahead = hero('wren', 3, 4, { level: 2, xp: 73 });
    const g = gloom('g', 4, 4, { hp: 60, maxHp: 60 });
    const s = arena([low, ahead, g]);
    expect(isAhead(s, ahead)).toBe(false);
    expect(label(resolveAction(s, 'wren', blade(g), scriptedRng([15, 2])), 'wren')).toEqual(['+5 hit']);
  });

  it('a hero level with the lowest earns in full; half a level ahead earns half, and its line is marked', () => {
    const low = hero('lyra', 3, 5, { level: 2, xp: 30 });
    const ahead = hero('wren', 3, 4, { level: 2, xp: 80 }); // half a level ahead of Lyra
    const g = gloom('g', 4, 4, { hp: 60, maxHp: 60 });
    const s = arena([low, ahead, g]);
    const r = resolveAction(s, 'wren', blade(g), scriptedRng([15, 2]));
    expect(isAhead(s, ahead)).toBe(true);
    expect(r.xp.filter((a) => a.unitId === 'wren').map((a) => [a.amount, !!a.ahead])).toEqual([[3, true]]); // 5 x 0.5, rounded up
    const g2 = gloom('g2', 4, 5, { hp: 60, maxHp: 60 });
    s.units.push(g2);
    expect(label(resolveAction(s, 'lyra', blade(g2), scriptedRng([15, 2])), 'lyra')).toEqual(['+5 hit']); // the lowest hero in full
  });

  it('a full level ahead earns nothing, kill bonus included', () => {
    const r = resolveAction(arena([hero('lyra', 1, 1, { level: 2 }), hero('wren', 3, 4, { level: 3 }), gloom('g', 4, 4, { hp: 1 })]), 'wren', blade({ x: 4, y: 4 }), scriptedRng([15, 4]));
    expect(r.knockedOut).toEqual(['g']);
    expect(r.xp.filter((a) => a.unitId === 'wren')).toEqual([]);
  });

  it('no award carries a hero past a full level ahead: the bound holds however much it earns', () => {
    const low = hero('lyra', 1, 1, { level: 2, xp: 0 });
    const ahead = hero('wren', 3, 4, { level: 2, xp: 98 }); // 0.98 ahead: room for 2 more XP only
    const s = arena([low, ahead, gloom('g', 4, 4, { hp: 1 })]);
    const r = resolveAction(s, 'wren', blade({ x: 4, y: 4 }), scriptedRng([15, 4]));
    expect(r.xp.filter((a) => a.unitId === 'wren').reduce((n, a) => n + a.amount, 0)).toBeLessThanOrEqual(2);
    expect(ahead.xp).toBeLessThanOrEqual(100);
  });

  it('never at level 1: a level-1 hero earns in full however far ahead, and is not marked', () => {
    const low = hero('lyra', 3, 5, { level: 1, xp: 0 });
    const ahead = hero('wren', 3, 4, { level: 1, xp: 48 }); // 0.96 of a level ahead
    const s = arena([low, ahead, gloom('g', 4, 4, { hp: 1 })]);
    expect(isAhead(s, ahead)).toBe(false);
    expect(label(resolveAction(s, 'wren', blade({ x: 4, y: 4 }), scriptedRng([15, 4])), 'wren')).toEqual(['+5 hit', '+5 kill']);
  });

  it('an even party earns in full, and the lowest hero always does', () => {
    const even = resolveAction(arena([hero('wren', 1, 1, { level: 3 }), hero('lyra', 3, 5, { level: 3 }), gloom('g', 4, 5, { hp: 1 })]), 'lyra', blade({ x: 4, y: 5 }), scriptedRng([15, 2]));
    expect(label(even, 'lyra')).toEqual(['+5 hit', '+5 kill']);
  });
});

describe('levels come after the battle (D-208)', () => {
  it('XP shows live past the cost of a level, and nobody levels until concludeBattle', () => {
    const wren = hero('wren', 3, 4, { level: 1, xp: 48, hp: 5 });
    const g = gloom('g', 4, 4, { hp: 60, maxHp: 60, level: 1 });
    const s = arena([wren, g]);
    const r = resolveAction(s, 'wren', blade(g), scriptedRng([15, 2]));
    expect(r.levelUps).toEqual([]);
    expect([wren.level, wren.xp, wren.hp]).toEqual([1, 53, 5]);
    g.hp = 0;
    g.knockedOut = true;
    s.outcome = 'victory';
    const c = concludeBattle(s, floatRng(0.99));
    expect(c.levelUps).toHaveLength(1);
    expect(c.heroes[0]).toMatchObject({ level: 2, xp: 3, hp: c.heroes[0].maxHp });
  });
});
