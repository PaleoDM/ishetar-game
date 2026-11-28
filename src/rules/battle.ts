import { type EncounterDef, type EncounterProp, type Point, getCondition, getEncounter, tuning } from '../campaign';
import { findPath, getUnit, livingUnits, manhattan, stepCost } from './grid';
import { type Rng, createRng } from './rng';
import type { BattleOutcome, BattleState, HeroProgress, InitiativeEntry, LevelUpInfo, MemoryKind, TargetResult, TurnEvent, Unit, WaveReport, WaveState, XpAward } from './types';
import { nextClearedWave, spawnRoundWaves, spawnWave, takeWaveReports } from './waves';
import { applyAwards, killXp } from './xp';
import { koUnit } from './outcome';
import { tickOrphanZones, tickZones, triggerZonesAtTurnStart, triggerZonesOnMove } from './zones';
import { absorbTempHp, createHeroUnit, createMonsterUnit, effectiveStat, endConditionsOnDamage, hasTrait, isRooted } from './units';

const signed = (n: number) => (n >= 0 ? `+${n}` : `${n}`);

// ---- creation ---------------------------------------------------------------------

/** Start a battle from a data encounter and the persisted hero(es). Starts at round 0. */
export function createBattle(encounter: string | EncounterDef, heroes: HeroProgress | HeroProgress[], bag: Record<string, number> = {}): BattleState {
  const enc = typeof encounter === 'string' ? getEncounter(encounter) : encounter;
  const list = Array.isArray(heroes) ? heroes : [heroes];
  const units: Unit[] = list.map((h, i) => createHeroUnit(h, enc.heroStarts[i] ?? enc.heroStarts[0]));
  const waves: WaveState[] = enc.waves.map((w) => ({ id: w.id, trigger: w.trigger, enemies: w.enemies, spawned: false }));
  const counts: Record<string, number> = {};
  for (const e of enc.enemies) counts[e.monster] = (counts[e.monster] ?? 0) + 1;
  const seen: Record<string, number> = {};
  for (const e of enc.enemies) {
    const n = (seen[e.monster] = (seen[e.monster] ?? 0) + 1);
    const unit = createMonsterUnit(e.monster, e, { id: `${e.monster}-${n}`, pack: e.pack, awake: e.awake ?? false, tag: e.tag, hidden: e.hidden });
    if (counts[e.monster] > 1) unit.name = `${unit.name} ${String.fromCharCode(64 + n)}`;
    units.push(unit);
  }
  return createBattleFromUnits({ width: enc.width, height: enc.height, tiles: enc.tiles.map((r) => [...r]), units, bag: { ...bag }, encounterId: enc.id, backdrop: enc.backdrop, waves, props: (enc.props ?? []).map((p) => ({ ...p })) });
}

export interface BattleParts {
  width: number;
  height: number;
  tiles?: string[][];
  /** Terrain id for an open map when `tiles` is omitted. */
  fill?: string;
  units: Unit[];
  bag?: Record<string, number>;
  encounterId?: string;
  /** Cutaway backdrop art id. */
  backdrop?: string;
  waves?: WaveState[];
  /** Scenery lying on the map; its tiles can't be entered. */
  props?: EncounterProp[];
}

/** Build a battle from raw parts (tests, the combat tester). Open grass unless tiles are given. */
export function createBattleFromUnits(p: BattleParts): BattleState {
  const tiles = p.tiles ?? Array.from({ length: p.height }, () => new Array<string>(p.width).fill(p.fill ?? 'grass'));
  return {
    encounterId: p.encounterId ?? 'custom',
    backdrop: p.backdrop ?? 'field',
    width: p.width,
    height: p.height,
    tiles,
    units: p.units,
    round: 0,
    order: [],
    turnIndex: -1,
    turn: null,
    initiative: [],
    outcome: 'ongoing',
    bag: p.bag ?? {},
    contributors: {},
    assists: [],
    waves: p.waves ?? [],
    props: p.props ?? [],
    waveReports: [],
    zones: [],
    zoneSeq: 0,
  };
}

// ---- outcome ----------------------------------------------------------------------

/**
 * Victory the instant the last enemy goes down (D-050), unless a reinforcement wave is waiting: then
 * the next one that comes on its own (cleared or round-triggered, lowest index first) joins instead
 * and the battle goes on. Defeat when every hero is down. Waves that spawn here are queued for
 * `takeWaveReports`, which the caller drains to show them.
 */
export function checkOutcome(s: BattleState): BattleOutcome {
  if (s.outcome !== 'ongoing') return s.outcome;
  if (livingUnits(s, 'enemy').length === 0) {
    const next = nextClearedWave(s);
    if (next) spawnWave(s, next);
    else s.outcome = 'victory';
  } else if (livingUnits(s, 'hero').length === 0) s.outcome = 'defeat';
  return s.outcome;
}

// ---- awareness (D-054) -----------------------------------------------------------

export const alertRange = (s: BattleState) => tuning().ai.alertBase + tuning().ai.alertGrowth * Math.max(0, s.round - 1);

/** Wake a unit and its whole pack. Returns ids that were newly woken. */
export function wakePack(s: BattleState, unit: Unit): string[] {
  const woke: string[] = [];
  for (const u of s.units) {
    if (u.side === unit.side && u.ai.pack === unit.ai.pack && !u.ai.awake && !u.knockedOut) {
      u.ai.awake = true;
      woke.push(u.id);
    }
  }
  return woke;
}

/** Idle enemies wake when a living hero is inside the alert range. Returns newly woken ids. */
export function updateAwareness(s: BattleState): string[] {
  const range = alertRange(s);
  const heroes = livingUnits(s, 'hero');
  const woke: string[] = [];
  for (const u of s.units) {
    if (u.side !== 'enemy' || u.ai.awake || u.knockedOut) continue;
    if (heroes.some((h) => manhattan(h, u) <= range)) woke.push(...wakePack(s, u));
  }
  return woke;
}

export function remember(u: Unit, kind: MemoryKind, subject: string, round: number): void {
  u.ai.memory.push({ kind, subject, round });
  if (u.ai.memory.length > 24) u.ai.memory.shift();
}

// ---- turn flow --------------------------------------------------------------------

/**
 * Re-roll initiative (D-045): d20 + Speed, ties to higher Speed, then heroes. One d20 per living unit, in `state.units`
 * order. A unit with the `extra-turn` trait then rolls once more per extra slot (after every unit's first roll, so battles
 * without the trait roll exactly as before) and appears in `order` once per slot.
 */
export function startRound(s: BattleState, rng: Rng): InitiativeEntry[] {
  s.round += 1;
  spawnRoundWaves(s);
  const entries = s.units
    .filter((u) => !u.knockedOut)
    .map((u, index) => {
      const natural = rng.d(20);
      const speed = effectiveStat(u, 'speed');
      const entry: InitiativeEntry = { unitId: u.id, natural, speed, total: natural + speed, text: `d20 ${natural} ${signed(speed)} = ${natural + speed}` };
      return { entry, index, hero: u.side === 'hero' };
    });
  for (const u of s.units) {
    if (u.knockedOut) continue;
    const slots = hasTrait(u, 'extra-turn')?.slots ?? 0;
    for (let k = 0; k < slots; k++) {
      const natural = rng.d(20);
      const speed = effectiveStat(u, 'speed');
      const entry: InitiativeEntry = { unitId: u.id, natural, speed, total: natural + speed, text: `d20 ${natural} ${signed(speed)} = ${natural + speed} (extra turn)` };
      entries.push({ entry, index: s.units.length + entries.length, hero: u.side === 'hero' });
    }
  }
  entries.sort((a, b) => b.entry.total - a.entry.total || b.entry.speed - a.entry.speed || Number(b.hero) - Number(a.hero) || a.index - b.index);
  s.initiative = entries.map((e) => e.entry);
  s.order = s.initiative.map((e) => e.unitId);
  s.turnIndex = -1;
  s.turn = null;
  return s.initiative;
}

/**
 * Actions a unit may take this turn: one, plus the `extra-action-if-stationary` trait's extra
 * actions (Steady Hands) while it has not moved. Moving, then, gives up the extra action.
 */
export function allowedActions(u: Unit, moved: boolean): number {
  const t = hasTrait(u, 'extra-action-if-stationary');
  return 1 + (t && !moved ? t.actions : 0);
}

/** Record one action used by the active unit; `acted` turns true once none are left. */
export function spendAction(s: BattleState, u: Unit): void {
  if (!s.turn || s.turn.unitId !== u.id) return;
  s.turn.actions += 1;
  s.turn.acted = s.turn.actions >= allowedActions(u, s.turn.moved);
}

export const activeUnit = (s: BattleState): Unit | null => (s.turn ? getUnit(s, s.turn.unitId) : null);

/** Tick conditions at the end of the active unit's own turn (D-043). Idempotent when no turn is active. */
export function endTurn(s: BattleState): TurnEvent[] {
  const events: TurnEvent[] = [];
  if (!s.turn) return events;
  const u = getUnit(s, s.turn.unitId);
  const extra = s.turn.extra === true;
  s.turn = null;
  if (extra) return events; // a later turn in the same round: durations, zones and resolve count once per round
  const kept = [];
  for (const c of u.conditions) {
    if (c.fresh) {
      delete c.fresh;
      kept.push(c);
      continue;
    }
    c.turns -= 1;
    if (c.turns <= 0) events.push({ type: 'expired', unitId: u.id, conditionId: c.id });
    else kept.push(c);
  }
  u.conditions = kept;
  events.push(...tickZones(s, u.id));
  // A boss's resolve against a strong condition wears off over its own turns.
  for (const id of Object.keys(u.resolve)) {
    u.resolve[id] -= 1;
    if (u.resolve[id] <= 0) delete u.resolve[id];
  }
  return events;
}

export interface TurnStart {
  /** The unit whose turn it now is, or null if the battle is over. */
  unitId: string | null;
  round: number;
  newRound: boolean;
  initiative: InitiativeEntry[] | null;
  /** Everything that happened on the way: round start, wake-ups, burns, skipped Held/KO'd turns, expiries. */
  events: TurnEvent[];
  outcome: BattleOutcome;
}

/**
 * Advance to the next unit that can act. Ends the previous turn if it was still open, starts a
 * new round (re-rolling initiative) when the order runs out, applies Burning at turn start,
 * and silently ends the turns of Held or knocked-out units (reporting them in `events`).
 */
export function startNextTurn(s: BattleState, rng: Rng): TurnStart {
  const events: TurnEvent[] = [];
  let newRound = false;
  let initiative: InitiativeEntry[] | null = null;
  const reportWaves = () => {
    for (const w of takeWaveReports(s)) events.push({ type: 'wave', waveId: w.waveId, unitIds: w.unitIds });
  };
  const finish = (unitId: string | null): TurnStart => {
    reportWaves();
    return { unitId, round: s.round, newRound, initiative, events, outcome: s.outcome };
  };

  events.push(...endTurn(s));
  if (checkOutcome(s) !== 'ongoing') return finish(null);

  for (let guard = 0; guard < 1000; guard++) {
    s.turnIndex += 1;
    if (s.turnIndex >= s.order.length) {
      initiative = startRound(s, rng);
      newRound = true;
      events.push({ type: 'round', round: s.round });
      reportWaves();
      events.push(...tickOrphanZones(s));
      const woke = updateAwareness(s);
      if (woke.length) events.push({ type: 'woke', unitIds: woke });
      s.turnIndex = 0;
      if (s.order.length === 0) return finish(null);
    }
    const u = getUnit(s, s.order[s.turnIndex]);
    if (u.knockedOut) {
      events.push({ type: 'skipped', unitId: u.id, reason: 'knocked-out' });
      continue;
    }
    if (u.side === 'enemy') {
      const woke = updateAwareness(s);
      if (woke.length) events.push({ type: 'woke', unitIds: woke });
    }
    const extra = s.order.slice(0, s.turnIndex).includes(u.id); // the extra-turn trait: this is the unit's later turn this round
    s.turn = { unitId: u.id, moved: false, acted: false, actions: 0, ...(extra ? { extra } : {}) };

    // Regeneration (the `regenerate` trait): heals at the start of the unit's first turn each round, until it is doused.
    const regen = extra || u.doused ? undefined : hasTrait(u, 'regenerate');
    if (regen && u.hp < u.maxHp) {
      const hpBefore = u.hp;
      u.hp = Math.min(u.maxHp, u.hp + regen.amount);
      events.push({ type: 'regen', unitId: u.id, healed: u.hp - hpBefore, hpBefore, hpAfter: u.hp });
    }

    // Damage over time (Burning, Poisoned): each condition hits at the start of the holder's turn.
    let downed = false;
    for (const c of extra ? [] : [...u.conditions]) {
      const def = getCondition(c.id);
      if (!def.dot || c.magnitude <= 0) continue;
      const hpBefore = u.hp;
      u.hp = Math.max(0, u.hp - absorbTempHp(u, c.magnitude).rest); // temporary HP takes it first
      const ko = u.hp === 0;
      let xp: ReturnType<typeof killXp> = [];
      let levelUps: ReturnType<typeof applyAwards> = [];
      let conditionsEnded: string[] = [];
      if (ko) {
        koUnit(u);
        if (u.side === 'enemy') {
          xp = killXp(s, u);
          levelUps = applyAwards(s, xp);
        }
      } else if (u.hp < hpBefore) conditionsEnded = endConditionsOnDamage(u);
      events.push({ type: 'dot', unitId: u.id, conditionId: c.id, damage: hpBefore - u.hp, hpBefore, hpAfter: u.hp, knockedOut: ko, xp, levelUps, conditionsEnded });
      if (ko) {
        downed = true;
        break;
      }
    }
    // Terrain zones: a unit starting its turn inside one is hit by it.
    if (!downed && !extra) {
      for (const hit of triggerZonesAtTurnStart(s, u, rng)) {
        events.push({ type: 'zone', unitId: u.id, zoneId: hit.zoneId, result: hit.result, xp: hit.xp, levelUps: hit.levelUps });
        if (u.knockedOut) {
          downed = true;
          break;
        }
      }
    }
    if (downed) {
      if (checkOutcome(s) !== 'ongoing') {
        s.turn = null;
        return finish(null);
      }
      events.push(...endTurn(s));
      continue;
    }
    // Held, Asleep: skip the turn (the condition still ticks down at its end).
    const skipper = u.conditions.find((c) => getCondition(c.id).skipsTurn);
    if (skipper) {
      events.push({ type: 'held', unitId: u.id, conditionId: skipper.id });
      events.push(...endTurn(s));
      events.push({ type: 'skipped', unitId: u.id, reason: 'condition', conditionId: skipper.id });
      continue;
    }
    return finish(u.id);
  }
  return finish(null);
}

// ---- movement ---------------------------------------------------------------------

export interface MoveResult {
  ok: boolean;
  error: string | null;
  path: Point[];
  cost: number;
  /** What terrain zones did to the unit on the way (once per zone per move). Show these in the box. */
  zoneHits: TargetResult[];
  /** XP the zone hits earned for the zone's caster, and the level-ups they caused. */
  xp: XpAward[];
  levelUps: LevelUpInfo[];
  /** Reinforcements that arrived because a zone hit cleared the field. */
  waves: WaveReport[];
}

/** Move the unit along the cheapest path. One move per turn when a turn is active (move + action, either order). */
export function moveUnit(s: BattleState, unitId: string, to: Point, rng?: Rng): MoveResult {
  const u = getUnit(s, unitId);
  const fail = (error: string): MoveResult => ({ ok: false, error, path: [], cost: 0, zoneHits: [], xp: [], levelUps: [], waves: [] });
  if (s.outcome !== 'ongoing') return fail('battle is over');
  if (u.knockedOut) return fail('knocked out');
  if (s.turn && s.turn.unitId !== unitId) return fail('not this unit\'s turn');
  if (s.turn?.moved) return fail('already moved this turn');
  if (s.turn && s.turn.actions >= 2) return fail('already used its extra action: cannot move');
  if (u.x === to.x && u.y === to.y) {
    if (s.turn) {
      s.turn.moved = true;
      s.turn.acted = s.turn.actions >= allowedActions(u, true);
    }
    return { ok: true, error: null, path: [], cost: 0, zoneHits: [], xp: [], levelUps: [], waves: [] };
  }
  if (isRooted(u)) return fail('rooted: cannot move');
  const path = findPath(s, u, to);
  if (!path) return fail('tile not reachable');
  const cost = path.reduce((sum, p) => sum + (Number.isFinite(costOf(s, u, p)) ? costOf(s, u, p) : 0), 0);
  const from = { x: u.x, y: u.y };
  u.x = to.x;
  u.y = to.y;
  if (s.turn) {
    s.turn.moved = true;
    s.turn.acted = s.turn.actions >= allowedActions(u, true);
  }
  // Zone effects need dice. Callers should pass their battle Rng; the fallback is seeded from the
  // battle state, so a move without one is still reproducible.
  const strikes = triggerZonesOnMove(s, u, from, path, rng ?? createRng(`move:${s.round}:${unitId}:${s.zoneSeq}:${to.x},${to.y}`));
  const xp = strikes.flatMap((h) => h.xp);
  checkOutcome(s);
  return { ok: true, error: null, path, cost, zoneHits: strikes.map((h) => h.result), xp, levelUps: strikes.flatMap((h) => h.levelUps), waves: takeWaveReports(s) };
}

function costOf(s: BattleState, u: Unit, p: Point): number {
  return stepCost(s, u, p.x, p.y);
}
