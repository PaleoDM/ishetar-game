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
/** Hrothgar's opener for the current set, then his menu closed at once. */
async function hrothgarSays(r: StoryRunner, line: string) {
  said.length = 0;
  answers = [4];
  await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'hrothgar' });
  expect(saidHas(line), 'hrothgar').toBe(true);
  expect(saidHas('show those demons what ya got')).toBe(true);
}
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
    // the maple is a place on the world map (a location the party walks onto), not an entity to press and not in town
    expect(c.maps['world-map'].locations.map((l) => l.id)).toEqual(['ishetar', 'ogres', 'shrine', 'red-vale', 'den', 'maple']);
    expect(c.maps['ishetar-town'].entities.some((e) => e.id === 'maple-tree')).toBe(false);
    // the east guard stands IN the east gate's opening (the wall's gap is at 26,12) in every set, and Sombra stands in front of the library (notes 1, 15)
    const where = (id: string) => c.maps['ishetar-town'].entities.find((e) => e.id === id)!.at;
    expect(where('guard-east')).toEqual({ x: 25, y: 12 });
    expect(where('sombra-library')).toEqual({ x: 17, y: 6 }); // in front of the library door (note 43)
    expect(shown('quetzi-bakery')).toBe(false);
    expect(shown('quetzi-bakery-healed')).toBe(false);
    // Rowena's history first, then she notices the hero (note 2)
    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'rowena-start' });
    expect(said.map((t) => t.slice(0, 12))).toEqual(['Ishetar is a', 'For centurie', 'Oh Lyra, nic']);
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
    expect(shown('rowena-start') && shown('meris') && shown('guard-north-2') && shown('guard-east') && shown('baker')).toBe(true);
    expect(shown('guard-north')).toBe(false); // the north guard stands aside; the east guard still blocks the east gate
    expect(shown('hero-vicas-0') && shown('hero-azrael-1') && shown('hero-thump-2') && shown('hero-rooker-3')).toBe(true);
    for (const [id, line] of [
      ['rowena-start', 'Please, travel to the North Gate'],
      ['meris', "My husband took our oldest to pay respects at Old Quetzi's Shrine."],
      ['guard-north-2', 'Steer clear of the Red Vale'],
      ['guard-east', 'The south gate is secure again'],
      ['vespa', "No one passed through the Gatekeeper's door today"],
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
      if (id === 'gertrude-start') answers = [1]; // after the gate she offers the training arena (D-240): No
      await r.fire({ on: 'interact', map: 'ishetar-town', entity: id });
      expect(saidHas(line), id).toBe(true);
    }
    await hrothgarSays(r, 'Well fought! Those blades of yours held up nicely.');
    said.length = 0;
    answers = [3, 4];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(saidHas('Devils. At the gate.')).toBe(true);
    expect(services).toEqual(['relearner']);
    services.length = 0;
    session.party[0].hp = 1; // Pelor's shrine rests and saves; Keeper Vespa never does
    const downed = session.party[2]; // a hero still down after a battle stays down until the shrine (D-047), which brings them back
    downed.hp = 0;
    downed.knockedOut = true;
    answers = [0];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'shrine' });
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(downed.knockedOut).toBe(false);
    expect(downed.hp).toBe(downed.maxHp);
    expect(services).toEqual(['save']);
    services.length = 0;
    // the north gate opens onto the world map
    await r.fire({ on: 'step', map: 'ishetar-town', x: 14, y: 1 });
    expect(warps.at(-1)).toBe('world-map 5,21');

    // 5. 1A on the world map: the sealed den and the sealed maple say what they are, each when the party walks onto it
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'den' });
    expect(saidHas('A powerful stench of fire and brimstone permeates this cave.')).toBe(true);
    expect(battles).toEqual([]);
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'maple' });
    expect(saidHas('its trunk wider than a house')).toBe(true);
    expect(saidHas('It is peaceful here.')).toBe(true);
    expect(battles).toEqual([]);

    // 6. the Hunting Paths: the ogres are required (the trail is one square wide where they stand)
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'ogres' });
    expect(said).toEqual(["These old hunting trails are well worn.", "But that doesn't mean they're safe..."]); // the arrival text stays on the world map
    said.length = 0;
    await fightNext(r, 'ogre-toll');
    expect(said).toEqual(['A band of ogres has made camp on the hunting paths.', 'Two massive brutes guard the front, clubs at the ready.', 'Behind them, hunters with crossbows take aim while shamans mutter arcane words.', 'Roll for Initiative!', 'The way forward lies clear once again.']);
    expect(session.flags.o1_cleared).toBe(true);
    expect(shown('ogre-toll', 'world-map')).toBe(false);
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'ogres' });
    expect(said).toEqual([]); // the ogres are gone, so their square is silent (note 27)
    expect(battles).toEqual([]);

    // 7. Quetzi's Shrine (1A's end)
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'shrine' });
    expect(said.map((t) => t.slice(0, 22))).toEqual(['You arrive at the anci', 'It is a sacred place, ']);
    said.length = 0;
    await fightNext(r, 'oracles-shrine');
    expect(said.slice(0, 8).map((t) => t.slice(0, 22))).toEqual([
      "There's a divine prese", 'I can feel a spirit. A', 'Look! Civilians! That ', 'This is dredging up so', 'Look at those runes on', 'Three hundred years I ', 'And now you come to un', 'Roll for Initiative!',
    ]);
    expect(said.slice(8)).toEqual([
      'Vessan is defeated, and the spirits begin to settle.', 'You touch Quetzi, but her scales are colder than the oncoming winter.', 'She saved me and poppa.',
      'We came to burn her an offering. She kept Vessan from hurting us.', 'We owe her, and you all, everything.', "We've got to get her back to Ishetar, and fast!",
      'Found a +1 Damage Rune!', // the boss reward, once the screen is back on the world map
    ]);
    expect(session.flags.oracle_cleared).toBe(true);
    expect(session.runes).toEqual(['damage-rune']); // Vessan's boss reward, a fixed point (D-053)
    expect(saidHas('Found a +1 Damage Rune!')).toBe(true);
    expect(session.flags.ch1_done).toBeUndefined();
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'shrine' });
    expect(saidHas('The Shrine has been cleansed, thanks to you.')).toBe(true);
    expect(battles).toEqual([]);

    // 8. back in Ishetar with Quetzi (1B): Rowena, the heroes at the well, Sombra opens the den
    expect(shown('meris')).toBe(false); // Meris is in set 2 only
    expect(shown('quetzi-bakery')).toBe(true); // Quetzi rests at the bakery from set 3, lying down (note 54)
    expect(shown('quetzi-bakery-healed')).toBe(false);
    expect(c.maps['ishetar-town'].entities.find((e) => e.id === 'quetzi-bakery')).toMatchObject({ at: { x: 9, y: 10 }, pose: 'lying' });
    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'quetzi-bakery' });
    expect(saidHas('Quetzi is resting. She feels cold to the touch')).toBe(true);
    for (const [id, line] of [
      ['rowena-start', 'Azzana has her heating up in the bakery.'],
      ['baker', 'the poor dear still says she\'s cold'],
      ['gertrude-start', 'Old Quetzi has watched over this coast'],
      ['young-boy', 'Is that really a DRAGON'],
      ['young-girl', 'Now we have to keep Quetzi safe'],
      ['guard-north-2', 'even old Quetzi!'],
      ['guard-east', 'Quetzi looked so pale'],
      ['vespa', "Quetzi stands at the Gatekeeper's door"],
      ['hero-vicas-0', 'I know how bodies work'],
      ['hero-azrael-1', 'Scalp-real'],
      ['hero-thump-2', 'Old Maple Tree as soon as possible'],
      ['hero-rooker-3', 'an academic endeavor'],
    ] as const) {
      said.length = 0;
      if (id === 'gertrude-start') answers = [1]; // after the gate she offers the training arena (D-240): No
      await r.fire({ on: 'interact', map: 'ishetar-town', entity: id });
      expect(saidHas(line), id).toBe(true);
    }
    await hrothgarSays(r, 'Brought Quetzi home, eh?');
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'den' });
    expect(battles).toEqual([]);
    expect(saidHas('A powerful stench')).toBe(true); // still sealed until Sombra speaks
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'maple' });
    expect(said).toEqual(['The spirits can mend her, but the ritual needs magical fire. Sombra might know where to find some.']); // Thump (D-217)
    expect(battles).toEqual([]);
    said.length = 0;
    answers = [4];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(said.slice(0, 3)).toEqual(['A corrupted celestial? And they tried to kill Quetzi?', "I don't like this one bit. I'll search our ancient tomes and see if I can help somehow...", 'Magic heat. She needs magical heat! A trapper swears that brimstone cave is a hellhound nest. Their hearts are a powerful reagent!']);
    expect(session.flags.den_open).toBe(true);

    // 9. the Hellhound Den
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'den' });
    expect(said).toEqual(['...growl...', 'Something large is hunting you. No, somethings!']); // the cave mouth on the travel map; the heroes' lines wait for the battle map
    said.length = 0;
    await fightNext(r, 'hellhound-den');
    expect(said).toEqual(["We've got a family waiting on us. Let's not do anything too crazy.", "These beasts don't belong this close to Ishetar.", "If we leave them, they'll just cause trouble later.", 'Monster parts are powerful spell components...', "Then let's do this. By the book. No mistakes.", 'Roll for Initiative!', 'The monsters are felled, and all is quiet once more...', "The heroes take the hounds' hearts."]);
    expect(session.flags.den_cleared).toBe(true);
    // the hearts are story, not inventory (D-236): clearing the den is what opens the ritual; nothing goes into the bag
    expect(Object.keys(session.bag).some((id) => /heart/.test(id))).toBe(false);
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'den' });
    expect(said).toEqual(['The monsters are felled, and all is quiet once more...']);
    expect(battles).toEqual([]);
    // between the den and the maple everyone keeps set 3
    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'young-boy' });
    expect(saidHas('Is that really a DRAGON')).toBe(true);

    // 10. the Old Maple Tree: the ritual, the fight, Quetzi wakes
    // (note 55) the shadows are off the map for the ritual and come in on the line that names them; the battle music waits for them
    const maple = c.encounters['maple-tree'];
    expect(maple.enemies).toHaveLength(8);
    expect(maple.enemies.every((e) => e.offstage && e.tag === 'shadows')).toBe(true);
    expect(maple.musicOnAppear).toBe(true);
    expect(maple.music).toBe('battle');
    const intro = c.events.find((e) => e.id === 'c1-maple-intro')!;
    expect(intro.actions.map((a) => (a.do === 'say' ? a.dialogue : a.do))).toEqual(['c1-maple-ritual', 'appear', 'c1-maple-roll']);
    expect(c.dialogue['c1-maple-ritual'].lines.at(-1)!.text).toBe('...and the shadows that cling to Quetzi rise up!');
    expect(c.dialogue['c1-maple-roll'].lines.map((l) => l.text)).toEqual(['Roll for Initiative!']);
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'maple' });
    expect(said).toEqual([]); // the ritual plays on the battle map
    await fightNext(r, 'maple-tree');
    expect(said).toHaveLength(19);
    expect(said[0]).toBe("Our heroes place Quetzi amidst the roots of the ancient Maple Tree, the hounds' hearts burning around her...");
    expect(said[7]).toBe('...and the shadows that cling to Quetzi rise up!');
    expect(said[8]).toBe('Roll for Initiative!');
    expect(said[9]).toBe('The shadows dissipate, and Quetzi stirs...');
    expect(said[18]).toMatch(/^When I recover/);
    expect(said.join(' ')).not.toMatch(/TO BE CONTINUED/i);

    // 11. Ishetar at the end of the chapter: ch1_done, the original's last lines
    expect(warps.at(-1)).toBe(spotAt('north-gate')); // every arrival from the world map lands at the north gate (note 38)
    expect(session.flags).toMatchObject({ ch1_done: true });
    expect(shown('quetzi-bakery')).toBe(false); // healed and standing (note 56)
    expect(shown('quetzi-bakery-healed')).toBe(true);
    said.length = 0;
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'quetzi-bakery-healed' });
    expect(saidHas("I'm finally starting to feel warm again")).toBe(true);
    expect(shown('hero-vicas-0') && shown('hero-azrael-1') && shown('hero-thump-2') && shown('hero-rooker-3')).toBe(true);
    for (const [id, line] of [
      ['rowena-start', 'Please escort Pinto to Vegepygmy Village'], // Chapter 2's opening (D-306): the card has played by now
      ['guard-north-2', 'First the devils, then those hellhounds'],
      ['guard-east', "I'm glad to see her color back."],
      ['baker', "I'll keep my oven burning as long as she needs."],
      ['gertrude-start', 'Get that wagon through, heroes.'],
      ['young-boy', 'Bring me back a bone!'],
      ['young-girl', 'a little dragon'],
      ['vespa', 'I lit a candle in thanks for each of you.'],
      ['hero-vicas-0', "Glad these hands are still steady"],
      ['hero-azrael-1', 'Cut a curse off a coatl'],
      ['hero-thump-2', 'The spirits at the maple are singing again'],
      ['hero-rooker-3', 'I\'ve already written to the Red Mantle'],
    ] as const) {
      said.length = 0;
      if (id === 'gertrude-start') answers = [1]; // after the gate she offers the training arena (D-240): No
      await r.fire({ on: 'interact', map: 'ishetar-town', entity: id });
      expect(saidHas(line), id).toBe(true);
    }
    await hrothgarSays(r, 'Be sure to try out new abilities in Gertrude');
    said.length = 0;
    session.party[0].hp = 1;
    answers = [0];
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'shrine' });
    expect(saidHas('*The flame burns bright. You sense the gods are pleased with your heroism.*')).toBe(false); // D-309: Pelor's shrine is the same in every version
    expect(saidHas('You burn your offering at the shrine. You find yourself fully rested.')).toBe(true);
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(services).toEqual(['save']);
    services.length = 0;
    said.length = 0;
    answers = [3, 4]; // Relearn, then Close, after her one set-4 line
    await r.fire({ on: 'interact', map: 'ishetar-town', entity: 'sombra-library' });
    expect(services.at(-1)).toBe('relearner');
    expect(saidHas('Quetzi lives, and the hounds are ash.')).toBe(true);
    expect(saidHas('corrupted celestial? And they')).toBe(false);
    // the maple is quiet again
    said.length = 0;
    await r.fire({ on: 'enter', map: 'world-map', location: 'maple' });
    expect(battles).toEqual([]);
    expect(saidHas('It is peaceful here.')).toBe(true);

    // every battle dropped something (D-053)
    expect(drops).toHaveLength(5); // the gate, the ogres, the shrine, the den, the maple
    for (const d of drops) expect(d.length).toBeGreaterThanOrEqual(1);
    expect(partyMembers().length).toBe(5);
  });

  it('the ogres are required: the trail is one square wide where they stand, their square is a location, and the Red Vale turns the party back once and then blocks', async () => {
    replaceSession(newGameSession(c));
    const wm = c.maps['world-map'];
    // the one-square neck: rows 17 and 18 have only the path open, so the ogres' square cannot be walked around
    for (const y of [17, 18]) expect(wm.tiles[y].map((t, x) => (c.terrain[t].kind !== 'blocked' && c.terrain[t].kind !== 'water' && x > 4 && x < 10 ? x : -1)).filter((x) => x >= 0)).toEqual([6]);
    expect(wm.locations.find((l) => l.id === 'ogres')).toMatchObject({ at: { x: 6, y: 18 }, w: 1, h: 1 });
    battles.length = 0;
    await new StoryRunner(host()).fire({ on: 'enter', map: 'world-map', location: 'ogres' });
    expect(battles).toEqual(['ogre-toll']);
    // no button, no standing beside it: only walking onto the location starts anything
    battles.length = 0;
    for (const t of [{ on: 'interact', map: 'world-map', entity: 'ogre-toll' }, { on: 'approach', map: 'world-map', entity: 'ogre-toll' }, { on: 'step', map: 'world-map', x: 5, y: 18 }] as const) await new StoryRunner(host()).fire(t);
    expect(battles).toEqual([]);
    session.flags.o1_cleared = true;
    await new StoryRunner(host()).fire({ on: 'enter', map: 'world-map', location: 'ogres' });
    expect(battles).toEqual([]);
    // the Red Vale pass: its line shows once, then the pass blocks with no line, and the world map holds the five places and nothing else
    said.length = 0;
    warps.length = 0;
    await new StoryRunner(host()).fire({ on: 'enter', map: 'world-map', location: 'red-vale' });
    expect(said).toEqual(["This pass leads to the Red Vale. It's much too dangerous!"]);
    expect(warps.at(-1)).toBe(spotAt('red-vale-back', 'world-map'));
    said.length = 0;
    await new StoryRunner(host()).fire({ on: 'enter', map: 'world-map', location: 'red-vale' });
    expect(said).toEqual([]);
    expect(warps.at(-1)).toBe(spotAt('red-vale-back', 'world-map'));
    expect(c.maps['world-map'].entities.map((e) => e.id).sort()).toEqual(['ogre-toll', 'quetzi-shrine', 'red-vale-sign']); // the den's mouth is ground now, one square (note 47)
    // the old fort and the shrine's platform are gone (notes 18, 22)
    expect(wm.tiles.flat().some((t) => t.startsWith('fort') || t === 'shrineFloor')).toBe(false);
    // arriving in Ishetar from the map: walk onto the houses, see the original's lines, then the town's north gate
    said.length = 0;
    await new StoryRunner(host()).fire({ on: 'enter', map: 'world-map', location: 'ishetar' });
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
    // and they stand through 1A, 1B and the end of the chapter
    Object.assign(session.flags, { gate_cleared: true, oracle_cleared: true });
    expect(shown('hero-vicas-0')).toBe(true);
    session.flags.ch1_done = true;
    expect(shown('hero-vicas-0')).toBe(true); // set 4 has their lines too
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

  it('every Chapter 1 fighter, hero or monster, has a real attack-scene sprite, not a stand-in', () => {
    const chars = ArtCatalogSchema.parse(testCampaignFiles('ishetar')['art/catalog.json']).characters;
    const standIn = (art: string) => {
      const p = chars[art]?.placeholder;
      return p === true || (Array.isArray(p) && p.includes('battle'));
    };
    const fighters = new Set<string>();
    for (const id of ['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den', 'maple-tree']) {
      const e = c.encounters[id];
      for (const p of e.party ?? []) fighters.add(c.heroes[p.hero].art);
      for (const m of [...e.enemies, ...e.waves.flatMap((w) => w.enemies)]) fighters.add(c.monsters[m.monster].art);
    }
    for (const h of Object.keys(c.heroes)) if (['vicas', 'azrael', 'lyra', 'thump', 'rooker'].includes(h)) fighters.add(c.heroes[h].art);
    expect([...fighters].filter(standIn)).toEqual([]);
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
    expect(c.monsters['ogre-mage'].abilities).toEqual(['arcane-bolt', 'hold', 'shatter']);
    expect(c.abilities['club-smash'].damage).toEqual({ fixed: 0, count: 2, sides: 4 });
    expect(c.abilities['crossbow-bolt']).toMatchObject({ range: 3, damage: { fixed: 0, count: 1, sides: 8 } });
    expect(c.encounters['ogre-toll'].difficulty).toBe('normal');

    // Quetzi's Shrine: 24x16, the heroes west, the shrine with Vessan, 4 wisps, Quetzi, Dalrick and Mickell on the far side (note 23, Q-36)
    expect(size('oracles-shrine')).toEqual([24, 16]);
    expect(count('oracles-shrine')).toEqual({ vessan: 1, 'divine-wisp': 4 });
    expect(c.encounters['oracles-shrine'].waves).toEqual([]); // no elk phase, no second wave
    // D-231: Vessan stands back over Quetzi and holds behind his wisps; two wisps start forward on the middle platform
    expect(at('oracles-shrine', 'vessan')).toEqual(['18,8']);
    expect(at('oracles-shrine', 'divine-wisp').sort()).toEqual(['11,7', '11,9', '15,7', '15,9']);
    expect(c.encounters['oracles-shrine'].enemies.find((e) => e.monster === 'vessan')?.holdBack).toEqual({ untilRound: 3, heroWithin: 4 });
    expect(c.encounters['oracles-shrine'].props?.map((p) => `${p.art} ${p.x},${p.y}`)).toEqual(['quetzi 17,8', 'villager-male 19,7', 'young-boy 19,9']);
    expect(c.monsters.vessan.abilities).toEqual(['arcane-bolt', 'hold', 'celestial-storm']);
    expect(c.encounters['oracles-shrine'].difficulty).toBe('boss');

    // the Hellhound Den: 16x18 cave running north (two rows deeper, note 33), 1 hellhound deep inside and 4 death dogs along the sides
    expect(size('hellhound-den')).toEqual([16, 18]);
    // D-234: two hellhounds and six death dogs (from one and four), the new ones further back than any first-turn bite
    expect(count('hellhound-den')).toEqual({ hellhound: 2, 'death-dog': 6 });
    expect(at('hellhound-den', 'hellhound')).toEqual(['7,5', '5,5']);
    expect(c.encounters['hellhound-den'].difficulty).toBe('hard');

    // the Old Maple Tree: 24x16 clearing, 4 divine and 4 dark wisps, Quetzi lying at the roots
    expect(size('maple-tree')).toEqual([24, 16]);
    expect(count('maple-tree')).toEqual({ 'divine-wisp': 4, 'divine-wisp-dark': 4 });
    // D-235: every wisp charges the party; the shadow wisps hold their squares for round 1 first
    for (const e of c.encounters['maple-tree'].enemies) {
      expect(e.charge, `${e.monster} ${e.x},${e.y}`).toBe(true);
      expect(e.holdBack, `${e.monster} ${e.x},${e.y}`).toEqual(e.monster === 'divine-wisp-dark' ? { untilRound: 2, heroWithin: 0 } : undefined);
    }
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

  it('no Chapter 1 event puts a story token in the inventory: every item it gives can be used (D-236, the hearts)', () => {
    const given: string[] = [];
    const walk = (acts: StoryAction[]) => {
      for (const a of acts) {
        if (a.do === 'giveItem') given.push(a.item);
        if (a.do === 'if') {
          walk(a.then);
          walk(a.else ?? []);
        }
        if (a.do === 'ask') for (const ch of a.choices) walk(ch.then);
      }
    };
    for (const e of c.events) if (e.id.startsWith('c1-')) walk(e.actions);
    for (const id of given) expect(c.items[id].heal ?? c.items[id].restoreMana ?? c.items[id].cleanse, id).toBeDefined();
    expect(c.items['hound-heart']).toBeUndefined();
  });

  it('every NPC you can talk to turns to face the hero: the engine does it, so no event needs to (note 45)', () => {
    const talked = new Set(c.events.flatMap((e) => e.triggers.flatMap((t) => (t.on === 'interact' ? [`${t.map}/${t.entity}`] : []))));
    for (const m of ['ishetar-town', 'world-map']) {
      for (const e of c.maps[m].entities) {
        if (e.kind !== 'npc' || !talked.has(`${m}/${e.id}`)) continue;
        // only a sleeper stays as it is; a statue that should not turn would say faceOnTalk: false here on purpose
        expect(e.faceOnTalk || e.pose === 'lying', `${m}/${e.id} turns to the hero`).toBe(true);
      }
    }
    // an event that turns its own speaker to the hero repeats what the engine already did
    const repeats = c.events.filter((e) =>
      e.actions.some((a) => a.do === 'faceEntity' && a.facing === 'player' && e.triggers.some((t) => t.on === 'interact' && t.entity === a.entity)),
    );
    expect(repeats.map((e) => e.id)).toEqual([]);
  });
});
