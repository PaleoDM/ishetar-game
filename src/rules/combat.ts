import { type AbilityDef, type CleanseSpec, type ConditionRider, type Point, getAbility, getCondition, getItem, getZone, isUntilBroken, tuning } from '../campaign';
import { type DiceSpec, formatDice, rollDice } from './dice';
import { checkOutcome, remember, spendAction } from './battle';
import { getUnit, inBounds, landAt, manhattan, pointKey } from './grid';
import { type BonusRoll, type TimingRoll, rollDamageEffect, rollRiderMagnitude, rollRiderTurns } from './roll';
import type { Rng } from './rng';
import { shapeTiles } from './shapes';
import type { Action, ActionResult, BattleState, TargetOutcome, TargetResult, Unit, XpAward } from './types';
import { abilityDamage, applyPlanned, endConditionsOnHit, hasCondition, hasTrait, planCondition } from './units';
import { applyDamage, blankTarget, condName } from './outcome';
import { placeZone, rollZoneTurns } from './zones';
import { takeWaveReports } from './waves';
import { isConcealed, revealOnTiles, revealUnit } from './hidden';
import { applyAwards, damageActionXp, enemyXpFactor, healActionXp, killXp, recordContribution, restoreActionXp, supportXpFactor } from './xp';

// ---- gates (power-curve 15.6) -------------------------------------------------------

/** Whether the unit has moved on the turn it is taking now. */
export const movedThisTurn = (s: BattleState, u: Unit): boolean => !!s.turn && s.turn.unitId === u.id && s.turn.moved;

/**
 * Why a unit cannot use an ability right now, going by its gates alone (null when it can): must not
 * have moved (Psychic Volley, Deathblow), must hold some conditions (Hidden), must hold none.
 */
export function gateError(actor: Unit, ability: AbilityDef, moved: boolean): string | null {
  const g = ability.gates;
  if (g.notMoved && moved) return 'Must not have moved';
  for (const id of g.userHas ?? []) if (!hasCondition(actor, id)) return `Needs ${getCondition(id).name}`;
  for (const id of g.userLacks ?? []) if (hasCondition(actor, id)) return `Not while ${getCondition(id).name}`;
  return null;
}

// ---- area preview (D-049) -----------------------------------------------------------

export interface AreaPreview {
  valid: boolean;
  error: string | null;
  inRange: boolean;
  /** Exact tiles the effect covers, clipped to the grid. Draw these before the player confirms. */
  tiles: Point[];
  /** Units that would be affected, respecting friendlyFire. Nearest the aim first. */
  unitIds: string[];
  enemyIds: string[];
  /** Same-side units affected (includes the caster when it would be). */
  allyIds: string[];
}

const posOf = (u: Unit, actor: Unit, origin: Point): Point => (u.id === actor.id ? origin : u);

/** Preview as if `actor` stood on `origin` (the AI evaluates hypothetical positions with this). */
export function previewAreaFrom(s: BattleState, actor: Unit, origin: Point, ability: AbilityDef, aim?: Point): AreaPreview {
  const bad = (error: string, inRange = false): AreaPreview => ({ valid: false, error, inRange, tiles: [], unitIds: [], enemyIds: [], allyIds: [] });
  const selfAimed = ability.target === 'self' || ability.shape === 'self';
  const a: Point | undefined = selfAimed ? origin : aim;
  if (!a) return bad('no target chosen');
  if (!inBounds(s, a.x, a.y)) return bad('off the map');

  const dist = manhattan(origin, a);
  let inRange = true;
  switch (ability.target) {
    case 'enemy':
      inRange = dist >= 1 && dist <= ability.range;
      break;
    case 'ally':
    case 'unit':
      inRange = dist <= ability.range;
      break;
    case 'ground':
      inRange = dist >= 1 && dist <= ability.range;
      break;
    case 'direction':
      inRange = dist >= 1;
      break;
    case 'self':
      break;
  }
  if (!inRange) return bad('out of range');

  // A concealed foe cannot be aimed at (rules/hidden.ts); the actor standing at `origin` may be what makes it visible.
  const unseen = (u: Unit): boolean => u.side !== actor.side && isConcealed(s, u, { id: actor.id, at: origin });
  const occupant = s.units.find((u) => {
    const p = posOf(u, actor, origin);
    return !u.fled && p.x === a.x && p.y === a.y && !unseen(u) && (!u.knockedOut || (ability.verb === 'heal' && u.side === actor.side));
  });
  if (ability.target === 'enemy' && (!occupant || occupant.side === actor.side)) return bad('needs an enemy target', true);
  if (ability.target === 'ally' && (!occupant || occupant.side !== actor.side)) return bad('needs an ally target', true);
  if (ability.target === 'unit' && !occupant) return bad('needs a unit target', true);

  const tiles = shapeTiles(s, ability.shape, origin, a, ability.range);
  const keys = new Set(tiles.map(pointKey));
  const canTouchKo = ability.verb === 'heal';
  const hit: Unit[] = [];
  for (const u of s.units) {
    if (u.fled || (u.knockedOut && !canTouchKo)) continue;
    const same = u.side === actor.side;
    if (ability.friendlyFire === 'enemies' && same) continue;
    if (ability.friendlyFire === 'allies' && !same) continue;
    if (u.knockedOut && !same) continue;
    if (ability.shape === 'single' && unseen(u)) continue; // an area still finds a concealed foe, a single target never does
    const p = posOf(u, actor, origin);
    const inArea = keys.has(pointKey(p)) || (ability.shape === 'self' && ability.friendlyFire === 'allies' && u.id === actor.id);
    if (inArea) hit.push(u);
  }
  hit.sort((u, v) => manhattan(posOf(u, actor, origin), a) - manhattan(posOf(v, actor, origin), a) || u.id.localeCompare(v.id));
  return {
    valid: true,
    error: null,
    inRange: true,
    tiles,
    unitIds: hit.map((u) => u.id),
    enemyIds: hit.filter((u) => u.side !== actor.side).map((u) => u.id),
    allyIds: hit.filter((u) => u.side === actor.side).map((u) => u.id),
  };
}

/** Preview an ability for a unit standing where it is now. Call this as the cursor moves. */
export function previewAbility(s: BattleState, actorId: string, abilityId: string, aim?: Point): AreaPreview {
  const actor = getUnit(s, actorId);
  const ability = getAbility(abilityId);
  const gated = gateError(actor, ability, movedThisTurn(s, actor));
  if (gated) return { valid: false, error: gated, inRange: false, tiles: [], unitIds: [], enemyIds: [], allyIds: [] };
  return previewAreaFrom(s, actor, actor, ability, aim);
}

/** Every legal aim for an ability from `origin`, with its area preview. */
export function aimsWithPreview(s: BattleState, actor: Unit, origin: Point, ability: AbilityDef): { aim: Point; preview: AreaPreview }[] {
  const out: { aim: Point; preview: AreaPreview }[] = [];
  const consider = (p: Point) => {
    if (!inBounds(s, p.x, p.y)) return;
    const preview = previewAreaFrom(s, actor, origin, ability, p);
    if (preview.valid) out.push({ aim: p, preview });
  };
  if (ability.target === 'self' || ability.shape === 'self') consider({ x: origin.x, y: origin.y });
  else if (ability.target === 'direction') {
    consider({ x: origin.x, y: origin.y - 1 });
    consider({ x: origin.x + 1, y: origin.y });
    consider({ x: origin.x, y: origin.y + 1 });
    consider({ x: origin.x - 1, y: origin.y });
  } else {
    const r = ability.range;
    for (let dy = -r; dy <= r; dy++)
      for (let dx = -r; dx <= r; dx++) if (Math.abs(dx) + Math.abs(dy) <= r) consider({ x: origin.x + dx, y: origin.y + dy });
  }
  return out;
}

/** Every legal aim tile for an ability from `origin` (highlight these when the player picks it). */
export function legalAims(s: BattleState, actor: Unit, origin: Point, ability: AbilityDef): Point[] {
  return aimsWithPreview(s, actor, origin, ability).map((a) => a.aim);
}

/** Legal aim tiles for the actor's current position. */
export function validTargets(s: BattleState, actorId: string, abilityId: string): Point[] {
  const actor = getUnit(s, actorId);
  const ability = getAbility(abilityId);
  if (gateError(actor, ability, movedThisTurn(s, actor))) return [];
  return legalAims(s, actor, actor, ability);
}

// ---- cleanse ----------------------------------------------------------------------

/** Conditions on `u` that a cleanse could remove, highest AI value first (the nastiest goes first). */
export function cleansable(u: Unit, spec: CleanseSpec): string[] {
  return u.conditions
    .filter((c) => {
      const def = getCondition(c.id);
      return spec.kinds.includes(def.kind) && (!spec.ids || spec.ids.includes(c.id));
    })
    .sort((a, b) => getCondition(b.id).aiValue - getCondition(a.id).aiValue)
    .map((c) => c.id);
}

/** Remove up to `count` matching conditions from the unit. Returns the removed ids, in order. */
function applyCleanse(u: Unit, spec: CleanseSpec): string[] {
  const found = cleansable(u, spec);
  const removed = spec.count === 'all' ? found : found.slice(0, spec.count);
  if (removed.length) u.conditions = u.conditions.filter((c) => !removed.includes(c.id));
  return removed;
}

// ---- validation ---------------------------------------------------------------------

/** Null if the action is legal right now, otherwise the reason it is not. */
export function validateAction(s: BattleState, actorId: string, action: Action): string | null {
  const actor = s.units.find((u) => u.id === actorId);
  if (!actor) return `unknown unit "${actorId}"`;
  if (s.outcome !== 'ongoing') return 'the battle is over';
  if (actor.knockedOut) return `${actor.name} is knocked out`;
  if (s.turn && s.turn.unitId !== actorId) return `it is not ${actor.name}'s turn`;
  if (s.turn?.acted) return `${actor.name} already acted this turn`;
  if (action.type === 'wait') return null;
  if (action.type === 'ability') {
    const ability = getAbility(action.abilityId);
    if (!actor.abilities.includes(ability.id)) return `${actor.name} does not know ${ability.name}`;
    const gated = gateError(actor, ability, movedThisTurn(s, actor));
    if (gated) return gated;
    if (ability.verb === 'terrain' && !ability.zone) return `${ability.name} places no terrain zone`;
    if (actor.mana < ability.cost) return `not enough Mana for ${ability.name}`;
    const p = previewAreaFrom(s, actor, actor, ability, action.target);
    return p.valid ? null : p.error;
  }
  const item = getItem(action.itemId);
  if (item.kind === 'key') return `${item.name} cannot be used`;
  if ((s.bag[item.id] ?? 0) < 1) return `no ${item.name} left`;
  const target = s.units.find((u) => u.id === (action.targetId ?? actorId));
  if (!target) return 'no such target';
  if (item.douse) {
    if (target.side === actor.side) return `${item.name} is poured on an enemy`;
    if (manhattan(actor, target) !== 1) return 'the target must be adjacent';
    if (target.knockedOut || target.fled) return `${target.name} is gone`;
    if (!hasTrait(target, 'regenerate') || target.doused) return `${target.name} has nothing to douse`;
    return null;
  }
  if (target.side !== actor.side) return 'items can only be used on allies';
  if (target.id !== actor.id && manhattan(actor, target) !== 1) return 'the target must be adjacent';
  if (target.fled) return `${target.name} is gone`;
  if (item.heal && !target.knockedOut && target.hp >= target.maxHp && !item.restoreMana && !item.cleanse && !item.condition) return `${target.name} is already at full HP`;
  if (item.heal && target.knockedOut && !item.revives) return `${item.name} cannot revive ${target.name}`;
  if (item.restoreMana && !item.heal && !item.cleanse && !item.condition && (target.knockedOut || target.mana >= target.maxMana)) return `${target.name} has full Mana`;
  if (item.cleanse && !item.heal && !item.restoreMana && !item.condition && cleansable(target, item.cleanse).length === 0) return `${target.name} has nothing to cleanse`;
  return null;
}

// ---- resolution ---------------------------------------------------------------------

function failure(s: BattleState, actor: Unit | undefined, actorId: string, action: Action, error: string): ActionResult {
  return {
    ok: false,
    error,
    actorId,
    actorName: actor?.name ?? actorId,
    action,
    abilityId: action.type === 'ability' ? action.abilityId : null,
    itemId: action.type === 'item' ? action.itemId : null,
    fx: 'none',
    rollKind: 'none',
    tiles: [],
    targets: [],
    manaSpent: 0,
    knockedOut: [],
    userGained: [],
    userLost: [],
    xp: [],
    levelUps: [],
    summary: error,
    readouts: [],
    outcome: s.outcome,
  };
}

function phrase(t: TargetResult): string {
  const cond = t.conditionsApplied.map((c) => `${condName(c.id)} ${c.turns}`).join(', ');
  let core: string;
  switch (t.outcome) {
    case 'hit':
      core = `hit for ${t.damage}`;
      break;
    case 'crit':
      core = `CRIT for ${t.damage}`;
      break;
    case 'miss':
      core = 'missed';
      break;
    case 'fail':
      core = `failed the save, ${t.damage} damage`;
      break;
    case 'saved':
      core = `saved, ${t.damage} damage`;
      break;
    case 'heal':
      core = t.revived ? `revived with ${t.healed} HP` : `+${t.healed} HP`;
      break;
    case 'restore':
      core = t.manaRestored > 0 || t.conditionsRemoved.length === 0 ? `+${t.manaRestored} Mana` : '';
      break;
    case 'buff':
      core = cond ? `gains ${cond}` : 'no change';
      break;
    default:
      core = 'no effect';
  }
  if (t.conditionsRemoved.length) {
    const removed = `cleansed of ${t.conditionsRemoved.map(condName).join(', ')}`;
    core = core ? `${core}, ${removed}` : removed;
  }
  if (cond && t.outcome !== 'buff') core += `, ${cond}`;
  if (t.conditionsEnded.length) core += `, ${t.conditionsEnded.map(condName).join(', ')} ends`;
  if (t.knockedOut) core += ', knocked out';
  return `${t.name} ${core}`;
}

function damageLine(spec: DiceSpec | null, bonus: BonusRoll[], t: TargetResult): string | null {
  if (!spec || t.outcome === 'miss' || t.outcome === 'none') return null;
  const extra = bonus.map((b) => ` + ${formatDice(b.dice)} ${condName(b.conditionId)}`).join('');
  const d = `${formatDice(spec)}${extra}`;
  if (t.outcome === 'crit') return `CRIT! ${d} maxed + re-rolled = ${t.damage}`;
  if (t.outcome === 'saved') return `${d} halved = ${t.damage}`;
  return `${d} = ${t.damage}`;
}

type XpCandidate = { t: TargetResult; amount: number; detail: string };

/**
 * Apply an action and report everything (rolls, damage, conditions, KOs, XP, level-ups).
 * Returns ok:false with `error` (and changes nothing) if the action is illegal.
 */
export function resolveAction(s: BattleState, actorId: string, action: Action, rng: Rng): ActionResult {
  const actor = s.units.find((u) => u.id === actorId);
  const err = validateAction(s, actorId, action);
  if (err || !actor) return failure(s, actor, actorId, action, err ?? 'unknown unit');

  if (action.type === 'wait') {
    if (s.turn && s.turn.unitId === actorId) s.turn.acted = true;
    return { ...failure(s, actor, actorId, action, ''), ok: true, error: null, summary: `${actor.name} waits.` };
  }
  if (action.type === 'item') return resolveItem(s, actor, action, rng);

  const ability = getAbility(action.abilityId);
  const preview = previewAreaFrom(s, actor, actor, ability, action.target);
  actor.mana -= ability.cost;
  spendAction(s, actor);

  const isHero = actor.side === 'hero';
  const activeId = s.turn?.unitId ?? null;
  const targets: TargetResult[] = [];
  const xpCandidates: XpCandidate[] = [];
  const newlyDown: Unit[] = [];
  const spec = ability.damage ? abilityDamage(ability, actor.level) : null;
  const support = supportXpFactor(s, actor);
  const xpTuning = tuning().xp.action;

  // A terrain ability has no per-unit effect: it places a zone (below) that acts when units move in.
  for (const id of ability.verb === 'terrain' ? [] : preview.unitIds) {
    const u = getUnit(s, id);
    const t = blankTarget(u, actor);
    const foe = u.side !== actor.side;
    const wasKo = u.knockedOut;

    if (ability.verb === 'damage' || ability.verb === 'debuff') {
      const fx = rollDamageEffect(rng, ability, actor, u, landAt(s, u.x, u.y));
      t.outcome = fx.outcome;
      t.roll = fx.roll;
      t.saveRoll = fx.saveRoll;
      t.damage = fx.damage;
      t.diceRolls = fx.diceRolls;
      if (fx.roll) t.lines.push(fx.roll.text);
      const dl = damageLine(spec, fx.bonus, t);
      if (dl) t.lines.push(dl);
      if (fx.saveRoll) t.lines.push(fx.saveRoll.text);
      if (t.damage > 0) applyDamage(u, t.damage, t, newlyDown);
      // An attack that hits spends what ends on a hit (Exposed). It goes before the rider, so an attack that Exposes does not undo itself.
      if ((fx.outcome === 'hit' || fx.outcome === 'crit') && !u.knockedOut) t.conditionsEnded.push(...endConditionsOnHit(u));
      // Cleanse comes before the rider ("strip Hidden, then Exposed"), and only when the effect lands.
      if (ability.cleanse && !u.knockedOut && (fx.outcome === 'hit' || fx.outcome === 'crit' || fx.outcome === 'fail')) {
        t.conditionsRemoved.push(...applyCleanse(u, ability.cleanse));
        for (const c of t.conditionsRemoved) t.lines.push(`${condName(c)} stripped from ${u.name}`);
      }
      if (fx.durationRoll) t.lines.push(`${condName(ability.condition?.id ?? '')}: ${timingLine(fx.durationRoll, 'turns')}`);
      if (fx.magnitudeRoll) t.lines.push(`${condName(ability.condition?.id ?? '')}: ${timingLine(fx.magnitudeRoll, 'a turn')}`);
      if (fx.condition && !u.knockedOut) {
        if (applyPlanned(u, fx.condition, activeId === u.id)) t.conditionsApplied.push({ id: fx.condition.id, turns: fx.condition.turns });
        if (fx.condition.weakenedFrom) t.lines.push(`${u.name} resists ${condName(fx.condition.weakenedFrom)}: ${condName(fx.condition.id)} instead`);
      }
      if (fx.conditionCancelled) {
        t.conditionsCancelled.push(fx.conditionCancelled);
        const why = fx.cancelReason === 'immune' ? 'resisted (immune)' : fx.cancelReason === 'resolve' ? 'resisted (resolve)' : 'cancelled by the save';
        t.lines.push(`${condName(fx.conditionCancelled)} ${why}`);
      }
      for (const c of t.conditionsApplied) t.lines.push(`${u.name} is ${condName(c.id)} for ${c.turns}`);
      for (const c of t.conditionsEnded) t.lines.push(`${condName(c)} ends`);
      // Awareness and contributions (D-051, D-054).
      if (isHero && foe) {
        u.ai.lastHitBy = actor.id;
        if (t.damage > 0 || t.conditionsApplied.length || t.conditionsRemoved.length) recordContribution(s, u, actor);
        xpCandidates.push({ t, amount: damageActionXp(fx.outcome, t.conditionsApplied.length > 0) * enemyXpFactor(actor, u), detail: `${ability.name} on ${u.name}` });
      } else if (!isHero && foe) {
        // enemy acting on a hero: the actor takes notes (Cunning units use them)
        if (fx.outcome === 'fail') remember(actor, 'save-failed', u.id, s.round);
        else if (fx.outcome === 'saved') remember(actor, 'save-passed', u.id, s.round);
        else if (fx.outcome === 'hit' || fx.outcome === 'crit') remember(actor, 'attack-hit', u.id, s.round);
        else remember(actor, 'attack-missed', u.id, s.round);
        u.ai.lastHitBy = actor.id;
      }
    } else if (ability.verb === 'heal') {
      const rolled = ability.heal ? rollDice(ability.heal, rng) : { total: 0, rolls: [] as number[] };
      const room = u.maxHp - u.hp;
      t.healed = Math.min(rolled.total, room);
      t.diceRolls = rolled.rolls;
      t.outcome = 'heal';
      if (t.healed > 0) {
        u.hp += t.healed;
        if (wasKo) {
          u.knockedOut = false;
          t.revived = true;
        }
        t.hpAfter = u.hp;
        t.lines.push(`+${t.healed} HP${t.revived ? ' (back on their feet)' : ''}`);
      }
      let cleansed = 0;
      if (ability.cleanse && !u.knockedOut) cleansed = doCleanse(s, actor, u, t, ability.cleanse);
      noteSupport(s, actor, u, 'heal', t.healed > 0 || cleansed > 0);
      xpCandidates.push({ t, amount: (healActionXp(t.healed) + xpTuning.cleanse * cleansed) * support, detail: `${ability.name} on ${u.name}` });
    } else if (ability.verb === 'restore') {
      const rolled = ability.restore ? rollDice(ability.restore, rng) : { total: 0, rolls: [] as number[] };
      t.manaRestored = ability.restore ? Math.min(rolled.total, u.maxMana - u.mana) : 0;
      t.outcome = 'restore';
      u.mana += t.manaRestored;
      t.manaAfter = u.mana;
      if (t.manaRestored > 0) t.lines.push(`+${t.manaRestored} Mana`);
      let cleansed = 0;
      if (ability.cleanse && !u.knockedOut) cleansed = doCleanse(s, actor, u, t, ability.cleanse);
      noteSupport(s, actor, u, 'buff', t.manaRestored > 0 || cleansed > 0);
      xpCandidates.push({ t, amount: (restoreActionXp(t.manaRestored) + xpTuning.cleanse * cleansed) * support, detail: `${ability.name} on ${u.name}` });
    } else if (ability.verb === 'buff') {
      t.outcome = 'buff';
      let cleansed = 0;
      if (ability.cleanse && !u.knockedOut) cleansed = doCleanse(s, actor, u, t, ability.cleanse);
      const took = ability.condition ? landBuff(u, ability.condition, actor.level, activeId === u.id, t, rng) : false;
      noteSupport(s, actor, u, 'buff', took || cleansed > 0);
      xpCandidates.push({ t, amount: ((took ? xpTuning.buffApplied : 0) + xpTuning.cleanse * cleansed) * support, detail: `${ability.name} on ${u.name}` });
    }
    targets.push(t);
  }

  // What using the ability does to its user: conditions that end on attacking (Hidden), consumed
  // conditions, and conditions gained afterwards (Deathblow leaves Azrael Exposed).
  const userLost: string[] = [];
  const userGained: { id: string; turns: number }[] = [];
  if (ability.verb === 'damage') {
    for (const c of actor.conditions) if (getCondition(c.id).endsOnAttack) userLost.push(c.id);
  }
  for (const cid of ability.afterUse.userLoses) if (hasCondition(actor, cid) && !userLost.includes(cid)) userLost.push(cid);
  if (userLost.length) actor.conditions = actor.conditions.filter((c) => !userLost.includes(c.id));
  if (!actor.knockedOut) {
    for (const rider of ability.afterUse.userGains) {
      const rt = rollRiderTurns(rng, rider, false);
      const plan = planCondition(actor, rider.id, rt.turns, rollRiderMagnitude(rng, rider, actor.level).magnitude);
      if (plan.landed && applyPlanned(actor, plan.landed, activeId === actor.id)) userGained.push({ id: plan.landed.id, turns: plan.landed.turns });
    }
  }

  // A zone is placed by a Terrain ability, or by a damage ability that leaves one behind (Entangle).
  let zonePlaced: ActionResult['zonePlaced'];
  let zoneRoll: TimingRoll | null = null;
  if (ability.zone) {
    const zt = rollZoneTurns(rng, ability.zone);
    zoneRoll = zt.roll;
    const zone = placeZone(s, actor, { id: ability.zone.id, turns: zt.turns }, preview.tiles, activeId === actor.id);
    zonePlaced = { zoneId: zone.zoneId, uid: zone.uid, tiles: zone.tiles, turns: zone.turnsLeft };
    if (isHero && ability.verb === 'terrain') xpCandidates.push({ t: blankTarget(actor, actor), amount: xpTuning.zonePlaced * support, detail: `${ability.name}` });
  }

  // Concealed foes: a `reveals` ability uncovers those on its tiles; area damage uncovers those it hurt (rules/hidden.ts).
  const revealed: string[] = [];
  if (ability.reveals) revealed.push(...revealOnTiles(s, actor.side, preview.tiles, 'ability'));
  for (const t of targets) {
    const u = getUnit(s, t.unitId);
    if (u.side !== actor.side && t.damage > 0 && u.hidden?.includes('damage') && revealUnit(u)) revealed.push(u.id);
  }

  const result = finish(s, actor, action, ability.id, null, ability.fx, ability.roll, ability.name, preview.tiles, targets, ability.cost, xpCandidates, newlyDown, userGained, userLost);
  if (revealed.length) {
    result.revealed = revealed;
    for (const id of revealed) result.readouts.push(`${getUnit(s, id).name} is revealed!`);
    result.summary += ` ${revealed.map((id) => getUnit(s, id).name).join(', ')} revealed!`;
  }
  if (zonePlaced) {
    const zoneName = getZone(zonePlaced.zoneId).name;
    result.zonePlaced = zonePlaced;
    // With targets the zone is told in the readouts (below); the summary line only changes when the zone was all the ability did.
    if (targets.length === 0) result.summary = result.summary.replace(' (no targets).', `: places ${zoneName} for ${zonePlaced.turns} turns.`);
    if (zoneRoll) result.readouts.push(`${zoneName}: ${timingLine(zoneRoll, 'turns')}`);
    result.readouts.push(`${zoneName} for ${zonePlaced.turns} turns`);
  }
  return result;
}

/** Cleanse one unit during an action: remove the conditions, note them, and count them for XP. */
function doCleanse(s: BattleState, actor: Unit, u: Unit, t: TargetResult, spec: CleanseSpec): number {
  const removed = applyCleanse(u, spec);
  t.conditionsRemoved.push(...removed);
  for (const c of removed) t.lines.push(`${condName(c)} removed from ${u.name}`);
  if (removed.length && u.side !== actor.side) {
    // Stripping an enemy's buff counts as having affected it (kill-bonus contribution).
    recordContribution(s, u, actor);
    u.ai.lastHitBy = actor.id;
  }
  return u.side === actor.side ? removed.length : 0;
}

/** Put a buff rider on a unit (a buff verb, or a tonic). Returns whether it took. A rider with dice (Barkskin's 1d4+2) rolls them here. */
function landBuff(u: Unit, rider: ConditionRider, sourceLevel: number, isActiveTurn: boolean, t: TargetResult, rng: Rng): boolean {
  const rt = rollRiderTurns(rng, rider, false);
  const rm = rollRiderMagnitude(rng, rider, sourceLevel);
  const plan = planCondition(u, rider.id, rt.turns, rm.magnitude);
  if (!plan.landed) return false;
  const took = applyPlanned(u, plan.landed, isActiveTurn);
  if (rt.roll) t.lines.push(`${condName(rider.id)}: ${timingLine(rt.roll, 'turns')}`);
  if (took) {
    t.conditionsApplied.push({ id: plan.landed.id, turns: plan.landed.turns });
    t.lines.push(isUntilBroken(plan.landed.turns) ? `${u.name} gains ${condName(plan.landed.id)}` : `${u.name} gains ${condName(plan.landed.id)} for ${plan.landed.turns}`);
  }
  return took;
}

/** "1d4+2 = 5 turns": a rolled duration or magnitude for the readout. */
function timingLine(r: TimingRoll, unit: string): string {
  const { count, sides, fixed } = r.dice;
  return `${count}d${sides}${fixed ? `${fixed > 0 ? '+' : ''}${fixed}` : ''} = ${r.total} ${unit}`;
}

/** Heals and buffs on an ally count as an assist this round, and enemies witness them. */
function noteSupport(s: BattleState, actor: Unit, target: Unit, kind: 'heal' | 'buff', effective: boolean): void {
  if (!effective || actor.side !== 'hero') return;
  if (target.id !== actor.id && target.side === actor.side) s.assists.push({ helperId: actor.id, allyId: target.id, round: s.round, kind });
  for (const foe of s.units) if (foe.side === 'enemy' && !foe.knockedOut) remember(foe, kind === 'heal' ? 'saw-heal' : 'saw-buff', actor.id, s.round);
}

function resolveItem(s: BattleState, actor: Unit, action: Extract<Action, { type: 'item' }>, rng: Rng): ActionResult {
  const item = getItem(action.itemId);
  const u = getUnit(s, action.targetId ?? actor.id);
  const t = blankTarget(u, actor);
  s.bag[item.id] -= 1;
  spendAction(s, actor);
  if (item.douse) {
    u.doused = true;
    t.outcome = 'douse';
    t.lines.push(`${actor.name} pours ${item.name} over ${u.name}.`);
    return finish(s, actor, action, null, item.id, 'none', 'none', item.name, [{ x: u.x, y: u.y }], [t], 0, [], [], [], []);
  }
  const xp: XpCandidate[] = [];
  const support = supportXpFactor(s, actor);
  const xpTuning = tuning().xp.action;
  if (item.heal) {
    const rolled = rollDice(item.heal, rng);
    t.healed = Math.min(rolled.total, u.maxHp - u.hp);
    t.outcome = 'heal';
    const wasKo = u.knockedOut;
    u.hp += t.healed;
    if (wasKo && t.healed > 0) {
      u.knockedOut = false;
      t.revived = true;
    }
    t.hpAfter = u.hp;
    t.lines.push(`+${t.healed} HP${t.revived ? ' (back on their feet)' : ''}`);
    noteSupport(s, actor, u, 'heal', t.healed > 0);
    xp.push({ t, amount: healActionXp(t.healed) * support, detail: `${item.name} on ${u.name}` });
  }
  if (item.restoreMana) {
    const rolled = rollDice(item.restoreMana, rng);
    t.manaRestored = Math.min(rolled.total, u.maxMana - u.mana);
    t.outcome = 'restore';
    u.mana += t.manaRestored;
    t.manaAfter = u.mana;
    t.lines.push(`+${t.manaRestored} Mana`);
    noteSupport(s, actor, u, 'buff', t.manaRestored > 0);
    xp.push({ t, amount: restoreActionXp(t.manaRestored) * support, detail: `${item.name} on ${u.name}` });
  }
  if (item.cleanse && !u.knockedOut) {
    const cleansed = doCleanse(s, actor, u, t, item.cleanse);
    if (t.outcome === 'none') t.outcome = 'restore';
    noteSupport(s, actor, u, 'buff', cleansed > 0);
    xp.push({ t, amount: xpTuning.cleanse * cleansed * support, detail: `${item.name} on ${u.name}` });
  }
  if (item.condition && !u.knockedOut) {
    const took = landBuff(u, item.condition, actor.level, s.turn?.unitId === u.id, t, rng);
    if (t.outcome === 'none') t.outcome = 'buff';
    noteSupport(s, actor, u, 'buff', took);
    xp.push({ t, amount: took ? xpTuning.buffApplied * support : 0, detail: `${item.name} on ${u.name}` });
  }
  return finish(s, actor, action, null, item.id, 'none', 'none', item.name, [{ x: u.x, y: u.y }], [t], 0, xp, [], [], []);
}

function finish(
  s: BattleState,
  actor: Unit,
  action: Action,
  abilityId: string | null,
  itemId: string | null,
  fx: ActionResult['fx'],
  rollKind: ActionResult['rollKind'],
  label: string,
  tiles: Point[],
  targets: TargetResult[],
  manaSpent: number,
  xpCandidates: XpCandidate[],
  newlyDown: Unit[],
  userGained: { id: string; turns: number }[],
  userLost: string[],
): ActionResult {
  const awards: XpAward[] = [];
  if (actor.side === 'hero') {
    // Area XP (D-051): full for the first (best) target, half for each extra. Candidates are only ever
    // foes the hero hit or allies it helped, so friendly fire (which earns nothing) never gets here.
    const useful = xpCandidates.filter((c) => c.amount > 0).sort((a, b) => b.amount - a.amount);
    useful.forEach((c, i) => {
      const amount = Math.round(c.amount * (i === 0 ? 1 : tuning().xp.areaExtraTargetFactor));
      if (amount > 0) awards.push({ unitId: actor.id, amount, reason: 'action', detail: c.detail });
    });
    for (const u of newlyDown) if (u.side === 'enemy') awards.push(...killXp(s, u));
  }
  const levelUps = applyAwards(s, awards);
  const outcome = checkOutcome(s);
  const waves = takeWaveReports(s);

  const own = awards.filter((a) => a.unitId === actor.id).reduce((n, a) => n + a.amount, 0);
  const body = targets.map(phrase).join('; ');
  let summary = `${actor.name} uses ${label}${targets.length ? `: ${body}` : ' (no targets)'}.`;
  for (const g of userGained) summary += ` ${actor.name} is ${condName(g.id)} for ${g.turns}.`;
  for (const l of userLost) summary += ` ${actor.name} loses ${condName(l)}.`;
  const others = awards.filter((a) => a.unitId !== actor.id);
  if (own > 0) summary += ` ${actor.name} +${own} XP.`;
  for (const a of others) summary += ` ${getUnit(s, a.unitId).name} +${a.amount} XP.`;
  for (const l of levelUps) summary += ` ${l.name} reached level ${l.to}!`;
  if (waves.length) summary += ' Reinforcements arrive!';
  if (outcome === 'victory') summary += ' Victory!';
  if (outcome === 'defeat') summary += ' Defeat...';

  const readouts: string[] = [];
  for (const t of targets) for (const line of t.lines) readouts.push(targets.length > 1 ? `${t.name}: ${line}` : line);

  return {
    ok: true,
    error: null,
    actorId: actor.id,
    actorName: actor.name,
    action,
    abilityId,
    itemId,
    fx,
    rollKind,
    tiles,
    targets,
    manaSpent,
    knockedOut: newlyDown.map((u) => u.id),
    userGained,
    userLost,
    xp: awards,
    levelUps,
    summary,
    readouts,
    ...(waves.length ? { waveSpawned: waves[0].waveId, waveUnitIds: waves.flatMap((w) => w.unitIds) } : {}),
    outcome,
  };
}

export type { TargetOutcome };
