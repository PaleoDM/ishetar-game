/**
 * WORLD-MAP LOCATIONS (notes 16, 17, 28): a town's houses, a monster marker, ruins, a cave mouth and a tree are areas the party
 * walks onto, never squares it presses a button beside. These are the rules, with no Phaser, so a test and the field scene share them:
 *
 *   - every square of a location can be stood on, whatever terrain or solid art is under it;
 *   - stepping from outside onto any square of a location starts it (an `enter` event), once, however many of its squares are walked;
 *   - art on a location's squares (or any art that isn't solid) draws under the hero.
 */
import type { MapDef, MapEntity, MapLocation } from '../../campaign';

/** The location covering a square, or null. */
export function locationAt(map: Pick<MapDef, 'locations'>, x: number, y: number): MapLocation | null {
  for (const l of map.locations) if (x >= l.at.x && x < l.at.x + l.w && y >= l.at.y && y < l.at.y + l.h) return l;
  return null;
}

/** The location a step from (fx, fy) onto (tx, ty) enters, or null: stepping between two squares of one location, or off one, enters nothing. */
export function enteredLocation(map: Pick<MapDef, 'locations'>, from: { x: number; y: number }, to: { x: number; y: number }): MapLocation | null {
  const into = locationAt(map, to.x, to.y);
  if (!into) return null;
  return locationAt(map, from.x, from.y)?.id === into.id ? null : into;
}

/** Whether an entity's art draws under the hero: it isn't solid, or it stands on a location's squares. */
export function drawsUnderHero(map: Pick<MapDef, 'locations'>, e: Pick<MapEntity, 'solid' | 'at'>): boolean {
  return !e.solid || !!locationAt(map, e.at.x, e.at.y);
}
