import { type AbilityDef, type AiProfileDef, type AiTierDef, type ConditionRider, type Point, abilityHeal, getAbility, getCondition, rampAt, tuning } from '../campaign';
import { moveUnit } from './battle';
import { aimsWithPreview, gateError, resolveAction } from './combat';
import { avgDice, maxDice, probAtLeast } from './dice';
import { distanceField, foesOf, getUnit, landAt, manhattan, reachableTiles, unitMove, alliesOf } from './grid';
import type { Rng } from './rng';
import { attackOdds, riderTurnsOnSave, saveOdds } from './roll';
import type { Action, ActionResult, BattleState, Unit } from './types';
import { zoneDanger } from './zones';
import { abilityDamage, effectiveStat, hasCondition, isRooted, statShift, takesHalfDamage } from './units';

export interface AiConsidered {
  abilityId: string | null;
  target: Point | null;
  moveTo: Point;
  score: number;
  detail: string;
}

/** What an enemy decided. `moveTo`/`ability`/`target` per D-054; `action` is ready for resolveAction. */
export interface AiChoice {
  unitId: string;
  /** It does nothing this turn: it is down, already acted, or there is no one left to fight. Never because the party is far away: beyond its leash it holds its square but still acts (D-250). */
  idle: boolean;
  /** Tile to move to first, or null to stay put. */
  moveTo: Point | null;
  ability: string | null;
  /** Aim tile for the ability. */
  target: Point | null;
  action: Action;
  score: number;
  /** Developer-overlay explanation of why. */
  reason: string;
  /** Best distinct plans, best first (developer overlay). */
  considered: AiConsidered[];
}

// ---- what the AI believes about a target ------------------------------------------

interface Perceived {
  defense: number;
  resilience: number;
  hp: number | null;
  value: number;
}


interface Ctx {
  s: BattleState;
  actor: Unit;
  prof: AiProfileDef;
  tier: AiTierDef;
  perceived: Map<string, Perceived>;
  foeThreats: { reach: number; immediate: number; dmg: number; pos: Unit }[];
  field: number[][];
  prefRange: number;
  /** This round's aggression (D-212): how much the unit fears the party's reach and wants cover, and how hard its pull toward the party is. */
  safety: number;
  approach: number;
}

function noteCount(actor: Unit, kind: string, subject: string): number {
  return actor.ai.memory.filter((n) => n.kind === kind && n.subject === subject).length;
}

function isHealerUnit(u: Unit): boolean {
  return u.abilities.some((id) => getAbility(id).verb === 'heal');
}

function perceive(s: BattleState, actor: Unit, foe: Unit, prof: AiProfileDef, tier: AiTierDef, focus: number): Perceived {
  const land = landAt(s, foe.x, foe.y);
  let defense: number;
  let resilience: number;
  let hp: number | null = null;
  let hpFrac: number | null = null;
  let healer = false;
  const condDef = statShift(foe, 'defense');
  const condRes = statShift(foe, 'resilience');
  if (tier.knowsStats) {
    defense = foe.defense + condDef + land.defense;
    resilience = foe.resilience + condRes + land.resilience;
    hp = foe.hp;
    hpFrac = foe.hp / foe.maxHp;
    healer = isHealerUnit(foe);
  } else {
    defense = tuning().ai.guess.defense + (tier.seesTerrain ? land.defense + condDef : 0);
    resilience = tuning().ai.guess.resilience + (tier.seesTerrain ? land.resilience + condRes : 0);
    if (tier.knowsHp) {
      hpFrac = foe.hp / foe.maxHp;
      hp = Math.max(1, Math.round(hpFrac * tuning().ai.guess.maxHp));
    }
    if (tier.usesMemory) {
      defense += Math.min(3, noteCount(actor, 'attack-missed', foe.id)) - Math.min(2, noteCount(actor, 'attack-hit', foe.id)) * 0.5;
      resilience += Math.min(4, noteCount(actor, 'save-passed', foe.id) * 2) - Math.min(3, noteCount(actor, 'save-failed', foe.id)) * 1.5;
      healer = noteCount(actor, 'saw-heal', foe.id) > 0;
    }
  }
  let v = 1;
  if (hpFrac !== null) v += prof.lowHpFocus * (1 - hpFrac);
  if (prof.huntsHealers && healer) v += 0.8;
  if (!tier.knowsHp) {
    // Instinct: only distance and who hit it last.
    v += foe.id === actor.ai.lastHitBy ? 1.2 : 0;
    v += 1 / Math.max(1, manhattan(actor, foe));
  }
  if (tier.knowsStats) {
    const best = foe.abilities.reduce((m, id) => {
      const a = getAbility(id);
      return a.damage ? Math.max(m, avgDice(abilityDamage(a, foe.level))) : m;
    }, 0);
    v += best / 20;
  }
  // Focus (D-212) grows each round: early on an enemy spreads its attention, later it goes for the best target.
  return { defense, resilience, hp, value: 1 + (v - 1) * prof.targetValue * focus };
}

// ---- expected outcome of an ability on one target ------------------------------------

interface Expectation {
  ev: number;
  pKo: number;
  condition: number;
}

function expectation(ability: AbilityDef, actor: Unit, t: { defense: number; resilience: number; hp: number | null }, alreadyHas: (id: string) => boolean): Expectation {
  const spec = ability.damage ? abilityDamage(ability, actor.level) : null;
  const avg = spec ? avgDice(spec) : 0;
  const rider = ability.condition;
  let ev = 0;
  let pKo = 0;
  let pCond = 0;
  if (ability.roll === 'attack') {
    const odds = attackOdds(effectiveStat(actor, 'attack'), t.defense);
    if (spec) {
      const critAvg = maxDice(spec) + (spec.count * (spec.sides + 1)) / 2;
      ev = odds.normal * avg + odds.crit * critAvg;
      if (t.hp !== null) {
        const critDice = { fixed: 0, count: spec.count, sides: spec.sides };
        pKo = odds.normal * probAtLeast(spec, t.hp) + odds.crit * probAtLeast(critDice, t.hp - maxDice(spec));
      }
    }
    pCond = rider ? odds.hit : 0;
  } else if (ability.roll === 'save') {
    const pass = saveOdds(t.resilience, effectiveStat(actor, 'magic'));
    if (spec) {
      ev = (1 - pass) * avg + pass * Math.max(1, Math.floor(avg / 2));
      if (t.hp !== null) pKo = (1 - pass) * probAtLeast(spec, t.hp) + pass * probAtLeast(spec, 2 * t.hp);
    }
    pCond = rider ? 1 - pass + (riderTurnsOnSave(rider) > 0 ? pass * 0.5 : 0) : 0;
  } else {
    ev = avg;
    if (spec && t.hp !== null) pKo = probAtLeast(spec, t.hp);
    pCond = rider ? 1 : 0;
  }
  if (t.hp !== null) ev = Math.min(ev, t.hp);
  let condition = 0;
  if (rider && !alreadyHas(rider.id)) condition = pCond * getCondition(rider.id).aiValue;
  return { ev, pKo, condition };
}

function maxDamageRange(u: Unit): number {
  let r = 1;
  for (const id of u.abilities) {
    const a = getAbility(id);
    if (a.verb === 'damage' && u.mana >= a.cost) r = Math.max(r, a.range);
  }
  return r;
}

// ---- scoring one plan -----------------------------------------------------------------

interface Plan {
  dest: Point;
  ability: AbilityDef | null;
  aim: Point | null;
  score: number;
  engages: boolean;
  key: string;
  detail: string;
}

/**
 * What landing a buff on an ally is worth. Healing over time (Mending: Regrowth, Rekindle) is worth what it will heal, up to the HP the ally is
 * missing, like a heal, so it is cast when someone is hurt and not at full HP. A defence buff (Barkskin, Shielded) is worth full price on an ally
 * a foe can reach this turn and little on one nobody threatens. Anything else is worth its `aiValue`.
 */
function buffValue(ctx: Ctx, rider: ConditionRider, u: Unit): number {
  const def = getCondition(rider.id);
  if (def.hot) return Math.min((rider.magnitude ?? def.magnitude) * rider.turns, u.knockedOut ? 0 : u.maxHp - u.hp);
  if ((def.shifts.defense ?? 0) > 0) return def.aiValue * (threatAt(ctx, { x: u.x, y: u.y }) > 0 ? 1.5 : 0.25);
  return def.aiValue;
}

function evaluateAbility(ctx: Ctx, ability: AbilityDef, unitIds: string[]): { score: number; detail: string } {
  const { s, actor, prof, tier } = ctx;
  let score = 0;
  const parts: string[] = [];
  for (const id of unitIds) {
    const u = getUnit(s, id);
    if (u.side !== actor.side) {
      if (ability.verb !== 'damage' && ability.verb !== 'debuff') continue;
      const per = ctx.perceived.get(u.id) as Perceived;
      const ex = expectation(ability, actor, per, (cid) => tier.seesTerrain && hasCondition(u, cid));
      // A target holding Uncanny Dodge takes half (an enemy that can read conditions counts on it).
      const half = tier.seesTerrain && takesHalfDamage(u) ? 0.5 : 1;
      const v = (ex.ev * half * prof.damage + ex.pKo * half * tuning().ai.koPoints * prof.ko + ex.condition) * per.value;
      score += v;
      parts.push(`${u.name} ev ${ex.ev.toFixed(1)}${per.hp !== null ? ` ko ${(ex.pKo * 100).toFixed(0)}%` : ''}${ex.condition ? ` +fx ${ex.condition.toFixed(1)}` : ''} x${per.value.toFixed(2)}`);
    } else if (ability.verb === 'damage' || ability.verb === 'debuff') {
      // Friendly fire: allies are known exactly.
      const ex = expectation(ability, actor, { defense: effectiveStat(u, 'defense') + landAt(s, u.x, u.y).defense, resilience: effectiveStat(u, 'resilience') + landAt(s, u.x, u.y).resilience, hp: u.hp }, () => true);
      const pen = (ex.ev + ex.pKo * tuning().ai.koPoints) * prof.friendly;
      score -= pen;
      parts.push(`FRIENDLY FIRE ${u.name} -${pen.toFixed(1)}`);
    } else if (ability.verb === 'heal' && ability.heal) {
      const missing = u.knockedOut ? u.maxHp : u.maxHp - u.hp;
      const gain = Math.min(avgDice(abilityHeal(ability, actor.level, actor) ?? ability.heal), missing) + (u.knockedOut ? tuning().ai.koPoints * 0.8 : 0);
      score += gain * prof.support;
      parts.push(`heal ${u.name} +${gain.toFixed(1)}`);
    } else if (ability.verb === 'buff' && ability.condition && !hasCondition(u, ability.condition.id)) {
      const gain = buffValue(ctx, ability.condition, u);
      score += gain * prof.support;
      parts.push(`buff ${u.name} +${(gain * prof.support).toFixed(1)}`);
    }
  }
  return { score, detail: parts.join(', ') };
}

function threatAt(ctx: Ctx, dest: Point): number {
  let threat = 0;
  for (const f of ctx.foeThreats) {
    const d = manhattan(dest, f.pos);
    if (d <= f.reach) threat += f.dmg;
    if (d <= f.immediate) threat += f.dmg * 0.5;
  }
  return threat;
}

function positionTerm(ctx: Ctx, dest: Point): number {
  const { s, prof, tier } = ctx;
  const land = landAt(s, dest.x, dest.y);
  let t = 0;
  if (tier.seesTerrain) t += (land.defense + 0.5 * land.resilience) * prof.cover * ctx.safety;
  if (tier.weighsSafety) t -= threatAt(ctx, dest) * prof.safety * 0.5 * ctx.safety;
  if (tier.seesTerrain) t -= zoneDanger(s, ctx.actor, dest);
  return t;
}

// ---- main entry --------------------------------------------------------------------

/** A hero is within the enemy's leash (D-250): base (the encounter's, else the rules') + the round, Manhattan. No leash: always. */
export function withinLeash(s: BattleState, actor: Unit, foes: Unit[]): boolean {
  const base = s.leash ?? tuning().ai.leash?.base;
  if (base === undefined) return true;
  const reach = base + s.round;
  return foes.some((f) => Math.abs(f.x - actor.x) + Math.abs(f.y - actor.y) <= reach);
}

/**
 * Decide an enemy's turn (D-054, D-212). It scores every (end tile, ability, aim) by expected damage, KO chance, target value,
 * condition value, cover, safety, range preference and friendly fire, groups them into distinct plans, and picks among the top
 * few by intelligence tier. With nothing in reach it advances toward the nearest hero.
 *
 * The leash (D-250, the original's AIController): it advances only once a hero is within `rules.ai.leash.base` (or the encounter's
 * own) + the round number squares, counted fresh every turn. Until then it keeps its square but still acts from it, so the bands of
 * enemies on a map come on in waves as the leash grows. A charging enemy (the maple's wisps) has no leash.
 *
 * It starts cautious and grows bolder every round (`rules.ai.aggression`, committing by `commitRound`): the weight on its own
 * safety and cover goes down, its pull toward the party goes up, it spends more of its Move on advancing, and it focuses harder
 * on the best target. Early on, then, enemies close in together at a measured pace and play their roles (ranged units hold
 * their distance, casters buff and debuff) instead of walking into the party's reach alone; by round 3 or 4 they charge.
 */
export function chooseAction(s: BattleState, unitId: string, rng: Rng): AiChoice {
  const actor = getUnit(s, unitId);
  const wait: Action = { type: 'wait' };
  const idle = (reason: string): AiChoice => ({ unitId, idle: true, moveTo: null, ability: null, target: null, action: wait, score: 0, reason, considered: [] });
  if (actor.knockedOut) return idle('knocked out');
  // Mid-turn (Steady Hands: a second action): the unit has already acted or moved, so it stays put.
  const turn = s.turn && s.turn.unitId === unitId ? s.turn : null;
  if (turn?.acted) return idle('already acted this turn');
  const foes = foesOf(s, actor);
  if (foes.length === 0) return idle('no foes left');
  // A back-line enemy (D-231) keeps its square, still acting from it, until its round comes or a foe gets close.
  const hb = actor.holdBack;
  const heldBack = !!hb && s.round < hb.untilRound && !foes.some((f) => Math.abs(f.x - actor.x) + Math.abs(f.y - actor.y) <= hb.heroWithin);
  const leashed = actor.side === 'enemy' && !actor.charge && !withinLeash(s, actor, foes);
  const holdStill = heldBack || leashed || (!!turn && (turn.moved || turn.actions > 0));

  const prof = tuning().ai.profiles[actor.profile ?? 'brute'];
  const tier = tuning().ai.tiers[actor.tier ?? 'instinct'];
  const agg = tuning().ai.aggression;
  // A charging enemy (encounter data) plays every round as if the fight were already committed (D-212's late rounds).
  const round = actor.charge ? Math.max(s.round, agg.commitRound) : s.round;
  const focus = rampAt(agg.focus, round);
  const perceived = new Map(foes.map((f) => [f.id, perceive(s, actor, f, prof, tier, focus)]));
  const foeThreats = foes.map((f) => {
    const guess = tuning().ai.guess;
    let dmg = guess.threatDamage;
    let immediate = guess.threatReach;
    if (tier.knowsStats) {
      const range = maxDamageRange(f);
      immediate = range;
      dmg = f.abilities.reduce((m, id) => {
        const a = getAbility(id);
        if (a.verb !== 'damage' || f.mana < a.cost) return m;
        return Math.max(m, expectation(a, f, { defense: effectiveStat(actor, 'defense'), resilience: effectiveStat(actor, 'resilience'), hp: null }, () => true).ev);
      }, 1);
      return { reach: unitMove(f) + range, immediate, dmg, pos: f };
    }
    return { reach: unitMove(f) + guess.threatReach, immediate, dmg, pos: f };
  });
  const field = distanceField(s, actor, foes.map((f) => ({ x: f.x, y: f.y })));
  const range = maxDamageRange(actor);
  const prefRange = actor.charge ? 1 : prof.rangePref === 'melee' ? 1 : prof.rangePref === 'max' ? range : Math.min(2, range);
  const ctx: Ctx = { s, actor, prof, tier, perceived, foeThreats, field, prefRange, safety: rampAt(agg.safety, round), approach: rampAt(agg.approach, round) };

  const allies = alliesOf(s, actor);
  const plans: Plan[] = [];
  const approach: Plan[] = [];
  // How far it will advance this turn: a share of its Move that grows each round (D-212), so the group closes in together.
  const budget = isRooted(actor) ? 0 : Math.max(1, Math.floor(unitMove(actor) * rampAt(agg.pace, round)));
  const dests = holdStill ? [{ x: actor.x, y: actor.y, cost: 0 }] : reachableTiles(s, actor, budget);
  for (const dest of dests) {
    const moving = dest.x !== actor.x || dest.y !== actor.y;
    const pos = positionTerm(ctx, dest);
    for (const id of actor.abilities) {
      const ability = getAbility(id);
      if (actor.mana < ability.cost) continue;
      if (gateError(actor, ability, (turn?.moved ?? false) || moving)) continue;
      for (const { aim, preview } of aimsWithPreview(s, actor, dest, ability)) {
        if (preview.unitIds.length === 0) continue;
        const ev = evaluateAbility(ctx, ability, preview.unitIds);
        let score = ev.score + pos;
        if (ability.verb === 'damage' && preview.enemyIds.length) {
          const nearest = Math.min(...preview.enemyIds.map((e) => manhattan(dest, getUnit(s, e))));
          score -= Math.abs(nearest - prefRange);
        }
        plans.push({ dest, ability, aim, score, engages: ev.score > 0, key: `${ability.id}|${[...preview.unitIds].sort().join(',')}`, detail: `${ability.name}: ${ev.detail}` });
      }
    }
    const d = field[dest.y][dest.x];
    let a = -prof.approach * ctx.approach * Math.max(0, d - prefRange) + pos;
    if (allies.length && prof.stickToAllies) a -= prof.stickToAllies * Math.min(...allies.map((al) => manhattan(dest, al)));
    approach.push({ dest, ability: null, aim: null, score: a, engages: false, key: 'move', detail: `advance (path distance ${Number.isFinite(d) ? d : '?'})` });
  }

  const pool = plans.filter((p) => p.engages);
  const candidates = pool.length ? pool : approach;
  const best = new Map<string, Plan>();
  for (const p of candidates) {
    const cur = best.get(p.key);
    if (!cur || p.score > cur.score) best.set(p.key, p);
  }
  const ranked = [...best.values()].sort((a, b) => b.score - a.score);
  const top = ranked[0];
  const eligible = ranked.filter((p, i) => i < tier.topK && p.score >= top.score - tier.spread * Math.abs(top.score));
  let total = 0;
  const weights = eligible.map((_, i) => {
    const w = Math.pow(tier.decay, i);
    total += w;
    return w;
  });
  let roll = rng.float() * total;
  let pick = eligible[0];
  for (let i = 0; i < eligible.length; i++) {
    roll -= weights[i];
    if (roll <= 0) {
      pick = eligible[i];
      break;
    }
  }

  const stay = pick.dest.x === actor.x && pick.dest.y === actor.y;
  const action: Action = pick.ability && pick.aim ? { type: 'ability', abilityId: pick.ability.id, target: pick.aim } : wait;
  return {
    unitId,
    idle: false,
    moveTo: stay ? null : { x: pick.dest.x, y: pick.dest.y },
    ability: pick.ability?.id ?? null,
    target: pick.aim,
    action,
    score: pick.score,
    reason: `${pick.detail} [${actor.profile}/${actor.tier}, score ${pick.score.toFixed(1)}, ${eligible.length} option${eligible.length === 1 ? '' : 's'} eligible]`,
    considered: ranked.slice(0, 5).map((p) => ({ abilityId: p.ability?.id ?? null, target: p.aim, moveTo: p.dest, score: p.score, detail: p.detail })),
  };
}

export interface EnemyTurnResult {
  choice: AiChoice;
  moved: boolean;
  result: ActionResult | null;
  /** Further actions taken after standing still (Steady Hands), each decided with movement off the table. */
  followUps: { choice: AiChoice; result: ActionResult | null }[];
}

/** Decide and apply an enemy turn in one call (headless sims, tests). A scene can instead animate `chooseAction`'s choice. */
export function runEnemyTurn(s: BattleState, unitId: string, rng: Rng): EnemyTurnResult {
  const choice = chooseAction(s, unitId, rng);
  if (choice.idle) return { choice, moved: false, result: null, followUps: [] };
  let moved = false;
  if (choice.moveTo) moved = moveUnit(s, unitId, choice.moveTo).ok;
  const result = choice.action.type === 'wait' ? null : resolveAction(s, unitId, choice.action, rng);
  const followUps: EnemyTurnResult['followUps'] = [];
  // A unit that still has actions left on an open turn (it stood still and has Steady Hands) acts again.
  while (result && s.outcome === 'ongoing' && s.turn?.unitId === unitId && !s.turn.acted && followUps.length < 3) {
    const next = chooseAction(s, unitId, rng);
    if (next.idle || next.action.type === 'wait') break;
    followUps.push({ choice: next, result: resolveAction(s, unitId, next.action, rng) });
  }
  return { choice, moved, result, followUps };
}
