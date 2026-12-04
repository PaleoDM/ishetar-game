import { type AbilityDef, addDice, freeAttackDice, type ConditionDef, type ConditionRider, type DiceSpec, type HeroDef, type Point, STAT_KEYS, type StatKey, type StatRow, type TraitDef, baseMove, getCondition, getGear, getHero, getMonster, getRune, levelCapNow, tuning, xpToNext } from '../campaign';
import type { ConditionInstance, HeroProgress, LevelUpInfo, Unit } from './types';

/** Ability ids a hero knows at `level` (learnset order); the first four fill the slots. */
export function learnedAbilities(def: HeroDef, level: number): string[] {
  return def.learnset.filter((l) => l.level <= level).map((l) => l.abilityId);
}
export const equippedAbilities = (def: HeroDef, level: number): string[] => learnedAbilities(def, level).slice(0, tuning().abilitySlots);

// ---- ability slots: the relearner's logic (D-047, D-048) -------------------------------------

/** The free attack in slot 1 (D-048): a hero's first learned ability. It scales with level and never leaves slot 1. */
export const freeAttackOf = (def: HeroDef, level: number): string | undefined => learnedAbilities(def, level)[0];

/**
 * The ability ids in each slot right now, slot 1 first, as a battle sees them: the chosen list, or the default (first
 * learned). A chosen list always starts with the free attack (the save sanitizer makes sure of it).
 */
export function heroSlots(def: HeroDef, progress: HeroProgress): string[] {
  return progress.equipped.length > 0 ? progress.equipped.slice(0, tuning().abilitySlots) : equippedAbilities(def, progress.level);
}

/** How many slots a hero can fill: the slot limit, or fewer when it has not learned that many abilities yet. */
export const slotCountOf = (def: HeroDef, level: number): number => Math.min(tuning().abilitySlots, learnedAbilities(def, level).length);

/**
 * What the relearner can put in slot `slot` (0-based; slot 0 is the free attack and never changes): every learned
 * ability except the free attack. An empty slot (the hero has fewer abilities equipped than slots) takes only one
 * that is not equipped yet; a filled slot also takes an equipped one, which then trades places with it.
 */
export function slotChoices(def: HeroDef, progress: HeroProgress, slot: number): string[] {
  const now = heroSlots(def, progress);
  if (slot < 1 || slot >= slotCountOf(def, progress.level)) return [];
  const attack = freeAttackOf(def, progress.level);
  return learnedAbilities(def, progress.level).filter((a) => a !== attack && a !== now[slot] && (slot < now.length || !now.includes(a)));
}

/**
 * The slot list after putting `ability` in slot `slot` (0-based), or null when that is not allowed (slot 1, a slot the
 * hero doesn't have, an ability it hasn't learned or the free attack). An ability already equipped in another slot trades
 * places with this slot's. The result is a full, explicit list (slot 1 first): store it as `HeroProgress.equipped`, which
 * is how a battle and a save know the player chose.
 */
export function assignSlot(def: HeroDef, progress: HeroProgress, slot: number, ability: string): string[] | null {
  if (!slotChoices(def, progress, slot).includes(ability)) return null;
  const list = heroSlots(def, progress);
  const from = list.indexOf(ability);
  if (slot >= list.length) list.push(ability);
  else if (from >= 0) [list[slot], list[from]] = [list[from], list[slot]];
  else list[slot] = ability;
  return list;
}

/**
 * A story beat slots a learned ability without a trip to the relearner (P-24): the slot list after `ability` goes into the
 * first empty slot, or, when every slot is full, replaces the LAST slot (never the free attack in slot 1). The same list when
 * it is already equipped. null when the hero has not learned it, or it is the free attack, or the hero has no slot to spare.
 */
export function equipLearned(def: HeroDef, progress: HeroProgress, ability: string): string[] | null {
  const attack = freeAttackOf(def, progress.level);
  if (ability === attack || !learnedAbilities(def, progress.level).includes(ability)) return null;
  const list = heroSlots(def, progress);
  if (list.includes(ability)) return list;
  if (list.length < slotCountOf(def, progress.level)) list.push(ability);
  else if (list.length > 1) list[list.length - 1] = ability;
  else return null;
  return list;
}

/** The top level this hero can be now: the current chapter's level cap (D-275), or the end of its own growth table if that comes first. */
export const maxLevelOf = (def: HeroDef): number => Math.min(def.growth.length, levelCapNow());
export function statRowAt(def: HeroDef, level: number): StatRow {
  return def.growth[Math.min(Math.max(level, 1), def.growth.length) - 1];
}

/** Damage dice for an ability at the user's level: a free attack gains a die at each of the rules' steps (D-301, D-369); everything else is as written. */
export function abilityDamage(ability: AbilityDef, level: number): DiceSpec {
  if (!ability.damage) throw new Error(`${ability.id} has no damage`);
  return addDice(ability.damage, freeAttackDice(tuning(), ability, level));
}

/** The dice an ability adds while its user holds a condition, at a level: a free attack's bonus grows with it (D-301: Hidden +1d10, +2d10 at 5, +3d10 at 11). */
export function bonusDamageDice(ability: AbilityDef, bonus: DiceSpec, level: number): DiceSpec {
  return addDice(bonus, freeAttackDice(tuning(), ability, level));
}

export interface CreateUnitOptions {
  id?: string;
  name?: string;
}

/** The extra points a rune adds to each stat (D-053): none for a unit without one. */
function runeBonus(rune: string | null): Partial<Record<StatKey, number>> {
  if (!rune) return {};
  const r = getRune(rune);
  return r.stat === 'damage' ? {} : { [r.stat]: r.amount };
}

/** What a rune adds to every damage roll (the +1 Damage Rune). */
const runeDamage = (rune: string | null): number => {
  if (!rune) return 0;
  const r = getRune(rune);
  return r.stat === 'damage' ? r.amount : 0;
};

/** Build a battle unit from persisted hero progress (HP, Mana, KO, loadout and gear carry over; conditions end with each battle, D-251). */
export function createHeroUnit(progress: HeroProgress, pos: Point, opts: CreateUnitOptions = {}): Unit {
  const def = getHero(progress.id);
  const row = statRowAt(def, progress.level);
  const rune = runeBonus(progress.rune);
  const custom = progress.equipped.length > 0;
  return {
    id: opts.id ?? def.id,
    name: opts.name ?? def.name,
    side: 'hero',
    kind: 'hero',
    defId: def.id,
    level: progress.level,
    x: pos.x,
    y: pos.y,
    hp: progress.knockedOut ? 0 : progress.hp,
    maxHp: progress.maxHp,
    mana: progress.mana,
    maxMana: progress.maxMana,
    attack: row.attack + (rune.attack ?? 0),
    defense: row.defense + (rune.defense ?? 0),
    magic: row.magic + (rune.magic ?? 0),
    resilience: row.resilience + (rune.resilience ?? 0),
    speed: row.speed + (rune.speed ?? 0),
    moveType: def.moveType,
    move: baseMove(),
    conditions: progress.conditions.map((c) => ({ id: c.id, turns: c.turns, magnitude: c.magnitude ?? getCondition(c.id).magnitude })),
    knockedOut: progress.knockedOut,
    abilities: custom ? progress.equipped.slice(0, tuning().abilitySlots) : equippedAbilities(def, progress.level),
    xp: progress.xp,
    profile: null,
    tier: null,
    traits: [...def.traits, ...(progress.gear ? getGear(progress.gear).traits : [])],
    gear: progress.gear,
    rune: progress.rune,
    customLoadout: custom,
    damageBonus: runeDamage(progress.rune),
    spent: [],
    ai: { lastHitBy: null, memory: [], pack: 'heroes' },
  };
}

/** A fresh HeroProgress at full health for a level (new game, tests). */
export function newHeroProgress(heroId: string, level: number): HeroProgress {
  const row = statRowAt(getHero(heroId), level);
  return { id: heroId, level, xp: 0, hp: row.maxHp, maxHp: row.maxHp, mana: row.maxMana, maxMana: row.maxMana, conditions: [], knockedOut: false, equipped: [], gear: null, rune: null };
}

/** Write a hero unit's end-of-battle state back into the session shape. */
export function heroProgressFromUnit(u: Unit): HeroProgress {
  return {
    id: u.defId,
    level: u.level,
    xp: u.xp,
    hp: u.hp,
    maxHp: u.maxHp,
    mana: u.mana,
    maxMana: u.maxMana,
    // Conditions end with the battle (D-251): they count down in turns, and no turns pass outside one. HP, Mana or Ki and
    // knock-outs still carry over to the next battle until a shrine rest (D-047).
    conditions: [],
    knockedOut: u.knockedOut,
    equipped: u.customLoadout ? [...u.abilities] : [],
    gear: u.gear,
    rune: u.rune,
  };
}

export interface CreateMonsterOptions extends CreateUnitOptions {
  /** This enemy's own chance to drop something, in place of its drop table's (D-211). */
  dropChance?: number;
  pack?: string;
  tag?: string;
  holdBack?: { untilRound: number; heroWithin: number };
  charge?: boolean;
}

export function createMonsterUnit(monsterId: string, pos: Point, opts: CreateMonsterOptions = {}): Unit {
  const def = getMonster(monsterId);
  const s = def.stats;
  const u: Unit = {
    id: opts.id ?? def.id,
    name: opts.name ?? def.name,
    side: 'enemy',
    kind: 'monster',
    defId: def.id,
    level: def.level,
    x: pos.x,
    y: pos.y,
    hp: s.maxHp,
    maxHp: s.maxHp,
    mana: s.maxMana,
    maxMana: s.maxMana,
    attack: s.attack,
    defense: s.defense,
    magic: s.magic,
    resilience: s.resilience,
    speed: s.speed,
    moveType: def.moveType,
    move: baseMove(),
    conditions: [],
    knockedOut: false,
    abilities: [...def.abilities],
    xp: 0,
    profile: def.profile,
    tier: def.tier,
    traits: [...def.traits],
    gear: null,
    rune: null,
    customLoadout: false,
    damageBonus: 0,
    spent: [],
    ai: { lastHitBy: null, memory: [], pack: opts.pack ?? 'a' },
  };
  if (opts.tag !== undefined) u.tag = opts.tag;
  if (opts.dropChance !== undefined) u.dropChance = opts.dropChance;
  if (opts.holdBack) u.holdBack = { ...opts.holdBack };
  if (opts.charge) u.charge = true;
  return u;
}

// ---- conditions -------------------------------------------------------------------

export const hasCondition = (u: Unit, id: string) => u.conditions.some((c) => c.id === id);
export const getConditionInstance = (u: Unit, id: string): ConditionInstance | undefined => u.conditions.find((c) => c.id === id);

/** The definitions of every condition the unit currently holds, with its instance. */
function heldDefs(u: Unit): { inst: ConditionInstance; def: ConditionDef }[] {
  return u.conditions.map((inst) => ({ inst, def: getCondition(inst.id) }));
}

/**
 * Total shift to a stat from held conditions: the sum of `shifts[stat] * magnitude`, with no cap, as in the original
 * (Hidden and Barkskin together are +4 Defense). Guarded +2 Defense is `{ defense: 1 }` at magnitude 2.
 */
export function statShift(u: Unit, stat: StatKey): number {
  let total = 0;
  for (const { inst, def } of heldDefs(u)) total += (def.shifts[stat] ?? 0) * inst.magnitude;
  return total;
}

/** Whether a held condition halves the damage the unit takes (Uncanny Dodge). */
export const takesHalfDamage = (u: Unit): boolean => u.conditions.some((c) => getCondition(c.id).halvesDamage);

/** Whether a held condition pins the unit in place (Snared). */
export const isRooted = (u: Unit): boolean => u.conditions.some((c) => getCondition(c.id).rooted);

/** Damage as the unit takes it: halved (rounded down, minimum 1) while it holds a halving condition. */
export const incomingDamage = (u: Unit, amount: number): number =>
  amount > 0 && takesHalfDamage(u) ? Math.max(1, Math.floor(amount / 2)) : amount;

/** A stat as the dice see it: the unit's base value plus its condition shift. */
export const effectiveStat = (u: Unit, stat: StatKey): number => u[stat] + statShift(u, stat);

/** Defense including condition shifts (Guarded +2). Land effect is added separately. */
export const effectiveDefense = (u: Unit): number => effectiveStat(u, 'defense');
export const conditionDefenseBonus = (u: Unit): number => statShift(u, 'defense');

export function hasTrait<K extends TraitDef['kind']>(u: Unit, kind: K): Extract<TraitDef, { kind: K }> | undefined {
  return u.traits.find((t): t is Extract<TraitDef, { kind: K }> => t.kind === kind);
}

/** Magnitude a rider lands with: its own, else by the source's level, else the condition's default. */
export function riderMagnitude(rider: ConditionRider, sourceLevel: number): number {
  if (rider.magnitude !== undefined) return rider.magnitude;
  let m: number | undefined;
  for (const step of rider.magnitudeByLevel ?? []) if (step.level <= sourceLevel) m = step.magnitude;
  return m ?? getCondition(rider.id).magnitude;
}

/**
 * Put a condition on a unit. Re-applying refreshes to the longer duration and the bigger magnitude.
 * `isActiveTurn` marks it fresh so it does not lose a turn to the tick at the end of the turn it was
 * applied in. Returns whether anything changed (new, longer, or stronger).
 */
export function applyCondition(u: Unit, id: string, turns: number, isActiveTurn: boolean, magnitude?: number): boolean {
  if (turns <= 0) return false;
  const def = getCondition(id);
  const mag = magnitude ?? def.magnitude;
  const existing = getConditionInstance(u, id);
  if (existing) {
    const longer = turns > existing.turns;
    const stronger = mag > existing.magnitude;
    if (!longer && !stronger) return false;
    if (longer) {
      existing.turns = turns;
      delete existing.slotsLeft; // a longer refresh counts its first turn in full (D-258)
    }
    if (stronger) existing.magnitude = mag;
    if (isActiveTurn) existing.fresh = true;
    return true;
  }
  u.conditions.push(isActiveTurn ? { id, turns, magnitude: mag, fresh: true } : { id, turns, magnitude: mag });
  return true;
}

/** A condition that will land on a unit. */
export interface PlannedCondition {
  id: string;
  turns: number;
  magnitude: number;
}

export interface ConditionPlan {
  landed: PlannedCondition | null;
  /** The id that did not land (its turns came to 0), for the "cancelled by the save" line. */
  cancelled: string | null;
}

/** Decide what a condition does to this target: it lands as rolled, or not at all when its turns are 0. Pure. */
export function planCondition(target: Unit, id: string, turns: number, magnitude: number): ConditionPlan {
  void target;
  if (turns <= 0) return { landed: null, cancelled: id };
  return { landed: { id, turns, magnitude }, cancelled: null };
}

/** Apply a planned condition to its target. Returns whether anything changed. */
export function applyPlanned(u: Unit, p: PlannedCondition, isActiveTurn: boolean): boolean {
  return applyCondition(u, p.id, p.turns, isActiveTurn, p.magnitude);
}

/**
 * The holder took damage: remove conditions that end on damage (Asleep). Returns the removed ids.
 * (A unit knocked out loses everything anyway; callers skip this for knock-outs.)
 */
export function endConditionsOnDamage(u: Unit): string[] {
  const ended: string[] = [];
  u.conditions = u.conditions.filter((c) => {
    if (!getCondition(c.id).endsOnDamage) return true;
    ended.push(c.id);
    return false;
  });
  return ended;
}

/**
 * The holder was hit by an attack: remove conditions that end on a hit (Exposed is spent by the next attack against it).
 * Returns the removed ids. Callers use it for attack rolls only; a spell's save does not spend it.
 */
export function endConditionsOnHit(u: Unit): string[] {
  const ended: string[] = [];
  u.conditions = u.conditions.filter((c) => {
    if (!getCondition(c.id).endsOnHit) return true;
    ended.push(c.id);
    return false;
  });
  return ended;
}

/** Abilities a hero would have equipped at `level` that it did not have equipped at `from` (used by level-ups). */
function newlyLearned(def: HeroDef, from: number, to: number): string[] {
  const before = new Set(learnedAbilities(def, from));
  return learnedAbilities(def, to).filter((a) => !before.has(a));
}

/**
 * Bank XP on a hero without levelling it (D-208: levels come after the battle, `levelUp`). A hero at the level cap banks nothing.
 * `xp` can pass the cost of the next level until then.
 */
export function addXp(u: Unit, amount: number): void {
  if (u.kind !== 'hero' || amount <= 0) return;
  if (u.level >= maxLevelOf(getHero(u.defId))) return;
  u.xp += amount;
}

/**
 * Pay out the levels a hero's banked XP has bought (D-207: level 2 costs 50, every later level 100): stats jump to the table
 * row for the new level (plus the rune's bonus), and HP and the pool (Mana or Ki) are fully refilled (D-208, which replaced
 * D-052's "add the increase, no refill"). A knocked-out hero stays at 0 HP. Units at the level cap bank nothing. A hero on the
 * default loadout re-equips the first learned abilities; one with a chosen loadout keeps it and takes newly learned abilities
 * into any open slots. Call it when the battle is over (`concludeBattle`), never during one.
 */
export function levelUp(u: Unit): LevelUpInfo[] {
  if (u.kind !== 'hero') return [];
  const def = getHero(u.defId);
  const cap = maxLevelOf(def);
  const rune = runeBonus(u.rune);
  const ups: LevelUpInfo[] = [];
  while (u.level < cap && u.xp >= xpToNext(u.level)) {
    u.xp -= xpToNext(u.level);
    const before = statRowAt(def, u.level);
    const after = statRowAt(def, u.level + 1);
    const gains = {
      maxHp: after.maxHp - before.maxHp,
      maxMana: after.maxMana - before.maxMana,
      attack: after.attack - before.attack,
      defense: after.defense - before.defense,
      magic: after.magic - before.magic,
      resilience: after.resilience - before.resilience,
      speed: after.speed - before.speed,
    };
    const learnedBefore = new Set(u.abilities);
    const from = u.level;
    u.level += 1;
    u.maxHp += gains.maxHp;
    u.maxMana += gains.maxMana;
    // A level-up fully refills HP and the pool, Mana or Ki (D-208, as the original did). A knocked-out hero stays down until a heal or a shrine (D-050).
    if (!u.knockedOut) u.hp = u.maxHp;
    u.mana = u.maxMana;
    for (const k of STAT_KEYS) u[k] = after[k] + (rune[k] ?? 0);
    if (u.customLoadout) {
      const room = tuning().abilitySlots - u.abilities.length;
      u.abilities = [...u.abilities, ...newlyLearned(def, from, u.level).filter((a) => !u.abilities.includes(a)).slice(0, Math.max(0, room))];
    } else u.abilities = equippedAbilities(def, u.level);
    ups.push({
      unitId: u.id,
      name: u.name,
      from: u.level - 1,
      to: u.level,
      gains,
      learned: u.abilities.filter((a) => !learnedBefore.has(a)),
    });
  }
  if (u.level >= cap) u.xp = 0;
  return ups;
}

/** Bank XP and pay out the levels at once, for anything outside a battle. */
export function grantXp(u: Unit, amount: number): LevelUpInfo[] {
  addXp(u, amount);
  return levelUp(u);
}
