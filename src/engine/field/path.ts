/** Field-map path finding (promoted from the prototype's world/mapData.ts). */
import type { Facing, Point } from '../../campaign';

export interface Step {
  dir: Facing;
  x: number;
  y: number;
}

export const DIR_VEC: Record<Facing, Point> = {
  up: { x: 0, y: -1 },
  down: { x: 0, y: 1 },
  left: { x: -1, y: 0 },
  right: { x: 1, y: 0 },
};
const DIRS: Facing[] = ['up', 'down', 'left', 'right'];

/** 4-directional BFS on a width x height grid. Returns the steps to the nearest goal tile, or null. */
export function findFieldPath(
  width: number,
  height: number,
  from: Point,
  isGoal: (x: number, y: number) => boolean,
  passable: (x: number, y: number) => boolean,
): Step[] | null {
  const key = (x: number, y: number) => y * width + x;
  const prev = new Map<number, { k: number; dir: Facing }>();
  const seen = new Set<number>([key(from.x, from.y)]);
  const queue: Point[] = [from];
  for (let qi = 0; qi < queue.length; qi++) {
    const cur = queue[qi];
    if (isGoal(cur.x, cur.y) && !(cur.x === from.x && cur.y === from.y)) {
      const steps: Step[] = [];
      let k = key(cur.x, cur.y);
      while (k !== key(from.x, from.y)) {
        const p = prev.get(k)!;
        steps.push({ dir: p.dir, x: k % width, y: Math.floor(k / width) });
        k = p.k;
      }
      return steps.reverse();
    }
    for (const d of DIRS) {
      const nx = cur.x + DIR_VEC[d].x;
      const ny = cur.y + DIR_VEC[d].y;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const k = key(nx, ny);
      if (seen.has(k) || !passable(nx, ny)) continue;
      seen.add(k);
      prev.set(k, { k: key(cur.x, cur.y), dir: d });
      queue.push({ x: nx, y: ny });
    }
  }
  return null;
}

export const opposite: Record<Facing, Facing> = { up: 'down', down: 'up', left: 'right', right: 'left' };

/** Direction from a to an orthogonally adjacent b, or null. */
export function dirToward(a: Point, b: Point): Facing | null {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  if (Math.abs(dx) + Math.abs(dy) !== 1) return null;
  return dx === 1 ? 'right' : dx === -1 ? 'left' : dy === 1 ? 'down' : 'up';
}
