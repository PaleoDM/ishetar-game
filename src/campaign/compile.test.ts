import { describe, expect, it } from 'vitest';
import { compileCampaign } from './compile';
import { testCampaignFiles, useSliceCampaign } from './testing';
import { enemyXpValue, getAbility, getHero, getMonster, levelGapMultiplier, moveCost, terrainOf, tuning } from './index';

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
    expect(tuning().xp.action.buffApplied).toBe(6);
  });

  it('turns the level-gap table and the XP value table into the D-051 and §12.2 multipliers', () => {
    useSliceCampaign();
    expect([-3, -2, -1, 0, 1, 2, 3, 4].map((g) => levelGapMultiplier(5 + g, 5))).toEqual([1.5, 1.5, 1.25, 1, 0.5, 0.2, 0, 0]);
    expect(enemyXpValue(getMonster('gloomling'), 2)).toBe(1); // slice: X = 1 (empty table)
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

  it('warns when an event can never run (shadowed by an unconditional one with the same trigger)', () => {
    const r = compileWith((f) => f['events/outskirts.json'].push({ id: 'sign-again', trigger: { on: 'interact', map: 'outskirts', entity: 'sign' }, actions: [{ do: 'say', lines: [{ text: 'x' }] }] }));
    expect(r.errors).toEqual([]);
    expect(r.warnings.join('\n')).toContain('can never run on interact: event "sign-read"');
  });

  it('checks a stub campaign without compiling it', () => {
    const r = compileCampaign('ishetar', testCampaignFiles('ishetar'), undefined);
    expect(r).toMatchObject({ campaign: null, errors: [], stub: true });
  });

  it('lets a stub carry its art pack, checking only the catalog shape', () => {
    const files = { ...testCampaignFiles('ishetar') };
    expect(files['art/catalog.json']).toBeDefined();
    expect(compileCampaign('ishetar', files, undefined).errors).toEqual([]);
    expect(compileCampaign('ishetar', { ...files, 'art/catalog.json': { tilesetKey: '' } }, undefined).errors.join('\n')).toContain('art/catalog.json');
    expect(compileCampaign('ishetar', { ...files, 'heroes.json': [] }, undefined).errors.join('\n')).toContain('a stub campaign holds only campaign.json and its art pack');
  });
});
