/**
 * HUD PANEL CONTRACT. The companion panel sits between the game screen and the controls
 * (on desktop: under the game screen). It's its own small Phaser game (256 x HUD_HEIGHT native px)
 * so no scene has to make room for it. Scenes talk to it only through this bus, and the panel
 * knows nothing about sessions, saves or content.
 *
 * - Outside battle the panel shows the party from the provider the engine registers at boot,
 *   hudBus.setPartyProvider(() => HudPartyMember[]), polled a few times a second. (With no provider
 *   it shows `state.party`.)
 * - The battle scene publishes live data with hudBus.set({ mode: 'battle', party, turnOrder, ... })
 *   whenever it changes, and calls hudBus.reset() on shutdown. In battle mode `state.party` wins.
 * - Screens with no party (title, save select) set { mode: 'other', title, subtitle } and the panel
 *   shows a quiet idle card with no party data.
 * - Tapping a party card fires hudBus.onCardTap listeners with that member's id. The field opens
 *   that hero's status; the battle moves the cursor to that unit.
 */

export type HudMode = 'overworld' | 'battle' | 'other';

export interface HudCondition {
  /** Condition id (content). Used for the letter fallback when there is no icon. */
  id: string;
  /** Texture key of the 8x8 icon (from the art catalog). If the texture is missing, a letter is drawn. */
  iconKey: string;
  turns: number;
  /** It lasts until something breaks it (Hidden, Exposed): the chip shows no counter. */
  untilBroken?: boolean;
}

export interface HudPartyMember {
  id: string;
  name: string;
  /** Texture key of the 16x16 mini portrait (from the art catalog). */
  portraitKey: string;
  level: number;
  hp: number;
  maxHp: number;
  mana: number;
  maxMana: number;
  conditions: HudCondition[];
  knockedOut: boolean;
  /** True for the unit whose turn it is (battle only). */
  active?: boolean;
  /** XP toward the next level (D-207). Shown when present. During a battle it can pass `xpMax`: the level comes after the fight (D-208). */
  xp?: number;
  /** What the next level costs (50 for level 2, then 100). */
  xpMax?: number;
  /** Half a level or more ahead of the party's lowest hero, so earning less until the others catch up (D-249). */
  ahead?: boolean;
  /** At the game's top level (D-237): the XP row reads MAX, and XP does nothing. */
  atCap?: boolean;
  /** A guest: always drawn in the guest card (the last), whatever the size of the roster, and not counted in PARTY n/5. */
  guest?: boolean;
}

export interface HudTurnEntry {
  id: string;
  name: string;
  /** Texture key of the 16x16 mini (a fallback when there is no map sprite). */
  portraitKey: string;
  /** Texture key of the unit's own map sprite: the strip cuts the unit's face from its first frame (playtest note 13). */
  spriteKey?: string;
  /** A hidden enemy: the chip shows no face and no name. */
  concealed?: boolean;
  side: 'hero' | 'monster';
  knockedOut: boolean;
  /** True for the unit acting now. */
  active: boolean;
  /** True once this unit has already acted this round. */
  done: boolean;
  /** True for a unit's later slot in the round (the `extra-turn` trait): the chip carries a second-turn mark. */
  extra?: boolean;
}

export interface HudState {
  mode: HudMode;
  /** Header text, e.g. a location name or 'Ridge · Round 2'. */
  title: string;
  /** 'other' mode only: a second, quieter line under the title (e.g. a controls hint). */
  subtitle?: string;
  round?: number;
  /** Battle only: this round's turn order, first to last. */
  turnOrder?: HudTurnEntry[];
  /** The party cards (battle mode, or outside battle when no provider is registered). */
  party?: HudPartyMember[];
  /** Battle only: the turn strip's words, from the campaign's text (the panel knows no content). */
  labels?: { round: string; now: string; next: string; nextRound: string };
}

export const PARTY_SLOTS = 6;

/** The cards by seat: the roster fills the first five in order, a guest is always the sixth. */
export function seatCards(party: HudPartyMember[]): { seats: (HudPartyMember | null)[]; roster: number } {
  const roster = party.filter((m) => !m.guest).slice(0, PARTY_SLOTS - 1);
  const guest = party.find((m) => m.guest) ?? null;
  const seats: (HudPartyMember | null)[] = Array.from({ length: PARTY_SLOTS - 1 }, (_, i) => roster[i] ?? null);
  seats.push(guest);
  return { seats, roster: roster.length };
}

type Listener<T> = (value: T) => void;

class HudBus {
  private state: HudState = { mode: 'overworld', title: '' };
  private stateListeners = new Set<Listener<HudState>>();
  private tapListeners = new Set<Listener<string>>();
  private provider: (() => HudPartyMember[]) | null = null;

  /** Register where the panel reads the party from outside battle. The engine calls this once at boot. */
  setPartyProvider(fn: (() => HudPartyMember[]) | null): void {
    this.provider = fn;
  }

  /** The cards the panel should draw now: the battle's live party in battle mode, else the provider's, else `state.party`. */
  currentParty(): HudPartyMember[] {
    if (this.state.mode !== 'battle' && this.provider) return this.provider();
    return this.state.party ?? [];
  }

  get(): HudState {
    return this.state;
  }

  /** Merge a partial update and notify the panel. */
  set(patch: Partial<HudState>): void {
    this.state = { ...this.state, ...patch };
    for (const fn of [...this.stateListeners]) fn(this.state);
  }

  /** Back to the default (no turn order). Call from the battle's shutdown, then publish the field party. */
  reset(title = ''): void {
    this.state = { mode: 'overworld', title };
    for (const fn of [...this.stateListeners]) fn(this.state);
  }

  subscribe(fn: Listener<HudState>): () => void {
    this.stateListeners.add(fn);
    return () => this.stateListeners.delete(fn);
  }

  /** Called by the panel when a party card is tapped. */
  emitCardTap(memberId: string): void {
    for (const fn of [...this.tapListeners]) fn(memberId);
  }

  /** Scenes subscribe here; unsubscribe on shutdown. */
  onCardTap(fn: Listener<string>): () => void {
    this.tapListeners.add(fn);
    return () => this.tapListeners.delete(fn);
  }
}

export const hudBus = new HudBus();
