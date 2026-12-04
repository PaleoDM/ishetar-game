/**
 * CHAPTER 2, PIECE 9 (D-315 to D-318, D-333, D-346, D-347, D-352, D-357): Vegepygmy Village, the first visit. The approved 28x22 map, the way in
 * and out, Truffle's and Toad's menus, the villagers, Pinto, Melora's shrine and Sprigg's Yes / No. Content driven through the real runner, no Phaser.
 */
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { checkHidesHero } from '../campaign/checks';
import { ArtCatalogSchema, type ArtCatalog } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { setArtCatalog } from './art';
import { SAVE_SLOTS, loadSave, writeSave, type SaveStorage } from './save';
import { newGameSession, partyMembers, replaceSession, session } from './session';
import { evalCondition } from './story/conditions';
import { StoryRunner, type StoryHost } from './story/runner';

let c: Campaign;
let catalog: ArtCatalog;
const said: string[] = [];
const warps: string[] = [];
const services: string[] = [];
let answers: number[] = [];

const host = (): StoryHost => ({
  say: async (lines) => void said.push(...lines.map((l) => l.text)),
  ask: async (line, choices) => {
    said.push(`ask ${line.text} [${choices.join('/')}]`);
    // a loop menu would never end on its own: the test picks from the list, and the last answer is always Close
    return answers.shift() ?? choices.length - 1;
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
    startBattle: () => undefined,
    save: async () => undefined,
    openService: async (s) => void services.push(s),
  },
});
const fire = (t: Parameters<StoryRunner['fire']>[0]) => new StoryRunner(host()).fire(t);
const talk = (entity: string) => fire({ on: 'interact', map: 'vegepygmy-village', entity });
const map = () => c.maps['vegepygmy-village'];
const memory = (): SaveStorage & { map: Map<string, string> } => {
  const m = new Map<string, string>();
  return { map: m, getItem: (k) => m.get(k) ?? null, setItem: (k, v) => void m.set(k, v), removeItem: (k) => void m.delete(k) };
};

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
  session.flags.escorting_pinto = true;
  said.length = 0;
  warps.length = 0;
  services.length = 0;
  answers = [];
});

describe('the map (D-347, D-357)', () => {
  it('is the approved 28x22 mock, named Vegepygmy Village, with the spots the plan names', () => {
    expect(map().name).toBe('Vegepygmy Village');
    expect(map().tiles).toHaveLength(22);
    expect(map().tiles.every((r) => r.length === 28)).toBe(true);
    expect(map().spots['from-vale']).toMatchObject({ x: 13, y: 20 });
    expect(map().spots['shrine-front']).toMatchObject({ x: 4, y: 11 });
  });

  it("puts everyone at D-357's squares", () => {
    const at = (id: string) => map().entities.find((e) => e.id === id)!.at;
    expect(at('toad')).toEqual({ x: 6, y: 5 });
    expect(at('sprigg')).toEqual({ x: 13, y: 6 });
    expect(at('truffle')).toEqual({ x: 20, y: 5 });
    expect(at('shrine')).toEqual({ x: 4, y: 10 });
    expect(at('pinto')).toEqual({ x: 23, y: 14 });
    expect(at('pinto-wagon')).toEqual({ x: 24, y: 14 });
    expect(map().entities.find((e) => e.id === 'shrine')!.art).toBe('melora-shrine-cradle');
    expect(map().entities.find((e) => e.id === 'fungal-horn')).toBeDefined();
    expect(map().entities.filter((e) => e.id.startsWith('stall-'))).toHaveLength(2);
  });

  it('has Truffle in the man sprite and Toad in the woman sprite, and the villagers and thornys the log asks for', () => {
    const art = (id: string) => c.npcs[map().entities.find((e) => e.id === id)!.npc!].art;
    expect(art('truffle')).toBe('vegepygmy-man');
    expect(art('toad')).toBe('vegepygmy-woman');
    const npcs = map().entities.filter((e) => e.kind === 'npc').map((e) => c.npcs[e.npc!].art);
    expect(npcs.filter((a) => a === 'vegepygmy-man' || a === 'vegepygmy-woman').length - 2).toBeGreaterThanOrEqual(2); // two adults besides Truffle and Toad
    expect(npcs.filter((a) => a === 'vegepygmy-boy' || a === 'vegepygmy-girl').length).toBeGreaterThanOrEqual(2);
    expect(npcs.filter((a) => a === 'thorny').length).toBeGreaterThanOrEqual(2);
  });

  it('every spot and every person can be reached from the arrival spot', () => {
    const m = map();
    const solid = new Set(m.entities.filter((e) => e.solid && e.kind !== 'npc').map((e) => `${e.at.x},${e.at.y}`));
    const open = (x: number, y: number) => {
      const kind = c.terrain[m.tiles[y]?.[x]]?.kind;
      return kind !== undefined && Number.isFinite(c.movement.cost[c.movement.fieldMoveType]?.[kind] ?? Infinity) && !solid.has(`${x},${y}`);
    };
    const s = m.spots['from-vale'];
    const seen = new Set([`${s.x},${s.y}`]);
    const q = [{ x: s.x, y: s.y }];
    while (q.length) {
      const p = q.shift()!;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const n = { x: p.x + dx, y: p.y + dy };
        if (n.x < 0 || n.y < 0 || n.x >= 28 || n.y >= 22 || seen.has(`${n.x},${n.y}`) || !open(n.x, n.y)) continue;
        seen.add(`${n.x},${n.y}`);
        q.push(n);
      }
    }
    for (const [id, p] of Object.entries(m.spots)) expect(seen.has(`${p.x},${p.y}`), id).toBe(true);
    for (const e of m.entities.filter((x) => x.kind === 'npc' || x.id === 'shrine' || x.id === 'pinto-wagon')) {
      const near = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => seen.has(`${e.at.x + dx},${e.at.y + dy}`));
      expect(near, `${e.id} can be talked to`).toBe(true);
    }
  });

  it('hides no hero: the huts, caps, stalls, horn and the wagon are over blocked squares (the check covers this map)', () => {
    expect(checkHidesHero(c, catalog).problems).toEqual([]);
    expect(checkHidesHero(c, catalog, { maps: ['vegepygmy-village'] }).problems).toEqual([]);
  });

  it("the wagon is solid, and Pinto stands beside it", () => {
    const w = map().entities.find((e) => e.id === 'pinto-wagon')!;
    expect(w.solid).toBe(true);
    expect(map().entities.find((e) => e.id === 'pinto')!.at).toEqual({ x: w.at.x - 1, y: w.at.y });
  });
});

describe('getting in and out', () => {
  it('the Red Vale\'s village place sets "village visited" and warps to the arrival spot, facing up', async () => {
    expect(session.flags.village_visited).toBeFalsy();
    await fire({ on: 'enter', map: 'red-vale', location: 'village' });
    expect(session.flags.village_visited).toBe(true);
    expect(warps).toEqual(['vegepygmy-village 13,20 up']);
  });

  it('the south entrance returns the party to the Red Vale beside the village', async () => {
    const g = map().locations.find((l) => l.id === 'south-gate')!;
    expect(g.at.y).toBe(21);
    await fire({ on: 'enter', map: 'vegepygmy-village', location: 'south-gate' });
    const spot = c.maps['red-vale'].spots['village-gate'];
    expect(warps).toEqual([`red-vale ${spot.x},${spot.y} right`]);
    const v = c.maps['red-vale'].locations.find((l) => l.id === 'village')!;
    expect(spot.x).toBe(v.at.x + v.w); // just east of the village
  });

  it('leaving before Sprigg has joined still gets Pinto\'s line on the Vale (piece 8)', async () => {
    await fire({ on: 'enter', map: 'red-vale', location: 'turnback' });
    expect(said).toEqual(['You gotta death wish or something? The village is right here; no need to push our luck.']);
  });
});

describe('Truffle (D-317): Hrothgar\'s menu', () => {
  it('greets, opens the menu with his line, offers Party, Inventory, Guide, Manage Equipment and Close, and says his closing line', async () => {
    answers = [3, 4];
    expect(await talk('truffle')).toBe(true);
    expect(said).toEqual([
      "Heroes, in our village? Bring me your gear. Not much iron out here that isn't rust, but I make do.",
      'ask Find anything out there still worth wearing? I can fit it to you. [Party/Inventory/Guide/Manage Equipment/Close]',
      'ask Find anything out there still worth wearing? I can fit it to you. [Party/Inventory/Guide/Manage Equipment/Close]',
      "Mind the bog. It eats iron, and it isn't picky.",
    ]);
    expect(services).toEqual(['blacksmith']);
  });
  it('Party, Inventory and Guide open their services', async () => {
    answers = [0, 1, 2, 4];
    await talk('truffle');
    expect(services).toEqual(['party', 'inventory', 'guide-general']);
  });
  it('is the blacksmith (npcs.json)', () => expect(c.npcs.truffle.services).toEqual(['blacksmith']));
});

describe('Toad (D-317): Sombra\'s menu', () => {
  it('greets, opens the menu with her line, offers Party, Inventory, Guide, Relearn and Close, and has no line on Close', async () => {
    answers = [3, 4];
    expect(await talk('toad')).toBe(true);
    expect(said).toEqual([
      'Strangers who fight with spells? Sit, sit. Old Toad remembers more than most.',
      'ask Forgotten a trick or two on the road? Old Toad can help you dig it back up. [Party/Inventory/Guide/Relearn/Close]',
      'ask Forgotten a trick or two on the road? Old Toad can help you dig it back up. [Party/Inventory/Guide/Relearn/Close]',
    ]);
    expect(services).toEqual(['relearner']);
  });
  it('Guide is the heroes guide, as Sombra\'s', async () => {
    answers = [2, 4];
    await talk('toad');
    expect(services).toEqual(['guide-heroes']);
  });
  it('is the relearner (npcs.json)', () => expect(c.npcs.toad.services).toEqual(['relearner']));
});

describe('the villagers and Pinto (D-316, D-352)', () => {
  const lines: [string, string][] = [
    ['villager-boy', 'Pinto brought fresh meat and salt! I LOVE bacon!'],
    ['villager-girl', "Don't mind the grown-ups, they only whistle. Us kids learned Common from Pinto!"],
    ['villager-man', 'Fweet-fweet! Tk-tk-tk... SHREEEE!'],
    ['villager-woman', 'Tk... tk... fwee-oo?'],
    ['thorny-1', '*The thorny rattles its thorns and sniffs at your boots.*'],
    ['thorny-2', '*The thorny curls up in the sun, thorns bristling.*'],
    ['pinto', 'Made it, and not a single skeleton! Told you there was no need to push our luck.'],
  ];
  for (const [ent, text] of lines)
    it(`${ent}: ${text.slice(0, 30)}`, async () => {
      expect(await talk(ent)).toBe(true);
      expect(said).toEqual([text]);
    });

  it('the thornys are narration, with no speaker, and the rest speak under their own names', () => {
    const d = c.dialogue;
    expect(d['c2-village-thorny-1'].lines[0].speaker).toBeUndefined();
    expect(d['c2-village-thorny-2'].lines[0].speaker).toBeUndefined();
    expect(d['c2-village-pinto'].lines[0].speaker).toBe('pinto');
  });

  it('every line is switchable by "released": after it, the first-visit lines are gone and piece 11 adds the new ones', async () => {
    session.flags.released = true;
    for (const [ent] of lines) expect(await talk(ent)).toBe(false);
    expect(await talk('truffle')).toBe(false);
    expect(await talk('toad')).toBe(false);
    expect(said).toEqual([]);
  });
});

describe('Melora\'s shrine (D-309, D-316, D-333): exactly like Pelor\'s', () => {
  it('rests the party, says the rest line, asks to save, and Yes opens the save', async () => {
    const h = partyMembers()[0];
    h.hp = 1;
    h.knockedOut = true;
    answers = [0];
    expect(await talk('shrine')).toBe(true);
    expect(said).toEqual([
      '*You burn your offering at the shrine. You find yourself fully rested.*',
      'ask Would you like to record your progress for the bards? [Yes/No]',
    ]);
    expect(h.hp).toBe(h.maxHp);
    expect(h.knockedOut).toBe(false);
    expect(services).toEqual(['save']);
  });
  it('No saves nothing', async () => {
    answers = [1];
    await talk('shrine');
    expect(services).toEqual([]);
  });
  it('works the same as Pelor\'s: same lines, same choices, same actions', () => {
    const pelor = c.events.find((e) => e.id === 'c1-shrine-pelor')!;
    const melora = c.events.find((e) => e.id === 'c2-village-shrine')!;
    expect(melora.actions).toEqual(pelor.actions);
  });
  it('a save made at the shrine loads back into the village, at the shrine, with its flags and the party rested', () => {
    const st = memory();
    session.flags.village_visited = true;
    session.position = { map: 'vegepygmy-village', x: 4, y: 11, facing: 'up' };
    writeSave(st, session, c, 1);
    const r = loadSave(st, c, 1);
    expect(r.ok).toBe(true);
    if (r.ok !== true) return;
    expect(r.repairs).toEqual([]);
    expect(r.session.position).toMatchObject({ map: 'vegepygmy-village', x: 4, y: 11 });
    expect(r.session.chapter).toBe(2);
    expect(r.session.flags.village_visited).toBe(true);
    expect(SAVE_SLOTS).toBeGreaterThan(0);
  });
});

describe('Sprigg (D-318)', () => {
  const sprigg = () => map().entities.find((e) => e.id === 'sprigg')!;
  const shown = (flags: Record<string, boolean>) => evalCondition(sprigg().when!, { ...session, flags });

  const QUESTION = 'ask Will you travel with me into the Vale and investigate the source of the undead? [Yes/No]';
  const FIRST = [
    'Thank you so much for shepherding Pinto to us safely.',
    'The undead in the Vale have become restless, and my people are in great danger.',
    "We're Ishetar's oldest, and only, ally. I'm afraid I must ask for help.",
    QUESTION,
  ];

  it('the first talk is his three lines, then the question, then Yes / No', async () => {
    answers = [1];
    expect(await talk('sprigg')).toBe(true);
    expect(said.slice(0, 4)).toEqual(FIRST);
  });

  it('No gives his line, the story does not go on, and talking again goes straight to the question', async () => {
    answers = [1];
    await talk('sprigg');
    expect(said.at(-1)).toBe('Let me know if you change your mind.');
    expect(session.flags.guest_sprigg_joined).toBeFalsy();
    expect(session.guest).toBeFalsy();
    said.length = 0;
    answers = [1];
    await talk('sprigg');
    expect(said).toEqual([QUESTION, 'Let me know if you change your mind.']);
    expect(session.flags.guest_sprigg_joined).toBeFalsy();
  });

  it('Yes: his line, the join line, Sprigg takes the guest seat and "Sprigg joined" is set', async () => {
    answers = [0];
    await talk('sprigg');
    expect(said.slice(4)).toEqual(["I knew I could count on you. You won't be without help!", '*Sprigg the Vegepygmy joins the Party*']);
    expect(session.guest?.id).toBe('sprigg');
    expect(session.flags.guest_sprigg_joined).toBe(true);
    expect(partyMembers().map((h) => h.id).at(-1)).toBe('sprigg');
  });

  it('after the Yes he leaves his spot, and the Vale opens (Pinto\'s turn-back is inert)', async () => {
    expect(shown({})).toBe(true);
    expect(shown({ sprigg_asked: true })).toBe(true);
    answers = [0];
    await talk('sprigg');
    expect(shown(session.flags)).toBe(false);
    said.length = 0;
    expect(await fire({ on: 'enter', map: 'red-vale', location: 'turnback' })).toBe(false);
    expect(said).toEqual([]);
  });

  it('he returns to his hut once he has left the party (piece 11 gives him his lines)', () => {
    expect(shown({ guest_sprigg_joined: true })).toBe(false);
    expect(shown({ guest_sprigg_joined: true, guest_sprigg_left: true })).toBe(true);
  });

  it('talking to him once joined does nothing here (the entity is gone), and a second Yes cannot happen', async () => {
    session.flags.guest_sprigg_joined = true;
    expect(await talk('sprigg')).toBe(false);
  });
});

describe('Pinto in the village and in Ishetar, with the solid wagon', () => {
  it('in Ishetar the wagon is solid with a footprint that blocks the row its bonnet reaches over; Pinto stays reachable and no spot is cut off', () => {
    const t = c.maps['ishetar-town'];
    const w = t.entities.find((e) => e.id === 'pinto-wagon')!;
    const p = t.entities.find((e) => e.id === 'pinto')!;
    expect(w.solid).toBe(true);
    const cells = [{ x: w.at.x, y: w.at.y }, ...(w.footprint ?? []).map((f) => ({ x: w.at.x + f.dx, y: w.at.y + f.dy }))];
    // the bonnet's row, across the sheet's three cells (checks.ts: 72 px wide, anchored bottom-centre)
    for (const dx of [-1, 0, 1]) expect(cells.some((q) => q.x === w.at.x + dx && q.y === w.at.y - 1), `row above, dx ${dx}`).toBe(true);
    expect(cells.some((q) => q.x === p.at.x && q.y === p.at.y)).toBe(false); // the wagon does not stand on Pinto
    const blocked = new Set(cells.map((q) => `${q.x},${q.y}`));
    blocked.add(`${p.at.x},${p.at.y}`);
    for (const e of t.entities.filter((x) => x.solid && !x.when)) blocked.add(`${e.at.x},${e.at.y}`);
    const open = (x: number, y: number) => {
      const kind = c.terrain[t.tiles[y]?.[x]]?.kind;
      return kind !== undefined && Number.isFinite(c.movement.cost[c.movement.fieldMoveType]?.[kind] ?? Infinity) && !blocked.has(`${x},${y}`);
    };
    const run = (blockedSet: Set<string>) => {
      const s = t.spots.start;
      const seen = new Set([`${s.x},${s.y}`]);
      const q = [{ x: s.x, y: s.y }];
      while (q.length) {
        const a = q.shift()!;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
          const n = { x: a.x + dx, y: a.y + dy };
          if (n.x < 0 || n.y < 0 || n.y >= t.tiles.length || n.x >= t.tiles[0].length || seen.has(`${n.x},${n.y}`) || !open(n.x, n.y) || blockedSet.has(`${n.x},${n.y}`)) continue;
          seen.add(`${n.x},${n.y}`);
          q.push(n);
        }
      }
      return seen;
    };
    const seen = run(new Set());
    for (const [id, sp] of Object.entries(t.spots)) if (open(sp.x, sp.y)) expect(seen.has(`${sp.x},${sp.y}`), `spot ${id}`).toBe(true);
    const adj = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => seen.has(`${p.at.x + dx},${p.at.y + dy}`));
    expect(adj.length, 'squares the party can talk to Pinto from').toBeGreaterThan(0);
    // no walkable square that was reachable without the wagon is cut off by it
    const without = new Set(blocked);
    for (const q of cells) without.delete(`${q.x},${q.y}`);
    const reachableWithout = (() => {
      const saved = new Set(blocked);
      blocked.clear();
      for (const b of without) blocked.add(b);
      const r = run(new Set());
      blocked.clear();
      for (const b of saved) blocked.add(b);
      return r;
    })();
    const cut = [...reachableWithout].filter((k) => !seen.has(k) && !blocked.has(k));
    expect(cut).toEqual([]);
  });

  it('both Pinto and the wagon wear their approved map sprites (D-245), only the portrait is a stand-in', () => {
    expect(catalog.characters.pinto.map).toBe('map-pinto');
    expect(catalog.characters.pinto.placeholder).toEqual(['portrait']);
    expect(catalog.characters.kareth.placeholder).toEqual(['portrait']);
    for (const id of ['vegepygmy-man', 'vegepygmy-woman', 'vegepygmy-boy', 'vegepygmy-girl', 'thorny']) expect(catalog.characters[id].placeholder, id).toBeUndefined();
  });
});

describe('the dev checkpoint', () => {
  it('"Vegepygmy Village, first visit" puts the party at the arrival spot, in Chapter 2, with the village visited and Sprigg not yet joined', () => {
    const cp = c.devCheckpoints!.find((x) => x.id === 'c2-village')!;
    expect(cp.name).toBe('Vegepygmy Village, first visit');
    expect(cp).toMatchObject({ map: 'vegepygmy-village', spot: 'from-vale', chapter: 2 });
    expect(cp.flags).toContain('village_visited');
    expect(cp.flags).not.toContain('guest_sprigg_joined');
  });
});
