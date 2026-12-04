import { getHero, getMonster, tuning, xpToNext } from '../campaign';
import type { BattleState, Unit, XpAward } from './types';
import { addXp, maxLevelOf } from './units';

/**
 * XP and levelling (D-207, systems-spec §1). Every number is in rules.json `xp`.
 *
 * - An action earns `works` when it works (a hit, a heal, a buff or debuff that lands) and `fails` when it misses or is
 *   resisted, plus `perPoint` per MP or Ki spent and `perExtraTarget` per extra target an area ability affects, and never
 *   more than `cap` in all. When the cap bites it trims the area bonus first, then the MP/Ki bonus, then the base.
 * - When an enemy falls, every hero who helped earns `kill.helper` (`kill.boss` for a boss). The final blow earns nothing extra.
 * - The party moves together (D-249, `together`): a hero's awards depend on how far it is ahead of the party's lowest hero, counting
 *   the way toward the next level. Less than half a level ahead (`halfAt`): in full. Half a level or more: half. A full level ahead
 *   (`zeroAt`): nothing, and no award can carry a hero past that. A hero still at level 1 always earns in full. Guests aren't measured.
 * - A hero at the top level earns nothing (D-237).
 * - Levels happen after the battle (D-208): XP piles up live, `levelUp` pays it out (units.ts, drops.ts `concludeBattle`).
 */

/** One target of an action, as far as XP is concerned. */
export interface XpTarget {
  /** The foe, for a hostile action. Null for a heal, a buff, a restore, a cleanse or a zone. */
  foe: Unit | null;
  /** The action did something to it: a hit, a failed save, a heal that healed, a buff that took. */
  worked: boolean;
  /** It was affected at all (a passed save that still took half damage counts; a miss does not). */
  affected: boolean;
}

/** What one hero action did, for `actionXp`. */
export interface XpTally {
  targets: XpTarget[];
  /** The word for an action that worked: hit, heal, buff, debuff. */
  workedLabel: string;
  /** The word for one that did not: miss, resisted. */
  failedLabel: string;
  /** MP or Ki spent. */
  spent: number;
  detail: string;
  /** A blow of a Flurry (D-300): the whole Flurry stops at the action cap, so what its earlier blows already earned (`TurnState.flurryXp`) comes off this one's room. */
  flurry?: boolean;
}

/** A hero's progress: its level plus the way toward the next (banked XP can carry it past 1 during a battle, D-208). */
export const progressOf = (h: Pick<Unit, 'level' | 'xp'>): number => h.level + h.xp / xpToNext(h.level);

/** The party proper on the battlefield: the heroes who aren't a guest (D-249 measures them, and only them). */
const partyHeroes = (s: BattleState): Unit[] => s.units.filter((u) => u.side === 'hero' && u.kind === 'hero' && !getHero(u.defId).guest);

/**
 * How far ahead of the party's lowest hero a hero is, in levels (0 for the lowest, and for a guest). Pure over progress values, so the
 * party panel outside a battle can use it too.
 */
export function levelsAhead(progress: number, party: number[]): number {
  if (!party.length) return 0;
  // Rounded so 2.8 - 2.3 reads as exactly half a level, not a hair under.
  return Math.max(0, Math.round((progress - Math.min(...party)) * 1e6) / 1e6);
}

/**
 * What a hero's awards are worth (D-249), in steps: in full while less than `halfAt` levels ahead of the lowest hero, half from
 * there, nothing at `zeroAt`. A hero still at level 1 always earns in full.
 */
export function aheadFactor(ahead: number, level: number): number {
  if (level <= 1) return 1;
  const t = tuning().xp.together;
  return ahead >= t.zeroAt ? 0 : ahead >= t.halfAt ? 0.5 : 1;
}

/** The XP- mark on a hero's card: its awards are being cut (D-249). Pure over levels and XP, so the party panel outside a battle uses it too. */
export const earnsLess = (hero: Pick<Unit, 'level' | 'xp'>, party: Pick<Unit, 'level' | 'xp'>[]): boolean =>
  aheadFactor(levelsAhead(progressOf(hero), party.map(progressOf)), hero.level) < 1;

export function isAhead(s: BattleState, hero: Unit): boolean {
  const party = partyHeroes(s);
  if (!party.some((u) => u.id === hero.id)) return false;
  return earnsLess(hero, party);
}

/** "MP", or "Ki" for a hero whose pool is Ki. */
export const poolLabel = (u: Unit): string => (u.kind === 'hero' && getHero(u.defId).poolName === 'Ki' ? 'Ki' : 'MP');

/** The awards for one hero action (before the party's scaling). Empty when the action earns nothing. */
export function actionXp(s: BattleState, actor: Unit, tally: XpTally): XpAward[] {
  if (actor.side !== 'hero') return [];
  const x = tuning().xp.action;
  const targets = tally.targets;
  if (targets.length === 0) return [];
  const worked = targets.some((t) => t.worked);
  const parts: { amount: number; label: string }[] = [{ amount: worked ? x.works : x.fails, label: worked ? tally.workedLabel : tally.failedLabel }];
  if (tally.spent > 0 && x.perPoint > 0) parts.push({ amount: tally.spent * x.perPoint, label: poolLabel(actor) });
  const extra = Math.max(0, targets.filter((t) => t.affected).length - 1);
  if (extra > 0 && x.perExtraTarget > 0) parts.push({ amount: extra * x.perExtraTarget, label: 'area' });
  const room = x.cap - (tally.flurry ? (s.turn?.flurryXp ?? 0) : 0);
  let over = parts.reduce((n, p) => n + p.amount, 0) - Math.max(0, room);
  for (let i = parts.length - 1; i >= 0 && over > 0; i--) {
    const cut = Math.min(parts[i].amount, over);
    parts[i].amount -= cut;
    over -= cut;
  }
  return parts.filter((p) => p.amount > 0).map((p) => ({ unitId: actor.id, amount: p.amount, reason: 'action', label: p.label, detail: tally.detail }));
}

export function recordContribution(s: BattleState, enemy: Unit, hero: Unit): void {
  if (enemy.side === hero.side) return;
  const list = (s.contributors[enemy.id] ??= []);
  if (!list.includes(hero.id)) list.push(hero.id);
}

/**
 * Kill bonus (D-207): every hero who helped earns the same, `kill.helper` or `kill.boss`, not split. "Helped" is damaging or
 * affecting the enemy during the fight, or healing or buffing, this round, an ally who did.
 */
export function killXp(s: BattleState, enemy: Unit): XpAward[] {
  const direct = s.contributors[enemy.id] ?? [];
  const set = new Set(direct);
  for (const a of s.assists) if (a.round === s.round && direct.includes(a.allyId)) set.add(a.helperId);
  const k = tuning().xp.kill;
  const amount = enemy.kind === 'monster' && getMonster(enemy.defId).boss ? k.boss : k.helper;
  const awards: XpAward[] = [];
  for (const id of set) {
    const hero = s.units.find((u) => u.id === id && u.side === 'hero');
    if (!hero) continue;
    awards.push({ unitId: id, amount, reason: 'kill', label: 'kill', detail: `${enemy.name} down` });
  }
  return awards;
}

/**
 * The party moves together (D-249): scale each hero's awards by how far it is ahead of the party's lowest hero, and trim them so
 * no award carries it past `zeroAt` levels ahead. Measured before this batch is banked. A guest, and a hero at level 1, are left as they are.
 */
export function moveTogether(s: BattleState, awards: XpAward[]): XpAward[] {
  const party = partyHeroes(s);
  if (!party.length) return awards;
  const low = Math.min(...party.map(progressOf));
  const zeroAt = tuning().xp.together.zeroAt;
  const room = new Map<string, number>();
  const factor = new Map<string, number>();
  for (const u of party) {
    factor.set(u.id, aheadFactor(levelsAhead(progressOf(u), [low]), u.level));
    room.set(u.id, u.level <= 1 ? Infinity : Math.max(0, Math.floor((low + zeroAt - u.level) * xpToNext(u.level) + 1e-6) - u.xp));
  }
  const out: XpAward[] = [];
  for (const a of awards) {
    const f = factor.get(a.unitId);
    if (f === undefined) {
      out.push(a); // a guest
      continue;
    }
    const left = room.get(a.unitId) ?? 0;
    const amount = Math.min(left, Math.round(a.amount * f));
    room.set(a.unitId, left - amount);
    if (amount > 0) out.push(amount < a.amount ? { ...a, amount, ahead: true } : a);
  }
  return out;
}

/** Bank the XP on the heroes. It does not level anyone: that happens after the battle (D-208). */
export function applyAwards(s: BattleState, awards: XpAward[]): void {
  const totals = new Map<string, number>();
  for (const a of awards) totals.set(a.unitId, (totals.get(a.unitId) ?? 0) + a.amount);
  for (const [id, total] of totals) {
    const u = s.units.find((v) => v.id === id);
    if (u) addXp(u, total);
  }
}

/** A hero at the game's top level (D-237: level 4, until the user designs what comes after): XP does nothing for it. */
export function atLevelCap(u: Unit | undefined): boolean {
  return !!u && u.kind === 'hero' && u.level >= maxLevelOf(getHero(u.defId));
}

/** Finish a batch of awards: scale it so the party moves together, bank it. Returns what to report: nothing for a hero at the top level, who earns nothing. */
export function settleAwards(s: BattleState, awards: XpAward[]): XpAward[] {
  const all = moveTogether(s, awards).filter((a) => !atLevelCap(s.units.find((v) => v.id === a.unitId)));
  applyAwards(s, all);
  return all;
}
