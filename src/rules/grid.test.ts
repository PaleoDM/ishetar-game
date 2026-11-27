import { describe, expect, it } from 'vitest';
import { campaign, getEncounter, terrainOf } from '../campaign';
import { findPath, manhattan, moveUnit, reachableTiles, shapeTiles, unitMove } from './index';
import { applyCondition } from './units';
import { arena, gloom, hero } from './testkit';

const has = (tiles: { x: number; y: number }[], x: number, y: number) => tiles.some((t) => t.x === x && t.y === y);
const cost = (tiles: { x: number; y: number; cost: number }[], x: number, y: number) => tiles.find((t) => t.x === x && t.y === y)?.cost;

describe('terrain data', () => {
  it('has terrain for every tile the ridge map uses', () => {
    for (const name of new Set(getEncounter('ridge').tiles.flat())) expect(campaign().terrain[name], name).toBeDefined();
  });
  it('land effects follow D-046', () => {
    expect(terrainOf('forest')).toMatchObject({ kind: 'rough', defense: 1 });
    expect(terrainOf('rubble')).toMatchObject({ kind: 'rough', defense: 2 });
    expect(terrainOf('holy')).toMatchObject({ kind: 'open', resilience: 1 });
  });
});

describe('movement', () => {
  it('Foot cannot enter water; Flying can', () => {
    const water: Record<string, 'water0'> = {};
    for (let y = 0; y < 9; y++) water[`5,${y}`] = 'water0';
    const s = arena([hero('wren', 3, 4), gloom('g', 9, 8)], 12, 9, water);
    const foot = reachableTiles(s, s.units[0]);
    expect(has(foot, 5, 4)).toBe(false);
    expect(has(foot, 6, 4)).toBe(false);
    const flier = s.units[0];
    flier.moveType = 'flying';
    const air = reachableTiles(s, flier);
    expect(has(air, 5, 4)).toBe(true);
    expect(has(air, 6, 4)).toBe(true);
    expect(cost(air, 5, 4)).toBe(2);
  });
  it('forest costs Foot 2, Armored 3, Skirmisher 1, Flying 1', () => {
    const forest: Record<string, 'forest'> = {};
    for (let x = 4; x <= 8; x++) forest[`${x},4`] = 'forest';
    const s = arena([hero('wren', 3, 4), gloom('g', 11, 8)], 12, 9, forest);
    const u = s.units[0];
    const expected: Record<string, number> = { foot: 2, armored: 3, skirmisher: 1, flying: 1 };
    for (const t of Object.keys(expected)) {
      u.moveType = t as typeof u.moveType;
      expect(cost(reachableTiles(s, u), 4, 4), t).toBe(expected[t]);
    }
    u.moveType = 'foot';
    // 6 Move: three forest tiles = 6
    expect(has(reachableTiles(s, u), 6, 4)).toBe(true);
    expect(has(reachableTiles(s, u), 7, 4)).toBe(false);
    u.moveType = 'armored';
    expect(has(reachableTiles(s, u), 5, 4)).toBe(true);
    expect(has(reachableTiles(s, u), 6, 4)).toBe(false);
  });
  it('trees and rocks block even Flying', () => {
    const s = arena([hero('wren', 3, 4), gloom('g', 11, 8)], 12, 9, { '4,4': 'tree', '3,3': 'rock' });
    const u = s.units[0];
    u.moveType = 'flying';
    const r = reachableTiles(s, u);
    expect(has(r, 4, 4)).toBe(false);
    expect(has(r, 3, 3)).toBe(false);
  });
  it('passes through allies, never enemies, and cannot end on an occupied tile', () => {
    const wall: Record<string, 'tree'> = {};
    for (let y = 0; y < 9; y++) if (y !== 4) wall[`5,${y}`] = 'tree';
    const s = arena([hero('wren', 3, 4), hero('lyra', 5, 4), gloom('g', 9, 8)], 12, 9, wall);
    const wren = s.units[0];
    let r = reachableTiles(s, wren);
    expect(has(r, 6, 4)).toBe(true); // through the ally standing in the gap
    expect(has(r, 5, 4)).toBe(false); // ...but cannot stop on it
    // swap: an enemy in the gap blocks the way
    s.units[1].side = 'enemy';
    r = reachableTiles(s, wren);
    expect(has(r, 6, 4)).toBe(false);
  });
  it('Slowed halves Move, rounded down', () => {
    const s = arena([hero('wren', 6, 4), gloom('g', 11, 8)]);
    const wren = s.units[0];
    expect(unitMove(wren)).toBe(6);
    applyCondition(wren, 'slowed', 2, false);
    expect(unitMove(wren)).toBe(3);
    const r = reachableTiles(s, wren);
    expect(has(r, 9, 4)).toBe(true);
    expect(has(r, 10, 4)).toBe(false);
  });
  it('finds the cheapest path and moveUnit enforces one move per turn', () => {
    const s = arena([hero('wren', 1, 1), gloom('g', 11, 8)]);
    const wren = s.units[0];
    const path = findPath(s, wren, { x: 4, y: 1 });
    expect(path).toHaveLength(3);
    expect(findPath(s, wren, { x: 11, y: 8 })).toBeNull();
    s.turn = { unitId: 'wren', moved: false, acted: false, actions: 0 };
    expect(moveUnit(s, 'wren', { x: 4, y: 1 }).ok).toBe(true);
    expect(wren.x).toBe(4);
    expect(moveUnit(s, 'wren', { x: 5, y: 1 }).ok).toBe(false);
  });
  it('4-directional only: a diagonal tile costs two steps', () => {
    const s = arena([hero('wren', 3, 3), gloom('g', 11, 8)]);
    expect(cost(reachableTiles(s, s.units[0]), 4, 4)).toBe(2);
  });
});

describe('ridge encounter', () => {
  it('is 16x12 with the placeholder cast and a walkable route between them', () => {
    const e = getEncounter('ridge');
    expect([e.width, e.height]).toEqual([16, 12]);
    expect(e.tiles).toHaveLength(12);
    for (const row of e.tiles) expect(row).toHaveLength(16);
    const names = new Set(e.tiles.flat());
    for (const n of ['grass', 'forest', 'rubble', 'water0', 'rock', 'holy']) expect(names.has(n)).toBe(true);
    expect(e.backdrop).toBe('field');
    expect(e.enemies.map((m) => m.monster).sort()).toEqual(['emberling', 'gloomling']);
  });
});

describe('shapes', () => {
  const dims = { width: 12, height: 9 };
  const caster = { x: 5, y: 4 };
  it('single, cross, diamond, square counts', () => {
    expect(shapeTiles(dims, 'single', caster, { x: 7, y: 4 })).toHaveLength(1);
    const cross = shapeTiles(dims, 'cross', caster, { x: 7, y: 4 });
    expect(cross).toHaveLength(5);
    for (const [x, y] of [[7, 4], [6, 4], [8, 4], [7, 3], [7, 5]]) expect(has(cross, x, y)).toBe(true);
    expect(has(cross, 8, 5)).toBe(false);
    expect(shapeTiles(dims, 'diamond', caster, { x: 7, y: 4 })).toHaveLength(13);
    expect(shapeTiles(dims, 'square', caster, { x: 7, y: 4 })).toHaveLength(9);
  });
  it('clips to the grid', () => {
    expect(shapeTiles(dims, 'cross', caster, { x: 0, y: 0 })).toHaveLength(3);
  });
  it('line goes straight out from the caster', () => {
    const line = shapeTiles(dims, 'line', caster, { x: 9, y: 4 }, 4);
    expect(line.map((t) => `${t.x},${t.y}`)).toEqual(['6,4', '7,4', '8,4', '9,4']);
    const down = shapeTiles(dims, 'line', caster, { x: 5, y: 8 }, 3);
    expect(down.map((t) => `${t.x},${t.y}`)).toEqual(['5,5', '5,6', '5,7']);
  });
  it('cone is 1, 3, 5 wide', () => {
    const cone = shapeTiles(dims, 'cone', caster, { x: 9, y: 4 });
    expect(cone).toHaveLength(9);
    const col = (x: number) => cone.filter((t) => t.x === x).map((t) => t.y).sort();
    expect(col(6)).toEqual([4]);
    expect(col(7)).toEqual([3, 4, 5]);
    expect(col(8)).toEqual([2, 3, 4, 5, 6]);
    const up = shapeTiles(dims, 'cone', caster, { x: 5, y: 0 });
    expect(up.filter((t) => t.y === 1)).toHaveLength(5);
  });
  it('around-self is the 8-tile ring', () => {
    const ring = shapeTiles(dims, 'self', caster, caster);
    expect(ring).toHaveLength(8);
    expect(has(ring, 5, 4)).toBe(false);
    expect(ring.every((t) => manhattan(t, caster) <= 2 && manhattan(t, caster) >= 1)).toBe(true);
  });
});
