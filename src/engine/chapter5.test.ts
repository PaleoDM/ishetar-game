/**
 * CHAPTER 5 AS DATA, END TO END without Phaser: the story runner drives every beat of Chapter 5 in story order, on the real
 * maps, events, dialogue and encounters (the same way chapter4.test.ts does). Battles are won by a helper that plays the battle
 * triggers (battleStart, round, unitDown) through the runner and the rules the battle scene uses, including the hidden units.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign, type StoryAction } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { testCampaignFiles } from '../campaign/testing';
import { checkOutcome, concludeBattle, createBattle, createRng, defeatTag, isConcealed, learnedAbilities, revealTag, spawnWave } from '../rules';
import { applyHeroProgress, battleParty, heroArtId, newGameSession, replaceSession, session } from './session';
import { ArtCatalogSchema } from '../campaign/schema';
import { mapKey, setArtCatalog, unitArt } from './art';
import { evalCondition } from './story/conditions';
import { StoryRunner, type StoryHost } from './story/runner';

let c: Campaign;
const said: string[] = [];
const warps: string[] = [];
const battles: string[] = [];
const services: string[] = [];
let answers: number[] = [];
const drops: string[][] = [];
const revealedTags: string[] = [];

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
    openService: async (k) => void services.push(k),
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

/** Play a battle's story triggers and win it: every enemy goes down in turn; hidden units are checked on the way. */
async function winBattle(id: string, rounds = 3) {
  const s = createBattle(id, battleParty(), session.bag);
  const bh: StoryHost = {
    ...host(),
    battle: {
      spawnWave: async (w) => void spawnWave(s, w),
      defeatTag: async (t) => void defeatTag(s, t),
      reveal: async (tag) => {
        for (const uid of revealTag(s, tag)) revealedTags.push(`${tag}:${uid}`);
      },
    },
  };
  const r = new StoryRunner(bh);
  await r.fire({ on: 'battleStart', encounter: id });
  for (let round = 1; round <= rounds; round++) {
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

async function fightNext(r: StoryRunner, expected: string, rounds = 3) {
  expect(battles.at(-1)).toBe(expected);
  battles.length = 0;
  const out = await winBattle(expected, rounds);
  await r.fire({ on: 'victory', encounter: expected });
  return out;
}

const endOfChapter4 = () => {
  replaceSession(newGameSession(c));
  Object.assign(session.flags, {
    gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
    bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, gate_done: true, sombra_missing: true, ch3_done: true,
    b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true,
  });
  session.bag['joys-shards'] = 1;
  session.position = { map: 'ishetar-town', x: 15, y: 13, facing: 'down' };
};

describe('Chapter 5 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    endOfChapter4();
    const r = new StoryRunner(host());

    // 1. "rest first": Rowena says so, the shrine does it, and the festival starts when the party has rested
    expect(shown('th0l-town', 'ishetar-town')).toBe(false);
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(saidHas('Duchess\'s letter is on my desk')).toBe(true); // Chapter 4's line, until the party has rested
    expect(battles).toEqual([]);
    answers = [1]; // "No": nothing starts
    await fireAt(r, 'ishetar-town', 'interact', 'shrine');
    expect(session.flags.festival_on).toBeUndefined();
    answers = [0];
    said.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'shrine');
    expect(services.at(-1)).toBe('save');
    expect(saidHas('hung with lanterns')).toBe(true);
    expect(session.flags.festival_on).toBe(true);
    expect(shown('th0l-town', 'ishetar-town')).toBe(true); // Th0l waits by the maple with the shards
    expect(shown('joy-town', 'ishetar-town')).toBe(false);
    said.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(saidHas('See to the maple first')).toBe(true);
    expect(session.flags.ch5_go).toBeUndefined();
    await fireAt(r, 'ishetar-town', 'interact', 'th0l-town');
    expect(saidHas('remember her name')).toBe(true);
    expect(saidHas('You were a rock')).toBe(true);
    expect(saidHas('Full Moon Festival')).toBe(true);
    expect(session.flags.joy_restored).toBe(true);
    expect(session.bag['joys-shards'] ?? 0).toBe(0); // the key item is spent
    expect(shown('joy-town', 'ishetar-town')).toBe(true);
    said.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'joy-town');
    expect(saidHas('stone\'s worth of thanks')).toBe(true);

    // 2. Rowena's seal: "not yet" does nothing; yes is a one-way teleport into the garden with Rowena in the guest seat
    answers = [1];
    said.length = 0;
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(saidHas('Revealing Light')).toBe(true);
    expect(battles).toEqual([]);
    expect(session.flags.ch5_go).toBeUndefined();
    answers = [0];
    await fireAt(r, 'ishetar-town', 'interact', 'rowena-c3');
    expect(warps.at(-1)).toBe('emberspost-palace 8,15');
    expect(session.flags.ch5_go).toBe(true);
    expect(session.guest?.id).toBe('lady-rowena');
    expect(session.guest?.level).toBe(5);
    expect(battles).toEqual(['palace-garden']);
    expect(shown('noble-a', 'emberspost-palace')).toBe(true);
    expect(shown('duchess', 'emberspost-palace')).toBe(false);
    expect(shown('th0l-town', 'ishetar-town')).toBe(false); // gone with the party

    // 3. B9, the Palace Garden: an invisible stalker and phasing scorpions; the round-5 shimmer reveals the stalker
    const start = createBattle('palace-garden', battleParty(), session.bag);
    const hidden = start.units.filter((u) => u.hidden);
    expect(hidden.map((u) => u.defId).sort()).toEqual(['ethereal-scorpion', 'ethereal-scorpion', 'invisible-stalker']);
    expect(hidden.every((u) => isConcealed(start, u))).toBe(true);
    expect(start.units.filter((u) => u.side === 'hero')).toHaveLength(6); // five and Rowena
    said.length = 0;
    const b9 = await fightNext(r, 'palace-garden', 5);
    expect(b9.seen).toEqual(new Set(['ethereal-scorpion', 'invisible-stalker']));
    expect(saidHas('Revealing Light shows what hides')).toBe(true);
    expect(saidHas('outlined in water')).toBe(true);
    expect(revealedTags).toEqual(['stalker:invisible-stalker-1']);
    expect(saidHas('shimmer goes out like a lamp')).toBe(true);
    expect(session.flags.b9_done).toBe(true);
    expect(warps.at(-1)).toBe('emberspost-palace 14,10');
    for (const id of ['duchess', 'simbon', 'kirin', 'xona', 'assam', 'stablemaster', 'one-eye']) expect(shown(id, 'emberspost-palace'), id).toBe(true);
    expect(shown('noble-a', 'emberspost-palace')).toBe(false);

    // 4. confined with the dukes, and the three healers; the Duchess waits until the poison is found
    said.length = 0;
    await fireAt(r, 'emberspost-palace', 'interact', 'duchess');
    expect(saidHas('cannot say it yet')).toBe(true);
    await stepOn(r, 'emberspost-palace', 14, 26); // the gate is shut until the Duchess has spoken
    expect(saidHas('wants a word with you')).toBe(true);
    expect(warps.at(-1)).toBe('emberspost-palace 14,22');
    await fireAt(r, 'emberspost-palace', 'interact', 'simbon');
    expect(saidHas('Sealed?')).toBe(true);
    expect(session.guest).toBeNull(); // Rowena leaves for the Majilis
    expect(session.flags.dukes_met).toBe(true);
    await fireAt(r, 'emberspost-palace', 'interact', 'xona');
    await fireAt(r, 'emberspost-palace', 'interact', 'assam');
    expect(session.flags.poison_found).toBeUndefined(); // two of three
    answers = [2];
    await fireAt(r, 'emberspost-palace', 'interact', 'hiccup'); // the third, and the menu on the way (Nothing)
    expect(saidHas('would call that mercury')).toBe(true);
    expect(session.vars.healers).toBe(3);
    expect(saidHas('Mercury. She will live')).toBe(true);
    expect(session.flags.poison_found).toBe(true);
    await fireAt(r, 'emberspost-palace', 'interact', 'xona'); // repeats are short
    expect(saidHas('Moonlight keeps no secrets')).toBe(true);
    answers = [1];
    await fireAt(r, 'emberspost-palace', 'interact', 'hiccup'); // Hiccup is the relearner for Chapters 5 and 6
    expect(services.at(-1)).toBe('relearner');
    answers = [0];
    await fireAt(r, 'emberspost-palace', 'interact', 'hiccup');
    expect(services.slice(-1)).toEqual(['save']);

    // 5. the Duchess's three tasks, and her private word with Vicas
    said.length = 0;
    await fireAt(r, 'emberspost-palace', 'interact', 'duchess');
    expect(saidHas('Three tasks')).toBe(true);
    expect(saidHas('say I am dead')).toBe(true);
    expect(session.flags.duchess_asked).toBe(true);
    await fireAt(r, 'emberspost-palace', 'interact', 'stablemaster');
    expect(saidHas('fire in a man\'s coat')).toBe(true);
    await fireAt(r, 'emberspost-palace', 'interact', 'one-eye');
    expect(saidHas('Sulfur')).toBe(true);

    // 6. the road and the Goldwarren: the gate opens only now, and the road is one-way-free both ways
    await stepOn(r, 'emberspost-palace', 15, 26);
    expect(warps.at(-1)).toBe('emberspost-road 9,32');
    await stepOn(r, 'emberspost-road', 9, 0);
    expect(warps.at(-1)).toBe('goldwarren 9,38');
    await stepOn(r, 'goldwarren', 9, 39);
    expect(warps.at(-1)).toBe('emberspost-road 9,1');
    await stepOn(r, 'emberspost-road', 10, 33);
    expect(warps.at(-1)).toBe('emberspost-palace 14,25');
    await stepOn(r, 'emberspost-palace', 14, 26);
    await stepOn(r, 'emberspost-road', 9, 0);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: 'goldwarren' });
    expect(saidHas('Goldwarren breathes')).toBe(true);

    // 7. the camp: the cave-in waits for the Foreman, then Thump's fire; the crossroads turn; the gas pocket
    await fireAt(r, 'goldwarren', 'interact', 'cavein');
    expect(saidHas('should hear about this first')).toBe(true);
    expect(session.flags.cavein_open).toBeUndefined();
    await fireAt(r, 'goldwarren', 'interact', 'uzoma');
    expect(saidHas('lost a month of shifts')).toBe(true);
    answers = [];
    await fireAt(r, 'goldwarren', 'interact', 'vero');
    expect(services.at(-1)).toBe('blacksmith');
    expect(saidHas('elementals came for the book')).toBe(true);
    for (const id of ['cavein', 'cavein-b', 'turntable', 'canary']) expect(shown(id, 'goldwarren'), id).toBe(true);
    await fireAt(r, 'goldwarren', 'interact', 'cavein-b');
    expect(saidHas('I have exactly the thing')).toBe(true);
    expect(shown('cavein', 'goldwarren') || shown('cavein-b', 'goldwarren')).toBe(false);
    await fireAt(r, 'goldwarren', 'interact', 'turntable');
    expect(saidHas('four doors and no good reason')).toBe(true);
    expect(shown('turntable', 'goldwarren')).toBe(false);
    await fireAt(r, 'goldwarren', 'interact', 'canary');
    expect(saidHas('Vicar Xona, planting spores')).toBe(true);
    expect(shown('canary', 'goldwarren')).toBe(false);

    // 8. B10, the Goldwarren cavern, and the cutscene after it: Azrael's death and his return with wings
    expect(shown('elemental-warrior', 'goldwarren')).toBe(true);
    expect(heroArtId('azrael')).toBe('azrael');
    said.length = 0;
    await fireAt(r, 'goldwarren', 'approach', 'elemental-warrior');
    expect(battles).toEqual(['goldwarren-cavern']);
    session.party.forEach((h) => (h.level = 6)); // the level B10 gets the party to
    const b10 = await fightNext(r, 'goldwarren-cavern');
    expect([...b10.seen].sort()).toEqual(['auromvax', 'earth-elemental-knight', 'elemental-warrior', 'fire-mephit']);
    expect(saidHas('The miner does not get up')).toBe(true);
    expect(saidHas('Tell them the ledger is found')).toBe(true);
    expect(saidHas('Its claws find his throat')).toBe(true);
    expect(saidHas('He is gone')).toBe(true);
    expect(saidHas('Maggot') || saidHas('patron who answers')).toBe(true);
    expect(saidHas('You are early')).toBe(true);
    expect(saidHas('Welcome back')).toBe(true);
    expect(saidHas('I am not a wizard')).toBe(true);
    expect(saidHas('Duchess Lyla found dead')).toBe(true);
    expect(warps.at(-1)).toBe('goldwarren 9,33');
    // the death is a cutscene: nobody is lost, and Azrael is on his feet
    const az = session.party.find((h) => h.id === 'azrael')!;
    expect(az).toMatchObject({ knockedOut: false });
    expect(az.hp).toBeGreaterThan(0);
    // the art switch: wings, everywhere art is looked up
    expect(session.heroArt).toEqual({ azrael: 'azrael-winged' });
    expect(heroArtId('azrael')).toBe('azrael-winged');
    expect(mapKey(unitArt('hero', 'azrael'))).toBe('map-azrael-winged');
    // and Wings of Dawn is his level-6 ability, on his learnset
    expect(learnedAbilities(c.heroes.azrael, 5)).not.toContain('wings-of-dawn');
    expect(learnedAbilities(c.heroes.azrael, 6)).toContain('wings-of-dawn');
    expect(az.equipped).toEqual(['psychic-blade', 'hide', 'cunning-strike', 'wings-of-dawn']); // P-24: slotted at his return, no relearner
    expect(session.flags).toMatchObject({ b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true });
    expect(session.bag['scroll-of-bless']).toBeGreaterThanOrEqual(2);
    expect(shown('elemental-warrior', 'goldwarren')).toBe(false);
    said.length = 0;
    await fireAt(r, 'goldwarren', 'interact', 'uzoma');
    expect(saidHas('The road is yours')).toBe(true);

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(2);
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);
  });

  it('a defeat in B9 or B10 puts the party back on its feet and starts the fight again', async () => {
    for (const enc of ['palace-garden', 'goldwarren-cavern']) {
      replaceSession(newGameSession(c));
      battles.length = 0;
      session.party[0].knockedOut = true;
      session.party[0].hp = 0;
      await new StoryRunner(host()).fire({ on: 'defeat', encounter: enc });
      expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
      expect(battles).toEqual([enc]);
    }
  });

  it('B9 and B10 are built to their tiers, and the stalker can be found three ways', () => {
    expect(c.encounters['palace-garden'].difficulty).toBe('normal');
    expect(c.encounters['palace-garden'].party?.map((p) => p.hero)).toContain('lady-rowena');
    expect(c.encounters['goldwarren-cavern'].difficulty).toBe('hard');
    const stalker = c.encounters['palace-garden'].enemies.find((e) => e.tag === 'stalker')!;
    expect(stalker.hidden).toEqual(['ability', 'damage', 'adjacent']);
    expect(c.abilities['revealing-light'].reveals).toBe(true); // Lyra's level-5 reveal
    expect(c.heroes.lyra.learnset).toContainEqual({ level: 5, abilityId: 'revealing-light' });
    expect(c.monsters['fire-mephit'].fleesAtZero).toBe(true);
    // the story's fallback reveal is a battle event on the stalker's tag (no softlock if nobody carries Revealing Light)
    const shimmer = c.events.find((e) => e.id === 'c5-b9-shimmer')!;
    expect(shimmer.actions).toContainEqual({ do: 'reveal', tag: 'stalker' });
  });

  it('the Wings of Dawn beat is data: one setHeroArt to the registered winged art, and nothing removes Azrael', () => {
    const win = c.events.find((e) => e.id === 'c5-b10-victory')!;
    expect(win.actions).toContainEqual({ do: 'setHeroArt', hero: 'azrael', art: 'azrael-winged' });
    expect(win.actions.some((a) => a.do === 'heroLeave')).toBe(false);
  });

  it('every Chapter 5 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c5-') && !used.has(id))).toEqual([]);
  });
});
