// Chapter 1 pacing (a REPORT, not a gate; D-207, systems-spec 1): plays the five Chapter 1 battles in order, carrying each hero's XP, level and
// persisted state from one to the next, both sides on the engine's AI, over several seeds. Reports every hero's level after each battle.
// The target: level 2 after the South Gate, 3 after the Shrine, 4 after the Maple, and no two heroes ever more than half a level apart.
//   node qa/balance/pacing.mjs [--n 40] [--campaign ishetar] [--xp cap=8,perPoint=1]   (--xp tries other XP action numbers without touching the content)
// Writes qa/out/chapter-1-pacing.md and .json.
//
// How the chain is played (the assumptions are in the report too):
//  - the party is the campaign's start party (everyone level 1, no XP), and each battle is played at the party's CURRENT levels, not the
//    levels the encounter file is tuned for;
//  - the party rests between battles (full HP and pool, nobody down, no conditions), as at a shrine; the bag is empty and the heroes use no items;
//  - a lost battle is played again (the XP is kept, D-208), up to three attempts, and the report says how often that happened;
//  - levels are paid out at the end of each battle (D-208), as in the game.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA, readCampaign } from '../lib/content.mjs';
import { loadModule } from '../lib/engine.mjs';
import { BattlePool } from '../lib/pool.mjs';
import { fix, mean } from './stats.mjs';

const CHAPTER_1 = [
  { id: 'south-gate', name: 'South Gate', target: 2 },
  { id: 'ogre-toll', name: 'Hunting Paths', target: 2 },
  { id: 'oracles-shrine', name: 'Quetzi\'s Shrine', target: 3 },
  { id: 'hellhound-den', name: 'Hellhound Den', target: 3 },
  { id: 'maple-tree', name: 'Old Maple Tree', target: 4 },
];
const MAX_ATTEMPTS = 3;
const readJson = (name) => JSON.parse(readFileSync(join(QA, 'balance', name), 'utf8'));

export async function runPacing(opts = {}) {
  const n = opts.n ?? 40;
  const campaignId = opts.campaign ?? 'ishetar';
  const sim = await loadModule(join(QA, 'balance', 'sim.mjs'));
  const { files, catalog } = readCampaign(campaignId);
  // An experiment: patch the XP action numbers (cap, perPoint, works, fails) without touching the content, e.g. --xp cap=8,perPoint=1.
  if (opts.xpPatch) files['rules.json'] = { ...files['rules.json'], xp: { ...files['rules.json'].xp, action: { ...files['rules.json'].xp.action, ...opts.xpPatch } } };
  const loaded = sim.loadCampaign(campaignId, files, catalog);
  if (!loaded.ok) throw new Error(`pacing: campaign ${campaignId} does not compile: ${loaded.errors.join('; ')}`);
  const policy = opts.policy ?? readJson('policy.json');
  const start = sim.startParty();
  const heroIds = start.map((p) => p.hero);
  const pool = opts.pool ?? new BattlePool();
  const t0 = Date.now();
  const order = CHAPTER_1.map((b) => b.id);
  const modes = {};
  for (const mode of ['wins', 'keep']) {
    const runs = await pool.chains({ campaign: { id: campaignId, xpPatch: opts.xpPatch }, order, start, n, opts: { policy, mode } });
    modes[mode] = summarize(runs, heroIds, n);
  }
  if (!opts.pool) await pool.close();
  const out = { n, campaign: campaignId, heroes: heroIds, ms: Date.now() - t0, modes };
  out.headline = headline(out);
  mkdirSync(join(QA, 'out'), { recursive: true });
  writeFileSync(join(QA, 'out', 'chapter-1-pacing.md'), markdown(out));
  writeFileSync(join(QA, 'out', 'chapter-1-pacing.json'), JSON.stringify(out, null, 1));
  return out;
}

function summarize(runs, heroIds, n) {
  const spreadOf = (c) => { const v = Object.values(c.frac); return Math.max(...v) - Math.min(...v); };
  return CHAPTER_1.map((b, k) => {
    const at = runs.map((r) => r[k]);
    const per = (key, f = (x) => x) => Object.fromEntries(heroIds.map((h) => [h, f(at.map((c) => c[key][h]))]));
    const spreads = at.map(spreadOf);
    return {
      id: b.id,
      name: b.name,
      target: b.target,
      level: per('level', mean),
      frac: per('frac', mean),
      lowest: per('level', (v) => Math.min(...v)),
      xp: per('xp', mean),
      xpMean: mean(at.flatMap((c) => heroIds.map((h) => c.xp[h]))),
      onTarget: at.filter((c) => heroIds.every((h) => c.level[h] >= b.target)).length / n,
      spreadMean: mean(spreads),
      spreadMax: Math.max(...spreads),
      overHalf: spreads.filter((x) => x > 0.5 + 1e-9).length / n,
      by: Object.fromEntries(heroIds.map((h) => [h, Object.fromEntries([...new Set(at.flatMap((c) => Object.keys(c.xpBy[h])))].map((k) => [k, mean(at.map((c) => c.xpBy[h][k] ?? 0))]))])),
      winFirst: at.filter((c) => c.firstWin).length / n,
      tries: mean(at.map((c) => c.tries)),
    };
  });
}

const cap = (s) => s[0].toUpperCase() + s.slice(1);
const pctOf = (x) => `${(x * 100).toFixed(0)}%`;
const row = (cells) => `| ${cells.join(' | ')} |`;

function headline(o) {
  const rows = o.modes.wins;
  const at = (id) => rows.find((r) => r.id === id);
  const lv = (r) => fix(mean(Object.values(r.level)), 1);
  const worst = (m) => fix(Math.max(...o.modes[m].map((r) => r.spreadMax)), 2);
  return `winning every battle: party level after the Gate ${lv(at('south-gate'))} (target 2), the Shrine ${lv(at('oracles-shrine'))} (3), the Maple ${lv(at('maple-tree'))} (4); widest gap between two heroes ${worst('wins')} levels (limit 0.5), ${worst('keep')} when a loss keeps its XP`;
}

function tables(rows, heroes) {
  const L = [];
  L.push('Level after each battle: the mean over the seeds, and the lowest any seed had in brackets. "On target" is the share of runs with every hero at or above the target level.', '');
  L.push(row(['After', 'Target', ...heroes.map(cap), 'On target']), row(['---', '---', ...heroes.map(() => '---'), '---']));
  for (const r of rows) L.push(row([r.name, r.target, ...heroes.map((h) => `${fix(r.level[h], 2)} (${r.lowest[h]})`), pctOf(r.onTarget)]));
  L.push('', 'Level plus the fraction of the next level earned (mean). The gap between the highest and the lowest hero is what the half-level limit measures.', '');
  L.push(row(['After', ...heroes.map(cap), 'Gap mean', 'Gap worst', 'Runs over 0.5']), row(['---', ...heroes.map(() => '---'), '---', '---', '---']));
  for (const r of rows) L.push(row([r.name, ...heroes.map((h) => fix(r.frac[h], 2)), fix(r.spreadMean, 2), fix(r.spreadMax, 2), pctOf(r.overHalf)]));
  L.push('', 'XP each hero earned in the battle (mean over the seeds, every try counted). A typical fight is meant to pay about 50.', '');
  L.push(row(['Battle', ...heroes.map(cap), 'Mean', 'Won first try', 'Tries']), row(['---', ...heroes.map(() => '---'), '---', '---', '---']));
  for (const r of rows) L.push(row([r.name, ...heroes.map((h) => fix(r.xp[h], 0)), `**${fix(r.xpMean, 0)}**`, pctOf(r.winFirst), fix(r.tries, 2)]));
  L.push('');
  return L;
}

function markdown(o) {
  const L = [];
  const rows = o.modes.wins;
  L.push('# Chapter 1 pacing', '');
  L.push('*Generated by `npm run verify` (qa/balance/pacing.mjs). A report, not a gate (D-200). Intended pacing: D-207 and `planning/design/systems-spec.md` section 1.*', '');
  L.push(`The five Chapter 1 battles in story order, ${o.n} seeds, both sides on the engine AI, the party carried from one battle to the next. Run time ${fix(o.ms / 1000, 0)} s.`, '');
  L.push('**How it is played.** The party starts as the campaign\'s start party (all level 1, no XP). Each battle is played at the party\'s current levels, not the levels its file is tuned for. The party rests between battles (full HP and pool, nobody down, no conditions), the bag is empty and nobody uses an item. Levels are paid out at the end of each battle (D-208). AI-played heroes are a floor for a human, so the fights below are harder than a person would find them.', '');
  L.push('Two ways to treat a lost battle, because the Shrine and the Maple are hard for AI heroes (balance is measure-only, D-200) and a loss changes the XP picture:', '');
  L.push('- **Winning every battle** (the headline). A lost try is thrown away, the party goes back to how it was, and the battle is tried again on a new seed (up to six times). This shows the XP rules without the fights\' balance in the way.', '- **A loss keeps its XP**, as in the game (D-208: "the XP earned is kept"). A lost battle is played again with what the party earned (up to three tries), so a hard fight pays more.', '');
  L.push('## Headline', '', `- ${o.headline}.`);
  const behind = rows.filter((r) => r.onTarget < 0.9);
  L.push(`- ${behind.length ? `Winning every battle, short of target in more than 10% of runs: ${behind.map((r) => `${r.name} (${pctOf(r.onTarget)} on target)`).join(', ')}.` : 'Winning every battle, every battle is on target (every hero at or above the target level) in at least 90% of runs.'}`);
  const wide = rows.filter((r) => r.overHalf > 0);
  L.push(`- ${wide.length ? `Winning every battle, two heroes were more than half a level apart in ${wide.map((r) => `${r.name} (${pctOf(r.overHalf)} of runs, up to ${fix(r.spreadMax, 2)})`).join(', ')}.` : 'Winning every battle, no two heroes were ever more than half a level apart.'}`, '');
  L.push('## Winning every battle', '', ...tables(rows, o.heroes));
  L.push('Where the XP comes from: the mean per hero per battle over the five battles, by reason.', '');
  const reasons = [...new Set(rows.flatMap((r) => o.heroes.flatMap((h) => Object.keys(r.by[h]))))].sort();
  L.push(row(['Hero', ...reasons]), row(['---', ...reasons.map(() => '---')]));
  for (const h of o.heroes) L.push(row([cap(h), ...reasons.map((k) => fix(mean(rows.map((r) => r.by[h][k] ?? 0)), 1))]));
  L.push('');
  L.push('## A loss keeps its XP', '', ...tables(o.modes.keep, o.heroes));
  return L.join('\n');
}

if (process.argv[1]?.endsWith('qa/balance/pacing.mjs')) {
  const i = process.argv.indexOf('--n');
  const j = process.argv.indexOf('--campaign');
  const k = process.argv.indexOf('--xp');
  const xpPatch = k > 0 ? Object.fromEntries(process.argv[k + 1].split(',').map((kv) => kv.split('=')).map(([a, b]) => [a, Number(b)])) : undefined;
  const o = await runPacing({ n: i > 0 ? Number(process.argv[i + 1]) : 40, campaign: j > 0 ? process.argv[j + 1] : undefined, xpPatch });
  console.log(o.headline, `(${fix(o.ms / 1000, 0)} s)`);
  console.log(`report: qa/out/chapter-1-pacing.md`);
}
