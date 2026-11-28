// Building blocks: the `regenerate` trait (heal N at the start of a unit's turn) and the `douse` item (poured on an
// adjacent enemy, ends the trait for the battle). Proved here on the slice test campaign with one-off content.
import { afterEach, describe, expect, it } from 'vitest';
import { campaign } from '../campaign';
import { resolveAction, scriptedRng, startNextTurn, validateAction } from './index';
import { arena, gloom, hero } from './testkit';

const WATER = 'test-holy-water';
const addWater = () => {
  campaign().items[WATER] = { id: WATER, name: 'Test Holy Water', kind: 'consumable', rarity: 'uncommon', revives: false, field: false, douse: true, description: 'test' };
};
afterEach(() => {
  delete campaign().items[WATER];
});

/** A regenerating gloom (3 HP a round), hurt, next to a hero; the hero holds one flask. */
const setup = () => {
  addWater();
  const w = hero('wren', 5, 5);
  const g = gloom('g', 6, 5);
  g.traits = [{ kind: 'regenerate', amount: 3 }];
  g.hp = Math.max(1, g.maxHp - 8);
  const s = arena([w, g]);
  s.bag[WATER] = 1;
  s.bag.potion = 1;
  return { s, w, g };
};
const turnOf = (s: ReturnType<typeof setup>['s'], id: string) => {
  for (let i = 0; i < 20; i++) {
    const t = startNextTurn(s, scriptedRng([]));
    if (t.unitId === id) return t;
  }
  throw new Error(`${id} never got a turn`);
};

describe('regenerate trait', () => {
  it('heals its amount at the start of the unit\'s turn, never above max HP, and says so in the turn events', () => {
    const { s, g } = setup();
    const before = g.hp;
    const t = turnOf(s, 'g');
    expect(g.hp).toBe(Math.min(g.maxHp, before + 3));
    expect(t.events.find((e) => e.type === 'regen')).toMatchObject({ unitId: 'g', healed: g.hp - before, hpBefore: before, hpAfter: g.hp });
    g.hp = g.maxHp;
    s.turn = null;
    const again = turnOf(s, 'g');
    expect(again.events.some((e) => e.type === 'regen')).toBe(false); // already whole: nothing to report
  });

  it('a unit without the trait does not regenerate', () => {
    const { s, w } = setup();
    w.hp = 3;
    turnOf(s, 'wren');
    expect(w.hp).toBe(3);
  });
});

describe('douse item', () => {
  it('only works on an adjacent enemy that regenerates and has not been doused', () => {
    const { s, w, g } = setup();
    expect(validateAction(s, 'wren', { type: 'item', itemId: WATER, targetId: 'wren' })).toMatch(/poured on an enemy/);
    g.x = 9;
    expect(validateAction(s, 'wren', { type: 'item', itemId: WATER, targetId: 'g' })).toMatch(/adjacent/);
    g.x = 6;
    expect(validateAction(s, 'wren', { type: 'item', itemId: WATER, targetId: 'g' })).toBeNull();
    // a plain monster has nothing to douse
    const plain = gloom('p', 5, 6);
    s.units.push(plain);
    expect(validateAction(s, 'wren', { type: 'item', itemId: WATER, targetId: 'p' })).toMatch(/nothing to douse/);
    // and a heal item still refuses an enemy
    expect(validateAction(s, 'wren', { type: 'item', itemId: 'potion', targetId: 'g' })).toMatch(/only be used on allies/);
    expect(w.id).toBe('wren');
  });

  it('spends the flask, marks the target doused, and its regeneration stops for the rest of the battle', () => {
    const { s, g } = setup();
    turnOf(s, 'wren'); // wren's turn is live
    const r = resolveAction(s, 'wren', { type: 'item', itemId: WATER, targetId: 'g' }, scriptedRng([]));
    expect(r.ok).toBe(true);
    expect(r.targets[0].outcome).toBe('douse');
    expect(s.bag[WATER]).toBe(0);
    expect(g.doused).toBe(true);
    const hp = g.hp;
    s.bag[WATER] = 1; // another flask would still have nothing to douse
    s.turn = null;
    expect(validateAction(s, 'wren', { type: 'item', itemId: WATER, targetId: 'g' })).toMatch(/nothing to douse/);
    turnOf(s, 'g');
    expect(g.hp).toBe(hp);
  });
});
