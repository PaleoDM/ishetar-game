/**
 * CHAPTER 6 AS DATA, END TO END without Phaser (same harness as chapter5.test.ts): the story runner drives every beat of
 * Chapter 6 in story order, on the real maps, events, dialogue and encounters. It starts from the end of Chapter 5 and ends
 * on the Shooting Star, the hand-off to Chapter 7.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign, type StoryAction } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { checkOutcome, concludeBattle, conditionTag, createBattle, createRng, defeatTag, learnedAbilities, spawnWave } from '../rules';
import { setArtCatalog } from './art';
import { applyHeroProgress, battleParty, newGameSession, replaceSession, session } from './session';
import { evalCondition } from './story/conditions';
import { StoryRunner, type StoryHost } from './story/runner';

let c: Campaign;
const said: string[] = [];
const warps: string[] = [];
const battles: string[] = [];
let answers: number[] = [];
const drops: string[][] = [];
const asleep: string[] = [];

const host = (): StoryHost => ({
  say: async (lines) => void said.push(...lines.map((l) => l.text)),
  ask: async () => answers.shift() ?? 0,
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async () => undefined,
  field: {
    moveEntity: async () => undefined,
    faceEntity: () => undefined,
    warp: async (map, x, y, f) => {
      warps.push(`${map} ${x},${y}`);
      session.position = { map, x, y, facing: f ?? 'down' };
    },
    startBattle: (enc) => void battles.push(enc),
    save: async () => undefined,
    openService: async () => undefined,
  },
});

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  if (r.campaign) c = r.campaign;
  else {
    expect(r.errors).toEqual([]);
    const b = r.building!;
    c = { ...b, manifest: { ...b.manifest, start: b.manifest.start!, defeatSpot: b.manifest.defeatSpot! } } as Campaign;
  }
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files['art/catalog.json']));
});

const shown = (id: string, map: string) => {
  const e = c.maps[map].entities.find((x) => x.id === id)!;
  return !e.when || evalCondition(e.when, session);
};
const saidHas = (text: string) => said.some((s) => s.includes(text));
const fireAt = (r: StoryRunner, map: string, kind: 'interact' | 'approach', entity: string) => r.fire({ on: kind, map, entity });
const stepOn = (r: StoryRunner, map: string, x: number, y: number) => r.fire({ on: 'step', map, x, y });

/** Play a battle's story triggers and win it. Sleep conditions the story applies are recorded. */
async function winBattle(id: string, rounds = 4) {
  const s = createBattle(id, battleParty(), session.bag);
  const bh: StoryHost = {
    ...host(),
    battle: {
      spawnWave: async (w) => void spawnWave(s, w),
      defeatTag: async (t) => void defeatTag(s, t),
      reveal: async () => undefined,
      applyCondition: async (tag, cond, turns) => void asleep.push(`${tag}:${cond}:${turns}:${conditionTag(s, tag, cond, turns).length}`),
    },
  };
  const r = new StoryRunner(bh);
  await r.fire({ on: 'battleStart', encounter: id });
  for (let round = 1; round <= rounds; round++) {
    s.round = round;
    await r.fire({ on: 'round', encounter: id, round });
  }
  const seen = new Set<string>();
  const guest = s.units.some((u) => u.side === 'hero' && u.defId === 'lady-rowena');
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
  return { s, seen, guest };
}

async function fightNext(r: StoryRunner, expected: string) {
  expect(battles.at(-1)).toBe(expected);
  battles.length = 0;
  const out = await winBattle(expected);
  await r.fire({ on: 'victory', encounter: expected });
  return out;
}

const endOfChapter5 = () => {
  replaceSession(newGameSession(c));
  Object.assign(session.flags, {
    gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
    bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, gate_done: true, sombra_missing: true, ch3_done: true,
    b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true,
    festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true,
  });
  session.party.forEach((h) => (h.level = 6)); // what B10 gets the party to
  session.position = { map: 'goldwarren', x: 9, y: 33, facing: 'down' };
};

describe('Chapter 6 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    endOfChapter5();
    const r = new StoryRunner(host());
    const P = 'emberspost-palace';

    // 1. the palace in mourning: the Duchess, the dukes, the healers and One-Eye are gone from the map; Hiccup's flash
    for (const id of ['duchess', 'simbon', 'kirin', 'xona', 'assam', 'stablemaster', 'one-eye']) expect(shown(id, P), id).toBe(false);
    for (const id of ['handmaiden', 'flagstone']) expect(shown(id, P), id).toBe(id === 'handmaiden');
    await r.fire({ on: 'enterMap', map: P });
    expect(saidHas('Assam is gone, and Xona ran past me')).toBe(true);
    expect(session.flags.c6_arrived).toBe(true);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: P }); // it does not play twice
    expect(said).toEqual([]);

    // 2. the flagstone: Azrael falls into the spy passages
    expect(shown('flagstone', P)).toBe(true);
    expect(shown('augury-bowl', P)).toBe(false);
    await fireAt(r, P, 'interact', 'flagstone');
    expect(saidHas('Of course it is a slide')).toBe(true);
    expect(warps.at(-1)).toBe('palace-passages 2,2');
    // the grinding station, the rune alcove (R5, a hidden Speed rune), then the scarab and Vicas's confession
    await fireAt(r, 'palace-passages', 'interact', 'grinder');
    expect(saidHas('Somebody planned to be dead')).toBe(true);
    await fireAt(r, 'palace-passages', 'interact', 'alcove');
    expect(session.runes).toContain('rune-of-the-passages');
    expect(c.runes['rune-of-the-passages']).toMatchObject({ stat: 'speed', amount: 1 });
    await fireAt(r, 'palace-passages', 'interact', 'alcove'); // only once
    expect(session.runes.filter((x) => x === 'rune-of-the-passages')).toHaveLength(1);
    await fireAt(r, 'palace-passages', 'interact', 'scarab');
    expect(saidHas('I should have said why')).toBe(true);
    expect(session.bag['golden-scarab']).toBe(1);
    expect(session.flags).toMatchObject({ scarab_found: true, vicas_confessed: true });
    await fireAt(r, 'palace-passages', 'interact', 'scarab'); // only once
    expect(session.bag['golden-scarab']).toBe(1);
    await stepOn(r, 'palace-passages', 1, 1);
    expect(warps.at(-1)).toBe('emberspost-palace 6,7'); // the ladder leads back to the temple

    // 3. Augury at the bowl: assassins are moving on Parliament
    expect(shown('augury-bowl', P)).toBe(true);
    answers = [1];
    await fireAt(r, P, 'interact', 'augury-bowl');
    expect(saidHas('The Mushin Majilis, in session')).toBe(true);
    expect(session.flags.augury_done).toBeUndefined(); // "Not yet" starts nothing
    answers = [0];
    said.length = 0;
    await fireAt(r, P, 'interact', 'augury-bowl');
    expect(session.flags.augury_done).toBe(true);
    expect(warps.at(-1)).toBe('majilis-lobby 9,10');
    expect(saidHas('My cousins are inside')).toBe(true);
    expect(shown('carriage', P)).toBe(true);

    // 4. the lobby: the south door holds until the chamber is quiet; Rowena starts B11
    await stepOn(r, 'majilis-lobby', 9, 12);
    expect(saidHas('Rowena holds the south door')).toBe(true);
    expect(shown('rowena-c6', 'majilis-lobby')).toBe(true);
    answers = [1];
    await fireAt(r, 'majilis-lobby', 'interact', 'rowena-c6');
    expect(battles).toEqual([]);
    answers = [0];
    said.length = 0;
    await fireAt(r, 'majilis-lobby', 'interact', 'rowena-c6');
    expect(saidHas('Every bench in the chamber unfolds')).toBe(true);
    expect(session.guest?.id).toBe('lady-rowena');
    const start = createBattle('mushin-majilis', battleParty(), session.bag);
    expect(start.units.filter((u) => u.side === 'hero')).toHaveLength(6);
    const b11 = await fightNext(r, 'mushin-majilis');
    expect([...b11.seen].sort()).toEqual(['seven-eyes-assassin', 'seven-eyes-crossbow', 'seven-eyes-hexer']);
    expect(b11.guest).toBe(true);
    expect(saidHas('This was a very good coat')).toBe(true);
    expect(saidHas('Hold still')).toBe(true);
    expect(saidHas('Anis Academy, a cloister off the canal')).toBe(true);
    expect(session.flags).toMatchObject({ b11_done: true, academy_known: true });
    expect(session.guest).toBeNull(); // Rowena stays with her cousins
    expect(shown('rowena-c6', 'majilis-lobby')).toBe(false);

    // 5. the Academy: Xona hanged, the Magic Mouth, her papers
    answers = [0];
    await stepOn(r, 'majilis-lobby', 9, 12);
    expect(warps.at(-1)).toBe('anis-academy 11,12');
    said.length = 0;
    await r.fire({ on: 'enterMap', map: 'anis-academy' });
    expect(saidHas('No students, no cats')).toBe(true);
    expect(shown('papers', 'anis-academy')).toBe(false);
    expect(shown('one-eye-academy', 'anis-academy')).toBe(false);
    await fireAt(r, 'anis-academy', 'interact', 'xona-body');
    expect(saidHas('wound in spider silk')).toBe(true);
    expect(saidHas('Seven eyes have seen your faces')).toBe(true);
    expect(session.gear).toContain('moonweavers-cord');
    expect(shown('papers', 'anis-academy')).toBe(true);
    await fireAt(r, 'anis-academy', 'interact', 'papers');
    expect(saidHas('The rest names Assam')).toBe(true);
    expect(session.bag['xonas-papers']).toBe(1);
    expect(shown('one-eye-academy', 'anis-academy')).toBe(true);

    // 6. One-Eye leads to the canal shrine; Assam; B12 (the arc's boss, five alone)
    answers = [1];
    await fireAt(r, 'anis-academy', 'interact', 'one-eye-academy');
    expect(session.flags.canal_known).toBeUndefined();
    answers = [0];
    said.length = 0;
    await fireAt(r, 'anis-academy', 'interact', 'one-eye-academy');
    expect(warps.at(-1)).toBe('emberspost-canal 10,17');
    expect(saidHas('smells of a struck match')).toBe(true);
    expect(shown('assam-canal', 'emberspost-canal')).toBe(true);
    answers = [1];
    await fireAt(r, 'emberspost-canal', 'interact', 'assam-canal');
    expect(battles).toEqual([]); // "Not yet"
    answers = [0];
    said.length = 0;
    await fireAt(r, 'emberspost-canal', 'interact', 'assam-canal');
    expect(saidHas('You poured the mercury')).toBe(true);
    expect(saidHas('Horns push through his hood')).toBe(true);
    const b12 = await fightNext(r, 'canal-shrine');
    expect([...b12.seen].sort()).toEqual(['brimstone-lemure', 'father-assam', 'pit-imp']);
    expect(b12.guest).toBe(false);
    expect(asleep).toEqual(['minion:asleep:3:4']); // Hideous Laughter at round 3 puts the four minions to sleep
    expect(saidHas('Sunlight is for everyone')).toBe(true);
    expect(saidHas('Free will. Mine.')).toBe(true);
    expect(session.gear).toContain('assams-censer');
    expect(session.flags).toMatchObject({ b12_done: true, duchess_back: true });
    expect(warps.at(-1)).toBe('emberspost-palace 14,10');
    expect(saidHas('She is breathing!')).toBe(true);

    // 7. the Duchess is alive; Alba waits for the farewell; the Shooting Star leaves and Arc 4 ends
    expect(shown('assam-canal', 'emberspost-canal')).toBe(false);
    expect(shown('handmaiden', P)).toBe(false);
    expect(shown('duchess-c6', P)).toBe(true);
    expect(shown('alba', P)).toBe(true);
    said.length = 0;
    await fireAt(r, P, 'interact', 'alba');
    expect(saidHas('The Duchess first')).toBe(true);
    expect(session.flags.ch6_done).toBeUndefined();
    await fireAt(r, P, 'interact', 'duchess-c6');
    expect(saidHas('Three days under a gnome')).toBe(true);
    expect(session.flags.duchess_spoke).toBe(true);
    answers = [1];
    await fireAt(r, P, 'interact', 'alba');
    expect(session.flags.ch6_done).toBeUndefined(); // "Not yet"
    answers = [0];
    said.length = 0;
    await fireAt(r, P, 'interact', 'alba');
    expect(saidHas('seven-eyed sigil is burned black')).toBe(true);
    expect(session.flags).toMatchObject({ ch6_done: true, ch7_hook: true });
    expect(shown('alba', P)).toBe(false);
    expect(shown('flagstone', P)).toBe(false);
    expect(session.party.map((h) => h.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker']);

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(2);
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);
  });

  it('the carriage and the lobby door link the palace, the Majilis, the Academy and the canal in both directions', async () => {
    endOfChapter5();
    Object.assign(session.flags, { augury_done: true, b11_done: true, academy_known: true });
    const r = new StoryRunner(host());
    answers = [0];
    await fireAt(r, 'emberspost-palace', 'interact', 'carriage');
    expect(warps.at(-1)).toBe('majilis-lobby 9,10');
    answers = [1]; // the door: the palace
    await stepOn(r, 'majilis-lobby', 10, 12);
    expect(warps.at(-1)).toBe('emberspost-palace 14,22');
    await stepOn(r, 'anis-academy', 11, 14);
    expect(warps.at(-1)).toBe('majilis-lobby 9,10');
    await stepOn(r, 'emberspost-canal', 10, 18);
    expect(warps.at(-1)).toBe('majilis-lobby 9,10');
    // the lobby's hearth, the academy's and the canal's markers rest the party
    for (const [map, ent] of [['majilis-lobby', 'hearth'], ['anis-academy', 'offering-academy'], ['emberspost-canal', 'offering-canal']] as const) {
      session.party[0].hp = 1;
      await fireAt(r, map, 'interact', ent);
      expect(session.party[0].hp, ent).toBe(session.party[0].maxHp);
    }
  });

  it('a defeat in B11 or B12 puts the party back on its feet and starts the fight again', async () => {
    for (const enc of ['mushin-majilis', 'canal-shrine']) {
      replaceSession(newGameSession(c));
      battles.length = 0;
      session.party[0].knockedOut = true;
      session.party[0].hp = 0;
      await new StoryRunner(host()).fire({ on: 'defeat', encounter: enc });
      expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
      expect(battles).toEqual([enc]);
    }
  });

  it('B11 and B12 are built to their tiers: Rowena guests in B11 only, Assam is a boss with an extra turn, the minions are tagged for the laugh', () => {
    expect(c.encounters['mushin-majilis'].difficulty).toBe('normal');
    expect(c.encounters['mushin-majilis'].party?.map((p) => p.hero)).toContain('lady-rowena');
    expect(c.encounters['canal-shrine'].difficulty).toBe('boss');
    expect(c.encounters['canal-shrine'].party?.map((p) => p.hero)).not.toContain('lady-rowena');
    expect(c.monsters['father-assam']).toMatchObject({ boss: true });
    expect(c.monsters['father-assam'].traits).toContainEqual({ kind: 'extra-turn', slots: 1 });
    expect(c.encounters['canal-shrine'].enemies.filter((e) => e.tag === 'minion')).toHaveLength(4);
    const laugh = c.events.find((e) => e.id === 'c6-b12-laugh')!;
    expect(laugh.actions).toContainEqual({ do: 'applyCondition', tag: 'minion', condition: 'asleep', turns: 3 });
  });

  it('Rowena can be a Chapter 6 guest at level 6', () => {
    expect(c.heroes['lady-rowena'].guest).toBe(true);
    expect(learnedAbilities(c.heroes['lady-rowena'], 6).length).toBeGreaterThanOrEqual(4);
  });

  it('every Chapter 6 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c6-') && !used.has(id))).toEqual([]);
  });
});
