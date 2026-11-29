/**
 * CHAPTER 1 AS DATA, END TO END without Phaser (Q-16b, rebuilt for 1A and 1B in Q-26a): the story runner drives every beat of content/ishetar in story order,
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
/** A named spot of the town as the test host's warp string. */
const spotAt = (name: string, map = 'ishetar-town') => `${map} ${c.maps[map].spots[name].x},${c.maps[map].spots[name].y}`;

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
  await r.fire({ on: 'victoryScene', encounter: id }); // the scene plays on the battle map, after the result lines and before the screen leaves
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

describe('Chapter 1 plays start to finish (1A, then 1B)', () => {
  it('the campaign has its start: Ishetar at level 1, all five heroes', () => {
    expect(c.manifest.start).toMatchObject({ map: 'ishetar-town', spot: 'start' });
    expect(c.manifest.start.party).toHaveLength(5);
    expect(c.manifest.start.party.every((p) => p.level === 1)).toBe(true);
  });

  it('every beat, in order, from the title to ch1_done, with Lyra picked', async () => {
    // the title and the hero pick (Miss Tibbets's save screen asks; the pick is the leader)
    expect(c.text?.['title.prompt']).toBe('Press Start');
    replaceSession(newGameSession(c, 'lyra'));
    const r = new StoryRunner(host());
    expect(session.leader).toBe('lyra');

    // 1. the opening: the maple picture
    await r.fire({ on: 'newGame' });
    expect(illustrations).toEqual(['c1-opening']);

    // 2. the town before the gate: the original's people and lines, the chosen hero named in them
    expect(await r.fire({ on: 'step', map: 'ishetar-town', x: 14, y: 1 })).toBe(false);
    expect(warps).toEqual([]); // the north gate does not open yet
    for (const [id, line] of [
      ['rowena-start', 'Oh Lyra, nice to see you!'],
      ['guard-north', "Sorry Lyra, the North road isn't safe."],
      ['guard-east', "Sorry Lyra, the East road isn't safe."],
      ['baker', 'Did you see Thump this morning?'],
      ['gertrude-start', "Winter's coming"],
      ['young-boy', 'are you one of the heroes?'],
      ['young-girl', "Gatekeeper's Remembrance Day"],
      ['hero-azrael-1', 'nappin'],
    ] as const) {
      said.length = 0;
      await r.fire({ on: 'interact', map: 'ishetar-town', entity: id });
      expect(saidHas(line), id).toBe(true);
    }
    expect(shown('maple-tree', 'world-map')).toBe(true); // the maple stands on the world map now, not in town
    expect(c.maps['ishetar-town'].entities.some((e) => e.id === 'maple-tree')).toBe(false);
    // Pelor's shrine: rest at once, then Yes saves
    session.party[0].hp = 1;
    answers = [0];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'shrine' });
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(services).toEqual(['save']);
    services.length = 0;
    // Hrothgar's menu: Guide, Manage Equipment, Close
    said.length = 0;
    answers = [2, 3, 4];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'hrothgar' });
    expect(saidHas('show those demons what ya got')).toBe(true);
    expect(services).toEqual(['guide-general', 'blacksmith']);
    services.length = 0;
    // Sombra's menu, before the gate: her intro, Guide, Relearn, Close
    said.length = 0;
    answers = [2, 3, 4];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(saidHas('a great place to study magic')).toBe(true);
    expect(services).toEqual(['guide-heroes', 'relearner']);
    services.length = 0;
    // Keeper Vespa stands by building 6 in the south-west from the start (D-189), far from Pelor's shrine, with one line and no rest or save
    expect(shown('vespa')).toBe(true);
    const vespa = c.maps['ishetar-town'].entities.find((e) => e.id === 'vespa')!.at;
    const shrineAt = c.maps['ishetar-town'].entities.find((e) => e.id === 'shrine')!.at;
    expect(vespa).toEqual({ x: 12, y: 20 });
    expect(Math.abs(vespa.x - shrineAt.x) + Math.abs(vespa.y - shrineAt.y)).toBeGreaterThan(10);
    expect(c.npcs.vespa.services).toEqual([]);
    said.length = 0;
    answers = [0];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'vespa' });
    expect(said).toEqual(["The Gatekeeper watches over the door between this life and the next. Don't forget your offerings for the departed."]);
    expect(services).toEqual([]);

    // 3. the alarm and the South Gate battle: two shouts, then the narrator, then the fight
    said.length = 0;
    expect(await r.fire({ on: 'step', map: 'ishetar-town', x: 21, y: 20 })).toBe(true);
    expect(session.flags.alarm_sounded).toBe(true);
    expect(said).toEqual(['To Arms! Monsters at the South Gate!', "They're chasing someone! Quick, somebody help her!"]); // in town; the narrator waits for the battle map (note 19)
    expect(warps.at(-1)).toBe(spotAt('gate-outside'));
    said.length = 0;
    await fightNext(r, 'south-gate');
    expect(said).toEqual(['Our heroes step outside to find vicious devils bearing down on a young woman.', 'The guards marshal their forces, but our heroes are faster.', 'Roll for Initiative!', 'The last devil falls. The townspeople cheer.', 'Thank you so much for rescuing me and Ellie.', 'Please, I desperately need to speak to Lady Rowena!']);
    expect(warps.at(-1)).toBe(spotAt('gate-inside')); // back in Ishetar, no exploring
    expect(session.flags).toMatchObject({ gate_cleared: true, plea_heard: true });

    // 4. Ishetar after the gate: everyone has their new lines, at the original's places
    expect(shown('rowena-start') && shown('meris') && shown('guard-north-2') && shown('guard-east-2') && shown('baker')).toBe(true);
    expect(shown('guard-north') || shown('guard-east')).toBe(false);
    expect(shown('hero-vicas-0') && shown('hero-azrael-1') && shown('hero-thump-2') && shown('hero-rooker-3')).toBe(true);
    for (const [id, line] of [
      ['rowena-start', 'Please, travel to the North Gate'],
      ['meris', "My husband took our oldest to pay respects at Old Quetzi's Shrine."],
      ['guard-north-2', 'Steer clear of the Red Vale'],
      ['guard-east-2', 'The south gate is secure again'],
      ['baker', 'He may be surly, but Vicas is the best medic'],
      ['gertrude-start', 'what a terrible fright'],
      ['young-boy', 'Did you really fight those monsters'],
      ['young-girl', 'I want to learn magic'],
      ['hero-vicas-0', 'We were lucky.'],
      ['hero-azrael-1', 'a good warm-up'],
      ['hero-thump-2', 'The spirits are uneasy'],
      ['hero-rooker-3', 'Fascinating creatures'],
    ] as const) {
      said.length = 0;
      await r.fire({ on: 'interact', map: 'ishetar-town', entity: id });
      expect(saidHas(line), id).toBe(true);
    }
    said.length = 0;
    answers = [3, 4];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(saidHas('Devils. At the gate.')).toBe(true);
    expect(services).toEqual(['relearner']);
    services.length = 0;
    session.party[0].hp = 1; // Pelor's shrine rests and saves; Keeper Vespa never does
    answers = [0];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'shrine' });
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(services).toEqual(['save']);
    services.length = 0;
    // the north gate opens onto the world map
    await r.fire({ on: 'step', map: 'ishetar-town', x: 14, y: 1 });
    expect(warps.at(-1)).toBe('world-map 5,21');

    // 5. 1A on the world map: the sealed den and the sealed maple say what they are
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 15, y: 20 });
    expect(saidHas('A powerful stench of fire and brimstone permeates this cave.')).toBe(true);
    expect(battles).toEqual([]);
    said.length = 0;
    await r.fire({ on: 'interact', map: 'world-map', entity: 'maple-tree' });
    expect(saidHas('its trunk wider than a house')).toBe(true);
    expect(saidHas('It is peaceful here.')).toBe(true);
    expect(battles).toEqual([]);

    // 6. the Hunting Paths: the ogres are required (the bridge stops the party)
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 7, y: 18 });
    expect(said).toEqual(["These old hunting trails are well worn.", "But that doesn't mean they're safe..."]); // the arrival text stays on the world map
    said.length = 0;
    await fightNext(r, 'ogre-toll');
    expect(said).toEqual(['A band of ogres has made camp on the hunting paths.', 'Two massive brutes guard the front, clubs at the ready.', 'Behind them, hunters with crossbows take aim while shamans mutter arcane words.', 'Roll for Initiative!', 'The way forward lies clear once again.']);
    expect(session.flags.o1_cleared).toBe(true);
    expect(shown('ogre-toll', 'world-map')).toBe(false);
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 6, y: 18 });
    expect(said).toEqual(['The path is now safe, thanks to you!']);

    // 7. Quetzi's Shrine (1A's end)
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 5, y: 14 });
    expect(said.map((t) => t.slice(0, 22))).toEqual(['You arrive at the anci', 'It is a sacred place, ']);
    said.length = 0;
    await fightNext(r, 'oracles-shrine');
    expect(said.slice(0, 8).map((t) => t.slice(0, 22))).toEqual([
      "There's a divine prese", 'I can feel a spirit. A', 'Look! Civilians! That ', 'This is dredging up so', 'Look at those runes on', 'Three hundred years I ', 'And now you come to un', 'Roll for Initiative!',
    ]);
    expect(said.slice(8)).toEqual([
      'Vessan is defeated, and the spirits begin to settle.', 'You touch Quetzi, but her scales are colder than the oncoming winter.', 'She saved me and poppa.',
      'We came to burn her an offering. She kept Vessan from hurting us.', 'We owe her, and you all, everything.', "We've got to get her back to Ishetar, and fast!",
    ]);
    expect(session.flags.oracle_cleared).toBe(true);
    expect(session.runes).toEqual([]); // no rune of resolve
    expect(session.flags.ch1_done).toBeUndefined();
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 5, y: 14 });
    expect(saidHas('The Shrine has been cleansed, thanks to you.')).toBe(true);

    // 8. back in Ishetar with Quetzi (1B): Rowena, the heroes at the well, Sombra opens the den
    expect(shown('meris')).toBe(false);
    for (const [id, line] of [
      ['rowena-start', 'Azzana has her heating up in the bakery.'],
      ['hero-vicas-0', 'I know how bodies work'],
      ['hero-azrael-1', 'Scalp-real'],
      ['hero-thump-2', 'Old Maple Tree as soon as possible'],
      ['hero-rooker-3', 'an academic endeavor'],
    ] as const) {
      said.length = 0;
      await r.fire({ on: 'interact', map: 'ishetar-town', entity: id });
      expect(saidHas(line), id).toBe(true);
    }
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 15, y: 20 });
    expect(battles).toEqual([]);
    expect(saidHas('A powerful stench')).toBe(true); // still sealed until Sombra speaks
    said.length = 0;
    answers = [4];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(said.slice(0, 3)).toEqual(['A corrupted celestial? And they tried to kill Quetzi?', "I don't like this one bit. I'll search our ancient tomes and see if I can help somehow...", 'That cave that reeks of brimstone? Hellhounds. Their hearts burn hot enough to fuel the ritual.']);
    expect(session.flags.den_open).toBe(true);

    // 9. the Hellhound Den
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 15, y: 20 });
    expect(said).toEqual(['...growl...', 'Something large is hunting you. No, somethings!']); // the cave mouth on the travel map; the heroes' lines wait for the battle map
    said.length = 0;
    await fightNext(r, 'hellhound-den');
    expect(said).toEqual(["We've got a family waiting on us. Let's not do anything too crazy.", "These beasts don't belong this close to Ishetar.", "If we leave them, they'll just cause trouble later.", 'Monster parts are powerful spell components...', "Then let's do this. By the book. No mistakes.", 'Roll for Initiative!', 'The monsters are felled, and all is quiet once more...', "The heroes take the hounds' hearts."]);
    expect(session.flags.den_cleared).toBe(true);
    expect(session.bag['hound-heart']).toBe(2);
    said.length = 0;
    await r.fire({ on: 'step', map: 'world-map', x: 15, y: 20 });
    expect(saidHas('The path is now safe, thanks to you!')).toBe(true);

    // 10. the Old Maple Tree: the ritual, the fight, Quetzi wakes
    said.length = 0;
    await r.fire({ on: 'interact', map: 'world-map', entity: 'maple-tree' });
    expect(said).toEqual([]); // the ritual plays on the battle map
    await fightNext(r, 'maple-tree');
    expect(said).toHaveLength(19);
    expect(said[0]).toBe("Our heroes place Quetzi amidst the roots of the ancient Maple Tree, the hounds' hearts burning around her...");
    expect(said[7]).toBe('...and the shadows that cling to Quetzi rise up!');
    expect(said[8]).toBe('Roll for Initiative!');
    expect(said[9]).toBe('The shadows dissipate, and Quetzi stirs...');
    expect(said[18]).toMatch(/^When I recover/);
    expect(said.join(' ')).not.toMatch(/TO BE CONTINUED/i);
    expect(session.bag['hound-heart']).toBeUndefined();

    // 11. Ishetar at the end of the chapter: ch1_done, the original's last lines
    expect(warps.at(-1)).toBe(spotAt('east-gate'));
    expect(session.flags).toMatchObject({ ch1_done: true, surgery_done: true, surgery_begun: true });
    expect(shown('rowena') && shown('rowena-start') === false).toBe(true);
    expect(shown('hero-vicas-0') || shown('hero-azrael-1') || shown('hero-thump-2') || shown('hero-rooker-3')).toBe(false);
    for (const [id, line] of [
      ['rowena', "Rest now, heroes. You've earned it."],
      ['guard-north-2', 'First the devils, then those hellhounds'],
      ['guard-east-2', 'The path to the Old Maple Tree should be safe.'],
      ['baker', 'Free bread for you, anytime.'],
      ['gertrude-start', 'you saved Meris AND her family'],
      ['young-boy', 'You fought HELLHOUNDS'],
      ['young-girl', 'a little dragon'],
    ] as const) {
      said.length = 0;
      await r.fire({ on: 'interact', map: 'ishetar-town', entity: id });
      expect(saidHas(line), id).toBe(true);
    }
    said.length = 0;
    session.party[0].hp = 1;
    answers = [0];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'shrine' });
    expect(saidHas('*The flame burns bright. You sense the gods are pleased with your heroism.*')).toBe(true);
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(services).toEqual(['save']);
    services.length = 0;
    said.length = 0;
    answers = [3, 4]; // Relearn, then Close: the menu without the old lines
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(services.at(-1)).toBe('relearner');
    expect(saidHas('corrupted celestial')).toBe(false);
    // the maple is quiet again, and Chapter 2 starts from here: once the cart sets out the town's Chapter 1 people leave and Keeper Vespa stays where she is
    said.length = 0;
    await r.fire({ on: 'interact', map: 'world-map', entity: 'maple-tree' });
    expect(battles).toEqual([]);
    expect(saidHas('It is peaceful here.')).toBe(true);
    session.flags.ch2_started = true;
    expect(shown('baker') || shown('guard-north-2')).toBe(false);
    expect(shown('vespa')).toBe(true);

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(5); // the gate, the ogres, the shrine, the den, the maple
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);
    expect(partyMembers().length).toBe(5);
  });

  it('the ogres are required: every way through the neck north stops the party until they are beaten, and Red Vale turns it back', async () => {
    replaceSession(newGameSession(c));
    for (const x of [5, 7]) {
      battles.length = 0;
      await new StoryRunner(host()).fire({ on: 'step', map: 'world-map', x, y: 18 });
      expect(battles).toEqual(['ogre-toll']);
    }
    battles.length = 0;
    await new StoryRunner(host()).fire({ on: 'approach', map: 'world-map', entity: 'ogre-toll' });
    expect(battles).toEqual(['ogre-toll']);
    session.flags.o1_cleared = true;
    battles.length = 0;
    await new StoryRunner(host()).fire({ on: 'step', map: 'world-map', x: 5, y: 18 });
    expect(battles).toEqual([]);
    // the Red Vale pass turns the party back, and the world map holds the five places and nothing else
    said.length = 0;
    warps.length = 0;
    await new StoryRunner(host()).fire({ on: 'step', map: 'world-map', x: 9, y: 1 });
    expect(said).toEqual(["This pass leads to the Red Vale. It's much too dangerous!"]);
    expect(warps.at(-1)).toBe(spotAt('red-vale-back', 'world-map'));
    expect(c.maps['world-map'].entities.map((e) => e.id).sort()).toEqual(['den-mouth-rock', 'maple-tree', 'ogre-toll', 'quetzi-shrine', 'red-vale-sign']);
    // arriving in Ishetar from the map shows the original's lines, then the town's north gate
    said.length = 0;
    await new StoryRunner(host()).fire({ on: 'step', map: 'world-map', x: 5, y: 23 });
    expect(said).toEqual(['The village of Ishetar lies ahead.', 'Smoke rises gently from the chimneys. Home.']);
    expect(warps.at(-1)).toBe(spotAt('north-gate'));
    expect(c.npcs.baker.name).toBe('Azzana');
  });

  it('the alarm only ever sounds once, and the gate trigger is the tiles inside the south gate', async () => {
    replaceSession(newGameSession(c));
    battles.length = 0;
    const r = new StoryRunner(host());
    expect(await r.fire({ on: 'step', map: 'ishetar-town', x: 21, y: 19 })).toBe(true);
    expect(battles).toEqual(['south-gate']);
    battles.length = 0;
    expect(await r.fire({ on: 'step', map: 'ishetar-town', x: 20, y: 19 })).toBe(false); // already sounded
    expect(battles).toEqual([]);
  });

  it('the hero you choose leads and is named in the town (D-136): Lyra picked, the other four stand at the well in the original order', async () => {
    replaceSession(newGameSession(c, 'lyra'));
    expect(session.leader).toBe('lyra');
    expect(session.party[0].id).toBe('lyra');
    expect(session.party.map((h) => h.id).sort()).toEqual(['azrael', 'lyra', 'rooker', 'thump', 'vicas']);
    const at = (id: string) => c.maps['ishetar-town'].entities.find((e) => e.id === id)!.at;
    expect(shown('hero-vicas-0') && shown('hero-azrael-1') && shown('hero-thump-2') && shown('hero-rooker-3')).toBe(true);
    expect([at('hero-vicas-0'), at('hero-azrael-1'), at('hero-thump-2'), at('hero-rooker-3')]).toEqual([{ x: 17, y: 11 }, { x: 19, y: 11 }, { x: 17, y: 13 }, { x: 19, y: 13 }]);
    expect(shown('hero-lyra-1') || shown('hero-azrael-0') || shown('hero-thump-3')).toBe(false);
    said.length = 0;
    await new StoryRunner(host()).fire({ on: 'interact', map: 'ishetar-town', entity: 'rowena-start' });
    expect(saidHas('Oh Lyra, nice to see you!')).toBe(true);
    // and they stand through 1A and 1B, then leave at ch1_done
    Object.assign(session.flags, { gate_cleared: true, oracle_cleared: true });
    expect(shown('hero-vicas-0')).toBe(true);
    session.flags.ch1_done = true;
    expect(shown('hero-vicas-0')).toBe(false);
  });

  it('a defeat at the gate puts the party back on its feet and starts the fight again, with no added line', async () => {
    replaceSession(newGameSession(c));
    battles.length = 0;
    said.length = 0;
    session.party[0].knockedOut = true;
    session.party[0].hp = 0;
    await new StoryRunner(host()).fire({ on: 'defeat', encounter: 'south-gate' });
    expect(session.party[0]).toMatchObject({ knockedOut: false, hp: session.party[0].maxHp });
    expect(battles).toEqual(['south-gate']);
    expect(said).toEqual([]);
  });

  it("the five battles are the original's: size, start squares, roster, props and tier (Q-26b, D-174 to D-185)", () => {
    const count = (id: string) => {
      const out: Record<string, number> = {};
      for (const e of c.encounters[id].enemies) out[e.monster] = (out[e.monster] ?? 0) + 1;
      return out;
    };
    const at = (id: string, monster: string) => c.encounters[id].enemies.filter((e) => e.monster === monster).map((e) => `${e.x},${e.y}`);
    const size = (id: string) => [c.encounters[id].width, c.encounters[id].height];

    // the South Gate: 21x26, only the outside of the gate (notes 11, 12, Q-36): the wall along the top with one gate arch, the
    // party just outside it, the devils coming up the road, everyone at the original's distances from one another
    expect(size('south-gate')).toEqual([21, 26]);
    expect(count('south-gate')).toEqual({ lemure: 4, imp: 4, 'spined-devil': 1 });
    expect(c.encounters['south-gate'].waves).toEqual([]); // no burst
    expect(c.encounters['south-gate'].heroStarts.map((p) => `${p.x},${p.y}`)).toEqual(['10,4', '8,5', '12,5', '7,6', '14,6']);
    expect(at('south-gate', 'spined-devil')).toEqual(['11,24']);
    expect(c.encounters['south-gate'].props).toEqual([{ art: 'meris', x: 10, y: 9 }]);
    expect(c.encounters['south-gate'].tiles.flat().filter((t) => t === 'gateArch')).toHaveLength(1);
    expect(c.encounters['south-gate'].tiles[1][10]).toBe('gateArch');
    expect(c.encounters['south-gate'].difficulty).toBe('normal');

    // the Hunting Paths: a long forest path, 2 club, 2 crossbow and 2 mage ogres with the original's abilities
    expect(size('ogre-toll')).toEqual([20, 24]); // the original's window x 6-25, y 7-30 (note 20, Q-36)
    expect(count('ogre-toll')).toEqual({ ogre: 2, 'ogre-crossbow': 2, 'ogre-mage': 2 });
    expect(c.encounters['ogre-toll'].heroStarts.map((p) => p.y)).toEqual([21, 21, 21, 21, 21]);
    expect(c.monsters.ogre.abilities).toEqual(['club-smash']);
    expect(c.monsters['ogre-crossbow'].abilities).toEqual(['crossbow-bolt']);
    expect(c.monsters['ogre-mage'].abilities).toEqual(['arcane-bolt', 'hold', 'ogre-shatter']);
    expect(c.abilities['club-smash'].damage).toEqual({ fixed: 0, count: 2, sides: 4 });
    expect(c.abilities['crossbow-bolt']).toMatchObject({ range: 3, damage: { fixed: 0, count: 1, sides: 8 } });
    expect(c.encounters['ogre-toll'].difficulty).toBe('normal');

    // Quetzi's Shrine: 24x16, the heroes west, the shrine with Vessan, 4 wisps, Quetzi, Dalrick and Mickell on the far side (note 23, Q-36)
    expect(size('oracles-shrine')).toEqual([24, 16]);
    expect(count('oracles-shrine')).toEqual({ vessan: 1, 'divine-wisp': 4 });
    expect(c.encounters['oracles-shrine'].waves).toEqual([]); // no elk phase, no second wave
    expect(at('oracles-shrine', 'vessan')).toEqual(['16,8']);
    expect(c.encounters['oracles-shrine'].props?.map((p) => `${p.art} ${p.x},${p.y}`)).toEqual(['quetzi 17,8', 'villager-male 19,7', 'young-boy 19,9']);
    expect(c.monsters.vessan.abilities).toEqual(['arcane-bolt', 'hold', 'celestial-storm']);
    expect(c.encounters['oracles-shrine'].difficulty).toBe('boss');

    // the Hellhound Den: 16x18 cave running north (two rows deeper, note 33), 1 hellhound deep inside and 4 death dogs along the sides
    expect(size('hellhound-den')).toEqual([16, 18]);
    expect(count('hellhound-den')).toEqual({ hellhound: 1, 'death-dog': 4 });
    expect(at('hellhound-den', 'hellhound')).toEqual(['7,5']);
    expect(c.encounters['hellhound-den'].difficulty).toBe('hard');

    // the Old Maple Tree: 24x16 clearing, 4 divine and 4 dark wisps, Quetzi lying at the roots
    expect(size('maple-tree')).toEqual([24, 16]);
    expect(count('maple-tree')).toEqual({ 'divine-wisp': 4, 'divine-wisp-dark': 4 });
    expect(c.monsters['divine-wisp-dark']).toMatchObject({ art: 'divine-wisp-dark', abilities: ['arcane-bolt', 'hold', 'poison-spit'] });
    expect(c.encounters['maple-tree'].props).toEqual([{ art: 'quetzi', x: 11, y: 9 }]);
    expect(c.encounters['maple-tree'].difficulty).toBe('hard');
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
