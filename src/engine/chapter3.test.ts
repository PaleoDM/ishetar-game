/**
 * CHAPTER 3 AS DATA, END TO END without Phaser: the story runner drives every beat of content/ishetar in story order,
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

describe('Chapter 3 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    replaceSession(newGameSession(c));
    Object.assign(session.flags, {
      gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
    });
    const r = new StoryRunner(host());

    // 1. back in town: the story says who to see, and the old Rowena, Meris and Sombra give way to the new ones
    await r.fire({ on: 'enterMap', map: 'ishetar-town' });
    expect(saidHas('Kareth Varn')).toBe(true);
    expect(saidHas('Lady Rowena waits by the monument')).toBe(true); // the nudge: the next step is visible
    expect(shown('rowena-c3')).toBe(true);
    expect(shown('rowena')).toBe(false);
    expect(shown('sombra-c3')).toBe(true);
    expect(shown('sombra-library')).toBe(false);
    expect(shown('meris-c3')).toBe(true);
    expect(shown('meris')).toBe(false);
    expect(shown('hrothgar')).toBe(true);
    expect(shown('hrothgar-barracks')).toBe(false);
    // the south road says it is not time yet, and Sombra sends the party to Rowena first
    warps.length = 0;
    await r.fire({ on: 'step', map: 'ishetar-town', x: 20, y: 23 });
    expect(saidHas('Nothing down here has a name yet')).toBe(true);
    expect(warps).toEqual([]);
    await fireAt(r, 'ishetar-town', 'interact', 'sombra-c3');
    expect(saidHas('Lady Rowena has a word for you first')).toBe(true);
    expect(session.flags.lily_found).toBeUndefined();

    // 2. Rowena, the vegepygmy alliance and the bastions (the hub's second stage)
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(saidHas('signed our ledger')).toBe(true);
    expect(saidHas('Pick your corners')).toBe(true);
    expect(session.flags.bastions_open).toBe(true);
    expect(session.vars['stage:ishetar-town']).toBe(2);
    expect(shown('hrothgar')).toBe(false); // Hrothgar moves to the barracks armory
    for (const id of ['hrothgar-barracks', 'jora-c3', 'sign-barracks', 'sign-garden', 'sign-maple']) expect(shown(id), id).toBe(true);
    await fireAt(r, 'ishetar-town', 'interact', 'hrothgar-barracks');
    expect(saidHas('The armory is mine now')).toBe(true);
    expect(services.at(-1)).toBe('blacksmith');
    services.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'hrothgar-barracks');
    expect(services.at(-1)).toBe('blacksmith');
    await fireAt(r, 'ishetar-town', 'interact', 'jora-c3');
    expect(session.bag.potion).toBeGreaterThanOrEqual(2); // the bag starts empty (D-148); 2 from Jora
    const stock = session.bag.potion;
    await fireAt(r, 'ishetar-town', 'interact', 'jora-c3'); // the stock is given once
    expect(session.bag.potion).toBe(stock);
    for (const sign of ['sign-barracks', 'sign-garden', 'sign-maple']) await fireAt(r, 'ishetar-town', 'interact', sign);
    expect(saidHas('Hrothgar drills at dawn')).toBe(true);

    // 3. the library: Sombra and Meris found the Lily; the relearner is offered; then Sombra leaves for the bank
    said.length = 0;
    answers = [0];
    await fireAt(r, 'ishetar-town', 'interact', 'meris-c3');
    expect(saidHas('Forty years old')).toBe(true);
    expect(saidHas('meet you at the bank')).toBe(true);
    expect(services.at(-1)).toBe('relearner');
    expect(session.flags.lily_found).toBe(true);
    expect(shown('sombra-c3')).toBe(false);
    said.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'meris-c3');
    expect(saidHas('older than the town')).toBe(true);
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(saidHas('bring the librarian back')).toBe(true);

    // 4. the south gate now leads to the river
    await r.fire({ on: 'step', map: 'ishetar-town', x: 21, y: 23 });
    expect(warps.at(-1)).toBe('myreshade 12,2');
    said.length = 0;
    await r.fire({ on: 'enterMap', map: 'myreshade' });
    expect(saidHas('broken bridge')).toBe(true);
    expect(saidHas('Sombra waits at the bank')).toBe(true);
    expect(shown('sombra-bank', 'myreshade')).toBe(true);

    // 5. the crocodiles can wait: the bank first, where Thump settles bridge or ford and Sombra joins
    battles.length = 0;
    said.length = 0;
    await fireAt(r, 'myreshade', 'approach', 'croc-pack');
    expect(saidHas("Best to hear Sombra's plan first")).toBe(true);
    expect(battles).toEqual([]);
    await fireAt(r, 'myreshade', 'interact', 'sombra-bank');
    expect(saidHas('Water Walk')).toBe(true);
    expect(session.flags.ford_ready).toBe(true);
    expect(session.guest?.id).toBe('sombra');
    expect(battleParty()).toHaveLength(6);
    expect(shown('sombra-bank', 'myreshade')).toBe(false);

    // 6. B6 on the river, with Sombra in the guest seat
    said.length = 0;
    await fireAt(r, 'myreshade', 'approach', 'snake-pack');
    expect(saidHas('learned to hate')).toBe(true);
    const b6 = await fightNext(r, 'myreshade-river');
    expect(b6.units.filter((u) => u.side === 'hero')).toHaveLength(6);
    expect(b6.units.filter((u) => u.defId === 'giant-crocodile')).toHaveLength(3);
    expect(b6.units.filter((u) => u.defId === 'giant-snake')).toHaveLength(3);
    expect(saidHas('holding up the river')).toBe(true); // Sombra's save, at round 2
    expect(saidHas('nobody fights alone')).toBe(true);
    expect(session.flags.b6_done).toBe(true);
    expect(warps.at(-1)).toBe('myreshade 12,16');
    expect(shown('croc-pack', 'myreshade')).toBe(false);
    expect(shown('snake-pack', 'myreshade')).toBe(false);
    expect(session.guest?.id).toBe('sombra'); // the seat stays full until she vanishes

    // 7. the satyrs on the switchbacks
    expect(shown('satyrs-a', 'myreshade')).toBe(true);
    await fireAt(r, 'myreshade', 'approach', 'satyrs-a');
    expect(saidHas('What would he fetch')).toBe(true);
    expect(saidHas('pressure point')).toBe(true);
    await fireAt(r, 'myreshade', 'approach', 'satyrs-b');
    expect(saidHas('sing it in the dark')).toBe(true);
    expect(shown('satyrs-a', 'myreshade') || shown('satyrs-b', 'myreshade')).toBe(false);
    await r.fire({ on: 'step', map: 'myreshade', x: 12, y: 35 });
    expect(warps.at(-1)).toBe('restful-lily 13,22');

    // 8. the Lily: the arrival, then the gate. Nothing else stands about until Saeth has spoken
    said.length = 0;
    await r.fire({ on: 'enterMap', map: 'restful-lily' });
    expect(saidHas('not one wilted leaf')).toBe(true);
    expect(saidHas('A porter waits at the gate')).toBe(true);
    for (const id of ['azirsa', 'ambrosia', 'th0l', 'cyrena']) expect(shown(id, 'restful-lily'), id).toBe(false);
    session.party[0].hp = 1;
    await fireAt(r, 'restful-lily', 'interact', 'saeth');
    expect(saidHas('Detect Magic')).toBe(true);
    expect(saidHas('Morning')).toBe(true);
    expect(session.flags.gate_done).toBe(true);
    expect(session.party[0].hp).toBe(session.party[0].maxHp); // the night's rest
    for (const id of ['azirsa', 'ambrosia', 'th0l', 'cyrena']) expect(shown(id, 'restful-lily'), id).toBe(true);
    await fireAt(r, 'restful-lily', 'interact', 'cheeks');
    expect(saidHas('Leave. While you can still count')).toBe(true);
    // the springs rest and save, any time
    answers = [0];
    await fireAt(r, 'restful-lily', 'interact', 'springs');
    expect(services.at(-1)).toBe('save');

    // 9. a morning of investigation: five clues, and the fifth brings the cliffhanger
    for (const [ent, line] of [['azirsa', 'That is a meal'], ['ambrosia', 'sparrow lands'], ['th0l', 'eating my memory'], ['cyrena', 'their larder']] as const) {
      said.length = 0;
      await fireAt(r, 'restful-lily', 'interact', ent);
      expect(saidHas(line), ent).toBe(true);
    }
    expect(session.vars.clues).toBe(4);
    expect(session.flags.ch3_done).toBeUndefined();
    said.length = 0;
    await fireAt(r, 'restful-lily', 'interact', 'azirsa'); // a repeat is a short line, and counts for nothing
    expect(session.vars.clues).toBe(4);
    expect(saidHas('You are doing so well')).toBe(true);
    said.length = 0;
    await fireAt(r, 'restful-lily', 'interact', 'portraits');
    expect(saidHas('Sombra has not come down')).toBe(true);
    expect(saidHas('single white lily')).toBe(true);
    expect(session.guest).toBeNull(); // the guest seat empties when she vanishes
    expect(session.flags).toMatchObject({ sombra_missing: true, ch3_done: true });
    expect(shown('tracks', 'restful-lily')).toBe(true); // the hand-off to Chapter 4: the trail to the shrine
    expect(partyMembers().length).toBe(5);
    said.length = 0;
    await fireAt(r, 'restful-lily', 'interact', 'tracks');
    expect(saidHas('locked shrine door')).toBe(true);
    // the way back to town stays open
    await r.fire({ on: 'step', map: 'restful-lily', x: 14, y: 23 });
    expect(warps.at(-1)).toBe('myreshade 12,34');
    await r.fire({ on: 'step', map: 'myreshade', x: 11, y: 0 });
    expect(warps.at(-1)).toBe('ishetar-town 21,22');

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(1);
    expect(drops[0].length).toBeGreaterThanOrEqual(1);
  });

  it('a defeat in B6 or B7 puts the party back on its feet and starts it again', async () => {
    for (const enc of ['myreshade-river', 'shrine-cellar']) {
      replaceSession(newGameSession(c));
      battles.length = 0;
      session.party[0].knockedOut = true;
      session.party[0].hp = 0;
      await new StoryRunner(host()).fire({ on: 'defeat', encounter: enc });
      expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
      expect(battles).toEqual([enc]);
    }
  });

  it('B7, the shrine cellar, is a built stretch fight for the founders (Chapter 4 wires its entry)', async () => {
    replaceSession(newGameSession(c));
    const s = createBattle('shrine-cellar', battleParty(), session.bag);
    expect(s.units.filter((u) => u.side === 'enemy').map((u) => u.defId).sort()).toEqual(['cursed-solara', 'cursed-sylvari']);
    said.length = 0;
    await new StoryRunner(host()).fire({ on: 'round', encounter: 'shrine-cellar', round: 3 });
    expect(saidHas('hurls a lamp')).toBe(true);
    // only the Chapter 3 'tracks' signpost (through Chapter 4's descent event) starts it, and its own retry after a defeat
    const starters = c.events.filter((e) => JSON.stringify(e.actions).includes('"startBattle","encounter":"shrine-cellar"'));
    expect(starters.map((e) => e.id)).toEqual(['c3-b7-defeat', 'c4-shrine-descent']);
  });

  it('Sombra is a guest hero who crits on 19, the crocodiles root what they bite, and Water Walk is walkable', () => {
    expect(c.heroes.sombra.guest).toBe(true);
    expect(c.heroes.sombra.traits).toContainEqual({ kind: 'crit-range', min: 19 });
    expect(c.abilities['croc-roll'].condition).toMatchObject({ id: 'rooted' });
    expect(c.terrain.waterWalk.kind).toBe('open');
    expect(c.encounters['myreshade-river'].difficulty).toBe('normal');
    expect(c.encounters['shrine-cellar'].difficulty).toBe('hard');
  });

  it('every Chapter 3 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c3-') && !used.has(id))).toEqual([]);
  });
});
