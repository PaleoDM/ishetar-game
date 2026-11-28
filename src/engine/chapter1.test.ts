/**
 * CHAPTER 1 AS DATA, END TO END without Phaser (Q-16b): the story runner drives every beat of content/ishetar in story order,
 * on the real maps, events, dialogue and encounters. Battles are resolved as won by a helper that plays the battle triggers
 * (battleStart, round, unitDown) through the same runner and rules the battle scene uses. The campaign is still "building"
 * (Q-17 flips it), so until then it is promoted to a playable Campaign here, in memory, from its own start and defeatSpot.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign, type StoryAction } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { testCampaignFiles } from '../campaign/testing';
import { checkOutcome, concludeBattle, createBattle, createRng, spawnWave, defeatTag } from '../rules';
import { applyHeroProgress, battleParty, newGameSession, partyMembers, replaceSession, session } from './session';
import { ArtCatalogSchema } from '../campaign/schema';
import { setArtCatalog } from './art';
import { evalCondition } from './story/conditions';
import { StoryRunner, type StoryHost } from './story/runner';

let c: Campaign;
const said: string[] = [];
const illustrations: string[] = [];
const warps: string[] = [];
const battles: string[] = [];
const services: string[] = [];
/** Answers to the next questions, in order (0 = the first choice). */
let answers: number[] = [];
const drops: string[][] = [];

const host = (): StoryHost => ({
  say: async (lines) => void said.push(...lines.map((l) => l.text)),
  ask: async () => answers.shift() ?? 0,
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async (id) => void illustrations.push(id),
  field: {
    moveEntity: async () => undefined,
    faceEntity: () => undefined,
    warp: async (map, x, y, f) => {
      warps.push(`${map} ${x},${y}`);
      session.position = { map, x, y, facing: f ?? 'down' };
    },
    startBattle: (enc) => void battles.push(enc),
    save: async () => undefined,
    openService: async (k) => void services.push(k),
  },
});

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  if (r.campaign) c = r.campaign; // playable (Q-17 flipped it)
  else {
    // still "building": promote it in memory from its own start and defeatSpot
    expect(r.errors).toEqual([]);
    const b = r.building!;
    c = { ...b, manifest: { ...b.manifest, start: b.manifest.start!, defeatSpot: b.manifest.defeatSpot! } } as Campaign;
  }
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files['art/catalog.json']));
});

const shown = (id: string, map = 'ishetar-town') => {
  const e = c.maps[map].entities.find((x) => x.id === id)!;
  return !e.when || evalCondition(e.when, session);
};
const saidHas = (text: string) => said.some((s) => s.includes(text));

/** Play a battle's story triggers and win it: every enemy goes down in turn, waves arrive on their own and by event. Returns the battle state. */
async function winBattle(id: string) {
  const s = createBattle(id, battleParty(), session.bag);
  const bh: StoryHost = {
    ...host(),
    battle: { spawnWave: async (w) => void spawnWave(s, w), defeatTag: async (t) => void defeatTag(s, t) },
  };
  const r = new StoryRunner(bh);
  await r.fire({ on: 'battleStart', encounter: id });
  for (let round = 1; round <= 3; round++) {
    s.round = round;
    await r.fire({ on: 'round', encounter: id, round });
  }
  for (let guard = 0; guard < 20 && checkOutcome(s) === 'ongoing'; guard++) {
    for (const u of s.units.filter((x) => x.side === 'enemy' && !x.knockedOut)) {
      Object.assign(u, { hp: 0, knockedOut: true });
      await r.fire({ on: 'unitDown', encounter: id, ...(u.tag ? { tag: u.tag } : {}), monster: u.defId });
    }
  }
  expect(checkOutcome(s)).toBe('victory');
  const done = concludeBattle(s, createRng(11), session.dropPity);
  drops.push(done.drops.map((d) => d.itemId));
  applyHeroProgress(done.heroes);
  Object.assign(session.bag, done.bag);
  session.dropPity = done.nextBattleBonus;
  return s;
}

/** The battle the last event started, fought and won, then its victory event. */
async function fightNext(r: StoryRunner, expected: string) {
  expect(battles.at(-1)).toBe(expected);
  battles.length = 0;
  const s = await winBattle(expected);
  await r.fire({ on: 'victory', encounter: expected });
  return s;
}

describe('Chapter 1 plays start to finish', () => {
  it('the campaign has its start: Ishetar at level 1, all five heroes', () => {
    expect(c.manifest.start).toMatchObject({ map: 'ishetar-town', spot: 'start' });
    expect(c.manifest.start.party).toHaveLength(5);
    expect(c.manifest.start.party.every((p) => p.level === 1)).toBe(true);
  });

  it('every beat, in order', async () => {
    replaceSession(newGameSession(c));
    const r = new StoryRunner(host());

    // 1. the opening
    await r.fire({ on: 'newGame' });
    expect(illustrations).toEqual(['c1-opening']);

    // 2. the town: four walk-up scenes (five vignettes: Vicas's clinic includes Azrael dropping by)
    expect(await r.fire({ on: 'step', map: 'ishetar-town', x: 15, y: 1 })).toBe(true);
    expect(warps).toEqual([]); // the north gate is barred until the plea
    expect(saidHas('barred')).toBe(true);
    // walking toward the South Gate sounds the alarm at once: no vignette is needed
    expect(await r.fire({ on: 'step', map: 'ishetar-town', x: 15, y: 21 })).toBe(true);
    expect(saidHas('clanging bell')).toBe(true);
    expect(session.vars.vignettes ?? 0).toBe(0);
    expect(session.flags.alarm_sounded).toBe(true);

    // 3. the South Gate: the alarm, then B1 with its burst wave
    expect(saidHas('Devils at the South Gate')).toBe(true);
    expect(warps.at(-1)).toBe('ishetar-town 15,23');
    expect(shown('meris')).toBe(false);
    expect(shown('hrothgar')).toBe(true); // he has been in Gerty's all along
    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'hrothgar' });
    expect(saidHas('Not now, lad')).toBe(true);
    expect(services).toEqual([]); // no forge until the gate is held
    said.length = 0;
    const b1 = await fightNext(r, 'south-gate');
    expect(b1.units.filter((u) => u.defId === 'lemure')).toHaveLength(8); // 5 + the 3 that burst from the spined devil
    expect(saidHas('bursts apart')).toBe(true);
    expect(session.flags.gate_cleared).toBe(true);

    // 4. Meris's plea at Dirty Gerty's
    expect(warps.at(-1)).toBe('ishetar-town 7,15');
    expect(saidHas('Shut that door')).toBe(true); // Hrothgar and Meris speak first, so nobody stands silent
    expect(saidHas('hooded stranger')).toBe(true);
    expect(session.flags.plea_heard).toBe(true);
    expect(shown('meris') && shown('hrothgar')).toBe(true);

    // Meris has a word for the party until the Caldrows are home
    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'meris' });
    expect(saidHas('Please bring them home')).toBe(true);

    // Hrothgar's forge opens, and he speaks first the first time only
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'hrothgar' });
    expect(services).toEqual(['blacksmith']);
    expect(saidHas('shut the gate on devils')).toBe(true);
    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'hrothgar' });
    expect(saidHas('Back again')).toBe(true);
    expect(saidHas('shut the gate')).toBe(false);

    // the shrine at the lighthouse temple: Vespa asks, the party rests and the save menu opens
    session.party[0].hp = 1;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'vespa' });
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(services).toEqual(['blacksmith', 'blacksmith', 'save']);

    // 5. the shrine road
    await r.fire({ on: 'step', map: 'ishetar-town', x: 15, y: 1 });
    expect(warps.at(-1)).toBe('shrine-road 11,42');
    await r.fire({ on: 'enterMap', map: 'shrine-road' });
    expect(saidHas('hunting paths')).toBe(true);
    // the optional ogre toll (O1)
    expect(shown('ogre-toll', 'shrine-road')).toBe(true);
    answers = [1]; // refuse and fight
    await r.fire({ on: 'approach', map: 'shrine-road', entity: 'ogre-toll' });
    expect(saidHas('toll road')).toBe(true);
    await fightNext(r, 'ogre-toll');
    expect(session.flags.o1_cleared).toBe(true);
    expect(shown('ogre-toll', 'shrine-road')).toBe(false);
    // the first offering marker is a rest point
    session.party[1].hp = 1;
    await r.fire({ on: 'interact', map: 'shrine-road', entity: 'offering-1' });
    expect(session.party[1].hp).toBe(session.party[1].maxHp);

    // the shrine will not open before the den and the marker
    await r.fire({ on: 'step', map: 'shrine-road', x: 11, y: 5 });
    expect(battles).toEqual([]);
    expect(saidHas('Howls carry')).toBe(true);

    // 6. the Hellhound Den and the Thornsong fae
    await r.fire({ on: 'step', map: 'shrine-road', x: 19, y: 20 });
    expect(saidHas('Dogs. Big ones')).toBe(true);
    await fightNext(r, 'hellhound-den');
    expect(saidHas('We are the Thornsong')).toBe(true);
    expect(saidHas('Cut along the sternum')).toBe(true);
    expect(session.bag['hound-heart']).toBe(2);
    expect(session.flags.den_cleared).toBe(true);
    said.length = 0;
    await r.fire({ on: 'step', map: 'shrine-road', x: 11, y: 5 });
    expect(battles).toEqual([]);
    expect(saidHas('weathered marker')).toBe(true); // the den is done, the marker is not

    // the offering marker and Quetzi's boon
    await r.fire({ on: 'interact', map: 'shrine-road', entity: 'offering-2' });
    expect(saidHas('Hurry')).toBe(true);
    expect(session.bag['quetzi-boon']).toBe(1);
    await r.fire({ on: 'interact', map: 'shrine-road', entity: 'offering-2' });
    expect(session.bag['quetzi-boon']).toBe(1); // a second visit only rests

    // 7. the Oracle's Shrine: B3 with Vessan's phase change, then the rune
    await r.fire({ on: 'step', map: 'shrine-road', x: 12, y: 5 });
    expect(saidHas('I only wanted the child')).toBe(true);
    await fightNext(r, 'oracles-shrine');
    expect(saidHas('vast elk')).toBe(true); // the phase change, a round event
    expect(session.flags.oracle_cleared).toBe(true);
    expect(session.runes).toEqual(['rune-of-resolve']);

    // 8. Mickell, 9. the five surgery steps in the grove
    expect(saidHas('trees whispered')).toBe(true);
    expect(session.bag['hound-heart']).toBeUndefined();
    expect(warps.slice(-7)).toEqual(['ishetar-town 7,10', 'ishetar-town 5,9', 'ishetar-town 6,9', 'ishetar-town 8,9', 'ishetar-town 9,9', 'ishetar-town 10,9', 'ishetar-town 18,13']); // the maple, the five steps, Rowena
    for (const t of ['Left thread', 'Primal now', 'Warm tea first', 'the cut', 'soul-blade', 'It is closed']) expect(saidHas(t)).toBe(true);
    expect(session.flags.surgery_done).toBe(true);

    // 10. Rowena's briefing, then the bridge illustration
    expect(saidHas('The Empire is at war')).toBe(true);
    expect(illustrations).toEqual(['c1-opening', 'c1-rowena-harbor']);
    expect(session.flags.ch1_done).toBe(true);
    expect(shown('rowena') && shown('quetzi') && shown('mickell')).toBe(true);

    // the relearner opens at the library after the surgery (and Sombra left the grove)
    expect(shown('sombra-library')).toBe(true);
    expect(shown('sombra-maple')).toBe(false);
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(services.at(-1)).toBe('relearner');
    expect(saidHas('goes quiet')).toBe(true);

    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'meris' });
    expect(saidHas('They\'re home')).toBe(true);

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(4); // B1, the ogre toll, B2, B3
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);

    expect(partyMembers().length).toBe(5);
  });

  it('the ogre toll is a choice: pay in words (no fight), refuse (fight), or turn back (to the road below)', async () => {
    const toll = async (answer: number) => {
      replaceSession(newGameSession(c));
      battles.length = 0;
      warps.length = 0;
      said.length = 0;
      answers = [answer];
      await new StoryRunner(host()).fire({ on: 'approach', map: 'shrine-road', entity: 'ogre-toll' });
    };
    await toll(0);
    expect(battles).toEqual([]);
    expect(session.flags).toMatchObject({ o1_cleared: true, o1_paid: true });
    expect(saidHas('That is two')).toBe(true);
    await toll(2);
    expect(battles).toEqual([]);
    expect(session.flags.o1_cleared).toBeUndefined();
    expect(warps).toEqual(['shrine-road 11,30']);
    await toll(1);
    expect(battles).toEqual(['ogre-toll']);
  });

  it('the vignettes still work, and the alarm only ever sounds once', async () => {
    replaceSession(newGameSession(c));
    battles.length = 0;
    const r = new StoryRunner(host());
    for (const [x, y] of [[6, 21], [22, 8], [10, 16], [9, 18]]) await r.fire({ on: 'step', map: 'ishetar-town', x, y });
    expect(battles).toEqual(['south-gate']); // the fourth vignette
    battles.length = 0;
    expect(await r.fire({ on: 'step', map: 'ishetar-town', x: 16, y: 21 })).toBe(false); // already sounded
    await r.fire({ on: 'step', map: 'ishetar-town', x: 6, y: 21 });
    expect(battles).toEqual([]);
  });

  it('a defeat at the gate puts the party back on its feet and starts the fight again', async () => {
    replaceSession(newGameSession(c));
    battles.length = 0;
    session.party[0].knockedOut = true;
    session.party[0].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'south-gate' });
    expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
    expect(battles).toEqual(['south-gate']);
  });

  it('every Chapter 1 dialogue and illustration is used by some event', () => {
    const used = new Set<string>();
    const walk = (acts: StoryAction[]) => {
      for (const a of acts) {
        if (a.do === 'say' && a.dialogue) used.add(a.dialogue);
        if (a.do === 'illustration') used.add(a.id);
        if (a.do === 'if') {
          walk(a.then);
          walk(a.else ?? []);
        }
        if (a.do === 'ask') for (const ch of a.choices) walk(ch.then);
      }
    };
    for (const e of c.events) walk(e.actions);
    const unused = [...Object.keys(c.dialogue), ...Object.keys(c.illustrations)].filter((id) => id.startsWith('c1-') && !used.has(id));
    expect(unused).toEqual([]);
  });
});
