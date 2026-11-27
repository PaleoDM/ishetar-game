/** Engine test helpers: the slice campaign and its art catalog, active, and a fresh session. */
import { ArtCatalogSchema } from '../campaign/schema';
import { testCampaignFiles, useTestCampaign } from '../campaign/testing';
import type { Campaign } from '../campaign';
import { setArtCatalog } from './art';
import { newGameSession, replaceSession, session, type Session } from './session';

export function useTestEngine(id = 'slice'): { campaign: Campaign; session: Session } {
  const c = useTestCampaign(id);
  setArtCatalog(ArtCatalogSchema.parse(testCampaignFiles(c.manifest.artPack)['art/catalog.json']));
  replaceSession(newGameSession(c));
  return { campaign: c, session };
}
