import type { Point, ShapeKind } from '../campaign';
import { inBounds } from './grid';

/**
 * Tiles an area covers (D-049), clipped to the grid.
 *  single   the aim tile
 *  cross    aim + 4 neighbours (5)
 *  square   3x3 around aim
 * `caster` and `length` are kept for callers; no shape uses them.
 */
export function shapeTiles(
  dims: { width: number; height: number },
  shape: ShapeKind,
  caster: Point,
  aim: Point,
  length = 4,
): Point[] {
  void caster;
  void length;
  const out: Point[] = [];
  const add = (x: number, y: number) => {
    if (inBounds(dims, x, y)) out.push({ x, y });
  };
  switch (shape) {
    case 'single':
      add(aim.x, aim.y);
      break;
    case 'cross':
      add(aim.x, aim.y);
      add(aim.x, aim.y - 1);
      add(aim.x + 1, aim.y);
      add(aim.x, aim.y + 1);
      add(aim.x - 1, aim.y);
      break;
    case 'square':
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) add(aim.x + dx, aim.y + dy);
      break;
  }
  return out;
}
