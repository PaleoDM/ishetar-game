// Node-side helpers: read a campaign folder from content/ the way scripts/validate-content.mjs does.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

export const ROOT = fileURLToPath(new URL('../../', import.meta.url)); // the ishetar/ folder (path has spaces: no .pathname)
export const QA = join(ROOT, 'qa');

function walk(dir) {
  return readdirSync(dir).flatMap((name) => {
    const p = join(dir, name);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

/** Every .json file of content/<id>/ keyed by its path inside the folder (art/ images are skipped). */
export function readFolder(id) {
  const dir = join(ROOT, 'content', id);
  const files = {};
  for (const p of walk(dir)) {
    const rel = relative(dir, p).split(sep).join('/');
    if (rel.endsWith('.json')) files[rel] = JSON.parse(readFileSync(p, 'utf8'));
  }
  return files;
}

export const campaignExists = (id) => existsSync(join(ROOT, 'content', id, 'campaign.json'));

/** { files, catalog } for compileCampaign: the folder plus its art pack's catalog. */
export function readCampaign(id) {
  const files = readFolder(id);
  const pack = typeof files['campaign.json']?.artPack === 'string' ? files['campaign.json'].artPack : id;
  const packFiles = pack === id ? files : existsSync(join(ROOT, 'content', pack)) ? readFolder(pack) : {};
  return { files, catalog: packFiles['art/catalog.json'] ?? { missing: `content/${pack}/art/catalog.json` } };
}

/** Every campaign folder under content/ that has a campaign.json, sorted. */
export const campaignFolders = () =>
  readdirSync(join(ROOT, 'content')).filter((d) => statSync(join(ROOT, 'content', d)).isDirectory() && campaignExists(d)).sort();
