import { type ZoneDef, getZone } from '../campaign';
import { type DiceSpec, rollDice } from './dice';
import { landAt } from './grid';
import { applyDamage, blankTarget, condName } from './outcome';
import { type TimingRoll, halfDamage, rollSaveAgainst } from './roll';
import type { Rng } from './rng';
import type { BattleState, LevelUpInfo, Point, TargetResult, TurnEvent, Unit, XpAward, ZoneInstance } from './types';
import { effectiveStat, incomingDamage } from './units';
import { killXp, recordContribution, settleAwards } from './xp';

/**
 * TERRAIN ZONES (Entangle). A zone is placed on the tiles of an ability's shape.
 * It lasts a few of its caster's turns, adds to the cost of entering its tiles (see grid.ts),
 * and can hurt whoever it `affects`: once per move that enters it, and
 * at the start of the turn of a unit standing inside. Zone damage is credited to the caster.
 */

export interface ZoneStrike {
  zoneId: string;
  result: TargetResult;
  xp: XpAward[];
  levelUps: LevelUpInfo[];
}

const onTile = (tiles: Point[], p: Point) => tiles.some((t) => t.x === p.x && t.y === p.y);

/** How many turns a zone lasts when placed: its fixed number, or its dice rolled now (Entangle's 1d4). */
export function rollZoneTurns(rng: Rng, zone: { turns: number; turnsDice?: DiceSpec }): { turns: number; roll: TimingRoll | null } {
  if (!zone.turnsDice) return { turns: zone.turns, roll: null };
  const r = rollDice(zone.turnsDice, rng);
  return { turns: Math.max(1, r.total), roll: { dice: zone.turnsDice, rolls: r.rolls, total: r.total } };
}

/** Every tile within `radius` steps of `center`, not counting `center` itself (a diamond), clipped to the map: the area of a zone that follows its caster. */
export function diamondTiles(s: { width: number; height: number }, center: Point, radius: number): Point[] {
  const out: Point[] = [];
  for (let dy = -radius; dy <= radius; dy++)
    for (let dx = -radius; dx <= radius; dx++) {
      if ((dx === 0 && dy === 0) || Math.abs(dx) + Math.abs(dy) > radius) continue;
      const x = center.x + dx;
      const y = center.y + dy;
      if (x >= 0 && y >= 0 && x < s.width && y < s.height) out.push({ x, y });
    }
  return out;
}

/** A caster moved: its following zones (Spirit Guardians) move with it. Nobody is struck by this: only a unit's own move triggers a zone. */
export function refollowZones(s: BattleState, caster: Unit): void {
  for (const z of s.zones) {
    const f = getZone(z.zoneId).follows;
    if (f && z.casterId === caster.id) z.tiles = diamondTiles(s, caster, f.radius);
  }
}

/** A following zone ends the moment its caster is knocked out (D-289). */
export function pruneFollowerZones(s: BattleState): void {
  if (!s.zones.length) return;
  s.zones = s.zones.filter((z) => {
    if (!getZone(z.zoneId).follows) return true;
    const caster = s.units.find((u) => u.id === z.casterId);
    return !!caster && !caster.knockedOut;
  });
}

/** Place a zone on tiles. A new zone of the same id from the same caster replaces its old one. A following zone ignores `tiles` and covers its diamond. */
export function placeZone(s: BattleState, caster: Unit, zone: { id: string; turns: number }, tiles: Point[], isActiveTurn: boolean): ZoneInstance {
  s.zones = s.zones.filter((z) => !(z.zoneId === zone.id && z.casterId === caster.id));
  const follows = getZone(zone.id).follows;
  if (follows) tiles = diamondTiles(s, caster, follows.radius);
  s.zoneSeq += 1;
  const placed: ZoneInstance = {
    uid: `${zone.id}#${s.zoneSeq}`,
    zoneId: zone.id,
    tiles: tiles.map((t) => ({ x: t.x, y: t.y })),
    casterId: caster.id,
    side: caster.side,
    magic: effectiveStat(caster, 'magic'),
    turnsLeft: zone.turns,
    fresh: isActiveTurn,
  };
  s.zones.push(placed);
  return placed;
}

/** Whether the zone's harmful effects reach this unit (`affects` is relative to the caster's side). */
export function zoneAffects(zone: ZoneInstance, def: ZoneDef, u: Unit): boolean {
  if (def.groundOnly && u.moveType === 'flying') return false;
  return def.affects === 'allies' ? u.side === zone.side : u.side !== zone.side;
}

/** At the end of a caster's own turn its zones tick down, skipping the turn they were cast on. */
export function tickZones(s: BattleState, casterId: string): TurnEvent[] {
  const events: TurnEvent[] = [];
  s.zones = s.zones.filter((z) => {
    if (z.casterId !== casterId) return true;
    if (z.fresh) {
      z.fresh = false;
      return true;
    }
    z.turnsLeft -= 1;
    if (z.turnsLeft > 0) return true;
    events.push({ type: 'zone-expired', zoneId: z.zoneId, uid: z.uid });
    return false;
  });
  return events;
}

/**
 * A caster that is down never takes another turn, so its zones tick once per round instead
 * (called when a round starts).
 */
export function tickOrphanZones(s: BattleState): TurnEvent[] {
  const events: TurnEvent[] = [];
  s.zones = s.zones.filter((z) => {
    const caster = s.units.find((u) => u.id === z.casterId);
    if (caster && !caster.knockedOut) return true;
    z.turnsLeft -= 1;
    if (z.turnsLeft > 0) return true;
    events.push({ type: 'zone-expired', zoneId: z.zoneId, uid: z.uid });
    return false;
  });
  return events;
}

/** One zone effect on one unit: save if the zone allows one, damage, credit to the caster. */
function strike(s: BattleState, zone: ZoneInstance, def: ZoneDef, u: Unit, spec: DiceSpec | undefined, rng: Rng): ZoneStrike | null {
  if (!spec) return null;
  const caster = s.units.find((v) => v.id === zone.casterId) ?? u;
  const t = blankTarget(u, caster);
  t.friendlyFire = false;
  let passed = false;
  t.outcome = 'hit';
  if (def.save) {
    const roll = rollSaveAgainst(rng, zone.magic, u, landAt(s, u.x, u.y));
    t.roll = roll;
    t.lines.push(roll.text);
    passed = roll.success;
    t.outcome = passed ? 'saved' : 'fail';
  }
  const newlyDown: Unit[] = [];
  const rolled = rollDice(spec, rng);
  t.diceRolls = rolled.rolls;
  t.damage = incomingDamage(u, passed ? halfDamage(Math.max(1, rolled.total)) : Math.max(1, rolled.total));
  t.lines.push(`${def.name}: ${t.damage} damage`);
  applyDamage(u, t.damage, t, newlyDown);
  for (const c of t.conditionsEnded) t.lines.push(`${condName(c)} ends`);

  // A zone's hit is not a hero's action, so it earns no action XP (D-207); it does count as helping, for the kill bonus.
  let xp: XpAward[] = [];
  if (caster.side === 'hero' && u.side !== caster.side) {
    u.ai.lastHitBy = caster.id;
    if (t.damage > 0 || t.conditionsApplied.length) recordContribution(s, u, caster);
    for (const down of newlyDown) xp.push(...killXp(s, down));
    xp = settleAwards(s, xp);
  }
  const levelUps: LevelUpInfo[] = [];
  return { zoneId: zone.zoneId, result: t, xp, levelUps };
}

/**
 * A move that steps onto a zone's tiles from outside it triggers the zone's entry damage and
 * condition, once per move per zone (not per tile), if the zone affects the unit.
 */
export function triggerZonesOnMove(s: BattleState, u: Unit, from: Point, path: Point[], rng: Rng): ZoneStrike[] {
  const out: ZoneStrike[] = [];
  for (const zone of [...s.zones]) {
    if (u.knockedOut) break;
    const def = getZone(zone.zoneId);
    if (!zoneAffects(zone, def, u)) continue;
    if (onTile(zone.tiles, from) || !path.some((p) => onTile(zone.tiles, p))) continue;
    const hit = strike(s, zone, def, u, def.damageOnEnter, rng);
    if (hit) out.push(hit);
  }
  return out;
}

/** A unit that starts its turn inside a zone takes the zone's turn-start damage and condition. */
export function triggerZonesAtTurnStart(s: BattleState, u: Unit, rng: Rng): ZoneStrike[] {
  const out: ZoneStrike[] = [];
  for (const zone of [...s.zones]) {
    if (u.knockedOut) break;
    const def = getZone(zone.zoneId);
    if (!zoneAffects(zone, def, u) || !onTile(zone.tiles, u)) continue;
    const hit = strike(s, zone, def, u, def.damageAtTurnStart, rng);
    if (hit) out.push(hit);
  }
  return out;
}

/** Zones a unit would be hurt by if it ended a move on `dest` (for the AI): total `aiAvoid` points. */
export function zoneDanger(s: BattleState, u: Unit, dest: Point): number {
  let total = 0;
  for (const zone of s.zones) {
    const def = getZone(zone.zoneId);
    if (!def.damageOnEnter && !def.damageAtTurnStart) continue;
    if (onTile(zone.tiles, dest) && zoneAffects(zone, def, u)) total += def.aiAvoid;
  }
  return total;
}

