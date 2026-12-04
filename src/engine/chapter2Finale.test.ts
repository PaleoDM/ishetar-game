// @ts-nocheck -- a Node-only test (it reads the spec file); the project has no @types/node
/**
 * CHAPTER 2, PIECE 11b (D-330 to D-353): the three sites, the release, fight 5 and after, the village after the release and Sprigg's farewell.
 * Every line is checked against the build spec's own text when the spec is on disk, and against the flags and gating either way.
 */
import { existsSync, readFileSync } from 'node:fs';
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { setArtCatalog } from './art';
import { checkpointSession } from './devCheckpoints';
import { equippedAbilities, newHeroProgress } from '../rules/units';
import { newGameSession, replaceSession, session } from './session';
import { evalCondition } from './story/conditions';
import { StoryRunner, type StoryHost } from './story/runner';

const SPEC = `${process.env.HOME}/Dropbox/TTRPGs/Old School Web Games/planning/story/chapter-2-build-spec.md`;
let c: Campaign;
const said: string[] = [];
const warps: string[] = [];
const battles: string[] = [];
const anims: string[] = [];
const appears: string[] = [];
const order: string[] = [];
let answers: number[] = [];

const host = (): StoryHost => ({
  say: async (lines) => {
    for (const l of lines) {
      said.push(`${l.speaker ?? ''}|${l.text}`);
      order.push('say');
    }
  },
  ask: async (line, choices) => {
    said.push(`ask ${line.text}`);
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
    startBattle: (id) => void battles.push(id),
    save: async () => undefined,
    openService: async () => undefined,
    playObjectAnim: async (e, strips) => {
      anims.push(`${e}:${strips.join('+')}`);
      order.push('anim');
    },
  },
  battle: {
    spawnWave: async () => undefined,
    defeatTag: async () => undefined,
    appear: async (tag) => {
      appears.push(tag);
      order.push('appear');
    },
  },
});
const fire = (t: Parameters<StoryRunner['fire']>[0]) => new StoryRunner(host()).fire(t);
/** The lines as the box shows them: a speaker id becomes the hero's or NPC's display name. */
const shown = (lines: string[]) =>
  lines.map((l) => {
    const [sp, ...t] = l.split('|');
    return `${sp ? (c.heroes[sp]?.name ?? c.npcs[sp]?.name ?? sp) : ''}|${t.join('|')}`;
  });
const SAID = (id: string) => shown(SCENES[id]);
const vale = (location: string) => ({ on: 'enter', map: 'red-vale', location }) as const;
const pike = (entity: string) => ({ on: 'interact', map: 'great-pike', entity }) as const;
const vill = (entity: string) => ({ on: 'interact', map: 'vegepygmy-village', entity }) as const;
const sprigg = () => {
  session.guest = newHeroProgress('sprigg', 4);
  session.flags.guest_sprigg_joined = true;
};
const base = ['alarm_sounded', 'gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open', 'den_cleared', 'ch1_done', 'ambush_won'];
const RELICS = { shroud_recovered: true, edge_recovered: true, dawncatcher_recovered: true };

const SCENES: Record<string, string[]> = {
  "c2-pool-warning": ["|The pools lie still. Too still. Something beneath the surface seems to be watching."],
  "c2-pool-pre": ["azrael|Is it just me, or did my reflection just smirk at me?", "rooker|Mine's telling me to turn back. Honestly, it makes a good point.", "thump|That's just the normal reaction to seeing your face, Rooker.", "lyra|Kareth said his helm lies in these pools. Whatever guards it doesn't want it found.", "vicas|Too bad. He's waited long enough for it.", "sprigg|The water's stirring! Keep your backs to each other, heroes!", "|Roll for Initiative!"],
  "c2-pool-post": ["vicas|Got it. Not a scratch on it, after all these years under the water.", "lyra|There's a name etched inside the brow: Arbiter's Shroud.", "thump|The laughter has stopped. The spirits have let the helm go.", "rooker|Shame. My reflection was the only one who laughed at my jokes.", "azrael|Every piece we bring back is a step closer to his rest.", "sprigg|I'm impressed heroes. You lot remind me of heroes I knew in my youth...", "|*The party recovers Arbiter's Shroud!*"],
  "c2-pool-closing": ["|The pools lie still now that the Shroud has been recovered."],
  "c2-spear-warning": ["|Rusted shields litter the field. The wind tugs at a tattered banner, and for a moment you hear marching."],
  "c2-spear-pre": ["vicas|Look, in the middle of the field. Someone's still standing.", "rooker|In that uniform? He's been standing there a long, long time.", "lyra|He's holding a spear. That must be Kareth's.", "azrael|I'll slip in and grab it. Quick and quiet.", "thump|Azrael, wait! The spirits here think the battle never ended!", "sprigg|Too late, they're rising! Hold the line, heroes!", "|Roll for Initiative!"],
  "c2-spear-post": ["azrael|His body fell, but his spirit still won't let go of the spear.", "lyra|That's because the spirit hasn't relinquished its oath.", "thump|The spirit is wrought with guilt over what it became.", "rooker|Magic can be altered by perception though...", "vicas|Then let's not dwell on how he died. He was a soldier in life. Noble, and Just. Let him go back to it.", "sprigg|The fields are quiet. I haven't heard them this quiet in years.", "|*The party recovers Verity's Edge!*"],
  "c2-spear-closing": ["|The fields lie quiet now that Verity's Edge has been recovered."],
  "c2-hollow-warning": ["|Torchlight flickers in the hollow, though no one is there to tend the flames."],
  "c2-hollow-pre": ["vicas|These were farmhouses. People lived here.", "lyra|Kareth said his plate lies here. He must have made his stand for these families.", "rooker|Then who's been lighting the torches? Please say the farmers.", "thump|Not the farmers. His soldiers. They still guard these homes.", "azrael|Then let's take the plate and let them rest.", "sprigg|Here they come! Don't let them pin you against the walls, heroes!", "|Roll for Initiative!"],
  "c2-hollow-post": ["azrael|There, under the rubble. His plate.", "lyra|It's warm to the touch, like morning light.", "rooker|'Dawncatcher,' it says. Bit of a grand name for a breastplate.", "thump|Look. The torches are going out, one by one.", "vicas|They kept these homes safe long after the families left. They've earned their rest.", "sprigg|Kareth stood for strangers he'd never met. So did you, for my people.", "|*The party recovers Dawncatcher!*"],
  "c2-hollow-closing": ["|The hollow lies dark now that Dawncatcher has been recovered."],
  "c2-release-talk": ["rooker|Plate, helm and spear, Oathwarden. Every piece accounted for.", "kareth|Dawncatcher. Arbiter's Shroud. Verity's Edge. I never thought I'd see them whole again.", "lyra|Then let us finish this properly. Speak your oath one last time.", "kareth|I swore to defend the people of this Vale until the end. My vows are unbroken.", "azrael|By the Gatekeeper, I name this your end. Your watch is over.", "kareth|But who will guard them, when I lay it down?", "vicas|We will. I swear it: we'll protect this Vale and its people in your stead.", "kareth|Then I give my oath into your keeping. Carry it well.", "thump|The spirits are gathering. His soldiers have come to see him off.", "kareth|Stand down, my friends. Our watch is ended. We can go home.", "sprigg|Rest now, Oathwarden. My people will remember your name.", "kareth|At last... the dawn comes, and I do not have to mend."],
  "c2-release-erinyes": ["Erinyes|You don't think we'd let him go easily, did you!"],
  "c2-after-fight-5": ["azrael|That's the last of them. Kareth's free.", "lyra|And his soldiers with him. Dawnfather, guide them home.", "thump|The spirits are gone. Not absent this time... at peace.", "rooker|So we're the Vale's protectors now. I don't remember reading the fine print.", "vicas|We gave him our word. We'll keep it.", "sprigg|Come, heroes. My people need to hear that the dead are at rest. Let's go back to the village."],
  "c2-after-pinto": ["pinto|Quiet nights in the Vale, finally! Think I'll stick around. Somebody's gotta keep teaching these kids Common."],
  "c2-after-truffle": ["truffle|The Vale's protectors, back in one piece. Your gear took a beating for us. Let me make it right."],
  "c2-after-toad": ["toad|Old Toad has outlived most of the elders, and never once heard the fields this quiet. Sit, sit."],
  "c2-after-boy": ["villager-boy|The grown-ups haven't stopped whistling since you got back! That means they're happy!"],
  "c2-after-girl": ["villager-girl|Elder Sprigg says you're heroes of the whole Vale now. I want to visit Ishetar someday!"],
  "c2-after-man": ["villager-man|Fweee-oo! Fweee-oo! Tk-tk... FWEEEE!"],
  "c2-after-woman": ["villager-woman|Fwee-oo... tk-tk... fwee-oo."],
  "c2-after-thorny-1": ["|*The thorny trots up and drops a bone at your feet.*"],
  "c2-after-thorny-2": ["|*The thorny sleeps in the sun, its thorns lying flat for once.*"],
  "c2-farewell": ["sprigg|You did it. The dead are at rest, and my people can finally sleep without fear.", "sprigg|When I asked Ishetar for help, I hoped for allies. I never expected friends."],
  "c2-farewell-yes": ["sprigg|Then go with my thanks, heroes. You'll always have a home here."],
  "c2-farewell-no": ["sprigg|Take your time. The village is yours as long as you like."],
  "c2-farewell-foot": ["sprigg|Safe roads, heroes. Come back and visit!"],
  "c2-farewell-leaves": ["|*Sprigg the Vegepygmy leaves the Party*"],
  "c2-farewell-gear": ["|*Sprigg's gear returns to your inventory.*"],
  "c2-sprigg-after": ["sprigg|The Vale is quiet, thanks to you. Come back anytime, heroes."],
};


beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign!;
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files['art/catalog.json']));
});
beforeEach(() => {
  replaceSession(newGameSession(c));
  session.chapter = 2;
  for (const f of base) session.flags[f] = true;
  for (const a of [said, warps, battles, anims, appears, order]) a.length = 0;
  answers = [];
});

describe("the lines are the spec's", () => {
  it.skipIf(!existsSync(SPEC))('every line appears verbatim in the build spec', () => {
    const norm = (s: string) => s.replace(/’/g, "'").replace(/\s+/g, ' ');
    const spec = norm(readFileSync(SPEC, 'utf8'));
    for (const [id, ls] of Object.entries(SCENES)) for (const l of ls) {
        // the spec's own note on one line: it prints "it's oath" and says the game has "its oath"
        const text = norm(l.split('|').slice(1).join('|')).replace('relinquished its oath', "relinquished it's oath");
        expect(spec, `${id}: ${l}`).toContain(text);
      }
  });
  it('every scene is in the dialogue files exactly as written here', () => {
    for (const id of Object.keys(SCENES)) expect(c.dialogue[id].lines.map((l) => `${l.speaker ?? l.label ?? ''}|${l.text}`), id).toEqual(SCENES[id]);
  });
  it('the narration lines have no speaker; the Erinyes is a label, not a hero or NPC', () => {
    for (const id of ['c2-farewell-leaves', 'c2-farewell-gear', 'c2-pool-warning', 'c2-pool-closing']) expect(c.dialogue[id].lines[0].speaker).toBeUndefined();
    expect(c.dialogue['c2-release-erinyes'].lines[0]).toMatchObject({ label: 'Erinyes' });
  });
  it('the recovery narrations keep their asterisks, last in the post-fight lines', () => {
    expect(SCENES['c2-pool-post'].at(-1)).toBe("|*The party recovers Arbiter's Shroud!*");
    expect(SCENES['c2-spear-post'].at(-1)).toBe("|*The party recovers Verity's Edge!*");
    expect(SCENES['c2-hollow-post'].at(-1)).toBe('|*The party recovers Dawncatcher!*');
  });
});

describe.each([
  ['pool', 'helm-faced-pool', 'shroud_recovered', 'pool-front'],
  ['spear', 'braided-spear', 'edge_recovered', 'spear-front'],
  ['hollow', 'breached-hollow', 'dawncatcher_recovered', 'hollow-front'],
])('scene 7: the %s', (k, enc, relic, front) => {
  beforeEach(() => sprigg());
  it('before Kareth met: the warning, and nothing starts', async () => {
    expect(await fire(vale(k))).toBe(true);
    expect(said).toEqual(SAID(`c2-${k}-warning`));
    expect(battles).toEqual([]);
  });
  it('with Kareth met: the warning, then the fight starts', async () => {
    session.flags.kareth_met = true;
    expect(await fire(vale(k))).toBe(true);
    expect(said).toEqual(SAID(`c2-${k}-warning`));
    expect(battles).toEqual([enc]);
  });
  it('the battle map opens with the six lines and "Roll for Initiative!"', async () => {
    expect(await fire({ on: 'battleStart', encounter: enc })).toBe(true);
    expect(said).toEqual(SAID(`c2-${k}-pre`));
    expect(said).toHaveLength(7);
    expect(said.at(-1)).toBe('|Roll for Initiative!');
  });
  it('a win: six lines and the recovery narration, then the flag, and the party is back at the site', async () => {
    session.flags.kareth_met = true;
    expect(await fire({ on: 'victoryScene', encounter: enc })).toBe(true);
    expect(said).toEqual(SAID(`c2-${k}-post`));
    expect(session.flags[relic]).toBeFalsy();
    await fire({ on: 'victory', encounter: enc });
    expect(session.flags[relic]).toBe(true);
    const s = c.maps['red-vale'].spots[front];
    expect(warps).toEqual([`red-vale ${s.x},${s.y} up`]);
  });
  it('afterward: only the closing line, and no new fight', async () => {
    Object.assign(session.flags, { kareth_met: true, [relic]: true });
    expect(await fire(vale(k))).toBe(true);
    expect(said).toEqual(SAID(`c2-${k}-closing`));
    expect(battles).toEqual([]);
  });
});

describe('scene 8: the release', () => {
  beforeEach(() => {
    sprigg();
    Object.assign(session.flags, { kareth_met: true, ...RELICS });
  });
  it('talking to Kareth with all three recovered: the 12 lines, he disappears, then the fight starts', async () => {
    expect(await fire(pike('kareth'))).toBe(true);
    expect(said).toEqual(SAID('c2-release-talk'));
    expect(said).toHaveLength(12);
    expect(anims).toEqual(['kareth:kareth-varn-pike-release+kareth-varn-crows-scatter']);
    expect(order.indexOf('anim')).toBe(12);
    expect(battles).toEqual(['great-pike-release']);
    expect(session.flags.kareth_gone).toBe(true);
  });
  it('the pike is gone from the map afterward', () => {
    const e = c.maps['great-pike'].entities.find((x) => x.id === 'kareth');
    expect(evalCondition(e.when, session)).toBe(true);
    session.flags.kareth_gone = true;
    expect(evalCondition(e.when, session)).toBe(false);
  });
  it('with only two relics Kareth gives his talk line, not the release', async () => {
    session.flags.edge_recovered = false;
    await fire(pike('kareth'));
    expect(said).not.toContain(SAID('c2-release-talk')[0]);
    expect(battles).toEqual([]);
    expect(anims).toEqual([]);
  });
  it('fight 5 opens with the devils appearing, then the Erinyes line, with no "Roll for Initiative!"', async () => {
    expect(await fire({ on: 'battleStart', encounter: 'great-pike-release' })).toBe(true);
    expect(appears).toEqual(['devils']);
    expect(order).toEqual(['appear', 'say']);
    expect(said).toEqual(SAID('c2-release-erinyes'));
    expect(said.join()).not.toContain('Initiative');
  });
  it("defeat wakes the party at Melora's shrine, and the fight stays retryable from Kareth's place", async () => {
    session.flags.kareth_gone = true;
    expect(await fire({ on: 'defeat', encounter: 'great-pike-release' })).toBe(true);
    const s = c.maps['vegepygmy-village'].spots['shrine-front'];
    expect(warps).toEqual([`vegepygmy-village ${s.x},${s.y} ${s.facing ?? 'down'}`]);
    expect(session.flags.released).toBeFalsy();
    expect(session.flags.kareth_gone).toBe(true);
    warps.length = 0;
    said.length = 0;
    expect(await fire(vale('kareth'))).toBe(true);
    expect(battles).toEqual(['great-pike-release']);
    expect(said).toEqual([]);
    expect(anims).toEqual([]);
  });
  it('a retry replays only the battleStart (devils and the Erinyes line), not the talk or the vanish', async () => {
    session.flags.kareth_gone = true;
    await fire(vale('kareth'));
    said.length = 0;
    await fire({ on: 'battleStart', encounter: 'great-pike-release' });
    expect(said).toEqual(SAID('c2-release-erinyes'));
    expect(anims).toEqual([]);
  });
});

describe('scene 9: after fight 5', () => {
  beforeEach(() => {
    sprigg();
    Object.assign(session.flags, { kareth_met: true, kareth_gone: true, ...RELICS });
  });
  it('the rune, then the six lines on the Great Pike map, then released, then free on the Red Vale', async () => {
    expect(await fire({ on: 'victory', encounter: 'great-pike-release' })).toBe(true);
    expect(session.runes).toEqual(['damage-rune']);
    expect(said[0]).toBe('|Found a +1 Damage Rune!');
    expect(said.slice(1)).toEqual(SAID('c2-after-fight-5'));
    expect(said.slice(1)).toHaveLength(6);
    const talk = c.maps['great-pike'].spots.talk;
    const front = c.maps['red-vale'].spots['kareth-front'];
    expect(warps).toEqual([`great-pike ${talk.x},${talk.y} up`, `red-vale ${front.x},${front.y} down`]);
    expect(session.flags.released).toBe(true);
  });
  it('the lines are said on the Great Pike field map, with Kareth and his pike gone (and before released is set)', async () => {
    let flagWhenSaid: boolean | undefined;
    const h = host();
    const say = h.say;
    h.say = async (l) => {
      if (l[0].text.startsWith('That')) flagWhenSaid = !!session.flags.released;
      await say(l);
    };
    await new StoryRunner(h).fire({ on: 'victory', encounter: 'great-pike-release' });
    expect(flagWhenSaid).toBe(false);
    expect(session.position.map).toBe('red-vale');
    const e = c.maps['great-pike'].entities.find((x) => x.id === 'kareth');
    expect(evalCondition(e.when, session)).toBe(false);
  });
  it('the Kareth-on-pike marker on the Red Vale is hidden once he is gone (D-345, D-348)', () => {
    const e = c.maps['red-vale'].entities.find((x) => x.id === 'kareth-pike')!;
    delete session.flags.kareth_gone;
    expect(evalCondition(e.when, session)).toBe(true);
    session.flags.kareth_gone = true;
    expect(evalCondition(e.when, session)).toBe(false);
  });
  it('afterward Kareth\'s place on the Red Vale does nothing', async () => {
    session.flags.released = true;
    expect(await fire(vale('kareth'))).toBe(false);
    expect(battles).toEqual([]);
    expect(warps).toEqual([]);
  });
});

describe('scene 10: the village after the release', () => {
  beforeEach(() => {
    sprigg();
    Object.assign(session.flags, { kareth_met: true, kareth_gone: true, released: true, ...RELICS });
  });
  for (const [ent, id] of [
    ['pinto', 'c2-after-pinto'],
    ['villager-boy', 'c2-after-boy'],
    ['villager-girl', 'c2-after-girl'],
    ['villager-man', 'c2-after-man'],
    ['villager-woman', 'c2-after-woman'],
    ['thorny-1', 'c2-after-thorny-1'],
    ['thorny-2', 'c2-after-thorny-2'],
  ])
    it(`${ent} switches to its after line`, async () => {
      expect(await fire(vill(ent))).toBe(true);
      expect(said).toEqual(SAID(id));
    });
  it('Truffle: the after line, then the same menu', async () => {
    expect(await fire(vill('truffle'))).toBe(true);
    expect(said.slice(0, 1)).toEqual(SAID('c2-after-truffle'));
    expect(said[1]).toMatch(/^ask Find anything out there still worth wearing/);
  });
  it('Toad: the after line, then the same menu', async () => {
    expect(await fire(vill('toad'))).toBe(true);
    expect(said.slice(0, 1)).toEqual(SAID('c2-after-toad'));
    expect(said[1]).toMatch(/^ask Forgotten a trick or two/);
  });
  it('Melora\'s shrine is unchanged by the release', () => {
    const ev = c.events.filter((e) => e.triggers.some((t) => t.entity === 'shrine' && t.map === 'vegepygmy-village'));
    expect(ev.length).toBeGreaterThan(0);
    for (const e of ev) expect(JSON.stringify(e.when ?? null)).not.toContain('released');
  });
  it('Sprigg stands at his hut after the release while in the party, and not before the release when he is', () => {
    const e = c.maps['vegepygmy-village'].entities.find((x) => x.id === 'sprigg');
    expect(evalCondition(e.when, session)).toBe(true);
    delete session.flags.released;
    expect(evalCondition(e.when, session)).toBe(false);
  });

  describe('Sprigg\'s farewell', () => {
    it('first time: lines 1 and 2, then line 3 as a Yes / No question', async () => {
      answers = [1];
      expect(await fire(vill('sprigg'))).toBe(true);
      const l = SAID('c2-farewell');
      expect(said.slice(0, 2)).toEqual(l);
      expect(said[2]).toBe('ask Are you ready to go home to Ishetar? I know the quickest way.');
    });
    it('No: his line, and talking again goes straight to line 3', async () => {
      answers = [1];
      await fire(vill('sprigg'));
      expect(said[3]).toBe(SAID('c2-farewell-no')[0]);
      expect(session.guest).not.toBeNull();
      said.length = 0;
      answers = [1];
      await fire(vill('sprigg'));
      expect(said[0]).toBe('ask Are you ready to go home to Ishetar? I know the quickest way.');
      expect(said[1]).toBe(SAID('c2-farewell-no')[0]);
    });
    it('Yes with no gear: the thanks line, the leave narration, no gear line, Sprigg gone, in Ishetar at the coast arrival', async () => {
      answers = [0];
      await fire(vill('sprigg'));
      expect(said.slice(3)).toEqual([...SAID('c2-farewell-yes'), ...SAID('c2-farewell-leaves')]);
      expect(session.guest).toBeNull();
      expect(session.flags.guest_sprigg_left).toBe(true);
      const g = c.maps['ishetar-town'].spots['north-gate'];
      expect(warps).toEqual([`ishetar-town ${g.x},${g.y} down`]);
    });
    it('Yes with gear: the gear line too, and the gear is back in the pack', async () => {
      session.guest.gear = 'test-gear';
      session.guest.rune = 'damage-rune';
      answers = [0];
      await fire(vill('sprigg'));
      expect(said.slice(3)).toEqual([...SAID('c2-farewell-yes'), ...SAID('c2-farewell-leaves'), ...SAID('c2-farewell-gear')]);
      expect(session.gear).toContain('test-gear');
      expect(session.runes).toContain('damage-rune');
    });
    it('on foot, no gear: his on-foot line, the leave narration, and the party walks on to the Red Vale', async () => {
      expect(await fire({ on: 'enter', map: 'vegepygmy-village', location: 'south-gate' })).toBe(true);
      expect(said).toEqual([...SAID('c2-farewell-foot'), ...SAID('c2-farewell-leaves')]);
      expect(session.guest).toBeNull();
      expect(session.flags.guest_sprigg_left).toBe(true);
      const g = c.maps['red-vale'].spots['village-gate'];
      expect(warps).toEqual([`red-vale ${g.x},${g.y} right`]);
    });
    it('on foot with gear: the gear line too, and the gear returns', async () => {
      session.guest.gear = 'test-gear';
      await fire({ on: 'enter', map: 'vegepygmy-village', location: 'south-gate' });
      expect(said).toEqual([...SAID('c2-farewell-foot'), ...SAID('c2-farewell-leaves'), ...SAID('c2-farewell-gear')]);
      expect(session.gear).toContain('test-gear');
    });
    it('afterward: he stands at his hut with his afterward line and cannot rejoin', async () => {
      answers = [0];
      await fire(vill('sprigg'));
      said.length = 0;
      warps.length = 0;
      expect(await fire(vill('sprigg'))).toBe(true);
      expect(said).toEqual(SAID('c2-sprigg-after'));
      expect(session.guest).toBeNull();
      const e = c.maps['vegepygmy-village'].entities.find((x) => x.id === 'sprigg');
      expect(evalCondition(e.when, session)).toBe(true);
      // none of the join events can fire again
      for (const ev of c.events.filter((x) => x.id.startsWith('c2-village-sprigg'))) expect(ev.when ? evalCondition(ev.when, session) : true, ev.id).toBe(false);
    });
    it('the village exit does nothing special once he has gone', async () => {
      session.flags.guest_sprigg_left = true;
      session.guest = null;
      await fire({ on: 'enter', map: 'vegepygmy-village', location: 'south-gate' });
      expect(said).toEqual([]);
    });
  });
});

describe('the new engine pieces', () => {
  it('guestHasGear is true only while the seated guest holds gear or a rune', () => {
    expect(evalCondition({ guestHasGear: true }, session)).toBe(false);
    sprigg();
    expect(evalCondition({ guestHasGear: true }, session)).toBe(false);
    session.guest.gear = 'x';
    expect(evalCondition({ guestHasGear: true }, session)).toBe(true);
    session.guest.gear = undefined;
    session.guest.rune = 'damage-rune';
    expect(evalCondition({ guestHasGear: true }, session)).toBe(true);
  });
  it('fight 5 frames the camera on the devils as they appear, and the Erinyes line stays on them', () => {
    const ev = c.events.find((e) => e.id === 'c2-great-pike-release-appear')!;
    expect(ev.actions[0]).toEqual({ do: 'appear', tag: 'devils', frame: true });
    expect(c.dialogue['c2-release-erinyes'].lines[0].focus).toBe('devils');
  });
  it('the release plays both strips together on the pike\'s object', () => {
    const ev = c.events.find((e) => e.id === 'c2-kareth-release')!;
    expect(ev.actions.find((a) => a.do === 'objectAnim')).toEqual({ do: 'objectAnim', entity: 'kareth', strips: ['kareth-varn-pike-release', 'kareth-varn-crows-scatter'], ms: 150 });
  });
});

describe('the dev checkpoints', () => {
  const cp = (id: string) => checkpointSession(c, c.devCheckpoints!.find((d) => d.id === id)!);
  it('c2-release: all three relics, Kareth met, Sprigg seated, not yet released', () => {
    const s = cp('c2-release');
    expect(s.guest?.id).toBe('sprigg');
    for (const f of ['kareth_met', 'shroud_recovered', 'edge_recovered', 'dawncatcher_recovered']) expect(s.flags[f], f).toBe(true);
    expect(s.flags.released).toBeFalsy();
    expect(s.position.map).toBe('great-pike');
  });
  it('c2-released and c2-village-released: released, Sprigg still in the party', () => {
    for (const id of ['c2-released', 'c2-village-released']) {
      const s = cp(id);
      expect(s.flags.released, id).toBe(true);
      expect(s.guest?.id, id).toBe('sprigg');
    }
    expect(cp('c2-village-released').position.map).toBe('vegepygmy-village');
  });
  it('c2-sprigg-gone: Sprigg has left, his seat is empty, in Ishetar', () => {
    const s = cp('c2-sprigg-gone');
    expect(s.guest).toBeNull();
    expect(s.flags.guest_sprigg_left).toBe(true);
    expect(s.flags.released).toBe(true);
    expect(s.position.map).toBe('ishetar-town');
  });
  it('fight 5\'s checkpoint has kareth_gone so a retry skips the talk', () => {
    expect(cp('c2-fight-5').flags.kareth_gone).toBe(true);
  });
});

describe('the music (piece 13)', () => {
  it('the Red Vale, the village and fight 5 have their own tracks; the Great Pike carries on; fights 1 to 4 keep battle', () => {
    expect(c.maps['red-vale'].music).toBe('red-vale');
    expect(c.maps['vegepygmy-village'].music).toBe('vegepygmy-village');
    expect(c.maps['great-pike'].music).toBeUndefined();
    expect(c.encounters['great-pike-release'].music).toBe('great-pike-release');
    for (const e of ['great-pike-ambush', 'helm-faced-pool', 'braided-spear', 'breached-hollow']) expect(c.encounters[e].music, e).toBe('battle');
    for (const id of ['red-vale', 'vegepygmy-village', 'great-pike-release']) expect(c.audio.music[id], id).toBeDefined();
  });
});

describe('the level-5 fights and their checkpoints (the level pacing predicts)', () => {
  const LEVEL: Record<string, number> = { 'great-pike-ambush': 4, 'helm-faced-pool': 4, 'braided-spear': 4, 'breached-hollow': 5, 'great-pike-release': 5 };
  it('fights 1 to 3 are tuned at level 4, fights 4 and 5 at level 5 (Sprigg stays at his cap of 4)', () => {
    for (const [id, level] of Object.entries(LEVEL))
      for (const p of c.encounters[id].party!) expect(p.level, `${id} ${p.hero}`).toBe(p.hero === 'sprigg' ? 4 : level);
  });
  it('each fight checkpoint is at its encounter\'s level; the later ones are level 5', () => {
    for (const [id, level] of Object.entries(LEVEL)) expect(c.devCheckpoints!.find((d) => d.encounter === id)!.level, id).toBe(level);
    for (const id of ['c2-release', 'c2-released', 'c2-village-released', 'c2-sprigg-gone']) expect(c.devCheckpoints!.find((d) => d.id === id)!.level, id).toBe(5);
  });
  it('the fight 5 checkpoint party is level 5 with every level-5 ability learned and slotted, and Sprigg at 4', () => {
    const s = checkpointSession(c, c.devCheckpoints!.find((d) => d.id === 'c2-fight-5')!);
    const LV5: Record<string, string> = { azrael: 'uncanny-dodge', lyra: 'spirit-guardians', rooker: 'fear', thump: 'thorn-whip', vicas: 'flurry-of-blows' };
    for (const h of s.party) {
      expect(h.level, h.id).toBe(5);
      expect(h.equipped, h.id).toEqual([]); // the default loadout: the first four learned, as a played party that never changed it
      expect(equippedAbilities(c.heroes[h.id], h.level), h.id).toContain(LV5[h.id]);
    }
    expect(s.guest?.level).toBe(4);
    expect(s.guest?.maxHp).toBe(c.heroes.sprigg.growth[3].maxHp);
  });
});
