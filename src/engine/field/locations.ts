/**
 * WORLD-MAP LOCATIONS (notes 16, 17, 28): a town's houses, a monster marker, ruins, a cave mouth and a tree are areas the party
 * walks onto, never squares it presses a button beside. These are the rules, with no Phaser, so a test and the field scene share them:
 *
 *   - every square of a location can be stood on, whatever terrain or solid art is under it;
 *   - stepping from outside onto any square of a location starts it (an `enter` event), once, however many of its squares are walked;
 *   - art on a location's squares (or any art that isn't solid) draws under the hero.
 */
import type { MapDef, MapEntity, MapLocation } from '../../campaign';
import { findFieldPath, type Step } from './path';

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

/**
 * A tap-to-walk road (D-221): the shortest path that never crosses a location's squares, so walking somewhere never fires a place by accident.
 * A live location's squares (one whose entry would start something) are open only when the tap lands on that location (it is the destination) or the hero already stands on it. Wanting a
 * square beyond a location that can't be walked around stops the party at the reachable square nearest the goal; a goal the plain roads can't reach at
 * all still gets no path. `isGoal` picks the goal squares (the tapped square, or the squares beside an entity), `target` is the tapped square.
 */
export function findTapPath(
  map: Pick<MapDef, 'locations' | 'width' | 'height'>,
  from: { x: number; y: number },
  target: { x: number; y: number },
  isGoal: (x: number, y: number) => boolean,
  passable: (x: number, y: number) => boolean,
  /** Whether stepping onto the location would do anything now. A spent place (the ogres' square once they are gone) is plain ground to cross. */
  isLive: (l: MapLocation) => boolean = () => true,
): Step[] | null {
  const open = new Set<string>();
  const home = locationAt(map, from.x, from.y);
  const dest = locationAt(map, target.x, target.y);
  if (home) open.add(home.id);
  if (dest) open.add(dest.id);
  const clear = (x: number, y: number) => {
    if (!passable(x, y)) return false;
    const l = locationAt(map, x, y);
    return !l || open.has(l.id) || !isLive(l);
  };
  const direct = findFieldPath(map.width, map.height, from, isGoal, clear);
  if (direct) return direct;
  // No road around the location: it must exist without the rule, and then the party walks up to the location and stops.
  if (!findFieldPath(map.width, map.height, from, isGoal, passable)) return null;
  const dist = (x: number, y: number) => Math.abs(x - target.x) + Math.abs(y - target.y);
  let best: { x: number; y: number } | null = null;
  const seen = new Set<number>([from.y * map.width + from.x]);
  const queue = [{ x: from.x, y: from.y }];
  for (let i = 0; i < queue.length; i++) {
    const c = queue[i];
    if (!best || dist(c.x, c.y) < dist(best.x, best.y)) best = c;
    for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) {
      const nx = c.x + dx;
      const ny = c.y + dy;
      if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height || seen.has(ny * map.width + nx) || !clear(nx, ny)) continue;
      seen.add(ny * map.width + nx);
      queue.push({ x: nx, y: ny });
    }
  }
  if (!best || (best.x === from.x && best.y === from.y)) return null;
  const stop = best;
  return findFieldPath(map.width, map.height, from, (x, y) => x === stop.x && y === stop.y, clear);
}
