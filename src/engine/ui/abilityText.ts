/**
 * THE ABILITY CARD'S WORDS (playtest note 4), pure. One model, read live from an ability's data, that every place an ability is
 * shown draws: Sombra's Relearn, the guide's hero pages and the battle's ability menu (`AbilityCard.ts` draws it). A card is one
 * line of prose (the ability's own description) and a small table:
 *
 *   Type        how it resolves: an attack roll, a spell the target saves against, or a sure effect (heal, buff, ...)
 *   Target/Area one enemy, one ally, yourself, or the area's shape and size (counted from the rules' own shape code)
 *   Range       how far it reaches
 *   Cost        Free, or the hero's pool ("2 Mana", "1 Ki")
 *   Effect      the dice: damage, healing, a restore, a cleanse, a zone
 *   Save        only for a spell or an attack with a save: what a passed save does
 *   Conditions  only when it puts a condition on someone: which, how long, and how long on a passed save
 *   Note        only when a rule gates it: "Not while Hidden"
 *
 * Every word is a `text.json` entry (`card.*`); every number is the data's: a rolled duration shows its dice ("Held 1d4 turns (1 on
 * a save)"), a condition that lasts until broken says so and how it breaks, never a counter, and a condition's effect is worked out
 * from its definition ("+2 Defense", "1d4 damage a turn"). The prose is the description's first sentence (up to the first colon or
 * full stop), so a description can go on to spell out its numbers for whoever reads the data without the card saying them twice.
 */
import { type AbilityDef, type Campaign, type ConditionDef, type ConditionRider, type DiceSpec, type ShapeKind, type StatKey, type ZoneDef, abilityHeal, addDice, freeAttackDice, freeAttackMaxDice } from '../../campaign';
import { shapeTiles } from '../../rules/shapes';
import { joinWords, showDice, words } from './words';

export type CardRowKey = 'type' | 'target' | 'range' | 'cost' | 'effect' | 'save' | 'conditions' | 'note' | 'learn';

export interface CardRow {
  key: CardRowKey;
  label: string;
  value: string;
}

export interface AbilityCardModel {
  id: string;
  name: string;
  /** One line of prose: what the ability is. */
  prose: string;
  rows: CardRow[];
}

/** The one-row summary a list shows (the hero page's ability table). */
export interface AbilitySummary {
  id: string;
  name: string;
  cost: string;
  range: string;
  effect: string;
}

export interface CardOptions {
  /** The user's pool name ("Mana", "Ki"). Empty or missing: the campaign's generic pool word. */
  pool?: string;
  /** The user's level: picks the right step of a level-scaled damage die. Missing: the first step, marked as growing. */
  level?: number;
  /** The user's stats at that level, for a heal that adds one (D-253). */
  stats?: Partial<Record<StatKey, number>>;
}

/** The heal at this level (D-253: a growing heal rolls once per level and adds the caster's stat), and whether it grows. */
function healAt(a: AbilityDef, o: CardOptions): { dice: DiceSpec; grows: boolean } | null {
  const dice = abilityHeal(a, o.level ?? 1, o.stats);
  return dice ? { dice, grows: !!a.healPerLevel && o.level === undefined } : null;
}

/** A duration as a player reads it: "1 turn", "3 turns", "1d4 turns". */
const turnsOf = (c: Campaign, turns: number, dice?: DiceSpec): string =>
  dice ? words(c, 'card.turns.n', { n: showDice(dice) }) : turns === 1 ? words(c, 'card.turns.one') : words(c, 'card.turns.n', { n: turns });

/** The card's line of prose: the description's first sentence (up to the first colon or full stop). */
export function proseOf(description: string): string {
  const m = /^(.*?)(?::\s|\.\s|\.$|$)/.exec(description.trim());
  const first = (m?.[1] ?? description).trim();
  return first ? `${first}.` : '';
}

const poolWord = (c: Campaign, pool?: string): string => pool || words(c, 'card.pool');

/**
 * The damage die at a level: a free attack has the dice that level has earned (D-301). With no level it is the first step, marked as growing
 * (the card says "more at higher levels") when the rules give this ability more dice later.
 */
function damageAt(outer: AbilityDef, c: Campaign, level?: number): { dice: DiceSpec; grows: boolean } | null {
  const a = outer.flurry ? (c.abilities[outer.flurry.ability] ?? outer) : outer; // a Flurry shows the damage of one blow
  if (!a.damage) return null;
  if (level === undefined) return { dice: a.damage, grows: freeAttackMaxDice(c.tuning, a) > 0 };
  return { dice: addDice(a.damage, freeAttackDice(c.tuning, a, level)), grows: false };
}

/** What a condition-triggered bonus adds at a level (Psychic Dagger's +1d10 while Hidden, +2d10 at level 5). */
const bonusAt = (a: AbilityDef, c: Campaign, b: { damage: DiceSpec }, level?: number): DiceSpec => (level === undefined ? b.damage : addDice(b.damage, freeAttackDice(c.tuning, a, level)));

/** How many squares a shape covers (from the rules' own shape code, so a new or resized shape counts itself). */
export function shapeSize(shape: ShapeKind, range: number): number {
  const big = { width: 99, height: 99 };
  const at = { x: 49, y: 49 };
  return shapeTiles(big, shape, at, { x: at.x + 1, y: at.y }, Math.max(1, range)).length;
}

const isArea = (a: AbilityDef): boolean => a.shape !== 'single';

/** The card's Type (D-256): Attack, Spell Save, Heal, Buff, Debuff, Cleanse, Terrain, and Special for anything else. */
function typeOf(a: AbilityDef, c: Campaign): string {
  if (a.roll === 'attack') return words(c, 'card.type.attack');
  if (a.roll === 'save') return words(c, 'card.type.spell');
  if (a.zone && !a.damage) return words(c, 'card.type.terrain');
  if (a.verb === 'heal' || a.verb === 'buff' || a.verb === 'debuff' || a.verb === 'restore') return words(c, `card.type.${a.verb}`);
  return words(c, 'card.type.special');
}

function targetOf(a: AbilityDef, c: Campaign): { key: 'target' | 'area'; value: string } {
  if (!isArea(a)) return { key: 'target', value: words(c, `card.target.${a.target}`) };
  return { key: 'area', value: words(c, 'card.area.value', { shape: words(c, `card.shape.${a.shape}`), n: shapeSize(a.shape, a.range) }) };
}

function rangeOf(a: AbilityDef, c: Campaign): string {
  if (a.target === 'self' || a.range <= 0) return words(c, 'card.range.self');
  return String(a.range);
}

const costOf = (a: AbilityDef, c: Campaign, o: CardOptions): string =>
  a.cost > 0 ? words(c, 'card.cost.n', { n: a.cost, pool: poolWord(c, o.pool) }) : words(c, 'card.cost.free');

function effectsOf(a: AbilityDef, c: Campaign, o: CardOptions): string[] {
  const out: string[] = [];
  const dmg = damageAt(a, c, o.level);
  if (dmg) out.push(words(c, dmg.grows ? 'card.effect.damage-grows' : 'card.effect.damage', { dice: showDice(dmg.dice) }));
  for (const b of a.bonusDamage ?? []) out.push(words(c, 'card.effect.bonus', { dice: showDice(bonusAt(a, c, b, o.level)), name: c.conditions[b.userHas]?.name ?? b.userHas }));
  const heal = healAt(a, o);
  if (heal) out.push(words(c, heal.grows ? 'card.effect.heal-grows' : 'card.effect.heal', { dice: showDice(heal.dice) }));
  if (a.cleanse) out.push(words(c, 'card.effect.cleanse'));
  if (a.zone) {
    const z = c.zones[a.zone.id];
    const base = words(c, 'card.effect.zone', { zone: z?.name ?? a.zone.id, turns: turnsOf(c, a.zone.turns, a.zone.turnsDice) });
    const does = z ? zoneEffect(z, c) : '';
    out.push(does ? words(c, 'card.cond.does', { base, does }) : base);
  }
  return out;
}

const hasSave = (a: AbilityDef): boolean => a.roll === 'save';

function saveOf(a: AbilityDef, c: Campaign): string | null {
  if (a.roll !== 'save') return null;
  return words(c, a.damage ? 'card.save.half' : 'card.save.resist');
}

/** What a condition does, worked out from its definition: "+2 Defense", "1d4 damage a turn", "loses its turns". */
export function conditionEffect(def: ConditionDef, c: Campaign, r?: ConditionRider): string {
  const mag = r?.magnitudeDice ? showDice(r.magnitudeDice) : String(r?.magnitude ?? def.magnitude);
  const parts: string[] = [];
  if (def.dot) parts.push(words(c, 'card.cond.dot', { n: mag }));
  for (const [stat, sign] of Object.entries(def.shifts)) {
    if (!sign) continue;
    const n = r?.magnitudeDice ? mag : String(Math.abs(sign * Number(r?.magnitude ?? def.magnitude)));
    parts.push(words(c, sign > 0 ? 'card.cond.up' : 'card.cond.down', { n, stat: words(c, `stat.${stat}`) }));
  }
  if (def.hot) parts.push(words(c, 'card.cond.hot', { n: mag }));
  if (def.rooted) parts.push(words(c, 'card.cond.rooted'));
  if (def.halvesDamage) parts.push(words(c, 'card.cond.halves'));
  if (def.skipsTurn) parts.push(words(c, 'card.cond.skips'));
  return joinWords(c, parts, 'comma');
}

/** What a zone does to whoever is in it, from its definition: "+1 Move, 1d6 damage in it". */
export function zoneEffect(z: ZoneDef, c: Campaign): string {
  const parts: string[] = [];
  if (z.extraMoveCost) parts.push(words(c, 'card.zone.move', { n: z.extraMoveCost }));
  const hurt = z.damageAtTurnStart ?? z.damageOnEnter;
  if (hurt) parts.push(words(c, 'card.zone.damage', { dice: showDice(hurt) }));
  return joinWords(c, parts, 'comma');
}

/** How a condition that lasts until broken ends, from its definition: "it ends when you attack or are hurt". */
function breaksOf(def: ConditionDef | undefined, c: Campaign, onUser: boolean): string | null {
  if (!def) return null;
  const ways: string[] = [];
  if (def.endsOnAttack) ways.push(words(c, onUser ? 'card.breaks.attack-you' : 'card.breaks.attack'));
  if (def.endsOnDamage) ways.push(words(c, onUser ? 'card.breaks.hurt-you' : 'card.breaks.hurt'));
  if (def.endsOnHit) ways.push(words(c, 'card.breaks.hit'));
  return ways.length ? words(c, 'card.breaks', { ways: joinWords(c, ways, 'or') }) : null;
}

/** What a passed save leaves of an effect that shrinks rather than shortens: Fear's "-1 and -1". */
function savedEffect(def: ConditionDef, c: Campaign, n: number): string {
  const parts = Object.values(def.shifts)
    .filter((sign): sign is number => !!sign)
    .map((sign) => words(c, sign > 0 ? 'card.cond.up-n' : 'card.cond.down-n', { n: Math.abs(sign * n) }));
  return parts.length ? joinWords(c, parts, 'and') : String(n);
}

/**
 * "Held 1d4 turns (1 on a save): loses its turns": a rider, what a passed save leaves of it, and what it does. A save that shrinks the
 * effect instead of the turns (Fear) is said after the effect, "Fear 1d4 turns: -2 Attack, -2 Defense (-1 and -1 on a save)" (D-390).
 */
function riderText(r: ConditionRider, c: Campaign, saved: boolean): string {
  const def = c.conditions[r.id];
  const turns = r.untilBroken ? words(c, 'card.turns.until-broken') : turnsOf(c, r.turns, r.turnsDice);
  let base = words(c, 'card.cond.on', { name: def?.name ?? r.id, turns });
  let does = def ? conditionEffect(def, c, r) : '';
  if (saved && !r.untilBroken) {
    if (r.savedMagnitude !== undefined && def && does) {
      does = words(c, 'card.cond.with-save', { base: does, after: words(c, 'card.cond.saved-mag', { n: savedEffect(def, c, r.savedMagnitude) }) });
    } else {
      let after: string;
      if (r.savedTurns !== undefined) after = r.savedTurns === 0 ? words(c, 'card.cond.saved-none') : words(c, 'card.cond.saved-n', { n: r.savedTurns });
      else after = def?.strength === 'strong' ? words(c, 'card.cond.saved-none') : words(c, 'card.cond.saved-half');
      base = words(c, 'card.cond.with-save', { base, after });
    }
  }
  return does ? words(c, 'card.cond.does', { base, does }) : base;
}

function conditionsOf(a: AbilityDef, c: Campaign): string[] {
  const out: string[] = [];
  if (a.condition) out.push(riderText(a.condition, c, hasSave(a)));
  return out;
}

function notesOf(a: AbilityDef, c: Campaign): string[] {
  const out: string[] = [];
  const onUser = a.target === 'self';
  const r = a.condition;
  const b = r?.untilBroken ? breaksOf(c.conditions[r.id], c, onUser) : null;
  if (b) out.push(b);
  if (a.gates?.userLacks?.length) out.push(words(c, 'card.note.not-while', { names: joinWords(c, a.gates.userLacks.map((id) => c.conditions[id]?.name ?? id), 'or') }));
  return out;
}

const join = (c: Campaign, parts: string[]): string => joinWords(c, parts, 'semi');

/** The whole card for an ability, from its data. */
export function abilityCard(a: AbilityDef, c: Campaign, o: CardOptions = {}): AbilityCardModel {
  const row = (key: CardRowKey, value: string): CardRow => ({ key, label: words(c, `card.label.${key}`), value });
  const t = targetOf(a, c);
  // An area reads "Area: Cross, 5 squares"; a single target "Target: One enemy". Same row, so layouts never shift.
  const target: CardRow = { key: 'target', label: words(c, `card.label.${t.key}`), value: t.value };
  const rows: CardRow[] = [row('type', typeOf(a, c)), target, row('range', rangeOf(a, c)), row('cost', costOf(a, c, o))];
  const eff = effectsOf(a, c, o);
  if (eff.length) rows.push(row('effect', join(c, eff)));
  const save = saveOf(a, c);
  if (save) rows.push(row('save', save));
  const conds = conditionsOf(a, c);
  if (conds.length) rows.push(row('conditions', join(c, conds)));
  const notes = notesOf(a, c);
  if (notes.length) rows.push(row('note', join(c, notes)));
  return { id: a.id, name: a.name, prose: proseOf(a.description), rows };
}

/** The short effect for a one-row list: the first thing it does, in a few letters ("1d10 dmg", "Heal 2d6", "Held"). */
function shortEffect(a: AbilityDef, c: Campaign, o: CardOptions): string {
  const dmg = damageAt(a, c, o.level);
  if (dmg) return words(c, 'card.short.damage', { dice: showDice(dmg.dice) });
  const heal = healAt(a, o);
  if (heal) return words(c, 'card.short.heal', { dice: showDice(heal.dice) });
  if (a.condition) {
    const cd = c.conditions[a.condition.id];
    return cd?.shortName ?? cd?.name ?? a.condition.id;
  }
  if (a.cleanse) return words(c, 'card.short.cleanse');
  if (a.zone) {
    // A zone shows what it does to whoever it catches ("2d6 dmg"), the way a damage spell shows its dice; one with no damage shows its name.
    const z = c.zones[a.zone.id];
    const hurt = z?.damageAtTurnStart ?? z?.damageOnEnter;
    return hurt ? words(c, 'card.short.damage', { dice: showDice(hurt) }) : (z?.name ?? a.zone.id);
  }
  return '';
}

/** The one-row summary of an ability: name, cost, range and its first effect. */
export function abilitySummary(a: AbilityDef, c: Campaign, o: CardOptions = {}): AbilitySummary {
  return { id: a.id, name: a.name, cost: costOf(a, c, o), range: rangeOf(a, c), effect: shortEffect(a, c, o) };
}
