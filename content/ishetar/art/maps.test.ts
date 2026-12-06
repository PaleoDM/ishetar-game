import { describe, expect, it } from 'vitest';
import catalog from './catalog.json';
import terrain from '../terrain.json';
import monsters from '../monsters.json';

/**
 * Chapter 1 maps and battle layouts (Q-14): rectangular, only terrain this pack knows, and walkable end to end
 * (on foot: nothing blocked or water) from the start to every named spot, every hero start to every enemy.
 */

interface Layout {
  id: string;
  rows: string[];
  legend?: Record<string, string>;
  entities?: { id: string; kind: string; art?: string; at: { x: number; y: number }; when?: unknown }[];
  spots?: Record<string, { x: number; y: number }>;
  patches?: { at: { x: number; y: number }; rows: string[] }[];
  heroStarts?: { x: number; y: number }[];
  enemies?: { monster: string; x: number; y: number }[];
  waves?: { enemies: { monster: string; x: number; y: number }[] }[];
}
const KIND: Record<string, string> = Object.fromEntries((terrain as { char?: string; kind: string }[]).filter((t) => t.char).map((t) => [t.char as string, t.kind]));
const KIND_OF_ID: Record<string, string> = Object.fromEntries((terrain as { id: string; kind: string }[]).map((t) => [t.id, t.kind]));
/** A cell's terrain kind: the layout's own legend first (Q-36's battle maps name their terrain there), then terrain.json's chars. */
const kindAt = (l: Layout, ch: string): string | undefined => (l.legend?.[ch] ? KIND_OF_ID[l.legend[ch]] : KIND[ch]);
const walkable = (l: Layout, x: number, y: number) => ['open', 'rough'].includes(kindAt(l, l.rows[y]?.[x] ?? '') ?? '');
const FLIES = new Set((monsters as { id: string; moveType: string }[]).filter((m) => m.moveType === 'flying').map((m) => m.id));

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

/** The map with its story patches applied (a patch is the river turned to Water Walk: its `when` is a story beat, done by the end). */
const patched = (l: Layout): Layout => {
  const rows = l.rows.map((r) => r.split(''));
  for (const p of l.patches ?? []) p.rows.forEach((pr, dy) => [...pr].forEach((ch, dx) => (rows[p.at.y + dy][p.at.x + dx] = ch)));
  return { ...l, rows: rows.map((r) => r.join('')) };
};

const maps = Object.values(import.meta.glob('../maps/*.json', { eager: true, import: 'default' }) as Record<string, Layout>);
const encounters = Object.values(import.meta.glob('../encounters/*.json', { eager: true, import: 'default' }) as Record<string, Layout>);

describe('ishetar maps and battle layouts', () => {
  it('has the Chapter 1 to 10 field maps', () => {
    expect(maps.map((m) => m.id).sort()).toEqual(['anis-academy', 'coast-road', 'dungeon-room-1', 'dungeon-room-2', 'emberspost-canal', 'emberspost-palace', 'emberspost-road', 'firewatch-beach', 'firewatch-cellar', 'firewatch-fort', 'goldwarren', 'great-pike', 'ishetar-town', 'juggernaut-hull', 'lily-courtyard', 'lily-inside-manor', 'lily-left-outside', 'lily-right-outside', 'lily-shrine', 'logging-road', 'majilis-lobby', 'manor-harsk', 'myreshade', 'palace-passages', 'red-vale', 'restful-lily', 'shooting-star', 'shrine-road', 'siege-field', 'ttt-compound', 'vegepygmy-village', 'world-map']);
  });

  for (const l of [...maps, ...encounters]) {
    it(`${l.id}: is rectangular and uses only known terrain`, () => {
      expect(new Set(l.rows.map((r) => r.length)).size).toBe(1);
      for (const row of l.rows) for (const ch of row) expect(kindAt(l, ch), `${l.id} uses "${ch}"`).toBeDefined();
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
      const start = m.id === 'ishetar-town' ? m.spots!.start : m.id === 'red-vale' ? m.spots!['from-pass'] : m.id === 'vegepygmy-village' || m.id === 'great-pike' ? m.spots!['from-vale'] : m.spots!.start ?? m.spots!['from-town'];
      // story gates (a marker with a `when`) are open once their beat is done; the Red Vale's own test holds them shut
      const gated = m.id === 'world-map' || m.id === 'red-vale' || m.id === 'myreshade' || m.id === 'goldwarren' || m.id === 'lily-left-outside'; // the Lily's temple doors stand open in their last patch; the Myreshade's gates hold in their own test below; the mine's signs open one by one in Chapter 5's flow test
      const solid = new Set((m.entities ?? []).filter((e) => e.kind !== 'npc' && !(gated && e.when)).map((e) => `${e.at.x},${e.at.y}`));
      const r = reach(patched(m), start, solid);
      for (const [id, p] of Object.entries(m.spots!)) {
        if (solid.has(`${p.x},${p.y}`)) continue; // an entity stands on it (the ogre toll's own spot)
        expect(r.has(`${p.x},${p.y}`), `${m.id} spot ${id} at ${p.x},${p.y}`).toBe(true);
      }
    }
  });

  it('the world map funnels the party: the ogres hold the only way north, and the sealed places lie on the near side', () => {
    const m = maps.find((x) => x.id === 'world-map')!;
    const at = (id: string) => `${m.entities!.find((e) => e.id === id)!.at.x},${m.entities!.find((e) => e.id === id)!.at.y}`;
    const ogre = m.entities!.find((e) => e.id === 'ogre-toll')!;
    const solid = new Set((m.entities ?? []).filter((e) => e.kind !== 'npc').map((e) => `${e.at.x},${e.at.y}`));
    // the trail is one square wide where the ogres stand (their location is that square): hold it and the shrine and the Red Vale fork are out of reach; the den and the maple are not
    const neck = [`${ogre.at.x},${ogre.at.y}`];
    const held = reach(m, m.spots!['from-town'], new Set([...solid, ...neck]));
    const front = (x: number, y: number) => held.has(`${x},${y}`);
    expect(front(15, 21), 'den mouth tile').toBe(true);
    expect(front(12, 20), 'beside the maple').toBe(true);
    expect(front(5, 7), 'shrine front').toBe(false);
    expect(front(9, 1), 'Red Vale fork').toBe(false);
    // the neck is the only gap: with the ogres gone every place is reachable
    solid.delete(`${ogre.at.x},${ogre.at.y}`);
    const open = reach(m, m.spots!['from-town'], solid);
    for (const [x, y] of [[5, 7], [9, 1], [15, 21], [12, 20]]) expect(open.has(`${x},${y}`), `${x},${y}`).toBe(true);
    expect(at('quetzi-shrine')).toBe('5,6'); // one square of ruins on the coastal cliff, three squares south of where note 26 put it (note 50)
  });

  it('battle layouts: heroes and enemies start on walkable tiles and can reach each other', () => {
    for (const e of encounters) {
      const foes = [...(e.enemies ?? []), ...(e.waves ?? []).flatMap((w) => w.enemies)];
      expect(e.heroStarts!.length, e.id).toBeGreaterThanOrEqual(5);
      const r = reach(e, e.heroStarts![0]);
      for (const p of e.heroStarts!) expect(r.has(`${p.x},${p.y}`), `${e.id} hero start ${p.x},${p.y}`).toBe(true);
      // a flyer may start over ground only flyers cross (the Old Maple's wisps start in its crown, as in the original)
      const flyable = (f: { monster: string; x: number; y: number }) => FLIES.has(f.monster) && kindAt(e, e.rows[f.y][f.x]) === 'water';
      for (const f of foes) expect(r.has(`${f.x},${f.y}`) || walkable(e, f.x, f.y) || flyable(f), `${e.id} ${f.monster} ${f.x},${f.y}`).toBe(true);
    }
  });

  it('the Red Vale (Chapter 2, D-292, D-381): the bog blocks, the fords cross it, and every named spot is reached from the entry square', () => {
    const m = maps.find((x) => x.id === 'red-vale')!;
    expect(m.rows).toHaveLength(24);
    const solid = new Set((m.entities ?? []).map((e) => `${e.at.x},${e.at.y}`));
    const r = reach(m, m.spots!['from-pass'], solid);
    for (const [id, p] of Object.entries(m.spots!)) expect(r.has(`${p.x},${p.y}`), `spot ${id}`).toBe(true);
    // without the fords the north is out of reach (the party needs them)
    const noFords = new Set(m.rows.flatMap((row, y) => [...row].flatMap((ch, x) => (kindAt(m, ch) === 'open' && ch === 'x' ? [`${x},${y}`] : []))));
    const cut = reach(m, m.spots!['from-pass'], new Set([...solid, ...noFords]));
    expect(cut.has(`${m.spots!['pool-front'].x},${m.spots!['pool-front'].y}`)).toBe(false);
  });

  it('the Myreshade: the river needs Water Walk, and the satyrs hold the switchbacks until both camps are dealt with', () => {
    const m = maps.find((x) => x.id === 'myreshade')!;
    const ent = (id: string) => m.entities!.find((e) => e.id === id)!.at;
    const key = (p: { x: number; y: number }) => `${p.x},${p.y}`;
    const at = (id: string) => key(m.spots![id]);
    // without Water Walk the south bank is out of reach (the broken bridge has a gap)
    const dry = reach(m, m.spots!['from-town']);
    expect(dry.has(at('south-bank'))).toBe(false);
    // with it, the south bank opens, but the satyrs stand across the hillside road
    const wet = patched(m);
    const held = new Set([key(ent('satyrs-a')), key(ent('satyrs-b'))]);
    const shut = reach(wet, m.spots!['from-town'], held);
    expect(shut.has(at('south-bank'))).toBe(true);
    expect(shut.has(at('from-lily'))).toBe(false);
    // each camp alone still holds the road; with both gone it is open
    for (const one of ['satyrs-a', 'satyrs-b']) expect(reach(wet, m.spots!['from-town'], new Set([key(ent(one))])).has(at('from-lily')), one).toBe(false);
    expect(reach(wet, m.spots!['from-town']).has(at('from-lily'))).toBe(true);
  });
});
