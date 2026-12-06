import { type AbilityDef, type CleanseSpec, type ConditionRider, type Point, abilityHeal, getAbility, getCondition, getItem, getZone, isUntilBroken } from '../campaign';
import { type DiceSpec, formatDice, rollDice } from './dice';
import { checkOutcome, remember, spendAction } from './battle';
import { getUnit, inBounds, landAt, manhattan, pointKey } from './grid';
import { type BonusRoll, type RollMods, type TimingRoll, rollDamageEffect, rollRiderMagnitude, rollRiderTurns } from './roll';
import type { Rng } from './rng';
import { shapeTiles } from './shapes';
import type { Action, ActionResult, BattleState, GearProc, TargetOutcome, TargetResult, Unit, XpAward } from './types';
import { abilityDamage, applyPlanned, endConditionsOnHit, hasCondition, incomingDamage, planCondition } from './units';
import { applyDamage, blankTarget, condName } from './outcome';
import { placeZone, rollZoneTurns } from './zones';
import { takeWaveReports } from './waves';
import { type XpTally, actionXp, killXp, recordContribution, settleAwards } from './xp';

// ---- gates (power-curve 15.6) -------------------------------------------------------

/** Whether the unit has moved on the turn it is taking now. */
export const movedThisTurn = (s: BattleState, u: Unit): boolean => !!s.turn && s.turn.unitId === u.id && s.turn.moved;

/** Why a unit cannot use an ability right now, going by its gates alone (null when it can): must hold none of `userLacks` (Hide). */
export function gateError(actor: Unit, ability: AbilityDef, moved: boolean): string | null {
  void moved;
  const g = ability.gates;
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
  const selfAimed = ability.target === 'self';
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
      inRange = dist <= ability.range;
      break;
    case 'ground':
      inRange = dist >= 1 && dist <= ability.range;
      break;
    case 'self':
      break;
  }
  if (!inRange) return bad('out of range');

  const occupant = s.units.find((u) => {
    const p = posOf(u, actor, origin);
    return !u.fled && p.x === a.x && p.y === a.y && (!u.knockedOut || (ability.verb === 'heal' && u.side === actor.side));
  });
  if (ability.target === 'enemy' && (!occupant || occupant.side === actor.side)) return bad('needs an enemy target', true);
  if (ability.target === 'ally' && (!occupant || occupant.side !== actor.side)) return bad('needs an ally target', true);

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
    const p = posOf(u, actor, origin);
    if (keys.has(pointKey(p))) hit.push(u);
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
/** The ability whose effects an action actually plays: a Flurry of Blows plays its blow (Punch); anything else plays itself. */
const blowOf = (a: AbilityDef): AbilityDef => (a.flurry ? getAbility(a.flurry.ability) : a);

export function previewAbility(s: BattleState, actorId: string, abilityId: string, aim?: Point): AreaPreview {
  const actor = getUnit(s, actorId);
  const outer = getAbility(abilityId);
  const ability = blowOf(outer);
  const gated = s.turn?.flurry?.abilityId === outer.id ? null : gateError(actor, outer, movedThisTurn(s, actor));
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
  if (ability.target === 'self') consider({ x: origin.x, y: origin.y });
  else {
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
  const outer = getAbility(abilityId);
  if (s.turn?.flurry?.abilityId !== outer.id && gateError(actor, outer, movedThisTurn(s, actor))) return [];
  return legalAims(s, actor, actor, blowOf(outer));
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

/** Remove every matching condition from the unit, never just some (D-261). Returns the removed ids, nastiest first. */
function applyCleanse(u: Unit, spec: CleanseSpec): string[] {
  const removed = cleansable(u, spec);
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
  if (s.turn?.acted && !s.turn.flurry) return `${actor.name} already acted this turn`;
  if (action.type === 'wait') return null;
  if (s.turn?.flurry) {
    // Mid-Flurry: the only thing to do is the next blow (or give the rest up by waiting).
    if (action.type !== 'ability' || action.abilityId !== s.turn.flurry.abilityId) return 'flurry-in-progress';
    const p = previewAreaFrom(s, actor, actor, blowOf(getAbility(action.abilityId)), action.target);
    return p.valid ? null : p.error;
  }
  if (action.type === 'ability') {
    const ability = getAbility(action.abilityId);
    if (!actor.abilities.includes(ability.id)) return `${actor.name} does not know ${ability.name}`;
    const gated = gateError(actor, ability, movedThisTurn(s, actor));
    if (gated) return gated;
    if (actor.mana < ability.cost) return `not enough Mana for ${ability.name}`;
    const p = previewAreaFrom(s, actor, actor, blowOf(ability), action.target);
    return p.valid ? null : p.error;
  }
  const item = getItem(action.itemId);
  if ((s.bag[item.id] ?? 0) < 1) return `no ${item.name} left`;
  const target = s.units.find((u) => u.id === (action.targetId ?? actorId));
  if (!target) return 'no such target';
  if (target.side !== actor.side) return 'items can only be used on allies';
  if (target.id !== actor.id && manhattan(actor, target) !== 1) return 'the target must be adjacent';
  if (target.fled) return `${target.name} is gone`;
  if (item.heal && !target.knockedOut && target.hp >= target.maxHp && !item.restoreMana && !item.cleanse) return `${target.name} is already at full HP`;
  if (item.heal && target.knockedOut && !item.revives) return `${item.name} cannot revive ${target.name}`;
  if (item.restoreMana && !item.heal && !item.cleanse && (target.knockedOut || target.mana >= target.maxMana)) return `${target.name} has full Mana`;
  if (item.cleanse && !item.heal && !item.restoreMana && cleansable(target, item.cleanse).length === 0) return `${target.name} has nothing to cleanse`;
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
    gear: [],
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

function damageLine(spec: DiceSpec | null, bonus: BonusRoll[], t: TargetResult, flat = 0): string | null {
  if (!spec || t.outcome === 'miss' || t.outcome === 'none') return null;
  const extra = bonus.map((b) => ` + ${formatDice(b.dice)} ${condName(b.conditionId)}`).join('') + (flat ? ` + ${flat} rune` : '');
  const d = `${formatDice(spec)}${extra}`;
  if (t.outcome === 'crit') return `CRIT! ${d} maxed + re-rolled = ${t.damage}`;
  if (t.outcome === 'saved') return `${d} halved = ${t.damage}`;
  return `${d} = ${t.damage}`;
}

// ---- once-a-battle gear (D-210) --------------------------------------------------------------

/** The unit's once-a-battle gear of this kind, if it has it and has not used it yet this battle. */
function freshGear(u: Unit, kind: GearProc['kind']): { amount: number } | undefined {
  if (u.spent.includes(kind)) return undefined;
  return u.traits.find((t) => t.kind === kind) as { amount: number } | undefined;
}

/** Mark the unit's gear of this kind as used up for the battle and report it. */
function spendGear(u: Unit, kind: GearProc['kind'], amount: number, procs: GearProc[]): void {
  u.spent.push(kind);
  if (amount > 0 && u.gear) procs.push({ unitId: u.id, gearId: u.gear, kind, amount });
}

/**
 * Apply an action and report everything (rolls, damage, conditions, KOs, XP, level-ups).
 * Returns ok:false with `error` (and changes nothing) if the action is illegal.
 */
export function resolveAction(s: BattleState, actorId: string, action: Action, rng: Rng): ActionResult {
  const actor = s.units.find((u) => u.id === actorId);
  const err = validateAction(s, actorId, action);
  if (err || !actor) return failure(s, actor, actorId, action, err ?? 'unknown unit');

  if (action.type === 'wait') {
    if (s.turn && s.turn.unitId === actorId) {
      s.turn.acted = true;
      delete s.turn.flurry; // the rest of a Flurry is given up
    }
    return { ...failure(s, actor, actorId, action, ''), ok: true, error: null, summary: `${actor.name} waits.` };
  }
  if (action.type === 'item') return resolveItem(s, actor, action, rng);

  const outer = getAbility(action.abilityId);
  // A Flurry of Blows (D-300) plays its blow's effects. The first blow pays and uses the action; the later ones are free.
  const continuing = !!outer.flurry && s.turn?.unitId === actorId && s.turn.flurry?.abilityId === outer.id;
  const ability = blowOf(outer);
  const paid = continuing ? 0 : outer.cost;
  const preview = previewAreaFrom(s, actor, actor, ability, action.target);
  actor.mana -= paid;
  if (!continuing) spendAction(s, actor);
  let flurryLeft = 0;
  if (outer.flurry && !continuing && s.turn?.unitId === actorId) s.turn.flurryXp = 0;
  if (outer.flurry && s.turn?.unitId === actorId) {
    flurryLeft = (continuing ? (s.turn.flurry as { left: number }).left : outer.flurry.blows) - 1;
    if (flurryLeft > 0) s.turn.flurry = { abilityId: outer.id, left: flurryLeft };
    else delete s.turn.flurry;
  }

  const isHero = actor.side === 'hero';
  const activeId = s.turn?.unitId ?? null;
  const targets: TargetResult[] = [];
  const newlyDown: Unit[] = [];
  const spec = ability.damage ? abilityDamage(ability, actor.level) : null;
  const procs: GearProc[] = [];
  const hostile = ability.verb === 'damage' || ability.verb === 'debuff';
  const tally: XpTally = {
    targets: [],
    workedLabel: ability.verb === 'damage' ? 'hit' : ability.verb === 'debuff' ? 'debuff' : ability.verb === 'heal' ? 'heal' : 'buff',
    failedLabel: ability.roll === 'attack' ? 'miss' : 'resisted',
    spent: paid,
    detail: outer.name,
    ...(outer.flurry ? { flurry: true } : {}),
  };
  // Ambusher's Ring: +Attack on the first attack each battle. Healer's Pendant: +1 to the first heal.
  const ringTrait = hostile && ability.roll === 'attack' ? freshGear(actor, 'first-attack-bonus') : undefined;
  const pendantTrait = ability.verb === 'heal' ? freshGear(actor, 'first-heal-bonus') : undefined;
  let healBonusUsed = false;

  for (const id of preview.unitIds) {
    const u = getUnit(s, id);
    const t = blankTarget(u, actor);
    const foe = u.side !== actor.side;
    const wasKo = u.knockedOut;

    // Aegis (D-461): the next enemy ability aimed at its holder has no effect (no roll, no damage, no condition), and it is spent.
    const aegis = foe && (ability.verb === 'damage' || ability.verb === 'debuff') ? u.conditions.find((c) => getCondition(c.id).blocksAbility) : undefined;
    if (aegis) {
      u.conditions = u.conditions.filter((c) => c !== aegis);
      t.conditionsEnded.push(aegis.id);
      t.lines.push(`${condName(aegis.id)} turns the ${outer.name} aside`, `${condName(aegis.id)} ends`);
      if (isHero && foe) tally.targets.push({ foe: u, worked: false, affected: false });
      targets.push(t);
      continue;
    }

    if (ability.verb === 'damage' || ability.verb === 'debuff') {
      // Wardstone: +Resilience on the target's first save of the battle (only a save the ability actually rolls).
      const wardTrait = ability.roll === 'save' ? freshGear(u, 'first-save-bonus') : undefined;
      const mods: RollMods = { attackBonus: ringTrait?.amount ?? 0, saveBonus: wardTrait?.amount ?? 0 };
      const fx = rollDamageEffect(rng, ability, actor, u, landAt(s, u.x, u.y), mods);
      if (wardTrait && fx.roll?.kind === 'save') spendGear(u, 'first-save-bonus', wardTrait.amount, procs);
      t.outcome = fx.outcome;
      t.roll = fx.roll;
      t.damage = incomingDamage(u, fx.damage);
      t.diceRolls = fx.diceRolls;
      if (fx.roll) t.lines.push(fx.roll.text);
      const dl = damageLine(spec, fx.bonus, t, fx.flat);
      if (dl) t.lines.push(dl);
      if (t.damage > 0) applyDamage(u, t.damage, t, newlyDown);
      // An attack that hits spends what ends on a hit (Exposed). It goes before the rider, so an attack that Exposes does not undo itself.
      if ((fx.outcome === 'hit' || fx.outcome === 'crit') && !u.knockedOut) t.conditionsEnded.push(...endConditionsOnHit(u));
      if (fx.durationRoll) t.lines.push(`${condName(ability.condition?.id ?? '')}: ${timingLine(fx.durationRoll, 'turns')}`);
      if (fx.magnitudeRoll) t.lines.push(`${condName(ability.condition?.id ?? '')}: ${timingLine(fx.magnitudeRoll, 'a turn')}`);
      if (fx.condition && !u.knockedOut) {
        if (applyPlanned(u, fx.condition, activeId === u.id)) t.conditionsApplied.push({ id: fx.condition.id, turns: fx.condition.turns });
      }
      if (fx.conditionCancelled) {
        t.conditionsCancelled.push(fx.conditionCancelled);
        const why = 'cancelled by the save';
        t.lines.push(`${condName(fx.conditionCancelled)} ${why}`);
      }
      for (const c of t.conditionsApplied) t.lines.push(`${u.name} is ${condName(c.id)} for ${c.turns}`);
      for (const c of t.conditionsEnded) t.lines.push(`${condName(c)} ends`);
      // Awareness and contributions (D-051, D-054).
      if (isHero && foe) {
        u.ai.lastHitBy = actor.id;
        if (t.damage > 0 || t.conditionsApplied.length || t.conditionsRemoved.length) recordContribution(s, u, actor);
        const landed = fx.outcome === 'hit' || fx.outcome === 'crit' || fx.outcome === 'fail';
        tally.targets.push({ foe: u, worked: landed, affected: landed || (fx.outcome === 'saved' && (t.damage > 0 || t.conditionsApplied.length > 0)) });
      } else if (!isHero && foe) {
        // enemy acting on a hero: the actor takes notes (Cunning units use them)
        if (fx.outcome === 'fail') remember(actor, 'save-failed', u.id, s.round);
        else if (fx.outcome === 'saved') remember(actor, 'save-passed', u.id, s.round);
        else if (fx.outcome === 'hit' || fx.outcome === 'crit') remember(actor, 'attack-hit', u.id, s.round);
        else remember(actor, 'attack-missed', u.id, s.round);
        u.ai.lastHitBy = actor.id;
      }
    } else if (ability.verb === 'heal') {
      const healSpec = abilityHeal(ability, actor.level, actor); // a heal that grows with its caster (D-253)
      const rolled = healSpec ? rollDice(healSpec, rng) : { total: 0, rolls: [] as number[] };
      const room = u.maxHp - u.hp;
      const padded = healSpec && pendantTrait ? pendantTrait.amount : 0;
      if (padded) healBonusUsed = true;
      t.healed = Math.min(rolled.total + padded, room);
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
      if (t.healed > 0 || cleansed > 0) tally.targets.push({ foe: null, worked: true, affected: true });
    } else if (ability.verb === 'restore') {
      t.outcome = 'restore';
      let cleansed = 0;
      if (ability.cleanse && !u.knockedOut) cleansed = doCleanse(s, actor, u, t, ability.cleanse);
      noteSupport(s, actor, u, 'buff', cleansed > 0);
      if (cleansed > 0) tally.targets.push({ foe: null, worked: true, affected: true });
    } else if (ability.verb === 'buff') {
      t.outcome = 'buff';
      let cleansed = 0;
      if (ability.cleanse && !u.knockedOut) cleansed = doCleanse(s, actor, u, t, ability.cleanse);
      const took = ability.condition ? landBuff(u, ability.condition, actor.level, activeId === u.id, t, rng) : false;
      const placesZone = !!ability.zone && u.id === actor.id; // a zone cast on oneself (Spirit Guardians) is the ability's whole effect
      noteSupport(s, actor, u, 'buff', took || cleansed > 0 || placesZone);
      if (took || cleansed > 0 || placesZone) tally.targets.push({ foe: null, worked: true, affected: true });
    }
    targets.push(t);
  }

  if (ringTrait && targets.length) spendGear(actor, 'first-attack-bonus', ringTrait.amount, procs);
  if (pendantTrait && healBonusUsed) spendGear(actor, 'first-heal-bonus', pendantTrait.amount, procs);
  // Bloodstone: the first killing blow of the battle heals the one who struck it.
  const bloodstone = newlyDown.some((u) => u.side !== actor.side) ? freshGear(actor, 'first-kill-heal') : undefined;
  if (bloodstone && !actor.knockedOut) {
    const healed = Math.min(bloodstone.amount, actor.maxHp - actor.hp);
    actor.hp += healed;
    spendGear(actor, 'first-kill-heal', healed, procs);
  }

  // What using the ability does to its user: conditions that end on attacking (Hidden).
  const userLost: string[] = [];
  const userGained: { id: string; turns: number }[] = [];
  if (ability.verb === 'damage') {
    for (const c of actor.conditions) if (getCondition(c.id).endsOnAttack) userLost.push(c.id);
  }
  if (userLost.length) actor.conditions = actor.conditions.filter((c) => !userLost.includes(c.id));

  // A zone is placed by a damage ability that leaves one behind (Entangle).
  let zonePlaced: ActionResult['zonePlaced'];
  let zoneRoll: TimingRoll | null = null;
  if (ability.zone) {
    const zt = rollZoneTurns(rng, ability.zone);
    zoneRoll = zt.roll;
    const zone = placeZone(s, actor, { id: ability.zone.id, turns: zt.turns }, preview.tiles, activeId === actor.id);
    zonePlaced = { zoneId: zone.zoneId, uid: zone.uid, tiles: zone.tiles, turns: zone.turnsLeft };
  }

  const result = finish(s, actor, action, outer.id, null, ability.fx, ability.roll, outer.name, preview.tiles, targets, paid, tally, newlyDown, userGained, userLost, procs);
  if (outer.flurry) {
    // The rest of the Flurry is lost when nothing is left to hit next to the user (it never moves between blows).
    if (flurryLeft > 0 && !actor.knockedOut && s.outcome === 'ongoing' && legalAims(s, actor, actor, ability).length === 0 && s.turn) delete s.turn.flurry;
    result.flurryLeft = s.turn?.flurry?.left ?? 0;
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

/** Put a buff rider on a unit (a buff verb). Returns whether it took. A rider with dice (Barkskin's 1d4+2) rolls them here. */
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
  const procs: GearProc[] = [];
  s.bag[item.id] -= 1;
  spendAction(s, actor);
  const tally: XpTally = { targets: [], workedLabel: item.heal ? 'heal' : 'buff', failedLabel: 'resisted', spent: 0, detail: item.name };
  let worked = false;
  if (item.heal) {
    const rolled = rollDice(item.heal, rng);
    // The Healer's Pendant adds to ability heals only, never a potion (D-261, as in the original).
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
    worked ||= t.healed > 0;
  }
  if (item.restoreMana) {
    const rolled = rollDice(item.restoreMana, rng);
    t.manaRestored = Math.min(rolled.total, u.maxMana - u.mana);
    t.outcome = 'restore';
    u.mana += t.manaRestored;
    t.manaAfter = u.mana;
    t.lines.push(`+${t.manaRestored} Mana`);
    noteSupport(s, actor, u, 'buff', t.manaRestored > 0);
    worked ||= t.manaRestored > 0;
  }
  if (item.cleanse && !u.knockedOut) {
    const cleansed = doCleanse(s, actor, u, t, item.cleanse);
    if (t.outcome === 'none') t.outcome = 'restore';
    noteSupport(s, actor, u, 'buff', cleansed > 0);
    worked ||= cleansed > 0;
  }
  if (worked) tally.targets.push({ foe: null, worked: true, affected: true });
  return finish(s, actor, action, null, item.id, 'none', 'none', item.name, [{ x: u.x, y: u.y }], [t], 0, tally, [], [], [], procs);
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
  tally: XpTally | null,
  newlyDown: Unit[],
  userGained: { id: string; turns: number }[],
  userLost: string[],
  gear: GearProc[],
): ActionResult {
  let awards: XpAward[] = [];
  if (actor.side === 'hero') {
    if (tally) {
      const earned = actionXp(s, actor, tally);
      awards.push(...earned);
      if (tally.flurry && s.turn) s.turn.flurryXp = (s.turn.flurryXp ?? 0) + earned.reduce((n, a) => n + a.amount, 0);
    }
    for (const u of newlyDown) if (u.side === 'enemy') awards.push(...killXp(s, u));
    awards = settleAwards(s, awards); // scales it so the party moves together (D-249) and banks it; levels come after the battle (D-208)
  }
  const levelUps: ActionResult['levelUps'] = [];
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
    gear,
    summary,
    readouts,
    ...(waves.length ? { waveSpawned: waves[0].waveId, waveUnitIds: waves.flatMap((w) => w.unitIds) } : {}),
    outcome,
  };
}

export type { TargetOutcome };
