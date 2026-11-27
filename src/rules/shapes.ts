import type { Point, ShapeKind } from '../campaign';
import { inBounds } from './grid';

/** Unit step along the dominant axis from caster to aim (ties go horizontal). Null if same tile. */
export function directionBetween(from: Point, to: Point): Point | null {
  const dx = to.x - from.x;
  const dy = to.y - from.y;
  if (dx === 0 && dy === 0) return null;
  if (Math.abs(dx) >= Math.abs(dy)) return { x: Math.sign(dx), y: 0 };
  return { x: 0, y: Math.sign(dy) };
}

/**
 * Tiles an area covers (D-049), clipped to the grid.
 *  single   the aim tile
 *  cross    aim + 4 neighbours (5)
 *  diamond  every tile within Manhattan 2 of aim (13)
 *  square   3x3 around aim
 *  line     `length` tiles straight out from the caster toward aim (caster tile excluded)
 *  cone     1, 3, 5 wide rows out from the caster toward aim
 *  self     the 8 tiles ring around the caster (the caster tile itself is not included)
 */
export function shapeTiles(
  dims: { width: number; height: number },
  shape: ShapeKind,
  caster: Point,
  aim: Point,
  length = 4,
): Point[] {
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
    case 'diamond':
      for (let dy = -2; dy <= 2; dy++)
        for (let dx = -2; dx <= 2; dx++) if (Math.abs(dx) + Math.abs(dy) <= 2) add(aim.x + dx, aim.y + dy);
      break;
    case 'square':
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) add(aim.x + dx, aim.y + dy);
      break;
    case 'line': {
      const d = directionBetween(caster, aim);
      if (!d) break;
      for (let i = 1; i <= length; i++) add(caster.x + d.x * i, caster.y + d.y * i);
      break;
    }
    case 'cone': {
      const d = directionBetween(caster, aim);
      if (!d) break;
      const perp = { x: d.y !== 0 ? 1 : 0, y: d.x !== 0 ? 1 : 0 };
      for (let r = 1; r <= 3; r++)
        for (let k = -(r - 1); k <= r - 1; k++) add(caster.x + d.x * r + perp.x * k, caster.y + d.y * r + perp.y * k);
      break;
    }
    case 'self':
      for (let dy = -1; dy <= 1; dy++)
        for (let dx = -1; dx <= 1; dx++) if (dx !== 0 || dy !== 0) add(caster.x + dx, caster.y + dy);
      break;
  }
  return out;
}
