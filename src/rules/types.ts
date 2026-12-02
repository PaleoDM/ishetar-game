import type { AiProfileId, AiTier, EncounterEnemy, EncounterProp, MoveType, Point, RevealWay, Side, TraitDef, WaveTrigger } from '../campaign';

export type { Point, Side };

/**
 * What persists about a hero between battles (Pokémon-style, D-047): HP, Mana, conditions and
 * knocked-out status carry over until the hero rests at a shrine. The save layer stores this.
 */
export interface HeroProgress {
  /** Hero id in the campaign content. */
  id: string;
  level: number;
  /** Toward the next level (`xpToNext(level)`: 50 for level 2, then 100, D-207). */
  xp: number;
  hp: number;
  maxHp: number;
  mana: number;
  maxMana: number;
  /** Ongoing conditions carried out of battle, e.g. { id: 'burning', turns: 2 }. Magnitude defaults to the condition's own. */
  conditions: { id: string; turns: number; magnitude?: number }[];
  knockedOut: boolean;
  /** Equipped ability ids in slot order (slot 1 = the free attack). [] = the default (first learned). */
  equipped: string[];
  /** Gear id or null (D-053). Its traits apply in battle. */
  gear: string | null;
  /** Rune id or null. Adds `amount` to `stat` in battle. */
  rune: string | null;
}

export interface ConditionInstance {
  id: string;
  turns: number;
  /** Size of each stat shift, or the damage per turn of a damage-over-time condition. */
  magnitude: number;
  /** Applied during the holder's own turn: skips the tick at the end of that same turn. */
  fresh?: boolean;
}

export type MemoryKind = 'saw-heal' | 'saw-buff' | 'save-failed' | 'save-passed' | 'attack-hit' | 'attack-missed';
export interface MemoryNote {
  kind: MemoryKind;
  subject: string;
  round: number;
}

export interface AiState {
  /** Last unit that attacked or affected it (all tiers can use this). */
  lastHitBy: string | null;
  /** What it has witnessed (Cunning tier uses this). */
  memory: MemoryNote[];
  /** The encounter's pack label (kept for story use; it no longer wakes anything, D-196). */
  pack: string;
}

export interface Unit {
  id: string;
  name: string;
  side: Side;
  kind: 'hero' | 'monster';
  /** Hero id or monster id in the campaign content. */
  defId: string;
  level: number;
  x: number;
  y: number;
  hp: number;
  maxHp: number;
  mana: number;
  maxMana: number;
  attack: number;
  defense: number;
  magic: number;
  resilience: number;
  speed: number;
  moveType: MoveType;
  /** Base Move (`baseMove()`). Slowed halves it at move time. */
  move: number;
  conditions: ConditionInstance[];
  knockedOut: boolean;
  /** Equipped ability ids (heroes: 4 slots, slot 1 is the free attack). */
  abilities: string[];
  /** Toward the next level (heroes). During a battle it can pass the cost: the level-up comes after the battle (D-208). */
  xp: number;
  profile: AiProfileId | null;
  tier: AiTier | null;
  immune: string[];
  /** Rule-bending traits from the hero or monster definition plus equipped gear (D-053). */
  traits: TraitDef[];
  /** Equipped gear id (heroes). */
  gear: string | null;
  /** Equipped rune id (heroes). The rune's bonus is already in the unit's stats (or in `damageBonus`). */
  rune: string | null;
  /** A flat bonus to every damage roll (the +1 Damage Rune). */
  damageBonus: number;
  /** Once-a-battle gear effects already used this battle, by trait kind (Ambusher's Ring, Wardstone...). A fresh unit starts a battle with none. */
  spent: string[];
  /** True when the hero's ability slots were chosen (HeroProgress.equipped was non-empty). */
  customLoadout: boolean;
  /** Boss resolve: strong condition id -> own turns left in which it cannot land again (power-curve 7.3). */
  resolve: Record<string, number>;
  /** Temporary HP from a held condition with `tempHp` (Wild Shape); read it through `tempHpOf`, which is 0 once the condition is gone. */
  tempHp?: number;
  /** Its chance to drop something when it falls, when the encounter set one (else its drop table's own). */
  dropChance?: number;
  /** Story-event handle from the encounter (defeatTag, unitDown triggers). */
  tag?: string;
  /** A back-line enemy's hold (D-231): it keeps its square until the round or a hero comes near. */
  holdBack?: { untilRound: number; heroWithin: number };
  /** It charges: no cautious opening rounds, and it closes to arm's reach of the party. */
  charge?: boolean;
  /** Left the field at 0 HP instead of lying knocked out (monster.fleesAtZero). Counts as down. */
  fled?: boolean;
  /** Concealed (rules/hidden.ts): untargetable until revealed. The ways it can be revealed; absent once it has been revealed for good. */
  hidden?: RevealWay[];
  /** Doused (holy water): its `regenerate` trait is out for the rest of the battle. */
  doused?: boolean;
  ai: AiState;
}

export type BattleOutcome = 'ongoing' | 'victory' | 'defeat';

export interface InitiativeEntry {
  unitId: string;
  natural: number;
  speed: number;
  total: number;
  /** "d20 14 +2 = 16" */
  text: string;
}

export interface TurnState {
  unitId: string;
  moved: boolean;
  /** True when the unit has used every action this turn allows (see `allowedActions`). */
  acted: boolean;
  /** Actions used this turn. Normally 0 or 1; a unit with Steady Hands that stood still may use 2. */
  actions: number;
  /** True on a unit's later turn in the same round (the `extra-turn` trait): conditions, burns and zones do not tick again. */
  extra?: boolean;
}

export interface Assist {
  helperId: string;
  allyId: string;
  round: number;
  kind: 'heal' | 'buff';
}

/**
 * A terrain zone on the map (verb 'terrain', power-curve 9): a set of tiles with a land effect, a
 * movement cost and harmful effects, lasting a few of its caster's turns.
 */
export interface ZoneInstance {
  uid: string;
  zoneId: string;
  tiles: Point[];
  casterId: string;
  /** The caster's side: a zone's `affects` is relative to it. */
  side: Side;
  /** The caster's Magic when cast: the save DC for zone damage and conditions. */
  magic: number;
  turnsLeft: number;
  /** Placed during the caster's own turn: skips the tick at the end of that same turn. */
  fresh: boolean;
}

/** A wave of reinforcements: enemies that join the battle later. */
export interface WaveState {
  id: string;
  trigger: WaveTrigger;
  enemies: EncounterEnemy[];
  spawned: boolean;
}

/** A wave that came, reported to the caller once. */
export interface WaveReport {
  waveId: string;
  unitIds: string[];
}

export interface BattleState {
  encounterId: string;
  /** Cutaway backdrop art id from the encounter. */
  backdrop: string;
  width: number;
  height: number;
  /** tiles[y][x] is a terrain id. */
  tiles: string[][];
  units: Unit[];
  /** 0 before the first round starts. */
  round: number;
  /** Unit ids in this round's turn order. */
  order: string[];
  /** Index into `order` of the active unit; -1 before the first turn of a round. */
  turnIndex: number;
  /** The active turn, or null between turns. */
  turn: TurnState | null;
  initiative: InitiativeEntry[];
  outcome: BattleOutcome;
  /** Shared party bag: item id -> count. Mutated by item use and drops. */
  bag: Record<string, number>;
  /** enemy unit id -> hero ids who damaged it or put an effect on it (D-051). */
  contributors: Record<string, string[]>;
  assists: Assist[];
  /** Reinforcement waves, spawned or not. */
  waves: WaveState[];
  /** Scenery lying on the map (Q-26b): drawn, never acted on, its tiles can't be entered. */
  props: EncounterProp[];
  /** The encounter's own leash base, in place of `rules.ai.leash.base` (D-250). */
  leash?: number;
  /** Waves that spawned and have not been reported yet (drain with `takeWaveReports`). */
  waveReports: WaveReport[];
  /** Terrain zones in play. */
  zones: ZoneInstance[];
  /** Counter for zone uids. */
  zoneSeq: number;
}

export type Action =
  | { type: 'ability'; abilityId: string; /** Aim tile. Omit for self-targeted abilities. */ target?: Point }
  | { type: 'item'; itemId: string; /** Unit id; defaults to the actor. */ targetId?: string }
  | { type: 'wait' };

export interface RollDetail {
  kind: 'attack' | 'save';
  natural: number;
  modifier: number;
  total: number;
  targetNumber: number;
  targetLabel: 'DEF' | 'MAG';
  /** Pieces of the number the roller is up against / adding. */
  breakdown: { base: number; land: number; conditions: number };
  /** Attack: it hit. Save: the target passed. */
  success: boolean;
  crit: boolean;
  autoMiss: boolean;
  /** Cutaway readout, e.g. "d20 17 +5 = 22 vs DEF 12" or "SAVE d20 6 +1 = 7 vs MAG 13". */
  text: string;
}

export type TargetOutcome = 'hit' | 'crit' | 'miss' | 'fail' | 'saved' | 'heal' | 'restore' | 'buff' | 'douse' | 'none';

export interface TargetResult {
  unitId: string;
  name: string;
  x: number;
  y: number;
  outcome: TargetOutcome;
  roll: RollDetail | null;
  /** The save of an attack-then-save ability: rolled only when the attack hit. */
  saveRoll: RollDetail | null;
  /** Damage the target's temporary HP took instead of its HP. */
  absorbed: number;
  damage: number;
  diceRolls: number[];
  healed: number;
  manaRestored: number;
  hpBefore: number;
  hpAfter: number;
  manaBefore: number;
  manaAfter: number;
  conditionsApplied: { id: string; turns: number }[];
  /** Condition prevented (immune, boss resolve) or cancelled by a passed save. */
  conditionsCancelled: string[];
  /** Conditions that ended because the target took damage (Asleep). */
  conditionsEnded: string[];
  /** Conditions removed by a cleanse. */
  conditionsRemoved: string[];
  knockedOut: boolean;
  revived: boolean;
  /** True when the target is on the actor's own side (friendly fire). */
  friendlyFire: boolean;
  /** Everything a cutaway needs to print for this target, in order. */
  lines: string[];
}

export interface XpAward {
  unitId: string;
  amount: number;
  /** Where it came from: an action or a kill (D-207). */
  reason: 'action' | 'kill';
  /** The short word shown with the number: "hit", "miss", "resisted", "heal", "buff", "debuff", "MP", "Ki", "area", "kill". */
  label: string;
  detail: string;
  /** Scaled down because the hero is ahead of the party (D-249): the battle line says so. */
  ahead?: boolean;
}

/** A piece of gear took effect (D-210). The scene says it with its own words. */
export interface GearProc {
  unitId: string;
  gearId: string;
  kind: 'first-attack-bonus' | 'first-heal-bonus' | 'first-save-bonus' | 'first-kill-heal';
  /** The bonus, or the HP healed. */
  amount: number;
}

export interface LevelUpInfo {
  unitId: string;
  name: string;
  from: number;
  to: number;
  /** Stat increases. A level-up fully refills HP and the pool (D-208). */
  gains: { maxHp: number; maxMana: number; attack: number; defense: number; magic: number; resilience: number; speed: number };
  learned: string[];
}

export interface ActionResult {
  ok: boolean;
  error: string | null;
  actorId: string;
  actorName: string;
  action: Action;
  abilityId: string | null;
  itemId: string | null;
  /** Art fx id from the ability, or 'none'. */
  fx: string;
  /** Which die the cutaway should show: the attacker's d20 or the target's save. */
  rollKind: 'attack' | 'save' | 'attack-then-save' | 'none';
  /** Tiles the effect covered. */
  tiles: Point[];
  targets: TargetResult[];
  manaSpent: number;
  knockedOut: string[];
  /** Conditions the user gained from `afterUse` (Deathblow leaves the user Exposed). */
  userGained: { id: string; turns: number }[];
  /** Conditions the user lost: consumed (`afterUse.userLoses`) or ended by attacking (Hidden). */
  userLost: string[];
  xp: XpAward[];
  /** Always empty during a battle: levels are paid out after it (D-208, `concludeBattle`). */
  levelUps: LevelUpInfo[];
  /** Once-a-battle gear that did something this action (Ambusher's Ring, Healer's Pendant, Wardstone, Bloodstone). */
  gear: GearProc[];
  /** One human-readable line. */
  summary: string;
  /** Flat roll readouts for the cutaway (target name prefixed when more than one target). */
  readouts: string[];
  /** Reinforcements that arrived because this action cleared the field (the last foe went down). */
  waveSpawned?: string;
  waveUnitIds?: string[];
  /** Concealed enemies this action revealed for good (an ability with `reveals`, or area damage). */
  revealed?: string[];
  /** A terrain zone this action placed. */
  zonePlaced?: { zoneId: string; uid: string; tiles: Point[]; turns: number };
  outcome: BattleOutcome;
}

export type TurnEvent =
  | { type: 'round'; round: number }
  /** Reinforcements arrived. */
  | { type: 'wave'; waveId: string; unitIds: string[] }
  | {
      type: 'dot';
      unitId: string;
      /** The damage-over-time condition that hit (Burning, Poisoned). */
      conditionId: string;
      damage: number;
      hpBefore: number;
      hpAfter: number;
      knockedOut: boolean;
      xp: XpAward[];
      levelUps: LevelUpInfo[];
      /** Conditions that ended because the unit took damage (Asleep). */
      conditionsEnded: string[];
    }
  /** A unit with the `regenerate` trait healed at the start of its turn. */
  | { type: 'regen'; unitId: string; healed: number; hpBefore: number; hpAfter: number }
  /** A unit starting its turn inside a zone was hit by it. */
  | { type: 'zone'; unitId: string; zoneId: string; result: TargetResult; xp: XpAward[]; levelUps: LevelUpInfo[] }
  | { type: 'zone-expired'; zoneId: string; uid: string }
  | { type: 'held'; unitId: string; conditionId: string }
  | { type: 'expired'; unitId: string; conditionId: string }
  | { type: 'skipped'; unitId: string; reason: 'knocked-out' | 'condition'; conditionId?: string };
