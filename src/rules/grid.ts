import { type MoveType, type Point, type TerrainDef, type TerrainKind, baseMove, getCondition, getZone, moveCost, terrainOf, tuning } from '../campaign';
import type { BattleState, Unit, ZoneInstance } from './types';
import { isRooted, passesEnemies, unitMoveType } from './units';

/** 4-directional only. */
export const DIRS: readonly Point[] = [
  { x: 0, y: -1 },
  { x: 1, y: 0 },
  { x: 0, y: 1 },
  { x: -1, y: 0 },
];

export const manhattan = (a: Point, b: Point) => Math.abs(a.x - b.x) + Math.abs(a.y - b.y);
export const pointKey = (p: Point) => `${p.x},${p.y}`;
export const samePoint = (a: Point, b: Point) => a.x === b.x && a.y === b.y;

export const inBounds = (s: { width: number; height: number }, x: number, y: number) =>
  x >= 0 && y >= 0 && x < s.width && y < s.height;

export function tileAt(s: BattleState, x: number, y: number): string {
  return s.tiles[y][x];
}
export function terrainAt(s: BattleState, x: number, y: number): TerrainDef {
  return terrainOf(tileAt(s, x, y));
}
/** The terrain zones covering a tile. */
export function zonesAt(s: BattleState, x: number, y: number): ZoneInstance[] {
  return s.zones.filter((z) => z.tiles.some((p) => p.x === x && p.y === y));
}

/**
 * Land effect (D-046) for whoever stands on (x, y): the tile's own, or a zone's if that is higher,
 * never above `tuning().landEffectCap`.
 */
export function landAt(s: BattleState, x: number, y: number): { defense: number; resilience: number } {
  const t = terrainAt(s, x, y);
  let defense = t.defense;
  let resilience = t.resilience;
  for (const z of zonesAt(s, x, y)) {
    const def = getZone(z.zoneId);
    defense = Math.max(defense, def.landDefense);
    resilience = Math.max(resilience, def.landResilience);
  }
  const cap = tuning().landEffectCap;
  return { defense: Math.min(cap, defense), resilience: Math.min(cap, resilience) };
}

export function getUnit(s: BattleState, id: string): Unit {
  const u = s.units.find((v) => v.id === id);
  if (!u) throw new Error(`unknown unit "${id}"`);
  return u;
}
/** Any unit (living or knocked out) standing on the tile. Living units win. */
export function unitAt(s: BattleState, x: number, y: number): Unit | undefined {
  let ko: Unit | undefined;
  for (const u of s.units) {
    if (u.fled || u.x !== x || u.y !== y) continue;
    if (!u.knockedOut) return u;
    ko = u;
  }
  return ko;
}
export const livingUnits = (s: BattleState, side?: Unit['side']) =>
  s.units.filter((u) => !u.knockedOut && (side === undefined || u.side === side));
export const foesOf = (s: BattleState, u: Unit) => s.units.filter((v) => !v.knockedOut && v.side !== u.side);
export const alliesOf = (s: BattleState, u: Unit) => s.units.filter((v) => !v.knockedOut && v.side === u.side && v.id !== u.id);

/** Move after conditions: Slowed halves it (rounded down). */
export function unitMove(u: Unit): number {
  let m = u.move || baseMove();
  for (const c of u.conditions) {
    const mult = getCondition(c.id).moveMultiplier;
    if (mult !== undefined) m = Math.floor(m * mult);
  }
  return m;
}

export function tileCost(moveType: MoveType, kind: TerrainKind): number {
  return moveCost(moveType, kind);
}
export function costToEnter(s: BattleState, moveType: MoveType, x: number, y: number): number {
  return tileCost(moveType, terrainAt(s, x, y).kind);
}

/**
 * What it costs this unit to enter a tile: its movement type (a held condition may override it, Wings
 * of Dawn), then any `move-cost` trait (Pathfinder's Boots: rough ground costs 1). A trait only ever
 * lowers a cost, and never lets a unit onto a tile its movement type cannot enter.
 */
export function stepCost(s: BattleState, unit: Unit, x: number, y: number): number {
  if (s.props.some((p) => p.x === x && p.y === y)) return Infinity;
  const kind = terrainAt(s, x, y).kind;
  let c = tileCost(unitMoveType(unit), kind);
  if (!Number.isFinite(c)) return c;
  for (const t of unit.traits) if (t.kind === 'move-cost' && t.terrainKind === kind) c = Math.min(c, t.cost);
  // Zones add to the cost of entering their tiles (not for flyers, if the zone is ground only).
  const flying = unitMoveType(unit) === 'flying';
  for (const z of zonesAt(s, x, y)) {
    const def = getZone(z.zoneId);
    if (def.groundOnly && flying) continue;
    c += def.extraMoveCost;
  }
  return c;
}

export interface ReachNode {
  x: number;
  y: number;
  cost: number;
  prev: string | null;
}
export type ReachMap = Map<string, ReachNode>;

/**
 * Dijkstra over movement cost. You may pass through allies (and knocked-out units) but never
 * through living enemies. `reachable` includes tiles you can only pass through; use
 * `reachableTiles` for tiles you can actually end on.
 */
export function reachable(s: BattleState, unit: Unit, budget: number = unitMove(unit), from: Point = unit): ReachMap {
  const nodes: ReachMap = new Map();
  const startKey = pointKey(from);
  nodes.set(startKey, { x: from.x, y: from.y, cost: 0, prev: null });
  if (isRooted(unit)) return nodes;
  const done = new Set<string>();
  for (;;) {
    let bestKey: string | null = null;
    let best: ReachNode | null = null;
    for (const [k, n] of nodes) {
      if (!done.has(k) && (best === null || n.cost < best.cost)) {
        best = n;
        bestKey = k;
      }
    }
    if (best === null || bestKey === null) break;
    done.add(bestKey);
    for (const d of DIRS) {
      const nx = best.x + d.x;
      const ny = best.y + d.y;
      if (!inBounds(s, nx, ny)) continue;
      const c = stepCost(s, unit, nx, ny);
      if (!Number.isFinite(c)) continue;
      const total = best.cost + c;
      if (total > budget) continue;
      const blocker = !passesEnemies(unit) && s.units.find((u) => u.x === nx && u.y === ny && !u.knockedOut && u.side !== unit.side && u.id !== unit.id);
      if (blocker) continue;
      const k = `${nx},${ny}`;
      const existing = nodes.get(k);
      if (!existing || total < existing.cost) nodes.set(k, { x: nx, y: ny, cost: total, prev: bestKey });
    }
  }
  return nodes;
}

/** Tiles the unit can end its move on (unoccupied), including its own tile (cost 0). */
export function reachableTiles(s: BattleState, unit: Unit, budget?: number): { x: number; y: number; cost: number }[] {
  const map = reachable(s, unit, budget);
  const out: { x: number; y: number; cost: number }[] = [];
  for (const n of map.values()) {
    const occupant = s.units.find((u) => !u.fled && u.x === n.x && u.y === n.y && u.id !== unit.id);
    if (occupant) continue;
    out.push({ x: n.x, y: n.y, cost: n.cost });
  }
  return out;
}

/** Cheapest path (start excluded, destination included), or null if the tile is not reachable. */
export function findPath(s: BattleState, unit: Unit, to: Point, budget?: number): Point[] | null {
  const map = reachable(s, unit, budget);
  const dest = map.get(pointKey(to));
  if (!dest) return null;
  if (s.units.some((u) => !u.fled && u.x === to.x && u.y === to.y && u.id !== unit.id)) return null;
  const path: Point[] = [];
  let n: ReachNode | undefined = dest;
  while (n && n.prev !== null) {
    path.push({ x: n.x, y: n.y });
    n = map.get(n.prev);
  }
  return path.reverse();
}

/**
 * Terrain-aware walking distance from every tile to the nearest source, for `moveType`.
 * Ignores units. Used by the AI to approach.
 */
export function distanceField(s: BattleState, mover: MoveType | Unit, sources: Point[]): number[][] {
  const cost = (x: number, y: number) => (typeof mover === 'string' ? costToEnter(s, mover, x, y) : stepCost(s, mover, x, y));
  const dist: number[][] = Array.from({ length: s.height }, () => new Array<number>(s.width).fill(Infinity));
  const done = new Set<string>();
  for (const p of sources) dist[p.y][p.x] = 0;
  for (;;) {
    let bx = -1;
    let by = -1;
    let bd = Infinity;
    for (let y = 0; y < s.height; y++)
      for (let x = 0; x < s.width; x++)
        if (dist[y][x] < bd && !done.has(`${x},${y}`)) {
          bd = dist[y][x];
          bx = x;
          by = y;
        }
    if (bx < 0) break;
    done.add(`${bx},${by}`);
    for (const d of DIRS) {
      const nx = bx + d.x;
      const ny = by + d.y;
      if (!inBounds(s, nx, ny)) continue;
      // Walking from (nx, ny) onto (bx, by) costs entering (bx, by).
      const c = cost(bx, by);
      if (!Number.isFinite(c) || !Number.isFinite(cost(nx, ny))) continue;
      if (bd + c < dist[ny][nx]) dist[ny][nx] = bd + c;
    }
  }
  return dist;
}
