// Shared helpers for the rules tests. Not exported from index.ts.
// Every test builds on the slice test campaign (content/slice), loaded here.
import { useSliceCampaign } from '../campaign/testing';
import { createBattleFromUnits } from './battle';
import { campaign } from '../campaign';
import type { ConditionDef } from '../campaign';
import type { Rng } from './rng';
import { constantRng } from './rng';
import type { BattleState, Unit } from './types';
import { createHeroUnit, createMonsterUnit, newHeroProgress } from './units';

useSliceCampaign();

export function hero(id: string, x: number, y: number, over: Partial<Unit> & { level?: number } = {}): Unit {
  const { level = 3, ...rest } = over;
  const u = createHeroUnit(newHeroProgress('wren', level), { x, y }, { id, name: id[0].toUpperCase() + id.slice(1) });
  return Object.assign(u, rest);
}

/** The slice's test rogue (Steady Hands, Hide, gated Deathblow): a level-3 hero with a skirmisher's feet. */
export function rogue(id: string, x: number, y: number, over: Partial<Unit> & { level?: number } = {}): Unit {
  const { level = 3, ...rest } = over;
  const u = createHeroUnit(newHeroProgress('test-rogue', level), { x, y }, { id, name: id[0].toUpperCase() + id.slice(1) });
  return Object.assign(u, rest);
}

/** The slice's test boss (boss rules apply). */
export function boss(id: string, x: number, y: number, over: Partial<Unit> = {}): Unit {
  return Object.assign(createMonsterUnit('test-boss', { x, y }, { id, awake: true }), over);
}

/** The slice's test boss with the extra-turn trait (two initiative slots a round). */
export function twin(id: string, x: number, y: number, over: Partial<Unit> = {}): Unit {
  return Object.assign(createMonsterUnit('test-boss-twice', { x, y }, { id, awake: true }), over);
}

export function gloom(id: string, x: number, y: number, over: Partial<Unit> = {}): Unit {
  return Object.assign(createMonsterUnit('gloomling', { x, y }, { id, awake: true }), over);
}

export function ember(id: string, x: number, y: number, over: Partial<Unit> = {}): Unit {
  return Object.assign(createMonsterUnit('emberling', { x, y }, { id, awake: true }), over);
}

export function arena(units: Unit[], width = 12, height = 9, tiles?: Record<string, string>): BattleState {
  const s = createBattleFromUnits({ width, height, units });
  for (const [k, t] of Object.entries(tiles ?? {})) {
    const [x, y] = k.split(',').map(Number);
    s.tiles[y][x] = t;
  }
  return s;
}

/** An Rng whose float() is fixed (for drops) and d() is constant. */
export function floatRng(value: number): Rng {
  return { ...constantRng(1), float: () => value };
}

const added: string[] = [];

/**
 * Add a one-off condition to the active campaign for a test, with sensible defaults. Call
 * `removeTestConditions()` in an afterEach.
 */
export function addCondition(def: Partial<ConditionDef> & { id: string }): ConditionDef {
  const full: ConditionDef = {
    name: def.id,
    kind: 'buff',
    strength: 'weak',
    icon: 'held',
    magnitude: 0,
    shifts: {},
    grantsImmunity: [],
    bossWeakensTo: null,
    aiValue: 1,
    description: 'test',
    ...def,
  };
  campaign().conditions[def.id] = full;
  added.push(def.id);
  return full;
}

export function removeTestConditions(): void {
  for (const id of added.splice(0)) delete campaign().conditions[id];
}
