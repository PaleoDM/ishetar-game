/**
 * `setHeroArt` (docs/architecture.md §10, story actions): a story event changes the art id a hero wears, as pure data.
 * Proved on Ishetar's own pair: Azrael and his winged set (`azrael-winged`, the Wings of Dawn art), which no event
 * switches to yet.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { mapKey, setArtCatalog, unitArt } from './art';
import { resolveLine } from './story/lines';
import { StoryRunner, type StoryHost } from './story/runner';
import { SAVE_FORMAT, loadSave, slotKey, writeSave, type SaveStorage } from './save';
import { heroArtId, newGameSession, replaceSession, session } from './session';
import { hudMember } from './party';

let c: Campaign;
const memory = (): SaveStorage & { map: Map<string, string> } => {
  const map = new Map<string, string>();
  return { map, getItem: (k) => map.get(k) ?? null, setItem: (k, v) => void map.set(k, v) };
};
const host = (): StoryHost => ({ say: async () => undefined, ask: async () => 0, wait: async () => undefined, refresh: () => undefined, illustration: async () => undefined, field: {} as StoryHost['field'] });

beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign ?? ({ ...r.building!, manifest: { ...r.building!.manifest, start: r.building!.manifest.start!, defeatSpot: r.building!.manifest.defeatSpot! } } as Campaign);
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files['art/catalog.json']));
});

describe('setHeroArt', () => {
  it('switches a hero to another art id everywhere art is looked up, and leaves the others alone', async () => {
    replaceSession(newGameSession(c));
    expect(heroArtId('azrael')).toBe('azrael');
    expect(mapKey(unitArt('hero', 'azrael'))).toBe('map-azrael');
    await new StoryRunner(host()).runActions([{ do: 'setHeroArt', hero: 'azrael', art: 'azrael-winged' }], 0);
    expect(session.heroArt).toEqual({ azrael: 'azrael-winged' });
    expect(heroArtId('azrael')).toBe('azrael-winged');
    expect(mapKey(unitArt('hero', 'azrael'))).toBe('map-azrael-winged'); // the field walker and the battle map sprite
    expect(hudMember(session.party.find((h) => h.id === 'azrael')!).portraitKey).toBe('face-azrael'); // the winged art shares his face for now
    expect(heroArtId('lyra')).toBe('lyra');
    expect(resolveLine({ speaker: 'azrael', text: 'Hi' }).speaker).toBe('Azrael');
  });

  it('is saved, and an older save without it loads with nobody changed', () => {
    replaceSession(newGameSession(c));
    session.heroArt = { azrael: 'azrael-winged' };
    const st = memory();
    writeSave(st, session, c, 1);
    const r = loadSave(st, c, 1);
    expect(r.ok && r.session.heroArt).toEqual({ azrael: 'azrael-winged' });
    // a format-3 file (before heroArt existed) is migrated forward
    const file = JSON.parse(st.getItem(slotKey('ishetar', 1))!);
    file.format = 3;
    delete file.session.heroArt;
    st.setItem(slotKey('ishetar', 1), JSON.stringify(file));
    const old = loadSave(st, c, 1);
    expect(old.ok && old.session.heroArt).toEqual({});
    expect(SAVE_FORMAT).toBeGreaterThanOrEqual(5);
    // an override for a hero the content no longer has is dropped with a repair note
    file.format = SAVE_FORMAT;
    file.session.heroArt = { azrael: 'azrael-winged', ghost: 'x' };
    st.setItem(slotKey('ishetar', 1), JSON.stringify(file));
    const fixed = loadSave(st, c, 1);
    expect(fixed.ok && fixed.session.heroArt).toEqual({ azrael: 'azrael-winged' });
    expect(fixed.ok && fixed.repairs.some((m) => m.includes('ghost'))).toBe(true);
  });

  it('is checked at compile time: the hero and the art must exist, and the art needs map, battle and face sprites', () => {
    const files = testCampaignFiles('ishetar');
    const bad = (act: unknown) =>
      compileCampaign('ishetar', { ...files, 'events/zz-test.json': [{ id: 'zz-test', trigger: { on: 'newGame' }, actions: [act] }] }, files['art/catalog.json']).errors.join('\n');
    expect(bad({ do: 'setHeroArt', hero: 'nobody', art: 'azrael' })).toContain('nobody');
    expect(bad({ do: 'setHeroArt', hero: 'azrael', art: 'no-such-art' })).toContain('no-such-art');
    expect(bad({ do: 'setHeroArt', hero: 'azrael', art: 'rowena' })).toContain('has no battle sprite'); // an NPC walker is map-only
    expect(bad({ do: 'setHeroArt', hero: 'azrael', art: 'azrael-winged' })).toBe('');
  });
});

describe('placeholder art by part', () => {
  it('true means every sprite the character has; a list means just those parts', async () => {
    const { placeholderParts } = await import('./art');
    const all = { map: 'a', battle: 'b', face: 'c', portrait: 'd', body: { x: 0, y: 0, top: 0 } };
    expect(placeholderParts({ ...all, placeholder: true })).toEqual(['map', 'battle', 'face', 'portrait']);
    expect(placeholderParts({ ...all, placeholder: ['battle', 'face'] })).toEqual(['battle', 'face']);
    expect(placeholderParts({ map: 'a', body: all.body, placeholder: true })).toEqual(['map']);
    expect(placeholderParts({ ...all })).toEqual([]);
    // the approved heroes' map art is final in Ishetar's catalog; Vicas (a draft) is still a stand-in all over
    const { characterArt } = await import('./art');
    expect(placeholderParts(characterArt('lyra'))).toEqual(['face']); // the approved portraits (Q-21) and attack-scene sprites (D-126, D-137) are wired
    expect(placeholderParts(characterArt('azrael-winged'))).not.toContain('map');
    expect(placeholderParts(characterArt('vicas'))).toEqual(['face']); // Vicas's and Thump's map art (D-121, D-122) and attack-scene sprites are wired too
  });
});
