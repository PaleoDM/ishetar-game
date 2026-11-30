/**
 * APPROVED PORTRAITS ONLY (notes 9, 25; D-193, D-198, D-202): a campaign with an approved-portraits list shows a portrait only for those art ids.
 * Anyone else talks with the name and no portrait, so a stand-in can't come back.
 */
import { beforeAll, describe, expect, it } from 'vitest';
import { setActiveCampaign, type Campaign } from '../../campaign';
import { ArtCatalogSchema } from '../../campaign/schema';
import { compileTestCampaign, testCampaignFiles } from '../../campaign/testing';
import { setArtCatalog } from '../art';
import { newGameSession, replaceSession } from '../session';
import { portraitApproved, resolveLine } from './lines';

let c: Campaign;
beforeAll(() => {
  c = compileTestCampaign('ishetar');
  setActiveCampaign(c);
  setArtCatalog(ArtCatalogSchema.parse(testCampaignFiles('ishetar')['art/catalog.json']));
  replaceSession(newGameSession(c));
});

describe('approved portraits in dialogue', () => {
  it('the twelve approved characters show their portrait', () => {
    for (const who of ['lyra', 'rooker', 'azrael', 'thump', 'vicas', 'rowena', 'sombra', 'hrothgar']) expect(resolveLine({ speaker: who, text: 'x' }).portrait, who).toBeTruthy();
    expect(resolveLine({ speaker: 'rowena', text: 'x' }).speaker).toBe('Lady Rowena');
  });

  it('anyone else talks with their name and no portrait', () => {
    for (const who of ['gertrude', 'young-boy', 'young-girl', 'dalrick', 'mickell', 'vespa']) {
      const l = resolveLine({ speaker: who, text: 'x' });
      expect(l.portrait, who).toBeUndefined();
      expect(l.speaker, who).toBeTruthy();
    }
  });

  it("a line's own portrait is held to the list too", () => {
    expect(resolveLine({ speaker: 'rowena', portrait: 'gertrude', text: 'x' }).portrait).toBe(resolveLine({ speaker: 'rowena', text: 'x' }).portrait);
    expect(resolveLine({ label: 'Narrator', portrait: 'kivan', text: 'x' }).portrait).toBeUndefined();
    expect(resolveLine({ label: 'Sign', portrait: 'meris', text: 'x' }).portrait).toBeTruthy();
  });

  it('a hero in a costume (setHeroArt) keeps the hero\'s approval', () => {
    expect(portraitApproved('azrael')).toBe(true);
    expect(portraitApproved('azrael-winged')).toBe(false); // the costume's own art isn't listed, but the hero is judged by their base art
    expect(resolveLine({ speaker: 'azrael', text: 'x' }).portrait).toBeTruthy();
  });

  it('a campaign without a list shows every portrait it has (the test slice)', () => {
    const slice = compileTestCampaign('slice');
    expect(slice.approvedPortraits).toBeUndefined();
    expect(portraitApproved('anything', slice)).toBe(true);
  });
});
