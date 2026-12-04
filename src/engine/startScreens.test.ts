/**
 * The start screens' engine pieces (Q-22): the hero-name token and `@id` references, the chosen hero (`session.leader`, the `leader`
 * condition, save format 5 and its migration), an NPC menu (`ask` with `loop` and `leave`), text.json, and the floating-wall rule.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { setArtCatalog } from './art';
import { SAVE_FORMAT, loadSave, slotKey, writeSave, type SaveStorage } from './save';
import { newGameSession, replaceSession, session } from './session';
import { evalCondition } from './story/conditions';
import { resolveLine } from './story/lines';
import { StoryRunner, type StoryHost } from './story/runner';
import { listOf, textOf } from './text';

let c: Campaign;
const memory = (): SaveStorage => {
  const map = new Map<string, string>();
  return { getItem: (k) => map.get(k) ?? null, setItem: (k, v) => void map.set(k, v) };
};

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign!;
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files['art/catalog.json']));
});

describe('the chosen hero', () => {
  it('leads the party, is named by {hero}, and is tested by the leader condition', () => {
    replaceSession(newGameSession(c, 'thump'));
    expect(session.leader).toBe('thump');
    expect(session.party[0].id).toBe('thump');
    expect(session.party.map((h) => h.id)).toEqual(['thump', 'vicas', 'azrael', 'lyra', 'rooker']); // the rest keep the manifest's order
    expect(resolveLine({ text: 'Oh {hero}, nice to see you!' }).text).toBe('Oh Thump, nice to see you!');
    expect(evalCondition({ leader: 'thump' }, session)).toBe(true);
    expect(evalCondition({ not: { leader: 'vicas' } }, session)).toBe(true);
  });

  it('with no choice the first hero leads, and an unknown choice is ignored', () => {
    expect(newGameSession(c).leader).toBe('vicas');
    expect(newGameSession(c, 'nobody').leader).toBe('vicas');
  });

  it('is saved (format 5); an older save gets its first hero as the leader, and a stray leader is repaired', () => {
    expect(SAVE_FORMAT).toBeGreaterThanOrEqual(5);
    replaceSession(newGameSession(c, 'lyra'));
    const st = memory();
    writeSave(st, session, c, 1);
    const ok = loadSave(st, c, 1);
    expect(ok.ok && ok.session.leader).toBe('lyra');
    const file = JSON.parse(st.getItem(slotKey('ishetar', 1))!);
    file.format = 4;
    delete file.session.leader;
    st.setItem(slotKey('ishetar', 1), JSON.stringify(file));
    const old = loadSave(st, c, 1);
    expect(old.ok && old.session.leader).toBe('lyra'); // she was first in the party
    file.format = 5;
    file.session.leader = 'ghost';
    st.setItem(slotKey('ishetar', 1), JSON.stringify(file));
    const bad = loadSave(st, c, 1);
    expect(bad.ok && bad.session.leader).toBe('lyra');
    expect(bad.ok && bad.repairs.join(' ')).toContain('ghost');
  });
});

describe('text.json', () => {
  it('holds the front door by its story-script ids, with {n} and {hero} filled', () => {
    expect(textOf('tibbets.delete-ask', { n: 2 })).toBe('Delete Slot 2? This cannot be undone.');
    expect(textOf('tibbets.picked', { hero: 'Azrael' })).toBe('A new tale begins, and Azrael shall be our protagonist!');
    expect(listOf('menu.field')).toEqual(['Party', 'Inventory', 'Guide', 'Settings', 'Close']);
    expect(textOf('no.such.id')).toBe('no.such.id');
  });

  it('is read through an @id line, and an @id that points at nothing fails validation', () => {
    replaceSession(newGameSession(c, 'azrael'));
    expect(resolveLine({ text: '@town.rowena.1' }).text).toBe('Oh Azrael, nice to see you! I heard there was some trouble at the south gate. Would you mind checking it out?');
    const files = structuredClone(testCampaignFiles('ishetar'));
    (files['dialogue/c1-start.json'] as { lines: { text: string }[] }[])[0].lines[0].text = '@nowhere.1';
    const r = compileCampaign('ishetar', files, files['art/catalog.json']);
    expect(r.errors.join('\n')).toContain('"@nowhere.1" points at no string in text.json');
  });
});

describe('an NPC menu (ask with loop and leave)', () => {
  it('asks again after a branch until the leave choice is picked', async () => {
    const asked: number[] = [];
    const picks = [0, 1, 2];
    const said: string[] = [];
    const host: StoryHost = {
      say: async (l) => void said.push(...l.map((x) => x.text)),
      ask: async () => {
        asked.push(1);
        return picks.shift() ?? 2;
      },
      wait: async () => undefined,
      refresh: () => undefined,
      illustration: async () => undefined,
      field: {} as StoryHost['field'],
    };
    await new StoryRunner(host).runActions(
      [
        {
          do: 'ask',
          loop: true,
          line: { text: 'Menu?' },
          choices: [
            { label: 'A', then: [{ do: 'say', lines: [{ text: 'a' }] }] },
            { label: 'B', then: [{ do: 'say', lines: [{ text: 'b' }] }] },
            { label: 'Close', leave: true, then: [{ do: 'say', lines: [{ text: 'bye' }] }] },
          ],
        },
      ],
      0,
    );
    expect(asked).toHaveLength(3);
    expect(said).toEqual(['a', 'b', 'bye']);
  });
});

describe('the floating-wall rule', () => {
  it('fails a town wall or door with nothing above it, and passes one under a roof', () => {
    const files = structuredClone(testCampaignFiles('ishetar'));
    const town = files['maps/ishetar-town.json'] as { rows: string[] };
    const ok = compileCampaign('ishetar', files, files['art/catalog.json']);
    expect(ok.errors).toEqual([]);
    // a plank wall `J` at (30,0), the top row, has nothing above it
    town.rows[0] = `${town.rows[0].slice(0, 30)}J${town.rows[0].slice(31)}`;
    const r = compileCampaign('ishetar', files, files['art/catalog.json']);
    expect(r.errors.join('\n')).toContain('floating wall: "plank" at 30,0');
  });
});
