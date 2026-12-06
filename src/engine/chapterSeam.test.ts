/**
 * THE CHAPTER SEAM (D-268, D-303, D-381): chapters in a save, the two cards, and the kept saves.
 * `qa/saves/` holds a real save file from each published point (see qa/saves/README.md); every one must still load and lead somewhere sensible.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { compileCampaign } from '../campaign/compile';
import { compileTestCampaign, testCampaignFiles, useTestCampaign } from '../campaign/testing';
import { ArtCatalogSchema } from '../campaign/schema';
import type { Campaign } from '../campaign';
import { setArtCatalog } from './art';
import { SAVE_FORMAT, buildSaveFile, chapterLabel, loadSave, parseSaveFile, sanitizeSession, slotKey, writeSave, type SaveStorage } from './save';
import { newGameSession, replaceSession, session, type Session } from './session';
import { checkpointSession, findCheckpoint } from './devCheckpoints';
import { StoryRunner, findEvent, type StoryHost } from './story/runner';

let c: Campaign;
const log: string[] = [];

const host = (): StoryHost => ({
  say: async (lines) => void log.push(...lines.map((l) => `say ${l.text}`)),
  ask: async () => 0,
  wait: async () => undefined,
  refresh: () => undefined,
  illustration: async (id) => void log.push(`illustration ${id}`),
  chapterCard: async (card) => void log.push(`card ${card.title} / Level Cap: ${card.levelCap}`),
  field: {
    moveEntity: async () => undefined,
    faceEntity: () => undefined,
    warp: async (map) => void log.push(`warp ${map}`),
    startBattle: () => undefined,
    save: async () => undefined,
    openService: async () => undefined,
  },
});

const memory = (): SaveStorage & { map: Map<string, string> } => {
  const map = new Map<string, string>();
  return { map, getItem: (k) => map.get(k) ?? null, setItem: (k, v) => void map.set(k, v) };
};

beforeAll(() => {
  c = useTestCampaign('ishetar');
  setArtCatalog(ArtCatalogSchema.parse(testCampaignFiles(c.manifest.artPack)['art/catalog.json']));
});

const keptModules = import.meta.glob<Record<string, unknown>>('../../qa/saves/*.json', { eager: true, import: 'default' });
const keptByName = new Map(Object.entries(keptModules).map(([path, file]) => [path.slice(path.lastIndexOf('/') + 1), file]));
const keptFiles = [...keptByName.keys()].sort();
/** A fresh copy of a kept save, so a test may change it. */
const kept = (name: string): Record<string, unknown> => structuredClone(keptByName.get(name)!);

describe('the chapters in the content', () => {
  it('Ishetar has three chapters with the locked level caps (D-275, D-303)', () => {
    expect(c.manifest.chapters).toEqual([
      { label: 'Chapter 1', title: 'CHAPTER 1', levelCap: 4 },
      { label: 'Chapter 2', title: 'CHAPTER 2', levelCap: 5 },
      { label: 'Chapter 3', title: 'CHAPTER 3', levelCap: 6 },
    ]);
  });

  it('chapterLabel names the chapter the party is in, and is null for a campaign without chapters', () => {
    const s = newGameSession(c);
    expect(chapterLabel(c, s)).toBe('Chapter 1');
    expect(chapterLabel(c, { ...s, chapter: 2 })).toBe('Chapter 2');
    expect(chapterLabel(c, { ...s, chapter: 3 })).toBe('Chapter 3');
    expect(chapterLabel(c, { ...s, chapter: 9 })).toBe('Chapter 3'); // clamped
    expect(chapterLabel(compileTestCampaign('slice'), s)).toBeNull();
  });

  it('the save card carries the label', () => {
    const s = { ...newGameSession(c), chapter: 2 };
    expect(buildSaveFile(s, c, '2026-12-03T09:00:00.000Z').summary.chapter).toBe('Chapter 2');
  });

  it('a chapter card or condition for a chapter the manifest lacks fails to compile', () => {
    const files = testCampaignFiles('ishetar');
    const bad = (extra: unknown) => compileCampaign('ishetar', { ...files, 'events/zz-test.json': [extra] }, files['art/catalog.json']).errors.join('\n');
    expect(bad({ id: 'zz-test', trigger: { on: 'newGame' }, actions: [{ do: 'chapterCard', chapter: 4 }] })).toContain('chapter 4 is not in the manifest');
    expect(bad({ id: 'zz-test', trigger: { on: 'newGame' }, when: { chapterAtLeast: 4 }, actions: [{ do: 'wait', ms: 10 }] })).toContain('chapterAtLeast 4');
    expect(bad({ id: 'zz-test', trigger: { on: 'load' }, when: { chapterAtLeast: 2 }, actions: [{ do: 'chapterCard', chapter: 2 }] })).toBe('');
  });
});

describe('the Chapter 1 card (D-303)', () => {
  it('plays after Miss Tibbets\'s opening narration and before town', async () => {
    log.length = 0;
    replaceSession(newGameSession(c));
    expect(await new StoryRunner(host()).fire({ on: 'newGame' })).toBe(true);
    expect(log).toEqual(['illustration c1-opening', 'card CHAPTER 1 / Level Cap: 4']);
    expect(session.chapter).toBe(1);
  });
});

describe('the Chapter 2 card (D-303, D-381)', () => {
  it('plays after the maple fight\'s victory scene, before Ishetar, and moves the party into Chapter 2', async () => {
    log.length = 0;
    replaceSession(checkpointSession(c, findCheckpoint(c, 'battle-maple')!));
    expect(session.chapter).toBe(1);
    expect(await new StoryRunner(host()).fire({ on: 'victory', encounter: 'maple-tree' })).toBe(true);
    expect(log).toEqual(['warp ishetar-town', 'card CHAPTER 2 / Level Cap: 5']);
    expect(session.chapter).toBe(2);
    expect(session.flags.ch1_done).toBe(true);
    // played once: a later load of this save does not play it again
    expect(findEvent({ on: 'load' })).toBeNull();
  });

  it('an end-of-Chapter-1 save plays the card once when it loads, then carries on in Ishetar (D-381)', async () => {
    const st = memory();
    const file = kept('v5-2026-12-03-end-of-chapter-1.json');
    st.setItem(slotKey('ishetar', 1), JSON.stringify(file));
    const r = loadSave(st, c, 1);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.repairs).toEqual([]);
    replaceSession(r.session);
    expect(session.chapter).toBe(1); // the migration leaves it in Chapter 1
    expect(session.position.map).toBe('ishetar-town');

    log.length = 0;
    expect(await new StoryRunner(host()).fire({ on: 'load' })).toBe(true);
    expect(log).toEqual(['card CHAPTER 2 / Level Cap: 5']);
    expect(session.chapter).toBe(2);
    expect(session.position.map).toBe('ishetar-town'); // the party stays where it was
    expect(session.party.map((h) => h.level)).toEqual([4, 4, 4, 4, 4]); // as it was

    // saved in Chapter 2, loaded again: no card
    writeSave(st, session, c, 2);
    const again = loadSave(st, c, 2);
    expect(again.ok && again.session.chapter).toBe(2);
    expect(again.ok && chapterLabel(c, again.session)).toBe('Chapter 2');
    expect(findEvent({ on: 'load' }, again.ok ? again.session : undefined)).toBeNull();
  });

  it('a save from before the maple does not play it on load', () => {
    for (const name of ['v5-2026-12-03-new-game.json', 'v5-2026-12-03-before-the-maple.json']) {
      const r = parseSaveFile(kept(name), 'ishetar');
      expect(r.ok).toBe('raw');
      if (r.ok !== 'raw') return;
      expect(findEvent({ on: 'load' }, sanitizeSession(r.file.session, c).session), name).toBeNull();
    }
  });
});

describe('the Chapter 3 card (D-409)', () => {
  const loaded = (name: string) => {
    const st = memory();
    st.setItem(slotKey('ishetar', 1), JSON.stringify(kept(name)));
    const r = loadSave(st, c, 1);
    expect(r.ok, name).toBe(true);
    if (!r.ok) throw new Error('did not load');
    expect(r.repairs, name).toEqual([]);
    replaceSession(r.session);
    return st;
  };

  it('an end-of-Chapter-2 save plays the card once when it loads, then carries on in Ishetar without Sprigg', async () => {
    const st = loaded('v6-2026-12-06-end-of-chapter-2.json');
    expect(session.chapter).toBe(2);
    expect(session.guest).toBeNull();
    log.length = 0;
    expect(await new StoryRunner(host()).fire({ on: 'load' })).toBe(true);
    expect(log).toEqual(['card CHAPTER 3 / Level Cap: 6']);
    expect(session.chapter).toBe(3);
    expect(session.position.map).toBe('ishetar-town');
    expect(session.party.map((h) => h.level)).toEqual([5, 5, 5, 5, 5]);
    writeSave(st, session, c, 2);
    const again = loadSave(st, c, 2);
    expect(again.ok && chapterLabel(c, again.session)).toBe('Chapter 3');
    expect(findEvent({ on: 'load' }, again.ok ? again.session : undefined)).toBeNull(); // played once
  });

  it('a save made in the village before Sprigg\'s fast travel lands in Ishetar, Sprigg gone, with the card', async () => {
    loaded('v6-2026-12-06-village-before-fast-travel.json');
    expect(session.position.map).toBe('vegepygmy-village');
    expect(session.guest?.id).toBe('sprigg');
    log.length = 0;
    expect(await new StoryRunner(host()).fire({ on: 'load' })).toBe(true);
    expect(log).toEqual(['warp ishetar-town', 'card CHAPTER 3 / Level Cap: 6']);
    expect(session.guest).toBeNull();
    expect(session.flags.guest_sprigg_left).toBe(true);
    expect(session.chapter).toBe(3);
  });

  it('a Chapter 2 save before the release plays no card on load', () => {
    for (const name of ['v6-2026-12-04-sprigg-in-party.json']) {
      loaded(name);
      expect(findEvent({ on: 'load' })?.id ?? 'none', name).not.toMatch(/^c3-/);
    }
  });

  it('Sprigg\'s farewell, on Yes, ends with the Chapter 3 card in Ishetar', async () => {
    loaded('v6-2026-12-06-village-before-fast-travel.json');
    log.length = 0;
    const ran = await new StoryRunner(host()).fire({ on: 'interact', map: 'vegepygmy-village', entity: 'sprigg' });
    expect(ran).toBe(true);
    expect(log.slice(-2)).toEqual(['warp ishetar-town', 'card CHAPTER 3 / Level Cap: 6']);
    expect(session.chapter).toBe(3);
  });
});

describe('save format 6 and the kept saves (D-268)', () => {
  it('migrates a format-5 save: it is a Chapter 1 save', () => {
    const f5 = kept('v5-2026-12-03-new-game.json');
    expect(f5.format).toBe(5);
    expect('chapter' in (f5.session as object)).toBe(false);
    const r = parseSaveFile(f5, 'ishetar');
    expect(r.ok).toBe('raw');
    if (r.ok === 'raw') {
      expect(r.file.format).toBe(SAVE_FORMAT);
      expect(r.file.session.chapter).toBe(1);
    }
  });

  it('clamps a chapter the campaign does not have, with a repair note', () => {
    for (const bad of [0, 7, -1, Number.NaN, 1.7]) {
      const { session: s } = sanitizeSession({ ...newGameSession(c), chapter: bad } as Session, c);
      expect(Number.isInteger(s.chapter) && s.chapter >= 1 && s.chapter <= 3).toBe(true);
    }
    expect(sanitizeSession({ ...newGameSession(c), chapter: 2 }, c).repairs).toEqual([]);
    const missing = { ...newGameSession(c) } as Partial<Session>;
    delete missing.chapter;
    expect(sanitizeSession(missing as Session, c).session.chapter).toBe(1);
  });

  it('every kept save loads with no repairs, into the same place and party it was saved in', () => {
    expect(keptFiles.length).toBeGreaterThanOrEqual(3);
    for (const name of keptFiles) {
      const file = kept(name);
      const st = memory();
      st.setItem(slotKey('ishetar', 1), JSON.stringify(file));
      const r = loadSave(st, c, 1);
      expect(r.ok, name).toBe(true);
      if (!r.ok) continue;
      expect(r.repairs, name).toEqual([]);
      const before = file.session as Session;
      expect(r.session.position, name).toEqual(before.position);
      expect(r.session.party.map((h) => [h.id, h.level]), name).toEqual(before.party.map((h) => [h.id, h.level]));
      expect(r.session.flags, name).toEqual(before.flags);
      expect(r.file.format, name).toBe(SAVE_FORMAT);
    }
  });

  it('the kept save with Sprigg in the party loads with him in the guest seat, in his gear (piece 7)', () => {
    const st = memory();
    st.setItem(slotKey('ishetar', 1), JSON.stringify(kept('v6-2026-12-04-sprigg-in-party.json')));
    const r = loadSave(st, c, 1);
    expect(r.ok && r.session.guest).toMatchObject({ id: 'sprigg', level: 4, hp: 25, gear: 'wardstone' });
    expect(r.ok && r.session.flags.guest_sprigg_joined).toBe(true);
  });
});

describe('old saves under the new stat tables (D-280, D-281, D-268)', () => {
  const hero = (r: ReturnType<typeof loadSave>, id: string) => {
    if (!r.ok) throw new Error('did not load');
    return r.session.party.find((h) => h.id === id)!;
  };
  const loaded = (edit: (s: Session) => void) => {
    const file = kept('v5-2026-12-03-end-of-chapter-1.json');
    edit(file.session as Session);
    const st = memory();
    st.setItem(slotKey('ishetar', 1), JSON.stringify(file));
    return loadSave(st, c, 1);
  };

  it('a kept level-4 party is re-derived: maxima from the new tables, full heroes stay full', () => {
    const r = loaded(() => undefined);
    expect(r.ok && r.repairs).toEqual([]);
    expect(['vicas', 'lyra', 'thump', 'azrael', 'rooker'].map((id) => hero(r, id).maxHp)).toEqual([34, 25, 25, 21, 19]);
    expect(['vicas', 'lyra', 'thump', 'azrael', 'rooker'].map((id) => hero(r, id).hp)).toEqual([34, 25, 25, 21, 19]);
    expect(['vicas', 'lyra', 'thump', 'azrael', 'rooker'].map((id) => hero(r, id).maxMana)).toEqual([8, 16, 16, 0, 16]);
  });

  it('a damaged hero is clamped to the new maximum but never healed', () => {
    const r = loaded((s) => {
      const by = (id: string) => s.party.find((h) => h.id === id)!;
      by('vicas').hp = 20; // damaged: stays 20
      by('lyra').hp = 25;
      by('lyra').mana = 3; // pool spent: stays 3
      by('thump').hp = 23; // one short of his old max (24): stays 23
      by('rooker').hp = 17; // exactly his old max, so he was full: now full at 19
      by('azrael').hp = 0;
      by('azrael').knockedOut = true; // knocked out stays down
    });
    expect(hero(r, 'vicas').hp).toBe(20);
    expect(hero(r, 'lyra').mana).toBe(3);
    expect(hero(r, 'thump').hp).toBe(23);
    expect(hero(r, 'rooker').hp).toBe(19);
    expect(hero(r, 'azrael')).toMatchObject({ hp: 0, knockedOut: true });
  });

  it('XP is kept within the cost of the next level, 250 at level 4', () => {
    const r = loaded((s) => (s.party[0].xp = 9999));
    expect(hero(r, s0(r)).xp).toBe(249);
  });
});
const s0 = (r: ReturnType<typeof loadSave>): string => (r.ok ? r.session.party[0].id : '');
