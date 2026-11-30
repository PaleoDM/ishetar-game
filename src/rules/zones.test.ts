import { afterEach, describe, expect, it } from 'vitest';
import { type ZoneDef, campaign } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { chooseAction, createRng, endTurn, landAt, moveUnit, reachableTiles, resolveAction, scriptedRng, startNextTurn, zoneDanger } from './index';
import { placeZone } from './zones';
import { arena, ember, gloom, hero } from './testkit';
import type { Unit } from './types';

afterEach(() => {
  for (const id of Object.keys(campaign().zones)) if (id.startsWith('test-')) delete campaign().zones[id];
  useSliceCampaign();
});

const addZone = (over: Partial<ZoneDef> & { id: string }): ZoneDef => {
  const z: ZoneDef = {
    name: over.id,
    overlay: 'thorns',
    landDefense: 0,
    landResilience: 0,
    extraMoveCost: 0,
    groundOnly: true,
    save: false,
    affects: 'all',
    aiAvoid: 0,
    description: 'test',
    ...over,
  };
  campaign().zones[z.id] = z;
  return z;
};

const square = (cx: number, cy: number) => {
  const tiles = [];
  for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) tiles.push({ x: cx + dx, y: cy + dy });
  return tiles;
};

const spikes = (s: ReturnType<typeof arena>, caster: Unit, aim: { x: number; y: number }) =>
  resolveAction(s, caster.id, { type: 'ability', abilityId: 'test-spike-growth', target: aim }, scriptedRng([]));

describe('placing a zone (5.3.7)', () => {
  it('Spike Growth places thorns on the square, with the caster Magic as the save DC', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-spike-growth'] });
    const g = gloom('g', 9, 8);
    const s = arena([w, g]);
    s.turn = { unitId: 'wren', moved: false, acted: false, actions: 0 };
    const r = spikes(s, w, { x: 5, y: 4 });
    expect(r.ok).toBe(true);
    expect(r.zonePlaced).toMatchObject({ zoneId: 'thorns', turns: 3 });
    expect(r.zonePlaced?.tiles).toHaveLength(9);
    expect(s.zones).toHaveLength(1);
    expect(s.zones[0]).toMatchObject({ zoneId: 'thorns', casterId: 'wren', side: 'hero', magic: w.magic, turnsLeft: 3, fresh: true });
    expect(r.targets).toEqual([]);
    expect(r.summary).toContain('places Thorns for 3 turns');
    expect(r.xp.map((x) => [x.amount, x.label])).toEqual([[5, 'zone'], [5, 'MP']]); // works 5, 4 MP is 8, capped at 10
    expect(w.mana).toBe(12 - 4);
  });

  it('a new zone of the same id from the same caster replaces the old one', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-spike-growth'], mana: 20, maxMana: 20 });
    const s = arena([w, gloom('g', 9, 8)]);
    spikes(s, w, { x: 5, y: 4 });
    const first = s.zones[0].uid;
    spikes(s, w, { x: 5, y: 5 });
    expect(s.zones).toHaveLength(1);
    expect(s.zones[0].uid).not.toBe(first);
  });

  it('is refused out of range', () => {
    const w = hero('wren', 3, 4, { abilities: ['test-spike-growth'] });
    const s = arena([w, gloom('g', 9, 8)]);
    expect(spikes(s, w, { x: 9, y: 4 })).toMatchObject({ ok: false, error: 'out of range' });
  });
});

describe('zone lifetime (5.3.7)', () => {
  it('ticks down at the end of the caster own turn, skipping the turn it was cast on', () => {
    const w = hero('wren', 3, 4);
    const s = arena([w, gloom('g', 9, 8)]);
    placeZone(s, w, { id: 'thorns', turns: 2 }, square(5, 4), true);
    s.turn = { unitId: 'wren', moved: false, acted: false, actions: 0 };
    endTurn(s);
    expect(s.zones[0]).toMatchObject({ turnsLeft: 2, fresh: false });
    s.turn = { unitId: 'g', moved: false, acted: false, actions: 0 };
    endTurn(s); // someone else's turn: no tick
    expect(s.zones[0].turnsLeft).toBe(2);
    s.turn = { unitId: 'wren', moved: false, acted: false, actions: 0 };
    endTurn(s);
    expect(s.zones[0].turnsLeft).toBe(1);
    s.turn = { unitId: 'wren', moved: false, acted: false, actions: 0 };
    const events = endTurn(s);
    expect(s.zones).toHaveLength(0);
    expect(events).toContainEqual({ type: 'zone-expired', zoneId: 'thorns', uid: expect.any(String) });
  });

  it('a zone whose caster is down wears off once per round', () => {
    const w = hero('wren', 3, 4);
    const g = gloom('g', 9, 8);
    const s = arena([w, g, gloom('h', 10, 8)]);
    placeZone(s, g, { id: 'thorns', turns: 2 }, square(5, 4), false);
    g.knockedOut = true;
    startNextTurn(s, scriptedRng([10])); // round 1
    expect(s.zones[0].turnsLeft).toBe(1);
    s.turnIndex = s.order.length; // force the next round
    startNextTurn(s, scriptedRng([10]));
    expect(s.zones).toHaveLength(0);
  });
});

describe('zone land effect and movement cost (5.3.7)', () => {
  it('uses the higher of the tile and the zone, capped at the land-effect cap', () => {
    addZone({ id: 'test-dark', landDefense: 2, landResilience: 1 });
    addZone({ id: 'test-huge', landDefense: 5 });
    const w = hero('wren', 1, 1);
    const s = arena([w, gloom('g', 9, 8)], 12, 9, { '5,4': 'forest', '2,2': 'holy' });
    expect(landAt(s, 5, 4)).toEqual({ defense: 1, resilience: 0 });
    placeZone(s, w, { id: 'test-dark', turns: 2 }, [{ x: 5, y: 4 }, { x: 2, y: 2 }], false);
    expect(landAt(s, 5, 4)).toEqual({ defense: 2, resilience: 1 });
    expect(landAt(s, 2, 2)).toEqual({ defense: 2, resilience: 1 });
    placeZone(s, w, { id: 'test-huge', turns: 2 }, [{ x: 7, y: 7 }], false);
    expect(landAt(s, 7, 7).defense).toBe(2); // capped
  });

  it('entering a zone tile costs extra Move, except for flyers over a ground-only zone', () => {
    const w = hero('wren', 1, 4);
    const e = ember('e', 1, 5);
    const s = arena([w, e, gloom('g', 11, 8)]);
    placeZone(s, gloom('c', 0, 0), { id: 'thorns', turns: 3 }, [{ x: 2, y: 4 }, { x: 3, y: 4 }, { x: 2, y: 5 }, { x: 3, y: 5 }], false);
    const cost = (u: Unit, x: number, y: number) => reachableTiles(s, u).find((t) => t.x === x && t.y === y)?.cost;
    expect(cost(w, 3, 4)).toBe(4); // 2 tiles at 1 + 1 extra each
    expect(cost(e, 3, 5)).toBe(2); // flying ignores it
  });
});

describe('entering a zone (5.3.7)', () => {
  it('hits once per move per zone, however many tiles it crosses', () => {
    const w = hero('wren', 1, 4);
    const g = gloom('g', 11, 8);
    const s = arena([w, g]);
    placeZone(s, g, { id: 'thorns', turns: 3 }, [{ x: 3, y: 4 }, { x: 4, y: 4 }], false);
    const hp = w.hp;
    const r = moveUnit(s, 'wren', { x: 5, y: 4 }, scriptedRng([3]));
    expect(r.ok).toBe(true);
    expect(r.zoneHits).toHaveLength(1);
    expect(r.zoneHits[0]).toMatchObject({ unitId: 'wren', damage: 3, hpBefore: hp, hpAfter: hp - 3 });
    expect(w.hp).toBe(hp - 3);
  });

  it('does not hit a unit that starts the move inside, or a flyer', () => {
    const w = hero('wren', 3, 4);
    const e = ember('e', 1, 5);
    const s = arena([w, e, gloom('g', 11, 8)]);
    placeZone(s, gloom('c', 0, 0), { id: 'thorns', turns: 3 }, [{ x: 3, y: 4 }, { x: 4, y: 4 }, { x: 2, y: 5 }, { x: 3, y: 5 }], false);
    expect(moveUnit(s, 'wren', { x: 4, y: 4 }, scriptedRng([3])).zoneHits).toHaveLength(0);
    expect(moveUnit(s, 'e', { x: 3, y: 5 }, scriptedRng([3])).zoneHits).toHaveLength(0);
  });

  it('a zone that affects only enemies leaves its own side alone', () => {
    addZone({ id: 'test-ward', affects: 'enemies', damageOnEnter: { fixed: 4, count: 0, sides: 0 } });
    const w = hero('wren', 1, 4);
    const g = gloom('g', 1, 6);
    const s = arena([w, g]);
    placeZone(s, w, { id: 'test-ward', turns: 3 }, [{ x: 3, y: 4 }, { x: 3, y: 6 }], false);
    expect(moveUnit(s, 'wren', { x: 3, y: 4 }, scriptedRng([])).zoneHits).toHaveLength(0);
    const hit = moveUnit(s, 'g', { x: 3, y: 6 }, scriptedRng([]));
    expect(hit.zoneHits[0]).toMatchObject({ unitId: 'g', damage: 4 });
  });

  it('with a save: half damage and a weakened condition on a pass, full on a fail', () => {
    addZone({
      id: 'test-fire',
      name: 'Fire',
      affects: 'enemies',
      save: true,
      damageOnEnter: { fixed: 4, count: 0, sides: 0 },
      condition: { id: 'burning', turns: 2 },
    });
    const w = hero('wren', 1, 4);
    const make = () => {
      const g = gloom('g', 1, 6);
      const s = arena([w, g]);
      s.units[0] = hero('wren', 1, 1);
      placeZone(s, s.units[0], { id: 'test-fire', turns: 3 }, [{ x: 3, y: 6 }], false);
      return { s, g };
    };
    const pass = make();
    const p = moveUnit(pass.s, 'g', { x: 3, y: 6 }, scriptedRng([20]));
    expect(p.zoneHits[0]).toMatchObject({ outcome: 'saved', damage: 2 });
    expect(pass.g.conditions).toEqual([{ id: 'burning', turns: 1, magnitude: 2 }]);
    const fail = make();
    const f = moveUnit(fail.s, 'g', { x: 3, y: 6 }, scriptedRng([1]));
    expect(f.zoneHits[0]).toMatchObject({ outcome: 'fail', damage: 4 });
    expect(fail.g.conditions).toEqual([{ id: 'burning', turns: 2, magnitude: 2 }]);
    expect(f.zoneHits[0].roll?.targetNumber).toBe(w.magic); // the caster Magic when cast
  });

  it('credits the caster: contribution and the kill XP when the zone finishes a foe (a zone hit is not an action)', () => {
    addZone({ id: 'test-deadly', damageOnEnter: { fixed: 9, count: 0, sides: 0 } });
    const w = hero('wren', 1, 1);
    const g = gloom('g', 1, 6, { hp: 5 });
    const s = arena([w, g]);
    placeZone(s, w, { id: 'test-deadly', turns: 3 }, [{ x: 3, y: 6 }], false);
    const r = moveUnit(s, 'g', { x: 3, y: 6 }, scriptedRng([]));
    expect(r.zoneHits[0]).toMatchObject({ knockedOut: true });
    expect(g.knockedOut).toBe(true);
    expect(s.contributors.g).toEqual(['wren']);
    expect(r.xp.map((x) => x.reason)).toEqual(['kill']);
    expect(s.outcome).toBe('victory');
  });

  it('damage from a zone ends Asleep on the victim', () => {
    const w = hero('wren', 1, 1);
    const g = gloom('g', 1, 6);
    const s = arena([w, g]);
    placeZone(s, w, { id: 'thorns', turns: 3 }, [{ x: 2, y: 6 }], false);
    // Asleep units do not walk, but a push or a story move can still carry one in; the rule is simply damage ends it.
    g.conditions.push({ id: 'asleep', turns: 2, magnitude: 0 });
    const r = moveUnit(s, 'g', { x: 2, y: 6 }, scriptedRng([2]));
    expect(r.zoneHits[0].conditionsEnded).toEqual(['asleep']);
  });
});

describe('a unit starting its turn inside a zone (5.3.7)', () => {
  it('takes the turn-start damage and condition, as a zone event', () => {
    addZone({ id: 'test-burn', name: 'Brazier', damageAtTurnStart: { fixed: 3, count: 0, sides: 0 }, condition: { id: 'slowed', turns: 2 } });
    const w = hero('wren', 5, 5);
    const g = gloom('g', 9, 8);
    const s = arena([w, g]);
    placeZone(s, g, { id: 'test-burn', turns: 3 }, [{ x: 5, y: 5 }], false);
    const hp = w.hp;
    const t = startNextTurn(s, scriptedRng([20, 1]));
    expect(t.unitId).toBe('wren');
    expect(t.events.find((e) => e.type === 'zone')).toMatchObject({ unitId: 'wren', zoneId: 'test-burn', result: { damage: 3, hpBefore: hp, hpAfter: hp - 3 } });
    expect(w.conditions.map((c) => c.id)).toEqual(['slowed']);
  });

  it('a zone that knocks the unit out ends its turn (and can end the battle)', () => {
    addZone({ id: 'test-burn', damageAtTurnStart: { fixed: 50, count: 0, sides: 0 } });
    const w = hero('wren', 5, 5);
    const g = gloom('g', 9, 8);
    const s = arena([w, g]);
    placeZone(s, g, { id: 'test-burn', turns: 3 }, [{ x: 5, y: 5 }], false);
    const t = startNextTurn(s, scriptedRng([20, 1]));
    expect(w.knockedOut).toBe(true);
    expect(t.outcome).toBe('defeat');
    expect(t.unitId).toBeNull();
  });
});

describe('the AI and zones (5.3.7)', () => {
  it('zoneDanger sums aiAvoid for zones that would hurt the unit on that tile', () => {
    addZone({ id: 'test-hazard', aiAvoid: 7, damageOnEnter: { fixed: 1, count: 0, sides: 0 }, groundOnly: true });
    const w = hero('wren', 1, 1);
    const g = gloom('g', 5, 5);
    const e = ember('e', 6, 6);
    const s = arena([w, g, e]);
    placeZone(s, w, { id: 'test-hazard', turns: 2 }, [{ x: 5, y: 5 }, { x: 6, y: 6 }], false);
    expect(zoneDanger(s, g, { x: 5, y: 5 })).toBe(7);
    expect(zoneDanger(s, g, { x: 4, y: 5 })).toBe(0);
    expect(zoneDanger(s, e, { x: 6, y: 6 })).toBe(0); // a flyer ignores a ground-only zone
  });

  it('a Cunning unit does not choose to end its move inside a hazard when it has a choice', () => {
    addZone({ id: 'test-hazard', aiAvoid: 50, groundOnly: false, damageOnEnter: { fixed: 1, count: 0, sides: 0 } });
    for (let seed = 1; seed <= 15; seed++) {
      const w = hero('wren', 3, 4);
      const e = ember('e', 6, 4);
      const s = arena([w, e]);
      placeZone(s, w, { id: 'test-hazard', turns: 3 }, [{ x: 6, y: 4 }], false);
      const c = chooseAction(s, 'e', createRng(seed));
      expect(c.moveTo).not.toBeNull();
      expect(c.moveTo).not.toEqual({ x: 6, y: 4 });
    }
  });
});
