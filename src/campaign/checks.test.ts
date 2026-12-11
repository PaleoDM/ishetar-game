/**
 * THE FIELD AND BATTLE-MAP CHECKS (Phase 4d): each one is shown to pass on good data and to fail on bad data (fixtures cloned from Chapter 1),
 * and Chapter 1's own content is checked as it stands. Phase 5 fixed the three findings that were waiting (walk-on, hides-hero, exits), so every
 * check gates now and `PHASE5_PENDING` is empty.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import type { Campaign } from './types';
import { ArtCatalogSchema, type ArtCatalog } from './schema';
import { compileTestCampaign, testCampaignFiles } from './testing';
import {
  AMBUSH_DECISIONS,
  CHAPTER_1_BATTLES,
  CHAPTER_2_BATTLES,
  PHASE5_PENDING,
  TERRAIN_PORTS,
  checkDevCheckpoints,
  checkExitsInPairs,
  checkHidesHero,
  checkPortraits,
  checkReachability,
  checkStartingGap,
  checkTerrainPort,
  checkWalkOn,
  monsterReach,
  runChecks,
  type CheckName,
  type RefGrid,
} from './checks';

/** The original's battle grids (tools/original-ref/grids). */
const grids = import.meta.glob<RefGrid>('/tools/original-ref/grids/*.json', { eager: true, import: 'default' });

let c: Campaign;
let catalog: ArtCatalog;
let refs: Record<string, RefGrid>;
const fresh = (): Campaign => structuredClone(c);
const messages = (r: { problems: { message: string }[] }) => r.problems.map((p) => p.message);

beforeAll(() => {
  c = compileTestCampaign('ishetar');
  catalog = ArtCatalogSchema.parse(testCampaignFiles('ishetar')['art/catalog.json']);
  refs = Object.fromEntries(Object.entries(grids).map(([path, g]) => [path.replace(/^.*\/|\.json$/g, ''), g]));
});

describe('walk-on (notes 17, 28)', () => {
  it("passes Chapter 1: every world-map place starts from an enter trigger", () => {
    expect(checkWalkOn(c).problems).toEqual([]);
  });

  it('fails an overland event that starts from a step beside the art, an interact or an approach', () => {
    const d = fresh();
    d.events.push(
      { id: 'fixture-step', triggers: [{ on: 'step', map: 'world-map', tiles: [{ x: 5, y: 23 }] }], once: false, actions: [{ do: 'setFlag', flag: 'x' }] },
      { id: 'fixture-press', triggers: [{ on: 'interact', map: 'world-map', entity: 'ogre-toll' }], once: false, actions: [{ do: 'setFlag', flag: 'x' }] },
      { id: 'fixture-near', triggers: [{ on: 'approach', map: 'world-map', entity: 'ogre-toll' }], once: false, actions: [{ do: 'setFlag', flag: 'x' }] },
    );
    const r = checkWalkOn(d);
    expect(r.problems).toHaveLength(3);
    expect(messages(r).join('\n')).toMatch(/step trigger/);
    expect(messages(r).join('\n')).toMatch(/interact on "ogre-toll"/);
    expect(messages(r).join('\n')).toMatch(/approach on "ogre-toll"/);
  });

  it('passes a place that starts from an enter trigger on a location', () => {
    const d = fresh();
    d.events.push({ id: 'fixture-den', triggers: [{ on: 'enter', map: 'world-map', location: 'den' }], once: false, actions: [{ do: 'startBattle', encounter: 'hellhound-den' }] });
    expect(checkWalkOn(d).problems).toEqual([]);
  });

  it("is scoped to Chapter 1's maps: a later chapter's draft map is not its business", () => {
    const d = fresh();
    expect(checkWalkOn(d, []).problems).toEqual([]);
  });
});

describe('hides-hero (note 16)', () => {
  // A fixture: the den's old 2x2 cave-mouth object (note 47 replaced it with one square of ground, drawn under the hero),
  // put back over the den's mouth square to show what the check catches.
  const cave = () => {
    const d = fresh();
    const m = d.maps['world-map'];
    m.entities.push({ id: 'den-mouth-rock', kind: 'object', art: 'cave-mouth', at: { x: 15, y: 21 }, facing: 'down', solid: true, idle: 'none', pose: 'upright', faceOnTalk: false });
    return { d, m };
  };

  it("passes Chapter 1: the den's mouth is ground under the hero, the well's top square is blocked, the pit gate is walked through", () => {
    expect(checkHidesHero(c, catalog).problems).toEqual([]);
  });

  it("fails the world map's cave mouth when it is not a location: its art reaches over squares the party can walk on", () => {
    const { d } = cave();
    d.maps['world-map'].locations = d.maps['world-map'].locations.filter((l) => l.id !== 'den');
    const r = checkHidesHero(d, catalog);
    expect(r.problems.some((p) => p.where === 'world-map entity den-mouth-rock')).toBe(true);
    expect(messages(r).join('\n')).toMatch(/would hide the hero/);
  });

  it('passes once the art stands on a location (it then draws under the hero)', () => {
    const { d, m } = cave();
    m.locations = m.locations.filter((l) => l.id !== 'den');
    m.locations.push({ id: 'den', at: { x: 14, y: 20 }, w: 3, h: 2 });
    expect(checkHidesHero(d, catalog, { kinds: ['overland'] }).problems.filter((p) => p.where.includes('den-mouth-rock'))).toEqual([]);
  });

  it('passes art that is not solid (it draws under the hero)', () => {
    const { d, m } = cave();
    m.entities.find((e) => e.id === 'den-mouth-rock')!.solid = false;
    expect(checkHidesHero(d, catalog, { kinds: ['overland'] }).problems.filter((p) => p.where.includes('den-mouth-rock'))).toEqual([]);
  });

  it('passes tall art when every square it reaches over is blocked', () => {
    const { d, m } = cave();
    m.locations = m.locations.filter((l) => l.id !== 'den');
    for (const [x, y] of [[14, 20], [14, 21], [15, 21]]) m.tiles[y][x] = 'tree'; // (15,20), (16,20) and (16,21) are hills
    expect(checkHidesHero(d, catalog, { kinds: ['overland'] }).problems.filter((p) => p.where.includes('den-mouth-rock'))).toEqual([]);
  });

  describe("Pinto's wagon (Chapter 2): a solid footprint covers the squares its bonnet reaches over", () => {
    const wagon = () => {
      const d = fresh();
      const e = d.maps['ishetar-town'].entities.find((x) => x.id === 'pinto-wagon')!;
      return { d, e };
    };
    it('passes in Ishetar: the wagon is solid and its footprint blocks the row above', () => {
      const { d, e } = wagon();
      expect(e.solid).toBe(true);
      expect(e.footprint?.length).toBeGreaterThan(0);
      expect(checkHidesHero(d, catalog).problems.filter((p) => p.where.includes('pinto-wagon'))).toEqual([]);
    });
    it('fails without the footprint', () => {
      const { d, e } = wagon();
      delete e.footprint;
      expect(checkHidesHero(d, catalog).problems.some((p) => p.where === 'ishetar-town entity pinto-wagon')).toBe(true);
    });
  });
});

describe('exits in pairs (note 38)', () => {
  it("fails the maple's return by the east gate", () => {
    const d = fresh();
    const ev = d.events.find((e) => e.id === 'c1-maple-victory')!;
    for (const a of ev.actions) if (a.do === 'warp') a.spot = 'east-gate';
    const r = checkExitsInPairs(d);
    expect(r.problems.map((p) => p.where)).toEqual(['c1-maple-victory']);
    expect(messages(r)[0]).toMatch(/must land at "north-gate"/);
  });

  it('passes Chapter 1: the maple return and every other arrival use the north gate', () => {
    expect(checkExitsInPairs(c).problems).toEqual([]);
  });

  it('fails a way out that is not at the gate', () => {
    const d = fresh();
    for (const ev of d.events) for (const t of ev.triggers) if (t.on === 'step' && t.map === 'ishetar-town' && ev.actions.some((a) => a.do === 'warp' && a.map === 'world-map')) t.tiles = [{ x: 25, y: 12 }];
    expect(messages(checkExitsInPairs(d)).join('\n')).toMatch(/the way out and the way back must be the same gate/);
  });
});

describe('terrain port (note 37)', () => {
  it("passes all five Chapter 1 battle maps against the original's grids, with every allowed deviation naming its decision", () => {
    const r = checkTerrainPort(c, refs);
    expect(r.problems).toEqual([]);
    expect(r.allowed.length).toBeGreaterThanOrEqual(4);
    for (const a of r.allowed) expect(a.decision).toMatch(/D-203/);
    const named = r.allowed.map((a) => `${a.where}: ${a.decision}`).join('\n');
    expect(named).toMatch(/south-gate: .*top rows/);
    expect(named).toMatch(/hellhound-den: .*16x18/);
    expect(named).toMatch(/oracles-shrine: .*columns are rearranged/);
    expect(named).toMatch(/maple-tree: .*\(22,0\)/);
  });

  it('fails a square that turns open ground into blocked, or open into difficult', () => {
    const d = fresh();
    const e = d.encounters['ogre-toll'];
    const open = e.tiles.flatMap((row, y) => row.map((t, x) => ({ t, x, y }))).find((s) => d.terrain[s.t].kind === 'open')!;
    e.tiles[open.y][open.x] = 'pines';
    const second = e.tiles.flatMap((row, y) => row.map((t, x) => ({ t, x, y }))).find((s) => d.terrain[s.t].kind === 'open')!;
    e.tiles[second.y][second.x] = 'undergrowth';
    const r = checkTerrainPort(d, refs);
    expect(messages(r).join('\n')).toMatch(new RegExp(`${open.x},${open.y} is blocked; the original's .* is open`));
    expect(messages(r).join('\n')).toMatch(new RegExp(`${second.x},${second.y} is difficult`));
  });

  it("fails an unrecorded change to the maple, and a map that isn't its recorded size", () => {
    const d = fresh();
    d.encounters['maple-tree'].tiles[15][0] = 'pines';
    expect(checkTerrainPort(d, refs).problems.some((p) => p.where === 'maple-tree')).toBe(true);
    const e = fresh();
    e.encounters['hellhound-den'].tiles.pop();
    e.encounters['hellhound-den'].height = 17;
    expect(messages(checkTerrainPort(e, refs)).join('\n')).toMatch(/is 16x17; its recorded window is 16x18/);
  });

  it('records a window for each of the five battles', () => {
    expect(Object.keys(TERRAIN_PORTS).sort()).toEqual([...CHAPTER_1_BATTLES].sort());
  });
});

describe('reachability (note 37)', () => {
  it('passes the five Chapter 1 battles: every hero start can walk to every enemy start', () => {
    expect(checkReachability(c).problems).toEqual([]);
  });

  it('fails a hero walled off from an enemy', () => {
    const d = fresh();
    const e = d.encounters['hellhound-den'];
    const hero = e.heroStarts[0];
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (e.tiles[hero.y + dy]?.[hero.x + dx] !== undefined) e.tiles[hero.y + dy][hero.x + dx] = 'denWall';
    const r = checkReachability(d, ['hellhound-den']);
    expect(r.problems.length).toBeGreaterThan(0);
    expect(messages(r)[0]).toMatch(/hero at .* can't get next to the/);
  });

  it("lets a flyer's square that no one walks on be reached within 2 (the maple's wisps over the crown)", () => {
    expect(checkReachability(c, ['maple-tree']).problems).toEqual([]);
  });
});

describe('starting gap (note 23)', () => {
  it('passes every fight but the maple and the den, each allowed by the decision behind it (D-203, D-236); Chapter 2 has no first-turn hits (D-392)', () => {
    const r = checkStartingGap(c);
    expect(r.problems).toEqual([]);
    expect(r.allowed.length).toBeGreaterThan(0);
    const why: Record<string, RegExp> = { 'maple-tree': /D-203/, 'hellhound-den': /D-236/ };
    for (const id of CHAPTER_2_BATTLES) expect(c.encounters[id].ambush).toBeFalsy();
    for (const a of r.allowed) {
      expect(Object.keys(why)).toContain(a.where);
      expect(a.decision).toMatch(why[a.where]);
    }
    expect(c.encounters['maple-tree'].ambush).toBe(true);
    expect(c.encounters['hellhound-den'].ambush).toBe(true);
    expect(AMBUSH_DECISIONS['maple-tree']).toMatch(/D-203/);
    expect(AMBUSH_DECISIONS['hellhound-den']).toMatch(/D-236/);
  });

  it('fails an enemy that can hit a hero on its first turn', () => {
    const d = fresh();
    const e = d.encounters['hellhound-den'];
    e.ambush = false; // the den is allowed its close start (D-236); without the flag the check holds
    e.enemies[0].x = e.heroStarts[0].x;
    e.enemies[0].y = e.heroStarts[0].y - 4;
    const r = checkStartingGap(d, ['hellhound-den']);
    expect(r.problems.length).toBeGreaterThan(0);
    expect(messages(r)[0]).toMatch(/can reach a hero on its first turn/);
  });

  it('fails the maple without its ambush flag, and an ambush flag with no decision behind it', () => {
    const d = fresh();
    d.encounters['maple-tree'].ambush = false;
    expect(checkStartingGap(d, ['maple-tree']).problems.length).toBeGreaterThan(0);
    const e = fresh();
    e.encounters['south-gate'].ambush = true;
    expect(messages(checkStartingGap(e, ['south-gate'])).join('\n')).toMatch(/no decision recorded/);
  });

  it("counts a monster's longest hostile reach, with the spread of an area", () => {
    expect(monsterReach(c, c.monsters['lemure'])).toBe(1);
    expect(monsterReach(c, c.monsters['ogre-crossbow'])).toBeGreaterThanOrEqual(3);
  });

  it('counts the terrain: a wall across the field keeps a melee enemy out of reach', () => {
    const d = fresh();
    const e = d.encounters['south-gate'];
    const lowest = e.heroStarts.reduce((m, h) => (h.y > m.y ? h : m));
    const lemure = e.enemies.find((en) => en.monster === 'lemure')!;
    e.enemies = [{ ...lemure, x: lowest.x, y: lowest.y + 7 }];
    for (let y = lowest.y + 1; y <= lowest.y + 7; y++) for (let x = 0; x < e.width; x++) e.tiles[y][x] = 'grass';
    expect(checkStartingGap(d, ['south-gate']).problems.length).toBe(1);
    for (let x = 0; x < e.width; x++) e.tiles[lowest.y + 3][x] = 'rock';
    expect(checkStartingGap(d, ['south-gate']).problems).toEqual([]);
  });
});

describe('portraits (notes 9, 25)', () => {
  it("passes Chapter 1: dialogue points at no unapproved portrait, and the speakers who'd have shown one speak with none", () => {
    const r = checkPortraits(c, catalog);
    expect(r.problems).toEqual([]);
    const silent = r.allowed.map((a) => a.where.replace('speaker ', ''));
    for (const who of ['gertrude', 'young-boy', 'young-girl', 'dalrick', 'mickell']) expect(silent).toContain(who);
    for (const who of ['rowena', 'sombra', 'lyra', 'meris', 'vessan', 'vespa']) expect(silent).not.toContain(who);
  });

  it('fails a line that points at a portrait that is not approved, in a dialogue or inline in an event', () => {
    const d = fresh();
    d.dialogue[Object.keys(d.dialogue)[0]].lines[0].portrait = 'gertrude';
    d.events.find((e) => e.actions.some((a) => a.do === 'say'))!.actions.unshift({ do: 'say', lines: [{ speaker: 'rowena', portrait: 'kivan', text: 'x' }] });
    const r = checkPortraits(d, catalog);
    expect(messages(r).join('\n')).toMatch(/"gertrude", which is not approved/);
    expect(messages(r).join('\n')).toMatch(/"kivan", which is not approved/);
  });

  it('fails a campaign with no approved list, and an approved id with no portrait', () => {
    const d = fresh();
    delete d.approvedPortraits;
    expect(checkPortraits(d, catalog).problems.length).toBe(1);
    const e = fresh();
    e.approvedPortraits = [...e.approvedPortraits!, 'ogre-brute-nope'];
    expect(messages(checkPortraits(e, catalog)).join('\n')).toMatch(/has no portrait in the art pack/);
  });

  it('lists the twenty-six approved portraits (Kareth, Sprigg and Pinto from D-245; the ten of Chapter 3 from D-423)', () => {
    expect([...c.approvedPortraits!].sort()).toEqual(['ambrosia', 'azirssa', 'azrael', 'cyrena', 'gorba', 'greensong', 'hrothgar', 'kareth', 'lyra', 'meris', 'miss-tibbets', 'morgana', 'morty', 'pinto', 'quetzi', 'rooker', 'rowena', 'solara', 'sombra', 'sprigg', 'sylvarie', 'th0l', 'thump', 'vespa', 'vessan', 'vicas']);
  });
});

describe('dev checkpoints (note 39)', () => {
  it('match the content: every flag is one an event sets, every battle starts at its encounter file level', () => {
    expect(checkDevCheckpoints(c).problems).toEqual([]);
  });

  it('fail a flag no event sets and a battle at the wrong level', () => {
    const d = fresh();
    d.devCheckpoints![0].flags.push('no_such_flag');
    const maple = d.devCheckpoints!.find((x) => x.encounter === 'maple-tree')!;
    maple.level = 9;
    const r = checkDevCheckpoints(d);
    expect(messages(r).join('\n')).toMatch(/"no_such_flag", which no event sets/);
    expect(messages(r).join('\n')).toMatch(/starts maple-tree at level 9/);
  });
});

describe("Chapter 1's content, as it stands", () => {
  it('no check fails on Chapter 1, and PHASE5_PENDING is empty', () => {
    const results = runChecks(c, { catalog, refs });
    const failing = new Set<CheckName>(results.filter((r) => r.problems.length).map((r) => r.check));
    expect([...failing]).toEqual([]);
    expect([...PHASE5_PENDING]).toEqual([]);
  });

  it('the test slice is not subject to them', () => {
    expect(runChecks(compileTestCampaign('slice'), { catalog, refs })).toEqual([]);
  });

  it('every check that gates passes today', () => {
    for (const r of runChecks(c, { catalog, refs })) if (!PHASE5_PENDING.has(r.check)) expect(r.problems, r.title).toEqual([]);
  });
});
