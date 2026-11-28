import type { Point } from '../campaign';
import { manhattan } from './grid';
import type { BattleState, Unit } from './types';

/**
 * HIDDEN UNITS (P-16; B9's invisible stalker, B8's Morgana). A unit created with `hidden: [...]` is CONCEALED from the
 * other side: it cannot be aimed at, it takes no part in a single-target ability, and the battle scene draws it not at all.
 * It still acts, still blocks its tile, and the battle is not won while it lives.
 *
 * It is revealed by the ways its encounter lists:
 *   adjacent  seen only WHILE a foe stands next to it (a sighting, not a cure: step away and it is gone again), so a hero can
 *             pin it down for the others to shoot
 *   ability   revealed FOR GOOD when an ability with `reveals` covers its tile (Revealing Light)
 *   damage    revealed FOR GOOD when an area effect that covers its tile hurts it
 * And a story `reveal` action reveals every concealed unit with a tag for good, whatever the list says.
 * "For good" means `hidden` is deleted. The rules never conceal a unit again.
 */

/** A foe of `u` stands next to it, counting `moved` (a unit evaluated at another tile, for AI previews) at that tile. */
function foeAdjacent(s: BattleState, u: Unit, moved?: { id: string; at: Point }): boolean {
  return s.units.some((v) => {
    if (v.side === u.side || v.knockedOut || v.fled) return false;
    const p = moved && v.id === moved.id ? moved.at : v;
    return manhattan(p, u) === 1;
  });
}

/** True when `u` cannot be seen or targeted right now by the other side. */
export function isConcealed(s: BattleState, u: Unit, moved?: { id: string; at: Point }): boolean {
  if (!u.hidden || u.knockedOut || u.fled) return false;
  return !(u.hidden.includes('adjacent') && foeAdjacent(s, u, moved));
}

/** Reveal a unit for good. Returns false if it was not concealed. */
export function revealUnit(u: Unit): boolean {
  if (!u.hidden) return false;
  delete u.hidden;
  return true;
}

/** Reveal for good every concealed unit with `tag` (a story `reveal` action). Returns their ids. */
export function revealTag(s: BattleState, tag: string): string[] {
  const ids: string[] = [];
  for (const u of s.units) if (u.tag === tag && !u.fled && revealUnit(u)) ids.push(u.id);
  return ids;
}

/** Reveal for good every concealed enemy of `side` (the caster's) on these tiles whose list has `way`. Returns their ids. */
export function revealOnTiles(s: BattleState, side: Unit['side'], tiles: Point[], way: 'ability' | 'damage'): string[] {
  const ids: string[] = [];
  for (const u of s.units) {
    if (u.side === side || !u.hidden?.includes(way) || u.knockedOut || u.fled) continue;
    if (tiles.some((t) => t.x === u.x && t.y === u.y) && revealUnit(u)) ids.push(u.id);
  }
  return ids;
}
