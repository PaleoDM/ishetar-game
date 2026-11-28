/**
 * CHAPTER 2 AS DATA, END TO END without Phaser: the story runner drives every beat of content/ishetar in story order,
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

const fireAt = (r: StoryRunner, map: string, kind: 'interact' | 'approach', entity: string) => r.fire({ on: kind, map, entity });

describe('Chapter 2 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    replaceSession(newGameSession(c));
    Object.assign(session.flags, { gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true });
    const r = new StoryRunner(host());

    // 1. the departure: Pinto stands at the cart in town; "Not yet" stays, "Set out" goes
    expect(shown('pinto')).toBe(true);
    answers = [1];
    await fireAt(r, 'ishetar-town', 'interact', 'pinto');
    expect(saidHas('Keeper Vespa')).toBe(true);
    expect(saidHas('humming')).toBe(true);
    expect(session.bag['holy-water']).toBe(1);
    expect(warps).toEqual([]);
    answers = [0];
    said.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'pinto');
    expect(saidHas('Keeper Vespa')).toBe(false); // the send-off plays once
    expect(warps.at(-1)).toBe('red-vale 12,38');
    await r.fire({ on: 'enterMap', map: 'red-vale' });
    expect(saidHas('Red Vale')).toBe(true);

    // 2. the banner's dead hold the road; routing them opens it (and the village road)
    expect(shown('banner-dead', 'red-vale')).toBe(true);
    await fireAt(r, 'red-vale', 'approach', 'banner-dead');
    expect(saidHas('Rest. You are not forgotten')).toBe(true);
    expect(shown('banner-dead', 'red-vale')).toBe(false);
    // the hidden rune in the crater, taken once
    await fireAt(r, 'red-vale', 'interact', 'crater-glint');
    await fireAt(r, 'red-vale', 'interact', 'crater-glint');
    expect(session.runes).toEqual(['rune-of-the-crater']);
    // the devils will not be passed before the oath
    battles.length = 0;
    await fireAt(r, 'red-vale', 'approach', 'devil-pack');
    expect(saidHas('the village comes first')).toBe(true);
    expect(session.flags.pike_done).toBeUndefined();

    // 3. the village: the arrival, then Sprigg's deal and Pinto staying
    await r.fire({ on: 'step', map: 'red-vale', x: 25, y: 24 });
    expect(warps.at(-1)).toBe('vegepygmy-village 11,10');
    await r.fire({ on: 'enterMap', map: 'vegepygmy-village' });
    expect(saidHas('winter crops')).toBe(true);
    expect(saidHas('Sprigg waits by the fire')).toBe(true); // the nudge: the next step is visible
    await fireAt(r, 'vegepygmy-village', 'interact', 'sprigg');
    expect(saidHas('A brand glows')).toBe(true);
    expect(session.flags).toMatchObject({ oath_sworn: true, pinto_stays: true });
    expect(shown('pinto-village', 'vegepygmy-village')).toBe(true);
    expect(shown('pinto')).toBe(false); // he stays behind
    // Sprigg offers rest, save and the relearner afterwards
    session.party[0].hp = 1;
    answers = [0];
    await fireAt(r, 'vegepygmy-village', 'interact', 'sprigg');
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(services.at(-1)).toBe('save');
    answers = [1];
    await fireAt(r, 'vegepygmy-village', 'interact', 'sprigg');
    expect(services.at(-1)).toBe('relearner');
    await r.fire({ on: 'step', map: 'vegepygmy-village', x: 11, y: 12 });
    expect(warps.at(-1)).toBe('red-vale 24,24');

    // 4. Pike Field, Kareth, the obelisk and the night the skyrock falls
    await fireAt(r, 'red-vale', 'approach', 'devil-pack');
    expect(saidHas('Moonlight') || saidHas('moonlight')).toBe(true);
    expect(saidHas('How?')).toBe(true);
    expect(shown('devil-pack', 'red-vale')).toBe(false);
    expect(shown('kareth', 'red-vale')).toBe(true);
    // the pool will not speak before the obelisk is read
    await fireAt(r, 'red-vale', 'approach', 'pool-spirits');
    expect(saidHas('obelisk by the path')).toBe(true);
    expect(battles).toEqual([]);
    await fireAt(r, 'red-vale', 'interact', 'obelisk');
    expect(saidHas('worms will follow')).toBe(true);
    expect(saidHas('streak of fire')).toBe(true);
    expect(session.flags.skyrock).toBe(true);

    // 5. the pool, Sprigg joins (the guest seat), B4
    said.length = 0;
    await fireAt(r, 'red-vale', 'approach', 'pool-spirits');
    expect(saidHas('Hollow')).toBe(true);
    expect(session.guest?.id).toBe('sprigg');
    expect(battleParty()).toHaveLength(6);
    const b4 = await fightNext(r, 'breached-hollow');
    expect(b4.units.filter((u) => u.side === 'hero')).toHaveLength(6);
    expect(b4.units.filter((u) => u.defId === 'grue')).toHaveLength(5); // 3 + the 2 of the back-line wave
    expect(saidHas('peel off the dark')).toBe(true);
    expect(saidHas('Dawncatcher')).toBe(true);
    expect(saidHas('So does falling down stairs')).toBe(true); // the night camp
    expect(session.guest).toBeNull();
    expect(session.flags.b4_done).toBe(true);
    expect(shown('pool-spirits', 'red-vale')).toBe(false);

    // 6. Kareth's lieutenant at the Braided Stream, B5, the eulogy and Kareth's rest
    expect(shown('stream-marker', 'red-vale')).toBe(true);
    said.length = 0;
    await fireAt(r, 'red-vale', 'approach', 'stream-marker');
    expect(saidHas("Warden's ford")).toBe(true);
    await fightNext(r, 'braided-stream');
    expect(saidHas('Every round he knits himself whole')).toBe(true); // the hint at the start of B5
    expect(session.bag['holy-water']).toBeUndefined(); // used or not, the flask is spent by the victory scene
    expect(saidHas('bad puns and good bread')).toBe(true);
    expect(saidHas('set it down')).toBe(true);
    expect(session.runes).toEqual(['rune-of-the-crater', 'rune-of-release']);
    expect(session.flags).toMatchObject({ b5_done: true, ch2_done: true });
    expect(warps.at(-1)).toBe('vegepygmy-village 8,9');
    expect(shown('kareth', 'red-vale')).toBe(false);
    expect(shown('stream-marker', 'red-vale')).toBe(false);
    expect(saidHas('winter to carry')).toBe(true);

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(2);
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);
    expect(partyMembers().length).toBe(5);
  });

  it('a defeat in either fight puts the party back on its feet and starts it again', async () => {
    for (const enc of ['breached-hollow', 'braided-stream']) {
      replaceSession(newGameSession(c));
      battles.length = 0;
      session.party[0].knockedOut = true;
      session.party[0].hp = 0;
      await new StoryRunner(host()).fire({ on: 'defeat', encounter: enc });
      expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
      expect(battles).toEqual([enc]);
    }
  });

  it('Sprigg is a guest hero with a three-ability learnset and the lieutenant regenerates until doused', () => {
    expect(c.heroes.sprigg.guest).toBe(true);
    const lt = c.monsters['kareths-lieutenant'];
    expect(lt.traits).toContainEqual({ kind: 'regenerate', amount: 2 });
    expect(c.items['holy-water']).toMatchObject({ douse: true, kind: 'consumable' });
    expect(Object.keys(c.gear).filter((g) => ['dawncatcher', 'verity-edge', 'warden-helm'].includes(g)).sort()).toEqual(['dawncatcher', 'verity-edge', 'warden-helm']);
  });

  it('every Chapter 2 dialogue is used by some event', () => {
    const used = new Set<string>();
    const walk = (acts: StoryAction[]) => {
      for (const a of acts) {
        if (a.do === 'say' && a.dialogue) used.add(a.dialogue);
        if (a.do === 'if') {
          walk(a.then);
          walk(a.else ?? []);
        }
        if (a.do === 'ask') for (const ch of a.choices) walk(ch.then);
      }
    };
    for (const e of c.events) walk(e.actions);
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c2-') && !used.has(id))).toEqual([]);
  });
});
