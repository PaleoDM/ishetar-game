/**
 * CHAPTER 10 AS DATA, END TO END without Phaser (same harness as chapter9.test.ts): the story runner drives every beat of
 * Chapter 10 in story order, on the real maps, events, dialogue and encounters. It starts where Chapter 9 ends (Rooker's circle in the
 * library, with ch9_done and ch10_hook set) and ends under the maple: the `ending` action and the ch10_done flag.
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
const tagged: string[] = [];
const shownIll: string[] = [];
let ended = 0;

const host = (): StoryHost => ({
  say: async (lines) => void said.push(...lines.map((l) => l.text)),
  ask: async () => answers.shift() ?? 0,
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async (id) => void shownIll.push(id),
  ending: async () => void (ended += 1),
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
      defeatTag: async (t) => void (tagged.push(t), defeatTag(s, t)),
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


const endOfChapter9 = () => {
  replaceSession(newGameSession(c));
  Object.assign(session.flags, {
    gate_cleared: true, plea_heard: true, alarm_sounded: true, surgery_done: true, ch1_done: true, oath_sworn: true, pinto_stays: true, b4_done: true, b5_done: true, ch2_done: true,
    bastions_open: true, lily_found: true, ford_ready: true, b6_done: true, gate_done: true, sombra_missing: true, ch3_done: true,
    b7_done: true, plan_made: true, b8_done: true, sombra_found: true, rootlink: true, ch4_done: true, ch5_hook: true,
    festival_on: true, joy_restored: true, ch5_go: true, b9_done: true, duchess_asked: true, b10_done: true, azrael_winged: true, ch5_done: true, ch6_hook: true,
    b11_done: true, b12_done: true, duchess_back: true, ch6_done: true, ch7_hook: true, ch7_done: true, ch8_hook: true, c8_home: true, c8_town_seen: true,
    c8_barons: true, c8_vicas_told: true, c8_mantle: true, c8_dogs: true, c8_morningstar: true, c8_tea: true, c8_dullahans: true, ch8_done: true, ch9_hook: true,
    b16_done: true, b17_done: true, c9_mindflayer: true, ch9_done: true, ch10_hook: true,
  });
  session.party.forEach((h) => (h.level = 9)); // what B16, B17 and the winter get the party to
  session.vars['stage:ishetar-town'] = 4;
  session.position = { map: 'ishetar-town', x: 17, y: 6, facing: 'up' };
};

const T = 'ishetar-town';
const FIELD = 'siege-field';
const HULL = 'juggernaut-hull';

describe('Chapter 10 plays start to finish', () => {
  it('every beat, in order, each one reached through something the player can see, to the ending', async () => {
    endOfChapter9();
    const rookerBefore = JSON.stringify(session.party.find((h) => h.id === 'rooker')!.equipped ?? null);
    const r = new StoryRunner(host());

    // 1. the town under siege: the winter faces give way to the siege's, and the siege is told on arrival
    for (const id of ['rowena-c3', 'meris-c3', 'hrothgar-winter', 'vero-town', 'sombra-c4']) expect(shown(id, T), id).toBe(false);
    for (const id of ['rowena-t10', 'meris-t10', 'drev-t10', 'hrothgar-gate', 'vero-north', 'sombra-north', 'militia-east', 'creeper-wall']) expect(shown(id, T), id).toBe(true);
    for (const id of ['hrothgar-peace', 'vero-peace', 'sombra-peace', 'maple-spring']) expect(shown(id, T), id).toBe(false);
    await r.fire({ on: 'enterMap', map: T });
    expect(saidHas('the whole south road is campfires')).toBe(true);
    expect(session.flags.c10_arrive).toBe(true);
    expect(session.vars['stage:ishetar-town']).toBe(5);
    said.length = 0;
    await r.fire({ on: 'enterMap', map: T }); // not twice
    expect(said).toEqual([]);

    // 2. the South Gate stays shut until the town has been walked: each missing step is named
    await fireAt(r, T, 'interact', 'hrothgar-gate');
    for (const t of ['creeper on the garden wall', 'Vero at the north gate', 'And Sombra beside her', 'militia on the east wall', 'And the Lady']) expect(saidHas(t), t).toBe(true);
    said.length = 0;
    await r.fire({ on: 'step', map: T, x: 21, y: 22 });
    expect(saidHas('The South Gate is shut')).toBe(true);
    expect(warps.at(-1)).toBe(`${T} 21,21`);
    expect(battles).toEqual([]);

    // 3. the five walk-ups, in any order: Thump's mind-link, Vero and Sombra at the North Gate, the militia in the East, Rowena
    await fireAt(r, T, 'interact', 'creeper-wall');
    expect(saidHas('fourth year after a fire')).toBe(true);
    expect(session.flags.c10_mind).toBe(true);
    await fireAt(r, T, 'interact', 'vero-north');
    await fireAt(r, T, 'interact', 'sombra-north');
    expect(saidHas('nine spells')).toBe(true);
    await fireAt(r, T, 'interact', 'militia-east');
    expect(session.flags).toMatchObject({ c10_vero: true, c10_sombra: true, c10_east: true });
    said.length = 0;
    await fireAt(r, T, 'interact', 'hrothgar-gate'); // Rowena has not spoken yet
    expect(saidHas('And the Lady')).toBe(true);
    expect(saidHas('creeper on the garden wall')).toBe(false);
    await fireAt(r, T, 'interact', 'rowena-t10');
    expect(saidHas('Whatever reaches her has to cross all of you first')).toBe(true);
    expect(session.flags.c10_rowena).toBe(true);
    for (const id of ['meris-t10', 'drev-t10', 'creeper-wall', 'vero-north', 'sombra-north', 'militia-east']) await fireAt(r, T, 'interact', id); // each answers
    expect(saidHas('Please do not wake her by losing')).toBe(true);
    expect(saidHas('Grateful does not hold a pike')).toBe(true);

    // 4. the gate: a "not yet" starts nothing; opening it seats Hrothgar and starts B18
    answers = [1];
    await fireAt(r, T, 'interact', 'hrothgar-gate');
    expect(saidHas('wall is walked')).toBe(true);
    expect(battles).toEqual([]);
    expect(session.guest).toBeNull();
    answers = [0];
    await fireAt(r, T, 'interact', 'hrothgar-gate');
    expect(session.guest?.id).toBe('hrothgar');
    expect(battles.at(-1)).toBe('the-gates');

    // 5. B18: the captain breaks the ranks, the alpha turns the beasts, and the juggernaut rises
    said.length = 0;
    const b18 = await fightNext(r, 'the-gates');
    expect([...b18.seen].sort()).toEqual(['corrupted-bear', 'corrupted-wolf', 'goliath-soldier', 'trust-captain', 'trust-sellsword']);
    expect(saidHas('Fresh sellswords come up through the smoke')).toBe(true);
    expect(saidHas('Walk away.')).toBe(true);
    expect(saidHas('Go home, old one')).toBe(true);
    expect(tagged).toEqual(['rank', 'beast']);
    expect(saidHas('a hill with a hundred legs')).toBe(true);
    expect(saidHas('Boulders come over the trees')).toBe(true);
    expect(session.guest).toBeNull(); // Hrothgar leaves the seat to bait the juggernaut
    expect(session.flags).toMatchObject({ b18_done: true, c10_dash: true });
    expect(warps.at(-1)).toBe(`${FIELD} 8,12`);
    expect(shown('hrothgar-gate', T)).toBe(false);

    // 6. the battlefield: Hrothgar below, the awakened trees, and B19 with the five alone
    said.length = 0;
    await fireAt(r, FIELD, 'interact', 'pit-hrothgar');
    expect(saidHas('Do not come down yet')).toBe(true);
    await fireAt(r, FIELD, 'interact', 'hull-mouth'); // the hull waits for the pit
    expect(saidHas('One thing at a time')).toBe(true);
    answers = [1];
    await fireAt(r, FIELD, 'interact', 'awakened-trees');
    expect(battles).toEqual([]);
    answers = [0];
    await fireAt(r, FIELD, 'interact', 'awakened-trees');
    session.party[0].hp = 1;
    expect(session.guest).toBeNull();
    said.length = 0;
    const b19 = await fightNext(r, 'juggernauts-roots');
    expect([...b19.seen].sort()).toEqual(['awakened-tree', 'root-lasher', 'thorn-bloom']);
    expect(saidHas('Not the cloak')).toBe(true);
    expect(saidHas('Minutes, not hours')).toBe(true);
    expect(session.party[0].hp).toBe(session.party[0].maxHp); // Lay on Hands
    expect(session.flags.b19_done).toBe(true);
    expect(warps.at(-1)).toBe(`${FIELD} 11,12`);
    expect(shown('awakened-trees', FIELD)).toBe(false);

    // 7. Thump and the juggernaut's voice: the seed is given up, and the way in opens
    said.length = 0;
    await fireAt(r, FIELD, 'interact', 'pit-hrothgar');
    expect(saidHas('The pike is staying where it is')).toBe(true);
    await fireAt(r, FIELD, 'interact', 'hull-mouth');
    expect(saidHas('Every seed knows in its heart how it ought to grow')).toBe(true);
    expect(session.flags.c10_seed).toBe(true);
    expect(session.bag['myreshade-seed']).toBe(1);
    answers = [1];
    await fireAt(r, FIELD, 'interact', 'hull-mouth');
    expect(warps.at(-1)).toBe(`${FIELD} 11,12`);
    answers = [0];
    await fireAt(r, FIELD, 'interact', 'hull-mouth');
    expect(warps.at(-1)).toBe(`${HULL} 10,14`);
    expect(saidHas('The walls are listening')).toBe(true);
    expect(session.flags.c10_in).toBe(true);

    // 8. inside: the command door waits for both traps and the spore bloom; there is a rest on the way
    said.length = 0;
    await fireAt(r, HULL, 'interact', 'command-door');
    expect(saidHas('barred from the inside with thorns')).toBe(true);
    await fireAt(r, HULL, 'interact', 'trap-west');
    expect(saidHas('This one is rude')).toBe(true);
    await fireAt(r, HULL, 'interact', 'command-door');
    expect(saidHas('barred from the inside with thorns')).toBe(true);
    await fireAt(r, HULL, 'interact', 'trap-east');
    expect(saidHas('very bad doorbell')).toBe(true);
    expect(session.flags).toMatchObject({ c10_trap1: true, c10_trap2: true });
    said.length = 0;
    await fireAt(r, HULL, 'interact', 'trap-west');
    expect(saidHas('The trap is down')).toBe(true);
    await fireAt(r, HULL, 'interact', 'offering-hull');
    expect(saidHas('rests a while')).toBe(true);
    expect(shown('spore-bloom', HULL)).toBe(true);
    await fireAt(r, HULL, 'interact', 'spore-bloom');
    expect(saidHas('single dose')).toBe(true);
    expect(session.flags.c10_spore).toBe(true);
    expect(shown('spore-bloom', HULL)).toBe(false);
    await r.fire({ on: 'step', map: HULL, x: 9, y: 16 });
    expect(warps.at(-1)).toBe(`${FIELD} 11,13`);

    // 9. B20: the stun-spore dose slows Sallow, the lashers come at round 3, and Vicas races him to the end
    answers = [1];
    await fireAt(r, HULL, 'interact', 'command-door');
    expect(battles).toEqual([]);
    answers = [0];
    await fireAt(r, HULL, 'interact', 'command-door');
    expect(session.guest).toBeNull(); // the five go in alone
    said.length = 0;
    conds.length = 0;
    const b20 = await fightNext(r, 'sallow');
    expect([...b20.seen].sort()).toEqual(['root-lasher', 'sallow']);
    expect(conds.some((x) => x.startsWith('sallow:slowed:2:'))).toBe(true);
    expect(saidHas('Flame')).toBe(false);
    expect(saidHas('Fire pours off him in a ring')).toBe(true);
    expect(saidHas('The spear goes in under Sallow')).toBe(true);
    expect(session.flags.b20_done).toBe(true);

    // 10. the epilogues, in order, and the town at peace
    for (const t of ['Ishetar Academy of the Arcane Arts', 'first name on it', 'Shallah would have walked', 'Ekkorai has been four towns', 'the forest has voices in it again', 'looked at the sky as though it owed her money', 'We held.'])
      expect(saidHas(t), t).toBe(true);
    expect(session.flags).toMatchObject({ c10_peace: true });
    expect(session.vars['stage:ishetar-town']).toBe(6);
    expect(warps.at(-1)).toBe(`${T} 28,10`);
    for (const id of ['hrothgar-peace', 'vero-peace', 'sombra-peace', 'maple-spring']) expect(shown(id, T), id).toBe(true);
    for (const id of ['hrothgar-gate', 'vero-north', 'sombra-north', 'militia-east', 'creeper-wall']) expect(shown(id, T), id).toBe(false);
    for (const id of ['rowena-t10', 'meris-t10', 'drev-t10', 'hrothgar-peace', 'vero-peace', 'sombra-peace']) await fireAt(r, T, 'interact', id);
    expect(saidHas('The wall is mended')).toBe(true);
    expect(saidHas('Headmistress. Say it.')).toBe(true);

    // 11. spring under the maple: the picture, the flag, and the ending (no save, no further steps)
    answers = [1];
    await fireAt(r, T, 'interact', 'maple-spring');
    expect(session.flags.ch10_done).toBeUndefined();
    expect(ended).toBe(0);
    answers = [0];
    await fireAt(r, T, 'interact', 'maple-spring');
    expect(shownIll).toEqual(['c10-spring-maple']);
    expect(session.flags.ch10_done).toBe(true);
    expect(ended).toBe(1);

    // D-071: no respec. The story never touched Rooker's loadout.
    expect(JSON.stringify(session.party.find((h) => h.id === 'rooker')!.equipped ?? null)).toBe(rookerBefore);
    expect(session.party.map((h) => h.id)).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker']);
    expect(drops).toHaveLength(3);
  });

  it('a defeat in B18, B19 or B20 puts the party back on its feet and starts the fight again', async () => {
    for (const [i, enc] of ['the-gates', 'juggernauts-roots', 'sallow'].entries()) {
      replaceSession(newGameSession(c));
      battles.length = 0;
      session.party[i].knockedOut = true;
      session.party[i].hp = 0;
      await new StoryRunner(host()).fire({ on: 'defeat', encounter: enc });
      expect(session.party[i], enc).toMatchObject({ knockedOut: false, hp: session.party[i].maxHp });
      expect(battles, enc).toEqual([enc]);
    }
  });

  it('B18 is hard at level 9 with Hrothgar as guest; B19 is hard and B20 is the boss, both at level 10 with the five alone', () => {
    const want = { 'the-gates': ['hard', 9, 'hrothgar'], 'juggernauts-roots': ['hard', 10, null], sallow: ['boss', 10, null] } as const;
    for (const [id, [tier, level, guest]] of Object.entries(want)) {
      expect(c.encounters[id].difficulty, id).toBe(tier);
      const party = c.encounters[id].party!;
      expect(party.map((p) => p.hero), id).toEqual(['vicas', 'azrael', 'lyra', 'thump', 'rooker', ...(guest ? [guest] : [])]);
      expect(party.every((p) => p.level === level), id).toBe(true);
      expect(c.encounters[id].heroStarts.length).toBeGreaterThanOrEqual(party.length);
    }
    expect(c.heroes.hrothgar.guest).toBe(true);
    expect(c.heroes.hrothgar.growth.length).toBe(10);
    // B18 is the gate battle in waves: the captain and the alpha carry the story's two breaks
    const gates = c.encounters['the-gates'];
    expect(gates.enemies.some((e) => e.tag === 'captain')).toBe(true);
    expect(gates.enemies.filter((e) => e.tag === 'rank').length).toBeGreaterThanOrEqual(3);
    expect(gates.waves.map((w) => w.id)).toEqual(['beasts', 'reserve']);
    expect(gates.waves[0].enemies.some((e) => e.tag === 'alpha')).toBe(true);
    expect(gates.waves[0].enemies.filter((e) => e.tag === 'beast').length).toBeGreaterThanOrEqual(2);
    // B19: two awakened trees that grapple and swallow, with two plant creatures
    const roots = c.encounters['juggernauts-roots'];
    expect(roots.enemies.filter((e) => e.monster === 'awakened-tree')).toHaveLength(2);
    expect(c.abilities['tree-grasp'].condition?.id).toBe('rooted');
    // B20: a true final boss: two actions a round, a wave, and legendary saves (immune to being held, slept or rooted)
    const sallow = c.monsters.sallow;
    expect(sallow.boss).toBe(true);
    expect(sallow.traits).toContainEqual({ kind: 'extra-turn', slots: 1 });
    expect(sallow.immune).toEqual(expect.arrayContaining(['held', 'asleep', 'rooted']));
    expect(sallow.level).toBe(10);
    expect(c.encounters.sallow.waves.find((w) => w.trigger.type === 'round')?.enemies.length).toBeGreaterThanOrEqual(2);
    expect(c.encounters.sallow.enemies.some((e) => e.tag === 'sallow')).toBe(true);
  });

  it('the seed is a key item, the credits are in the manifest, and the ending is the last thing in the chapter', () => {
    expect(c.items['myreshade-seed'].kind).toBe('key');
    expect(c.manifest.credits?.length).toBeGreaterThanOrEqual(4);
    const last = c.events.find((e) => e.id === 'c10-maple')!;
    const walk = (acts: StoryAction[]): string[] => acts.flatMap((a) => (a.do === 'ask' ? a.choices.flatMap((ch) => walk(ch.then)) : [a.do]));
    expect(walk(last.actions).slice(-1)).toEqual(['say']); // the "not yet" branch
    expect(walk(last.actions)).toEqual(expect.arrayContaining(['illustration', 'setFlag', 'ending']));
    const sit = (last.actions.find((a) => a.do === 'ask') as Extract<StoryAction, { do: 'ask' }>).choices[0].then.map((a) => a.do);
    expect(sit).toEqual(['illustration', 'setFlag', 'ending']);
  });

  it('every Chapter 10 dialogue is used by some event', () => {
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
    expect(Object.keys(c.dialogue).filter((id) => id.startsWith('c10-') && !used.has(id))).toEqual([]);
  });
});
