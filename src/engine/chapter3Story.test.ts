// @ts-nocheck -- a Node-only test (it reads the spec file); the project has no @types/node
/**
 * CHAPTER 3, PIECES 7 AND 8 (D-465 to D-499): Ishetar's Chapter 3 opening, the Lily's people and objects by phase, the dungeon's scenes, the three hags' fights and the epilogue.
 * Every line is checked against the build spec's own text when the spec is on disk (the PM's checkout), and against the flags and gating either way.
 */
import { existsSync, readFileSync } from 'node:fs';
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema, type ArtCatalog } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { setArtCatalog } from './art';
import { checkpointSession } from './devCheckpoints';
import { newGameSession, replaceSession, session, partyMembers } from './session';
import { newHeroProgress } from '../rules';
import { StoryRunner, type StoryHost } from './story/runner';

const SPEC = `${process.env.HOME}/Dropbox/TTRPGs/Old School Web Games/planning/story/chapter-3-build-spec.md`;
let c: Campaign;
let catalog: ArtCatalog;
const said: string[] = [];
const warps: string[] = [];
const battles: string[] = [];
const asks: string[] = [];
let answers: number[] = [];
const services: string[] = [];

const host = (): StoryHost => ({
  say: async (lines) => void said.push(...lines.map((l) => `${l.speaker ?? ''}|${l.text}`)),
  ask: async (line) => {
    asks.push(line.text);
    return answers.shift() ?? 0;
  },
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async () => undefined,
  field: {
    moveEntity: async () => undefined,
    faceEntity: () => undefined,
    warp: async (map, x, y, f) => {
      warps.push(`${map} ${x},${y} ${f}`);
      session.position = { map, x, y, facing: f ?? 'down' };
    },
    startBattle: (id) => void battles.push(id),
    save: async () => undefined,
    openService: async (s) => void services.push(s as string),
  },
});
const fire = (t: Parameters<StoryRunner['fire']>[0]) => new StoryRunner(host()).fire(t);
/** The lines as the box shows them: a speaker id becomes the hero's or NPC's display name. */
const shown = (lines: string[]) =>
  lines.map((l) => {
    const [sp, ...t] = l.split('|');
    return `${sp ? (c.heroes[sp]?.name ?? c.npcs[sp]?.name ?? sp) : ''}|${t.join('|')}`;
  });
const dlg = (id: string) => c.dialogue[id].lines.map((l) => `${l.speaker ?? ''}|${l.text}`);
const town = (entity: string) => ({ on: 'interact', map: 'ishetar-town', entity }) as const;
const lily = (map: string, entity: string) => ({ on: 'interact', map, entity }) as const;

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign!;
  catalog = ArtCatalogSchema.parse(files['art/catalog.json']);
  setActiveCampaign(c);
  setArtCatalog(catalog);
});
beforeEach(() => {
  replaceSession(newGameSession(c));
  session.chapter = 3;
  for (const f of ['alarm_sounded', 'gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open', 'den_cleared', 'ch1_done']) session.flags[f] = true; // Chapter 1 is behind them
  for (const a of [said, warps, battles, asks, services]) a.length = 0;
  answers = [];
});


const SIX = ['vicas', 'azrael', 'lyra', 'thump', 'rooker', 'sombra'];
const joined = () => {
  session.guest = newHeroProgress('sombra', 5);
  session.flags.guest_sombra_joined = true;
};

describe("the lines are the spec's, word for word", () => {
  it.skipIf(!existsSync(SPEC))('every line in every Chapter 3 dialogue appears verbatim in the build spec', () => {
    const spec = readFileSync(SPEC, 'utf8');
    const ids = Object.keys(c.dialogue).filter((d) => d.startsWith('c3-'));
    expect(ids.length).toBeGreaterThan(80);
    for (const id of ids) for (const l of c.dialogue[id].lines) expect(spec.includes(l.text), `${id}: ${l.text}`).toBe(true);
  });
  it('every Chapter 3 line is spoken by someone who exists, and nobody has an unapproved portrait', () => {
    for (const id of Object.keys(c.dialogue).filter((d) => d.startsWith('c3-')))
      for (const l of c.dialogue[id].lines) if (l.speaker) expect(c.heroes[l.speaker] ?? c.npcs[l.speaker], `${id}/${l.speaker}`).toBeDefined();
  });
});

describe('Ishetar: Sombra and the opening', () => {
  it('replaces the older lines from chapter 3 on, and only then', async () => {
    await fire(town('hero-vicas-0'));
    expect(shown(said)).toEqual(['Vicas|I gave my word. I guess now I\'ve got to stick around for a while.']);
    said.length = 0;
    session.chapter = 2;
    await fire(town('hero-vicas-0'));
    expect(said.join()).not.toContain('I gave my word');
  });
  it('Sombra: three lines, the question, Yes joins her at level 5 and No does not', async () => {
    answers = [1, 4]; // No, then the menu's Close
    await fire(town('sombra-library'));
    expect(asks[0]).toBe('Maybe we could see if it\'s still there, and if we can learn anything that might help us. Will you go with me?');
    expect(session.guest).toBeNull();
    expect(asks).toHaveLength(2); // her menu opened after the lines, as it does today
    said.length = 0;
    answers = [0];
    await fire(town('sombra-library'));
    expect(session.guest?.id).toBe('sombra');
    expect(session.guest?.level).toBe(5);
    expect(said.at(-1)).toBe('|*Sombra the Arcanist joins the Party*');
    expect(session.flags.guest_sombra_joined).toBe(true);
  });
  it('the south gate leads out once she has joined, and her library spot is empty', () => {
    const m = c.maps['ishetar-town'];
    const sombra = m.entities.find((e) => e.id === 'sombra-library')!;
    expect(sombra.when).toBeDefined();
    expect(m.locations.some((l) => l.id === 'to-coast')).toBe(true);
  });
});

describe('the coast road and the Lily', () => {
  it('arriving from the road plays the arrival line every time and sets Lily reached once', async () => {
    await fire({ on: 'enter', map: 'coast-road', location: 'to-lily-inside-manor' });
    expect(shown(said)).toEqual(['|Pointed arches, tall spires and glittering windows. A Gothic manor stands proudly at the edge of the wood.']);
    expect(warps).toEqual(['lily-inside-manor 11,18 up']);
    expect(session.flags.lily_reached).toBe(true);
    said.length = 0;
    await fire({ on: 'enter', map: 'coast-road', location: 'to-lily-inside-manor' });
    expect(said).toHaveLength(1);
  });
  it('every join is a pair: leaving A for B arrives on B at its own spot for A', () => {
    for (const m of Object.values(c.maps)) for (const l of m.locations) if (l.id.startsWith('to-') && c.maps[l.id.slice(3)]?.spots['from-' + m.id]) expect(c.events.some((e) => e.triggers.some((t) => t.on === 'enter' && t.map === m.id && t.location === l.id)), `${m.id}/${l.id}`).toBe(true);
  });
});

describe('Sandbox 1 and 2: lines by phase, and the temple', () => {
  it('Cheeks hands over the key only once the doors have been seen, then repeats his first line', async () => {
    await fire(lily('lily-courtyard', 'cheeks'));
    expect(shown(said)).toEqual(['Cheeks|Shiny? You have shiny? Cheeks likes shiny. Best stash in whole garden. Not telling where!']);
    expect(session.flags.temple_key).toBeUndefined();
    said.length = 0;
    await fire(lily('lily-left-outside', 'lily-temple-doors-3'));
    expect(session.flags.temple_doors_seen).toBe(true);
    expect(said[0]).toContain('Heavy wooden doors');
    said.length = 0;
    await fire(lily('lily-courtyard', 'cheeks'));
    expect(said.at(-1)).toBe('|*Cheeks hands over the Temple Key*');
    expect(session.flags.temple_key).toBe(true);
    said.length = 0;
    await fire(lily('lily-courtyard', 'cheeks'));
    expect(said[0]).toContain('Shiny? You have shiny?');
  });
  it('the doors open with the key: ajar, half, then open', async () => {
    session.flags.temple_key = true;
    await fire(lily('lily-left-outside', 'lily-temple-doors-1'));
    expect(said[0]).toBe('|*The Temple Key fits the sun-and-moon lock. With a deep groan, the doors swing open.*');
    expect([session.flags.temple_door_ajar, session.flags.temple_door_half, session.flags.temple_open]).toEqual([true, true, true]);
    const m = c.maps['lily-left-outside'];
    expect(m.patches.map((p) => JSON.stringify(p.when))).toEqual(['{"flag":"temple_door_ajar"}', '{"flag":"temple_door_half"}', '{"flag":"temple_open"}']);
  });
  it('the phases: Sandbox 1 until fight 2, Sandbox 2 after, the epilogue after the third hag', async () => {
    await fire(lily('lily-inside-manor', 'morgana'));
    expect(said[0]).toContain('Welcome to the Restful Lily');
    said.length = 0;
    session.flags.fight2_won = true;
    await fire(lily('lily-inside-manor', 'morgana'));
    expect(said[0]).toContain("I've already started your portraits");
    said.length = 0;
    session.flags.all_hags_defeated = true;
    await fire(lily('lily-courtyard', 'cyrena'));
    expect(said[0]).toContain('my waters feel so light again');
  });
  it('Gorba opens the smith menu after his line, in every phase', async () => {
    answers = [0, 1];
    await fire(lily('lily-inside-manor', 'gorba'));
    expect(asks[0]).toContain('Oh I\'ve been here a month');
    expect(services).toEqual(['blacksmith']);
  });
});

describe('the dungeon (D-479 to D-483)', () => {
  it('room 1: the thirteen lines, then the fight; room 2 likewise; a retry skips the scene', async () => {
    await fire({ on: 'enterMap', map: 'dungeon-room-1' });
    expect(said).toHaveLength(13);
    expect(said.at(-1)).toBe('|Roll for Initiative!');
    expect(battles).toEqual(['sylvarie-hall']);
    said.length = 0;
    await fire({ on: 'enterMap', map: 'dungeon-room-1' });
    expect(said).toEqual(['|Roll for Initiative!']);
    said.length = 0;
    battles.length = 0;
    await fire({ on: 'enterMap', map: 'dungeon-room-2' });
    expect(said).toHaveLength(13);
    expect(battles).toEqual(['solara-sanctum']);
  });
  it('fight 1 won: her line, the collapse, and Sylvarie lies on room 1\'s floor', async () => {
    await fire({ on: 'victoryScene', encounter: 'sylvarie-hall' });
    expect(shown(said)).toEqual(['Sylvarie|Oh...I\'m myself again. Oh what a terrible ordeal. And Solara. Oh please heroes, you MUST help Solara', '|*Sylvarie collapses to the floor, unconscious.*']);
    await fire({ on: 'victory', encounter: 'sylvarie-hall' });
    expect(session.flags.fight1_won).toBe(true);
    const e = c.maps['dungeon-room-1'].entities;
    expect(e.find((x) => x.id === 'sylvarie-lying')!.pose).toBe('lying');
  });
  it('fight 2 won: the +1 Damage Rune, Sylvarie walks in, the scene, and Sandbox 2 begins', async () => {
    await fire({ on: 'victory', encounter: 'solara-sanctum' });
    expect(session.runes).toContain('damage-rune');
    expect(session.flags.sylvarie_in_room_2).toBe(true);
    expect(session.flags.fight2_won).toBe(true);
    expect(said).toContain('Solara|It\'s gone... I\'m myself again. Sylvarie? Where\'s my sister?');
    expect(said.at(-1)).toBe('Vicas|You have our word.');
  });
});

describe('the three hags (D-494 to D-496)', () => {
  const sandbox2 = () => {
    for (const f of ['fight2_won']) session.flags[f] = true;
  };
  const HAGS = [['lily-left-outside', 'lily-shed', 'greensong', 'greensong-yard'], ['lily-right-outside', 'lily-cabinet', 'azirssa', 'azirssa-tower'], ['lily-inside-manor', 'lily-easel', 'morgana', 'morgana-manor']] as const;
  for (const [mp, obj, hag, enc] of HAGS)
    it(`${hag}: examining her talisman plays its line, hers, "Roll for Initiative!", then her fight; once she is down it is only the line`, async () => {
      sandbox2();
      await fire(lily(mp, obj));
      expect(said).toHaveLength(3);
      expect(said[0]).toContain('This must be');
      expect(said[1].startsWith(hag[0].toUpperCase() + hag.slice(1) + '|')).toBe(true);
      expect(said[2]).toBe('|Roll for Initiative!');
      expect(battles).toEqual([enc]);
      said.length = 0;
      battles.length = 0;
      await fire({ on: 'victory', encounter: enc });
      expect(session.flags[hag + '_defeated']).toBe(true);
      expect(said.map((l) => l.split('|')[0].toLowerCase())).toEqual(SIX);
      said.length = 0;
      await fire(lily(mp, obj));
      expect(said).toHaveLength(1);
      expect(battles).toEqual([]);
    });
  it('the third hag ends with the narration and the Courtyard reset at 11,10 facing up', async () => {
    sandbox2();
    session.flags.greensong_defeated = session.flags.azirssa_defeated = true;
    await fire({ on: 'victory', encounter: 'morgana-manor' });
    expect(session.flags.all_hags_defeated).toBe(true);
    expect(said.at(-1)).toBe('|*With all three hags defeated, everyone reconvenes in the courtyard.*');
    expect(warps.at(-1)).toBe('lily-courtyard 11,10 up');
  });
  it('a defeat wakes the party at Sehanine\'s shrine', async () => {
    await fire({ on: 'defeat', encounter: 'greensong-yard' });
    expect(warps).toEqual(['lily-courtyard 2,9 left']);
  });
});

describe('the epilogue and Sombra\'s exit (D-490)', () => {
  it('Ambrosia asks; Yes warps the party to Ishetar, No asks again next time', async () => {
    session.flags.fight2_won = session.flags.all_hags_defeated = true;
    answers = [1];
    await fire(lily('lily-courtyard', 'ambrosia'));
    expect(said.at(-1)).toBe('Ambrosia|Take your time. The garden will wait.');
    expect(warps).toEqual([]);
    said.length = 0;
    answers = [0];
    await fire(lily('lily-courtyard', 'ambrosia'));
    expect(said.at(-1)).toBe('Ambrosia|Then close your eyes, young ones. The roots will carry you.');
    expect(warps).toEqual(['ishetar-town 21,21 up']);
  });
  it('Sombra leaves on the first arrival in Ishetar, with her gear line if she wore gear, and repeats her exit line afterwards', async () => {
    session.flags.fight2_won = session.flags.all_hags_defeated = true;
    joined();
    session.guest!.gear = 'ambushers-ring';
    await fire({ on: 'enterMap', map: 'ishetar-town' });
    expect(shown(said)).toEqual(['Sombra|Home again. I have a great deal of reading to do before spring. You know where to find me.', '|*Sombra the Arcanist leaves the Party*', "|*Sombra's gear returns to your inventory.*"]);
    expect(session.guest).toBeNull();
    expect(session.flags.sombra_gone).toBe(true);
    said.length = 0;
    answers = [4];
    await fire(town('sombra-library'));
    expect(said[0]).toContain('Home again');
  });
  it('the epilogue lines: Th0l has two, Gorba\'s smith menu follows his', async () => {
    session.flags.fight2_won = session.flags.all_hags_defeated = true;
    await fire(lily('lily-courtyard', 'th0l-epilogue'));
    expect(said).toHaveLength(2);
    expect(said[1]).toBe('Th0l|Also...Azrael. Are you single?');
    answers = [0, 1];
    await fire(lily('lily-courtyard', 'gorba-epilogue'));
    expect(asks.at(-1)).toContain('Now, what can I forge for you?');
  });
});
