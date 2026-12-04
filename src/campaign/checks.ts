/**
 * THE FIELD AND BATTLE-MAP CHECKS (Phase 4d; playtest notes 16, 17, 23, 25, 28, 37, 38). Pure functions over a compiled campaign: no Phaser, no file
 * reading, so validate-content, the tests and QA all run the same code. Each returns the problems it found and the exceptions it allowed, and every
 * allowed exception names the decision that allows it.
 *
 *   walk-on        every world-map location starts by walking onto it, never by pressing a button beside it (notes 17, 28)
 *   hides-hero     no solid art stands over a square the party can walk on, where it could hide the hero (note 16)
 *   exits          every arrival in Ishetar from the world map lands at the gate the party left by (note 38)
 *   terrain-port   each ported battle map's open, difficult and blocked squares match the original's grid (note 37)
 *   reachability   every hero start can walk to every enemy start (note 37)
 *   starting-gap   no enemy can reach and hit a hero on its first turn, unless the fight is an ambush (note 23)
 *   portraits      dialogue only points at approved portraits (notes 9, 25; D-193, D-198, D-202)
 *   checkpoints    the dev scene select's data is true to the content (note 39)
 *
 * PHASE 5: some checks fail on today's Chapter 1 content, which Phase 5 rebuilds. The runner reports those with a "Phase 5" marker and does not block
 * on them (`PHASE5_PENDING`); at the end of Phase 5 that set is emptied and they gate like the rest.
 */
import type { ArtCatalog } from './schema';
import type { Campaign, EncounterDef, MapDef, MonsterDef, Point, StoryAction, StoryEvent, Trigger } from './types';

export type CheckName = 'walk-on' | 'hides-hero' | 'exits' | 'terrain-port' | 'reachability' | 'starting-gap' | 'portraits' | 'checkpoints';

export interface Finding {
  check: CheckName;
  /** Where: a map, an encounter, an event, a file. */
  where: string;
  message: string;
  /** For an allowed exception: the decision (or note) that allows it. */
  decision?: string;
}

export interface CheckResult {
  check: CheckName;
  title: string;
  problems: Finding[];
  /** Exceptions the check let through, each naming the decision that allows it. */
  allowed: Finding[];
}

/** The checks that still fail on today's Chapter 1 content and wait for Phase 5's rebuild: reported with a Phase 5 marker, not blocking. */
export const PHASE5_PENDING: ReadonlySet<CheckName> = new Set<CheckName>();

/** The maps Chapter 1 plays on, which the field checks cover (later chapters' maps are drafts nothing can reach, note 39). */
export const CHAPTER_1_MAPS = ['world-map', 'ishetar-town'] as const;

/** The maps the hides-hero check covers: Chapter 1's, and the Chapter 2 maps with tall art the party walks past (Vegepygmy Village's huts, caps and wagon). */
export const HIDES_HERO_MAPS = [...CHAPTER_1_MAPS, 'vegepygmy-village', 'great-pike'] as const;

export const CHAPTER_1_BATTLES = ['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den', 'maple-tree'] as const;

/** Chapter 2's five fights: the ambush at the Great Pike, the three sites, and the release (fight 5, on the same map). */
export const CHAPTER_2_BATTLES = ['great-pike-ambush', 'helm-faced-pool', 'braided-spear', 'breached-hollow', 'great-pike-release'] as const;

/** The fights the reachability and starting-gap checks cover. */
export const CHECKED_BATTLES: readonly string[] = [...CHAPTER_1_BATTLES, ...CHAPTER_2_BATTLES];

/** The fights written as ambushes, each with the decision that allows it (`ambush: true` in the encounter file). */
export const AMBUSH_DECISIONS: Readonly<Record<string, string>> = {
  'maple-tree': 'D-203 (the maple is an ambush by design: the wisps ring the ritual)',
  'great-pike-ambush': 'D-293, D-295, D-320 (fight 1 is an undead ambush: the map is approved with the party at the bottom and the enemies at the top, and a few may reach a hero on the first turn)',
  'great-pike-release': "D-339 (fight 5's devils spawn in round the edges of the bottom third, as the maple fight's do, and charge)",
  'hellhound-den': 'D-236 (the den is small by design, as in the original: the pack may reach the party on its first turn; the starting gap is a design goal, not a hard rule)',
};

/** The gate pairs: where a party leaves a town for the world map, and the gate it must come back by (note 38). In Chapter 1, the north gate. */
export interface ExitPair {
  world: string;
  town: string;
  gate: string;
}
export const EXIT_PAIRS: readonly ExitPair[] = [{ world: 'world-map', town: 'ishetar-town', gate: 'north-gate' }];

const result = (check: CheckName, title: string): CheckResult => ({ check, title, problems: [], allowed: [] });

// ---------------------------------------------------------------------------------------------
// shared helpers
// ---------------------------------------------------------------------------------------------

const triggersOf = (ev: StoryEvent): Trigger[] => ev.triggers;

/** Every action in a list, depth first (the branches of `ask` and `if` included). */
export function* walkActions(actions: StoryAction[]): Generator<StoryAction> {
  for (const a of actions) {
    yield a;
    if (a.do === 'ask') for (const c of a.choices) yield* walkActions(c.then);
    else if (a.do === 'if') {
      yield* walkActions(a.then);
      if (a.else) yield* walkActions(a.else);
    }
  }
}

/** The actions of an event plus those of every event it `run`s. */
function* allActions(c: Campaign, ev: StoryEvent, seen = new Set<string>()): Generator<StoryAction> {
  if (seen.has(ev.id)) return;
  seen.add(ev.id);
  for (const a of walkActions(ev.actions)) {
    yield a;
    if (a.do === 'run') {
      const next = c.events.find((e) => e.id === a.event);
      if (next) yield* allActions(c, next, seen);
    }
  }
}

const costOf = (c: Campaign, moveType: string, kind: string): number => c.movement.cost[moveType]?.[kind] ?? Infinity;
const kindAt = (c: Campaign, tiles: string[][], x: number, y: number): string | undefined => c.terrain[tiles[y]?.[x]]?.kind;
const enterable = (c: Campaign, moveType: string, tiles: string[][], x: number, y: number): boolean => {
  const k = kindAt(c, tiles, x, y);
  return k !== undefined && Number.isFinite(costOf(c, moveType, k));
};

/** Squares a unit can end a move on with `budget` Move, from `from`: Dijkstra over movement cost. `blocked` squares can't be entered at all. */
function reachCells(c: Campaign, tiles: string[][], moveType: string, from: Point, budget: number, blocked: Set<string>): Map<string, number> {
  const best = new Map<string, number>([[`${from.x},${from.y}`, 0]]);
  const frontier: { x: number; y: number; cost: number }[] = [{ ...from, cost: 0 }];
  while (frontier.length) {
    frontier.sort((a, b) => a.cost - b.cost);
    const cur = frontier.shift()!;
    if (cur.cost > (best.get(`${cur.x},${cur.y}`) ?? Infinity)) continue;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = cur.x + dx;
      const ny = cur.y + dy;
      const k = `${nx},${ny}`;
      if (blocked.has(k)) continue;
      const kind = kindAt(c, tiles, nx, ny);
      if (kind === undefined) continue;
      const step = costOf(c, moveType, kind);
      if (!Number.isFinite(step)) continue;
      const total = cur.cost + step;
      if (total <= budget && total < (best.get(k) ?? Infinity)) {
        best.set(k, total);
        frontier.push({ x: nx, y: ny, cost: total });
      }
    }
  }
  return best;
}

const manhattan = (a: Point, b: Point): number => Math.abs(a.x - b.x) + Math.abs(a.y - b.y);

// ---------------------------------------------------------------------------------------------
// 1. walk-on (notes 17, 28)
// ---------------------------------------------------------------------------------------------

/**
 * On a world map ("overland"), the only trigger that starts a place is `enter`, on one of the map's locations. A `step` onto a square beside the art, or
 * `interact` and `approach` on an entity (a button, or standing next to it), is the behaviour the user rejected. Battle triggers and `enterMap` are fine.
 */
export function checkWalkOn(c: Campaign, maps: readonly string[] = CHAPTER_1_MAPS): CheckResult {
  const r = result('walk-on', 'World-map places are walked onto, not pressed');
  const overland = new Set(Object.values(c.maps).filter((m) => m.kind === 'overland' && maps.includes(m.id)).map((m) => m.id));
  for (const ev of c.events)
    for (const t of triggersOf(ev)) {
      if ((t.on === 'interact' || t.on === 'approach' || t.on === 'step') && overland.has(t.map))
        r.problems.push({ check: r.check, where: `${ev.id} on ${t.map}`, message: `starts from a ${t.on}${'entity' in t ? ` on "${t.entity}"` : ''} trigger; make it a location the party walks onto (an "enter" trigger)` });
    }
  return r;
}

// ---------------------------------------------------------------------------------------------
// 2. hides-hero (note 16)
// ---------------------------------------------------------------------------------------------

/**
 * An object's art is drawn from the bottom of its square, y-sorted with the hero. Art taller than one square reaches up over the squares above; if the
 * party can stand on one of those, the art draws over the hero there and hides them. Art that isn't solid, or that stands on a location, draws under the
 * hero and is fine. Art as wide as several squares ties with the hero on its own row, and the hero wins a tie, so only the rows above count.
 */
export function checkHidesHero(c: Campaign, catalog: Pick<ArtCatalog, 'objects'>, opts: { kinds?: MapDef['kind'][]; maps?: readonly string[] } = {}): CheckResult {
  const r = result('hides-hero', 'No art can hide the hero');
  const TILE = 24;
  const kinds = opts.kinds ?? ['overland', 'hub'];
  for (const m of Object.values(c.maps)) {
    if (!kinds.includes(m.kind) || !(opts.maps ?? HIDES_HERO_MAPS).includes(m.id)) continue;
    // A square is walkable if it is in any state of the map (patches change tiles) and nothing solid stands on it.
    const states = [m.tiles, ...m.patches.map((p) => {
      const g = m.tiles.map((row) => [...row]);
      p.tiles.forEach((row, dy) => row.forEach((t, dx) => (g[p.at.y + dy][p.at.x + dx] = t)));
      return g;
    })];
    const inLocation = (x: number, y: number) => m.locations.some((l) => x >= l.at.x && x < l.at.x + l.w && y >= l.at.y && y < l.at.y + l.h);
    const solidAt = (x: number, y: number, own?: { solid: boolean; at: Point; footprint?: { dx: number; dy: number }[] }) =>
      m.entities.some((e) => e.solid && !e.when && e.at.x === x && e.at.y === y) ||
      // a footprint blocks while its entity is shown: always, if the entity has no condition, and for the entity's own overhang check
      m.entities.some((e) => e.solid && (!e.when || e === own) && !!e.footprint?.some((f) => e.at.x + f.dx === x && e.at.y + f.dy === y));
    const walkable = (x: number, y: number, own?: Parameters<typeof solidAt>[2]) => x >= 0 && y >= 0 && y < m.height && x < m.width && !solidAt(x, y, own) && (inLocation(x, y) || states.some((g) => enterable(c, c.movement.fieldMoveType, g, x, y)));
    for (const e of m.entities) {
      if (e.kind !== 'object' || !e.solid || inLocation(e.at.x, e.at.y)) continue;
      const art = catalog.objects[e.art];
      if (!art) continue;
      const left = Math.floor((e.at.x * TILE + TILE / 2 - art.width / 2) / TILE);
      const right = Math.ceil((e.at.x * TILE + TILE / 2 + art.width / 2) / TILE) - 1;
      const top = Math.floor(((e.at.y + 1) * TILE - art.height) / TILE);
      for (let y = top; y < e.at.y; y++)
        for (let x = left; x <= right; x++)
          if (walkable(x, y, e)) r.problems.push({ check: r.check, where: `${m.id} entity ${e.id}`, message: `${e.art} (${art.width}x${art.height}) draws over ${x},${y}, which the party can walk on: it would hide the hero there (block the square, or draw the art under the hero)` });
    }
  }
  return r;
}

// ---------------------------------------------------------------------------------------------
// 3. exits in pairs (note 38)
// ---------------------------------------------------------------------------------------------

/** The maps an event can start on: its own trigger maps, or for a battle trigger, the maps whose events start that battle. */
function originMaps(c: Campaign, ev: StoryEvent, cache = new Map<string, Set<string>>(), depth = 0): Set<string> {
  const hit = cache.get(ev.id);
  if (hit) return hit;
  const out = new Set<string>();
  cache.set(ev.id, out);
  for (const t of ev.triggers) {
    if ('map' in t) out.add(t.map);
    else if (t.on === 'victory' || t.on === 'victoryScene' || t.on === 'defeat') {
      if (depth > 4) continue;
      for (const starter of c.events)
        for (const a of allActions(c, starter))
          if (a.do === 'startBattle' && a.encounter === t.encounter) for (const m of originMaps(c, starter, cache, depth + 1)) out.add(m);
    }
  }
  return out;
}

/**
 * Every warp into a town from an event that began on the paired world map must land on the gate spot the party left by. A defeat isn't an arrival by gate
 * (the party wakes at the manifest's defeat spot, D-050), so `defeat` events are left out. The way out must also be at that gate.
 */
export function checkExitsInPairs(c: Campaign, pairs: readonly ExitPair[] = EXIT_PAIRS): CheckResult {
  const r = result('exits', 'Exits come in pairs');
  const cache = new Map<string, Set<string>>();
  for (const p of pairs) {
    const gate = c.maps[p.town]?.spots[p.gate];
    if (!gate) {
      r.problems.push({ check: r.check, where: p.town, message: `no spot "${p.gate}" on ${p.town}` });
      continue;
    }
    for (const ev of c.events) {
      if (ev.triggers.every((t) => t.on === 'defeat')) continue;
      const fromWorld = originMaps(c, ev, cache).has(p.world);
      for (const a of allActions(c, ev)) {
        if (a.do !== 'warp') continue;
        if (fromWorld && a.map === p.town && a.spot !== p.gate)
          r.problems.push({ check: r.check, where: ev.id, message: `arrives in ${p.town} at ${a.spot ? `"${a.spot}"` : `${a.at?.x},${a.at?.y}`} from ${p.world}; it must land at "${p.gate}", the gate the party left by (note 38)` });
        // The way out: a warp from the town to the world map is made at the gate (a step trigger within 4 squares of it).
        if (a.map === p.world && ev.triggers.some((t) => t.on === 'step' && t.map === p.town)) {
          const tiles = ev.triggers.flatMap((t) => (t.on === 'step' && t.map === p.town ? t.tiles : []));
          if (!tiles.some((t) => manhattan(t, gate) <= 4)) r.problems.push({ check: r.check, where: ev.id, message: `leaves ${p.town} for ${p.world} away from "${p.gate}"; the way out and the way back must be the same gate` });
        }
      }
    }
  }
  return r;
}

// ---------------------------------------------------------------------------------------------
// 4. terrain port (note 37)
// ---------------------------------------------------------------------------------------------

/** One of the original's battle grids (tools/original-ref/grids/*.json): terrain[y][x] is 0 open, 1 difficult, 2 blocked. */
export interface RefGrid {
  gridWidth: number;
  gridHeight: number;
  terrain: number[][];
}

export interface PortSpec {
  ref: string;
  width: number;
  height: number;
  /** Our cell -> the original's cell, or null where the map is new. */
  cell: (x: number, y: number) => Point | null;
  /** The window itself deviates from the original's grid in a documented way (the den's two new rows, the shrine's rearranged columns): listed as allowed, with its decision. */
  deviation?: string;
  /** Cells that needn't match (new ground, or one cell that differs), each with the decision that allows it. They are reported as allowed. */
  allowed: { when: (x: number, y: number) => boolean; why: string }[];
}

const SHRINE_COLS = [...Array(7).keys(), 16, 17, 18, 19, 20, 7, 8, 9, 10, 11, 12, 13, 14, 15, 21, 22, 23];

/**
 * Each Chapter 1 battle's window onto the original's grid, as tools/art-tiles/battlemaps.py records it (D-203). Change one only with a decision.
 */
export const TERRAIN_PORTS: Readonly<Record<string, PortSpec>> = {
  'south-gate': {
    ref: 'south_gate', width: 21, height: 26,
    cell: (x, y) => (y >= 15 ? { x: x + 5, y: y + 5 } : null),
    allowed: [{ when: (_x, y) => y < 15, why: "D-203, notes 11 and 12: the gate's new top rows (the town wall, one gate and two towers; the original's streets and houses are cut)" }],
  },
  'ogre-toll': { ref: 'hunting_paths', width: 20, height: 24, cell: (x, y) => ({ x: x + 6, y: y + 7 }), allowed: [] },
  'oracles-shrine': {
    ref: 'quetzi_shrine', width: 24, height: 16, cell: (x, y) => ({ x: SHRINE_COLS[x], y }), allowed: [],
    deviation: "D-203, note 23: the shrine's columns are rearranged so the shrine stands on the far side (every row is the original's row)",
  },
  'hellhound-den': {
    ref: 'hellhound_cave', width: 16, height: 18, cell: (x, y) => ({ x, y: y <= 9 ? y : y <= 11 ? 10 : y - 2 }), allowed: [],
    deviation: "D-203, note 33: the den is 16x18, two new rows like the original's row 10",
  },
  'maple-tree': {
    ref: 'maple_tree', width: 24, height: 16, cell: (x, y) => ({ x, y }),
    allowed: [{ when: (x, y) => x === 22 && y === 0, why: "D-203, note 37: the maple's cell (22,0), an open cell no one can reach inside the crown, drawn as crown" }],
  },
};

const CLASS_NAME = ['open', 'difficult', 'blocked'] as const;

/** Each Chapter 1 battle map's open, difficult and blocked squares against the original's grid, through the window it records; exceptions name their decision. */
export function checkTerrainPort(c: Campaign, refs: Record<string, RefGrid>, ports: Readonly<Record<string, PortSpec>> = TERRAIN_PORTS): CheckResult {
  const r = result('terrain-port', "Battle maps match the original's terrain");
  // Ground movement decides the class: a square no one on foot can enter is blocked (flyers cross it, like the maple's crown), one that costs more than 1 is difficult.
  const foot = c.movement.fieldMoveType;
  const classOf = (e: EncounterDef, x: number, y: number): 0 | 1 | 2 => {
    const k = kindAt(c, e.tiles, x, y);
    const cost = k === undefined ? Infinity : costOf(c, foot, k);
    return !Number.isFinite(cost) ? 2 : cost > 1 ? 1 : 0;
  };
  for (const [id, spec] of Object.entries(ports)) {
    const e = c.encounters[id];
    const ref = refs[spec.ref];
    if (!e) {
      r.problems.push({ check: r.check, where: id, message: 'no such encounter' });
      continue;
    }
    if (!ref) {
      r.problems.push({ check: r.check, where: id, message: `the original's grid "${spec.ref}" is missing (tools/original-ref/grids/)` });
      continue;
    }
    if (e.width !== spec.width || e.height !== spec.height) {
      r.problems.push({ check: r.check, where: id, message: `is ${e.width}x${e.height}; its recorded window is ${spec.width}x${spec.height}` });
      continue;
    }
    let differ = 0;
    const excused = new Map<string, number>();
    for (let y = 0; y < e.height; y++)
      for (let x = 0; x < e.width; x++) {
        const o = spec.cell(x, y);
        const ours = classOf(e, x, y);
        const theirs = o ? ref.terrain[o.y]?.[o.x] : undefined;
        if (theirs !== undefined && theirs === ours) continue;
        const ex = spec.allowed.find((a) => a.when(x, y));
        if (ex) {
          excused.set(ex.why, (excused.get(ex.why) ?? 0) + 1);
          continue;
        }
        if (++differ <= 6) r.problems.push({ check: r.check, where: id, message: `${x},${y} is ${CLASS_NAME[ours]}; the original's ${o ? `${o.x},${o.y}` : 'cell'} is ${theirs === undefined ? 'not there' : CLASS_NAME[theirs]}` });
      }
    if (differ > 6) r.problems.push({ check: r.check, where: id, message: `...and ${differ - 6} more squares differ` });
    if (spec.deviation) r.allowed.push({ check: r.check, where: id, message: 'the window deviates from the original', decision: spec.deviation });
    for (const [why, n] of excused) r.allowed.push({ check: r.check, where: id, message: `${n} square${n === 1 ? ' is' : 's are'} new or differ`, decision: why });
  }
  return r;
}

// ---------------------------------------------------------------------------------------------
// 5 and 6. reachability and starting gap (notes 23, 37)
// ---------------------------------------------------------------------------------------------

/** How far from itself a monster can hit: its longest hostile ability, counting the spread of an area round its target. */
export function monsterReach(c: Campaign, m: MonsterDef): number {
  let best = 0;
  for (const id of m.abilities) {
    const a = c.abilities[id];
    if (!a || (a.verb !== 'damage' && a.verb !== 'debuff')) continue;
    const reach =
      a.shape === 'single' ? a.range :
      a.shape === 'cross' ? a.range + 1 :
      a.range + 2; // a square reaches two squares past the aim, counting corners
    best = Math.max(best, reach);
  }
  return best;
}

const partyHeroes = (c: Campaign, e: EncounterDef): string[] => (e.party ?? c.manifest.start.party).map((p) => p.hero);

/** Every hero start can walk, on ground movement, to a square next to every enemy start (or within 2 of one standing where no one walks: a flyer over the trees). */
export function checkReachability(c: Campaign, ids: readonly string[] = CHECKED_BATTLES): CheckResult {
  const r = result('reachability', 'Every hero can walk to every enemy');
  for (const id of ids) {
    const e = c.encounters[id];
    if (!e) continue;
    const props = new Set((e.props ?? []).map((p) => `${p.x},${p.y}`));
    const moveTypes = [...new Set(partyHeroes(c, e).map((h) => c.heroes[h]?.moveType).filter((t): t is string => !!t && t !== 'flying'))];
    for (const mt of moveTypes.length ? moveTypes : [c.movement.fieldMoveType]) {
      for (const h of e.heroStarts) {
        const far = reachCells(c, e.tiles, mt, h, Infinity, props);
        for (const en of e.enemies) {
          const here = enterable(c, mt, e.tiles, en.x, en.y);
          const near = [...far.keys()].some((k) => {
            const [x, y] = k.split(',').map(Number);
            return manhattan({ x, y }, en) <= (here ? 1 : 2);
          });
          if (!near) r.problems.push({ check: r.check, where: id, message: `a ${mt} hero at ${h.x},${h.y} can't get ${here ? 'next to' : 'within 2 of'} the ${en.monster} at ${en.x},${en.y}` });
        }
      }
    }
  }
  return r;
}

/**
 * No enemy can reach and hit a hero on its first turn: move (the base Move, on its own movement type, round the heroes and props) then its longest reach.
 * An encounter with `ambush: true` is exempt, and the exception is allowed only with a decision named in AMBUSH_DECISIONS. The check is stricter than the AI
 * (an enemy beyond 5 + round squares holds, D-196): it asks whether the enemy could, not whether it would.
 */
export function checkStartingGap(c: Campaign, ids: readonly string[] = CHECKED_BATTLES, ambushDecisions: Readonly<Record<string, string>> = AMBUSH_DECISIONS): CheckResult {
  const r = result('starting-gap', 'No enemy can hit a hero on its first turn');
  for (const id of ids) {
    const e = c.encounters[id];
    if (!e) continue;
    const blockers = new Set([...e.heroStarts.map((p) => `${p.x},${p.y}`), ...(e.props ?? []).map((p) => `${p.x},${p.y}`)]);
    const occupied = new Set([...blockers, ...e.enemies.map((en) => `${en.x},${en.y}`)]);
    const findings: Finding[] = [];
    for (const en of e.enemies) {
      const m = c.monsters[en.monster];
      if (!m) continue;
      const reach = monsterReach(c, m);
      const cells = reachCells(c, e.tiles, m.moveType, en, c.movement.baseMove, blockers);
      let nearest = Infinity;
      for (const [k] of cells) {
        if (k !== `${en.x},${en.y}` && occupied.has(k)) continue;
        const [x, y] = k.split(',').map(Number);
        for (const h of e.heroStarts) nearest = Math.min(nearest, manhattan({ x, y }, h));
      }
      if (nearest <= reach) findings.push({ check: r.check, where: id, message: `the ${en.monster} at ${en.x},${en.y} can reach a hero on its first turn (after its move it is ${nearest} away; its reach is ${reach})` });
    }
    if (e.ambush) {
      const decision = ambushDecisions[id];
      if (!decision) r.problems.push({ check: r.check, where: id, message: 'is marked ambush: true with no decision recorded for it (add it to AMBUSH_DECISIONS)' });
      else for (const f of findings) r.allowed.push({ ...f, decision });
      if (decision && !findings.length) r.allowed.push({ check: r.check, where: id, message: 'is marked an ambush, though no enemy can reach a hero first turn', decision });
    } else r.problems.push(...findings);
  }
  return r;
}

// ---------------------------------------------------------------------------------------------
// 7. portraits (notes 9, 25)
// ---------------------------------------------------------------------------------------------

/**
 * Dialogue shows only approved portraits (D-193, D-198, D-202). The engine drops any other (src/engine/story/lines.ts), so a stand-in can never show; this
 * fails on content that still points at one by name (a line's `portrait`), and lists the speakers whose own art has an unapproved portrait as allowed
 * exceptions: they speak with none.
 */
export function checkPortraits(c: Campaign, catalog: Pick<ArtCatalog, 'characters'>): CheckResult {
  const r = result('portraits', 'Only approved portraits are shown');
  const approved = c.approvedPortraits;
  if (!approved) {
    r.problems.push({ check: r.check, where: 'approved-portraits.json', message: 'is missing: without it every portrait in the art pack can show' });
    return r;
  }
  for (const a of approved) if (!catalog.characters[a]?.portrait) r.problems.push({ check: r.check, where: 'approved-portraits.json', message: `"${a}" has no portrait in the art pack` });
  const lineSets: { where: string; lines: { speaker?: string; portrait?: string }[] }[] = [];
  for (const d of Object.values(c.dialogue)) lineSets.push({ where: `dialogue ${d.id}`, lines: d.lines });
  for (const il of Object.values(c.illustrations)) lineSets.push({ where: `illustration ${il.id}`, lines: il.narration });
  for (const ev of c.events) {
    const inline: { speaker?: string; portrait?: string }[] = [];
    for (const a of walkActions(ev.actions)) {
      if (a.do === 'say' && a.lines) inline.push(...a.lines);
      if (a.do === 'ask') inline.push(a.line);
    }
    if (inline.length) lineSets.push({ where: `event ${ev.id}`, lines: inline });
  }
  const silent = new Set<string>();
  for (const s of lineSets)
    for (const l of s.lines) {
      if (l.portrait && !approved.includes(l.portrait)) r.problems.push({ check: r.check, where: s.where, message: `a line shows the portrait "${l.portrait}", which is not approved` });
      if (!l.speaker) continue;
      const npc = c.npcs[l.speaker];
      const art = npc ? npc.portrait : c.heroes[l.speaker]?.art;
      if (art && catalog.characters[art]?.portrait && !approved.includes(art)) silent.add(l.speaker);
    }
  for (const s of [...silent].sort()) r.allowed.push({ check: r.check, where: `speaker ${s}`, message: 'speaks with no portrait (its art has one that is not approved)', decision: 'D-193, D-198, D-202' });
  return r;
}

// ---------------------------------------------------------------------------------------------
// 8. dev checkpoints (note 39)
// ---------------------------------------------------------------------------------------------

/** The dev scene select's data is true to the content: every flag is one the story sets, and a battle's level is its encounter file's party level. */
export function checkDevCheckpoints(c: Campaign): CheckResult {
  const r = result('checkpoints', 'Dev checkpoints match the content');
  const known = new Set<string>(Object.keys(c.manifest.start.flags ?? {}));
  for (const ev of c.events) for (const a of allActions(c, ev)) if (a.do === 'setFlag') known.add(a.flag);
  for (const d of c.devCheckpoints ?? []) {
    for (const f of d.flags) if (!known.has(f)) r.problems.push({ check: r.check, where: d.id, message: `sets the flag "${f}", which no event sets` });
    if (d.encounter) {
      const e = c.encounters[d.encounter];
      const levels = new Set((e?.party ?? []).filter((p) => p.hero !== d.guest).map((p) => p.level)); // the guest's seat is capped by his own table
      if (levels.size === 1 && !levels.has(d.level)) r.problems.push({ check: r.check, where: d.id, message: `starts ${d.encounter} at level ${d.level}; the encounter file's party is level ${[...levels][0]}` });
      if (levels.size > 1) r.problems.push({ check: r.check, where: d.id, message: `${d.encounter}'s party has mixed levels; a checkpoint can't match it` });
    }
  }
  return r;
}

// ---------------------------------------------------------------------------------------------
// the lot
// ---------------------------------------------------------------------------------------------

export interface CheckInput {
  catalog: ArtCatalog;
  /** The original's grids by file name (without .json). Absent: the terrain-port check is skipped. */
  refs?: Record<string, RefGrid>;
}

/** The campaigns these checks are configured for (their maps, battles, gates and ambushes are named above). Others, like the test slice, aren't subject to them. */
export const CHECKED_CAMPAIGNS: readonly string[] = ['ishetar'];

export function runChecks(c: Campaign, input: CheckInput): CheckResult[] {
  if (!CHECKED_CAMPAIGNS.includes(c.id)) return [];
  const out = [checkWalkOn(c), checkHidesHero(c, input.catalog), checkExitsInPairs(c)];
  if (input.refs) out.push(checkTerrainPort(c, input.refs));
  out.push(checkReachability(c), checkStartingGap(c), checkPortraits(c, input.catalog), checkDevCheckpoints(c));
  return out;
}
