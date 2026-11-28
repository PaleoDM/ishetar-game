/**
 * CHAPTER 4 AS DATA, END TO END without Phaser: the story runner drives every beat of content/ishetar in story order,
 * on the real maps, events, dialogue and encounters. Battles are resolved as won by a helper that plays the battle triggers
 * (battleStart, round, unitDown) through the same runner and rules the battle scene uses. The campaign is still "building"
 * (Q-17 flips it), so until then it is promoted to a playable Campaign here, in memory, from its own start and defeatSpot.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign, type StoryAction } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { testCampaignFiles } from '../campaign/testing';
import { checkOutcome, concludeBattle, conditionTag, createBattle, createRng, spawnWave, defeatTag } from '../rules';
import { applyHeroProgress, battleParty, newGameSession, replaceSession, session } from './session';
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

const shown = (id: string, map = 'restful-lily') => {
  const e = c.maps[map].entities.find((x) => x.id === id)!;
  return !e.when || evalCondition(e.when, session);
};
const saidHas = (text: string) => said.some((s) => s.includes(text));
const fireAt = (r: StoryRunner, map: string, kind: 'interact' | 'approach', entity: string) => r.fire({ on: kind, map, entity });
/** Units that carry a condition, by tag, in the battle the last winBattle played. */
const conditioned: string[] = [];

/** Play a battle's story triggers and win it: every enemy goes down in turn, waves arrive on their own. */
async function winBattle(id: string) {
  const s = createBattle(id, battleParty(), session.bag);
  const bh: StoryHost = {
    ...host(),
    battle: {
      spawnWave: async (w) => void spawnWave(s, w),
      defeatTag: async (t) => void defeatTag(s, t),
      applyCondition: async (tag, cond, turns) => {
        for (const uid of conditionTag(s, tag, cond, turns)) conditioned.push(`${tag}:${cond}:${uid}`);
      },
    },
  };
  const r = new StoryRunner(bh);
  await r.fire({ on: 'battleStart', encounter: id });
  for (let round = 1; round <= 3; round++) {
    s.round = round;
    await r.fire({ on: 'round', encounter: id, round });
  }
  const seen = new Set<string>();
  for (let guard = 0; guard < 20 && checkOutcome(s) === 'ongoing'; guard++) {
    for (const u of s.units.filter((x) => x.side === 'enemy' && !x.knockedOut && !x.fled)) {
      seen.add(u.defId);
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
  return { s, seen };
}

async function fightNext(r: StoryRunner, expected: string) {
  expect(battles.at(-1)).toBe(expected);
  battles.length = 0;
  const out = await winBattle(expected);
  await r.fire({ on: 'victory', encounter: expected });
  return out;
}

describe('Chapter 4 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    replaceSession(newGameSession(c));
    Object.assign(session.flags, {
      gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
      bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, satyrs_a_done: true, satyrs_b_done: true, gate_done: true,
      clue_azirsa: true, clue_ambrosia: true, clue_th0l: true, clue_cyrena: true, clue_portraits: true, sombra_missing: true, ch3_done: true,
    });
    session.vars.clues = 5;
    session.position = { map: 'restful-lily', x: 8, y: 10, facing: 'left' };
    const r = new StoryRunner(host());

    // 1. Chapter 3's last beat leaves the way in: the tracks. "Not yet" starts nothing
    expect(shown('tracks')).toBe(true);
    expect(shown('morgana')).toBe(false);
    expect(shown('sombra-lily')).toBe(false);
    answers = [1];
    await fireAt(r, 'restful-lily', 'interact', 'tracks');
    expect(battles).toEqual([]);
    expect(saidHas('The prints will keep')).toBe(true);
    // before the cellar the relearner stands in for Sombra: Meris
    answers = [];
    await fireAt(r, 'ishetar-town', 'interact', 'meris-c3');
    expect(saidHas('Sombra\'s gone and I know her shelf')).toBe(true);
    expect(services.at(-1)).toBe('relearner');
    services.length = 0;

    // 2. B7, the Shrine Cellar: the portrait is destroyed in round 3 and weakens both founders
    answers = [0];
    said.length = 0;
    await fireAt(r, 'restful-lily', 'interact', 'tracks');
    expect(saidHas('fresh white lily')).toBe(true);
    expect(saidHas('Eyes down')).toBe(true);
    const b7 = await fightNext(r, 'shrine-cellar');
    expect(b7.seen).toEqual(new Set(['cursed-sylvari', 'cursed-solara']));
    expect(saidHas('hurls a lamp')).toBe(true);
    expect(conditioned.filter((x) => x.startsWith('medusa:exposed'))).toHaveLength(1);
    expect(conditioned.filter((x) => x.startsWith('lamia:frail'))).toHaveLength(1);
    expect(saidHas('Whoever you are, thank you')).toBe(true);
    expect(session.flags.b7_done).toBe(true);
    expect(warps.at(-1)).toBe('lily-shrine 7,6');
    // the founders stand in the shrine; the tracks now open the door instead of the cellar
    for (const id of ['sylvari', 'solara']) expect(shown(id, 'lily-shrine'), id).toBe(true);
    expect(shown('sombra-lily')).toBe(true); // Sombra is found, in the house, and not herself
    expect(shown('morgana')).toBe(false); // Morgana waits for the plan

    // 3. the founders' story and the plan
    said.length = 0;
    await fireAt(r, 'lily-shrine', 'interact', 'sylvari');
    expect(saidHas('Three sisters came to stay')).toBe(true);
    expect(saidHas('Morgana paints')).toBe(true);
    expect(saidHas('I\'ll sit for her portrait')).toBe(true);
    expect(session.flags.plan_made).toBe(true);
    expect(shown('morgana')).toBe(true);
    said.length = 0;
    await fireAt(r, 'lily-shrine', 'interact', 'solara'); // a repeat is a short line
    expect(saidHas('The portraits listen')).toBe(true);
    await r.fire({ on: 'step', map: 'lily-shrine', x: 8, y: 10 });
    expect(warps.at(-1)).toBe('restful-lily 8,10');
    said.length = 0;
    await fireAt(r, 'restful-lily', 'interact', 'sombra-lily');
    expect(saidHas('loveliest guest')).toBe(true);
    await fireAt(r, 'restful-lily', 'interact', 'tracks');
    expect(warps.at(-1)).toBe('lily-shrine 7,9'); // the door is open now
    expect(battles).toEqual([]);

    // 4. B8, the Portrait Sitting: Morgana sits Vicas, and the coven shows its faces
    said.length = 0;
    await fireAt(r, 'restful-lily', 'interact', 'morgana');
    expect(saidHas('Chin up. Perfect.')).toBe(true);
    expect(saidHas('Greensong has been listening')).toBe(true);
    const start = createBattle('portrait-sitting', battleParty(), session.bag);
    expect(start.units.filter((u) => u.side === 'enemy').map((u) => u.defId).sort()).toEqual(['azirsa-hag', 'gargoyle', 'greensong', 'morty']);
    expect(start.units.some((u) => u.side === 'enemy' && u.tag === 'morgana')).toBe(false); // wave 2
    session.party[0].hp = 3; // the coven is a hard night: the party goes in worn, the springs wait outside
    const b8 = await fightNext(r, 'portrait-sitting');
    expect([...b8.seen].sort()).toEqual(['azirsa-hag', 'gargoyle', 'greensong', 'hyena', 'morgana-hag', 'morty']);
    expect(saidHas('holy ground steadies')).toBe(true);
    expect(saidHas('turns into a hyena')).toBe(true);
    expect(saidHas('glamour thins')).toBe(true); // the first hyena down shows Morgana (P-21)
    expect(saidHas('diplomatic immunity')).toBe(true);
    expect(saidHas('Why are my hands full of rocks')).toBe(true);
    expect(saidHas('sun and a moon')).toBe(true);
    expect(session.flags).toMatchObject({ b8_done: true, sombra_found: true });
    expect(session.bag['joys-shards']).toBe(1);
    expect(session.runes).toContain('rune-of-the-mosaic');
    expect(c.runes['rune-of-the-mosaic']).toMatchObject({ stat: 'magic', amount: 1 });
    expect(warps.at(-1)).toBe('restful-lily 8,10');
    expect(session.guest).toBeNull(); // Sombra goes home to her books, not into the guest seat
    for (const id of ['morgana', 'sombra-lily', 'azirsa', 'portraits']) expect(shown(id), id).toBe(false); // the coven and the portraits are gone

    // 5. the gifts, in any order: the boomerang, the armor, and Th0l's memory; the third opens the roots
    expect(session.flags.rootlink).toBeUndefined();
    said.length = 0;
    await fireAt(r, 'restful-lily', 'interact', 'ambrosia');
    expect(saidHas('Take a bough')).toBe(true);
    expect(session.gear).toContain('ambrosia-boomerang');
    await fireAt(r, 'restful-lily', 'interact', 'ambrosia'); // given once
    expect(session.gear.filter((g) => g === 'ambrosia-boomerang')).toHaveLength(1);
    expect(saidHas('The shade is yours')).toBe(true);
    await fireAt(r, 'restful-lily', 'interact', 'cyrena');
    expect(session.gear).toContain('anglers-armor');
    expect(session.flags.ch4_done).toBeUndefined();
    await fireAt(r, 'restful-lily', 'interact', 'th0l');
    expect(saidHas('And her name. Joy.')).toBe(true);
    expect(session.vars.gifts).toBe(3);
    expect(session.flags).toMatchObject({ rootlink: true, ch4_done: true });
    expect(shown('root-lily')).toBe(true);
    expect(shown('root-town', 'ishetar-town')).toBe(true);
    answers = [0];
    await fireAt(r, 'restful-lily', 'interact', 'springs'); // Greater Restoration: rest and save
    expect(services.at(-1)).toBe('save');
    // Ambrosia's gear is real gear
    expect(c.gear['anglers-armor'].traits).toContainEqual({ kind: 'move-cost', terrainKind: 'water', cost: 1 });
    expect(c.gear['ambrosia-boomerang'].traits).toContainEqual({ kind: 'crit-range', min: 19 });

    // 6. the root link home, and the hand-off to Chapter 5: Rowena and the Duchess's letter
    answers = [0];
    await fireAt(r, 'restful-lily', 'interact', 'root-lily');
    expect(warps.at(-1)).toBe('ishetar-town 28,10');
    said.length = 0;
    await r.fire({ on: 'enterMap', map: 'ishetar-town' });
    expect(saidHas('sealed letter')).toBe(true);
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(saidHas('Emberspost')).toBe(true);
    expect(session.flags.ch5_hook).toBe(true);
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(saidHas('Duchess\'s letter is on my desk')).toBe(true);
    answers = [0];
    await fireAt(r, 'ishetar-town', 'interact', 'root-town'); // and back through the roots
    expect(warps.at(-1)).toBe('restful-lily 4,13');

    // 7. Sombra is back at the library, and the relearner is hers again
    expect(shown('sombra-c4', 'ishetar-town')).toBe(true);
    expect(shown('sombra-c3', 'ishetar-town')).toBe(false);
    services.length = 0;
    said.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'sombra-c4');
    expect(saidHas('plain clothes')).toBe(true);
    expect(services.at(-1)).toBe('relearner');
    await fireAt(r, 'ishetar-town', 'interact', 'meris-c3');
    expect(saidHas('Sombra\'s back at her shelves')).toBe(true);

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(2);
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);
  });

  it('a defeat in B8 puts the party back on its feet and starts it again', async () => {
    replaceSession(newGameSession(c));
    battles.length = 0;
    session.party[0].knockedOut = true;
    session.party[0].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'portrait-sitting' });
    expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
    expect(battles).toEqual(['portrait-sitting']);
  });

  it('B8 is a built boss fight: a boss tier, a Morgana who flees at 0 HP, hyenas from the fallen hags', () => {
    const e = c.encounters['portrait-sitting'];
    expect(e.difficulty).toBe('boss');
    expect(e.waves[0].trigger.type).toBe('cleared');
    expect(e.waves[0].enemies.map((x) => x.monster).sort()).toEqual(['hyena', 'hyena', 'morgana-hag']);
    expect(c.monsters['morgana-hag'].fleesAtZero).toBe(true);
    expect(e.waves[0].enemies.find((x) => x.tag === 'morgana')?.hidden).toEqual(['ability', 'adjacent']); // invisible until Revealing Light, a sighting or the first hyena down (P-21)
    expect(c.encounters['shrine-cellar'].difficulty).toBe('hard');
    // holy ground steadies the party (the battle map has some: art/maps.test.ts walks it)
    expect(c.terrain.holy.resilience).toBe(1);
  });

  it('applyCondition works only in battle events, and the portrait event uses it on the founders by tag', () => {
    const portrait = c.events.find((x) => x.id === 'c3-b7-portrait')!;
    const tags = portrait.actions.filter((a) => a.do === 'applyCondition').map((a) => (a.do === 'applyCondition' ? `${a.tag}:${a.condition}` : ''));
    expect(tags).toEqual(['medusa:exposed', 'medusa:frail', 'lamia:exposed', 'lamia:frail']);
  });

  it('every Chapter 4 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c4-') && !used.has(id))).toEqual([]);
  });
});
