/**
 * CHAPTER 2, PIECE 10 (D-293, D-295, D-322, D-324, D-337, D-339, D-344, D-354, D-363, D-377, D-392): the five battle maps and the five fights.
 * Rosters and start counts against the log, the starting squares the user locked, the win flags, fight 5's rune, a defeat waking at Melora's shrine with Sprigg still
 * seated, the Red Vale's places starting the fights, the backdrops, and a smoke run that takes each fight to an outcome with the engine's own AI.
 */
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign, type EncounterDef } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { CHAPTER_2_BATTLES, checkReachability, checkStartingGap } from '../campaign/checks';
import { ArtCatalogSchema, type ArtCatalog } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { newHeroProgress } from '../rules';
import { setArtCatalog } from './art';
import { checkpointSession } from './devCheckpoints';
import { partyMembers, battleParty, newGameSession, replaceSession, session } from './session';
import { StoryRunner, type StoryHost } from './story/runner';

let c: Campaign;
let catalog: ArtCatalog;
const said: string[] = [];
const warps: string[] = [];
const battles: string[] = [];

const host = (): StoryHost => ({
  say: async (lines) => void said.push(...lines.map((l) => l.text)),
  ask: async () => 0,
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
    startBattle: (id) => void battles.push(id),
    save: async () => undefined,
    openService: async () => undefined,
  },
});
const fire = (t: Parameters<StoryRunner['fire']>[0]) => new StoryRunner(host()).fire(t);
const enc = (id: string): EncounterDef => c.encounters[id];
const counts = (id: string) => {
  const out: Record<string, number> = {};
  for (const e of enc(id).enemies) out[e.monster] = (out[e.monster] ?? 0) + 1;
  return out;
};

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign!;
  catalog = ArtCatalogSchema.parse(files['art/catalog.json']);
  setActiveCampaign(c);
  setArtCatalog(catalog);
});
beforeEach(() => {
  replaceSession(newGameSession(c));
  session.chapter = 2;
  said.length = 0;
  warps.length = 0;
  battles.length = 0;
});

describe('the rosters (D-363, D-377) and their start counts', () => {
  const ROSTERS: Record<string, Record<string, number>> = {
    'great-pike-ambush': { 'skeleton-soldier': 6, 'skeleton-archer': 4, zombie: 3, 'restless-spirit': 2 },
    'helm-faced-pool': { 'skeleton-soldier': 4, 'skeleton-archer': 3, 'mocking-reflection': 4, wraith: 2 },
    'braided-spear': { 'skeleton-soldier': 3, 'skeleton-archer': 3, ghoul: 4, ghast: 2, 'burning-lieutenant': 1 },
    'breached-hollow': { 'skeleton-soldier': 4, 'skeleton-archer': 3, shieldbearer: 3, torchbearer: 3 },
    'great-pike-release': { erinyes: 1, 'ch2-spined-devil': 6, 'ch2-hellhound': 3, 'ch2-imp': 3 },
  };
  const TOTAL: Record<string, number> = { 'great-pike-ambush': 15, 'helm-faced-pool': 13, 'braided-spear': 13, 'breached-hollow': 13, 'great-pike-release': 13 };
  for (const [id, roster] of Object.entries(ROSTERS))
    it(`${id}: ${TOTAL[id]} enemies, each on its own square, with the log's roster`, () => {
      expect(counts(id)).toEqual(roster);
      expect(enc(id).enemies).toHaveLength(TOTAL[id]);
      expect(new Set(enc(id).enemies.map((e) => `${e.x},${e.y}`)).size).toBe(TOTAL[id]);
    });

  it('names the five fights for the user\'s places', () => {
    expect([...CHAPTER_2_BATTLES]).toEqual(['great-pike-ambush', 'helm-faced-pool', 'braided-spear', 'breached-hollow', 'great-pike-release']);
    for (const id of CHAPTER_2_BATTLES) expect(c.encounters[id], id).toBeDefined();
  });

  it('every fight has six hero starts, and a party of the five heroes and Sprigg (the heroes at the level pacing predicts, 5 for fights 4 and 5; piece 13)', () => {
    for (const id of CHAPTER_2_BATTLES) {
      expect(enc(id).heroStarts, id).toHaveLength(6);
      expect(enc(id).party?.map((p) => p.hero), id).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker', 'sprigg']);
      const heroes = enc(id).party!.filter((p) => p.hero !== 'sprigg');
      expect(new Set(heroes.map((p) => p.level))).toEqual(new Set([id === 'breached-hollow' || id === 'great-pike-release' ? 5 : 4]));
    }
  });

  it('Sprigg takes the sixth start: the battle party puts him last', () => {
    const s = checkpointSession(c, c.devCheckpoints!.find((d) => d.id === 'c2-fight-1')!);
    expect(battleParty(s, c).map((h) => h.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker', 'sprigg']);
  });
});

describe('the starting squares the user locked (D-392: mixed clusters at different depths, so the party fights through natural waves)', () => {
  // Each fight's starts as locked on its review sheet (ishetar/.snaps/positions/<id>-positions.png), wave by wave, nearest first.
  const LOCKED: Record<string, [string, number, number][]> = {
    'great-pike-ambush': [
      ['skeleton-soldier', 2, 11], ['zombie', 3, 12], ['skeleton-soldier', 18, 12], ['skeleton-archer', 19, 11], // wave 1, the flanks
      ['skeleton-soldier', 7, 7], ['skeleton-archer', 5, 6], ['skeleton-soldier', 12, 7], ['zombie', 13, 8], ['restless-spirit', 14, 6], // wave 2, the near bank
      ['zombie', 9, 4], ['skeleton-soldier', 11, 4], ['skeleton-archer', 8, 3], ['skeleton-archer', 15, 2], ['skeleton-soldier', 18, 5], ['restless-spirit', 13, 1], // wave 3, both fords
    ],
    'helm-faced-pool': [
      ['skeleton-soldier', 6, 11], ['mocking-reflection', 3, 12], ['skeleton-soldier', 15, 11], ['skeleton-archer', 16, 12], // wave 1, the lanes' mouths
      ['wraith', 6, 8], ['skeleton-archer', 7, 6], ['wraith', 16, 8], ['mocking-reflection', 13, 7], // wave 2, mid-lanes
      ['mocking-reflection', 5, 4], ['skeleton-soldier', 8, 4], ['mocking-reflection', 11, 4], ['skeleton-soldier', 16, 4], ['skeleton-archer', 18, 2], // wave 3, the north pools
    ],
    'braided-spear': [
      ['skeleton-soldier', 3, 14], ['ghoul', 2, 13], ['ghoul', 15, 15], ['skeleton-archer', 16, 14], // wave 1, both flanks
      ['burning-lieutenant', 10, 7], ['ghast', 9, 8], ['skeleton-soldier', 11, 8], ['ghoul', 6, 8], ['skeleton-archer', 13, 6], // wave 2, behind the banner
      ['skeleton-soldier', 5, 3], ['ghast', 6, 4], ['ghoul', 3, 4], ['skeleton-archer', 12, 4], // wave 3, the rear guard
    ],
    'breached-hollow': [
      ['skeleton-soldier', 6, 13], ['torchbearer', 5, 12], ['skeleton-soldier', 15, 13], ['skeleton-archer', 17, 12], // wave 1, the near fields
      ['shieldbearer', 12, 8], ['skeleton-soldier', 11, 7], ['shieldbearer', 8, 9], ['torchbearer', 7, 10], ['skeleton-archer', 14, 6], // wave 2, the gap in the ridge
      ['shieldbearer', 11, 4], ['skeleton-archer', 10, 3], ['skeleton-soldier', 12, 5], ['torchbearer', 13, 3], // wave 3, the farmyard gate
    ],
    'great-pike-release': [
      ['ch2-hellhound', 9, 19], ['ch2-spined-devil', 8, 18], ['ch2-spined-devil', 10, 18], ['ch2-imp', 11, 19], // wave 1, the foot of the path
      ['ch2-imp', 0, 13], ['ch2-spined-devil', 1, 14], ['ch2-hellhound', 0, 15], ['ch2-spined-devil', 1, 16], // wave 2, the west edge
      ['erinyes', 18, 18], ['ch2-hellhound', 19, 17], ['ch2-imp', 17, 19], ['ch2-spined-devil', 18, 19], ['ch2-spined-devil', 19, 19], // wave 3, the south-east corner
    ],
  };
  const key = (m: string, x: number, y: number) => `${m} ${x},${y}`;
  for (const id of CHAPTER_2_BATTLES)
    it(`${id}: every enemy on its locked square, and no fight is marked an ambush`, () => {
      expect(enc(id).enemies.map((n) => key(n.monster, n.x, n.y)).sort()).toEqual(LOCKED[id].map(([m, x, y]) => key(m, x, y)).sort());
      expect(enc(id).ambush, id).toBeFalsy();
    });

  it('fight 1: the party at the bottom (D-295)', () => {
    const e = enc('great-pike-ambush');
    expect(e.width).toBe(22);
    expect(e.height).toBe(18);
    expect(e.heroStarts.every((h) => h.y >= 16)).toBe(true);
  });
  it('fight 5: the party at the pike, the 13 devils at the edges of the bottom third, offstage, not charging (D-339, D-344, D-395)', () => {
    const e = enc('great-pike-release');
    expect(e.width).toBe(20);
    expect(e.heroStarts[0]).toEqual({ x: 10, y: 4 }); // F1 on the talk square
    const pike = { x: 10, y: 3 };
    expect(e.heroStarts.every((h) => Math.abs(h.x - pike.x) + Math.abs(h.y - pike.y) <= 2)).toBe(true);
    for (const n of e.enemies) {
      expect(n.y >= 13, `${n.x},${n.y}`).toBe(true); // the bottom third of 20 rows
      expect(n.x <= 1 || n.x >= 18 || n.y >= 18, `${n.x},${n.y} is at an edge`).toBe(true);
      expect(n.offstage).toBe(true);
      expect(n.charge, 'D-395: the devils follow the leash').toBeFalsy();
      expect(n.tag).toBe('devils');
    }
    expect(e.difficulty).toBe('boss');
  });
  it('the approach checks pass for all five: reachability, and no enemy can hit a hero before the party has moved (D-392)', () => {
    expect(checkReachability(c, CHAPTER_2_BATTLES).problems).toEqual([]);
    const gap = checkStartingGap(c, CHAPTER_2_BATTLES);
    expect(gap.problems).toEqual([]);
    expect(gap.allowed).toEqual([]);
  });
});

describe('the maps are used as drawn', () => {
  it('the maps\' sizes and their special terrain are the approved drafts\'', () => {
    const size = (id: string) => [enc(id).width, enc(id).height];
    expect(size('great-pike-ambush')).toEqual([22, 18]);
    for (const id of ['helm-faced-pool', 'braided-spear', 'breached-hollow', 'great-pike-release']) expect(size(id), id).toEqual([20, 20]);
    const has = (id: string, t: string) => enc(id).tiles.some((r) => r.includes(t));
    expect(has('helm-faced-pool', 'stillPool')).toBe(true);
    expect(has('braided-spear', 'warBanner')).toBe(true);
    expect(has('breached-hollow', 'farmGableNW')).toBe(true);
    expect(has('great-pike-release', 'pikeMound')).toBe(true);
    expect(has('great-pike-ambush', 'rustBog')).toBe(true);
  });
  it('the pike\'s mound blocks and the pools are water', () => {
    const k = c.terrain;
    expect(k.pikeMound.kind).toBe('blocked');
    expect(k.stillPool.kind).toBe('water');
    expect(k.farmRubble).toMatchObject({ kind: 'rough', cover: 'stone' });
    expect(k.valeRock.kind).toBe('blocked');
  });
  it('each fight\'s backdrop is wired to its own art (red-vale, helm-pool, braided-spear, hollow, great-pike)', () => {
    const want: Record<string, string> = { 'great-pike-ambush': 'red-vale', 'helm-faced-pool': 'helm-pool', 'braided-spear': 'braided-spear', 'breached-hollow': 'hollow', 'great-pike-release': 'great-pike' };
    for (const [id, bd] of Object.entries(want)) {
      expect(enc(id).backdrop, id).toBe(bd);
      expect(catalog.backdrops[bd], bd).toEqual({ key: `bg-${bd}`, ground: `bg-${bd}-ground` });
    }
  });
  it('every fight uses an existing music track', () => {
    for (const id of CHAPTER_2_BATTLES) expect(enc(id).music, id).toBe(id === 'great-pike-release' ? 'great-pike-release' : 'battle'); // fight 5 has its own track (piece 13)
    for (const id of CHAPTER_2_BATTLES) expect(c.audio.music[enc(id).music!], id).toBeDefined();
  });
});

describe('winning (D-323, D-326, D-349, D-354, D-355)', () => {
  const WIN: [string, string][] = [['great-pike-ambush', 'ambush_won'], ['helm-faced-pool', 'shroud_recovered'], ['braided-spear', 'edge_recovered'], ['breached-hollow', 'dawncatcher_recovered']];
  for (const [id, flag] of WIN)
    it(`${id} sets ${flag}`, async () => {
      expect(session.flags[flag]).toBeFalsy();
      expect(await fire({ on: 'victory', encounter: id })).toBe(true);
      expect(session.flags[flag]).toBe(true);
      // fight 1's victory plays Kareth's arrival lines after the warp (piece 11a); the sites' victories say nothing yet (piece 11b)
      expect(said.length).toBe(id === 'great-pike-ambush' ? 6 : 0);
      expect(session.runes).toEqual([]); // fights 1 to 4 give the normal loot table only
      expect(session.flags.released).toBeFalsy();
    });
  it('each site\'s flag is its own: winning one leaves the other two alone', async () => {
    await fire({ on: 'victory', encounter: 'braided-spear' });
    expect(session.flags.edge_recovered).toBe(true);
    expect(session.flags.shroud_recovered).toBeFalsy();
    expect(session.flags.dawncatcher_recovered).toBeFalsy();
  });
  it('fight 5 gives the +1 Damage Rune and sets "released"', async () => {
    expect(session.runes).toEqual([]);
    await fire({ on: 'victory', encounter: 'great-pike-release' });
    expect(session.runes).toEqual(['damage-rune']);
    expect(session.flags.released).toBe(true);
    expect(said[0]).toBe('Found a +1 Damage Rune!');
  });
  it('the devils do not drop anything of their own: the rune is the only reward', () => {
    for (const m of Object.keys(counts('great-pike-release'))) expect(c.monsters[m].drops ?? null, m).toBeNull();
  });
  it('fights 1 to 4 use the normal loot table, unchanged (D-354)', () => {
    for (const id of ['great-pike-ambush', 'helm-faced-pool', 'braided-spear', 'breached-hollow']) for (const m of Object.keys(counts(id))) expect(c.monsters[m].drops, m).toBe('chapter-1-drops');
  });
});

describe('losing (D-324)', () => {
  for (const id of CHAPTER_2_BATTLES)
    it(`a defeat in ${id} wakes the party at Melora's shrine, rested, with Sprigg still seated, and the fight can be tried again`, async () => {
      const s = checkpointSession(c, c.devCheckpoints!.find((d) => d.encounter === id)!);
      replaceSession(s);
      for (const h of partyMembers()) {
        h.hp = 0;
        h.knockedOut = true;
      }
      expect(await fire({ on: 'defeat', encounter: id })).toBe(true);
      const spot = c.maps['vegepygmy-village'].spots['shrine-front'];
      expect(warps).toEqual([`vegepygmy-village ${spot.x},${spot.y} up`]);
      expect([spot.x, spot.y]).toEqual([4, 11]);
      expect(session.guest?.id).toBe('sprigg');
      expect(partyMembers()).toHaveLength(6);
      for (const h of partyMembers()) {
        expect(h.hp).toBe(h.maxHp);
        expect(h.knockedOut).toBe(false);
      }
      // nothing was won: no flag moved, so the place starts the fight again
      expect(session.flags.ambush_won && id === 'great-pike-ambush').toBeFalsy();
      expect(session.flags.released).toBeFalsy();
    });
});

describe('the Red Vale\'s places start the fights (the gating is scene 3\'s)', () => {
  const vale = (location: string) => ({ on: 'enter', map: 'red-vale', location }) as const;
  it('Kareth\'s place: fight 1 once Sprigg has joined, and only until it is won', async () => {
    expect(await fire(vale('kareth'))).toBe(false); // before Sprigg joins, nothing
    session.flags.guest_sprigg_joined = true;
    expect(await fire(vale('kareth'))).toBe(true);
    expect(battles).toEqual(['great-pike-ambush']);
    battles.length = 0;
    session.flags.ambush_won = true;
    await fire(vale('kareth'));
    expect(battles).toEqual([]); // the ambush happens only once (D-324): piece 11's map takes over
  });
  it('after the release, Kareth\'s place says and starts nothing', async () => {
    session.flags.guest_sprigg_joined = true;
    session.flags.ambush_won = true;
    session.flags.released = true;
    expect(await fire(vale('kareth'))).toBe(false);
    expect(battles).toEqual([]);
  });
  const SITES: [string, string, string][] = [['pool', 'helm-faced-pool', 'shroud_recovered'], ['spear', 'braided-spear', 'edge_recovered'], ['hollow', 'breached-hollow', 'dawncatcher_recovered']];
  for (const [place, encId, relic] of SITES)
    it(`${place}: its fight opens once Kareth is met, and not once its relic is recovered`, async () => {
      session.flags.guest_sprigg_joined = true;
      await fire(vale(place));
      expect(battles).toEqual([]); // before Kareth is met it is only the warning (piece 11)
      session.flags.kareth_met = true;
      await fire(vale(place));
      expect(battles).toEqual([encId]);
      battles.length = 0;
      session.flags[relic] = true;
      await fire(vale(place));
      expect(battles).toEqual([]);
    });
  it('fight 5 starts with the story action piece 11 calls: startBattle great-pike-release, and the devils appear on its battleStart', async () => {
    expect(await fire({ on: 'battleStart', encounter: 'great-pike-release' })).toBe(true);
    const ev = c.events.find((e) => e.id === 'c2-great-pike-release-appear')!;
    expect(ev.actions[0]).toMatchObject({ do: 'appear', tag: 'devils' });
    expect(c.encounters['great-pike-release']).toBeDefined();
  });
});

describe('the dev checkpoints', () => {
  const IDS = ['c2-fight-1', 'c2-fight-2', 'c2-fight-3', 'c2-fight-4', 'c2-fight-5'];
  it('there is one before each of the five fights, in order, with Sprigg', () => {
    const cps = IDS.map((id) => c.devCheckpoints!.find((d) => d.id === id)!);
    expect(cps.map((d) => d.encounter)).toEqual([...CHAPTER_2_BATTLES]);
    for (const d of cps) {
      expect(d).toMatchObject({ level: d.encounter === 'breached-hollow' || d.encounter === 'great-pike-release' ? 5 : 4, chapter: 2, guest: 'sprigg', map: 'red-vale' });
      const s = checkpointSession(c, d);
      expect(s.guest?.id).toBe('sprigg');
      expect(s.flags.guest_sprigg_joined).toBe(true);
      expect(s.chapter).toBe(2);
    }
  });
});

describe('a smoke run: each fight ends (the real win-rate sims are piece 13)', () => {
  it('takes each of the five fights to an outcome with the engine\'s own AI, both sides', async () => {
    const simPath = '../../qa/balance/sim.mjs';
    const sim = (await import(/* @vite-ignore */ simPath)) as { runBattle: (id: string, party: { hero: string; level: number }[], o: { seed: string; maxRounds?: number }) => { outcome: string; rounds: number; foes: number; foesDown: number } };
    for (const id of CHAPTER_2_BATTLES) {
      const r = sim.runBattle(id, enc(id).party!, { seed: `ch2-smoke:${id}`, maxRounds: 80 });
      expect(['victory', 'defeat'], `${id}: ${JSON.stringify(r)}`).toContain(r.outcome);
      expect(r.foes).toBe(enc(id).enemies.length);
      expect(r.rounds).toBeGreaterThan(1);
    }
  }, 120000);
  it('newHeroProgress for Sprigg is level 4, so the party in the smoke run is the real one', () => {
    expect(newHeroProgress('sprigg', 4).level).toBe(4);
  });
});
