// Shared helpers for the rules tests. Not exported from index.ts.
// Every test builds on the slice test campaign (content/slice), loaded here.
import { useSliceCampaign } from '../campaign/testing';
import { createBattleFromUnits } from './battle';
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
