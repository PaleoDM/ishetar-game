/**
 * CONTENT FILE SCHEMAS (zod). One schema per file type in a campaign folder. These validate the
 * JSON as written on disk; src/campaign/compile.ts then turns it into the compiled types in
 * ./types.ts and checks every cross-reference.
 *
 * Every object is strict: an unknown key is an error, so a typo never silently does nothing.
 * Optional fields get their defaults here, so the compiler sees complete objects.
 * The format is documented for authors in docs/architecture.md §3.
 */
import { z } from 'zod';
import { isDice } from './dice';
import type { Condition, StoryAction, Trigger } from './types';

// ---------------------------------------------------------------------------------------------
// Shared pieces
// ---------------------------------------------------------------------------------------------

/** Content ids: letters, digits, '-' and '_' (terrain keeps the prototype's camelCase tile names). */
export const Id = z.string().regex(/^[A-Za-z0-9][A-Za-z0-9_-]*$/, 'ids use letters, digits, "-" and "_"');
/** Flags and vars also allow ':' (namespaces like `event:` and `stage:`). */
export const FlagName = z.string().regex(/^[A-Za-z0-9][A-Za-z0-9_:.-]*$/, 'flag names use letters, digits and "-_:."');

/** Dice as a string ("1d8", "4+1d4", "10") or a whole number. */
export const Dice = z
  .union([z.string(), z.number().int().nonnegative()])
  .transform((v) => String(v))
  .refine(isDice, { message: 'not a dice expression like "1d8", "4+1d4" or "10"' });

export const PointSchema = z.strictObject({ x: z.number().int(), y: z.number().int() });
export const FacingSchema = z.enum(['up', 'down', 'left', 'right']);
const StatKeySchema = z.enum(['attack', 'defense', 'magic', 'resilience', 'speed']);

/** A stat row as an object, or as [HP, Pool, Attack, Defense, Magic, Resilience, Speed]. */
const StatRowObject = z.strictObject({
  maxHp: z.number().int().positive(),
  maxMana: z.number().int().nonnegative(),
  attack: z.number().int(),
  defense: z.number().int(),
  magic: z.number().int(),
  resilience: z.number().int(),
  speed: z.number().int(),
});
export const StatRowSchema = z.union([
  StatRowObject,
  z
    .tuple([z.number(), z.number(), z.number(), z.number(), z.number(), z.number(), z.number()])
    .transform(([maxHp, maxMana, attack, defense, magic, resilience, speed]) => ({ maxHp, maxMana, attack, defense, magic, resilience, speed }))
    .pipe(StatRowObject),
]);

/** Turns of a rider or zone: a whole number, a dice string rolled each time ("1d4", "1d4+2"), or "until-broken" (riders only). */
const DiceTurns = z.union([z.number().int().positive(), z.string().refine(isDice, { message: 'not a number of turns or dice like "1d4"' })]);
const RiderTurns = z.union([DiceTurns, z.literal('until-broken')]);

export const ConditionRiderSchema = z.strictObject({
  id: Id,
  turns: RiderTurns,
  savedTurns: z.number().int().nonnegative().optional(),
  /** Fear: a passed save still lands the condition for its full duration, at this smaller magnitude. */
  savedMagnitude: z.number().optional(),
  /** A number, or dice rolled once when it lands ("1d4"). */
  magnitude: z.union([z.number(), z.string().refine(isDice, { message: 'not a number or dice like "1d4"' })]).optional(),
  magnitudeByLevel: z.array(z.strictObject({ level: z.number().int().positive(), magnitude: z.number() })).optional(),
});

const CleanseSchema = z.strictObject({
  kinds: z.array(z.enum(['buff', 'debuff'])).default(['debuff']),
  ids: z.array(Id).optional(),
});

const TraitSchema = z.discriminatedUnion('kind', [
  z.strictObject({ kind: z.literal('extra-action-if-stationary'), actions: z.number().int().positive() }),
  z.strictObject({ kind: z.literal('extra-turn'), slots: z.number().int().min(1).max(3) }),
  // The original's accessories (D-210). "First" means the first time in each battle.
  z.strictObject({ kind: z.literal('first-attack-bonus'), amount: z.number().int().positive() }),
  z.strictObject({ kind: z.literal('first-heal-bonus'), amount: z.number().int().positive() }),
  z.strictObject({ kind: z.literal('first-save-bonus'), amount: z.number().int().positive() }),
  z.strictObject({ kind: z.literal('initiative-bonus'), amount: z.number().int().positive() }),
  z.strictObject({ kind: z.literal('first-kill-heal'), amount: z.number().int().positive() }),
]);

/** Map and encounter tiles: rows of characters, read through a legend (default: terrain `char`s). */
const RowsSchema = z.array(z.string().min(1)).min(1);
const LegendSchema = z.record(z.string().length(1), Id);

// ---------------------------------------------------------------------------------------------
// Singletons: campaign.json, rules.json, movement.json
// ---------------------------------------------------------------------------------------------

/** A campaign folder that exists but isn't built yet: only campaign.json (and its art pack), never compiled or played. */
export const StubManifestSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  formatVersion: z.literal(1),
  status: z.literal('stub'),
  notes: z.string().default(''),
});

/** The fields a campaign manifest has in every status. */
const manifestCommon = {
  id: Id,
  name: z.string().min(1),
  formatVersion: z.literal(1),
  artPack: Id,
  /** The level cap, for a campaign without chapters. A campaign with `chapters` must not set it: its cap is the current chapter's, and the compiled manifest's `levelCap` is the highest of them. */
  levelCap: z.number().int().min(1).max(20).optional(),
  partySize: z.number().int().min(1).max(8),
  guestSeats: z.number().int().min(0).max(2),
  panelTitle: z.string().default(''),
  /** Audio the engine plays by role (D-114): the title theme and the two jingles, by track id (content/<id>/audio/music/). */
  music: z.strictObject({ title: Id.optional(), victory: Id.optional(), levelUp: Id.optional() }).optional(),
  /**
   * The chapters (D-303), in order. A save holds the number of the chapter the party is in (`session.chapter`, 1-based, save format 6); the save card shows
   * its `label`, and the `chapterCard` story action plays the card "<title> / Level Cap: <levelCap>" and moves the party into that chapter. Absent: no chapters.
   */
  chapters: z.array(z.strictObject({ label: z.string().min(1), title: z.string().min(1), levelCap: z.number().int().min(1).max(20) })).min(1).optional(),
  /** The credits the `ending` story action rolls (D-132): blocks of an optional heading and plain lines, in order. Absent: the ending goes straight to the title. */
  credits: z.array(z.strictObject({ heading: z.string().min(1).optional(), lines: z.array(z.string().min(1)).min(1) })).optional(),
};

const startSchema = z.strictObject({
  map: Id,
  spot: Id,
  party: z.array(z.strictObject({ hero: Id, level: z.number().int().positive() })).min(1),
  bag: z.record(Id, z.number().int().nonnegative()).default({}),
  flags: z.record(FlagName, z.boolean()).default({}),
});
const defeatSpotSchema = z.strictObject({ map: Id, spot: Id });

export const ManifestSchema = z.strictObject({
  status: z.literal('playable').default('playable'),
  ...manifestCommon,
  start: startSchema,
  defeatSpot: defeatSpotSchema,
});

/**
 * A campaign folder that is being built (architecture 3.2): whatever content exists is fully validated
 * and compiled, but the folder is never booted as the default campaign and never counts as playable.
 * It may have no `start` or `defeatSpot` yet (nowhere to start); when it has them they are checked like a playable one's, and
 * they are what turns it playable. Art ids it points at may not be drawn yet.
 * Setting the status to "playable" turns every one of those allowances into an error.
 */
export const BuildingManifestSchema = z.strictObject({
  status: z.literal('building'),
  ...manifestCommon,
  notes: z.string().default(''),
  start: startSchema.optional(),
  defeatSpot: defeatSpotSchema.optional(),
});

/** Every campaign status, in the order a folder moves through them. */
export const CAMPAIGN_STATUSES = ['stub', 'building', 'playable'] as const;
export type CampaignStatus = (typeof CAMPAIGN_STATUSES)[number];

const AiProfileSchema = z.strictObject({
  damage: z.number(),
  ko: z.number(),
  targetValue: z.number(),
  safety: z.number(),
  cover: z.number(),
  friendly: z.number(),
  support: z.number(),
  approach: z.number(),
  rangePref: z.enum(['melee', 'mid', 'max']),
  huntsHealers: z.boolean(),
  lowHpFocus: z.number(),
  stickToAllies: z.number(),
});

const AiTierSchema = z.strictObject({
  topK: z.number().int().positive(),
  spread: z.number().nonnegative(),
  decay: z.number().positive(),
  knowsHp: z.boolean(),
  knowsStats: z.boolean(),
  usesMemory: z.boolean(),
  seesTerrain: z.boolean(),
  weighsSafety: z.boolean(),
});

const num = z.number();
const RampSchema = z.strictObject({ from: num, to: num });
/**
 * Escalating enemy aggression (D-212). Every value ramps linearly from `from` in round 1 to `to` in `commitRound`, and stays there.
 * `safety` scales how much an enemy fears the party's reach and wants cover (down), `approach` its pull toward the party (up),
 * `focus` how hard it goes for the best target (up), and `pace` the share of its Move it will use to advance (up).
 */
const AggressionSchema = z.strictObject({
  commitRound: z.number().int().min(2),
  safety: RampSchema,
  approach: RampSchema,
  focus: RampSchema,
  pace: RampSchema,
});
export const RulesSchema = z.strictObject({
  abilitySlots: z.number().int().min(1).max(8),
  /**
   * The free attack's growth (D-048, D-291, D-301, D-369), like a 5e cantrip: a free attack (cost 0, verb damage) gains one more die of its own size
   * at each of these levels (Ishetar: 5 and 11), and so does the damage it adds while its user holds a condition (Psychic Dagger's Hidden bonus).
   * Applies to heroes and monsters alike, by the unit's level. Absent: no growth.
   */
  freeAttack: z.strictObject({ dieAt: z.array(z.number().int().min(2).max(20)).min(1) }).optional(),
  xp: z.strictObject({
    /** XP from level 1 to level 2 (D-207: 50). */
    firstLevel: z.number().int().positive(),
    /** XP for every level after that (D-207: 100). */
    perLevel: z.number().int().positive(),
    /** XP to reach a level (by number) where it is not firstLevel or perLevel: Ishetar's level 5 costs 250 (D-278). Optional. */
    toLevel: z.record(z.string().regex(/^[2-9]\d*$/, 'a level number'), z.number().int().positive()).optional(),
    /** What one action earns (D-207). Order of the bonuses when the cap bites: the base, then the MP/Ki bonus, then the area bonus. */
    action: z.strictObject({
      /** An action that works: a hit, a heal, a buff or a debuff that lands. */
      works: num,
      /** An action that misses or is resisted. */
      fails: num,
      /** Per MP or Ki point spent, whether or not the action works. */
      perPoint: num,
      /** Per extra target an area ability affects. */
      perExtraTarget: num,
      /** No single action earns more than this before kill bonuses. */
      cap: num,
    }),
    /** When an enemy falls, every hero who helped earns this much (the boss amount for a boss). */
    kill: z.strictObject({ helper: num, boss: num }),
    /**
     * The party moves together (D-249), in steps: a hero `halfAt` levels or more ahead of the party's lowest hero earns half, and
     * one `zeroAt` levels ahead earns nothing. Progress counts the way toward the next level. A hero still at level 1 always earns in full.
     */
    together: z.strictObject({ halfAt: z.number().positive(), zeroAt: z.number().positive() }),
  }),
  drops: z.strictObject({ nextBattleBonus: num, maxChance: z.number().min(0).max(1) }),
  ai: z.strictObject({
    koPoints: num,
    /**
     * The leash (D-250, the original's AIController): an enemy advances only once a hero is within `base` + the round number squares
     * (Manhattan). Until then it keeps its square, still acting from it. An encounter's `leash` replaces `base`. Absent: no leash.
     */
    leash: z.strictObject({ base: z.number().int().min(0) }).optional(),
    aggression: AggressionSchema,
    guess: z.strictObject({ defense: num, resilience: num, maxHp: num, threatDamage: num, threatReach: num }),
    profiles: z.record(Id, AiProfileSchema),
    tiers: z.record(Id, AiTierSchema),
  }),
  landEffectCap: z.number().int().nonnegative(),
  /** Cover (D-241): what each kind of cover gives whoever stands on it. Terrain names its cover; only this table holds the bonus. */
  cover: z.record(Id, z.strictObject({ defense: z.number().int().nonnegative().default(0), resilience: z.number().int().nonnegative().default(0) })).default({}),
});

export const MovementSchema = z.strictObject({
  baseMove: z.number().int().positive(),
  fieldMoveType: Id,
  kinds: z.array(Id).min(1),
  /** cost[moveType][kind]; null = can't enter. */
  cost: z.record(Id, z.record(Id, z.number().int().positive().nullable())),
});

// ---------------------------------------------------------------------------------------------
// Collections (each file holds one entity or an array of them)
// ---------------------------------------------------------------------------------------------

export const TerrainSchema = z.strictObject({
  id: Id,
  kind: Id,
  /** What the ground is made of when it's cover (D-241): a key of the rules' `cover`, which says what it gives. No name, no bonus of its own. */
  cover: Id.optional(),
  tile: Id,
  animate: z.array(Id).min(2).optional(),
  /** Default legend character for map and encounter rows. */
  char: z.string().length(1).optional(),
});

export const ConditionSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  /** A label short enough for a list's Effect column (a hero page's ability table), when the name is too long. */
  shortName: z.string().min(1).max(9).optional(),
  kind: z.enum(['buff', 'debuff']),
  strength: z.enum(['weak', 'strong']),
  icon: Id,
  magnitude: z.number().default(0),
  shifts: z.partialRecord(StatKeySchema, z.number()).default({}),
  skipsTurn: z.boolean().optional(),
  endsOnDamage: z.boolean().optional(),
  endsOnAttack: z.boolean().optional(),
  endsOnHit: z.boolean().optional(),
  /** Cancels the next enemy ability aimed at its holder, then ends (Aegis, D-461). A zone's tick does not use it. */
  blocksAbility: z.boolean().optional(),
  dot: z.boolean().optional(),
  hot: z.boolean().optional(),
  rooted: z.boolean().optional(),
  halvesDamage: z.boolean().optional(),
  endsAtTurnStart: z.boolean().optional(),
  aiValue: z.number(),
  description: z.string().default(''),
});

export const ZoneSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  overlay: Id,
  extraMoveCost: z.number().int().nonnegative().default(0),
  groundOnly: z.boolean().default(false),
  damageOnEnter: Dice.optional(),
  damageAtTurnStart: Dice.optional(),
  save: z.boolean().default(false),
  affects: z.enum(['enemies', 'allies']),
  /** The zone moves with its caster: it covers every tile within `radius` steps of the caster (Spirit Guardians). */
  follows: z.strictObject({ radius: z.number().int().positive() }).optional(),
  aiAvoid: z.number().nonnegative().default(0),
  description: z.string().default(''),
});

export const AbilitySchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  verb: z.enum(['damage', 'heal', 'buff', 'debuff', 'restore']),
  shape: z.enum(['single', 'cross', 'square']),
  range: z.number().int().nonnegative(),
  cost: z.number().int().nonnegative(),
  roll: z.enum(['attack', 'save', 'none']),
  target: z.enum(['self', 'enemy', 'ally', 'ground']),
  damage: Dice.optional(),
  heal: Dice.optional(),
  /** The heal grows with its caster (D-253): `heal`'s dice are rolled once per caster level, plus the caster's `plus` stat. */
  healPerLevel: z.strictObject({ plus: StatKeySchema.optional() }).optional(),
  condition: ConditionRiderSchema.optional(),
  cleanse: CleanseSchema.optional(),
  zone: z.strictObject({ id: Id, turns: DiceTurns }).optional(),
  bonusDamage: z.array(z.strictObject({ userHas: Id, damage: Dice })).optional(),
  /** Flurry of Blows: the ability is `blows` uses of another ability, one target picked before each blow, the user not moving between them. */
  flurry: z.strictObject({ ability: Id, blows: z.number().int().min(2) }).optional(),
  gates: z
    .strictObject({ userLacks: z.array(Id).optional() })
    .default({}),
  friendlyFire: z.enum(['enemies', 'allies']),
  fx: Id,
  description: z.string().default(''),
});

export const ItemSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  rarity: z.enum(['common', 'uncommon', 'rare']),
  heal: Dice.optional(),
  revives: z.boolean().default(false),
  restoreMana: Dice.optional(),
  cleanse: CleanseSchema.optional(),
  description: z.string().default(''),
});

export const GearSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  traits: z.array(TraitSchema).min(1),
  description: z.string().default(''),
});

export const RuneSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  /** A stat it adds to, or `damage`: a flat bonus to every damage roll of the holder (the original's +1 Damage Rune). */
  stat: z.union([StatKeySchema, z.literal('damage')]),
  amount: z.number().int().default(1),
  description: z.string().default(''),
});

export const HeroSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  className: z.string().default(''),
  moveType: Id,
  art: Id,
  poolName: z.string().default('Mana'),
  growth: z.array(StatRowSchema).min(1),
  learnset: z.array(z.strictObject({ level: z.number().int().positive(), ability: Id })).min(1),
  traits: z.array(TraitSchema).default([]),
  guest: z.boolean().default(false),
  description: z.string().default(''),
});

export const MonsterSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  level: z.number().int().positive(),
  profile: Id,
  tier: Id,
  moveType: Id,
  art: Id,
  stats: StatRowSchema,
  abilities: z.array(Id).min(1),
  traits: z.array(TraitSchema).default([]),
  boss: z.boolean().default(false),
  drops: Id.nullable().default(null),
  description: z.string().default(''),
});

export const DropTableSchema = z.strictObject({
  id: Id,
  chance: z.number().min(0).max(1),
  /** One thing each entry drops: an `item` (the party bag) or a piece of `gear` (the party's gear pool, once; it leaves the table when the party has it). */
  entries: z
    .array(
      z.union([
        z.strictObject({ item: Id, weight: z.number().positive() }),
        z.strictObject({ gear: Id, weight: z.number().positive() }),
      ]),
    )
    .min(1),
});

const EncounterEnemySchema = z.strictObject({
  monster: Id,
  x: z.number().int().nonnegative(),
  y: z.number().int().nonnegative(),
  pack: Id.optional(),
  tag: Id.optional(),
  /** This enemy's chance to drop something (0 to 1), when it is not its drop table's own `chance` (Chapter 1: the same wisp drops 15% at the shrine, 20% at the maple). */
  dropChance: z.number().min(0).max(1).optional(),
  /** Not on the map until a story `appear` action brings its `tag` in (the maple's shadows, notes 55a). Needs a `tag`. Presentation only: the rules still count it. */
  offstage: z.boolean().optional(),
  /**
   * A back-line enemy (D-231): it stays where it stands, still acting from there, until `untilRound` or until a hero comes
   * within `heroWithin` squares of it, whichever is first. Then it follows the aggression rule like everyone else.
   */
  holdBack: z.strictObject({ untilRound: z.number().int().min(2), heroWithin: z.number().int().min(0) }).optional(),
  /**
   * It charges (the maple's wisps): no cautious opening rounds, it closes to arm's reach of the party, whatever its usual range.
   * With `holdBack` it waits for its round first, then charges.
   */
  charge: z.boolean().optional(),
});

/** Scenery lying on a battle map (Q-26b): a character's map sprite, laid on its side. It never acts, can't be targeted, and its tile can't be entered. */
const EncounterPropSchema = z.strictObject({
  art: Id,
  id: Id.optional(),
  x: z.number().int().nonnegative(),
  y: z.number().int().nonnegative(),
});

export const EncounterSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  backdrop: Id,
  legend: LegendSchema.default({}),
  rows: RowsSchema,
  heroStarts: z.array(PointSchema).min(1),
  guestStart: PointSchema.optional(),
  /** QA: the tier this encounter is tuned as (power-curve 11.2). Absent = measure-only. */
  difficulty: z.enum(['normal', 'hard', 'boss']).optional(),
  /** Music track id (audio/music/) that starts with this battle. Absent: whatever is playing carries on. */
  music: Id.optional(),
  /** QA: the party (heroes and levels) this encounter is tuned for. Absent = the campaign's start party. */
  party: z.array(z.strictObject({ hero: Id, level: z.number().int().positive() })).min(1).optional(),
  enemies: z.array(EncounterEnemySchema).min(1),
  /** Scenery on the map (Meris lying at the gate, Quetzi at the shrine): drawn, never fought, its tile blocked. */
  props: z.array(EncounterPropSchema).default([]),
  /**
   * The fight is written as an ambush: enemies may be able to reach a hero on their first turn. Every other fight keeps a
   * starting gap (note 23). validate-content wants the decision that allows it (src/campaign/checks.ts, AMBUSH_DECISIONS).
   */
  ambush: z.boolean().default(false),
  /** A practice fight (the training arena, D-240): the battle menu offers Leave, which ends the fight and keeps the XP earned. */
  practice: z.boolean().default(false),
  /** This fight's own leash base in place of `rules.ai.leash.base` (D-250; the training arena's is 0). */
  leash: z.number().int().min(0).optional(),
  /** The `music` track waits for the first `appear` action (or the end of the opening scene) instead of starting with the battle: until then the music already playing carries on (note 55b). */
  musicOnAppear: z.boolean().default(false),
  waves: z
    .array(
      z.strictObject({
        id: Id,
        trigger: z.discriminatedUnion('type', [
          z.strictObject({ type: z.literal('cleared') }),
          z.strictObject({ type: z.literal('round'), round: z.number().int().positive() }),
          z.strictObject({ type: z.literal('event') }),
        ]),
        enemies: z.array(EncounterEnemySchema).min(1),
      }),
    )
    .default([]),
});

// ---- story conditions, triggers and actions (recursive) --------------------------------------

export const ConditionExpr: z.ZodType<Condition> = z.lazy(() =>
  z.union([
    z.strictObject({ flag: FlagName }),
    z.strictObject({ notFlag: FlagName }),
    z.strictObject({ var: FlagName, eq: z.number().optional(), gte: z.number().optional(), lte: z.number().optional() }),
    z.strictObject({ item: Id, atLeast: z.number().int().nonnegative() }),
    z.strictObject({ inParty: Id }),
    z.strictObject({ leader: Id }),
    z.strictObject({ chapterAtLeast: z.number().int().positive() }),
    z.strictObject({ guestHasGear: z.literal(true) }),
    z.strictObject({ all: z.array(ConditionExpr).min(1) }),
    z.strictObject({ any: z.array(ConditionExpr).min(1) }),
    z.strictObject({ not: ConditionExpr }),
  ]),
);

export const TriggerSchema: z.ZodType<Trigger> = z.discriminatedUnion('on', [
  z.strictObject({ on: z.literal('interact'), map: Id, entity: Id }),
  z.strictObject({ on: z.literal('approach'), map: Id, entity: Id }),
  z.strictObject({ on: z.literal('step'), map: Id, tiles: z.array(PointSchema).min(1) }),
  z.strictObject({ on: z.literal('enter'), map: Id, location: Id }),
  z.strictObject({ on: z.literal('enterMap'), map: Id }),
  z.strictObject({ on: z.literal('newGame') }),
  z.strictObject({ on: z.literal('load') }),
  z.strictObject({ on: z.literal('battleStart'), encounter: Id }),
  z.strictObject({ on: z.literal('round'), encounter: Id, round: z.number().int().positive() }),
  z.strictObject({ on: z.literal('unitDown'), encounter: Id, tag: Id.optional(), monster: Id.optional() }),
  z.strictObject({ on: z.literal('victoryScene'), encounter: Id }),
  z.strictObject({ on: z.literal('victory'), encounter: Id }),
  z.strictObject({ on: z.literal('defeat'), encounter: Id }),
]);

export const DialogueLineSchema = z.strictObject({
  speaker: Id.optional(),
  label: z.string().min(1).optional(),
  portrait: Id.optional(),
  /** Who the camera centres on for this line: a hero, a unit, an enemy tag or a prop (what a `stage` actor names). For a line with no speaker; absent, the party. */
  focus: Id.optional(),
  text: z.string().min(1),
});

/** The NPC services (docs/architecture.md §3.8): rest, save, the blacksmith, the relearner, and the menus an NPC's own menu opens (party, inventory, the Combat Guide's halves). */
export const SERVICE_KINDS = ['rest', 'save', 'blacksmith', 'relearner', 'party', 'inventory', 'guide', 'guide-general', 'guide-heroes'] as const;

export const ActionSchema: z.ZodType<StoryAction> = z.lazy(() =>
  z.discriminatedUnion('do', [
    z.strictObject({ do: z.literal('say'), dialogue: Id.optional(), lines: z.array(DialogueLineSchema).min(1).optional() }),
    z.strictObject({
      do: z.literal('ask'),
      line: DialogueLineSchema,
      choices: z.array(z.strictObject({ label: z.string().min(1), then: z.array(ActionSchema), leave: z.boolean().optional() })).min(2),
      loop: z.boolean().optional(),
    }),
    z.strictObject({ do: z.literal('if'), cond: ConditionExpr, then: z.array(ActionSchema), else: z.array(ActionSchema).optional() }),
    z.strictObject({ do: z.literal('setFlag'), flag: FlagName, value: z.boolean().optional() }),
    z.strictObject({ do: z.literal('clearFlag'), flag: FlagName }),
    z.strictObject({ do: z.literal('setVar'), name: FlagName, value: z.number() }),
    z.strictObject({ do: z.literal('addVar'), name: FlagName, amount: z.number() }),
    z.strictObject({ do: z.literal('giveItem'), item: Id, count: z.number().int().positive().optional() }),
    z.strictObject({ do: z.literal('takeItem'), item: Id, count: z.number().int().positive().optional() }),
    z.strictObject({ do: z.literal('giveGear'), gear: Id }),
    z.strictObject({ do: z.literal('giveRune'), rune: Id }),
    z.strictObject({ do: z.literal('heroJoin'), hero: Id, level: z.number().int().positive().optional() }),
    z.strictObject({ do: z.literal('heroLeave'), hero: Id }),
    z.strictObject({ do: z.literal('guestJoin'), hero: Id, level: z.number().int().positive().optional() }),
    z.strictObject({ do: z.literal('guestLeave') }),
    z.strictObject({ do: z.literal('setHeroArt'), hero: Id, art: Id }),
    z.strictObject({ do: z.literal('equipAbility'), hero: Id, ability: Id }),
    z.strictObject({ do: z.literal('moveEntity'), entity: Id, path: z.array(PointSchema).min(1) }),
    z.strictObject({ do: z.literal('faceEntity'), entity: Id, facing: z.union([FacingSchema, z.literal('player')]) }),
    z.strictObject({ do: z.literal('warp'), map: Id, spot: Id.optional(), at: PointSchema.optional(), facing: FacingSchema.optional() }),
    z.strictObject({ do: z.literal('setStage'), map: Id, stage: z.number().int().nonnegative() }),
    z.strictObject({ do: z.literal('rest') }),
    z.strictObject({ do: z.literal('save'), slot: z.number().int().positive().optional() }),
    z.strictObject({ do: z.literal('service'), service: z.enum(SERVICE_KINDS) }),
    z.strictObject({ do: z.literal('startBattle'), encounter: Id }),
    z.strictObject({ do: z.literal('illustration'), id: Id }),
    z.strictObject({ do: z.literal('chapterCard'), chapter: z.number().int().positive() }),
    z.strictObject({ do: z.literal('ending') }),
    z.strictObject({ do: z.literal('wait'), ms: z.number().int().positive().max(10000) }),
    z.strictObject({ do: z.literal('run'), event: Id }),
    z.strictObject({ do: z.literal('objectAnim'), entity: Id, strips: z.array(Id).min(1), ms: z.number().int().positive().max(2000).optional() }),
    z.strictObject({ do: z.literal('spawnWave'), wave: Id }),
    z.strictObject({ do: z.literal('defeatTag'), tag: Id }),
    z.strictObject({ do: z.literal('appear'), tag: Id, ms: z.number().int().positive().max(10000).optional(), frame: z.boolean().optional() }),
    z.strictObject({
      do: z.literal('stage'),
      moves: z
        .array(
          z.strictObject({
            actor: Id,
            pose: z.enum(['upright', 'lying']).optional(),
            to: PointSchema.optional(),
            exit: z.enum(['left', 'right', 'up', 'down']).optional(),
            face: z.enum(['left', 'right', 'up', 'down']).optional(),
            ms: z.number().int().positive().max(10000).optional(),
          }),
        )
        .min(1),
    }),
  ]),
);

export const EventSchema = z.strictObject({
  id: Id,
  /** `trigger` for one, `triggers` for several. */
  trigger: TriggerSchema.optional(),
  triggers: z.array(TriggerSchema).optional(),
  when: ConditionExpr.optional(),
  once: z.boolean().default(false),
  actions: z.array(ActionSchema).min(1),
});

const EntitySchema = z.strictObject({
  id: Id,
  kind: z.enum(['npc', 'object', 'marker', 'spot']),
  npc: Id.optional(),
  art: Id.optional(),
  at: PointSchema,
  facing: FacingSchema.default('down'),
  solid: z.boolean().default(true),
  /** Extra squares a solid entity blocks while it is shown, as offsets from `at`: art wider or taller than one square (a wagon), and the squares its overhang would hide a hero on. */
  footprint: z.array(z.strictObject({ dx: z.number().int(), dy: z.number().int() })).default([]),
  when: ConditionExpr.optional(),
  idle: z.enum(['step', 'sway', 'none']).optional(),
  /** 'lying' draws the sprite on its side: asleep, knocked out or resting (note 54). */
  pose: z.enum(['upright', 'lying']).default('upright'),
  /** An NPC turns to face the hero when talked to, unless this is false (a statue, a sleeper). Note 45. */
  faceOnTalk: z.boolean().default(true),
});

/**
 * A world-map location (notes 16, 17, 28): a block of squares the party walks onto, never a square beside it. Every square of it
 * can be stood on, whatever terrain or solid art is under it, and stepping onto it from outside runs the `enter` event for it once.
 * Art on its squares draws under the hero.
 */
const LocationSchema = z.strictObject({
  id: Id,
  at: PointSchema,
  w: z.number().int().positive().default(1),
  h: z.number().int().positive().default(1),
});

export const MapSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  kind: z.enum(['hub', 'overland']),
  /** Music track id (audio/music/) that starts when the party is on this map. Absent: whatever is playing carries on. */
  music: Id.optional(),
  legend: LegendSchema.default({}),
  rows: RowsSchema,
  patches: z.array(z.strictObject({ when: ConditionExpr, at: PointSchema, rows: RowsSchema })).default([]),
  entities: z.array(EntitySchema).default([]),
  locations: z.array(LocationSchema).default([]),
  spots: z.record(Id, z.strictObject({ x: z.number().int(), y: z.number().int(), facing: FacingSchema.default('down') })).default({}),
});

export const NpcSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  art: Id,
  portrait: Id.optional(),
  services: z.array(z.enum(SERVICE_KINDS)).default([]),
  description: z.string().default(''),
});

export const DialogueSchema = z.strictObject({ id: Id, lines: z.array(DialogueLineSchema).min(1) });

export const IllustrationSchema = z.strictObject({
  id: Id,
  art: Id,
  motion: z.enum(['none', 'pan-left', 'pan-right', 'pan-up', 'flicker', 'drift']).default('none'),
  narration: z.array(DialogueLineSchema).min(1),
});

// ---------------------------------------------------------------------------------------------
// Art catalog (content/<pack>/art/catalog.json)
// ---------------------------------------------------------------------------------------------

export const ArtCatalogSchema = z.strictObject({
  tilesetKey: z.string().min(1),
  characters: z.record(
    Id,
    z.strictObject({
      map: z.string().optional(),
      battle: z.string().optional(),
      face: z.string().optional(),
      portrait: z.string().optional(),
      /**
       * Stand-in art (D-092). `true`: every sprite this character has is a stand-in. A list names just the parts that are
       * (`["battle", "face", "portrait"]`: the map sprite is final). Absent: all final. validate-content counts by part.
       */
      placeholder: z.union([z.boolean(), z.array(z.enum(['map', 'battle', 'face', 'portrait'])).min(1)]).optional(),
      /** Body centre and head top inside the 96x96 battle frame (cutaway FX anchors). */
      body: z.strictObject({ x: z.number().int(), y: z.number().int(), top: z.number().int() }).default({ x: 48, y: 70, top: 42 }),
    }),
  ),
  objects: z.record(Id, z.strictObject({ key: z.string().min(1), width: z.number().int().positive(), height: z.number().int().positive() })),
  tiles: z.record(Id, z.number().int().nonnegative()),
  /** Cutaway backdrop (256x112) and the ground strip under the fighters. */
  backdrops: z.record(Id, z.strictObject({ key: z.string().min(1), ground: z.string().min(1) })),
  fx: z.record(Id, z.strictObject({ key: z.string().min(1), size: z.number().int().positive() })),
  icons: z.record(Id, z.string().min(1)),
  overlays: z.record(Id, z.string().min(1)),
  illustrations: z.record(Id, z.string().min(1)).default({}),
  /** Motion layers for an illustration with `motion: drift` (by illustration art id): falling leaves (a 256x224 layer that wraps) and a two-frame water shimmer. Both optional. */
  illustrationLayers: z.record(Id, z.strictObject({ leaves: z.string().min(1).optional(), shimmer: z.string().min(1).optional() })).default({}),
});
export type ArtCatalog = z.infer<typeof ArtCatalogSchema>;

/** Which schema each collection (top-level file or folder name) uses. */
export const COLLECTIONS = {
  terrain: TerrainSchema,
  conditions: ConditionSchema,
  zones: ZoneSchema,
  abilities: AbilitySchema,
  items: ItemSchema,
  gear: GearSchema,
  runes: RuneSchema,
  heroes: HeroSchema,
  monsters: MonsterSchema,
  drops: DropTableSchema,
  encounters: EncounterSchema,
  maps: MapSchema,
  npcs: NpcSchema,
  dialogue: DialogueSchema,
  illustrations: IllustrationSchema,
  events: EventSchema,
} as const;
export type CollectionName = keyof typeof COLLECTIONS;

/**
 * `text.json` (optional): every player-facing string of the front door, keyed by its id in the story script
 * (the ids are in content/ishetar/text.json; the old script is archived in ../Archive/planning-history-2026-11-29/story/ishetar-pre-battle-script.md): "tibbets.intro.1", "town.rowena.1", "title.prompt". A value is a string, or a
 * list of strings for a menu's labels. Dialogue and narration lines may point at an entry with `@<id>` instead of holding the words,
 * so a line is written once and the story script's round trip edits it here (src/engine/text.ts, scripts/story-script.mjs).
 */
export const TextSchema = z.record(z.string().min(1), z.union([z.string(), z.array(z.string())]));
export type TextFile = z.infer<typeof TextSchema>;

/**
 * `guide.json` (optional): the Combat Guide's general pages (docs/architecture.md, "The Combat Guide"). A page is a list of screens
 * (short lists of lines) whose text holds `{data.path}` tokens resolved against the campaign's own data at render time, so no number
 * is typed by hand. `watch` lists the data paths the page draws on; `stamp` is the fingerprint of that data when the page was last
 * reviewed (`npm run guide:stamp`), and `npm run verify` fails when the data moves under a stamped page.
 */
export const GuidePageSchema = z.strictObject({
  id: Id,
  title: z.string().min(1),
  /** Lines are bullets (`- `), headings (`## `), table rows (`| a | b |`, a `|---|` row marks the header), data tables (`@conditions`) or prose. */
  screens: z.array(z.array(z.string()).min(1)).min(1),
  watch: z.array(z.string().min(1)).default([]),
  /** Data paths the page is written ahead of: a line citing one that the data doesn't have yet is left out (engine/guide.ts). */
  pending: z.array(z.string().min(1)).default([]),
  stamp: z.string().default(''),
});
export const GuideSchema = z.strictObject({
  general: z.array(GuidePageSchema).min(1),
  /** The plain-words line for each hero trait kind; `{hero}` is the hero's name and `{n}` the trait's number. */
  traits: z.record(z.string(), z.string()).default({}),
  /** Each hero's role in one short line, for the top of their status page (hero id -> line). */
  roles: z.record(z.string(), z.string().min(1)).default({}),
  /** Fingerprint of the hero pages' data, stamped like a general page. */
  heroStamp: z.string().default(''),
});
export type GuideFile = z.infer<typeof GuideSchema>;
export type GuidePage = z.infer<typeof GuidePageSchema>;

/**
 * `dev-checkpoints.json` (optional): the dev scene select's list (playtest note 39; the original's Dev Mode), shown only in a dev build opened with
 * `?debug=1`. Each entry is a state to start in: its story flags, the map and spot (or the battle), and the party's level. Content keeps it current.
 */
export const DevCheckpointSchema = z.strictObject({
  id: Id,
  name: z.string().min(1),
  note: z.string().default(''),
  /** Flags set (true) before the scene starts. */
  flags: z.array(FlagName).default([]),
  /** Every hero of the starting party at this level. */
  level: z.number().int().positive(),
  /** Field checkpoints: where the party stands. */
  map: Id.optional(),
  spot: Id.optional(),
  /** Battle checkpoints: the fight to start. `level` is the encounter file's party level (validate-content checks it); `map` and `spot` are where the party stands when it ends. */
  encounter: Id.optional(),
  /** A guest PC in the sixth seat from the start (Chapter 2's Sprigg, who is in every fight from fight 1 on): his hero id. Sets his `guest_<id>_joined` flag, as joining does. */
  guest: Id.optional(),
  /** With `guest`: he has already gone home (Chapter 2's after-Sprigg state). Sets his joined and left flags and leaves the seat empty. */
  guestLeft: z.boolean().optional(),
  /** Run the new-game events (the opening) on starting here. */
  newGame: z.boolean().default(false),
  /** The chapter the party is in (1-based), for a checkpoint past Chapter 1. Absent: Chapter 1. */
  chapter: z.number().int().positive().optional(),
});
export const DevCheckpointsSchema = z.array(DevCheckpointSchema).min(1);
export type DevCheckpoint = z.infer<typeof DevCheckpointSchema>;

/**
 * `approved-portraits.json` (optional): the art ids whose dialogue portraits are approved (D-193, D-198, note 25). A campaign with this file
 * shows a portrait only for these; anyone else speaks with no portrait. A campaign without it shows every portrait it has.
 */
export const ApprovedPortraitsSchema = z.array(Id).min(1);

/** A `#rrggbb` colour. */
const Hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, 'a #rrggbb colour');

/**
 * `consoles.json` (optional): the phone console's colour themes (D-271, D-272), in the order Settings cycles them; the first is the
 * default. The console is the page's controls module (index.html), so a theme recolours only it. Each theme keeps its keys and A/B
 * at 3:1 against the console, its labels at 4.5:1 and its A/B letters at 3:1 (campaign/consoles.ts, checked when the campaign compiles).
 */
export const ConsoleThemeSchema = z.strictObject({
  id: Id,
  /** Shown in Settings, in capitals. */
  name: z.string().min(1),
  /** The console's top and bottom (a gradient). */
  console: Hex,
  consoleLow: Hex,
  /** The D-pad, the START and PAD pills and the stick's ring; lighter while pressed. */
  keys: Hex,
  keysPressed: Hex,
  /** The D-pad's centre dimple. */
  hub: Hex,
  ab: Hex,
  abPressed: Hex,
  abLetters: Hex,
  /** START and PAD under the pills. */
  labels: Hex,
});
export const ConsolesSchema = z.strictObject({ themes: z.array(ConsoleThemeSchema).min(1) });
export type ConsoleTheme = z.infer<typeof ConsoleThemeSchema>;

/** Singleton files at the campaign root. */
export const SINGLETONS = {
  campaign: ManifestSchema,
  rules: RulesSchema,
  movement: MovementSchema,
} as const;
export type SingletonName = keyof typeof SINGLETONS;
