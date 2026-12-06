/**
 * THE DEV SCENE SELECT (note 39): Chapter 1's checkpoints are data (content/ishetar/dev-checkpoints.json), the select shows only in a dev build
 * opened with ?debug=1, and each checkpoint starts the party where its flags, map, spot and level say.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../campaign';
import { compileTestCampaign } from '../campaign/testing';
import { checkpointSession, checkpointStart, devSelectEnabled, findCheckpoint } from './devCheckpoints';
import { readRoute } from './routes';

let c: Campaign;
beforeAll(() => {
  c = compileTestCampaign('ishetar');
  setActiveCampaign(c);
});

const ids = () => (c.devCheckpoints ?? []).map((d) => d.id);

describe('the checkpoints', () => {
  it('cover the start, the town after the gate, the world map in 1A, the five battles, the town with Quetzi back (den sealed, den open), the world map with Quetzi back, after the hounds, and the end', () => {
    expect(ids()).toEqual([
      'start',
      'town-after-gate',
      'world-1a',
      'battle-south-gate',
      'battle-hunting-paths',
      'battle-shrine',
      'town-quetzi-back',
      'town-den-open',
      'world-quetzi-back',
      'battle-den',
      'world-after-hounds',
      'battle-maple',
      'town-end',
      'c2-town',
      'c2-red-vale',
      'c2-village',
      'c2-fight-1',
      'c2-fight-2',
      'c2-fight-3',
      'c2-fight-4',
      'c2-fight-5',
      'c2-kareth-arrive',
      'c2-kareth-met',
      'c2-release',
      'c2-released',
      'c2-village-released',
      'c2-sprigg-gone',
      'c3-ishetar',
      'c3-coast-road',
      'c3-lily-arrival',
      'c3-temple-key',
      'c3-fight-1',
      'c3-fight-2',
      'c3-sandbox-2',
      'c3-fight-greensong',
      'c3-fight-azirssa',
      'c3-fight-morgana',
      'c3-epilogue',
    ]);
    // the ten battles: the five Chapter 1 encounters, then Chapter 2's five fights
    expect(c.devCheckpoints!.filter((d) => d.encounter).map((d) => d.encounter)).toEqual(['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den', 'maple-tree', 'great-pike-ambush', 'helm-faced-pool', 'braided-spear', 'breached-hollow', 'great-pike-release', 'sylvarie-hall', 'solara-sanctum', 'greensong-yard', 'azirssa-tower', 'morgana-manor']);
  });

  it("each battle is at the party level in its encounter file, and the flags build up in story order", () => {
    for (const d of c.devCheckpoints!.filter((x) => x.encounter)) expect(d.level, d.id).toBe(c.encounters[d.encounter!].party![0].level);
    const flagsOf = (id: string) => new Set(findCheckpoint(c, id)!.flags);
    const order = ['gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open', 'den_cleared', 'ch1_done'];
    const at = (id: string) => order.filter((f) => flagsOf(id).has(f));
    expect(at('start')).toEqual([]);
    expect(at('town-after-gate')).toEqual(['gate_cleared']);
    expect(at('world-1a')).toEqual(['gate_cleared']);
    expect(at('battle-hunting-paths')).toEqual(['gate_cleared']);
    expect(at('battle-shrine')).toEqual(['gate_cleared', 'o1_cleared']);
    expect(at('town-quetzi-back')).toEqual(['gate_cleared', 'o1_cleared', 'oracle_cleared']);
    expect(at('town-den-open')).toEqual(['gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open']);
    expect(at('battle-den')).toEqual(['gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open']);
    expect(at('world-after-hounds')).toEqual(['gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open', 'den_cleared']);
    expect(at('battle-maple')).toEqual(['gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open', 'den_cleared']);
    expect(at('town-end')).toEqual(order);
    expect(flagsOf('battle-south-gate').has('gate_cleared')).toBe(false);
  });

  it("the start runs the opening (the new-game events); every other field checkpoint skips it", () => {
    expect(checkpointStart(findCheckpoint(c, 'start')!)).toMatchObject({ scene: 'field', map: 'ishetar-town', spot: 'start', newGame: true });
    expect(checkpointStart(findCheckpoint(c, 'town-end')!)).toMatchObject({ scene: 'field', newGame: false });
    expect(checkpointStart(findCheckpoint(c, 'battle-maple')!)).toEqual({ scene: 'battle', encounter: 'maple-tree' });
  });
});

describe('starting at a checkpoint', () => {
  it('builds the session: every hero at the level, the flags set, the party at the spot', () => {
    const s = checkpointSession(c, findCheckpoint(c, 'town-den-open')!);
    expect(s.party.length).toBe(5);
    expect(s.party.every((h) => h.level === 3 && h.hp === h.maxHp)).toBe(true);
    for (const f of ['gate_cleared', 'o1_cleared', 'oracle_cleared', 'den_open']) expect(s.flags[f], f).toBe(true);
    expect(s.flags['den_cleared']).toBeUndefined();
    const gate = c.maps['ishetar-town'].spots['north-gate'];
    expect(s.position).toMatchObject({ map: 'ishetar-town', x: gate.x, y: gate.y });
  });

  it('a battle checkpoint keeps its return spot, and the chosen hero leads', () => {
    const s = checkpointSession(c, findCheckpoint(c, 'battle-den')!, 'lyra');
    expect(s.leader).toBe('lyra');
    expect(s.party[0].id).toBe('lyra');
    expect(s.position.map).toBe('world-map');
  });

  it("every checkpoint's map and spot exist", () => {
    for (const d of c.devCheckpoints!) {
      const s = checkpointSession(c, d);
      expect(c.maps[s.position.map], d.id).toBeTruthy();
      expect(s.position.x, d.id).toBeGreaterThanOrEqual(0);
    }
  });
});

describe('only in a dev build with ?debug=1', () => {
  it('is on for a dev build with the flag, off otherwise', () => {
    expect(devSelectEnabled(c, true, true)).toBe(true);
    expect(devSelectEnabled(c, false, true)).toBe(false);
    expect(devSelectEnabled(c, true, false)).toBe(false); // a production build
  });

  it('is off for a campaign with no checkpoints', () => {
    expect(devSelectEnabled(compileTestCampaign('slice'), true, true)).toBe(false);
  });

  it('reads ?debug=1 and ?at= from the URL', () => {
    expect(readRoute('?debug=1&at=town-end')).toMatchObject({ debug: true, at: 'town-end' });
    expect(readRoute('?at=town-end')).toMatchObject({ debug: false, at: 'town-end' });
    expect(readRoute('')).toMatchObject({ debug: false, at: null });
  });
});
