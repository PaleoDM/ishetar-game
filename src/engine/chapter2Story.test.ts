// @ts-nocheck -- a Node-only test (it reads the spec file); the project has no @types/node
/**
 * CHAPTER 2, PIECE 11a (D-306 to D-311, D-320, D-321, D-323, D-325 to D-329, D-337, D-339): Ishetar's Chapter 2 opening, fight 1's scene, and Kareth's map.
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
import { StoryRunner, type StoryHost } from './story/runner';
import { KARETH_PIKE_FRAMES } from '../../content/ishetar/art/sprites';

const SPEC = `${process.env.HOME}/Dropbox/TTRPGs/Old School Web Games/planning/story/chapter-2-build-spec.md`;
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
const pike = (entity: string) => ({ on: 'interact', map: 'great-pike', entity }) as const;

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
  session.chapter = 2;
  for (const f of ['alarm_sounded', 'gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open', 'den_cleared', 'ch1_done']) session.flags[f] = true; // Chapter 1 is behind them
  for (const a of [said, warps, battles, asks, services]) a.length = 0;
  answers = [];
});

const SCENES: Record<string, string[]> = {
  'c2-ishetar-rowena': [
    "rowena|You've done it. Quetzi is safe, the beasts are slain, and Ishetar breathes easier.",
    'rowena|I hate to ask more of you already, but times are dire.',
    "rowena|Our neighbors in the Red Vale need our help, and a traveling merchant is heading there soon. Please escort Pinto to Vegepygmy Village after you've had a rest.",
  ],
  'c2-ishetar-guard-east': ["guard|Quetzi looked so pale when you carried her in. I'm glad to see her color back."],
  'c2-ishetar-boy': ["young-boy|You're going to the RED VALE?! Real actual skeletons?! Bring me back a bone!"],
  'c2-ishetar-baker': ["baker|The poor dear's finally warm, thanks to you! Don't you worry; I'll keep my oven burning as long as she needs."],
  'c2-ishetar-gertrude': ["gertrude|Winter's coming for the Red Vale too. Get that wagon through, heroes. We all have to rely on each other."],
  'c2-ishetar-hrothgar': ["hrothgar|The Red Vale, eh? It's deadly out there. Be sure to try out new abilities in Gertrude's training arena before rushing off into danger."],
  'c2-ambush-intro': [
    'azrael|Wait...do you hear something?',
    'rooker|I sure hope not.',
    'lyra|The air here is...profane. Something is wrong.',
    'thump|Yes. The spirits are...absent.',
    'vicas|I got a bad feeling about this.',
    'sprigg|Alright heroes. Undead are strong, but slow. Avoid getting surrounded at all costs!',
    '|Roll for Initiative!',
  ],
  'c2-ambush-win': ['|As the final enemy falls, our heroes push on to their destination'],
  'c2-kareth-arrive': [
    'vicas|Is that...a man? Impaled on a pike 20 feet in the air?',
    "azrael|Why hasn't he decom...oh holy Gatekeeper; he's alive!",
    "lyra|Not exactly, I wouldn't go that far. I've never beheld such a tortured soul.",
    'thump|Honestly, he looks better than Rooker, all things considered.',
    'rooker|Aww come on! There are crows pecking at his entrails!',
    'sprigg|I think...I think we found the source of our undead.',
  ],
  'c2-kareth-talk': [
    "kareth|Stay back, devils! Don't think I won't still smite you after all this time!",
    "vicas|Easy, friend. We're not here to hurt you. Who are you?",
    "kareth|Oh. You're not devils. I am Kareth Varn, once the Vale's Oathwarden.",
    "lyra|You're a paladin. Who would do this to one of the faithful?",
    'kareth|The gods traded this Vale to the devils and ordered me to retreat. But I had sworn to defend its people until the end. So I stayed.',
    'azrael|Okay... but how are you not dead?',
    'kareth|My oath was until the end, and no steel or hellfire could bring it. So Zariel staked me here. Every dawn I mend, and every day the crows undo me.',
    "thump|The spirits here aren't absent after all. They're bound to something.",
    'kareth|To me. My soldiers swore the same oath, and they still guard the fields where we fell.',
    'sprigg|Your soldiers are the dead that haunt my people. How do we set them free?',
    'kareth|Make me whole. My plate lies in the Breached Hollow, my helm in the Helm-Faced Pool, and my spear at the Braided Spear.',
    'rooker|Fascinating. So the relics complete the oath, and the oath lets you go?',
    'kareth|Only then may I lay my oath down at last, and my soldiers with me. Go... before the dawn comes for me again.',
  ],
  'c2-kareth-relics': ['kareth|Make me whole. My plate lies in the Breached Hollow, my helm in the Helm-Faced Pool, and my spear at the Braided Spear.'],
};

describe('the lines are the log\'s, word for word', () => {
  for (const [id, lines] of Object.entries(SCENES))
    it(`${id}: ${lines.length} line(s), speakers and text exactly`, () => {
      expect(dlg(id)).toEqual(lines);
    });
  it.skipIf(!existsSync(SPEC))('every line also appears verbatim in the build spec\'s "From the log" text', () => {
    const spec = readFileSync(SPEC, 'utf8');
    for (const [id, lines] of Object.entries(SCENES)) for (const l of lines) expect(spec.includes(l.slice(l.indexOf('|') + 1)), `${id}: ${l}`).toBe(true);
  });
  it('Kareth is a named speaker', () => {
    expect(c.npcs.kareth.name).toBe('Kareth Varn');
  });
});

/** Chapter 3 gives every Chapter 1 and 2 line it replaces a `not chapterAtLeast 3` guard (the first matching event runs); strip it to compare what the line was. */
const withoutChapter3 = (w: unknown): unknown => {
  const g = JSON.stringify({ not: { chapterAtLeast: 3 } });
  const all = (w as { all?: unknown[] } | undefined)?.all;
  if (!all || JSON.stringify(all[all.length - 1]) !== g) return w;
  return all.length === 2 ? all[0] : { all: all.slice(0, -1) };
};

describe('scene 1: Ishetar\'s Chapter 2 opening', () => {
  const OPENING: [string, string][] = [['rowena-start', 'c2-ishetar-rowena'], ['guard-east', 'c2-ishetar-guard-east'], ['young-boy', 'c2-ishetar-boy'], ['baker', 'c2-ishetar-baker']];
  for (const [entity, d] of OPENING)
    it(`${entity} says the new line(s) in Chapter 2 and nothing else`, async () => {
      expect(await fire(town(entity))).toBe(true);
      expect(said).toEqual(shown(SCENES[d]));
    });
  it('Gertrude says her line, then offers the arena as before', async () => {
    answers = [1]; // No
    await fire(town('gertrude-start'));
    expect(said).toEqual(shown(SCENES['c2-ishetar-gertrude']));
    expect(asks).toEqual(['The tavern has a practice arena if you want to test your skills!']); // @town.gertrude.arena, as before
    expect(battles).toEqual([]);
    said.length = 0;
    answers = [0];
    await fire(town('gertrude-start'));
    expect(battles).toEqual(['training-arena']);
  });
  it('Hrothgar says his line, then his menu follows as before', async () => {
    answers = [4]; // Close
    await fire(town('hrothgar'));
    expect(said[0]).toBe(shown(SCENES['c2-ishetar-hrothgar'])[0]);
    expect(asks).toEqual(['And be sure to bring me any equipment you find. I can help you attune to it.']); // @town.hrothgar.2, as before
    expect(c.events.find((e) => e.id === 'c2-ishetar-hrothgar')!.actions[1]).toMatchObject({ do: 'ask', loop: true });
  });
  it('each is gated on Chapter 2: in a Chapter 1 session the old end-of-chapter lines are untouched', async () => {
    session.chapter = 1;
    await fire(town('rowena-start'));
    expect(said).toEqual(shown(["rowena|You've done it. Quetzi is safe, the beasts are slain, and Ishetar breathes easier.", 'rowena|Meris and her family are recovering well. They speak highly of you.', "rowena|Rest now, heroes. You've earned it. But I sense this is only the beginning..."]));
    for (const id of ['c2-ishetar-rowena', 'c2-ishetar-guard-east', 'c2-ishetar-boy', 'c2-ishetar-baker', 'c2-ishetar-gertrude', 'c2-ishetar-hrothgar'])
      expect(withoutChapter3(c.events.find((e) => e.id === id)!.when)).toEqual({ chapterAtLeast: 2 });
  });
  it('everyone else is unchanged (D-311): the North guard, the Young Girl, Sombra, Vespa and the five heroes keep their end-of-Chapter-1 events', () => {
    for (const id of ['c1-end-talk-guard-north', 'c1-end-talk-girl', 'c1-end-sombra', 'c1-vespa-set-4', 'c1-end-talk-hero-vicas', 'c1-end-talk-hero-azrael', 'c1-end-talk-hero-lyra', 'c1-end-talk-hero-thump', 'c1-end-talk-hero-rooker'])
      expect(withoutChapter3(c.events.find((e) => e.id === id)!.when), id).toEqual({ flag: 'ch1_done' });
  });
  it('Pelor\'s shrine is the same in Chapter 2: the rest, the offering line, the save question, with no flame line (D-309)', async () => {
    session.party[0].hp = 1;
    answers = [0];
    await fire(town('shrine'));
    expect(said.join(' ')).not.toContain('The flame burns bright');
    expect(said.some((l) => l.includes('You burn your offering at the shrine'))).toBe(true);
    expect(session.party[0].hp).toBe(session.party[0].maxHp);
    expect(services).toEqual(['save']);
  });
});

describe('scene 5: fight 1', () => {
  it('before the battle on its own map: the six lines, then "Roll for Initiative!"', async () => {
    await fire({ on: 'battleStart', encounter: 'great-pike-ambush' });
    expect(said).toEqual(shown(SCENES['c2-ambush-intro']));
  });
  it('after the win: one narration line, not a line from each hero', async () => {
    await fire({ on: 'victoryScene', encounter: 'great-pike-ambush' });
    expect(said).toEqual(shown(SCENES['c2-ambush-win']));
  });
  it('then "ambush won" is set and the party is on Kareth\'s map at its bottom, where the arrival lines play', async () => {
    await fire({ on: 'victory', encounter: 'great-pike-ambush' });
    expect(session.flags.ambush_won).toBe(true);
    expect(warps).toEqual(['great-pike 7,18 up']);
    expect(said).toEqual(shown(SCENES['c2-kareth-arrive']));
  });
  it('Kareth\'s place leads straight to the map afterwards, with no arrival lines (the ambush happens once)', async () => {
    session.flags.guest_sprigg_joined = true;
    session.flags.ambush_won = true;
    await fire({ on: 'enter', map: 'red-vale', location: 'kareth' });
    expect(warps).toEqual(['great-pike 7,18 up']);
    expect(said).toEqual([]);
    expect(battles).toEqual([]);
  });
});

describe('scene 6: Kareth Varn\'s map', () => {
  const m = () => c.maps['great-pike'];
  it('is the Great Pike: the approved 20x20 map with the pike one square shorter, Kareth high on it at the far end', () => {
    expect(m().name).toBe('The Great Pike');
    expect(m().kind).toBe('hub');
    expect(m().tiles).toHaveLength(20);
    expect(m().tiles.every((r) => r.length === 20)).toBe(true);
    const k = m().entities.find((e) => e.id === 'kareth')!;
    expect(k).toMatchObject({ kind: 'object', art: 'kareth-varn-pike', at: { x: 10, y: 3 }, solid: true });
    expect(m().spots['from-vale']).toMatchObject({ x: 7, y: 18, facing: 'up' });
    expect(catalog.objects['kareth-varn-pike']).toEqual({ key: 'obj-kareth-varn-pike', width: 72, height: 72 });
    expect(KARETH_PIKE_FRAMES).toBe(3); // the crows flap and peck
  });
  it('the first talk plays the 13 lines and sets "Kareth met"', async () => {
    await fire(pike('kareth'));
    expect(said).toEqual(shown(SCENES['c2-kareth-talk']));
    expect(session.flags.kareth_met).toBe(true);
  });
  it('talking again before all three relics are back repeats his line 10 only', async () => {
    session.flags.kareth_met = true;
    session.flags.shroud_recovered = true;
    await fire(pike('kareth'));
    expect(said).toEqual(shown(SCENES['c2-kareth-relics']));
    said.length = 0;
    session.flags.edge_recovered = true;
    await fire(pike('kareth'));
    expect(said).toEqual(shown(SCENES['c2-kareth-relics']));
  });
  it('with all three recovered the talk is the release (piece 11b), not a talk line', async () => {
    Object.assign(session.flags, { kareth_met: true, shroud_recovered: true, edge_recovered: true, dawncatcher_recovered: true });
    expect(await fire(pike('kareth'))).toBe(true);
    expect(said[0]).toBe('Rooker|Plate, helm and spear, Oathwarden. Every piece accounted for.');
  });
  it('leaving the way it came: the exit goes back to the Red Vale in front of Kareth\'s place', async () => {
    await fire({ on: 'enter', map: 'great-pike', location: 'exit' });
    const spot = c.maps['red-vale'].spots['kareth-front'];
    expect(warps).toEqual([`red-vale ${spot.x},${spot.y} down`]);
    expect(m().locations.find((l) => l.id === 'exit')).toMatchObject({ at: { x: 6, y: 19 }, w: 3, h: 1 });
  });
  it('the sites open their fights once Kareth is met (piece 10 wired it, and the talk now sets it)', async () => {
    await fire(pike('kareth'));
    session.flags.guest_sprigg_joined = true;
    await fire({ on: 'enter', map: 'red-vale', location: 'pool' });
    expect(battles).toEqual(['helm-faced-pool']);
  });
});

describe('the dev checkpoints', () => {
  const cp = (id: string) => c.devCheckpoints!.find((d) => d.id === id)!;
  it('Kareth\'s map before and after the talk, with Sprigg and the ambush won', () => {
    const before = checkpointSession(c, cp('c2-kareth-arrive'));
    const after = checkpointSession(c, cp('c2-kareth-met'));
    for (const s of [before, after]) {
      expect(s.position).toMatchObject({ map: 'great-pike', x: 7, y: 18 });
      expect(s.guest?.id).toBe('sprigg');
      expect(s.flags.ambush_won).toBe(true);
    }
    expect(before.flags.kareth_met).toBeFalsy();
    expect(after.flags.kareth_met).toBe(true);
  });
  it('the site fights and fight 5 set "Kareth met"; fight 1 does not', () => {
    expect(cp('c2-fight-1').flags).not.toContain('kareth_met');
    for (const id of ['c2-fight-2', 'c2-fight-3', 'c2-fight-4', 'c2-fight-5']) expect(cp(id).flags, id).toContain('kareth_met');
    expect(partyMembers().length).toBeGreaterThan(0);
  });
});
