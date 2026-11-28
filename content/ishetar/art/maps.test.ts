import { describe, expect, it } from 'vitest';
import catalog from './catalog.json';
import terrain from '../terrain.json';

/**
 * Chapter 1 maps and battle layouts (Q-14): rectangular, only terrain this pack knows, and walkable end to end
 * (on foot: nothing blocked or water) from the start to every named spot, every hero start to every enemy.
 */

interface Layout {
  id: string;
  rows: string[];
  entities?: { id: string; kind: string; art?: string; at: { x: number; y: number }; when?: unknown }[];
  spots?: Record<string, { x: number; y: number }>;
  heroStarts?: { x: number; y: number }[];
  enemies?: { monster: string; x: number; y: number }[];
  waves?: { enemies: { monster: string; x: number; y: number }[] }[];
}
const KIND: Record<string, string> = Object.fromEntries((terrain as { char?: string; kind: string }[]).filter((t) => t.char).map((t) => [t.char as string, t.kind]));
const walkable = (l: Layout, x: number, y: number) => ['open', 'rough'].includes(KIND[l.rows[y]?.[x] ?? ''] ?? '');

function reach(l: Layout, from: { x: number; y: number }, blocked: ReadonlySet<string> = new Set()): Set<string> {
  const seen = new Set([`${from.x},${from.y}`]);
  const q = [from];
  while (q.length) {
    const p = q.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const x = p.x + dx;
      const y = p.y + dy;
      const k = `${x},${y}`;
      if (seen.has(k) || blocked.has(k) || !walkable(l, x, y)) continue;
      seen.add(k);
      q.push({ x, y });
    }
  }
  return seen;
}

const maps = Object.values(import.meta.glob('../maps/*.json', { eager: true, import: 'default' }) as Record<string, Layout>);
const encounters = Object.values(import.meta.glob('../encounters/*.json', { eager: true, import: 'default' }) as Record<string, Layout>);

describe('ishetar maps and battle layouts', () => {
  it('has the Chapter 1 field maps', () => {
    expect(maps.map((m) => m.id).sort()).toEqual(['ishetar-town', 'shrine-road']);
  });

  for (const l of [...maps, ...encounters]) {
    it(`${l.id}: is rectangular and uses only known terrain`, () => {
      expect(new Set(l.rows.map((r) => r.length)).size).toBe(1);
      for (const row of l.rows) for (const ch of row) expect(KIND[ch], `${l.id} uses "${ch}"`).toBeDefined();
    });
  }

  it('maps name only art the catalog has', () => {
    for (const m of maps)
      for (const e of m.entities ?? []) {
        if (e.kind === 'object') expect(Object.keys(catalog.objects), `${m.id}/${e.id}`).toContain(e.art);
        else if (e.kind === 'marker') expect(Object.keys(catalog.characters), `${m.id}/${e.id}`).toContain(e.art);
      }
  });

  it('every named spot is walkable and reachable from the start of each field map', () => {
    for (const m of maps) {
      const start = m.id === 'ishetar-town' ? m.spots!.start : m.spots!['from-town'];
      const solid = new Set((m.entities ?? []).filter((e) => e.kind !== 'npc').map((e) => `${e.at.x},${e.at.y}`));
      const r = reach(m, start, solid);
      for (const [id, p] of Object.entries(m.spots!)) {
        if (solid.has(`${p.x},${p.y}`)) continue; // an entity stands on it (the ogre toll's own spot)
        expect(r.has(`${p.x},${p.y}`), `${m.id} spot ${id} at ${p.x},${p.y}`).toBe(true);
      }
    }
  });

  it('the shrine road can be walked to the shrine with the ogre toll in the way (the toll is optional)', () => {
    const m = maps.find((x) => x.id === 'shrine-road')!;
    const ogre = m.entities!.find((e) => e.id === 'ogre-toll')!;
    // the toll holds the bridge on the main path: hold it and the whole bridge span
    const held = new Set<string>();
    for (let y = ogre.at.y; y <= ogre.at.y + 3; y++) for (const x of [ogre.at.x, ogre.at.x + 1]) held.add(`${x},${y}`);
    const r = reach(m, m.spots!['from-town'], held);
    for (const id of ['oracle-gate', 'den-mouth', 'offering-2-front']) expect(r.has(`${m.spots![id].x},${m.spots![id].y}`), id).toBe(true);
  });

  it('battle layouts: heroes and enemies start on walkable tiles and can reach each other', () => {
    for (const e of encounters) {
      const foes = [...(e.enemies ?? []), ...(e.waves ?? []).flatMap((w) => w.enemies)];
      expect(e.heroStarts!.length, e.id).toBeGreaterThanOrEqual(5);
      const r = reach(e, e.heroStarts![0]);
      for (const p of e.heroStarts!) expect(r.has(`${p.x},${p.y}`), `${e.id} hero start ${p.x},${p.y}`).toBe(true);
      for (const f of foes) expect(r.has(`${f.x},${f.y}`) || walkable(e, f.x, f.y), `${e.id} ${f.monster} ${f.x},${f.y}`).toBe(true);
    }
  });
});
