/**
 * THE SESSION: everything about the running game that persists between scenes, and exactly what a
 * save stores (docs/architecture.md §5.2, §9). Pokémon-style carry-over (D-047): HP, pool,
 * conditions and knock-outs persist until a shrine rest.
 *
 * Scenes read and write `session` directly. It is one mutable object so references stay valid;
 * replaceSession() swaps its contents (new game, load).
 */
import { campaign, setChapterSource, type Campaign, type Facing } from '../campaign';
import { newHeroProgress, type HeroProgress } from '../rules';

export interface Position {
  map: string;
  x: number;
  y: number;
  facing: Facing;
}

/** Where a story event left a map entity (an NPC, a marker, an object): its tile and which way it faces. */
export interface EntityPlace {
  x: number;
  y: number;
  facing: Facing;
}

/** The key of an entity's remembered place: `<map>/<entity id>` (entity ids are unique per map, not per campaign). */
export const entityKey = (map: string, entity: string): string => `${map}/${entity}`;

export interface Session {
  campaign: string;
  /** The roster in order; party[0] leads on the field. */
  party: HeroProgress[];
  /** The hero the player chose at the start (D-136): who you walk as, and who `{hero}` names in dialogue. Save format 5; older saves get party[0]. */
  leader: string;
  /** The chapter the party is in (1-based, D-303): the save card's label, and which level cap holds. Moved forward by the `chapterCard` story action. Save format 6; older saves are Chapter 1. */
  chapter: number;
  /** The guest seat (storyboard §4.6): one guest at a time. */
  guest: HeroProgress | null;
  /** Shared party bag (D-053): item id -> count. */
  bag: Record<string, number>;
  /** Owned, unequipped gear and runes (the blacksmith equips them, D-053). */
  gear: string[];
  runes: string[];
  position: Position;
  /**
   * Entities a story event has moved (`moveEntity`), by `entityKey`. An entity with no entry stands where its map puts it;
   * one with an entry is placed there every time the map is entered, and in every save (Q-4, D-079).
   */
  entities: Record<string, EntityPlace>;
  /** Art ids a story event gave heroes (`setHeroArt`): hero id -> art id. A hero with no entry wears the art in its own file. */
  heroArt: Record<string, string>;
  /** Story flags, including `event:<id>` for once-events. */
  flags: Record<string, boolean>;
  /** Story vars, including `stage:<map>` for hub stages. */
  vars: Record<string, number>;
  /** Bad-luck protection carried between battles (D-053). */
  dropPity: number;
  /** Seconds of play, in ms. Settings are not here: they are device-wide (engine/settings.ts, §9.3). */
  playMs: number;
}

export function blankSession(): Session {
  return {
    campaign: '',
    party: [],
    leader: '',
    chapter: 1,
    guest: null,
    bag: {},
    gear: [],
    runes: [],
    position: { map: '', x: 0, y: 0, facing: 'down' },
    entities: {},
    heroArt: {},
    flags: {},
    vars: {},
    dropPity: 0,
    playMs: 0,
  };
}

export const session: Session = blankSession();

// The rules read the level cap of the chapter the party is in (D-275); the session is where that lives.
setChapterSource(() => session.chapter ?? 1);

/** Which save slot this run belongs to (set by Continue, or New Game on an empty slot); not saved. The pause menu's Save starts on it. */
export const activeSlot: { value: number | null } = { value: null };

/** Add play time. Scenes that run the game clock (field, battle) call this from update(). */
export function addPlayTime(deltaMs: number): void {
  session.playMs += deltaMs;
}

export function replaceSession(next: Session): void {
  for (const k of Object.keys(session)) delete (session as unknown as Record<string, unknown>)[k];
  Object.assign(session, next);
}

/** A new game from the manifest's start (campaign.json `start`). */
export function newGameSession(c: Campaign = campaign(), leader?: string): Session {
  const st = c.manifest.start;
  const spot = c.maps[st.map].spots[st.spot];
  const party = st.party.map((p) => newHeroProgress(p.hero, p.level));
  // The chosen hero leads: they go first in the roster (party[0] walks the field), the rest keep the manifest's order.
  const lead = leader && party.some((h) => h.id === leader) ? leader : party[0]?.id ?? '';
  party.sort((a, b) => Number(b.id === lead) - Number(a.id === lead));
  return {
    ...blankSession(),
    campaign: c.id,
    leader: lead,
    party,
    bag: { ...st.bag },
    flags: { ...st.flags },
    position: { map: st.map, x: spot.x, y: spot.y, facing: spot.facing },
  };
}

/** Remember where a story event left an entity, so the map shows it there on every later visit. */
export function rememberEntity(s: Session, map: string, entity: string, place: EntityPlace): void {
  s.entities[entityKey(map, entity)] = { x: place.x, y: place.y, facing: place.facing };
}

/** Where an entity was left by a story event, or null if it was never moved (it stands where its map puts it). */
export const placedEntity = (s: Session, map: string, entity: string): EntityPlace | null => s.entities[entityKey(map, entity)] ?? null;

/** The art id a hero wears now: a story override (`setHeroArt`), else the art in its hero file. */
export const heroArtId = (heroId: string, s: Session = session, c: Campaign = campaign()): string => s.heroArt?.[heroId] ?? c.heroes[heroId].art;

/** Everyone in the party, guest last. */
export const partyMembers = (s: Session = session): HeroProgress[] => (s.guest ? [...s.party, s.guest] : [...s.party]);

/** Who fights: the roster up to the party size, then the guest (storyboard §4.6). */
export function battleParty(s: Session = session, c: Campaign = campaign()): HeroProgress[] {
  const roster = s.party.slice(0, c.manifest.partySize);
  return s.guest ? [...roster, s.guest] : roster;
}

/**
 * The story flag a guest's coming and going leave behind: `guest_<id>_joined` (set when he takes the seat, and kept) and
 * `guest_<id>_left` (set when he leaves, cleared if he joins again). A map's NPC placement reads them to put a guest back where he
 * lives once he has gone, with a `{ flag: ... }` condition (Sprigg returns to his hut after Chapter 2, D-351).
 */
export const guestFlag = (heroId: string, which: 'joined' | 'left'): string => `guest_${heroId}_${which}`;

/**
 * The guest leaves the party (`guestLeave`): whatever gear and rune the party gave him go back to the party's pack to be given out again
 * (D-351), and the seat empties. Does nothing when the seat is empty.
 */
export function sendGuestHome(s: Session = session): void {
  const g = s.guest;
  if (!g) return;
  if (g.gear) s.gear.push(g.gear);
  if (g.rune) s.runes.push(g.rune);
  s.flags[guestFlag(g.id, 'left')] = true;
  s.guest = null;
}

/** Shrine rest (D-047): full HP and pool, conditions and knock-outs cleared, for everyone. */
export function restParty(s: Session = session): void {
  for (const h of partyMembers(s)) {
    h.hp = h.maxHp;
    h.mana = h.maxMana;
    h.conditions = [];
    h.knockedOut = false;
  }
}

/** Write battle results back (heroes by id), D-047 carry-over. */
export function applyHeroProgress(results: HeroProgress[], s: Session = session): void {
  for (const r of results) {
    const i = s.party.findIndex((h) => h.id === r.id);
    if (i >= 0) s.party[i] = { ...r };
    else if (s.guest?.id === r.id) s.guest = { ...r };
  }
}

/** The level a joining hero comes in at: the roster's average, rounded down (at least 1). */
export function partyLevel(s: Session = session): number {
  if (!s.party.length) return 1;
  return Math.max(1, Math.floor(s.party.reduce((n, h) => n + h.level, 0) / s.party.length));
}
