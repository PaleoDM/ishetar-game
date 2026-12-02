/** The companion panel's first draw (D-063): the party provider hands every hero's XP maximum from the start, so no card reads a wrong one. */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, xpToNext, type Campaign } from '../campaign';
import { compileCampaign } from '../campaign/compile';
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles } from '../campaign/testing';
import { setArtCatalog } from './art';
import { xpMaxOf } from '../hud/xpbar';
import { hudMember } from './party';
import { newGameSession, partyMembers, replaceSession } from './session';

let c: Campaign;
beforeAll(() => {
  const files = testCampaignFiles('ishetar');
  const r = compileCampaign('ishetar', files, files['art/catalog.json']);
  expect(r.errors).toEqual([]);
  c = r.campaign ?? ({ ...r.building!, manifest: { ...r.building!.manifest, start: r.building!.manifest.start!, defeatSpot: r.building!.manifest.defeatSpot! } } as Campaign);
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(files['art/catalog.json']));
});

describe('the party card on a new game', () => {
  it('publishes the level-1 maximum of 50 for every hero on the very first read, and the card measures against it', () => {
    replaceSession(newGameSession(c));
    const members = partyMembers().map(hudMember);
    expect(members.length).toBeGreaterThan(0);
    for (const m of members) {
      expect(m.level, m.id).toBe(1);
      expect(m.xp, m.id).toBe(0);
      expect(m.xpMax, m.id).toBe(50);
      expect(xpMaxOf(m, xpToNext), m.id).toBe(50);
      expect(xpMaxOf({ level: m.level }, xpToNext), m.id).toBe(50); // even a card published without it
    }
  });
});
