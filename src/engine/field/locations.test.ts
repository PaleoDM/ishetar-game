/**
 * WORLD-MAP LOCATIONS (notes 16, 17, 28), proved on a fixture: Chapter 1's own files with the world map's town, den and maple turned into
 * locations the party walks onto (the content change is Phase 5's). Covers the schema and compiler, the walk-on rules, the one-entry-per-visit
 * rule, and the two checks that guard it (walk-on, hides-hero).
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../../campaign';
import { checkHidesHero, checkWalkOn } from '../../campaign/checks';
import { compileCampaign } from '../../campaign/compile';
import { ArtCatalogSchema } from '../../campaign/schema';
import { testCampaignFiles } from '../../campaign/testing';
import { setArtCatalog } from '../art';
import { newGameSession, replaceSession } from '../session';
import { StoryRunner, triggerMatches, type StoryHost } from '../story/runner';
import { drawsUnderHero, enteredLocation, locationAt } from './locations';

const files = () => structuredClone(testCampaignFiles('ishetar')) as Record<string, unknown>;
type J = Record<string, unknown>;
const compile = (f: Record<string, unknown>) => compileCampaign('ishetar', f, f['art/catalog.json']);

/** Chapter 1's files with the world map's places as locations, and every world-map step, interact and approach trigger an `enter`. */
function fixtureFiles(): Record<string, unknown> {
  const f = files();
  const wm = f['maps/world-map.json'] as J;
  wm.locations = [
    { id: 'town', at: { x: 3, y: 22 }, w: 2, h: 2 },
    { id: 'den', at: { x: 14, y: 20 }, w: 3, h: 2 },
    { id: 'maple', at: { x: 10, y: 20 }, w: 2, h: 2 },
  ];
  for (const [path, file] of Object.entries(f)) {
    if (!path.startsWith('events/')) continue;
    for (const ev of (Array.isArray(file) ? file : [file]) as J[]) {
      const id = String(ev.id);
      const loc = id.includes('den') ? 'den' : id.includes('maple') ? 'maple' : 'town';
      const fix = (t: J): J => (['step', 'interact', 'approach'].includes(String(t.on)) && t.map === 'world-map' ? { on: 'enter', map: 'world-map', location: loc } : t);
      if (ev.trigger) ev.trigger = fix(ev.trigger as J);
      if (ev.triggers) ev.triggers = (ev.triggers as J[]).map(fix);
    }
  }
  return f;
}

let c: Campaign;
beforeAll(() => {
  const r = compile(fixtureFiles());
  expect(r.errors).toEqual([]);
  c = r.campaign!;
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files()['art/catalog.json']));
});

describe('locations in content', () => {
  it('compile: a location is a block of squares on the map, and an enter trigger names one', () => {
    expect(c.maps['world-map'].locations.map((l) => l.id)).toEqual(['town', 'den', 'maple']);
    expect(c.events.some((e) => e.triggers.some((t) => t.on === 'enter' && t.location === 'den'))).toBe(true);
  });

  it('compile errors: an enter trigger for a location the map lacks, a location off the map, a duplicate id', () => {
    const f = fixtureFiles();
    (f['events/c1-05-world-map.json'] as J[])[0].trigger = { on: 'enter', map: 'world-map', location: 'nowhere' };
    expect(compile(f).errors.join('\n')).toMatch(/no location "nowhere" on map "world-map"/);
    const g = fixtureFiles();
    (g['maps/world-map.json'] as J).locations = [{ id: 'a', at: { x: 23, y: 23 }, w: 3, h: 1 }, { id: 'a', at: { x: 0, y: 0 } }];
    const msg = compile(g).errors.join('\n');
    expect(msg).toMatch(/runs outside the 24x24 map/);
    expect(msg).toMatch(/duplicate location id "a"/);
  });

  it('the trigger matches a step onto its location and no other', () => {
    const t = { on: 'enter', map: 'world-map', location: 'den' } as const;
    expect(triggerMatches(t, { on: 'enter', map: 'world-map', location: 'den' })).toBe(true);
    expect(triggerMatches(t, { on: 'enter', map: 'world-map', location: 'town' })).toBe(false);
    expect(triggerMatches(t, { on: 'step', map: 'world-map', x: 14, y: 20 })).toBe(false);
  });
});

describe('walking onto a location', () => {
  const map = () => c.maps['world-map'];

  it("every square of a location's art is part of it: the town's four house tiles, the den's six, and no square beside them", () => {
    for (const [x, y] of [[3, 22], [4, 22], [3, 23], [4, 23]]) expect(locationAt(map(), x, y)?.id).toBe('town');
    for (let y = 20; y <= 21; y++) for (let x = 14; x <= 16; x++) expect(locationAt(map(), x, y)?.id).toBe('den');
    for (const [x, y] of [[5, 23], [5, 22], [2, 22], [3, 21], [13, 20], [17, 21], [14, 22]]) expect(locationAt(map(), x, y)).toBeNull();
  });

  it('stepping from outside onto any square enters it, and a walk across its squares enters it once', () => {
    const m = map();
    // From the cobbles beside the houses onto each of the four house tiles (the old way needed a press at a square beside them).
    expect(enteredLocation(m, { x: 5, y: 23 }, { x: 4, y: 23 })?.id).toBe('town');
    expect(enteredLocation(m, { x: 3, y: 21 }, { x: 3, y: 22 })?.id).toBe('town');
    expect(enteredLocation(m, { x: 2, y: 23 }, { x: 3, y: 23 })?.id).toBe('town');
    expect(enteredLocation(m, { x: 5, y: 22 }, { x: 4, y: 22 })?.id).toBe('town');
    // Between two of its own squares, or off it: nothing.
    expect(enteredLocation(m, { x: 4, y: 22 }, { x: 3, y: 22 })).toBeNull();
    expect(enteredLocation(m, { x: 3, y: 22 }, { x: 3, y: 23 })).toBeNull();
    expect(enteredLocation(m, { x: 3, y: 22 }, { x: 2, y: 22 })).toBeNull();
  });

  it('runs its event once per visit: crossing all six squares fires it once, and each step off and back on fires it again', async () => {
    replaceSession(newGameSession(c));
    const lines: string[] = [];
    const host: StoryHost = { say: async (l) => void lines.push(...l.map((x) => x.text)), ask: async () => 0, wait: async () => undefined, refresh: () => undefined, illustration: async () => undefined };
    const runner = new StoryRunner(host);
    c.events.push({ id: 'fixture-den-line', triggers: [{ on: 'enter', map: 'world-map', location: 'den' }], once: false, actions: [{ do: 'say', lines: [{ text: 'the den' }] }] });
    c.events.unshift(c.events.pop()!); // first match wins
    const path = [[13, 20], [14, 20], [15, 20], [16, 20], [16, 21], [15, 21], [14, 21], [13, 21], [14, 21], [15, 21], [16, 21], [17, 21], [16, 20]];
    let prev = { x: 12, y: 20 };
    for (const [x, y] of path) {
      const entered = enteredLocation(map(), prev, { x, y });
      if (entered) await runner.fire({ on: 'enter', map: 'world-map', location: entered.id });
      prev = { x, y };
    }
    // in at 14,20 and across the other five squares (once); off at 13,21 and on at 14,21 (twice); off at 17,21 and on at 16,20 (three times)
    expect(lines).toEqual(['the den', 'the den', 'the den']);
    c.events.shift();
  });

  it('art on a location, or art you can walk over, draws under the hero; solid art elsewhere sorts by row', () => {
    const m = map();
    expect(drawsUnderHero(m, { solid: true, at: { x: 15, y: 21 } })).toBe(true);
    expect(drawsUnderHero(m, { solid: false, at: { x: 1, y: 1 } })).toBe(true);
    expect(drawsUnderHero(m, { solid: true, at: { x: 1, y: 1 } })).toBe(false);
  });
});

describe("the checks on the fixture: everything the user's notes rule out is gone", () => {
  it('walk-on passes: every world-map place starts from an enter trigger', () => {
    expect(checkWalkOn(c).problems).toEqual([]);
  });

  it("hides-hero passes the den: its art stands on its location, so the squares it reaches over are part of the area under the hero", () => {
    const art = ArtCatalogSchema.parse(files()['art/catalog.json']);
    const r = checkHidesHero(c, art, { maps: ['world-map'] });
    expect(r.problems).toEqual([]);
  });
});
