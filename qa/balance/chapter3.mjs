// Chapter 3 balance report (D-396, D-497; a REPORT, not a gate), built from chapter2.mjs: pacing and per-fight numbers for the five Lily fights (the hags in one order, Greensong, Azirssa, Morgana), on the real engine, both sides on the engine's AI.
//   node qa/balance/chapter3.mjs [--n 200] [--only pacing|fights] [--campaign ishetar]
// Writes qa/out/chapter-3-balance.md and .json.
//  1. PACING (measure-only): the five fights in story order with XP carried, every fight won (a lost try is thrown away and replayed on a new seed), n chains.
//     Reports the party's level after each fight, when level 6 arrives (250 XP, D-410) and the widest gap between two heroes (Chapter 1's limit was half a level).
//  2. EACH FIGHT, n battles: fights 1 to 4 at the level the pacing predicts for them (measure-only, locked); fight 5 at level 4 and at level 5 (the boss tier, targets.json).
//     Reports win rate with its 95% interval, rounds, heroes knocked out, Sombra knocked out, HP left on wins and timeouts.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA, readCampaign } from '../lib/content.mjs';
import { loadModule } from '../lib/engine.mjs';
import { BattlePool } from '../lib/pool.mjs';
import { fix, mean, pct, summarize, wilson } from './stats.mjs';

const FIGHTS = [
  { id: 'sylvarie-hall', name: "Fight 1: Sylvarie's hall" },
  { id: 'solara-sanctum', name: "Fight 2: Solara's sanctum" },
  { id: 'greensong-yard', name: "Greensong's fight" },
  { id: 'azirssa-tower', name: "Azirssa's fight" },
  { id: 'morgana-manor', name: "Morgana's fight" },
];
const readJson = (name) => JSON.parse(readFileSync(join(QA, 'balance', name), 'utf8'));

export async function runChapter3(opts = {}) {
  const n = opts.n ?? 200;
  const campaignId = opts.campaign ?? 'ishetar';
  const only = opts.only ?? '';
  const sim = await loadModule(join(QA, 'balance', 'sim.mjs'));
  const { files, catalog } = readCampaign(campaignId);
  const loaded = sim.loadCampaign(campaignId, files, catalog);
  if (!loaded.ok) throw new Error(`chapter2: campaign ${campaignId} does not compile: ${loaded.errors.join('; ')}`);
  const policy = readJson('policy.json');
  const targets = readJson('targets.json');
  const pool = opts.pool ?? new BattlePool();
  const out = { n, campaign: campaignId, pacing: null, fights: [] };
  const encOf = (id) => sim.activeCampaign().encounters[id];
  // the party the first fight is tuned for: the five heroes and Sombra at the Chapter 1 cap
  const start = encOf(FIGHTS[0].id).party;
  const heroIds = start.map((p) => p.hero);

  if (only !== 'fights') {
    const runs = await pool.chains({ campaign: { id: campaignId }, order: FIGHTS.map((f) => f.id), start, n, opts: { policy, mode: 'wins', chapter: 3 } });
    const spreadOf = (c) => {
      const v = Object.entries(c.frac).filter(([h]) => h !== 'sombra').map(([, x]) => x); // the five heroes: the guest never levels (his seat is capped)
      return Math.max(...v) - Math.min(...v);
    };
    out.pacing = FIGHTS.map((f, k) => {
      const at = runs.map((r) => r[k]);
      const heroLevel = Object.fromEntries(heroIds.map((h) => [h, mean(at.map((c) => c.level[h]))]));
      const groupLevel = mean(at.map((c) => mean(heroIds.filter((h) => h !== 'sombra').map((h) => c.level[h]))));
      return {
        id: f.id,
        name: f.name,
        heroLevel,
        groupLevel,
        allLevel5: at.filter((c) => heroIds.filter((h) => h !== 'sombra').every((h) => c.level[h] >= 6)).length / n,
        anyLevel5: at.filter((c) => heroIds.some((h) => h !== 'sombra' && c.level[h] >= 6)).length / n,
        xpMean: mean(at.flatMap((c) => heroIds.map((h) => c.xp[h]))),
        xpPerHero: Object.fromEntries(heroIds.map((h) => [h, mean(at.map((c) => c.xp[h]))])),
        spreadMean: mean(at.map(spreadOf)),
        spreadMax: Math.max(...at.map(spreadOf)),
        overHalf: at.filter((c) => spreadOf(c) > 0.5 + 1e-9).length / n,
        tries: mean(at.map((c) => c.tries)),
        firstWin: at.filter((c) => c.firstWin).length / n,
      };
    });
  }

  if (only !== 'pacing') {
    // the level the pacing predicts the party has when it STARTS each fight: the level after the previous one, rounded; fight 1 is the cap of Chapter 1
    const predicted = [5];
    if (out.pacing) for (let k = 1; k < FIGHTS.length; k++) predicted.push(Math.max(5, Math.min(6, Math.round(out.pacing[k - 1].groupLevel))));
    else for (let k = 1; k < FIGHTS.length; k++) predicted.push(5);
    const rows = [];
    for (let k = 0; k < FIGHTS.length; k++) {
      const levels = k >= 2 ? [5, 6] : [predicted[k]]; // the hags come in any order: each at level 5 and level 6
      for (const level of levels) rows.push({ k, level });
    }
    for (const { k, level } of rows) {
      if (opts.fights && !opts.fights.includes(k + 1)) continue;
      const f = FIGHTS[k];
      const enc = encOf(f.id);
      const party = enc.party.map((p) => ({ ...p, level: p.hero === 'sombra' ? p.level : level }));
      const t0 = Date.now();
      const results = await pool.battles({ campaign: { id: campaignId }, encounterId: f.id, party, n, opts: { policy, seedBase: targets.defaults.seedBase, maxRounds: targets.defaults.maxRounds, chapter: 3 } });
      const sum = summarize(results);
      const sombraDown = results.filter((r) => (r.heroes.find((h) => h.hero === 'sombra')?.kos ?? 0) > 0).length / results.length;
      out.fights.push({ id: f.id, name: f.name, level, tier: enc.difficulty ?? null, summary: sum, sombraDown, sombraCi: wilson(Math.round(sombraDown * results.length), results.length), ms: Date.now() - t0 });
    }
  }
  if (!opts.pool) await pool.close();
  mkdirSync(join(QA, 'out'), { recursive: true });
  writeFileSync(join(QA, 'out', 'chapter-3-balance.json'), JSON.stringify(out, null, 1));
  writeFileSync(join(QA, 'out', 'chapter-3-balance.md'), markdown(out, targets));
  return out;
}

export function markdown(out, targets) {
  const L = [`# Chapter 3 balance (D-396, D-497), n = ${out.n}`, '', '*A report, not a gate. Real engine, both sides on the engine\'s AI, no items, the party rests between fights.*', ''];
  if (out.pacing) {
    L.push('## Pacing: the five fights in story order, XP carried, every fight won', '');
    L.push('| After | Group level (mean of the five) | All five at 6 | Any at 6 | Widest gap, mean / max | Runs over half a level | XP gained per hero (mean) | Tries to win (mean) |', '| --- | --- | --- | --- | --- | --- | --- | --- |');
    for (const p of out.pacing) L.push(`| ${p.name} | ${fix(p.groupLevel, 2)} | ${pct(p.allLevel5)} | ${pct(p.anyLevel5)} | ${fix(p.spreadMean, 2)} / ${fix(p.spreadMax, 2)} | ${pct(p.overHalf)} | ${fix(p.xpMean, 0)} | ${fix(p.tries, 2)} |`);
    L.push('', 'Per hero, mean level after each fight:', '', `| After | ${Object.keys(out.pacing[0].heroLevel).join(' | ')} |`, `| --- | ${Object.keys(out.pacing[0].heroLevel).map(() => '---').join(' | ')} |`);
    for (const p of out.pacing) L.push(`| ${p.name} | ${Object.values(p.heroLevel).map((v) => fix(v, 2)).join(' | ')} |`);
    L.push('');
  }
  if (out.fights.length) {
    L.push('## Each fight', '', '| Fight | Party level | Tier | Win rate (95% interval) | Rounds | Heroes KO\'d | Sombra KO\'d | HP left (wins) | Timeouts |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- |');
    for (const f of out.fights) {
      const s = f.summary;
      L.push(`| ${f.name} | ${f.level} | ${f.tier ?? 'measure-only'} | ${pct(s.winRate)} (${pct(s.winCi[0])} to ${pct(s.winCi[1])}) | ${fix(s.rounds)} | ${fix(s.kos, 2)} | ${pct(f.sombraDown)} | ${pct(s.hpLeftWins)} | ${s.timeouts} |`);
    }
    const b = targets?.tiers?.boss;
    if (b) L.push('', `Boss tier (fight 5): win ${pct(b.winRate[0])} to ${pct(b.winRate[1])}, HP left ${pct(b.hpLeft[0])} to ${pct(b.hpLeft[1])} (+/- ${pct(b.hpTolerance)}), KOs ${b.kos[0]} to ${b.kos[1]}.`);
  }
  return L.join('\n') + '\n';
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('qa/balance/chapter3.mjs')) {
  const argv = process.argv.slice(2);
  const arg = (k) => {
    const i = argv.indexOf(k);
    return i >= 0 ? argv[i + 1] : undefined;
  };
  const res = await runChapter3({ n: arg('--n') ? Number(arg('--n')) : 200, only: arg('--only'), campaign: arg('--campaign'), fights: arg('--fights') ? arg('--fights').split(',').map(Number) : undefined, fight5Levels: arg('--f5') ? arg('--f5').split(',').map(Number) : undefined });
  console.log(markdown(res, readJson('targets.json')));
}
