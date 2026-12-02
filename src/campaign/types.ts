/**
 * COMPILED CAMPAIGN CONTENT: the shapes the rules engine and the scenes read.
 *
 * A campaign folder (content/<id>/) is JSON on disk. src/campaign/schema.ts validates those files
 * (zod), and src/campaign/compile.ts turns them into one `Campaign` object of these types: dice
 * strings parsed, map rows expanded to terrain grids, defaults filled in, every reference checked.
 * Nothing in here is campaign-specific; ids are plain strings that the content defines.
 *
 * Layering: this module and the rest of src/campaign import nothing else from src/. The rules
 * engine (src/rules) reads content only through src/campaign/index.ts. See docs/architecture.md.
 */

// ---------------------------------------------------------------------------------------------
// Basics
// ---------------------------------------------------------------------------------------------

import type { AudioBank } from '../audio/schema';

export interface Point {
  x: number;
  y: number;
}

/** Structured dice: fixed + count d sides. {fixed:4,count:1,sides:4} is "4+1d4". */
export interface DiceSpec {
  fixed: number;
  count: number;
  sides: number;
}

export type Side = 'hero' | 'enemy';
export type Facing = 'up' | 'down' | 'left' | 'right';

/** The five stats a condition, a rune or a tonic can shift. HP and Mana are pools, not stats. */
export type StatKey = 'attack' | 'defense' | 'magic' | 'resilience' | 'speed';
export const STAT_KEYS: readonly StatKey[] = ['attack', 'defense', 'magic', 'resilience', 'speed'];

/** Movement type id from movement.json (D-045: 'foot', 'armored', 'skirmisher', 'flying', ...). */
export type MoveType = string;
/** Terrain kind id from movement.json ('open', 'rough', 'water', 'blocked', ...). */
export type TerrainKind = string;
/** AI profile id from rules.json (D-054: 'brute', 'hunter', 'caster', ...). */
export type AiProfileId = string;
/** AI intelligence tier id from rules.json ('instinct', 'cunning', 'tactical'). */
export type AiTier = string;

// ---------------------------------------------------------------------------------------------
// Rules tuning (rules.json) and movement (movement.json)
// ---------------------------------------------------------------------------------------------

export interface AiProfileDef {
  damage: number;
  ko: number;
  targetValue: number;
  safety: number;
  cover: number;
  friendly: number;
  support: number;
  approach: number;
  rangePref: 'melee' | 'mid' | 'max';
  huntsHealers: boolean;
  lowHpFocus: number;
  stickToAllies: number;
}

export interface AiTierDef {
  topK: number;
  spread: number;
  decay: number;
  knowsHp: boolean;
  knowsStats: boolean;
  usesMemory: boolean;
  seesTerrain: boolean;
  weighsSafety: boolean;
}

/** A value that ramps linearly from `from` in round 1 to `to` in the commit round (D-212). */
export interface Ramp {
  from: number;
  to: number;
}

export interface RulesTuning {
  /** Equipped ability slots per hero (D-047). Slot 1 is the free attack (D-048). */
  abilitySlots: number;
  /** XP and levelling (D-207, systems-spec §1). */
  xp: {
    /** XP from level 1 to level 2. */
    firstLevel: number;
    /** XP for every level after that. */
    perLevel: number;
    action: {
      /** An action that works (a hit, a heal, a buff or debuff that lands). */
      works: number;
      /** An action that misses or is resisted. */
      fails: number;
      /** Per MP or Ki point spent. */
      perPoint: number;
      /** Per extra target an area ability affects. */
      perExtraTarget: number;
      /** No single action earns more than this before kill bonuses. */
      cap: number;
    };
    /** Per hero who helped when an enemy falls. */
    kill: { helper: number; boss: number };
    /** The party moves together (D-249): half XP from `halfAt` levels ahead of the party's lowest hero, none at `zeroAt`. Never at level 1. */
    together: { halfAt: number; zeroAt: number };
  };
  drops: {
    nextBattleBonus: number;
    maxChance: number;
  };
  ai: {
    koPoints: number;
    /** The leash (D-250): an enemy advances only once a hero is within `base` + the round. Absent: no leash. */
    leash?: { base: number };
    /** Escalating aggression (D-212): what each ramp does is on `AggressionSchema`. */
    aggression: { commitRound: number; safety: Ramp; approach: Ramp; focus: Ramp; pace: Ramp };
    /** What a non-Tactical AI assumes about stats it can't see (prototype ai.ts constants). */
    guess: { defense: number; resilience: number; maxHp: number; threatDamage: number; threatReach: number };
    profiles: Record<AiProfileId, AiProfileDef>;
    tiers: Record<AiTier, AiTierDef>;
  };
  conditions: {
    /** Total shift to any one stat from conditions is capped at +/- this (power-curve.md §7.2). */
    statShiftCap: number;
    /** A weak condition on a boss lasts at most this many turns (§7.3). */
    bossWeakTurnCap: number;
    /** After a boss weakens a strong condition, that condition can't land again for this many turns. */
    bossResolveTurns: number;
  };
  /** Land effect from terrain and zones never exceeds this (D-046: +2 at most). */
  landEffectCap: number;
  /** Cover (D-241): what each kind of cover gives. Terrain names its cover (stone, plants); the bonus lives only here. */
  cover: Record<string, { defense: number; resilience: number }>;
}

export interface MovementTable {
  /** Everyone's base Move (D-045). */
  baseMove: number;
  kinds: TerrainKind[];
  /** cost[moveType][kind]: tiles of Move to enter. Infinity = can't enter. */
  cost: Record<MoveType, Record<TerrainKind, number>>;
  /** Movement type the party walks with on hubs and overland maps. */
  fieldMoveType: MoveType;
}

// ---------------------------------------------------------------------------------------------
// Terrain (terrain.json)
// ---------------------------------------------------------------------------------------------

export interface TerrainDef {
  id: string;
  kind: TerrainKind;
  /** What the ground is made of when it's cover (D-241), a key of the rules' `cover`. */
  cover?: string;
  /** Land effect (D-046), from the rules' `cover` for this ground's cover (0 for none): added to the occupant's Defense. */
  defense: number;
  /** Land effect, from the rules' `cover`: added to the occupant's Resilience. */
  resilience: number;
  /** Art tile id (art catalog `tiles`). */
  tile: string;
  /** Optional animation frames (art tile ids) cycled on field and battle maps, e.g. water. */
  animate?: string[];
}

// ---------------------------------------------------------------------------------------------
// Conditions (conditions.json) and zones (zones.json)
// ---------------------------------------------------------------------------------------------

export interface ConditionDef {
  id: string;
  name: string;
  kind: 'buff' | 'debuff';
  /** D-043 / power-curve §7.2: a passed save halves a weak condition (min 1) and cancels a strong one. */
  strength: 'weak' | 'strong';
  /** Art icon id (art catalog `icons`), shown with a turn counter. */
  icon: string;
  /**
   * Default magnitude: the size of each stat shift, or the damage per turn of a damage-over-time
   * condition. A rider or an item can set its own (ConditionRider.magnitude / magnitudeByLevel).
   */
  magnitude: number;
  /** Stat shifts as signs (or multipliers): the effective shift is shifts[stat] * magnitude. */
  shifts: Partial<Record<StatKey, number>>;
  /** Move multiplier (Slowed 0.5, rounded down). */
  moveMultiplier?: number;
  /** Can't move at all (Rooted). */
  noMove?: boolean;
  /** Skips its turn (Held, Asleep). */
  skipsTurn?: boolean;
  /** Ends the moment the holder takes damage (Asleep). */
  endsOnDamage?: boolean;
  /** Ends when the holder uses a damaging ability (Hidden). */
  endsOnAttack?: boolean;
  /** Ends the moment an ATTACK (an attack roll that hits) lands on the holder: Exposed is spent by the next attack against it. Spells do not use it up. */
  endsOnHit?: boolean;
  /** Damage over time: `magnitude` damage at the start of the holder's turn (Burning, Poisoned). */
  dot?: boolean;
  /** Extra damage dice added to the holder's damaging abilities (Hidden's sneak attack, §Azrael). */
  bonusDamage?: DiceSpec;
  /** Condition ids the holder is immune to while this lasts (Aura of Purity). */
  grantsImmunity: string[];
  /** Movement type the holder uses while this lasts (Wings of Dawn: 'flying'). */
  moveTypeOverride?: MoveType;
  /**
   * A temporary HP buffer (Wild Shape): applying the condition gives the holder this many points that absorb damage before HP.
   * The buffer lasts as long as the condition and ends with the battle (it is never carried out). Re-applying refills it; it does not stack.
   */
  tempHp?: number;
  /** The holder's movement passes through enemy-held tiles (Blink Step). It still cannot end its move on one. */
  passesEnemies?: boolean;
  /** Boss rule (D-043, §7.3): on a boss this lands as another condition instead. null = no change. */
  bossWeakensTo: { id: string; turns: number } | null;
  /** How much the AI values landing this (HP-ish points). */
  aiValue: number;
  description: string;
}

/**
 * The turn count a condition holds while it lasts "until broken" (Hidden, Exposed): it never counts down, and only ends
 * by what its definition says (`endsOnAttack`, `endsOnDamage`, `endsOnHit`) or a cleanse. UIs show no counter for it.
 */
export const UNTIL_BROKEN = 99;
export const isUntilBroken = (turns: number): boolean => turns >= UNTIL_BROKEN;

export interface ConditionRider {
  id: string;
  /**
   * Turns it lasts. With `turnsDice` this is only the dice's average, rounded: a stand-in for the AI and for text. With
   * `untilBroken` it is UNTIL_BROKEN.
   */
  turns: number;
  /** Duration rolled each time the condition lands (Hold 1d4, Barkskin 1d4+2). */
  turnsDice?: DiceSpec;
  /** It never counts down: it lasts until something breaks it (Hide, Expose Weakness). */
  untilBroken?: boolean;
  /**
   * Turns if the save is passed (always fixed, as the original's Hold 1 and Poison 2). 0 cancels it.
   * Default: weak halves the duration (min 1), strong cancels.
   */
  savedTurns?: number;
  /** Overrides the condition's magnitude. */
  magnitude?: number;
  /** A magnitude rolled once each time the condition lands and then kept for its whole duration (Poison's 1d4 a turn). `magnitude` is then the dice's average. */
  magnitudeDice?: DiceSpec;
  /** Magnitude by the source's level: the last entry with level <= source level wins. */
  magnitudeByLevel?: { level: number; magnitude: number }[];
}

/** A terrain zone that an ability places on its shape's tiles (verb 'terrain', D-047, power-curve §9). */
export interface ZoneDef {
  id: string;
  name: string;
  /** Art id of the tile overlay drawn on each zone tile (art catalog `overlays`). */
  overlay: string;
  /** Land effect inside the zone. Combined with the tile's own as the higher of the two. */
  landDefense: number;
  landResilience: number;
  /** Extra Move cost to enter a zone tile. */
  extraMoveCost: number;
  /** Flying units ignore the zone's movement cost, entry damage and entry condition. */
  groundOnly: boolean;
  /** Damage once per move that enters the zone (not per tile). */
  damageOnEnter?: DiceSpec;
  /** Damage to a unit that starts its turn inside. */
  damageAtTurnStart?: DiceSpec;
  /** Condition applied to a unit that enters, or starts its turn inside. */
  condition?: ConditionRider;
  /** Zone damage and conditions allow a save against the caster's Magic (half damage, weakened condition). */
  save: boolean;
  /** Who the zone's harmful effects hit, relative to the caster's side. Land effects help everyone inside. */
  affects: 'enemies' | 'allies' | 'all';
  /** How hard the AI avoids ending a move inside (HP-ish points per turn). */
  aiAvoid: number;
  description: string;
}

// ---------------------------------------------------------------------------------------------
// Abilities (abilities.json)
// ---------------------------------------------------------------------------------------------

export type AbilityVerb = 'damage' | 'heal' | 'buff' | 'debuff' | 'restore' | 'terrain';
export type ShapeKind = 'single' | 'cross' | 'diamond' | 'square' | 'line' | 'cone' | 'self';
/**
 * How an ability resolves against a target. `attack-then-save` is two stages: an attack roll, then, only on a hit, the target's
 * save; the damage lands on the hit and the rider only if the save fails (Stunning Strike).
 */
export type RollType = 'attack' | 'save' | 'attack-then-save' | 'none';
export type FriendlyFire = 'enemies' | 'allies' | 'all';
/**
 * What the player or AI aims at:
 *  self      no aim; centred on / applied to the caster
 *  enemy     a living enemy unit's tile
 *  ally      an ally's tile (the caster counts; knocked-out allies count for heals)
 *  unit      any unit's tile
 *  ground    any tile in range (area spells placed within range)
 *  direction any tile; its direction from the caster picks line/cone orientation
 */
export type TargetKind = 'self' | 'enemy' | 'ally' | 'unit' | 'ground' | 'direction';
/** Art fx id (art catalog `fx`), or 'none'. */
export type FxHint = string;

/** Removes conditions (the Restore verb's cleanse; Antidote, Celestial Tears). */
export interface CleanseSpec {
  /** How many to remove; 'all' removes every match. Highest aiValue first. */
  count: number | 'all';
  /** Which kinds qualify. Default ['debuff']. */
  kinds: ('buff' | 'debuff')[];
  /** If set, only these condition ids qualify. */
  ids?: string[];
}

/** Preconditions on using an ability (power-curve §15.6, heroes.md Azrael). */
export interface AbilityGates {
  /** The user must not have moved this turn (Psychic Volley, Deathblow, Phantom Blades). */
  notMoved?: boolean;
  /** The user must hold all of these conditions (Deathblow: 'hidden'). */
  userHas?: string[];
  /** The user must hold none of these. */
  userLacks?: string[];
}

/** What using an ability does to its user afterwards (Deathblow leaves Azrael Exposed 1 turn). */
export interface AfterUse {
  /** Conditions the user gains. */
  userGains: ConditionRider[];
  /** Condition ids the user loses (consumed). */
  userLoses: string[];
}

export interface AbilityDef {
  id: string;
  name: string;
  verb: AbilityVerb;
  shape: ShapeKind;
  /** Placement range for placed shapes; length for line; ignored for cone and self. */
  range: number;
  /** Pool cost (Mana or Ki). 0 = free. */
  cost: number;
  roll: RollType;
  target: TargetKind;
  damage?: DiceSpec;
  /** Cantrip-style scaling (D-048): the last entry whose level <= unit level wins. */
  damageByLevel?: { level: number; damage: DiceSpec }[];
  heal?: DiceSpec;
  /** The heal grows with its caster (D-253): `heal`'s dice once per caster level, plus the caster's `plus` stat (`abilityHeal`). */
  healPerLevel?: { plus?: StatKey };
  /** Pool restore (Mana or Ki). */
  restore?: DiceSpec;
  /** Condition rider: on a hit, or on a failed save (weakened on a pass), or always for roll 'none'. */
  condition?: ConditionRider;
  /** Condition removal (Restore verb). */
  cleanse?: CleanseSpec;
  /**
   * Terrain zone placed on the shape's tiles. The Terrain verb places nothing else; a damage ability may place one too
   * (Entangle). `turnsDice` is a duration rolled when it is placed; `turns` is then its average.
   */
  zone?: { id: string; turns: number; turnsDice?: DiceSpec };
  /** Extra damage dice added while the user holds a condition (Psychic Dagger adds 1d10 while Hidden). Rolled after the ability's own dice. */
  bonusDamage?: { userHas: string; damage: DiceSpec }[];
  gates: AbilityGates;
  afterUse: AfterUse;
  friendlyFire: FriendlyFire;
  fx: FxHint;
  /** Reveals every concealed enemy whose tile the shape covers (Lyra's Revealing Light). */
  reveals?: boolean;
  description: string;
}

// ---------------------------------------------------------------------------------------------
// Traits (hero, monster and gear building blocks)
// ---------------------------------------------------------------------------------------------

/**
 * Rule-bending traits. Each kind is an engine building block; content combines them.
 * A new kind needs engine code (docs/architecture.md "Extension rules").
 */
export type TraitDef =
  /** Azrael's Steady Hands (D-045, D-070): extra actions on a turn the unit doesn't move. */
  | { kind: 'extra-action-if-stationary'; actions: number }
  /**
   * Extra turns each round (power-curve 15.2, D-083: boss pacing). The unit gets `slots` more initiative slots, each rolled
   * separately (d20 + Speed), so its turns can fall anywhere in the round, Shining Force style. Conditions, damage over
   * time and zones count once per round, on its first turn.
   */
  | { kind: 'extra-turn'; slots: number }
  /** Immune to these conditions (Amulet of Purity, D-053). */
  | { kind: 'immune'; conditions: string[] }
  /** Heals this much HP at the start of each of the unit's rounds (not its extra turns), until it is doused (an item with `douse`). */
  | { kind: 'regenerate'; amount: number }
  /** Entering terrain of this kind costs this much (Pathfinder's Boots: rough costs 1). */
  | { kind: 'move-cost'; terrainKind: TerrainKind; cost: number }
  /** Attacks crit on a natural `min` or higher (D-043: some classes crit on 19-20). */
  | { kind: 'crit-range'; min: number }
  /** Ambusher's Ring: +`amount` Attack on the unit's first attack each battle. */
  | { kind: 'first-attack-bonus'; amount: number }
  /** Healer's Pendant: +`amount` to the unit's first healing roll each battle. */
  | { kind: 'first-heal-bonus'; amount: number }
  /** Wardstone: +`amount` Resilience on the unit's first save each battle. */
  | { kind: 'first-save-bonus'; amount: number }
  /** Swift Anklet: +`amount` to the unit's initiative rolls. */
  | { kind: 'initiative-bonus'; amount: number }
  /** Bloodstone: heals `amount` HP on the unit's first killing blow each battle. */
  | { kind: 'first-kill-heal'; amount: number };

// ---------------------------------------------------------------------------------------------
// Items, gear, runes (items.json, gear.json, runes.json)
// ---------------------------------------------------------------------------------------------

export interface ItemDef {
  id: string;
  name: string;
  /** consumable: healing, restores, cures. tonic: a short battle buff (D-053). key: story items, never used. */
  kind: 'consumable' | 'tonic' | 'key';
  rarity: 'common' | 'uncommon' | 'rare';
  heal?: DiceSpec;
  /** Healing an item does can revive a knocked-out ally. */
  revives: boolean;
  restoreMana?: DiceSpec;
  cleanse?: CleanseSpec;
  /** Condition the item applies to its target (tonics). */
  condition?: ConditionRider;
  /** Can be used outside battle (pause menu). */
  field: boolean;
  /** Used on an adjacent enemy: ends its `regenerate` trait for the battle (holy water). */
  douse: boolean;
  description: string;
}

/** Unique rule-bending gear, one slot per hero (D-053). Never adds a number. */
export interface GearDef {
  id: string;
  name: string;
  traits: TraitDef[];
  description: string;
}

/** A +1 to one stat, or to damage, one slot per hero, placed by hand (D-053). */
export interface RuneDef {
  id: string;
  name: string;
  /** A stat, or `damage`: a flat bonus to every damage roll (the original's +1 Damage Rune). */
  stat: StatKey | 'damage';
  amount: number;
  description: string;
}

// ---------------------------------------------------------------------------------------------
// Heroes (heroes/*.json) and monsters (monsters.json)
// ---------------------------------------------------------------------------------------------

export interface StatRow {
  maxHp: number;
  maxMana: number;
  attack: number;
  defense: number;
  magic: number;
  resilience: number;
  speed: number;
}

export interface HeroDef {
  id: string;
  name: string;
  className: string;
  moveType: MoveType;
  /** Art id (art catalog `characters`): map sprite, battle sprite, mini and large portrait. */
  art: string;
  /** What the pool is called in the UI ('Mana', 'Ki'). Empty string = no pool. */
  poolName: string;
  /** growth[level - 1] = exact stats at that level (D-052). Length is the hero's level cap. */
  growth: StatRow[];
  /** Abilities unlocked at a level (D-047). Until the player chooses, the first learned fill the slots. */
  learnset: { level: number; abilityId: string }[];
  traits: TraitDef[];
  /** Guest-seat characters (storyboard §4.6) join and leave by story event. */
  guest: boolean;
  description: string;
}

export interface MonsterDef {
  id: string;
  name: string;
  level: number;
  profile: AiProfileId;
  tier: AiTier;
  moveType: MoveType;
  /** Art id (art catalog `characters`). */
  art: string;
  stats: StatRow;
  abilities: string[];
  immune: string[];
  traits: TraitDef[];
  /** Boss rules apply (D-043 boss weakening, §7.3). */
  boss: boolean;
  /** Drop table id (drops.json), or null for none. */
  drops: string | null;
  /** Leaves the field at 0 HP instead of lying knocked out (storyboard §6.3: the T-rex, the peryton). Counts as down. */
  fleesAtZero: boolean;
  description: string;
}

// ---------------------------------------------------------------------------------------------
// Drops (drops.json)
// ---------------------------------------------------------------------------------------------

export interface DropTable {
  id: string;
  /** Base chance an enemy drops something, unless its encounter entry names its own (`EncounterEnemy.dropChance`). */
  chance: number;
  /** What can drop: an item (`itemId`) or a piece of gear (`gearId`). Gear leaves the table once the party has it. */
  entries: ({ itemId: string; gearId?: undefined; weight: number } | { gearId: string; itemId?: undefined; weight: number })[];
}

// ---------------------------------------------------------------------------------------------
// Encounters (encounters/*.json): battle maps and waves
// ---------------------------------------------------------------------------------------------

export interface EncounterEnemy {
  monster: string;
  x: number;
  y: number;
  /** A group label for story use (it no longer wakes anything, D-196). Default: one pack per wave. */
  pack?: string;
  /** Story-event handle, e.g. for "when the master goes down" (unitDown triggers, defeatTag action). */
  tag?: string;
  /** This enemy's chance to drop something, in place of its drop table's `chance` (D-211). */
  dropChance?: number;
  /** Accepted but ignored (D-196): every enemy follows the aggression rule. validate-content warns when it is set. */
  awake?: boolean;
  /**
   * Starts concealed (B9's invisible stalker): untargetable until revealed. The list says how it can be revealed:
   * `ability` (an ability with `reveals` covers its tile), `damage` (an area effect hurts it), `adjacent` (it is seen
   * only while a foe stands next to it). A story `reveal` action reveals it for good whatever the list says.
   */
  hidden?: RevealWay[];
  /** Not drawn until a story `appear` action brings in its `tag` (needs a tag). The rules still count it; no turn is taken before the opening scene ends. */
  offstage?: boolean;
  /** A back-line enemy (D-231): it holds its square until `untilRound` or until a hero is within `heroWithin` squares. */
  holdBack?: HoldBack;
  /** It charges: no cautious opening rounds, and it closes to arm's reach of the party (with `holdBack`, once its round comes). */
  charge?: boolean;
}

/** A back-line enemy's hold (D-231). */
export interface HoldBack {
  untilRound: number;
  heroWithin: number;
}

/** The ways a concealed unit can be revealed (rules/hidden.ts). */
export type RevealWay = 'ability' | 'damage' | 'adjacent';

export type WaveTrigger =
  /** When every enemy on the field is down (and the battle would otherwise be won). */
  | { type: 'cleared' }
  /** At the start of this round (or earlier, if the field is cleared first). */
  | { type: 'round'; round: number }
  /** Only when a story event fires `spawnWave`. */
  | { type: 'event' };

export interface WaveDef {
  id: string;
  trigger: WaveTrigger;
  enemies: EncounterEnemy[];
}

/** Scenery on a battle map: a character's map sprite lying on its side. Its tile can't be entered. */
export interface EncounterProp {
  /** Character art id (art catalog `characters`) whose map sprite is drawn. */
  art: string;
  /** What a `stage` action calls it. Default: its art id. */
  id?: string;
  x: number;
  y: number;
}

export interface EncounterDef {
  id: string;
  name: string;
  width: number;
  height: number;
  /** Cutaway backdrop art id (art catalog `backdrops`). */
  backdrop: string;
  /** tiles[y][x] = terrain id. */
  tiles: string[][];
  heroStarts: Point[];
  /** Where a guest starts. Defaults to the next free hero start. */
  guestStart?: Point;
  /** The tier this encounter is tuned as (power-curve 11.2); the QA balance runner judges it against that tier's bands. */
  difficulty?: 'normal' | 'hard' | 'boss';
  /** Music track id that starts with the battle (absent: the music carries on). */
  music?: string;
  /** The party this encounter is tuned for (QA only; the game uses the real party). */
  party?: PartyStart[];
  /** The first wave, on the field at the start. */
  enemies: EncounterEnemy[];
  /** Scenery lying on the map (Q-26b). Absent: none. */
  props?: EncounterProp[];
  /** Written as an ambush: exempt from the starting-gap check (note 23). */
  ambush?: boolean;
  /** A practice fight (the training arena, D-240): the battle menu offers Leave, which ends the fight and keeps the XP earned. */
  practice?: boolean;
  /** This fight's own leash base, in place of `rules.ai.leash.base` (D-250). */
  leash?: number;
  /** `music` starts with the first `appear` action (or when the opening scene ends), not with the battle; the music already playing carries on until then. */
  musicOnAppear?: boolean;
  /** Later waves (storyboard: "two waves", "in waves"). */
  waves: WaveDef[];
}

// ---------------------------------------------------------------------------------------------
// Field maps (maps/*.json): hubs and overland maps (D-055)
// ---------------------------------------------------------------------------------------------

/**
 * Something placed on a field map: an NPC, an object (shrine, sign, chest-less scenery), or a
 * marker (a monster pack that starts a battle). Story events refer to it by `id`.
 */
export interface MapEntity {
  id: string;
  kind: 'npc' | 'object' | 'marker';
  /** NPC definition id (npcs.json) for kind 'npc': name, art and portrait come from there. */
  npc?: string;
  /** Art id: a character (map sprite) for npcs and markers, an object for objects. */
  art: string;
  at: Point;
  facing: Facing;
  /** Blocks walking. */
  solid: boolean;
  /** Shown only while this holds (hub stages, cleared packs). Re-checked after every story event. */
  when?: Condition;
  /** Idle animation: 'step' alternates walk frames (monster packs), 'sway' turns slowly (NPCs), 'none'. */
  idle: 'step' | 'sway' | 'none';
  /** 'lying' draws the sprite on its side (asleep, knocked out, resting). */
  pose: 'upright' | 'lying';
  /** Turns to face the hero when talked to (default true; false for statues and sleepers). */
  faceOnTalk: boolean;
}

/** Rows that replace part of the map while a condition holds (hub stages: D-055 one hub that changes). */
export interface TilePatch {
  when: Condition;
  at: Point;
  tiles: string[][];
}

/** A world-map location: a block of squares the party walks onto (notes 16, 17, 28). See `LocationSchema`. */
export interface MapLocation {
  id: string;
  at: Point;
  w: number;
  h: number;
}

export interface MapDef {
  id: string;
  name: string;
  kind: 'hub' | 'overland';
  /** Music track id that starts on this map (absent: the music carries on). */
  music?: string;
  width: number;
  height: number;
  /** tiles[y][x] = terrain id. */
  tiles: string[][];
  patches: TilePatch[];
  entities: MapEntity[];
  /** Walk-on locations (stepping onto any square runs the `enter` event). */
  locations: MapLocation[];
  /** Named spots for warps and story moves. */
  spots: Record<string, { x: number; y: number; facing: Facing }>;
}

export interface NpcDef {
  id: string;
  name: string;
  /** Map sprite art id. */
  art: string;
  /** Character art id whose large portrait the dialogue box shows. Defaults to `art` if it has one. */
  portrait?: string;
  /** Services this NPC offers (engine building blocks). */
  services: ServiceKind[];
  description: string;
}

/** NPC services (D-047, D-053, D-055). Each is an engine building block with its own menu. */
export type ServiceKind = 'rest' | 'save' | 'blacksmith' | 'relearner' | 'party' | 'inventory' | 'guide' | 'guide-general' | 'guide-heroes';

// ---------------------------------------------------------------------------------------------
// Dialogue (dialogue/*.json) and illustrations (illustrations/*.json)
// ---------------------------------------------------------------------------------------------

export interface DialogueLine {
  /** NPC id or hero id: the box shows its name and portrait. */
  speaker?: string;
  /** A plain name for the box when the speaker isn't a character ("Sign"). */
  label?: string;
  /** Character art id whose large portrait to show; overrides the speaker's. */
  portrait?: string;
  /** Who the camera centres on while this line plays (a hero, a unit, an enemy tag or a prop; the names a `stage` actor takes). Absent: the speaker, else the party. */
  focus?: string;
  text: string;
}

export interface DialogueDef {
  id: string;
  lines: DialogueLine[];
}

/** A full-screen illustrated cutscene (D-075): one picture, light motion, narration in the box. */
export interface IllustrationDef {
  id: string;
  /** Illustration art id (art catalog `illustrations`, or a backdrop id until the art exists). */
  art: string;
  motion: 'none' | 'pan-left' | 'pan-right' | 'pan-up' | 'flicker' | 'drift';
  narration: DialogueLine[];
}

// ---------------------------------------------------------------------------------------------
// Story events (events/*.json): triggers, conditions, actions
// ---------------------------------------------------------------------------------------------

export type Condition =
  | { flag: string }
  | { notFlag: string }
  | { var: string; eq?: number; gte?: number; lte?: number }
  | { item: string; atLeast: number }
  | { inParty: string }
  /** The hero the player chose at the start (`session.leader`). */
  | { leader: string }
  | { all: Condition[] }
  | { any: Condition[] }
  | { not: Condition };

export type Trigger =
  /** A pressed (or tapped) while facing an entity. */
  | { on: 'interact'; map: string; entity: string }
  /** The player ends a step next to an entity. */
  | { on: 'approach'; map: string; entity: string }
  /** The player ends a step on one of these tiles. */
  | { on: 'step'; map: string; tiles: Point[] }
  /** The player steps onto a location of the map from outside it (any square of it; once per entry). */
  | { on: 'enter'; map: string; location: string }
  /** The player arrives on a map (new game, warp, return from battle). */
  | { on: 'enterMap'; map: string }
  /** A new game starts (before the first map is shown). */
  | { on: 'newGame' }
  /** Battle-scoped triggers. */
  | { on: 'battleStart'; encounter: string }
  | { on: 'round'; encounter: string; round: number }
  | { on: 'unitDown'; encounter: string; tag?: string; monster?: string }
  /** After a win, on the battle map, after the result lines and before the screen leaves it (the victory scene). The field's `victory` event runs after it. */
  | { on: 'victoryScene'; encounter: string }
  /** Back on the field after a battle (the field scene runs these on arrival). */
  | { on: 'victory'; encounter: string }
  | { on: 'defeat'; encounter: string };

export type StoryAction =
  /** Dialogue, always through the one text box (D-060). */
  | { do: 'say'; dialogue?: string; lines?: DialogueLine[] }
  /** A question in the box with a choice menu; each choice runs its own actions. With `loop`, the question is asked again after a choice runs, until a choice marked `leave` is picked (an NPC's menu: Hrothgar's, Sombra's). */
  | { do: 'ask'; line: DialogueLine; choices: { label: string; then: StoryAction[]; leave?: boolean }[]; loop?: boolean }
  | { do: 'if'; cond: Condition; then: StoryAction[]; else?: StoryAction[] }
  | { do: 'setFlag'; flag: string; value?: boolean }
  | { do: 'clearFlag'; flag: string }
  | { do: 'setVar'; name: string; value: number }
  | { do: 'addVar'; name: string; amount: number }
  | { do: 'giveItem'; item: string; count?: number }
  | { do: 'takeItem'; item: string; count?: number }
  | { do: 'giveGear'; gear: string }
  | { do: 'giveRune'; rune: string }
  /** Party: a hero joins or leaves the roster, or a guest takes or leaves the guest seat. */
  | { do: 'heroJoin'; hero: string; level?: number }
  | { do: 'heroLeave'; hero: string }
  | { do: 'guestJoin'; hero: string; level?: number }
  | { do: 'guestLeave' }
  /** Change which art id a hero wears from now on (kept in the session). */
  | { do: 'setHeroArt'; hero: string; art: string }
  /** Slot a learned ability for a hero now (first empty slot, else replacing the last; never the free attack). Field. */
  | { do: 'equipAbility'; hero: string; ability: string }
  /** Field: move or turn an entity, turn it to face the player, move the player. */
  | { do: 'moveEntity'; entity: string; path: Point[] }
  | { do: 'faceEntity'; entity: string; facing: Facing | 'player' }
  | { do: 'warp'; map: string; spot?: string; at?: Point; facing?: Facing }
  /** Hub stage (D-055): sets the var `stage:<map>`; entities and patches test it with `when`. */
  | { do: 'setStage'; map: string; stage: number }
  /** Services (D-047): shrine rest, the save menu or a direct save, blacksmith, relearner. */
  | { do: 'rest' }
  | { do: 'save'; slot?: number }
  | { do: 'service'; service: ServiceKind }
  | { do: 'startBattle'; encounter: string }
  | { do: 'illustration'; id: string }
  /** The end of the game (D-132): rolls the manifest's credits, then returns to the title. It ends the event. */
  | { do: 'ending' }
  | { do: 'wait'; ms: number }
  /** Run another event's actions (shared scripts). */
  | { do: 'run'; event: string }
  /** Battle-only actions. */
  | { do: 'spawnWave'; wave: string }
  | { do: 'defeatTag'; tag: string }
  /** Put a condition on every living enemy with that tag (a portrait destroyed mid-fight weakens the founders, B7). */
  | { do: 'applyCondition'; tag: string; condition: string; turns: number }
  /** Reveal every concealed enemy with that tag for good (B9: the stalker shows itself). Battle only. */
  | { do: 'reveal'; tag: string }
  /** Fade in every `offstage` enemy with that tag, and start the encounter's music if it was waiting (`musicOnAppear`). Battle only. */
  | { do: 'appear'; tag: string; ms?: number }
  /** Battle scenes (battleStart, victoryScene and the other battle triggers): stage actors on the battle map. All the moves run together; the action ends when the slowest does. */
  | { do: 'stage'; moves: StageMove[] };

/** One actor's part in a `stage` action: a pose change, a walk, or both (the pose first). */
export interface StageMove {
  /** Who: a prop's `id` (or its art id), else an enemy's `tag`, else a unit id (a hero's id, or `monster-n`). */
  actor: string;
  /** `upright` stands a prop that lies on its side (0.5 s of `ms` at most turns it); `lying` lays it down again. */
  pose?: 'upright' | 'lying';
  /** Walk in a straight line along its row or column. A tile (it may be off the map) or an edge to leave by (the actor is hidden when it gets there). Give one of `to` and `exit`. */
  to?: Point;
  exit?: 'left' | 'right' | 'up' | 'down';
  /** The way the actor faces when its move ends (a walk otherwise leaves it facing the way it walked). */
  face?: 'left' | 'right' | 'up' | 'down';
  /** How long the move takes. Default 500. */
  ms?: number;
}

export interface StoryEvent {
  id: string;
  /** One trigger or several (any of them fires the event). */
  triggers: Trigger[];
  /** Extra condition checked when a trigger fires. */
  when?: Condition;
  /** Fires at most once per save (tracked as the flag `event:<id>`). Default false. */
  once: boolean;
  actions: StoryAction[];
}

// ---------------------------------------------------------------------------------------------
// Manifest (campaign.json) and the whole campaign
// ---------------------------------------------------------------------------------------------

export interface PartyStart {
  hero: string;
  level: number;
}

export interface CampaignManifest {
  id: string;
  name: string;
  /** Content format version this folder is written for (docs/architecture.md). */
  formatVersion: number;
  /** Art pack id the engine generates textures from. */
  artPack: string;
  levelCap: number;
  /** Roster size limit for battle (five heroes) and the guest seat (storyboard §4.6). */
  partySize: number;
  guestSeats: number;
  start: {
    map: string;
    spot: string;
    party: PartyStart[];
    bag: Record<string, number>;
    flags: Record<string, boolean>;
  };
  /** Where the party wakes after a defeat if no defeat event warps them. */
  defeatSpot: { map: string; spot: string };
  /** Title shown in the companion panel when there's no better one. */
  panelTitle: string;
  /** Music track ids by role: the title theme and the victory and level-up jingles (all optional). */
  music?: { title?: string; victory?: string; levelUp?: string };
  /** The credits the `ending` story action rolls before the title (D-132). */
  credits?: { heading?: string; lines: string[] }[];
}

/** The manifest of a campaign that is still being built: no start state yet, or one that is ready to be flipped to playable (architecture 3.2). */
export type BuildingManifest = Omit<CampaignManifest, 'start' | 'defeatSpot'> & { notes: string; start?: CampaignManifest['start']; defeatSpot?: CampaignManifest['defeatSpot'] };

export type DevCheckpoint = import('./schema').DevCheckpoint;

export interface Campaign {
  id: string;
  manifest: CampaignManifest;
  tuning: RulesTuning;
  movement: MovementTable;
  terrain: Record<string, TerrainDef>;
  conditions: Record<string, ConditionDef>;
  zones: Record<string, ZoneDef>;
  abilities: Record<string, AbilityDef>;
  items: Record<string, ItemDef>;
  gear: Record<string, GearDef>;
  runes: Record<string, RuneDef>;
  heroes: Record<string, HeroDef>;
  monsters: Record<string, MonsterDef>;
  dropTables: Record<string, DropTable>;
  encounters: Record<string, EncounterDef>;
  maps: Record<string, MapDef>;
  npcs: Record<string, NpcDef>;
  dialogue: Record<string, DialogueDef>;
  illustrations: Record<string, IllustrationDef>;
  /** The campaign's audio folder (src/audio): tracks and sound effects, validated. */
  audio: AudioBank;
  /** In file order (files sorted by path). Triggers match in this order. */
  events: StoryEvent[];
  /** `text.json`: player-facing strings by their story-script id (see TextSchema). Empty when a campaign has none. */
  text?: Record<string, string | string[]>;
  /** `guide.json`: the Combat Guide's general pages (see GuideSchema). */
  guide?: import('./schema').GuideFile;
  /** `dev-checkpoints.json`: the dev scene select's states (see DevCheckpointsSchema). */
  devCheckpoints?: import('./schema').DevCheckpoint[];
  /** `approved-portraits.json`: the art ids whose portraits may show. Absent: every portrait shows. */
  approvedPortraits?: string[];
}

/**
 * A campaign with status "building": all the content it has so far, validated and compiled like a playable
 * one, but with no start state. It is not a `Campaign`, so nothing can boot it by accident; QA and
 * tools that want its numbers (rules, terrain, conditions) read it from `CompileResult.building`.
 */
export type BuildingCampaign = Omit<Campaign, 'manifest'> & { manifest: BuildingManifest };
