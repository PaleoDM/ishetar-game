import { describe, expect, it } from 'vitest';
import { compileCampaign, type CampaignFiles } from './compile';
import { testCampaignFiles, useSliceCampaign } from './testing';
import { getAbility, getHero, getMonster, moveCost, rampAt, terrainOf, tuning, xpToNext } from './index';

const sliceFiles = () => structuredClone(testCampaignFiles('slice'));
const catalog = () => sliceFiles()['art/catalog.json'];

function compileWith(mutate: (files: Record<string, any>) => void) {
  const files = sliceFiles();
  mutate(files);
  return compileCampaign('slice', files, files['art/catalog.json']);
}

describe('the slice test campaign', () => {
  it('compiles with no errors', () => {
    const r = compileCampaign('slice', sliceFiles(), catalog());
    expect(r.errors).toEqual([]);
    expect(r.campaign?.id).toBe('slice');
  });

  it("carries the prototype's values through the registry", () => {
    useSliceCampaign();
    expect(getHero('wren').growth[2]).toEqual({ maxHp: 26, maxMana: 12, attack: 5, defense: 14, magic: 13, resilience: 3, speed: 2 });
    expect(getHero('wren').learnset.map((l) => l.abilityId)).toEqual(['blade', 'frost-lance', 'guard', 'flame-cross']);
    expect(getAbility('frost-lance').damage).toEqual({ fixed: 4, count: 1, sides: 4 });
    expect(getAbility('blade').damageByLevel?.[1].damage).toEqual({ fixed: 2, count: 1, sides: 8 });
    expect(getMonster('emberling')).toMatchObject({ level: 3, profile: 'hunter', tier: 'cunning', moveType: 'flying', immune: ['burning'], drops: 'emberling' });
    expect(terrainOf('rubble')).toMatchObject({ kind: 'rough', defense: 2 });
    expect(moveCost('foot', 'rough')).toBe(2);
    expect(moveCost('foot', 'water')).toBe(Infinity);
    expect(moveCost('flying', 'water')).toBe(1);
    expect(tuning().xp.action.works).toBe(5);
  });

  it('reads XP the way D-207 says: level 2 costs 50, every later level 100; the party moves together, half from half a level ahead, nothing a full level ahead (D-249)', () => {
    useSliceCampaign();
    expect([1, 2, 3, 9].map(xpToNext)).toEqual([50, 100, 100, 100]);
    expect(tuning().xp.together).toEqual({ halfAt: 0.5, zeroAt: 1 });
  });

  it('ramps the AI aggression linearly to its commit round and holds it there (D-212)', () => {
    useSliceCampaign();
    const a = tuning().ai.aggression;
    expect(a.commitRound).toBe(4);
    expect(rampAt(a.safety, 1)).toBe(a.safety.from);
    expect(rampAt(a.safety, 4)).toBe(a.safety.to);
    expect(rampAt(a.safety, 9)).toBe(a.safety.to);
    expect(rampAt(a.approach, 2)).toBeCloseTo(a.approach.from + (a.approach.to - a.approach.from) / 3);
  });

  it('expands map and encounter rows into terrain grids', () => {
    const c = useSliceCampaign();
    const ridge = c.encounters.ridge;
    expect([ridge.width, ridge.height]).toEqual([16, 12]);
    expect(ridge.tiles[6][7]).toBe('bridge');
    expect(ridge.tiles[4][7]).toBe('water0');
    const map = c.maps.outskirts;
    expect([map.width, map.height]).toEqual([32, 24]);
    expect(map.tiles[15][7]).toBe('shrineFloor');
    expect(map.entities.find((e) => e.id === 'sage')).toMatchObject({ kind: 'npc', art: 'sage', idle: 'sway' });
  });
});

describe('validation errors', () => {
  it('reports an unknown ability in a learnset', () => {
    const r = compileWith((f) => (f['heroes/wren.json'].learnset[1].ability = 'frost-lanse'));
    expect(r.campaign).toBeNull();
    expect(r.errors.join('\n')).toContain('unknown ability "frost-lanse"');
  });

  it('carries an encounter\'s scenery props, and checks them (Q-26b)', () => {
    const ok = compileWith((f) => (f['encounters/ridge.json'].props = [{ art: 'wren', x: 8, y: 2 }]));
    expect(ok.errors).toEqual([]);
    expect(ok.campaign?.encounters.ridge.props).toEqual([{ art: 'wren', x: 8, y: 2 }]);
    expect(ok.campaign?.encounters['test-waves'].props).toEqual([]); // optional: none by default
    expect(compileWith((f) => (f['encounters/ridge.json'].props = [{ art: 'nobody', x: 8, y: 2 }])).errors.join('\n')).toContain('unknown character art "nobody"');
    const e = compileWith((f) => (f['encounters/ridge.json'].props = [{ art: 'wren', x: f['encounters/ridge.json'].enemies[0].x, y: f['encounters/ridge.json'].enemies[0].y }]));
    expect(e.errors.join('\n')).toContain('shares a tile');
    expect(compileWith((f) => (f['encounters/ridge.json'].props = [{ art: 'wren', x: 99, y: 2 }])).errors.join('\n')).toContain('outside');
  });

  it('reports an unknown key (typo protection)', () => {
    const r = compileWith((f) => (f['monsters.json'][0].immmune = ['burning']));
    expect(r.errors.join('\n')).toMatch(/monsters\.json\[0\].*immmune/i);
  });

  it('reports a map character missing from the legend, and ragged rows', () => {
    const r = compileWith((f) => {
      f['encounters/ridge.json'].rows[3] = '..,.f..rrr.....X';
      f['encounters/ridge.json'].rows[4] = '....';
    });
    const all = r.errors.join('\n');
    expect(all).toContain('character "X" at x=15 is not in the legend');
    expect(all).toContain('is 4 wide');
  });

  it('reports units sharing a tile and story references that do not resolve', () => {
    const r = compileWith((f) => {
      f['encounters/ridge.json'].enemies[1] = { monster: 'emberling', x: 10, y: 6 };
      f['events/outskirts.json'][0].actions[2] = { do: 'say', dialogue: 'sage-welcom' };
      f['events/outskirts.json'][3].triggers[0].entity = 'ridge-gloom';
    });
    const all = r.errors.join('\n');
    expect(all).toContain('shares a tile');
    expect(all).toContain('unknown dialogue "sage-welcom"');
    expect(all).toContain('no entity "ridge-gloom" on map "outskirts"');
  });

  it('reports unknown art ids against the pack catalog', () => {
    const r = compileWith((f) => (f['conditions.json'][0].icon = 'snail'));
    expect(r.errors.join('\n')).toContain('unknown icon art "snail"');
  });

  it('rejects battle-only actions in field events', () => {
    const r = compileWith((f) => f['events/outskirts.json'][4].actions.push({ do: 'defeatTag', tag: 'boss' }));
    expect(r.errors.join('\n')).toContain('only allowed in a battle event');
  });

  it('rejects applyCondition in field events', () => {
    const r = compileWith((f) => f['events/outskirts.json'][4].actions.push({ do: 'applyCondition', tag: 'boss', condition: 'poisoned', turns: 2 }));
    expect(r.errors.join('\n')).toContain('only allowed in a battle event');
  });

  it('rejects reveal in field events', () => {
    const r = compileWith((f) => f['events/outskirts.json'][4].actions.push({ do: 'reveal', tag: 'boss' }));
    expect(r.errors.join('\n')).toContain('only allowed in a battle event');
  });

  it('accepts an encounter enemy\'s awake field but warns that it is ignored (D-196)', () => {
    const r = compileWith((f) => (f['encounters/ridge.json'].enemies[0].awake = true));
    expect(r.errors).toEqual([]);
    expect(r.warnings.join('\n')).toContain('awake is ignored (D-196)');
  });

  it('stage and victoryScene are battle-only and checked', () => {
    const stage = (moves: unknown[], trigger: unknown = { on: 'victoryScene', encounter: 'test-scene' }) =>
      compileWith((f) => f['events/test-scene.json'].push({ id: 'stage-test', trigger, actions: [{ do: 'stage', moves }] }));
    expect(stage([{ actor: 'sage-lying', pose: 'upright' }]).errors).toEqual([]);
    expect(stage([{ actor: 'gloom', exit: 'right' }]).errors).toEqual([]); // an enemy tag
    expect(stage([{ actor: 'wren', to: { x: 3, y: 3 } }]).errors).toEqual([]); // a hero
    expect(stage([{ actor: 'sage-lying', pose: 'upright' }], { on: 'enterMap', map: 'outskirts' }).errors.join('\n')).toMatch(/only allowed in a battle event|not allowed/);
    expect(stage([{ actor: 'nobody-here' }]).errors.join('\n')).toContain('needs a "pose"');
    expect(stage([{ actor: 'sage-lying', to: { x: 1, y: 1 }, exit: 'left' }]).errors.join('\n')).toContain('"to" or "exit", not both');
    expect(stage([{ actor: 'Ghost', pose: 'upright' }]).errors.join('\n')).toContain('unknown actor "Ghost"');
  });

  it('appear brings in offstage enemies by tag: battle only, the tag must be offstage, and an offstage enemy needs a tag (note 55)', () => {
    const appear = (mutate: (f: Record<string, any>) => void = () => undefined, tag = 'gloom') =>
      compileWith((f) => {
        mutate(f);
        f['events/test-scene.json'].push({ id: 'appear-test', trigger: { on: 'victoryScene', encounter: 'test-scene' }, actions: [{ do: 'appear', tag }] });
      });
    const offstageGloom = (f: Record<string, any>) => {
      const e = f['encounters/test-scene.json'].enemies.find((x: { tag?: string }) => x.tag === 'gloom');
      e.offstage = true;
    };
    expect(appear(offstageGloom).errors).toEqual([]);
    expect(appear().errors.join('\n')).toContain('no offstage enemy tagged "gloom"'); // it is on the map from the start
    expect(compileWith((f) => f['events/outskirts.json'][4].actions.push({ do: 'appear', tag: 'boss' })).errors.join('\n')).toContain('only allowed in a battle event');
    expect(compileWith((f) => (f['encounters/ridge.json'].enemies[0] = { ...f['encounters/ridge.json'].enemies[0], tag: undefined, offstage: true })).errors.join('\n')).toContain('offstage enemy needs a tag');
    expect(compileWith((f) => (f['encounters/ridge.json'].musicOnAppear = true)).campaign?.encounters.ridge.musicOnAppear).toBe(true);
  });

  it('warns when an event can never run (shadowed by an unconditional one with the same trigger)', () => {
    const r = compileWith((f) => f['events/outskirts.json'].push({ id: 'sign-again', trigger: { on: 'interact', map: 'outskirts', entity: 'sign' }, actions: [{ do: 'say', lines: [{ text: 'x' }] }] }));
    expect(r.errors).toEqual([]);
    expect(r.warnings.join('\n')).toContain('can never run on interact: event "sign-read"');
  });

  /** A stub folder: campaign.json and the art pack only. */
  const stubFiles = (): CampaignFiles => ({
    'campaign.json': { id: 'ishetar', name: 'Ishetar', formatVersion: 1, status: 'stub', notes: '' },
    'art/catalog.json': testCampaignFiles('ishetar')['art/catalog.json'],
  });
  /**
   * A building folder: content/ishetar's real files turned back into a "building" campaign (Q-17 made the folder playable):
   * no start or defeat spot, and one icon left undrawn so the not-drawn-yet allowance has something to collect.
   */
  const buildingFiles = (): CampaignFiles => {
    const f = structuredClone(testCampaignFiles('ishetar'));
    const { start: _start, defeatSpot: _defeat, ...manifest } = f['campaign.json'] as Record<string, unknown>;
    f['campaign.json'] = { ...manifest, status: 'building', notes: 'test' };
    delete (f['art/catalog.json'] as { icons: Record<string, string> }).icons.slowed;
    return f;
  };

  it('carries an encounter difficulty and party, and checks them', () => {
    const ok = compileWith((f) => {
      f['encounters/ridge.json'].difficulty = 'boss';
      f['encounters/ridge.json'].party = [{ hero: 'wren', level: 3 }];
    });
    expect(ok.errors).toEqual([]);
    expect(ok.campaign?.encounters.ridge).toMatchObject({ difficulty: 'boss', party: [{ hero: 'wren', level: 3 }] });
    expect(ok.campaign?.encounters['test-waves'].difficulty).toBeUndefined(); // both fields are optional
    expect(compileWith((f) => (f['encounters/ridge.json'].difficulty = 'epic')).errors.join('\n')).toContain('difficulty');
    expect(compileWith((f) => (f['encounters/ridge.json'].party = [{ hero: 'nobody', level: 1 }])).errors.join('\n')).toContain('unknown hero "nobody"');
    expect(compileWith((f) => (f['encounters/ridge.json'].party = [{ hero: 'wren', level: 99 }])).errors.join('\n')).toContain("past wren's growth table");
  });

  it('accepts the extra-turn trait and rejects zero slots', () => {
    expect(compileWith(() => {}).campaign?.monsters['test-boss-twice'].traits).toEqual([{ kind: 'extra-turn', slots: 1 }]);
    const bad = compileWith((f) => (f['monsters.json'].find((m: { id: string }) => m.id === 'test-boss-twice').traits[0].slots = 0));
    expect(bad.errors.join('\n')).toContain('test-boss-twice');
  });

  it('checks a stub campaign without compiling it', () => {
    const r = compileCampaign('ishetar', stubFiles(), undefined);
    expect(r).toMatchObject({ campaign: null, errors: [], stub: true, status: 'stub' });
  });

  it('lets a stub carry its art pack, checking only the catalog shape', () => {
    const files = stubFiles();
    expect(files['art/catalog.json']).toBeDefined();
    expect(compileCampaign('ishetar', files, undefined).errors).toEqual([]);
    expect(compileCampaign('ishetar', { ...files, 'art/catalog.json': { tilesetKey: '' } }, undefined).errors.join('\n')).toContain('art/catalog.json');
    expect(compileCampaign('ishetar', { ...files, 'heroes.json': [] }, undefined).errors.join('\n')).toContain('a stub campaign holds only campaign.json and its art pack');
  });

  describe('a building campaign (content/ishetar)', () => {
    const compileBuilding = (files: CampaignFiles) => compileCampaign('ishetar', files, files['art/catalog.json']);

    it('is validated and compiled, but is never a playable campaign', () => {
      const r = compileBuilding(buildingFiles());
      expect(r.errors).toEqual([]);
      expect(r.status).toBe('building');
      expect(r.campaign).toBeNull(); // what boot, routes and QA read: not playable
      expect(r.building?.id).toBe('ishetar');
      expect(r.building?.tuning.xp.firstLevel).toBe(50);
      expect(Object.keys(r.building?.conditions ?? {})).toContain('held');
      expect(r.stub).toBeUndefined();
    });

    it('collects art that is not drawn yet into one warning instead of errors', () => {
      const r = compileBuilding(buildingFiles());
      const gap = r.warnings.filter((w) => w.includes('not drawn yet'));
      expect(gap).toHaveLength(1);
      expect(gap[0]).toContain('icon art "slowed"');
    });

    it('still checks its content and every reference like a playable campaign', () => {
      const bad = buildingFiles();
      (bad['conditions.json'] as { bossWeakensTo?: unknown }[])[0].bossWeakensTo = { id: 'nope', turns: 1 };
      expect(compileBuilding(bad).errors.join('\n')).toContain('unknown condition "nope"');
      const dup = buildingFiles();
      (dup['terrain.json'] as { id: string }[])[1].id = 'grass';
      expect(compileBuilding(dup).errors.join('\n')).toContain('duplicate terrain id "grass"');
      const typo = buildingFiles();
      (typo['rules.json'] as Record<string, unknown>).xpp = 1;
      expect(compileBuilding(typo).campaign).toBeNull();
      expect(compileBuilding(typo).errors.length).toBeGreaterThan(0);
    });

    it('rejects a start state: it has nowhere to start yet', () => {
      const f = buildingFiles();
      (f['campaign.json'] as Record<string, unknown>).start = { map: 'm', spot: 's', party: [] };
      expect(compileBuilding(f).errors.join('\n')).toContain('campaign.json');
    });

    it('turns every allowance into an error once it is playable', () => {
      const f = buildingFiles();
      (f['campaign.json'] as Record<string, unknown>).status = 'playable';
      const r = compileBuilding(f);
      expect(r.campaign).toBeNull();
      expect(r.status).toBe('playable');
      expect(r.errors.join('\n')).toContain('campaign.json');
      // with a start state it is a playable manifest, and undrawn art is an error, not a warning
      const { notes: _notes, ...manifest } = f['campaign.json'] as Record<string, unknown>;
      const art = compileBuilding({ ...buildingFiles(), 'campaign.json': { ...manifest, start: { map: 'm', spot: 's', party: [{ hero: 'h', level: 1 }] }, defeatSpot: { map: 'm', spot: 's' } } });
      expect(art.errors.join('\n')).toContain('unknown icon art "slowed"');
    });

    it('carries the power-curve rules base (Q-1)', () => {
      const b = compileBuilding(buildingFiles()).building!;
      const t = b.tuning;
      // D-207: the XP numbers (systems-spec 1)
      expect(t.xp).toEqual({ firstLevel: 50, perLevel: 100, action: { works: 5, fails: 3, perPoint: 2, perExtraTarget: 3, cap: 10 }, kill: { helper: 5, boss: 20 }, together: { halfAt: 0.5, zeroAt: 1 } });
      // 7.2 and 7.3: stat shifts cap at 3, a boss caps weak conditions at 2 turns and gains 2 turns of resolve
      expect(t.conditions).toEqual({ statShiftCap: 3, bossWeakTurnCap: 2, bossResolveTurns: 2 });
      // 9 and D-046: map land effects are +1 and never more than +2
      expect(t.landEffectCap).toBe(2);
      for (const tile of Object.values(b.terrain)) expect(Math.max(tile.defense ?? 0, tile.resilience ?? 0)).toBeLessThanOrEqual(1);
      // 7.1: one-stat shifts are +/-2 (Bless is two stats at 2); damage over time starts at 2 (scaled by the rider with level)
      for (const c of Object.values(b.conditions)) expect([0, 2]).toContain(c.magnitude);
      expect(b.conditions.burning.magnitude).toBe(2);
      // 7.3: the boss-weakening table
      expect(b.conditions.held.bossWeakensTo).toEqual({ id: 'rooted', turns: 1 });
      expect(b.conditions.asleep.bossWeakensTo).toEqual({ id: 'slowed', turns: 2 });
      expect(b.conditions.rooted.bossWeakensTo).toEqual({ id: 'slowed', turns: 1 });
      // D-045: everyone's Move is 6
      expect(b.movement.baseMove).toBe(6);
    });

    it('has the five heroes as data (Q-5, heroes.md)', () => {
      const b = compileBuilding(buildingFiles()).building!;
      // guest heroes (Sprigg, Chapter 2) are not part of the five
      const five = Object.values(b.heroes).filter((h) => !h.guest);
      expect(five.map((h) => h.id).sort()).toEqual(['azrael', 'lyra', 'rooker', 'thump', 'vicas']);
      // D-208: the original's three abilities (two at level 1, the third at level 3), then the level 5+ entries left for the Chapter 2 redesign
      // D-208: the original's learnsets, two at level 1 and the third at level 3; levels 5+ wait for Chapter 2 (rule 3).
      const abilityCount: Record<string, number> = { vicas: 3, azrael: 3, thump: 3, lyra: 3, rooker: 3 };
      for (const h of five) {
        expect(h.growth).toHaveLength(b.manifest.levelCap);
        expect(h.learnset).toHaveLength(abilityCount[h.id]);
        for (const l of h.learnset) expect(b.abilities[l.abilityId], `${h.id} learns ${l.abilityId}`).toBeDefined();
        expect(h.learnset.filter((l) => l.level === 1).length).toBeGreaterThanOrEqual(2); // slot 1 and one more at level 1 (the original's pairs, D-147)
        expect(b.abilities[h.learnset[0].abilityId].cost).toBe(0); // slot 1 is the free attack (D-048)
        // HP rises every level through level 5 (the original's tables) and again through 6 to 10; the level 5 to 6 step belongs to the Chapter 2 redesign
        for (let i = 1; i < h.growth.length; i++) if (i !== 5) expect(h.growth[i].maxHp).toBeGreaterThan(h.growth[i - 1].maxHp);
      }
      expect(b.heroes.lyra.moveType).toBe('armored');
      expect(b.heroes.azrael.moveType).toBe('skirmisher');
      expect(b.heroes.azrael.traits).toEqual([{ kind: 'extra-action-if-stationary', actions: 1 }]);
      expect(b.heroes.azrael.growth[0].maxMana).toBe(0); // no pool: every ability is free
      expect(b.heroes.vicas.poolName).toBe('Ki');
      // every terrain ability names a zone, and every ability condition exists
      for (const a of Object.values(b.abilities)) if (a.zone) expect(b.zones[a.zone.id]).toBeDefined();
    });

    it('is the default boot since Q-17, and the slice stays reachable by id', async () => {
      const { loadCampaign } = await import('./load');
      const { DEFAULT_CAMPAIGNS } = await import('../engine/routes');
      const picked: string[] = [];
      for (const id of DEFAULT_CAMPAIGNS) if ((await loadCampaign(id)).campaign) picked.push(id);
      expect(DEFAULT_CAMPAIGNS).toContain('ishetar');
      expect(picked[0]).toBe('ishetar');
      expect(picked).toContain('slice');
      expect((await loadCampaign('ishetar')).errors).toEqual([]);
      expect((await loadCampaign('slice')).campaign).not.toBeNull();
    });
  });
});
