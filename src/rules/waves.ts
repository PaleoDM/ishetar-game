import { type EncounterEnemy, getMonster } from '../campaign';
import { inBounds, terrainAt, tileCost } from './grid';
import { koUnit } from './outcome';
import type { BattleState, Unit, WaveReport } from './types';
import { applyCondition, createMonsterUnit } from './units';

/**
 * WAVES, FLEEING AND TAGS (storyboard battles B2, B8, B14, B18).
 *
 * A wave is a group of enemies that joins the fight later: when the field is cleared, at a round, or
 * when a story event says so. Winning needs every enemy down and no wave left that would come on its
 * own. Waves follow the same aggression rule as the first (D-196), and act from the next round.
 */

const letter = (n: number) => String.fromCharCode(64 + n);

/** The nearest free tile to (x, y) that the monster can stand on, by tile distance, ties in reading order. */
function freeTileNear(s: BattleState, monsterId: string, x: number, y: number): { x: number; y: number } | null {
  const moveType = getMonster(monsterId).moveType;
  const free = (px: number, py: number) =>
    inBounds(s, px, py) && Number.isFinite(tileCost(moveType, terrainAt(s, px, py).kind)) && !s.units.some((u) => !u.fled && u.x === px && u.y === py);
  const max = s.width + s.height;
  for (let d = 0; d <= max; d++) {
    for (let dy = -d; dy <= d; dy++) {
      const rest = d - Math.abs(dy);
      for (const dx of rest === 0 ? [0] : [-rest, rest]) if (free(x + dx, y + dy)) return { x: x + dx, y: y + dy };
    }
  }
  return null;
}

/** Add one enemy to the battle at (or near) its tile. Returns the unit, or null if the map is full. */
function addEnemy(s: BattleState, e: EncounterEnemy, waveId: string | null): Unit | null {
  const at = freeTileNear(s, e.monster, e.x, e.y);
  if (!at) return null;
  const n = s.units.filter((u) => u.defId === e.monster).length + 1;
  const unit = createMonsterUnit(e.monster, at, {
    id: `${e.monster}-${n}`,
    pack: e.pack ?? (waveId ? `wave:${waveId}` : 'a'),
    tag: e.tag,
    hidden: e.hidden,
    dropChance: e.dropChance,
    holdBack: e.holdBack,
    charge: e.charge,
  });
  if (n > 1) unit.name = `${unit.name} ${letter(n)}`;
  s.units.push(unit);
  return unit;
}

/** Spawn a wave (a story event's `spawnWave`, or a trigger firing). Returns the new units; [] if it already came. */
export function spawnWave(s: BattleState, waveId: string): Unit[] {
  const wave = s.waves.find((w) => w.id === waveId);
  if (!wave) throw new Error(`unknown wave "${waveId}"`);
  if (wave.spawned) return [];
  wave.spawned = true;
  const units: Unit[] = [];
  for (const e of wave.enemies) {
    const u = addEnemy(s, e, wave.id);
    if (u) units.push(u);
  }
  const report: WaveReport = { waveId: wave.id, unitIds: units.map((u) => u.id) };
  s.waveReports.push(report);
  return units;
}

/** Spawn every round-triggered wave that is due at the current round. Returns the waves that came. */
export function spawnRoundWaves(s: BattleState): void {
  for (const w of s.waves) if (!w.spawned && w.trigger.type === 'round' && s.round >= w.trigger.round) spawnWave(s, w.id);
}

/** The next wave that comes on its own when the field is cleared: the lowest-index unspawned one that is not event-only. */
export function nextClearedWave(s: BattleState): string | null {
  return s.waves.find((w) => !w.spawned && w.trigger.type !== 'event')?.id ?? null;
}

/** Hand over (and forget) the waves that spawned since the last call, so the caller can report them. */
export function takeWaveReports(s: BattleState): WaveReport[] {
  return s.waveReports.splice(0);
}

/** Put a condition on every living unit carrying `tag` (story: a portrait is destroyed and the founders weaken). Returns their ids. */
export function conditionTag(s: BattleState, tag: string, condition: string, turns: number): string[] {
  const ids: string[] = [];
  for (const u of s.units) {
    if (u.knockedOut || u.fled || u.tag !== tag) continue;
    if (applyCondition(u, condition, turns, false)) ids.push(u.id);
  }
  return ids;
}

/**
 * Knock out every living unit carrying `tag` (a hive mind collapsing, B14). Returns their ids. The
 * caller should check the outcome afterwards (checkOutcome), as for any knock-out.
 */
export function defeatTag(s: BattleState, tag: string): string[] {
  const ids: string[] = [];
  for (const u of s.units) {
    if (u.knockedOut || u.tag !== tag) continue;
    koUnit(u);
    ids.push(u.id);
  }
  return ids;
}
