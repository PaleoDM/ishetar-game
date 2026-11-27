/**
 * THE CAMPAIGN REGISTRY: the only way the rules engine and the scenes read content.
 *
 * The engine loads one campaign folder by id (src/engine/loader.ts), compiles it
 * (src/campaign/compile.ts) and calls setActiveCampaign(). Everything below reads that campaign.
 * Tests call setActiveCampaign() with a compiled test campaign (src/campaign/testing.ts).
 *
 * Nothing under src/ may import a content folder directly (the swap test, D-006).
 */
import type {
  AbilityDef,
  Campaign,
  ConditionDef,
  DropTable,
  EncounterDef,
  GearDef,
  HeroDef,
  ItemDef,
  MapDef,
  MonsterDef,
  MoveType,
  NpcDef,
  RulesTuning,
  RuneDef,
  TerrainDef,
  TerrainKind,
  ZoneDef,
} from './types';

export * from './types';
export { parseDice, isDice } from './dice';
export type { ArtCatalog } from './schema';

let active: Campaign | null = null;

/** Make `c` the campaign every getter reads. */
export function setActiveCampaign(c: Campaign): void {
  active = c;
}

/** The active campaign. Throws if none is loaded yet. */
export function campaign(): Campaign {
  if (!active) throw new Error('no campaign loaded (call setActiveCampaign first)');
  return active;
}

export const hasActiveCampaign = (): boolean => active !== null;

function need<T>(table: Record<string, T>, id: string, what: string): T {
  const v = table[id];
  if (v === undefined) throw new Error(`unknown ${what} "${id}" in campaign "${campaign().id}"`);
  return v;
}

export const getAbility = (id: string): AbilityDef => need(campaign().abilities, id, 'ability');
export const getCondition = (id: string): ConditionDef => need(campaign().conditions, id, 'condition');
export const getZone = (id: string): ZoneDef => need(campaign().zones, id, 'zone');
export const getItem = (id: string): ItemDef => need(campaign().items, id, 'item');
export const getGear = (id: string): GearDef => need(campaign().gear, id, 'gear');
export const getRune = (id: string): RuneDef => need(campaign().runes, id, 'rune');
export const getHero = (id: string): HeroDef => need(campaign().heroes, id, 'hero');
export const getMonster = (id: string): MonsterDef => need(campaign().monsters, id, 'monster');
export const getDropTable = (id: string): DropTable => need(campaign().dropTables, id, 'drop table');
export const getEncounter = (id: string): EncounterDef => need(campaign().encounters, id, 'encounter');
export const getMap = (id: string): MapDef => need(campaign().maps, id, 'map');
export const getNpc = (id: string): NpcDef => need(campaign().npcs, id, 'npc');
export const terrainOf = (terrainId: string): TerrainDef => need(campaign().terrain, terrainId, 'terrain');

/** Rules tuning (rules.json): XP, drops, AI presets, condition caps. */
export const tuning = (): RulesTuning => campaign().tuning;

/** Everyone's base Move (D-045). */
export const baseMove = (): number => campaign().movement.baseMove;

/** Move cost for a movement type entering terrain of a kind. Infinity = can't enter. */
export function moveCost(moveType: MoveType, kind: TerrainKind): number {
  const row = campaign().movement.cost[moveType];
  if (!row) throw new Error(`unknown movement type "${moveType}"`);
  return row[kind] ?? Infinity;
}

/** D-051 level-gap multiplier from rules.json `xp.levelGap`. */
export function levelGapMultiplier(heroLevel: number, enemyLevel: number): number {
  const rows = campaign().tuning.xp.levelGap;
  const gap = heroLevel - enemyLevel;
  for (const r of rows) if (gap <= r.gapAtMost) return r.multiplier;
  return rows[rows.length - 1]?.multiplier ?? 1;
}

/**
 * XP value X(L) of an enemy (power-curve.md §12.2): the monster's own `xpValue`, else
 * rules.json `xp.valueByEnemyLevel` at its level (the last entry for levels past the end).
 */
export function enemyXpValue(monster: MonsterDef | null, level: number): number {
  if (monster?.xpValue !== undefined) return monster.xpValue;
  const t = campaign().tuning.xp.valueByEnemyLevel;
  if (!t.length) return 1;
  return t[Math.min(Math.max(level, 1), t.length) - 1];
}

/** Kill-bonus multiplier by role (power-curve.md §12.2): the monster's own, else by AI profile, else 1. */
export function killBonusMultiplier(monster: MonsterDef): number {
  if (monster.killBonusMultiplier !== undefined) return monster.killBonusMultiplier;
  return campaign().tuning.xp.killBonusByProfile[monster.profile] ?? 1;
}
