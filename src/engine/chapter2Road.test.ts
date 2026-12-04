/**
 * CHAPTER 2, PIECE 8 (D-306, D-312 to D-314, D-292, D-318, D-381): Pinto in Ishetar, the road, the Red Vale Pass, the Red Vale map and the
 * stop that keeps the party in sight of the village until Sprigg has joined. Content driven through the real runner, no Phaser.
 */
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign, type MapDef } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { setArtCatalog } from './art';
import { newGameSession, replaceSession, session } from './session';
import { evalCondition } from './story/conditions';
import { StoryRunner, findEvent, type StoryHost } from './story/runner';

let c: Campaign;
const said: string[] = [];
const warps: string[] = [];
let answers: number[] = [];

const host = (): StoryHost => ({
  say: async (lines) => void said.push(...lines.map((l) => l.text)),
  ask: async (line, choices) => {
    said.push(`ask ${line.text} [${choices.join('/')}]`);
    return answers.shift() ?? 0;
  },
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async () => undefined,
  field: {
    moveEntity: async () => undefined,
    faceEntity: () => undefined,
    warp: async (map, x, y, f) => {
      warps.push(`${map} ${x},${y} ${f}`);
      session.position = { map, x, y, facing: f ?? 'down' };
    },
    startBattle: () => undefined,
    save: async () => undefined,
    openService: async () => undefined,
  },
});
const fire = (t: Parameters<StoryRunner['fire']>[0]) => new StoryRunner(host()).fire(t);
const spot = (map: string, id: string) => {
  const s = c.maps[map].spots[id];
  return `${map} ${s.x},${s.y} ${s.facing}`;
};
const COAST_PASS = { on: 'enter', map: 'world-map', location: 'red-vale' } as const;
const vale = (location: string) => ({ on: 'enter', map: 'red-vale', location }) as const;

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign!;
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files['art/catalog.json']));
});
beforeEach(() => {
  replaceSession(newGameSession(c));
  said.length = 0;
  warps.length = 0;
  answers = [];
});

/** The story flags Chapter 2's pieces share (docs/architecture.md, "Chapter 2's story flags"). The ids are stable: events, saves and checkpoints all name them. */
export const CHAPTER_2_FLAGS = {
  escortingPinto: 'escorting_pinto',
  villageVisited: 'village_visited',
  spriggJoined: 'guest_sprigg_joined',
  ambushWon: 'ambush_won',
  karethMet: 'kareth_met',
  shroudRecovered: 'shroud_recovered',
  edgeRecovered: 'edge_recovered',
  dawncatcherRecovered: 'dawncatcher_recovered',
  released: 'released',
  spriggGone: 'guest_sprigg_left',
} as const;

describe('the story flags', () => {
  it('Chapter 2 begun is the chapter itself, and the ids of the rest are stable', () => {
    expect(evalCondition({ chapterAtLeast: 2 }, { ...session, chapter: 2 })).toBe(true);
    expect(evalCondition({ chapterAtLeast: 2 }, { ...session, chapter: 1 })).toBe(false);
    expect(Object.values(CHAPTER_2_FLAGS)).toEqual(['escorting_pinto', 'village_visited', 'guest_sprigg_joined', 'ambush_won', 'kareth_met', 'shroud_recovered', 'edge_recovered', 'dawncatcher_recovered', 'released', 'guest_sprigg_left']);
  });
  it('the flags this piece sets are set by the events', () => {
    const set = new Set(c.events.flatMap((e) => JSON.stringify(e.actions).match(/"flag":"([a-z_]+)"/g) ?? []));
    expect(set.has('"flag":"escorting_pinto"')).toBe(true);
    expect(set.has('"flag":"village_visited"')).toBe(true);
  });
});

describe('Pinto in Ishetar (D-306)', () => {
  const town = () => c.maps['ishetar-town'];
  const shown = (id: string, s = session) => {
    const e = town().entities.find((x) => x.id === id)!;
    return !e.when || evalCondition(e.when, s);
  };

  it('stands north of the well, facing down, with his wagon, once the Chapter 2 card has played and until his Yes', () => {
    const pinto = town().entities.find((e) => e.id === 'pinto')!;
    const well = town().entities.find((e) => e.id === 'well')!;
    expect(pinto).toMatchObject({ kind: 'npc', npc: 'pinto', facing: 'down' });
    expect(pinto.at.x).toBe(well.at.x);
    expect(pinto.at.y).toBeLessThan(well.at.y);
    expect(town().entities.find((e) => e.id === 'pinto-wagon')?.art).toBe('pinto-wagon');
    for (const id of ['pinto', 'pinto-wagon']) {
      expect(shown(id, { ...session, chapter: 1 })).toBe(false);
      expect(shown(id, { ...session, chapter: 2 })).toBe(true);
      expect(shown(id, { ...session, chapter: 2, flags: { escorting_pinto: true } })).toBe(false);
    }
  });

  it('his talk is the log word for word, then Yes / No', async () => {
    session.chapter = 2;
    expect(await fire({ on: 'interact', map: 'ishetar-town', entity: 'pinto' })).toBe(true);
    expect(said).toEqual([
      'You must be the heroes Lady Rowena told me about!',
      "My wagon's the last round of supplies before winter, and if I don't make it, Vegepygmy Village won't get anything until Spring.",
      'ask Are you ready to head out? [Yes/No]',
    ]);
  });

  it('No does nothing and he can be asked again', async () => {
    session.chapter = 2;
    answers = [1];
    await fire({ on: 'interact', map: 'ishetar-town', entity: 'pinto' });
    expect(session.flags.escorting_pinto).toBeFalsy();
    expect(warps).toEqual([]);
    answers = [1];
    expect(await fire({ on: 'interact', map: 'ishetar-town', entity: 'pinto' })).toBe(true);
  });

  it('Yes sets escorting Pinto and lands the party on the coast where walking out of the gate lands it; he is gone from town', async () => {
    session.chapter = 2;
    answers = [0];
    await fire({ on: 'interact', map: 'ishetar-town', entity: 'pinto' });
    expect(session.flags.escorting_pinto).toBe(true);
    expect(warps).toEqual([spot('world-map', 'from-town')]);
    expect(shown('pinto')).toBe(false);
    expect(await fire({ on: 'interact', map: 'ishetar-town', entity: 'pinto' })).toBe(false);
  });

  it('does not talk before Chapter 2 has begun', async () => {
    expect(await fire({ on: 'interact', map: 'ishetar-town', entity: 'pinto' })).toBe(false);
  });
});

describe('the Red Vale Pass (D-312, D-313)', () => {
  it('turns the party back exactly as in Chapter 1 without escorting Pinto', async () => {
    await fire(COAST_PASS);
    expect(said).toEqual(["This pass leads to the Red Vale. It's much too dangerous!"]);
    expect(warps.at(-1)).toBe(spot('world-map', 'red-vale-back'));
    said.length = 0;
    await fire(COAST_PASS);
    expect(said).toEqual([]);
    expect(warps.at(-1)).toBe(spot('world-map', 'red-vale-back'));
  });

  it('with escorting Pinto it lands the party on the Red Vale at column 5, row 23, saying nothing: overworld to overworld has no dialogue (D-391)', async () => {
    session.flags.escorting_pinto = true;
    for (let i = 0; i < 2; i++) {
      said.length = 0;
      warps.length = 0;
      await fire(COAST_PASS);
      expect(said).toEqual([]);
      expect(warps).toEqual(['red-vale 5,23 up']);
    }
  });

  it('walking back to the south edge returns to the coast at the pass', async () => {
    await fire(vale('pass'));
    expect(warps).toEqual([spot('world-map', 'red-vale-back')]);
    expect(c.maps['red-vale'].locations.find((l) => l.id === 'pass')).toMatchObject({ at: { x: 5, y: 23 }, w: 1, h: 1 });
  });
});

describe('Pinto keeps the party on course (D-312, D-318)', () => {
  it('until Sprigg has joined, a step beyond the village road gets his line and turns the party back toward the village', async () => {
    session.flags.escorting_pinto = true;
    expect(await fire(vale('turnback'))).toBe(true);
    expect(said).toEqual(['You gotta death wish or something? The village is right here; no need to push our luck.']);
    expect(warps).toEqual([spot('red-vale', 'road-back')]);
  });

  it('once Sprigg has joined the map is open: nothing stops the party', async () => {
    session.flags.escorting_pinto = true;
    session.flags.guest_sprigg_joined = true;
    expect(await fire(vale('turnback'))).toBe(false);
    expect(said).toEqual([]);
    // and it stays open after he leaves
    session.flags.guest_sprigg_left = true;
    expect(await fire(vale('turnback'))).toBe(false);
  });

  it('the village sets "village visited" and the visit does not depend on Sprigg', async () => {
    expect(session.flags.village_visited).toBeFalsy();
    await fire(vale('village'));
    expect(session.flags.village_visited).toBe(true);
  });

  it('entering the village says the arrival line, every time, like Ishetar\'s chimneys line (D-391)', async () => {
    for (let i = 0; i < 2; i++) {
      said.length = 0;
      await fire(vale('village'));
      expect(said).toEqual(['A pleasant fungal aroma welcomes you...']);
    }
  });
});

describe('the Red Vale map (D-292, D-381)', () => {
  const m = (): MapDef => c.maps['red-vale'];
  const cost = (x: number, y: number): number => {
    const t = c.terrain[m().tiles[y][x]];
    return c.movement.cost[c.movement.fieldMoveType][t.kind] ?? Infinity;
  };
  const inLocation = (x: number, y: number) => m().locations.some((l) => x >= l.at.x && x < l.at.x + l.w && y >= l.at.y && y < l.at.y + l.h);
  const walkable = (x: number, y: number, fords = true) => x >= 0 && y >= 0 && x < m().width && y < m().height && (inLocation(x, y) || (Number.isFinite(cost(x, y)) && (fords || m().tiles[y][x] !== 'bogFord')));
  const reach = (from: { x: number; y: number }, ok: (x: number, y: number) => boolean) => {
    const seen = new Set<string>([`${from.x},${from.y}`]);
    const q = [from];
    for (let i = 0; i < q.length; i++) {
      for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) {
        const x = q[i].x + dx;
        const y = q[i].y + dy;
        if (!ok(x, y) || seen.has(`${x},${y}`)) continue;
        seen.add(`${x},${y}`);
        q.push({ x, y });
      }
    }
    return seen;
  };

  it('is the approved 24x24 mock, named the Red Vale, with the five places where D-292 puts them', () => {
    expect([m().width, m().height, m().name, m().kind]).toEqual([24, 24, 'The Red Vale', 'overland']);
    const at = (id: string) => m().locations.find((l) => l.id === id)!;
    expect(at('village')).toMatchObject({ at: { x: 2, y: 20 }, w: 2, h: 2 });
    expect(at('kareth').at).toEqual({ x: 11, y: 13 });
    expect(at('pool').at).toEqual({ x: 13, y: 6 });
    expect(at('hollow').at).toEqual({ x: 5, y: 9 });
    expect(at('spear').at).toEqual({ x: 20, y: 15 });
    expect(m().spots['from-pass']).toMatchObject({ x: 5, y: 23 });
    // the village's four pieces, and Kareth in his tall version
    expect([m().tiles[20][2], m().tiles[20][3], m().tiles[21][2], m().tiles[21][3]]).toEqual(['villageNW', 'villageNE', 'villageSW', 'villageSE']);
    expect(m().entities.find((e) => e.id === 'kareth-pike')?.art).toBe('kareth-pike');
  });

  it('the bog blocks walking, the six fords cross it, the ridge and the pines and the dead trees block', () => {
    // six fords, two of them a pair of squares: ten ford squares in six groups
    const fords = new Set(m().tiles.flatMap((row, y) => row.flatMap((t, x) => (t === 'bogFord' ? [`${x},${y}`] : []))));
    const groups = new Set<string>();
    for (const f of fords) {
      const [x, y] = f.split(',').map(Number);
      groups.add([...fords].filter((g) => { const [gx, gy] = g.split(',').map(Number); return gy === y && Math.abs(gx - x) <= 1; }).sort()[0]);
    }
    expect(groups.size).toBe(6);
    for (const [id, blocked] of [['rustBog', true], ['rustBogGear', true], ['valeRidge', true], ['pines', true], ['deadTree', true], ['bogFord', false], ['valeGrass', false], ['path', false]] as const) {
      expect(Number.isFinite(c.movement.cost.foot[c.terrain[id].kind] ?? Infinity), id).toBe(!blocked);
    }
  });

  it('every one of the five places is reachable on foot from the entry square, and the fords are needed for Kareth, the Pool and the Spear (the Hollow is up the road)', () => {
    const from = { x: 5, y: 23 };
    const withFords = reach(from, (x, y) => walkable(x, y));
    const without = reach(from, (x, y) => walkable(x, y, false));
    for (const id of ['village', 'kareth', 'pool', 'hollow', 'spear']) {
      const l = m().locations.find((p) => p.id === id)!;
      expect(withFords.has(`${l.at.x},${l.at.y}`), `${id} reachable`).toBe(true);
    }
    for (const id of ['kareth', 'pool', 'spear']) {
      const l = m().locations.find((p) => p.id === id)!;
      expect(without.has(`${l.at.x},${l.at.y}`), `${id} needs a ford`).toBe(false);
    }
  });

  it('the stop closes the village pocket: from the entry square, without crossing it, the party can only reach the squares south of it and west of the bog (column 7 at the most)', () => {
    const stop = m().locations.find((l) => l.id === 'turnback')!;
    const inStop = (x: number, y: number) => x >= stop.at.x && x < stop.at.x + stop.w && y >= stop.at.y && y < stop.at.y + stop.h;
    const pocket = reach({ x: 5, y: 23 }, (x, y) => walkable(x, y) && !inStop(x, y));
    for (const key of pocket) {
      const [x, y] = key.split(',').map(Number);
      expect(x <= 7 && y > stop.at.y, `${key} is inside the pocket`).toBe(true);
    }
    expect(pocket.has('2,20')).toBe(true); // the village is inside it
    expect(pocket.has('13,6')).toBe(false); // the pool is beyond it
    expect(pocket.has('4,19')).toBe(false); // the road north starts on the stop
  });
});

describe('the five places call their hooks by the flags (scene 3)', () => {
  const sites = [['pool', 'shroud_recovered'], ['spear', 'edge_recovered'], ['hollow', 'dawncatcher_recovered']] as const;
  const which = (loc: string) => findEvent(vale(loc))?.id ?? null;

  it('each site: its warning with Sprigg but before Kareth is met, its fight once he is met, its closing once its relic is recovered', () => {
    for (const [site, relic] of sites) {
      expect(which(site)).toBeNull();
      session.flags.guest_sprigg_joined = true;
      expect(which(site)).toBe(`c2-${site}-warning`);
      session.flags.kareth_met = true;
      expect(which(site)).toBe(`c2-${site}-fight`);
      session.flags[relic] = true;
      expect(which(site)).toBe(`c2-${site}-closing`);
      session.flags = {};
    }
  });

  it("Kareth's place: fight 1 the first time, his map after the ambush is won, nothing after the release", () => {
    expect(which('kareth')).toBeNull(); // not before Sprigg has joined
    session.flags.guest_sprigg_joined = true;
    expect(which('kareth')).toBe('c2-kareth-ambush');
    session.flags.ambush_won = true;
    expect(which('kareth')).toBe('c2-kareth-map');
    session.flags.released = true;
    expect(which('kareth')).toBeNull();
  });
});

describe('the dev checkpoints', () => {
  it('Chapter 2 begun in Ishetar and arrived in the Red Vale put the party in Chapter 2 where they say', async () => {
    const { checkpointSession, findCheckpoint } = await import('./devCheckpoints');
    const town = checkpointSession(c, findCheckpoint(c, 'c2-town')!);
    expect(town.chapter).toBe(2);
    expect(town.position.map).toBe('ishetar-town');
    expect(town.flags.escorting_pinto).toBeFalsy();
    const vale = checkpointSession(c, findCheckpoint(c, 'c2-red-vale')!);
    expect(vale.chapter).toBe(2);
    expect(vale.flags.escorting_pinto).toBe(true);
    expect(vale.position).toMatchObject({ map: 'red-vale', x: 5, y: 23 });
  });
});
