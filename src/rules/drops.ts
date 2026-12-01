import { type DropTable, getDropTable, getGear, getItem, getMonster, tuning } from '../campaign';
import type { Rng } from './rng';
import type { BattleOutcome, BattleState, HeroProgress, LevelUpInfo, Unit } from './types';
import { heroProgressFromUnit, levelUp } from './units';

export interface Drop {
  /** The item id (it goes in the bag), or, when `gear` is set, the gear id (it goes in the party's gear pool). */
  itemId: string;
  /** A piece of gear (the original's accessories): the party owns it once, and it leaves the table. */
  gear?: boolean;
  fromUnitId: string;
  /** Added because nothing dropped naturally (every battle drops at least one item). */
  guaranteed: boolean;
}

/** The display name of a drop: the item's, or the gear's. */
export const dropName = (d: Pick<Drop, 'itemId' | 'gear'>): string => (d.gear ? getGear(d.itemId).name : getItem(d.itemId).name);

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

/** An enemy's chance to drop something: its encounter's own (`Unit.dropChance`), else its table's. */
const baseChance = (unit: Unit): number => unit.dropChance ?? tableOf(unit)?.chance ?? 0;

/**
 * One weighted pick from the unit's table (D-211). Gear the party already has (`owned`) is not on the table: no duplicates,
 * as in the original. Returns null when nothing is left to drop.
 */
function pickEntry(unit: Unit, rng: Rng, owned: Set<string>): { id: string; gear: boolean } | null {
  const table = tableOf(unit);
  const entries = (table?.entries ?? []).filter((e) => !(e.gearId && owned.has(e.gearId)));
  if (entries.length === 0) return null;
  const total = entries.reduce((n, e) => n + e.weight, 0);
  let r = rng.float() * total;
  let pick = entries[entries.length - 1];
  for (const e of entries) {
    r -= e.weight;
    if (r < 0) {
      pick = e;
      break;
    }
  }
  return pick.gearId ? { id: pick.gearId, gear: true } : { id: pick.itemId as string, gear: false };
}

/**
 * Drops for a finished battle (D-053, D-211). Each defeated enemy rolls its own chance (the encounter's, else its table's), a
 * lean battle before this one adds `carryBonus` to every chance, and a gear piece the party already has is off the table.
 * At least one item always drops: when nothing did, the most likely enemy to have dropped one drops one.
 * `ownedGear` is every piece the party has (the pool and what the heroes hold); a hero unit's own gear is counted too.
 */
export function rollDrops(s: BattleState, rng: Rng, carryBonus = 0, ownedGear: string[] = []): DropRoll {
  const downed = s.units.filter((u) => u.side === 'enemy' && u.knockedOut);
  // A battle with nothing to drop (the training arena's dummies, D-240) is neither lean nor rich: the next battle's bonus carries through it.
  if (!downed.some((u) => tableOf(u))) return { drops: [], nextBattleBonus: carryBonus };
  const owned = new Set(ownedGear);
  for (const u of s.units) if (u.side === 'hero' && u.gear) owned.add(u.gear);
  const drops: Drop[] = [];
  const add = (unit: Unit, got: { id: string; gear: boolean }, guaranteed: boolean) => {
    if (got.gear) owned.add(got.id);
    drops.push({ itemId: got.id, ...(got.gear ? { gear: true } : {}), fromUnitId: unit.id, guaranteed });
  };
  for (const u of downed) {
    if (!tableOf(u)) continue;
    const base = baseChance(u);
    const { maxChance } = tuning().drops;
    // A pity bonus lifts a chance, but never above maxChance, and never below what the enemy had on its own (Vessan is a sure 100%).
    const chance = Math.max(base, Math.min(maxChance, base + carryBonus));
    if (rng.float() < chance) {
      const got = pickEntry(u, rng, owned);
      if (got) add(u, got, false);
    }
  }
  if (drops.length === 0) {
    const eligible = downed.filter((u) => tableOf(u));
    if (eligible.length) {
      const from = eligible.reduce((a, b) => (baseChance(b) > baseChance(a) ? b : a));
      const got = pickEntry(from, rng, owned);
      if (got) add(from, got, true);
    }
  }
  return { drops, nextBattleBonus: drops.length === 1 ? tuning().drops.nextBattleBonus : 0 };
}

/** Put the items in the bag. Gear is not an item: `concludeBattle` hands it back in `gear`. */
export function applyDrops(bag: Record<string, number>, drops: Drop[]): void {
  for (const d of drops) if (!d.gear) bag[d.itemId] = (bag[d.itemId] ?? 0) + 1;
}

export interface BattleConclusion {
  outcome: BattleOutcome;
  /** Write these back into the session. */
  heroes: HeroProgress[];
  bag: Record<string, number>;
  drops: Drop[];
  /** Gear ids the battle dropped: add them to the party's gear pool (`session.gear`). */
  gear: string[];
  /** The levels the party gained, paid out now that the battle is over (D-208). Their stats are already in `heroes`. */
  levelUps: LevelUpInfo[];
  nextBattleBonus: number;
}

/**
 * Everything the scene needs when the fight ends: the levels the XP bought (D-208), hero progress to persist, the updated bag
 * (drops added on victory), the gear that dropped, and the drop list to show. `ownedGear` is the party's gear pool, so a
 * piece it already has does not drop again.
 */
export function concludeBattle(s: BattleState, rng: Rng, carryBonus = 0, ownedGear: string[] = []): BattleConclusion {
  const roll = s.outcome === 'victory' ? rollDrops(s, rng, carryBonus, ownedGear) : { drops: [], nextBattleBonus: carryBonus };
  const bag = { ...s.bag };
  applyDrops(bag, roll.drops);
  const heroUnits = s.units.filter((u) => u.kind === 'hero');
  const levelUps = heroUnits.flatMap(levelUp);
  return {
    outcome: s.outcome,
    heroes: heroUnits.map(heroProgressFromUnit),
    bag,
    drops: roll.drops,
    gear: roll.drops.filter((d) => d.gear).map((d) => d.itemId),
    levelUps,
    nextBattleBonus: roll.nextBattleBonus,
  };
}
