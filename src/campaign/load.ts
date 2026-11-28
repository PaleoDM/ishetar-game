/**
 * THE CAMPAIGN LOADER: the one place in src/ that reaches into content/ (by glob, by id).
 * The engine calls loadCampaign(id) at boot; scripts/validate-content reads the same folders with
 * Node's fs and runs the same compiler. Every campaign folder is bundled lazily: only the one
 * being played is fetched.
 */
import { compileCampaign, type CampaignFiles, type CompileResult } from './compile';
import type { ArtCatalog } from './schema';
import { ArtCatalogSchema } from './schema';

const lazyFiles = import.meta.glob<unknown>('/content/**/*.json', { import: 'default' });

/** Split '/content/<id>/<rest>' into [id, rest]. */
function splitPath(path: string): [string, string] | null {
  const m = /^\/content\/([^/]+)\/(.+)$/.exec(path);
  return m ? [m[1], m[2]] : null;
}

/** Campaign folder ids that have a campaign.json. */
export function campaignIds(): string[] {
  return Object.keys(lazyFiles)
    .map(splitPath)
    .filter((p): p is [string, string] => !!p && p[1] === 'campaign.json')
    .map((p) => p[0])
    .sort();
}

async function folderFiles(id: string): Promise<CampaignFiles> {
  const out: CampaignFiles = {};
  await Promise.all(
    Object.entries(lazyFiles).map(async ([path, load]) => {
      const p = splitPath(path);
      if (p && p[0] === id) out[p[1]] = await load();
    }),
  );
  return out;
}

export interface LoadedCampaign extends CompileResult {
  catalog: ArtCatalog | null;
}

/** Load, validate and compile campaign `id`. Its art pack's catalog comes from content/<artPack>/art/. */
export async function loadCampaign(id: string): Promise<LoadedCampaign> {
  if (!campaignIds().includes(id)) return { campaign: null, status: null, catalog: null, errors: [`no campaign folder "content/${id}/" with a campaign.json`], warnings: [] };
  const files = await folderFiles(id);
  const pack = (files['campaign.json'] as { artPack?: unknown } | undefined)?.artPack;
  const packId = typeof pack === 'string' ? pack : id;
  const packFiles = packId === id ? files : await folderFiles(packId);
  const catalogRaw = packFiles['art/catalog.json'];
  const result = compileCampaign(id, files, catalogRaw ?? { missing: `content/${packId}/art/catalog.json` });
  const parsed = ArtCatalogSchema.safeParse(catalogRaw);
  return { ...result, catalog: parsed.success ? parsed.data : null };
}
