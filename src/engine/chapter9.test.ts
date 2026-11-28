/**
 * CHAPTER 9 AS DATA, END TO END without Phaser (same harness as chapter8.test.ts): the story runner drives every beat of
 * Chapter 9 in story order, on the real maps, events, dialogue and encounters. It starts where Chapter 8 ends (the war council in Ishetar, with
 * ch9_hook set) and ends at Rooker's circle in the library, the hand-off to Chapter 10.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign, type StoryAction } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { checkOutcome, concludeBattle, conditionTag, createBattle, createRng, defeatTag, spawnRoundWaves, spawnWave } from '../rules';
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
const conds: string[] = [];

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

/** Play a battle's story triggers and win it. Sleep conditions the story applies are recorded. */
async function winBattle(id: string, rounds = 6) {
  const s = createBattle(id, battleParty(), session.bag);
  const bh: StoryHost = {
    ...host(),
    battle: {
      spawnWave: async (w) => void spawnWave(s, w),
      defeatTag: async (t) => void defeatTag(s, t),
      reveal: async () => undefined,
      applyCondition: async (tag, cond, turns) => void conds.push(`${tag}:${cond}:${turns}:${conditionTag(s, tag, cond, turns).length}`),
    },
  };
  const r = new StoryRunner(bh);
  await r.fire({ on: 'battleStart', encounter: id });
  for (let round = 1; round <= rounds; round++) {
    s.round = round;
    spawnRoundWaves(s);
    await r.fire({ on: 'round', encounter: id, round });
  }
  const seen = new Set<string>();
  const guest = false;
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

const endOfChapter8 = () => {
  replaceSession(newGameSession(c));
  Object.assign(session.flags, {
    gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
    bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, gate_done: true, sombra_missing: true, ch3_done: true,
    b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true,
    festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true,
    b11_done: true, b12_done: true, duchess_back: true, ch6_done: true, ch7_hook: true,
    c7_aboard: true, assam_spoken: true, dagas_met: true, uthe_met: true, landed: true, dwarf_found: true, peryton_seen: true, fort_open: true, b13_done: true,
    cellar_done: true, survivors_ferried: true, pyre_lit: true, survivors_aboard: true, dusk_done: true, siege_begun: true, b14_done: true, dawn_seen: true,
    letter_read: true, syrgaul_named: true, archais_spoken: true, ch7_done: true, ch8_hook: true, c8_turned: true, c8_lit: true, c8_news: true, c8_banshee: true,
    b15_done: true, c8_home: true, c8_barons: true, c8_vicas_told: true, c8_mantle: true, c8_dogs: true, c8_morningstar: true, c8_tea: true, c8_dullahans: true,
    ch8_done: true, ch9_hook: true,
  });
  session.party.forEach((h) => (h.level = 8)); // what B15 and the winter get the party to
  session.vars['stage:ishetar-town'] = 4;
  session.position = { map: 'ishetar-town', x: 18, y: 14, facing: 'down' };
};

const LILY = 'restful-lily';
const ROAD = 'logging-road';
const CMP = 'ttt-compound';
const HK = 'manor-harsk';
const T = 'ishetar-town';

describe('Chapter 9 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    endOfChapter8();
    const rookerBefore = JSON.stringify(session.party.find((h) => h.id === 'rooker')!.equipped ?? null);
    const r = new StoryRunner(host());

    // 1. the roots, the Lily and the way east
    expect(shown('sign-logging', LILY)).toBe(true); // the hook opens the hedge
    await r.fire({ on: 'enterMap', map: LILY });
    expect(saidHas('three moons over every window')).toBe(true);
    expect(session.flags.c9_march).toBe(true);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: LILY }); // not twice
    expect(said).toEqual([]);
    await fireAt(r, LILY, 'interact', 'sign-logging');
    expect(saidHas('LOGGING ROAD')).toBe(true);
    await r.fire({ on: 'step', map: LILY, x: 27, y: 10 });
    expect(warps.at(-1)).toBe(`${ROAD} 10,1`);

    // 2. the logging road: the sign, the optional beasts (O7), Oakum, and the gate
    await fireAt(r, ROAD, 'interact', 'sign-road');
    expect(saidHas('The trees did not sign it')).toBe(true);
    answers = [1];
    await fireAt(r, ROAD, 'interact', 'beast-pack');
    expect(battles).toEqual([]);
    answers = [0];
    await fireAt(r, ROAD, 'interact', 'beast-pack');
    const o7 = await fightNext(r, 'logging-road');
    expect([...o7.seen].sort()).toEqual(['corrupted-bear', 'corrupted-boar', 'corrupted-wolf']);
    expect(session.flags.o7_cleared).toBe(true);
    expect(shown('beast-pack', ROAD)).toBe(true); // repeatable
    expect(session.guest).toBeNull();
    said.length = 0;
    await fireAt(r, ROAD, 'interact', 'gate-guard'); // not before Oakum
    expect(saidHas('serious yowl')).toBe(true);
    expect(session.flags.c9_in).toBeUndefined();
    await fireAt(r, ROAD, 'interact', 'oakum');
    expect(saidHas('spy familiar')).toBe(true);
    expect(session.flags.c9_spy).toBe(true);
    await fireAt(r, ROAD, 'interact', 'gate-bar');
    expect(saidHas('minister and a boy with a tray')).toBe(true);
    expect(session.flags.c9_in).toBe(true);
    expect(warps.at(-1)).toBe(`${CMP} 14,20`);

    // 3. the camp: four voices, and Verlaine waits until they are heard
    await fireAt(r, CMP, 'interact', 'verlaine');
    expect(saidHas('Walk the camp first')).toBe(true);
    expect(session.flags.c9_chase).toBeUndefined();
    await fireAt(r, CMP, 'interact', 'cellar-door'); // locked: Lyra has not looked yet
    expect(saidHas('could see through it')).toBe(true);
    for (const id of ['midwife', 'ekkorai-logger', 'empire-loyalist', 'tolvane']) await fireAt(r, CMP, 'interact', id);
    expect(session.flags).toMatchObject({ c9_midwife: true, c9_ekkorai: true, c9_empire: true, c9_tolvane: true });
    expect(saidHas('I only count the empty cots')).toBe(true);
    answers = [1];
    await fireAt(r, CMP, 'interact', 'midwife'); // she has a kettle
    answers = [0];
    await fireAt(r, CMP, 'interact', 'midwife');
    expect(saidHas('The party rests')).toBe(true);

    // 4. Verlaine knows Azrael, the chase, and Lyra's eye
    await fireAt(r, CMP, 'interact', 'verlaine');
    expect(saidHas('You can come home')).toBe(true);
    expect(saidHas('It was a tent')).toBe(true);
    expect(session.flags.c9_chase).toBe(true);
    await fireAt(r, CMP, 'interact', 'cellar-door');
    expect(saidHas('could see through it')).toBe(true);
    await fireAt(r, CMP, 'interact', 'tea-table');
    expect(saidHas('Arcane Eye')).toBe(true);
    expect(session.flags.c9_eye).toBe(true);

    // 5. B16, the cellar before the whole camp
    answers = [1];
    await fireAt(r, CMP, 'interact', 'cellar-door');
    expect(battles).toEqual([]);
    answers = [0];
    await fireAt(r, CMP, 'interact', 'cellar-door');
    expect(session.guest).toBeNull(); // Drev helps only in a cutscene
    for (const id of ['malaki', 'drev', 'kess', 'tolvane-desk']) expect(shown(id, CMP), id).toBe(false);
    said.length = 0;
    const b16 = await fightNext(r, 'cellar-reveal');
    expect([...b16.seen].sort()).toEqual(['chain-devil', 'druid-shaman', 'trust-sellsword']);
    expect(saidHas('Hired blades step out')).toBe(true);
    expect(saidHas('folds down into an owl')).toBe(true);
    expect(saidHas('Calm Emotions')).toBe(true); // Kess's shot plays as a scene
    expect(saidHas('eagle the size of a cart')).toBe(true);
    expect(session.flags).toMatchObject({ b16_done: true, c9_flee: true });
    expect(warps.at(-1)).toBe(`${CMP} 14,7`);
    for (const id of ['malaki', 'drev', 'kess', 'tolvane-desk']) expect(shown(id, CMP), id).toBe(true);
    for (const id of ['verlaine', 'tolvane', 'tea-table', 'ekkorai-logger', 'empire-loyalist']) expect(shown(id, CMP), id).toBe(false);

    // 6. after the cellar: Malaki, Tolvane's desk (R7), the night, the Geas, Drev's orders
    await fireAt(r, CMP, 'interact', 'camp-fire'); // too early: Malaki first, and the desk
    expect(session.flags.c9_night).toBeUndefined();
    await fireAt(r, CMP, 'interact', 'logging-machine');
    expect(saidHas('It is not asleep')).toBe(true);
    await fireAt(r, CMP, 'interact', 'drev');
    expect(saidHas('Give me the morning')).toBe(true);
    await fireAt(r, CMP, 'interact', 'malaki');
    expect(saidHas('Tell me what I owe')).toBe(true);
    await fireAt(r, CMP, 'interact', 'tolvane-desk');
    expect(session.runes).toContain('rune-of-the-ledger'); // R7
    await fireAt(r, CMP, 'interact', 'camp-fire');
    expect(saidHas('You are mine')).toBe(true);
    expect(session.flags.c9_night).toBe(true);
    await fireAt(r, CMP, 'interact', 'drev'); // still waiting on the Geas
    expect(session.flags.c9_drev).toBeUndefined();
    await fireAt(r, CMP, 'interact', 'logging-machine');
    expect(saidHas('Am I evil?')).toBe(true);
    expect(saidHas('Aura of Purity')).toBe(true);
    expect(session.flags.c9_geas).toBe(true);
    await fireAt(r, CMP, 'interact', 'kess');
    await fireAt(r, CMP, 'interact', 'drev');
    expect(saidHas('Take Rowena of Ishetar hostage')).toBe(true);
    expect(saidHas('Sallow has marched on Ishetar')).toBe(true);
    expect(session.flags.c9_drev).toBe(true);

    // 7. the teleport to Manor Harsk
    answers = [1];
    await fireAt(r, CMP, 'interact', 'drev');
    expect(warps.at(-1)).toBe(`${CMP} 14,7`);
    answers = [0];
    await fireAt(r, CMP, 'interact', 'drev');
    expect(warps.at(-1)).toBe(`${HK} 13,17`);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: HK });
    expect(saidHas('Operation Hippogriff')).toBe(true);
    expect(session.flags.c9_udo).toBe(true);

    // 8. Harsk: Bessa and Udo, then the fields and the town as scenes, and the manor door
    expect(shown('drev-harsk', HK)).toBe(true); // Drev is on the lawn, visible
    for (const id of ['isla', 'lisel', 'haven']) expect(shown(id, HK), id).toBe(false);
    await fireAt(r, HK, 'interact', 'bessa-pike');
    await fireAt(r, HK, 'interact', 'udo');
    expect(saidHas('go around me')).toBe(true);
    await fireAt(r, HK, 'interact', 'manor-door'); // not before the other two fronts
    expect(saidHas('Wait for the signals')).toBe(true);
    expect(session.guest).toBeNull();
    await fireAt(r, HK, 'interact', 'feldunost');
    expect(saidHas('opinions about goliaths')).toBe(true);
    await fireAt(r, HK, 'interact', 'manor-door');
    expect(saidHas('Wait for the signals')).toBe(true); // the town is still to do
    await fireAt(r, HK, 'interact', 'rekka');
    expect(saidHas('questions are small, kind and endless')).toBe(true);
    expect(session.flags).toMatchObject({ c9_fields: true, c9_town: true });
    for (const id of ['feldunost', 'rekka']) expect(shown(id, HK), id).toBe(false);

    // 9. B17, with Drev
    await fireAt(r, HK, 'interact', 'manor-door');
    expect(session.guest?.id).toBe('drev');
    expect(saidHas('Callista strikes her across the face')).toBe(true);
    const b17 = await fightNext(r, 'manor-harsk');
    expect([...b17.seen].sort()).toEqual(['callista-vohn', 'goliath-marksman', 'goliath-soldier']);
    expect(saidHas('A Vohn does not kneel')).toBe(true);
    expect(session.guest).toBeNull();
    expect(session.flags.b17_done).toBe(true);
    expect(saidHas('It stays burning')).toBe(true);
    for (const id of ['isla', 'lisel', 'haven']) expect(shown(id, HK), id).toBe(true);
    expect(shown('manor-door', HK)).toBe(false);

    // 10. Udo and Bessa, and Rooker's circle home: the hand-off to Chapter 10
    answers = [0];
    await fireAt(r, HK, 'interact', 'drev-harsk'); // Udo first
    expect(saidHas('Speak to Udo before we go')).toBe(true);
    expect(session.flags.ch9_done).toBeUndefined();
    await fireAt(r, HK, 'interact', 'udo');
    expect(saidHas('Operation Mindflayer')).toBe(true);
    for (const id of ['isla', 'lisel', 'haven']) await fireAt(r, HK, 'interact', id);
    answers = [1];
    await fireAt(r, HK, 'interact', 'drev-harsk');
    expect(session.flags.ch9_done).toBeUndefined();
    answers = [0];
    said.length = 0;
    await fireAt(r, HK, 'interact', 'drev-harsk');
    expect(saidHas('the south road is lit with campfires')).toBe(true);
    expect(session.flags).toMatchObject({ ch9_done: true, ch10_hook: true });
    expect(warps.at(-1)).toBe(`${T} 23,8`);
    expect(session.party.map((h) => h.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker']);
    expect(session.guest).toBeNull();
    expect(session.runes).toContain('rune-of-the-ledger');
    expect(session.vars['stage:ishetar-town']).toBe(4); // the siege is Chapter 10's to stage

    // the compound is closed behind them
    said.length = 0;
    await fireAt(r, ROAD, 'interact', 'gate-guard');
    expect(saidHas('The compound is shut')).toBe(true);

    // D-071: no respec. The story never touched Rooker's loadout.
    expect(JSON.stringify(session.party.find((h) => h.id === 'rooker')!.equipped ?? null)).toBe(rookerBefore);
    expect(drops).toHaveLength(3);
  });

  it('a defeat in B16 or B17 puts the party back on its feet and starts the fight again; a defeat on the logging road sends them back to the road', async () => {
    replaceSession(newGameSession(c));
    battles.length = 0;
    session.party[0].knockedOut = true;
    session.party[0].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'cellar-reveal' });
    expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
    expect(battles).toEqual(['cellar-reveal']);
    battles.length = 0;
    session.party[1].knockedOut = true;
    session.party[1].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'manor-harsk' });
    expect(session.party[1]).toMatchObject({ knockedOut: false, hp: session.party[1].maxHp });
    expect(battles).toEqual(['manor-harsk']);
    battles.length = 0;
    session.party[2].knockedOut = true;
    session.party[2].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'logging-road' });
    expect(session.party[2]).toMatchObject({ knockedOut: false, hp: session.party[2].maxHp });
    expect(battles).toEqual([]);
    expect(warps.at(-1)).toBe(`${ROAD} 7,16`);
  });

  it('B16, B17 and the road are built to the normal tier, each with its party; Drev holds the guest seat at Harsk', () => {
    const want = { 'cellar-reveal': [8, null], 'manor-harsk': [9, 'drev'], 'logging-road': [8, null] } as const;
    for (const [id, [level, guest]] of Object.entries(want)) {
      expect(c.encounters[id].difficulty, id).toBe('normal');
      const party = c.encounters[id].party!;
      expect(party.map((p) => p.hero), id).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker', ...(guest ? [guest] : [])]);
      expect(party.every((p) => p.level === level), id).toBe(true);
      expect(c.encounters[id].heroStarts.length).toBeGreaterThanOrEqual(party.length);
    }
    expect(c.heroes.drev.guest).toBe(true);
    expect(c.heroes.drev.growth.length).toBe(10);
    // the druid runs at 0 HP as an owl; the cellar's second front is a wave, behind the party
    expect(c.monsters['druid-shaman'].fleesAtZero).toBe(true);
    const cellar = c.encounters['cellar-reveal'];
    expect(cellar.enemies.some((e) => e.tag === 'druid')).toBe(true);
    expect(cellar.waves.find((w) => w.trigger.type === 'round')?.enemies.every((e) => e.x < 8)).toBe(true);
    // Callista is tagged for the story; the parlor has two servants' passages for flanking
    expect(c.encounters['manor-harsk'].enemies.some((e) => e.tag === 'callista')).toBe(true);
    const parlor = (testCampaignFiles('ishetar')['encounters/manor-harsk.json'] as { rows: string[] }).rows;
    expect(parlor.filter((row) => row.includes('D')).length).toBeGreaterThanOrEqual(2);
  });

  it('R7 is the Rune of the Ledger, hidden in Tolvane\'s office, and Lyra and Rooker already have their level-9 spells in the normal learnset', () => {
    expect(c.runes['rune-of-the-ledger']).toMatchObject({ stat: 'attack', amount: 1 });
    expect(c.heroes.lyra.learnset.find((l) => l.abilityId === 'aura-of-purity')?.level).toBe(9);
    expect(c.heroes.rooker.learnset.find((l) => l.abilityId === 'hold-person')?.level).toBe(9);
    expect(c.maps[CMP].entities.find((e) => e.id === 'tolvane-desk')?.at).toEqual({ x: 24, y: 3 });
  });

  it('every Chapter 9 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c9-') && !used.has(id))).toEqual([]);
  });
});
