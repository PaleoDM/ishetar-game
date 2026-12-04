/**
 * A HERO'S STATUS PAGE, pure (playtest note 3): what Sombra's guide shows for one hero, laid out like Shining Force II's status
 * screen rather than as prose. `StatusPage.ts` draws it.
 *
 *   header   the approved portrait, the name, the class and a one-line role (the role is the guide's own words, guide.json `roles`)
 *   stats    two columns: Level, HP, the pool and Speed; then Attack, Defense, Magic and Resilience, at the level asked for
 *   special  the hero's traits in plain words (guide.json `traits`), and the way they move when it isn't the party's usual way
 *   rows     one per ability in the learnset: name, cost, range and its first effect; the full card comes from `abilityCard`
 *
 * Attack, Resilience and Speed are modifiers and show a sign; Defense and Magic are target numbers (D-043).
 */
import { type Campaign, type HeroDef, type StatRow, type TraitDef, levelCapNow, xpToNext } from '../../campaign';
import type { HeroProgress } from '../../rules';
import { abilityCard, abilitySummary, type AbilityCardModel, type AbilitySummary, type CardRow } from './abilityText';
import { joinWords, signed, words } from './words';
import { traitText } from '../loadoutText';

export interface StatusStat {
  label: string;
  value: string;
}

export interface StatusAbility extends AbilitySummary {
  /** The level it is learned at. */
  level: number;
  /** Learned at the level the page shows. */
  learned: boolean;
  /** The cost for a column headed by the pool's name: "2", or "Free". */
  costShort: string;
}

export interface HeroStatusModel {
  id: string;
  name: string;
  className: string;
  /** The pool's name ("Mana", "Ki"), or '' for a hero with none. */
  pool: string;
  role: string;
  /** The hero's art id (the catalog's character entry: its portrait). */
  art: string;
  level: number;
  /** Left column: Level, HP, the pool (when the hero has one), Speed. */
  left: StatusStat[];
  /** Right column: Attack, Defense, Magic, Resilience. */
  right: StatusStat[];
  /** Plain-words lines for traits and an unusual way of moving. */
  special: string[];
  abilities: StatusAbility[];
  /** The stats at this level, for an ability card whose numbers depend on them (a growing heal, D-253). */
  stats: StatRow;
  /** From the Party menu (the hero as they stand now): the XP line, in the role line's place. Orange when earning less (D-249). */
  xp?: { text: string; less: boolean };
}

/** The Party menu's view of a hero: their own HP, pool and XP, and whether they're earning less for being ahead (D-249). */
export interface HeroNow {
  progress: HeroProgress;
  less: boolean;
}

/** A trait in the guide's words (guide.json `traits`, `{hero}` and `{n}` filled), or the blacksmith's line when the guide has none. */
export function traitLine(h: HeroDef, t: TraitDef, c: Campaign): string {
  const tpl = c.guide?.traits[t.kind];
  if (!tpl) return traitText(t); // a kind the guide has no line for: the blacksmith's plain words
  const n = 'actions' in t ? t.actions : 'slots' in t ? t.slots : 'amount' in t ? t.amount : '';
  return tpl.split('{hero}').join(h.name).split('{n}').join(String(n)).split('{n+1}').join(String(typeof n === 'number' ? n + 1 : n));
}

/** "Skirmisher: rough ground costs 1": how a hero who moves differently from the party's usual way crosses ground. */
function moveLine(h: HeroDef, c: Campaign): string | null {
  const usual = c.movement.fieldMoveType;
  if (h.moveType === usual) return null;
  const mine = c.movement.cost[h.moveType];
  const base = c.movement.cost[usual];
  if (!mine || !base) return null;
  const diffs = c.movement.kinds.filter((k) => mine[k] !== base[k] && Number.isFinite(mine[k])).map((k) => words(c, 'status.move.cost', { kind: words(c, `move.kind.${k}`), n: mine[k] }));
  if (!diffs.length) return null;
  return words(c, 'status.move', { type: words(c, `move.type.${h.moveType}`), costs: joinWords(c, diffs, 'semi') });
}

/** A hero's growth row at a level (clamped to the table). */
export const statsAt = (h: HeroDef, level: number): StatRow => h.growth[Math.max(1, Math.min(level, h.growth.length || 1)) - 1] ?? h.growth[0];

/**
 * The hero's status page at a level (clamped to the hero's growth table). From the Party menu (`now`), HP and the pool read as the
 * hero has them now, and the XP line takes the role line's place.
 */
export function heroStatus(c: Campaign, heroId: string, level = 1, now?: HeroNow): HeroStatusModel {
  const h = c.heroes[heroId];
  if (!h) throw new Error(`no hero "${heroId}"`);
  const lv = Math.max(1, Math.min(level, h.growth.length || 1));
  const s = h.growth[lv - 1] ?? h.growth[0];
  const stat = (id: string, value: string | number): StatusStat => ({ label: words(c, `stat.${id}`), value: String(value) });
  const left = [stat('level', lv), stat('hp', s.maxHp)];
  if (h.poolName) left.push({ label: h.poolName, value: String(s.maxMana) });
  left.push(stat('speed', signed(s.speed)));
  let xp: HeroStatusModel['xp'];
  if (now) {
    const p = now.progress;
    left[1] = stat('hp', `${p.knockedOut ? 0 : p.hp}/${p.maxHp}`);
    if (h.poolName) left[2] = { label: h.poolName, value: `${p.mana}/${p.maxMana}` };
    const atCap = lv >= Math.min(h.growth.length, levelCapNow());
    const less = now.less && !atCap;
    xp = { text: atCap ? words(c, 'status.xp-max') : words(c, less ? 'status.xp-less' : 'status.xp', { xp: p.xp, max: xpToNext(p.level) }), less };
  }
  const right = [stat('attack', signed(s.attack)), stat('defense', s.defense), stat('magic', s.magic), stat('resilience', signed(s.resilience))];
  const special = h.traits.map((t) => traitLine(h, t, c));
  const move = moveLine(h, c);
  if (move) special.push(move);
  const abilities: StatusAbility[] = [];
  for (const l of h.learnset) {
    const a = c.abilities[l.abilityId];
    if (!a) continue;
    abilities.push({ ...abilitySummary(a, c, { pool: h.poolName, level: lv, stats: s }), level: l.level, learned: l.level <= lv, costShort: a.cost > 0 ? String(a.cost) : words(c, 'card.cost.free') });
  }
  return { id: h.id, name: h.name, className: h.className, pool: h.poolName, role: c.guide?.roles?.[h.id] ?? '', art: h.art, level: lv, left, right, special, abilities, stats: s, ...(xp ? { xp } : {}) };
}

/** The full card for one of the hero's abilities, with the level it is learned at as an extra row. */
export function heroAbilityCard(c: Campaign, heroId: string, abilityId: string, level = 1): AbilityCardModel {
  const h = c.heroes[heroId];
  const card = abilityCard(c.abilities[abilityId], c, { pool: h?.poolName, level, stats: h ? statsAt(h, level) : undefined });
  const at = h?.learnset.find((l) => l.abilityId === abilityId)?.level;
  if (at !== undefined) {
    const learn: CardRow = { key: 'learn', label: words(c, 'card.label.learn'), value: words(c, 'card.learn', { n: at }) };
    card.rows.push(learn);
  }
  return card;
}

/** The heroes Sombra's guide has a page for, in the party's order (the manifest's start party), then any other non-guest hero. */
export function guideHeroIds(c: Campaign): string[] {
  const order = c.manifest.start.party.map((p) => p.hero);
  const rank = (id: string) => (order.includes(id) ? order.indexOf(id) : 99);
  return Object.values(c.heroes)
    .filter((x) => !x.guest)
    .sort((a, b) => rank(a.id) - rank(b.id))
    .map((h) => h.id);
}
