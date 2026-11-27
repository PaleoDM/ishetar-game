import { describe, expect, it } from 'vitest';
import { getEncounter, getHero, levelGapMultiplier } from '../campaign';
import type { HeroProgress } from './types';
import { applyDrops, concludeBattle, createBattle, createHeroUnit, grantXp, heroProgressFromUnit, newHeroProgress, resolveAction, rollDrops, scriptedRng, startNextTurn } from './index';
import { arena, floatRng, gloom, hero } from './testkit';

describe('level gap table (D-051)', () => {
  it('matches the multipliers', () => {
    const m = (h: number, e: number) => levelGapMultiplier(h, e);
    expect([m(1, 3), m(1, 4), m(2, 3), m(3, 3), m(4, 3), m(5, 3), m(6, 3), m(9, 3)]).toEqual([1.5, 1.5, 1.25, 1, 0.5, 0.2, 0, 0]);
  });
  it('scales action XP: a hit at 1 level above the enemy earns 5 instead of 10', () => {
    const g = gloom('g', 4, 4); // level 2
    const s = arena([hero('wren', 3, 4), g]); // level 3
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 2]));
    expect(r.xp).toEqual([expect.objectContaining({ unitId: 'wren', amount: 5, reason: 'action' })]);
  });
  it('a miss still earns a little, a crit earns more, a hit on an equal-level foe earns the full amount', () => {
    const make = (roll: number, dmg: number[]) => {
      const g = gloom('g', 4, 4, { level: 3 });
      const s = arena([hero('wren', 3, 4), g]);
      return resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([roll, ...dmg])).xp[0].amount;
    };
    expect(make(15, [2])).toBe(10);
    expect(make(20, [2])).toBe(14);
    expect(make(2, [])).toBe(3);
  });
});

describe('kill XP (D-051)', () => {
  it('splits evenly among contributors and the last hit earns no extra', () => {
    const wren = hero('wren', 3, 4, { level: 2 });
    const lyra = hero('lyra', 5, 4, { level: 2 });
    const g = gloom('g', 4, 4, { hp: 5 });
    const s = arena([wren, lyra, g]);
    resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 3]));
    expect(g.hp).toBe(2);
    const r = resolveAction(s, 'lyra', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 4]));
    expect(r.knockedOut).toEqual(['g']);
    const kills = r.xp.filter((x) => x.reason === 'kill');
    expect(kills.map((k) => [k.unitId, k.amount]).sort()).toEqual([['lyra', 15], ['wren', 15]]);
  });
  it('a debuff counts as contributing even with no damage dealt to the final blow', () => {
    // wren only slows it (lance), lyra finishes it
    const wren = hero('wren', 3, 4, { level: 2 });
    const lyra = hero('lyra', 5, 4, { level: 2 });
    const g = gloom('g', 4, 4, { hp: 12 });
    const s = arena([wren, lyra, g]);
    resolveAction(s, 'wren', { type: 'ability', abilityId: 'frost-lance', target: g }, scriptedRng([1, 1])); // fail, 5 dmg
    g.hp = 1;
    const r = resolveAction(s, 'lyra', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 2]));
    expect(r.xp.filter((x) => x.reason === 'kill')).toHaveLength(2);
  });
  it('buff/heal assist: healing a contributor this round makes you a contributor on the kill', () => {
    const wren = hero('wren', 3, 4, { level: 2 });
    const lyra = hero('lyra', 3, 5, { level: 2, hp: 10 });
    const g = gloom('g', 4, 4, { hp: 1 });
    const s = arena([wren, lyra, g]);
    s.bag.potion = 1;
    s.round = 1;
    const heal = resolveAction(s, 'lyra', { type: 'item', itemId: 'potion', targetId: 'wren' }, scriptedRng([]));
    expect(heal.ok).toBe(false); // Wren is at full HP: nothing to heal, no assist is recorded
    wren.hp = 20;
    const ok = resolveAction(s, 'lyra', { type: 'item', itemId: 'potion', targetId: 'wren' }, scriptedRng([]));
    expect(ok.ok).toBe(true);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 4]));
    const kills = r.xp.filter((x) => x.reason === 'kill');
    expect(kills.map((k) => k.unitId).sort()).toEqual(['lyra', 'wren']);
    expect(kills.every((k) => k.amount === 15)).toBe(true);
  });
  it('an assist from an earlier round does not count', () => {
    const wren = hero('wren', 3, 4, { level: 2, hp: 20 });
    const lyra = hero('lyra', 3, 5, { level: 2 });
    const g = gloom('g', 4, 4, { hp: 1 });
    const s = arena([wren, lyra, g]);
    s.bag.potion = 1;
    s.round = 1;
    resolveAction(s, 'lyra', { type: 'item', itemId: 'potion', targetId: 'wren' }, scriptedRng([]));
    s.round = 2;
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 4]));
    expect(r.xp.filter((x) => x.reason === 'kill').map((k) => k.unitId)).toEqual(['wren']);
    expect(r.xp.find((x) => x.reason === 'kill')?.amount).toBe(30);
  });
  it('kill bonus is level-gap scaled per hero', () => {
    const wren = hero('wren', 3, 4, { level: 4 }); // 2 above the level-2 gloomling: x0.2
    const g = gloom('g', 4, 4, { hp: 1 });
    const s = arena([wren, g]);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 4]));
    expect(r.xp.find((x) => x.reason === 'kill')?.amount).toBe(6);
  });
  it('outleveling enemies by 3+ earns nothing', () => {
    const wren = hero('wren', 3, 4, { level: 5 });
    const g = gloom('g', 4, 4, { hp: 1 });
    const s = arena([wren, g]);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 4]));
    expect(r.xp.reduce((n, x) => n + x.amount, 0)).toBe(0);
  });
});

describe('level-up (D-052)', () => {
  it('applies the growth table and ADDS the max increases without refilling', () => {
    const progress: HeroProgress = { ...newHeroProgress('wren', 3), hp: 10, mana: 2, xp: 95 };
    const u = createHeroUnit(progress, { x: 0, y: 0 });
    const ups = grantXp(u, 10);
    expect(ups).toHaveLength(1);
    expect(ups[0]).toMatchObject({ from: 3, to: 4 });
    expect(u.level).toBe(4);
    expect(u.xp).toBe(5);
    expect(u.maxHp).toBe(30); // table: 26 -> 30
    expect(u.hp).toBe(14); // 10 + 4, not a refill to 30
    expect(u.maxMana).toBe(14);
    expect(u.mana).toBe(4);
    expect(u.speed).toBe(3);
    expect(u.magic).toBe(14);
    expect(ups[0].gains).toMatchObject({ maxHp: 4, maxMana: 2, attack: 0, speed: 1 });
  });
  it('handles several levels at once and stops at the level cap', () => {
    const u = createHeroUnit(newHeroProgress('wren', 3), { x: 0, y: 0 });
    const ups = grantXp(u, 250);
    expect(ups.map((x) => x.to)).toEqual([4, 5]);
    expect(u.level).toBe(5);
    expect(u.xp).toBe(50);
    grantXp(u, 100000);
    expect(u.level).toBe(getHero('wren').growth.length);
    expect(u.xp).toBe(0);
    expect(grantXp(u, 50)).toEqual([]);
  });
  it('a knocked-out hero levels without being revived', () => {
    const u = createHeroUnit({ ...newHeroProgress('wren', 3), hp: 0, knockedOut: true }, { x: 0, y: 0 });
    grantXp(u, 100);
    expect(u.level).toBe(4);
    expect(u.hp).toBe(0);
    expect(u.knockedOut).toBe(true);
  });
  it('the growth table never shrinks a stat and level 3 is the README sheet', () => {
    const g = getHero('wren').growth;
    expect(g).toHaveLength(7);
    for (let i = 1; i < g.length; i++) for (const k of Object.keys(g[i]) as (keyof (typeof g)[0])[]) expect(g[i][k]).toBeGreaterThanOrEqual(g[i - 1][k]);
    expect(g[2]).toEqual({ maxHp: 26, maxMana: 12, attack: 5, defense: 14, magic: 13, resilience: 3, speed: 2 });
  });
  it('learnset: Wren has all four abilities at level 3, Blade first', () => {
    const u = createHeroUnit(newHeroProgress('wren', 3), { x: 0, y: 0 });
    expect(u.abilities).toEqual(['blade', 'frost-lance', 'guard', 'flame-cross']);
    expect(createHeroUnit(newHeroProgress('wren', 1), { x: 0, y: 0 }).abilities).toEqual(['blade', 'frost-lance']);
  });
  it('level-ups during a fight are reported and bump the unit', () => {
    const wren = hero('wren', 3, 4, { level: 2, xp: 95, hp: 20 });
    const g = gloom('g', 4, 4, { hp: 1 });
    const s = arena([wren, g]);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 4]));
    expect(r.levelUps[0]).toMatchObject({ unitId: 'wren', from: 2, to: 3, learned: ['flame-cross'] });
    expect(r.summary).toContain('reached level 3');
    expect(wren.level).toBe(3);
    expect(wren.hp).toBe(23); // +3, no refill
  });
});

describe('session round trip', () => {
  it('starts a unit from HeroProgress and writes it back', () => {
    const p: HeroProgress = { id: 'wren', level: 3, xp: 40, hp: 17, maxHp: 26, mana: 5, maxMana: 12, conditions: [{ id: 'burning', turns: 1, magnitude: 2 }], knockedOut: false, equipped: [], gear: null, rune: null };
    const u = createHeroUnit(p, { x: 2, y: 2 });
    expect(u).toMatchObject({ hp: 17, mana: 5, xp: 40, attack: 5, defense: 14, magic: 13, resilience: 3, speed: 2, moveType: 'foot' });
    expect(heroProgressFromUnit(u)).toEqual(p);
    const ko = createHeroUnit({ ...p, hp: 0, knockedOut: true }, { x: 0, y: 0 });
    expect(ko.knockedOut).toBe(true);
  });
  it('createBattle builds the ridge from session state', () => {
    const p = newHeroProgress('wren', 3);
    const s = createBattle('ridge', p, { potion: 2, ether: 1 });
    expect(s.units.map((u) => u.id)).toEqual(['wren', 'gloomling-1', 'emberling-1']);
    expect(s.units[0]).toMatchObject({ x: getEncounter('ridge').heroStarts[0].x, y: getEncounter('ridge').heroStarts[0].y });
    expect(s.bag).toEqual({ potion: 2, ether: 1 });
    expect(s.units.filter((u) => u.side === 'enemy').every((u) => !u.ai.awake)).toBe(true);
    expect(s.round).toBe(0);
    const t = startNextTurn(s, scriptedRng([10, 10, 10]));
    expect(t.round).toBe(1);
    expect(t.unitId).not.toBeNull();
  });
});

describe('drops (D-053)', () => {
  const won = (heroLevel = 3) => {
    const s = arena([hero('wren', 1, 1, { level: heroLevel }), gloom('g', 4, 4, { knockedOut: true, hp: 0 }), gloom('h', 5, 5, { knockedOut: true, hp: 0 })]);
    s.outcome = 'victory';
    return s;
  };
  it('always drops at least one item, flagged as guaranteed when chance failed', () => {
    for (const lvl of [1, 2, 3, 4]) {
      const roll = rollDrops(won(lvl), floatRng(0.999));
      expect(roll.drops.length, `hero level ${lvl}`).toBeGreaterThanOrEqual(1);
    }
    const roll = rollDrops(won(3), floatRng(0.999));
    expect(roll.drops[0].guaranteed).toBe(true);
  });
  it('a lucky roll drops from each enemy', () => {
    const roll = rollDrops(won(2), floatRng(0));
    expect(roll.drops).toHaveLength(2);
    expect(roll.drops.every((d) => !d.guaranteed)).toBe(true);
    expect(roll.nextBattleBonus).toBe(0);
  });
  it('a single-drop battle raises the next battle chance', () => {
    const one = rollDrops(won(3), floatRng(0.999));
    expect(one.drops).toHaveLength(1);
    expect(one.nextBattleBonus).toBeGreaterThan(0);
    // chance for a level-3 hero vs level-2 enemy is 0.5 * 0.5 = 0.25; a roll of 0.3 only drops with the bonus
    expect(rollDrops(won(3), floatRng(0.3)).drops.every((d) => d.guaranteed)).toBe(true);
    expect(rollDrops(won(3), floatRng(0.3), one.nextBattleBonus).drops.every((d) => !d.guaranteed)).toBe(true);
  });
  it('farming far-below enemies stops paying (level gap 3+)', () => {
    expect(rollDrops(won(6), floatRng(0)).drops).toHaveLength(0);
  });
  it('concludeBattle writes drops into a copy of the bag and returns hero progress', () => {
    const s = won(2);
    s.bag = { potion: 1 };
    const c = concludeBattle(s, floatRng(0));
    expect(c.outcome).toBe('victory');
    expect(c.drops.length).toBeGreaterThan(0);
    const total = Object.values(c.bag).reduce((a, b) => a + b, 0);
    expect(total).toBe(1 + c.drops.length);
    expect(s.bag).toEqual({ potion: 1 });
    expect(c.heroes[0].id).toBe('wren');
    const bag: Record<string, number> = {};
    applyDrops(bag, [{ itemId: 'ether', fromUnitId: 'g', guaranteed: false }]);
    expect(bag.ether).toBe(1);
  });
});
