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

/** XP a hero at `level` needs to reach the next level (D-207: 50 for level 2, then 100 each). */
export function xpToNext(level: number): number {
  const x = campaign().tuning.xp;
  return level <= 1 ? x.firstLevel : x.perLevel;
}

/** Whether an enemy is so far below a hero that it gives that hero no XP (D-207: three levels or more). */
export const tooWeakForXp = (heroLevel: number, enemyLevel: number): boolean => heroLevel - enemyLevel >= campaign().tuning.xp.noXpLevelGap;

/** The value of a ramp (D-212) in a round: linear from `from` in round 1 to `to` in the commit round, then flat. */
export function rampAt(r: { from: number; to: number }, round: number): number {
  const commit = campaign().tuning.ai.aggression.commitRound;
  const t = Math.min(1, Math.max(0, (round - 1) / (commit - 1)));
  return t >= 1 ? r.to : r.from + (r.to - r.from) * t;
}
