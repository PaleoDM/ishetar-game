/** The `ending` story action and the manifest's credits (D-132): the runner hands the end to the host and stops; the schema takes both. */
import { describe, expect, it } from 'vitest';
import { ActionSchema, ManifestSchema } from '../campaign/schema';
import { creditLines } from './credits';
import { newGameSession, replaceSession } from './session';
import { StoryRunner, type StoryHost } from './story/runner';
import { useTestEngine } from './testing';

describe('the ending', () => {
  it('is a story action with no arguments, and it ends the event it is in', async () => {
    useTestEngine();
    replaceSession(newGameSession(undefined as never));
    expect(ActionSchema.safeParse({ do: 'ending' }).success).toBe(true);
    expect(ActionSchema.safeParse({ do: 'ending', id: 'x' }).success).toBe(false);
    const log: string[] = [];
    const host: StoryHost = {
      say: async () => void log.push('say'),
      ask: async () => 0,
      wait: async () => undefined,
      refresh: () => undefined,
      illustration: async () => undefined,
      ending: async () => void log.push('ending'),
    };
    const out = await new StoryRunner(host).runActions([{ do: 'ending' }, { do: 'say', lines: [{ text: 'never' }] }], 0);
    expect(out).toBe('stop');
    expect(log).toEqual(['ending']);
    // a headless host with no ending still stops cleanly
    const { ending: _drop, ...bare } = host;
    expect(await new StoryRunner(bare).runActions([{ do: 'ending' }], 0)).toBe('stop');
  });

  it('the manifest takes optional credit blocks, and they roll as headings, lines and gaps', () => {
    const base = { id: 'x', name: 'X', formatVersion: 1, artPack: 'x', levelCap: 10, partySize: 5, guestSeats: 1, start: { map: 'm', spot: 's', party: [{ hero: 'h', level: 1 }] }, defeatSpot: { map: 'm', spot: 's' } };
    expect(ManifestSchema.safeParse(base).success).toBe(true);
    const credits = [{ heading: 'A', lines: ['one', 'two'] }, { lines: ['three'] }];
    const r = ManifestSchema.safeParse({ ...base, credits });
    expect(r.success).toBe(true);
    expect(ManifestSchema.safeParse({ ...base, credits: [{ lines: [] }] }).success).toBe(false);
    expect(creditLines(credits)).toEqual([
      { text: 'A', heading: true }, { text: 'one', heading: false }, { text: 'two', heading: false },
      { text: '', heading: false }, { text: '', heading: false }, { text: 'three', heading: false },
    ]);
    expect(creditLines(undefined)).toEqual([]);
  });
});
