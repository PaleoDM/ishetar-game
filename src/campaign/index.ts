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
export { abilityHeal, parseDice, isDice } from './dice';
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

/**
 * The extra dice a free attack has at a level (D-301, D-369): one per step of `freeAttack.dieAt` the unit's level has reached. A free attack is
 * a damaging ability that costs nothing; anything else (a spell, a heal, a buff) never grows this way. Pure, for the rules and the card text alike.
 */
export function freeAttackDice(rules: RulesTuning, ability: AbilityDef, level: number): number {
  const steps = rules.freeAttack?.dieAt;
  if (!steps || ability.cost !== 0 || ability.verb !== 'damage' || !ability.damage) return 0;
  return steps.filter((l) => level >= l).length;
}

/** The most extra dice a free attack ever gets under these rules (its top step). */
export const freeAttackMaxDice = (rules: RulesTuning, ability: AbilityDef): number => freeAttackDice(rules, ability, Infinity);

/** A dice spec with `n` more dice of its own size. */
export const addDice = <T extends { count: number }>(d: T, n: number): T => (n ? { ...d, count: d.count + n } : d);

/** XP a hero at `level` needs to reach the next level, for any rules (D-207: 50 for level 2, then 100 each; `toLevel` overrides, D-278: 250 for level 5). */
export function xpNeeded(x: RulesTuning['xp'], level: number): number {
  return x.toLevel?.[String(level + 1)] ?? (level <= 1 ? x.firstLevel : x.perLevel);
}

/** XP a hero at `level` needs to reach the next level. */
export function xpToNext(level: number): number {
  return xpNeeded(campaign().tuning.xp, level);
}

/**
 * THE LEVEL CAP (D-275): one source, the current chapter's `levelCap` in the manifest's `chapters` (a campaign without chapters has one cap,
 * the manifest's `levelCap`). `chapter` is 1-based and clamped to the chapters that exist.
 */
export function chapterLevelCap(c: Campaign, chapter: number): number {
  const chapters = c.manifest.chapters;
  if (!chapters?.length) return c.manifest.levelCap;
  return chapters[Math.min(Math.max(1, Math.floor(chapter) || 1), chapters.length) - 1].levelCap;
}

/** Where the rules read which chapter the party is in. The engine registers the session's (engine/session.ts); until it does, and in rules tests, it is Chapter 1. */
let chapterSource: () => number = () => 1;
export function setChapterSource(fn: () => number): void {
  chapterSource = fn;
}

/** The level cap in force now: the current chapter's. A hero's own growth table may end sooner. */
export const levelCapNow = (): number => chapterLevelCap(campaign(), chapterSource());


/** The value of a ramp (D-212) in a round: linear from `from` in round 1 to `to` in the commit round, then flat. */
export function rampAt(r: { from: number; to: number }, round: number): number {
  const commit = campaign().tuning.ai.aggression.commitRound;
  const t = Math.min(1, Math.max(0, (round - 1) / (commit - 1)));
  return t >= 1 ? r.to : r.from + (r.to - r.from) * t;
}
