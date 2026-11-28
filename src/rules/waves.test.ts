import { afterEach, describe, expect, it } from 'vitest';
import { type EncounterDef, campaign } from '../campaign';
import { useSliceCampaign } from '../campaign/testing';
import { applyCondition, checkOutcome, conditionTag, createBattle, defeatTag, newHeroProgress, previewAbility, reachableTiles, resolveAction, scriptedRng, spawnWave, startNextTurn, unitAt, validateAction } from './index';
import { arena, gloom, hero } from './testkit';

afterEach(() => {
  campaign().monsters.gloomling.fleesAtZero = false;
  useSliceCampaign();
});

const grid = (w: number, h: number, fill = 'grass') => Array.from({ length: h }, () => Array.from({ length: w }, () => fill));

const encounter = (over: Partial<EncounterDef> = {}): EncounterDef => ({
  id: 'waves',
  name: 'Waves',
  width: 10,
  height: 8,
  backdrop: 'field',
  tiles: grid(10, 8),
  heroStarts: [{ x: 1, y: 4 }],
  enemies: [{ monster: 'gloomling', x: 6, y: 4, tag: 'mind' }],
  waves: [
    { id: 'w1', trigger: { type: 'cleared' }, enemies: [{ monster: 'gloomling', x: 7, y: 3 }, { monster: 'gloomling', x: 7, y: 5 }] },
    { id: 'late', trigger: { type: 'event' }, enemies: [{ monster: 'emberling', x: 8, y: 4 }] },
  ],
  ...over,
});

const slay = (s: ReturnType<typeof createBattle>, id: string) => {
  const u = s.units.find((v) => v.id === id)!;
  u.hp = 1;
  const wren = s.units[0];
  wren.x = u.x - 1;
  wren.y = u.y;
  return resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: { x: u.x, y: u.y } }, scriptedRng([15, 6]));
};

describe('building a battle with waves (5.3.8)', () => {
  it('reads the waves, tags and the awake default (first wave asleep)', () => {
    const s = createBattle(encounter(), newHeroProgress('wren', 3));
    expect(s.waves.map((w) => [w.id, w.spawned])).toEqual([['w1', false], ['late', false]]);
    const g = s.units.find((u) => u.id === 'gloomling-1')!;
    expect(g.tag).toBe('mind');
    expect(g.ai.awake).toBe(false);
    expect(s.units).toHaveLength(2);
  });

  it('createBattle works with no waves at all', () => {
    const s = createBattle(encounter({ waves: [] }), newHeroProgress('wren', 3));
    expect(s.waves).toEqual([]);
  });
});

describe('waves on a cleared field (5.3.8)', () => {
  it('the last foe going down brings the next wave instead of victory', () => {
    const s = createBattle(encounter(), newHeroProgress('wren', 3));
    const r = slay(s, 'gloomling-1');
    expect(r.knockedOut).toEqual(['gloomling-1']);
    expect(r.outcome).toBe('ongoing');
    expect(s.outcome).toBe('ongoing');
    expect(r.waveSpawned).toBe('w1');
    expect(r.waveUnitIds).toEqual(['gloomling-2', 'gloomling-3']);
    expect(r.summary).toContain('Reinforcements arrive!');
    expect(r.summary).not.toContain('Victory');
    const spawned = s.units.filter((u) => u.id !== 'wren' && !u.knockedOut);
    expect(spawned.map((u) => u.name)).toEqual(['Gloomling B', 'Gloomling C']);
    expect(spawned.every((u) => u.ai.awake)).toBe(true);
    expect(spawned.every((u) => u.ai.pack === 'wave:w1')).toBe(true);
    expect(s.waves[0].spawned).toBe(true);
  });

  it('victory comes when the last wave is down; an event-only wave does not hold it back', () => {
    const s = createBattle(encounter(), newHeroProgress('wren', 3));
    slay(s, 'gloomling-1');
    slay(s, 'gloomling-2');
    expect(s.outcome).toBe('ongoing');
    const last = slay(s, 'gloomling-3');
    expect(last.outcome).toBe('victory');
    expect(s.waves.find((w) => w.id === 'late')?.spawned).toBe(false);
  });

  it('brings waves in index order, round-triggered ones included, and skips event-only ones', () => {
    const s = createBattle(
      encounter({
        waves: [
          { id: 'e0', trigger: { type: 'event' }, enemies: [{ monster: 'gloomling', x: 7, y: 4 }] },
          { id: 'r1', trigger: { type: 'round', round: 9 }, enemies: [{ monster: 'gloomling', x: 7, y: 4 }] },
          { id: 'c2', trigger: { type: 'cleared' }, enemies: [{ monster: 'gloomling', x: 7, y: 5 }] },
        ],
      }),
      newHeroProgress('wren', 3),
    );
    expect(slay(s, 'gloomling-1').waveSpawned).toBe('r1'); // cleared before round 9: it comes early
    expect(slay(s, 'gloomling-2').waveSpawned).toBe('c2');
  });

  it('a wave that spawns on an occupied or impassable tile takes the nearest free one', () => {
    const tiles = grid(10, 8);
    tiles[3][7] = 'tree';
    const s = createBattle(encounter({ tiles }), newHeroProgress('wren', 3));
    s.units.push(hero('ally', 7, 5)); // sits on the second spawn tile
    slay(s, 'gloomling-1');
    const spawned = s.units.filter((u) => u.id.startsWith('gloomling-') && u.id !== 'gloomling-1');
    expect(spawned).toHaveLength(2);
    for (const u of spawned) {
      expect(tiles[u.y][u.x]).toBe('grass');
      expect(s.units.filter((v) => v.x === u.x && v.y === u.y && !v.knockedOut)).toHaveLength(1);
    }
    expect(new Set(s.units.map((u) => u.id)).size).toBe(s.units.length);
  });
});

describe('spawning by event and by round (5.3.8)', () => {
  it('spawnWave brings an event wave once and returns the units', () => {
    const s = createBattle(encounter(), newHeroProgress('wren', 3));
    const units = spawnWave(s, 'late');
    expect(units.map((u) => u.defId)).toEqual(['emberling']);
    expect(units[0].ai.awake).toBe(true);
    expect(spawnWave(s, 'late')).toEqual([]);
    expect(() => spawnWave(s, 'nope')).toThrow(/unknown wave/);
  });

  it('a round-triggered wave arrives at the start of its round and is reported', () => {
    const s = createBattle(
      encounter({ waves: [{ id: 'r2', trigger: { type: 'round', round: 2 }, enemies: [{ monster: 'gloomling', x: 8, y: 6 }] }] }),
      newHeroProgress('wren', 3),
    );
    s.units[1].ai.awake = true;
    let t = startNextTurn(s, scriptedRng([10, 5]));
    expect(t.events.some((e) => e.type === 'wave')).toBe(false);
    for (let i = 0; i < 6 && s.round < 2; i++) t = startNextTurn(s, scriptedRng([10, 5, 5]));
    expect(s.round).toBe(2);
    expect(s.waves[0].spawned).toBe(true);
    const ev = t.events.find((e) => e.type === 'wave');
    expect(ev).toMatchObject({ type: 'wave', waveId: 'r2', unitIds: ['gloomling-2'] });
    expect(s.order).toContain('gloomling-2'); // spawned before initiative: acts this round
  });

  it('a wave brought by damage over time at turn start is reported in the turn events', () => {
    const s = createBattle(encounter(), newHeroProgress('wren', 3));
    const g = s.units[1];
    g.hp = 2;
    g.ai.awake = true;
    applyCondition(g, 'burning', 2, false);
    s.units[0].x = 0;
    const t = startNextTurn(s, scriptedRng([1, 20])); // the gloom goes first, burns, falls
    expect(t.events.find((e) => e.type === 'dot')).toMatchObject({ unitId: 'gloomling-1', knockedOut: true });
    expect(t.events.find((e) => e.type === 'wave')).toMatchObject({ waveId: 'w1' });
    expect(s.outcome).toBe('ongoing');
  });
});

describe('monsters that flee at zero (5.3.8)', () => {
  it('leave the board but count as down; the tile is free and they cannot be revived or targeted', () => {
    campaign().monsters.gloomling.fleesAtZero = true;
    const w = hero('wren', 3, 4, { abilities: ['blade', 'frost-lance'] });
    const g = gloom('g', 4, 4, { hp: 1 });
    const other = gloom('h', 9, 8);
    const s = arena([w, g, other]);
    const r = resolveAction(s, 'wren', { type: 'ability', abilityId: 'blade', target: { x: 4, y: 4 } }, scriptedRng([15, 6]));
    expect(r.knockedOut).toEqual(['g']);
    expect(g).toMatchObject({ knockedOut: true, fled: true });
    expect(unitAt(s, 4, 4)).toBeUndefined();
    expect(reachableTiles(s, w).some((t) => t.x === 4 && t.y === 4)).toBe(true);
    expect(previewAbility(s, 'wren', 'blade', { x: 4, y: 4 }).valid).toBe(false);
    s.bag.potion = 1;
    const medic = hero('lyra', 3, 5);
    s.units.push(medic);
    medic.x = 3;
    medic.y = 5;
    expect(validateAction(s, 'lyra', { type: 'item', itemId: 'potion', targetId: 'g' })).toBeTruthy();
    // it counts as down for victory
    other.knockedOut = true;
    expect(checkOutcome(s)).toBe('victory');
  });

  it('a unit that flees from damage over time at turn start leaves too', () => {
    campaign().monsters.gloomling.fleesAtZero = true;
    const w = hero('wren', 9, 8);
    const g = gloom('g', 1, 1, { hp: 2 });
    applyCondition(g, 'burning', 2, false);
    const s = arena([w, g, gloom('h', 8, 8)]);
    startNextTurn(s, scriptedRng([1, 20, 1])); // the gloom goes first, burns, and flees
    expect(g).toMatchObject({ knockedOut: true, fled: true });
  });
});

describe('defeatTag (5.3.8)', () => {
  it('knocks out every living unit with the tag and runs the outcome check', () => {
    const s = createBattle(
      encounter({
        enemies: [
          { monster: 'gloomling', x: 6, y: 3, tag: 'hive' },
          { monster: 'gloomling', x: 6, y: 4, tag: 'hive' },
          { monster: 'emberling', x: 6, y: 5, tag: 'other' },
        ],
        waves: [],
      }),
      newHeroProgress('wren', 3),
    );
    const hurt = s.units.find((u) => u.id === 'gloomling-2')!;
    hurt.knockedOut = true;
    const ids = defeatTag(s, 'hive');
    expect(ids).toEqual(['gloomling-1']);
    expect(s.units.filter((u) => u.side === 'enemy' && !u.knockedOut).map((u) => u.id)).toEqual(['emberling-1']);
    expect(checkOutcome(s)).toBe('ongoing');
    expect(defeatTag(s, 'other')).toEqual(['emberling-1']);
    expect(checkOutcome(s)).toBe('victory');
    expect(defeatTag(s, 'nothing')).toEqual([]);
  });

  it('defeat tag with a wave pending brings the wave, as any clearing does', () => {
    const s = createBattle(encounter(), newHeroProgress('wren', 3));
    defeatTag(s, 'mind');
    expect(checkOutcome(s)).toBe('ongoing');
    expect(s.waves[0].spawned).toBe(true);
  });
});

describe('conditionTag (a story condition on a tag, architecture 7.4)', () => {
  it('puts the condition on every living unit with the tag, and only those', () => {
    const s = createBattle(
      encounter({
        enemies: [
          { monster: 'gloomling', x: 6, y: 3, tag: 'twin' },
          { monster: 'gloomling', x: 6, y: 4, tag: 'twin' },
          { monster: 'emberling', x: 6, y: 5, tag: 'other' },
        ],
        waves: [],
      }),
      newHeroProgress('wren', 3),
    );
    s.units.find((u) => u.id === 'gloomling-2')!.knockedOut = true;
    expect(conditionTag(s, 'twin', 'poisoned', 2)).toEqual(['gloomling-1']);
    expect(s.units.find((u) => u.id === 'gloomling-1')!.conditions.map((c) => c.id)).toEqual(['poisoned']);
    expect(s.units.find((u) => u.id === 'emberling-1')!.conditions).toEqual([]);
    expect(conditionTag(s, 'twin', 'poisoned', 2)).toEqual([]); // already as long and as strong: nothing changed
    expect(conditionTag(s, 'nobody', 'poisoned', 2)).toEqual([]);
  });
});
