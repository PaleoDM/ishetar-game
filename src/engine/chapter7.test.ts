/**
 * CHAPTER 7 AS DATA, END TO END without Phaser (same harness as chapter6.test.ts): the story runner drives every beat of
 * Chapter 7 in story order, on the real maps, events, dialogue and encounters. It starts from the end of Chapter 6 (the Shooting Star leaves Emberspost) and
 * ends on the deck at dawn, the hand-off to Chapter 8.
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
const stepOn = (r: StoryRunner, map: string, x: number, y: number) => r.fire({ on: 'step', map, x, y });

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

const endOfChapter6 = () => {
  replaceSession(newGameSession(c));
  Object.assign(session.flags, {
    gate_cleared: true, plea_heard: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
    bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, gate_done: true, sombra_missing: true, ch3_done: true,
    b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true,
    festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true,
    b11_done: true, b12_done: true, duchess_back: true, ch6_done: true, ch7_hook: true,
  });
  session.party.forEach((h) => (h.level = 7)); // what B12 gets the party to
  session.position = { map: 'shooting-star', x: 9, y: 7, facing: 'up' };
};

const S = 'shooting-star';
const B = 'firewatch-beach';
const FT = 'firewatch-fort';
const CL = 'firewatch-cellar';

describe('Chapter 7 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see', async () => {
    endOfChapter6();
    const r = new StoryRunner(host());

    // 1. the ship: the voyage, the prisoner and the guards
    for (const id of ['assam-hold', 'vero-ship', 'dagas', 'uthe']) expect(shown(id, S), id).toBe(true);
    for (const id of ['deft-ship', 'tallos-ship', 'janore-cot', 'janore-crystal', 'archais-ship', 'master-body']) expect(shown(id, S), id).toBe(false);
    await r.fire({ on: 'enterMap', map: S });
    expect(saidHas('Three days out of Emberspost')).toBe(true);
    expect(session.flags.c7_aboard).toBe(true);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: S }); // it does not play twice
    expect(said).toEqual([]);
    await fireAt(r, S, 'interact', 'alba-helm'); // the captain wants the passengers acquainted first
    expect(saidHas('would all like a word with you')).toBe(true);
    await stepOn(r, S, 9, 10);
    expect(saidHas('forty feet of air')).toBe(true);
    expect(warps).toEqual([]);
    await fireAt(r, S, 'interact', 'assam-hold');
    expect(saidHas('the sun does not mind a small candle')).toBe(true);
    await fireAt(r, S, 'interact', 'dagas');
    await fireAt(r, S, 'interact', 'uthe');
    expect(session.flags).toMatchObject({ assam_spoken: true, dagas_met: true, uthe_met: true });
    answers = [1];
    said.length = 0;
    await fireAt(r, S, 'interact', 'alba-helm');
    expect(saidHas('Those are bells')).toBe(true);
    expect(session.flags.landed).toBeUndefined(); // "Not yet"
    answers = [0];
    await fireAt(r, S, 'interact', 'alba-helm');
    expect(session.flags.landed).toBe(true);
    expect(warps.at(-1)).toBe(`${B} 10,20`);

    // 2. the beach: the bells, the harpies, the dwarf and his vision, the peryton
    await r.fire({ on: 'enterMap', map: B });
    expect(saidHas('Haunted, and punctual')).toBe(true);
    await stepOn(r, B, 10, 12);
    expect(saidHas('The pilings are on our side')).toBe(true);
    said.length = 0;
    await stepOn(r, B, 10, 0); // the fort path holds until the dwarf has been seen
    expect(saidHas('Look at it before we go up the hill')).toBe(true);
    expect(warps.at(-1)).toBe(`${B} 10,2`);
    expect(session.flags.fort_open).toBeUndefined();
    await fireAt(r, B, 'interact', 'dwarf-body');
    expect(saidHas('Stay away from the shores')).toBe(true);
    expect(session.gear).toContain('symbol-of-ioun');
    await stepOn(r, B, 10, 4);
    expect(saidHas('It is eating')).toBe(true);
    await fireAt(r, B, 'interact', 'elf-body');
    await stepOn(r, B, 11, 0);
    expect(warps.at(-1)).toBe(`${FT} 12,18`);
    expect(session.flags).toMatchObject({ dwarf_found: true, peryton_seen: true, fort_open: true });

    // 3. the fort and B13: the vines and the flower, then the tyrannosaur
    expect(shown('vines-gate', FT)).toBe(true);
    expect(shown('syrgaul-logs', FT)).toBe(false);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: FT });
    expect(saidHas('Four hundred books and no one reading')).toBe(true);
    answers = [1];
    await fireAt(r, FT, 'interact', 'vines-gate');
    expect(battles).toEqual([]); // "Not yet"
    answers = [0];
    await fireAt(r, FT, 'interact', 'vines-gate');
    const b13 = await fightNext(r, 'courtyard');
    expect([...b13.seen].sort()).toEqual(['assassin-vine', 'corpse-flower', 'undead-tyrannosaur']);
    expect(saidHas('Somebody made a dead tyrannosaur')).toBe(true);
    expect(saidHas('Hold still. I have you')).toBe(true); // Vicas heals Thump inside its mouth
    expect(saidHas('It will be back')).toBe(true);
    expect(session.flags.b13_done).toBe(true);
    expect(shown('vines-gate', FT)).toBe(false);
    expect(shown('breach', FT)).toBe(true);

    // 4. the survivors' trail: the logs, the charts and the buoy open the cellar
    answers = [];
    said.length = 0;
    await fireAt(r, FT, 'interact', 'cellar-door');
    expect(saidHas('I want the logs, the charts and the shore looked at')).toBe(true);
    expect(warps.at(-1)).toBe(`${FT} 12,18`); // the cellar stays shut
    await fireAt(r, FT, 'interact', 'syrgaul-logs');
    expect(saidHas('one more, for the Rift')).toBe(true);
    expect(session.bag['syrgauls-logs']).toBe(1);
    await fireAt(r, FT, 'interact', 'syrgaul-logs'); // only once
    expect(session.bag['syrgauls-logs']).toBe(1);
    await fireAt(r, FT, 'interact', 'rift-charts');
    expect(session.bag['rift-charts']).toBe(1);
    await fireAt(r, FT, 'interact', 'bell-tower');
    await fireAt(r, FT, 'interact', 'meat-buoy');
    expect(saidHas('A meat buoy, for marking something')).toBe(true);
    await fireAt(r, FT, 'interact', 'cellar-door');
    expect(warps.at(-1)).toBe(`${CL} 6,8`);

    // 5. the cellar: Deft, Tallos and Janore, then the ferry
    said.length = 0;
    await r.fire({ on: 'enterMap', map: CL });
    expect(saidHas('which is one too many candles')).toBe(true);
    answers = [0];
    await fireAt(r, CL, 'interact', 'tallos'); // too early to leave: the others have not been met
    expect(session.flags.tallos_met).toBe(true);
    expect(session.flags.cellar_done).toBeUndefined();
    await fireAt(r, CL, 'interact', 'deft');
    await fireAt(r, CL, 'interact', 'janore');
    expect(saidHas('Bluerot')).toBe(true);
    answers = [1];
    await fireAt(r, CL, 'interact', 'tallos');
    expect(session.flags.cellar_done).toBeUndefined(); // "Not yet"
    answers = [0];
    await fireAt(r, CL, 'interact', 'tallos');
    expect(session.flags).toMatchObject({ cellar_done: true, survivors_ferried: true });
    expect(warps.at(-1)).toBe(`${B} 6,14`);
    expect(shown('pyre', B)).toBe(true);
    await fireAt(r, B, 'interact', 'pyre');
    expect(saidHas('the dead of Firewatch go up in a clean flame')).toBe(true);
    expect(session.flags).toMatchObject({ pyre_lit: true, survivors_aboard: true });
    expect(shown('pyre', B)).toBe(false);
    await stepOn(r, B, 10, 22);
    expect(warps.at(-1)).toBe(`${S} 9,8`);

    // 6. dusk on the ship: Dawn and Water Walk, then to the fort
    for (const id of ['deft-ship', 'tallos-ship', 'janore-cot']) expect(shown(id, S), id).toBe(true);
    const lyra = session.party.find((h) => h.id === 'lyra')!;
    expect(lyra.equipped ?? []).not.toContain('dawn');
    said.length = 0;
    await r.fire({ on: 'enterMap', map: S });
    expect(saidHas('It is Dawn')).toBe(true);
    expect(saidHas('Water Walk')).toBe(true);
    expect(lyra.equipped).toContain('dawn'); // Lyra's level-7 ability, slotted by the story
    expect(session.flags).toMatchObject({ dusk_done: true, siege_begun: true });
    await stepOn(r, S, 10, 10);
    expect(warps.at(-1)).toBe(`${FT} 12,17`);
    expect(shown('barricade', FT)).toBe(true);

    // 7. B14: the siege, the master, the peryton and the hive mind
    answers = [1];
    battles.length = 0;
    await fireAt(r, FT, 'interact', 'barricade');
    expect(battles).toEqual([]); // "Not yet"
    answers = [0];
    await fireAt(r, FT, 'interact', 'barricade');
    const b14 = await fightNext(r, 'night-siege');
    expect([...b14.seen].sort()).toEqual(['drowned-assassin', 'drowned-master', 'drowned-trooper', 'peryton', 'undead-tyrannosaur']);
    expect(conds).toContain('master:exposed:3:1'); // the peryton curses the master
    expect(saidHas('Every dead man in the courtyard stops mid-step')).toBe(true); // the hive mind collapses
    expect(saidHas('Twice the dead rise breathing')).toBe(true);
    expect(session.flags.b14_done).toBe(true);
    expect(warps.at(-1)).toBe(`${S} 9,7`);

    // 8. dawn: Archais, Vero, the crystal and its letter, Deft's gift and Speak with Dead
    said.length = 0;
    await r.fire({ on: 'enterMap', map: S });
    expect(saidHas('Dawn on the Shooting Star')).toBe(true);
    for (const id of ['janore-crystal', 'archais-ship', 'master-body']) expect(shown(id, S), id).toBe(true);
    expect(shown('janore-cot', S)).toBe(false);
    expect(shown('assam-hold', S)).toBe(true);
    await fireAt(r, S, 'interact', 'alba-helm'); // not before the loose ends are settled
    expect(saidHas('Settle all three before I take you home')).toBe(true);
    expect(session.flags.ch7_done).toBeUndefined();
    await fireAt(r, S, 'interact', 'janore-crystal');
    expect(saidHas('Keep a lantern lit for me')).toBe(true);
    expect(session.bag['janores-letter']).toBe(1);
    await fireAt(r, S, 'interact', 'deft-ship');
    expect(session.bag['deft-scrimshaw']).toBe(1);
    await fireAt(r, S, 'interact', 'archais-ship');
    await fireAt(r, S, 'interact', 'master-body');
    expect(saidHas('Syrgaul the Drowned. A death knight of Orcus')).toBe(true);
    expect(session.gear).toContain('masters-trident');
    expect(session.flags).toMatchObject({ letter_read: true, syrgaul_named: true, archais_spoken: true });
    await fireAt(r, S, 'interact', 'vero-ship'); // Vero died and got better
    expect(saidHas('very clear one about dying')).toBe(true);

    // 9. home, and the hand-off to Chapter 8
    answers = [1];
    await fireAt(r, S, 'interact', 'alba-helm');
    expect(session.flags.ch7_done).toBeUndefined(); // "Not yet"
    answers = [0];
    said.length = 0;
    await fireAt(r, S, 'interact', 'alba-helm');
    expect(saidHas('He is lighting it himself')).toBe(true);
    expect(session.flags).toMatchObject({ ch7_done: true, ch8_hook: true });
    expect(session.party.map((h) => h.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker']);
    expect(session.guest).toBeNull();

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(2);
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);
  });

  it('the ship, the beach, the fort and the cellar link in both directions, and every marker rests the party', async () => {
    endOfChapter6();
    Object.assign(session.flags, { c7_aboard: true, assam_spoken: true, dagas_met: true, uthe_met: true, landed: true, dwarf_found: true, fort_open: true, b13_done: true, logs_read: true, charts_read: true, buoy_seen: true });
    const r = new StoryRunner(host());
    await stepOn(r, S, 9, 10);
    expect(warps.at(-1)).toBe(`${B} 10,20`);
    await stepOn(r, B, 10, 22);
    expect(warps.at(-1)).toBe(`${S} 9,8`);
    await stepOn(r, B, 11, 0);
    expect(warps.at(-1)).toBe(`${FT} 12,18`);
    await stepOn(r, FT, 12, 19);
    expect(warps.at(-1)).toBe(`${B} 10,2`);
    await fireAt(r, FT, 'interact', 'cellar-door');
    expect(warps.at(-1)).toBe(`${CL} 6,8`);
    await stepOn(r, CL, 6, 9);
    expect(warps.at(-1)).toBe(`${FT} 3,16`);
    for (const [map, ent] of [[S, 'bunk'], [B, 'offering-beach'], [FT, 'offering-fort'], [CL, 'offering-cellar']] as const) {
      session.party[0].hp = 1;
      await fireAt(r, map, 'interact', ent);
      expect(session.party[0].hp, ent).toBe(session.party[0].maxHp);
    }
  });

  it('a defeat in B13 or B14 puts the party back on its feet and starts the fight again', async () => {
    for (const enc of ['courtyard', 'night-siege']) {
      replaceSession(newGameSession(c));
      battles.length = 0;
      session.party[0].knockedOut = true;
      session.party[0].hp = 0;
      await new StoryRunner(host()).fire({ on: 'defeat', encounter: enc });
      expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
      expect(battles).toEqual([enc]);
    }
  });

  it('B13 and B14 are built to their tiers: waves by round, the hive tagged, the master a boss with an extra turn, the beasts flee at zero', () => {
    expect(c.encounters.courtyard.difficulty).toBe('hard');
    expect(c.encounters['night-siege'].difficulty).toBe('boss');
    for (const id of ['courtyard', 'night-siege']) {
      expect(c.encounters[id].party).toHaveLength(5);
      expect(c.encounters[id].party?.every((p) => p.level === 7)).toBe(true);
      expect(c.encounters[id].party?.map((p) => p.hero)).not.toContain('lady-rowena');
    }
    expect(c.encounters.courtyard.waves.map((w) => [w.id, w.trigger.type])).toEqual([['breach', 'round']]);
    expect(c.encounters['night-siege'].waves.map((w) => w.id)).toEqual(['shock', 'master', 'peryton']);
    expect(c.monsters['drowned-master']).toMatchObject({ boss: true });
    expect(c.monsters['drowned-master'].traits).toContainEqual({ kind: 'extra-turn', slots: 1 });
    expect(c.monsters['undead-tyrannosaur'].fleesAtZero).toBe(true);
    expect(c.monsters.peryton.fleesAtZero).toBe(true);
    // the hive mind: every drowned unit carries the tag the master's fall defeats
    const all = [...c.encounters['night-siege'].enemies, ...c.encounters['night-siege'].waves.flatMap((w) => w.enemies)];
    const hive = all.filter((e) => e.monster.startsWith('drowned-') && e.monster !== 'drowned-master');
    expect(hive.length).toBeGreaterThanOrEqual(4);
    expect(hive.every((e) => e.tag === 'hive')).toBe(true);
    const down = c.events.find((e) => e.id === 'c7-b14-master-down')!;
    expect(down.actions).toContainEqual({ do: 'defeatTag', tag: 'hive' });
    const curse = c.events.find((e) => e.id === 'c7-b14-peryton')!;
    expect(curse.actions).toContainEqual({ do: 'applyCondition', tag: 'master', condition: 'exposed', turns: 3 });
  });

  it('Lyra learns Dawn at level 7, the ability the story slots at dusk', () => {
    expect(c.heroes.lyra.learnset.find((l) => l.abilityId === 'dawn')?.level).toBe(7);
  });

  it('every Chapter 7 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c7-') && !used.has(id))).toEqual([]);
  });
});
