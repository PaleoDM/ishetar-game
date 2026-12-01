/** Tap-to-walk never crosses a location by accident (D-221): the road goes round, or stops short, and a deliberate tap on the place still walks onto it. */
import { describe, expect, it } from 'vitest';
import type { MapLocation } from '../../campaign';
import { findTapPath } from './locations';

const loc = (id: string, x: number, y: number, w = 1, h = 1) => ({ id, at: { x, y }, w, h }) as unknown as MapLocation;
const mk = (width: number, height: number, locations: MapLocation[]) => ({ width, height, locations });
const open = () => true;
const walk = (path: { x: number; y: number }[] | null) => (path ?? []).map((s) => `${s.x},${s.y}`);

describe('findTapPath', () => {
  it('goes round a location that sits on the shortest road', () => {
    const map = mk(5, 3, [loc('ogres', 2, 1)]);
    const p = findTapPath(map, { x: 0, y: 1 }, { x: 4, y: 1 }, (x, y) => x === 4 && y === 1, open);
    expect(p).not.toBeNull();
    expect(walk(p)).not.toContain('2,1');
    expect(walk(p).at(-1)).toBe('4,1');
  });

  it('stops before a location when the only road crosses it', () => {
    const map = mk(5, 1, [loc('gate', 2, 0)]);
    const p = findTapPath(map, { x: 0, y: 0 }, { x: 4, y: 0 }, (x) => x === 4, open);
    expect(walk(p)).toEqual(['1,0']);
  });

  it('walks onto a location when it is the destination, from any square of it', () => {
    const map = mk(5, 3, [loc('tree', 2, 0, 2, 2)]);
    const p = findTapPath(map, { x: 0, y: 1 }, { x: 3, y: 1 }, (x, y) => x === 3 && y === 1, open);
    expect(walk(p).at(-1)).toBe('3,1');
    expect(walk(p)).toContain('2,1');
  });

  it('does not cut through another location on the way to a location', () => {
    const map = mk(5, 3, [loc('a', 2, 1), loc('b', 4, 1)]);
    const p = findTapPath(map, { x: 0, y: 1 }, { x: 4, y: 1 }, (x, y) => x === 4 && y === 1, open);
    expect(walk(p)).not.toContain('2,1');
    expect(walk(p).at(-1)).toBe('4,1');
  });

  it('lets a hero standing on a location walk out of it', () => {
    const map = mk(4, 1, [loc('a', 0, 0, 2, 1)]);
    const p = findTapPath(map, { x: 0, y: 0 }, { x: 3, y: 0 }, (x) => x === 3, open);
    expect(walk(p)).toEqual(['1,0', '2,0', '3,0']);
  });

  it('gives no path to a square the plain roads cannot reach either', () => {
    const map = mk(3, 1, []);
    expect(findTapPath(map, { x: 0, y: 0 }, { x: 2, y: 0 }, (x) => x === 2, (x) => x !== 1)).toBeNull();
  });
});

describe('findTapPath with a spent location', () => {
  it('crosses a location whose entry would do nothing now', () => {
    const map = mk(5, 1, [loc('ogres', 2, 0)]);
    const p = findTapPath(map, { x: 0, y: 0 }, { x: 4, y: 0 }, (x) => x === 4, open, () => false);
    expect(walk(p)).toEqual(['1,0', '2,0', '3,0', '4,0']);
  });
});
