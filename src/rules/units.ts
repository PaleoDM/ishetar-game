import { type AbilityDef, type ConditionDef, type ConditionRider, type DiceSpec, type HeroDef, type MoveType, type Point, type RevealWay, STAT_KEYS, type StatKey, type StatRow, type TraitDef, baseMove, getCondition, getGear, getHero, getMonster, getRune, isUntilBroken, tuning, xpToNext } from '../campaign';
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

export const maxLevelOf = (def: HeroDef): number => def.growth.length;
export function statRowAt(def: HeroDef, level: number): StatRow {
  return def.growth[Math.min(Math.max(level, 1), def.growth.length) - 1];
}

/** Damage dice for an ability at a unit level (cantrip scaling, D-048). */
export function abilityDamage(ability: AbilityDef, level: number): DiceSpec {
  if (!ability.damage) throw new Error(`${ability.id} has no damage`);
  let d = ability.damage;
  for (const step of ability.damageByLevel ?? []) if (step.level <= level) d = step.damage;
  return d;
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

/** Build a battle unit from persisted hero progress (HP, Mana, conditions, KO, loadout and gear carry over). */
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
    immune: [],
    traits: [...def.traits, ...(progress.gear ? getGear(progress.gear).traits : [])],
    gear: progress.gear,
    rune: progress.rune,
    customLoadout: custom,
    damageBonus: runeDamage(progress.rune),
    spent: [],
    resolve: {},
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
    // A temporary HP buffer ends with the battle (the buffer itself is not saved), so its condition is not carried out.
    // Neither is one that lasts "until broken" (Hidden, Exposed): there is no turn count to carry, and it belongs to the fight.
    conditions: u.conditions.filter((c) => !getCondition(c.id).tempHp && !isUntilBroken(c.turns)).map((c) => ({ id: c.id, turns: c.turns, magnitude: c.magnitude })),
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
  hidden?: RevealWay[];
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
    immune: [...def.immune],
    traits: [...def.traits],
    gear: null,
    rune: null,
    customLoadout: false,
    damageBonus: 0,
    spent: [],
    resolve: {},
    ai: { lastHitBy: null, memory: [], pack: opts.pack ?? 'a' },
  };
  if (opts.tag !== undefined) u.tag = opts.tag;
  if (opts.dropChance !== undefined) u.dropChance = opts.dropChance;
  if (opts.hidden?.length) u.hidden = [...opts.hidden];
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
 * Total shift to a stat from held conditions (power-curve 7.2): the sum of `shifts[stat] * magnitude`,
 * clamped to +/- `tuning().conditions.statShiftCap`. Guarded +2 Defense is `{ defense: 1 }` at magnitude 2.
 */
export function statShift(u: Unit, stat: StatKey): number {
  let total = 0;
  for (const { inst, def } of heldDefs(u)) total += (def.shifts[stat] ?? 0) * inst.magnitude;
  const cap = tuning().conditions.statShiftCap;
  return Math.max(-cap, Math.min(cap, total));
}

/** A stat as the dice see it: the unit's base value plus its condition shift. */
export const effectiveStat = (u: Unit, stat: StatKey): number => u[stat] + statShift(u, stat);

/** Defense including condition shifts (Guarded +2). Land effect is added separately. */
export const effectiveDefense = (u: Unit): number => effectiveStat(u, 'defense');
export const conditionDefenseBonus = (u: Unit): number => statShift(u, 'defense');

/** Whether any held condition grants this unit immunity to `id` (Aura of Purity). */
function grantedImmunity(u: Unit, id: string): boolean {
  return heldDefs(u).some(({ def }) => def.grantsImmunity.includes(id));
}

/** Immune by definition (monster `immune`), by an `immune` trait (gear), or by a held condition. */
export function isImmune(u: Unit, id: string): boolean {
  if (u.immune.includes(id)) return true;
  if (u.traits.some((t) => t.kind === 'immune' && t.conditions.includes(id))) return true;
  return grantedImmunity(u, id);
}

/** The movement type the unit walks with now: a held condition may override it (Wings of Dawn: flying). */
export function unitMoveType(u: Unit): MoveType {
  for (const { def } of heldDefs(u)) if (def.moveTypeOverride) return def.moveTypeOverride;
  return u.moveType;
}

/** Whether a held condition lets the unit's movement pass through enemy-held tiles (Blink Step). */
export const passesEnemies = (u: Unit): boolean => heldDefs(u).some(({ def }) => def.passesEnemies === true);

/** The temporary HP the unit has now: its buffer, but only while a condition that grants one is still held (it ends with the condition). */
export const tempHpOf = (u: Unit): number => ((u.tempHp ?? 0) > 0 && heldDefs(u).some(({ def }) => !!def.tempHp) ? (u.tempHp as number) : 0);

/** Spend temporary HP first. Returns how much it took and how much is left for HP. */
export function absorbTempHp(u: Unit, amount: number): { absorbed: number; rest: number } {
  const absorbed = Math.min(tempHpOf(u), amount);
  if (absorbed > 0) u.tempHp = (u.tempHp as number) - absorbed;
  return { absorbed, rest: amount - absorbed };
}

/** Whether a held condition stops the unit from moving at all (Rooted). */
export const isRooted = (u: Unit): boolean => heldDefs(u).some(({ def }) => def.noMove === true);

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
    if (longer) existing.turns = turns;
    if (stronger) existing.magnitude = mag;
    if (isActiveTurn) existing.fresh = true;
    if (def.tempHp) u.tempHp = def.tempHp; // a refresh refills the buffer; it never stacks
    return true;
  }
  u.conditions.push(isActiveTurn ? { id, turns, magnitude: mag, fresh: true } : { id, turns, magnitude: mag });
  if (def.tempHp) u.tempHp = def.tempHp;
  return true;
}

/** A condition that will actually land on a unit, after immunity and the boss rules. */
export interface PlannedCondition {
  id: string;
  turns: number;
  magnitude: number;
  /** Set when a boss weakened a strong condition into this one: the original id (resolve is set on apply). */
  weakenedFrom?: string;
}

export interface ConditionPlan {
  landed: PlannedCondition | null;
  /** The id that did not land (immune, or the boss's resolve held), for the "resisted" line. */
  cancelled: string | null;
  /** Why it did not land. */
  reason: 'immune' | 'resolve' | null;
}

/**
 * Decide what a condition does to this target (power-curve 7.3). Immune: nothing. A boss weakens a
 * strong condition into its `bossWeakensTo` (and then resists the original for a while), and caps weak
 * debuffs at `bossWeakTurnCap` turns. Pure: it reads the unit but changes nothing.
 */
export function planCondition(target: Unit, id: string, turns: number, magnitude: number): ConditionPlan {
  if (turns <= 0) return { landed: null, cancelled: id, reason: null };
  if (isImmune(target, id)) return { landed: null, cancelled: id, reason: 'immune' };
  const def = getCondition(id);
  const boss = target.kind === 'monster' && getMonster(target.defId).boss;
  if (boss) {
    if (def.strength === 'strong' && def.bossWeakensTo) {
      if ((target.resolve[id] ?? 0) > 0) return { landed: null, cancelled: id, reason: 'resolve' };
      const to = def.bossWeakensTo;
      if (isImmune(target, to.id)) return { landed: null, cancelled: id, reason: 'immune' };
      return { landed: { id: to.id, turns: to.turns, magnitude: getCondition(to.id).magnitude, weakenedFrom: id }, cancelled: null, reason: null };
    }
    if (def.strength === 'weak' && def.kind === 'debuff') turns = Math.min(turns, tuning().conditions.bossWeakTurnCap);
  }
  return { landed: { id, turns, magnitude }, cancelled: null, reason: null };
}

/** Apply a planned condition to its target. Returns whether anything changed. */
export function applyPlanned(u: Unit, p: PlannedCondition, isActiveTurn: boolean): boolean {
  const changed = applyCondition(u, p.id, p.turns, isActiveTurn, p.magnitude);
  if (p.weakenedFrom) u.resolve[p.weakenedFrom] = tuning().conditions.bossResolveTurns;
  return changed;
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
