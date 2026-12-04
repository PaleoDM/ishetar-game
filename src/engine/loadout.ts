/**
 * GEAR AND RUNES, THE BLACKSMITH'S RULES (D-053): pure functions on the session, no Phaser.
 *
 * Each hero holds one piece of gear and one rune. The party's unequipped ones are in `session.gear` and
 * `session.runes` (the pool). Gear is unique: it is in the pool or on one hero, never two places, so equipping a
 * piece another hero holds moves it. Runes are only ever taken from the pool. The roster and the guest are fitted alike: a guest
 * wears what the party gives him, and it goes back to the pool when he leaves (`sendGuestHome`, D-351).
 */
import type { HeroProgress } from '../rules';
import { partyMembers, type Session } from './session';

export type LoadoutSlot = 'gear' | 'rune';

/** A piece the blacksmith can offer for a slot, and who holds it now (null = it is in the pool). */
export interface Offer {
  id: string;
  heldBy: string | null;
}

const poolOf = (s: Session, slot: LoadoutSlot): string[] => (slot === 'gear' ? s.gear : s.runes);
const heldOf = (h: HeroProgress, slot: LoadoutSlot): string | null => (slot === 'gear' ? h.gear : h.rune);
const setHeld = (h: HeroProgress, slot: LoadoutSlot, id: string | null): void => {
  if (slot === 'gear') h.gear = id;
  else h.rune = id;
};
const find = (s: Session, heroId: string): HeroProgress | undefined => partyMembers(s).find((h) => h.id === heroId);

/** The roster hero holding this gear, or null. */
export const gearHolder = (s: Session, gearId: string): HeroProgress | null => partyMembers(s).find((h) => h.gear === gearId) ?? null;

/**
 * What can be put in `hero`'s slot: the pool's pieces first (copies of one rune are one choice; `poolCount` says how
 * many), then, for gear, the pieces other heroes hold. The piece the hero already has is left out.
 */
export function offers(s: Session, heroId: string, slot: LoadoutSlot): Offer[] {
  const hero = find(s, heroId);
  if (!hero) return [];
  const now = heldOf(hero, slot);
  const out: Offer[] = [];
  const seen = new Set<string>();
  for (const id of poolOf(s, slot)) {
    if (seen.has(id)) continue; // two copies of a rune are one choice
    seen.add(id);
    out.push({ id, heldBy: null });
  }
  if (slot === 'gear') for (const h of partyMembers(s)) if (h.id !== heroId && h.gear) out.push({ id: h.gear, heldBy: h.id });
  return out.filter((o) => o.id !== now);
}

/** How many copies of this piece are in the pool. */
export const poolCount = (s: Session, slot: LoadoutSlot, id: string): number => poolOf(s, slot).filter((x) => x === id).length;

export interface EquipResult {
  ok: boolean;
  /** What the hero had before; it went back to the pool. */
  returned: string | null;
  /** Another hero the piece was taken from (gear only). */
  tookFrom: string | null;
}

const FAIL: EquipResult = { ok: false, returned: null, tookFrom: null };

/** Put a piece from the pool (or, for gear, from another hero) on a hero. The hero's old piece goes back to the pool. */
export function equip(s: Session, heroId: string, slot: LoadoutSlot, id: string): EquipResult {
  const hero = find(s, heroId);
  if (!hero || heldOf(hero, slot) === id) return FAIL;
  const pool = poolOf(s, slot);
  let tookFrom: string | null = null;
  const at = pool.indexOf(id);
  if (at >= 0) pool.splice(at, 1);
  else if (slot === 'gear') {
    const other = gearHolder(s, id);
    if (!other) return FAIL;
    other.gear = null;
    tookFrom = other.id;
  } else return FAIL;
  const returned = heldOf(hero, slot);
  if (returned) pool.push(returned);
  setHeld(hero, slot, id);
  return { ok: true, returned, tookFrom };
}

/** Take a piece off a hero and back into the pool. Returns its id, or null when the hero held nothing. */
export function unequip(s: Session, heroId: string, slot: LoadoutSlot): string | null {
  const hero = find(s, heroId);
  const id = hero ? heldOf(hero, slot) : null;
  if (!hero || !id) return null;
  setHeld(hero, slot, null);
  poolOf(s, slot).push(id);
  return id;
}
