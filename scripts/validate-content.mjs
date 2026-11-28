// npm run validate-content [campaign-id]
// Checks every campaign folder under content/ (or just the one named) against the content
// schemas, and checks that every reference resolves (src/campaign/compile.ts). Exits 1 on any error.
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, sep } from 'node:path';
import { runnerImport } from 'vite';

const root = process.cwd();
const contentDir = join(root, 'content');
const only = process.argv[2];

const { module: compiler } = await runnerImport(join(root, 'src/campaign/compile.ts'), { configFile: false, logLevel: 'error' });

function walk(dir) {
  return readdirSync(dir).flatMap((name) => {
    const p = join(dir, name);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

function readFolder(id, parseErrors) {
  const dir = join(contentDir, id);
  const files = {};
  for (const p of walk(dir)) {
    const rel = relative(dir, p).split(sep).join('/');
    if (!rel.endsWith('.json')) {
      if (!rel.startsWith('art/') && !rel.startsWith('audio/files/') && !rel.endsWith('.DS_Store') && !rel.endsWith('/README.md')) parseErrors.push(`${rel}: not a .json file (content folders hold JSON; art packs live in art/)`);
      continue;
    }
    try {
      files[rel] = JSON.parse(readFileSync(p, 'utf8'));
    } catch (e) {
      parseErrors.push(`${rel}: invalid JSON (${e.message})`);
    }
  }
  return files;
}

const ids = readdirSync(contentDir).filter((d) => statSync(join(contentDir, d)).isDirectory() && (!only || d === only));
if (only && !ids.length) {
  console.error(`No campaign folder content/${only}/`);
  process.exit(1);
}

let failed = 0;
for (const id of ids.sort()) {
  const parseErrors = [];
  if (!existsSync(join(contentDir, id, 'campaign.json'))) {
    console.error(`✗ ${id}: no campaign.json`);
    failed++;
    continue;
  }
  const files = readFolder(id, parseErrors);
  const pack = typeof files['campaign.json']?.artPack === 'string' ? files['campaign.json'].artPack : id;
  const packFiles = pack === id ? files : existsSync(join(contentDir, pack)) ? readFolder(pack, []) : {};
  const result = compiler.compileCampaign(id, files, packFiles['art/catalog.json'] ?? { missing: `content/${pack}/art/catalog.json` });
  const errors = [...parseErrors, ...result.errors];
  // A sound-file music track names a file in audio/files/ (D-152): it must be there.
  const audioBank = (result.campaign ?? result.building)?.audio;
  for (const m of Object.values(audioBank?.music ?? {})) if (m.file && !existsSync(join(contentDir, id, 'audio', 'files', m.file))) errors.push(`audio/music/${m.id}.json file: "${m.file}" is not in audio/files/`);
  const n = Object.keys(files).length;
  if (errors.length) {
    failed++;
    console.error(`✗ ${id}: ${errors.length} error${errors.length === 1 ? '' : 's'} in ${n} files`);
    for (const e of errors) console.error(`    ${e}`);
  } else if (result.stub) {
    console.log(`○ ${id}: stub (campaign.json and its art pack; not compiled)`);
  } else if (result.building) {
    const c = result.building;
    const count = (o) => Object.keys(o).length;
    console.log(
      `◐ ${id}: building, validated and compiled, not playable · ${n} files · ${count(c.terrain)} terrain · ${count(c.conditions)} conditions · ${count(c.zones)} zones · ` +
        `${count(c.heroes)} heroes · ${count(c.monsters)} monsters · ${count(c.abilities)} abilities · ${count(c.encounters)} encounters · ${count(c.maps)} maps`,
    );
  } else {
    const c = result.campaign;
    const count = (o) => Object.keys(o).length;
    console.log(
      `✓ ${id}: ${n} files · ${count(c.heroes)} heroes · ${count(c.monsters)} monsters · ${count(c.abilities)} abilities · ${count(c.conditions)} conditions · ` +
        `${count(c.items)} items · ${count(c.encounters)} encounters · ${count(c.maps)} maps · ${c.events.length} events`,
    );
  }
  // Stand-in art (D-092): one line counting the parts (map, battle, face, portrait) still marked as stand-ins.
  // `placeholder: true` marks every sprite a character has; a list marks only those parts.
  const PARTS = ['map', 'battle', 'face', 'portrait'];
  const byPart = Object.fromEntries(PARTS.map((p) => [p, []]));
  for (const [k, c] of Object.entries(packFiles['art/catalog.json']?.characters ?? {})) {
    if (!c.placeholder) continue;
    for (const p of PARTS) if (c[p] && (c.placeholder === true || c.placeholder.includes(p))) byPart[p].push(k);
  }
  const counts = PARTS.filter((p) => byPart[p].length).map((p) => `${p} ${byPart[p].length}`);
  if (counts.length) console.log(`    warning: placeholder art remaining by part: ${counts.join(', ')}`);
  for (const w of result.warnings.filter((w) => !w.startsWith('stub campaign') && w !== 'building campaign: validated and compiled, not playable')) console.log(`    warning: ${w}`);
}
process.exit(failed ? 1 : 0);
