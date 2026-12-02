import { describe, expect, it } from 'vitest';
import { getEncounter, getHero } from '../campaign';
import type { HeroProgress } from './types';
import { applyDrops, concludeBattle, createBattle, createHeroUnit, grantXp, heroProgressFromUnit, newHeroProgress, resolveAction, rollDrops, scriptedRng, startNextTurn } from './index';
import { arena, floatRng, gloom, hero } from './testkit';

describe('level-up (D-052, refill D-208)', () => {
  it('applies the growth table and fully refills HP and the pool', () => {
    const progress: HeroProgress = { ...newHeroProgress('wren', 3), hp: 10, mana: 2, xp: 95 };
    const u = createHeroUnit(progress, { x: 0, y: 0 });
    const ups = grantXp(u, 10);
    expect(ups).toHaveLength(1);
    expect(ups[0]).toMatchObject({ from: 3, to: 4 });
    expect(u.level).toBe(4);
    expect(u.xp).toBe(5);
    expect(u.maxHp).toBe(30); // table: 26 -> 30
    expect(u.hp).toBe(30); // D-208: a level-up fully refills (was D-052's 10 + 4)
    expect(u.maxMana).toBe(14);
    expect(u.mana).toBe(14);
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
  it('a fight banks the XP and does not level anyone: the levels come after it (D-208)', () => {
    const wren = hero('wren', 3, 4, { level: 2, xp: 95, hp: 20 });
    const g = gloom('g', 4, 4, { hp: 1 });
    const s = arena([wren, g]);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: g }, scriptedRng([15, 4]));
    expect(r.xp.map((x) => x.label)).toEqual(['hit', 'kill']);
    expect(r.levelUps).toEqual([]);
    expect(r.summary).not.toContain('reached level');
    expect(wren.level).toBe(2);
    expect(wren.xp).toBe(105); // live, and past the 100 a level costs
    expect(wren.hp).toBe(20);
    expect(s.outcome).toBe('victory');
    const c = concludeBattle(s, floatRng(0));
    expect(c.levelUps[0]).toMatchObject({ unitId: 'wren', from: 2, to: 3, learned: ['flame-cross'] });
    expect(wren.level).toBe(3);
    expect(wren.xp).toBe(5);
    expect(wren.hp).toBe(26); // refilled to the level-3 maximum (D-208)
    expect(c.heroes[0]).toMatchObject({ level: 3, xp: 5, hp: 26 });
  });
  it('the first level costs 50 and every later one 100 (D-207)', () => {
    const u = createHeroUnit(newHeroProgress('wren', 1), { x: 0, y: 0 });
    expect(grantXp(u, 49)).toEqual([]);
    expect(grantXp(u, 1).map((x) => x.to)).toEqual([2]);
    expect(u.xp).toBe(0);
    expect(grantXp(u, 99)).toEqual([]);
    expect(grantXp(u, 1).map((x) => x.to)).toEqual([3]);
  });
  it('a defeat pays the levels too: the XP is kept (D-208)', () => {
    const wren = hero('wren', 3, 4, { level: 2, xp: 120 });
    const s = arena([wren, gloom('g', 9, 8)]);
    s.outcome = 'defeat';
    const c = concludeBattle(s, floatRng(0));
    expect(c.levelUps).toHaveLength(1);
    expect(c.heroes[0]).toMatchObject({ level: 3, xp: 20 });
    expect(c.drops).toEqual([]);
  });
});

describe('session round trip', () => {
  it('starts a unit from HeroProgress and writes it back; its conditions end with the battle (D-251)', () => {
    const p: HeroProgress = { id: 'wren', level: 3, xp: 40, hp: 17, maxHp: 26, mana: 5, maxMana: 12, conditions: [{ id: 'burning', turns: 1, magnitude: 2 }], knockedOut: false, equipped: [], gear: null, rune: null };
    const u = createHeroUnit(p, { x: 2, y: 2 });
    expect(u).toMatchObject({ hp: 17, mana: 5, xp: 40, attack: 5, defense: 14, magic: 13, resilience: 3, speed: 2, moveType: 'foot' });
    expect(heroProgressFromUnit(u)).toEqual({ ...p, conditions: [] });
    const ko = createHeroUnit({ ...p, hp: 0, knockedOut: true }, { x: 0, y: 0 });
    expect(ko.knockedOut).toBe(true);
  });
  it('createBattle builds the ridge from session state', () => {
    const p = newHeroProgress('wren', 3);
    const s = createBattle('ridge', p, { potion: 2, ether: 1 });
    expect(s.units.map((u) => u.id)).toEqual(['wren', 'gloomling-1', 'emberling-1']);
    expect(s.units[0]).toMatchObject({ x: getEncounter('ridge').heroStarts[0].x, y: getEncounter('ridge').heroStarts[0].y });
    expect(s.bag).toEqual({ potion: 2, ether: 1 });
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
    // the table's chance is 0.5; a roll of 0.55 only drops with the bonus
    expect(rollDrops(won(3), floatRng(0.55)).drops.every((d) => d.guaranteed)).toBe(true);
    expect(rollDrops(won(3), floatRng(0.55), one.nextBattleBonus).drops.every((d) => !d.guaranteed)).toBe(true);
  });
  it('the party level changes nothing: each enemy keeps its own chance (D-211)', () => {
    expect(rollDrops(won(6), floatRng(0)).drops).toHaveLength(2);
    expect(rollDrops(won(1), floatRng(0.49)).drops).toHaveLength(2);
    expect(rollDrops(won(6), floatRng(0.51)).drops.map((d) => d.guaranteed)).toEqual([true]);
  });
  it('an encounter can set an enemy its own chance, and a sure drop stays sure however the bonus is capped', () => {
    const s = won(3);
    s.units.find((u) => u.id === 'g')!.dropChance = 1;
    s.units.find((u) => u.id === 'h')!.dropChance = 0;
    const roll = rollDrops(s, floatRng(0.99), 0.15);
    expect(roll.drops.map((d) => [d.fromUnitId, d.guaranteed])).toEqual([['g', false]]);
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
    applyDrops(bag, [{ itemId: 'ether', fromUnitId: 'g', guaranteed: false }, { itemId: 'mending-charm', gear: true, fromUnitId: 'g', guaranteed: false }]);
    expect(bag).toEqual({ ether: 1 }); // gear is not an item: it goes to the gear pool, not the bag
  });
});
