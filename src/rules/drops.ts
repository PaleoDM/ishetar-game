import { type DropTable, getDropTable, getMonster, levelGapMultiplier, tuning } from '../campaign';
import type { Rng } from './rng';
import type { BattleOutcome, BattleState, HeroProgress, Unit } from './types';
import { heroProgressFromUnit } from './units';

export interface Drop {
  itemId: string;
  fromUnitId: string;
  /** Added because nothing dropped naturally (every battle drops at least one item). */
  guaranteed: boolean;
}

export interface DropRoll {
  drops: Drop[];
  /** Add this to the next battle's drop chances (D-053: a one-drop battle makes the next more likely). */
  nextBattleBonus: number;
}

/** The drop table of a monster unit, or null if its definition names none. */
function tableOf(unit: Unit): DropTable | null {
  if (unit.kind !== 'monster') return null;
  const id = getMonster(unit.defId).drops;
  return id ? getDropTable(id) : null;
}

function pickEntry(unit: Unit, rng: Rng): string | null {
  const table = tableOf(unit);
  if (!table || table.entries.length === 0) return null;
  const total = table.entries.reduce((n, e) => n + e.weight, 0);
  let r = rng.float() * total;
  for (const e of table.entries) {
    r -= e.weight;
    if (r < 0) return e.itemId;
  }
  return table.entries[table.entries.length - 1].itemId;
}

/**
 * Drops for a finished battle (D-053). Each defeated enemy rolls its chance, scaled by the XP
 * level-gap multiplier of the party's highest level vs the enemy (farming easy fights stops
 * paying). At least one item always drops, unless every enemy is so far below the party that
 * the multiplier is 0.
 */
export function rollDrops(s: BattleState, rng: Rng, carryBonus = 0): DropRoll {
  const downed = s.units.filter((u) => u.side === 'enemy' && u.knockedOut);
  const partyLevel = s.units.filter((u) => u.side === 'hero').reduce((m, u) => Math.max(m, u.level), 1);
  const drops: Drop[] = [];
  const mults = new Map<string, number>();
  for (const u of downed) {
    const mult = levelGapMultiplier(partyLevel, u.level);
    mults.set(u.id, mult);
    const table = tableOf(u);
    if (!table || mult <= 0) continue;
    const chance = Math.min(tuning().drops.maxChance, table.chance * mult + carryBonus);
    if (rng.float() < chance) {
      const itemId = pickEntry(u, rng);
      if (itemId) drops.push({ itemId, fromUnitId: u.id, guaranteed: false });
    }
  }
  if (drops.length === 0) {
    const eligible = downed.filter((u) => (mults.get(u.id) ?? 0) > 0 && tableOf(u));
    if (eligible.length) {
      const from = eligible.reduce((a, b) => ((mults.get(b.id) ?? 0) > (mults.get(a.id) ?? 0) ? b : a));
      const itemId = pickEntry(from, rng);
      if (itemId) drops.push({ itemId, fromUnitId: from.id, guaranteed: true });
    }
  }
  return { drops, nextBattleBonus: drops.length === 1 ? tuning().drops.nextBattleBonus : 0 };
}

export function applyDrops(bag: Record<string, number>, drops: Drop[]): void {
  for (const d of drops) bag[d.itemId] = (bag[d.itemId] ?? 0) + 1;
}

export interface BattleConclusion {
  outcome: BattleOutcome;
  /** Write these back into the session. */
  heroes: HeroProgress[];
  bag: Record<string, number>;
  drops: Drop[];
  nextBattleBonus: number;
}

/**
 * Everything the scene needs when the fight ends: hero progress to persist, the updated bag
 * (drops added on victory), and the drop list to show.
 */
export function concludeBattle(s: BattleState, rng: Rng, carryBonus = 0): BattleConclusion {
  const roll = s.outcome === 'victory' ? rollDrops(s, rng, carryBonus) : { drops: [], nextBattleBonus: carryBonus };
  const bag = { ...s.bag };
  applyDrops(bag, roll.drops);
  return {
    outcome: s.outcome,
    heroes: s.units.filter((u) => u.kind === 'hero').map(heroProgressFromUnit),
    bag,
    drops: roll.drops,
    nextBattleBonus: roll.nextBattleBonus,
  };
}
