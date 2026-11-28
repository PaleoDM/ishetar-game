/**
 * CHAPTER 8 AS DATA, END TO END without Phaser (same harness as chapter7.test.ts): the story runner drives every beat of
 * Chapter 8 in story order, on the real maps, events, dialogue and encounters. It starts where Chapter 7 ends (the Shooting Star turns back to
 * Firewatch) and ends at the war council in Ishetar, the hand-off to Chapter 9.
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

const endOfChapter7 = () => {
  replaceSession(newGameSession(c));
  Object.assign(session.flags, {
    gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
    bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, gate_done: true, sombra_missing: true, ch3_done: true,
    b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true,
    festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true,
    b11_done: true, b12_done: true, duchess_back: true, ch6_done: true, ch7_hook: true,
    c7_aboard: true, assam_spoken: true, dagas_met: true, uthe_met: true, landed: true, dwarf_found: true, peryton_seen: true, fort_open: true, b13_done: true,
    cellar_done: true, survivors_ferried: true, pyre_lit: true, survivors_aboard: true, dusk_done: true, siege_begun: true, b14_done: true, dawn_seen: true,
    letter_read: true, syrgaul_named: true, archais_spoken: true,
  });
  session.party.forEach((h) => (h.level = 8)); // what B14 gets the party to
  session.position = { map: 'shooting-star', x: 9, y: 3, facing: 'down' };
};

const S = 'shooting-star';
const FT = 'firewatch-fort';
const T = 'ishetar-town';

describe('Chapter 8 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    endOfChapter7();
    const rookerBefore = JSON.stringify(session.party.find((h) => h.id === 'rooker')!.equipped ?? null);
    const r = new StoryRunner(host());

    // 1. Chapter 7's homeward turns the ship back to the island
    expect(shown('janore-crystal', S)).toBe(true);
    answers = [0];
    await fireAt(r, S, 'interact', 'alba-helm');
    expect(session.flags).toMatchObject({ ch7_done: true, ch8_hook: true, c8_turned: true });
    expect(saidHas('turn her about')).toBe(true);
    expect(warps.at(-1)).toBe(`${FT} 21,6`);
    expect(shown('janore-crystal', S)).toBe(false); // the crystal has left the deck

    // 2. the hill: the lantern, Archais's news, the banshee, then the circle
    for (const id of ['banshee-hill', 'ritual-circle']) expect(shown(id, FT), id).toBe(false);
    expect(shown('janore-lantern', FT)).toBe(true);
    await fireAt(r, FT, 'interact', 'janore-lantern');
    expect(saidHas('Continual Flame')).toBe(true);
    expect(session.flags.c8_lit).toBe(true);
    expect(session.runes).toContain('rune-of-the-lantern'); // R6
    expect(shown('banshee-hill', FT)).toBe(true);
    expect(shown('ritual-circle', FT)).toBe(false);
    await fireAt(r, FT, 'interact', 'archais-hill');
    expect(saidHas('squeeze Ishetar')).toBe(true);
    await fireAt(r, FT, 'interact', 'banshee-hill');
    expect(saidHas('High Prince of Prusca')).toBe(true);
    expect(session.flags).toMatchObject({ c8_news: true, c8_banshee: true });
    expect(shown('ritual-circle', FT)).toBe(true);

    // 3. B15 with Deft at Rooker's side
    answers = [1];
    await fireAt(r, FT, 'interact', 'ritual-circle');
    expect(battles).toEqual([]); // "Not yet"
    expect(session.guest).toBeNull();
    answers = [0];
    await fireAt(r, FT, 'interact', 'ritual-circle');
    expect(session.guest?.id).toBe('deft');
    const b15 = await fightNext(r, 'the-maggots');
    expect([...b15.seen].sort()).toEqual(['brood-maggot', 'eldritch-maggot', 'maggot-spitter', 'swarm-maggot']);
    expect(saidHas('his left arm is not there')).toBe(true);
    expect(session.flags).toMatchObject({ b15_done: true, c8_home: true });
    expect(session.guest).toBeNull();
    expect(session.vars['stage:ishetar-town']).toBe(4);
    expect(warps.at(-1)).toBe(`${T} 17,6`);
    for (const id of ['banshee-hill', 'archais-hill', 'ritual-circle']) expect(shown(id, FT), id).toBe(false);

    // 4. winter in Ishetar: the town fills up, and the old stand-ins step aside
    for (const id of ['hrothgar-winter', 'jora-winter', 'vero-town', 'pit-gate', 'th0l-winter', 'babs-library', 'amaq-square', 'swift-quick-town', 'banshee-town', 'hearth-fire']) expect(shown(id, T), id).toBe(true);
    for (const id of ['hrothgar-barracks', 'jora-c3', 'blink-dogs-town', 'bucephalus-town', 'dullahan-south']) expect(shown(id, T), id).toBe(false);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: T });
    expect(saidHas('Ishetar in the deep of winter')).toBe(true);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: T }); // not twice
    expect(said).toEqual([]);

    // 5. the walk-up scenes
    await fireAt(r, T, 'interact', 'amaq-square');
    expect(saidHas('conclave at Ahanabai')).toBe(true);
    await fireAt(r, T, 'interact', 'babs-library');
    expect(saidHas('swapped credit')).toBe(true);
    await fireAt(r, T, 'interact', 'hearth-fire'); // Rowena's word comes first
    expect(saidHas('Rowena wanted a word first')).toBe(true);
    expect(session.flags.c8_vicas_told).toBeUndefined();
    await fireAt(r, T, 'interact', 'rowena-c3');
    expect(saidHas('make you barons')).toBe(true);
    expect(session.flags.c8_barons).toBe(true);
    said.length = 0;
    for (const id of ['jora-winter', 'swift-quick-town', 'vero-town', 'th0l-winter', 'banshee-town']) await fireAt(r, T, 'interact', id); // all wait for Vicas's story
    expect(session.flags.c8_mantle).toBeUndefined();
    expect(session.flags.c8_tea).toBeUndefined();
    expect(session.gear).toEqual(expect.not.arrayContaining(['natures-mantle', 'sun-morningstar', 'mimic-arm']));
    await fireAt(r, T, 'interact', 'pit-gate');
    expect(saidHas('CLOSED, BY ORDER OF THE ALCHEMIST')).toBe(true);
    await fireAt(r, T, 'interact', 'rowena-c3');
    expect(saidHas('He is at the fire by the maple')).toBe(true);

    // 6. Vicas tells the party about Shallah, and they answer
    said.length = 0;
    await fireAt(r, T, 'interact', 'hearth-fire');
    expect(saidHas('Shallah')).toBe(true);
    expect(saidHas('We stay until the cart comes apart')).toBe(true);
    expect(session.flags.c8_vicas_told).toBe(true);

    // 7. the gifts, the tea, the Dullahans and the pit
    await fireAt(r, T, 'interact', 'jora-winter');
    expect(session.gear).toContain('natures-mantle');
    await fireAt(r, T, 'interact', 'swift-quick-town');
    expect(shown('blink-dogs-town', T)).toBe(true);
    await fireAt(r, T, 'interact', 'th0l-winter');
    expect(session.flags.c8_tea).toBe(true);
    expect(session.party.find((h) => h.id === 'azrael')).toBeDefined();
    await fireAt(r, T, 'interact', 'rowena-c3'); // the council is not ready
    expect(saidHas('Vero has asked for Lyra and Rooker')).toBe(true);
    expect(saidHas('Jora has something for Thump')).toBe(false);
    expect(session.flags.ch8_done).toBeUndefined();
    await fireAt(r, T, 'interact', 'vero-town');
    expect(session.gear).toEqual(expect.arrayContaining(['sun-morningstar', 'mimic-arm']));
    expect(session.heroArt.rooker).toBe('rooker-arm');
    expect(session.flags.c8_pit_open).toBe(true);
    await fireAt(r, T, 'interact', 'banshee-town');
    for (const id of ['bucephalus-town', 'dullahan-south']) expect(shown(id, T), id).toBe(true);
    await fireAt(r, T, 'interact', 'bucephalus-town');
    await fireAt(r, T, 'interact', 'dullahan-south');
    await fireAt(r, T, 'interact', 'hrothgar-winter');
    expect(saidHas('What do you need fitted')).toBe(true);

    // 8. the Training Pit (optional, repeatable), Hrothgar as the guest
    answers = [1];
    await fireAt(r, T, 'interact', 'pit-gate');
    expect(battles).toEqual([]);
    answers = [0];
    await fireAt(r, T, 'interact', 'pit-gate');
    expect(session.guest?.id).toBe('hrothgar');
    const pit = await fightNext(r, 'training-pit');
    expect([...pit.seen].sort()).toEqual(['construct-archer', 'construct-bomb', 'construct-puncher']);
    expect(session.guest).toBeNull();
    expect(warps.at(-1)).toBe(`${T} 16,19`);
    expect(session.flags.ch8_done).toBeUndefined(); // the pit does not end the chapter

    // 9. the war council, and the hand-off to Chapter 9
    said.length = 0;
    await fireAt(r, T, 'interact', 'rowena-c3');
    expect(saidHas('parley at the Lily, in four days')).toBe(true);
    expect(saidHas('We strike in one')).toBe(true);
    expect(session.flags).toMatchObject({ ch8_done: true, ch9_hook: true });
    said.length = 0;
    await fireAt(r, T, 'interact', 'rowena-c3');
    expect(saidHas('the roots under the maple')).toBe(true);
    expect(session.party.map((h) => h.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker']);
    expect(session.guest).toBeNull();

    // D-071: no respec. The story never touched Rooker's loadout.
    expect(JSON.stringify(session.party.find((h) => h.id === 'rooker')!.equipped ?? null)).toBe(rookerBefore);
    expect(drops).toHaveLength(2);
  });

  it('a defeat in B15 puts the party back on its feet and starts the fight again; a defeat in the pit sends them out to the town', async () => {
    replaceSession(newGameSession(c));
    battles.length = 0;
    session.party[0].knockedOut = true;
    session.party[0].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'the-maggots' });
    expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
    expect(battles).toEqual(['the-maggots']);
    battles.length = 0;
    session.guest = null;
    session.party[1].knockedOut = true;
    session.party[1].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'training-pit' });
    expect(session.party[1]).toMatchObject({ knockedOut: false, hp: session.party[1].maxHp });
    expect(battles).toEqual([]);
    expect(warps.at(-1)).toBe(`${T} 16,19`);
  });

  it('B15 and the pit are built to the normal tier at level 8, each with its guest; the constructs shrug off poison', () => {
    for (const [id, guest] of [['the-maggots', 'deft'], ['training-pit', 'hrothgar']] as const) {
      expect(c.encounters[id].difficulty, id).toBe('normal');
      const party = c.encounters[id].party!;
      expect(party.map((p) => p.hero)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker', guest]);
      expect(party.every((p) => p.level === 8)).toBe(true);
      expect(c.encounters[id].heroStarts.length).toBeGreaterThanOrEqual(6); // five heroes and the guest
      expect(c.heroes[guest].guest).toBe(true);
      expect(c.heroes[guest].growth.length).toBe(10);
    }
    for (const m of ['construct-puncher', 'construct-archer', 'construct-bomb']) expect(c.monsters[m].immune).toContain('poisoned');
    // Rooker stands at the center of the ritual circle, and the swarm is tagged for the story
    const enc = c.encounters['the-maggots'];
    expect(enc.heroStarts[4]).toEqual({ x: 8, y: 5 });
    expect(enc.enemies.some((e) => e.tag === 'brood')).toBe(true);
  });

  it('the gear and the rune are in place: R6 magic, the morningstar, the mantle and the arm each carry one trait', () => {
    expect(c.runes['rune-of-the-lantern']).toMatchObject({ stat: 'magic', amount: 1 });
    for (const g of ['sun-morningstar', 'natures-mantle', 'mimic-arm']) expect(c.gear[g].traits).toHaveLength(1);
    expect(c.heroes.rooker.learnset.find((l) => l.abilityId === 'cone-of-cold')?.level).toBe(8); // his own spell, the next in the normal learnset
  });

  it('every Chapter 8 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c8-') && !used.has(id))).toEqual([]);
  });
});
