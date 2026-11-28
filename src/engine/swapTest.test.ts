/**
 * THE SWAP TEST AS A TEST (D-006, docs/architecture.md §1): engine code never imports a content
 * folder and never names a content id. Content ids come from the slice and ishetar campaigns.
 */
import { describe, expect, it } from 'vitest';
import { testCampaignFiles, useTestCampaign } from '../campaign/testing';

const sources = import.meta.glob<string>('/src/**/*.ts', { query: '?raw', import: 'default', eager: true });
const LOADERS = new Set(['/src/campaign/load.ts', '/src/campaign/testing.ts', '/src/engine/artPack.ts', '/src/audio/soundFiles.ts']);
const isTest = (p: string) => p.endsWith('.test.ts') || p.endsWith('/testkit.ts') || p.endsWith('/testing.ts');
const stripComments = (src: string) => src.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:'"`])\/\/.*$/gm, '$1');

describe('the swap test', () => {
  it('nothing under src/ reaches into content/ except the loaders', () => {
    expect(Object.keys(sources).length).toBeGreaterThan(40);
    const offenders = Object.entries(sources)
      .filter(([p]) => !LOADERS.has(p) && !isTest(p))
      .filter(([, src]) => /from\s+['"][^'"]*content\/|import\.meta\.glob[^)]*content\//.test(stripComments(src)))
      .map(([p]) => p);
    expect(offenders).toEqual([]);
  });

  it('no engine code names a campaign content id', () => {
    const c = useTestCampaign('slice');
    const ids = [
      ...Object.keys(c.heroes),
      ...Object.keys(c.monsters),
      ...Object.keys(c.maps),
      ...Object.keys(c.encounters),
      ...Object.keys(c.npcs),
      ...Object.keys(c.items),
      ...Object.keys(c.dialogue),
      ...c.events.map((e) => e.id),
      ...Object.keys(c.abilities),
    ];
    expect(testCampaignFiles('ishetar')['campaign.json']).toBeDefined();
    const hits: string[] = [];
    for (const [p, src] of Object.entries(sources)) {
      if (isTest(p) || LOADERS.has(p)) continue;
      const code = stripComments(src);
      for (const id of ids) if (new RegExp(`['"\`]${id}['"\`]`).test(code)) hits.push(`${p}: "${id}"`);
    }
    expect(hits).toEqual([]);
  });
});
