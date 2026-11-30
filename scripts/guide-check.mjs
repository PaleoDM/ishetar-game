// The Combat Guide's staleness gate and tools (docs/architecture.md, "The Combat Guide").
//   node scripts/guide-check.mjs [campaign]            check: fail when the data under a stamped page moved (verify runs this)
//   node scripts/guide-check.mjs [campaign] stamp <page|heroes|all>   re-stamp after the page was reviewed (npm run guide:stamp -- <page>)
//   node scripts/guide-check.mjs [campaign] draft      write the review draft to planning/story/combat-guide-draft.md (the first draft is archived in ../Archive/planning-history-2026-11-29/story/)
// A general page's stamp is the fingerprint of the data paths it cites (its `watch` list, its {tokens}, its @data tables and its
// `pending` paths); the hero pages' stamp covers the heroes, their abilities, conditions, zones and the guide's trait and role lines.
// A page with no stamp has never been reviewed and fails the check. A page's `pending` paths are data it was written ahead of: the
// check lists them while they are missing and fails once one arrives, so the page is re-read and the path leaves the list.
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join, relative, sep } from 'node:path';
import { runnerImport } from 'vite';

const root = process.cwd();
const args = process.argv.slice(2);
const campaignId = args[0] && !['stamp', 'draft', 'check'].includes(args[0]) ? args.shift() : 'ishetar';
const cmd = args.shift() ?? 'check';

const { module: compiler } = await runnerImport(join(root, 'src/campaign/compile.ts'), { configFile: false, logLevel: 'error' });
const { module: guide } = await runnerImport(join(root, 'src/engine/guide.ts'), { configFile: false, logLevel: 'error' });
const { module: draft } = await runnerImport(join(root, 'src/engine/guideDraft.ts'), { configFile: false, logLevel: 'error' });

const walk = (dir) => readdirSync(dir).flatMap((n) => { const p = join(dir, n); return statSync(p).isDirectory() ? walk(p) : [p]; });
const readFolder = (id) => {
  const dir = join(root, 'content', id);
  const files = {};
  for (const p of walk(dir)) {
    const rel = relative(dir, p).split(sep).join('/');
    if (rel.endsWith('.json')) files[rel] = JSON.parse(readFileSync(p, 'utf8'));
  }
  return files;
};
const files = readFolder(campaignId);
const pack = files['campaign.json'].artPack ?? campaignId;
const packFiles = pack === campaignId ? files : readFolder(pack);
const r = compiler.compileCampaign(campaignId, files, packFiles['art/catalog.json']);
if (!r.campaign) {
  console.error(`guide: ${campaignId} does not compile:\n  ${r.errors.slice(0, 5).join('\n  ')}`);
  process.exit(1);
}
const c = r.campaign;
if (!c.guide) {
  console.log(`guide: ${campaignId} has no guide.json (nothing to check)`);
  process.exit(0);
}
const guidePath = join(root, 'content', campaignId, 'guide.json');

if (cmd === 'draft') {
  const out = join(root, '..', 'planning', 'story', 'combat-guide-draft.md');
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, draft.guideDraft(c));
  console.log(`guide: wrote ${relative(join(root, '..'), out)}`);
  process.exit(0);
}

// Every page must render (a stale token path throws here).
let rendered = 0;
try {
  rendered = guide.generalSections(c).length + guide.heroSections(c).length;
} catch (e) {
  console.error(`guide: a page does not render: ${e.message}`);
  process.exit(1);
}

const now = new Map(c.guide.general.map((p) => [p.id, guide.pageFingerprint(p, c)]));
now.set('heroes', guide.heroFingerprint(c));
const stamped = new Map(c.guide.general.map((p) => [p.id, p.stamp]));
stamped.set('heroes', c.guide.heroStamp);

if (cmd === 'stamp') {
  const which = args.shift();
  if (!which) { console.error('guide: name a page (' + [...now.keys()].join(', ') + ') or "all"'); process.exit(1); }
  const raw = JSON.parse(readFileSync(guidePath, 'utf8'));
  const names = which === 'all' ? [...now.keys()] : [which];
  for (const n of names) {
    if (!now.has(n)) { console.error(`guide: no page "${n}" (pages: ${[...now.keys()].join(', ')})`); process.exit(1); }
    if (n === 'heroes') raw.heroStamp = now.get(n);
    else raw.general.find((p) => p.id === n).stamp = now.get(n);
    console.log(`guide: stamped ${n} ${now.get(n)}`);
  }
  writeFileSync(guidePath, `${JSON.stringify(raw, null, 2)}\n`);
  process.exit(0);
}

const bad = [];
for (const id of guide.missingRoles(c)) bad.push(`hero page "${id}" has no role line: add one to guide.json "roles", then run  npm run guide:stamp -- heroes`);
for (const p of c.guide.general) {
  for (const path of guide.arrivedPending(p, c)) bad.push(`page "${p.id}": "${path}" is in the data now. Re-read the page, take the path out of its "pending" list, then run  npm run guide:stamp -- ${p.id}`);
  const waiting = guide.waitingPending(p, c);
  if (waiting.length) console.log(`guide: page "${p.id}" is waiting for ${waiting.length} data path${waiting.length === 1 ? '' : 's'} (its lines that cite them are left out): ${waiting.join(', ')}`);
}
for (const [id, fp] of now) {
  const was = stamped.get(id);
  const page = c.guide.general.find((p) => p.id === id);
  const what = id === 'heroes' ? 'the heroes, their abilities, conditions and zones' : `the data it cites (${guide.pageWatched(page).join(', ')})`;
  if (!was) bad.push(`page "${id}" has never been stamped: review it, then run  npm run guide:stamp -- ${id}`);
  else if (was !== fp) bad.push(`page "${id}" is stale: ${what} changed since it was stamped (${was}, now ${fp}). Re-read the page, then run  npm run guide:stamp -- ${id}`);
}
if (bad.length) {
  console.error(`guide: ${bad.length} page${bad.length === 1 ? '' : 's'} need a review`);
  for (const b of bad) console.error(`  ${b}`);
  process.exit(1);
}
console.log(`guide: ok, ${rendered} sections render and ${now.size} stamps are current`);
