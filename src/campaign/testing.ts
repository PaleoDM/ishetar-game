/**
 * TEST HELPERS: compile a campaign folder synchronously and make it the active campaign.
 * For tests only (Vitest). The slice campaign (content/slice) is the frozen test campaign: its
 * values are the prototype's, plus building-block test content (docs/PORTING.md §5.4).
 */
import { compileCampaign, type CampaignFiles } from './compile';
import { campaign, hasActiveCampaign, setActiveCampaign } from './index';
import type { Campaign, RulesTuning } from './types';

const eagerFiles = import.meta.glob<unknown>('/content/**/*.json', { eager: true, import: 'default' });
const cache = new Map<string, Campaign>();

/** Files of one campaign folder, keyed by path inside the folder. */
export function testCampaignFiles(id: string): CampaignFiles {
  const out: CampaignFiles = {};
  const prefix = `/content/${id}/`;
  for (const [path, value] of Object.entries(eagerFiles)) if (path.startsWith(prefix)) out[path.slice(prefix.length)] = value;
  return out;
}

/** Compile a campaign folder, throwing with every error if it doesn't compile. Fresh copy each call. */
export function compileTestCampaign(id: string): Campaign {
  const files = testCampaignFiles(id);
  if (!Object.keys(files).length) throw new Error(`no campaign folder content/${id}/`);
  const pack = (files['campaign.json'] as { artPack?: string } | undefined)?.artPack ?? id;
  const catalog = pack === id ? files['art/catalog.json'] : testCampaignFiles(pack)['art/catalog.json'];
  const r = compileCampaign(id, files, catalog);
  if (!r.campaign) throw new Error(`campaign "${id}" does not compile:\n  ${r.errors.join('\n  ')}`);
  return r.campaign;
}

/** Make campaign `id` active (compiled once per test file, then reused). Returns it. */
export function useTestCampaign(id: string): Campaign {
  let c = cache.get(id);
  if (!c) {
    c = compileTestCampaign(id);
    cache.set(id, c);
  }
  setActiveCampaign(c);
  return c;
}

/** The slice test campaign, active. Call at the top of rules/testkit.ts. */
export const useSliceCampaign = (): Campaign => useTestCampaign('slice');

/** Run `fn` with another campaign active, then restore the previous one. */
export function withCampaign<T>(c: Campaign, fn: () => T): T {
  const prev = hasActiveCampaign() ? campaign() : null;
  setActiveCampaign(c);
  try {
    return fn();
  } finally {
    if (prev) setActiveCampaign(prev);
  }
}

/** A copy of the active campaign with some tuning overridden (deep-merged one level), made active. */
export function withTuning(patch: { [K in keyof RulesTuning]?: Partial<RulesTuning[K]> }): Campaign {
  const base = campaign();
  const tuning = { ...base.tuning } as RulesTuning;
  for (const [k, v] of Object.entries(patch)) {
    const key = k as keyof RulesTuning;
    const cur = tuning[key];
    (tuning as unknown as Record<string, unknown>)[key] = typeof cur === 'object' && cur !== null ? { ...cur, ...(v as object) } : v;
  }
  const c: Campaign = { ...base, tuning };
  setActiveCampaign(c);
  return c;
}
