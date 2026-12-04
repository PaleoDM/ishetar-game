// Chapter 2 balance report (D-362; a REPORT, not a gate): pacing and per-fight numbers for the five Red Vale fights, on the real engine, both sides on the engine's AI.
//   node qa/balance/chapter2.mjs [--n 200] [--only pacing|fights] [--campaign ishetar]
// Writes qa/out/chapter-2-balance.md and .json.
//  1. PACING (measure-only): the five fights in story order with XP carried, every fight won (a lost try is thrown away and replayed on a new seed), n chains.
//     Reports the party's level after each fight, when level 5 arrives (250 XP, D-278) and the widest gap between two heroes (Chapter 1's limit was half a level).
//  2. EACH FIGHT, n battles: fights 1 to 4 at the level the pacing predicts for them (measure-only, locked); fight 5 at level 4 and at level 5 (the boss tier, targets.json).
//     Reports win rate with its 95% interval, rounds, heroes knocked out, Sprigg knocked out, HP left on wins and timeouts.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA, readCampaign } from '../lib/content.mjs';
import { loadModule } from '../lib/engine.mjs';
import { BattlePool } from '../lib/pool.mjs';
import { fix, mean, pct, summarize, wilson } from './stats.mjs';

const FIGHTS = [
  { id: 'great-pike-ambush', name: 'Fight 1: the ambush' },
  { id: 'helm-faced-pool', name: 'Fight 2: the Helm-Faced Pool' },
  { id: 'braided-spear', name: 'Fight 3: the Braided Spear' },
  { id: 'breached-hollow', name: 'Fight 4: the Breached Hollow' },
  { id: 'great-pike-release', name: "Fight 5: Kareth's release" },
];
const readJson = (name) => JSON.parse(readFileSync(join(QA, 'balance', name), 'utf8'));

export async function runChapter2(opts = {}) {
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
  // the party the first fight is tuned for: the five heroes and Sprigg at the Chapter 1 cap
  const start = encOf(FIGHTS[0].id).party;
  const heroIds = start.map((p) => p.hero);

  if (only !== 'fights') {
    const runs = await pool.chains({ campaign: { id: campaignId }, order: FIGHTS.map((f) => f.id), start, n, opts: { policy, mode: 'wins', chapter: 2 } });
    const spreadOf = (c) => {
      const v = Object.entries(c.frac).filter(([h]) => h !== 'sprigg').map(([, x]) => x); // the five heroes: the guest never levels (his seat is capped)
      return Math.max(...v) - Math.min(...v);
    };
    out.pacing = FIGHTS.map((f, k) => {
      const at = runs.map((r) => r[k]);
      const heroLevel = Object.fromEntries(heroIds.map((h) => [h, mean(at.map((c) => c.level[h]))]));
      const groupLevel = mean(at.map((c) => mean(heroIds.filter((h) => h !== 'sprigg').map((h) => c.level[h]))));
      return {
        id: f.id,
        name: f.name,
        heroLevel,
        groupLevel,
        allLevel5: at.filter((c) => heroIds.filter((h) => h !== 'sprigg').every((h) => c.level[h] >= 5)).length / n,
        anyLevel5: at.filter((c) => heroIds.some((h) => h !== 'sprigg' && c.level[h] >= 5)).length / n,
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
    const predicted = [4];
    if (out.pacing) for (let k = 1; k < FIGHTS.length; k++) predicted.push(Math.max(4, Math.min(5, Math.round(out.pacing[k - 1].groupLevel))));
    else for (let k = 1; k < FIGHTS.length; k++) predicted.push(4);
    const rows = [];
    for (let k = 0; k < FIGHTS.length; k++) {
      const levels = k === FIGHTS.length - 1 ? (opts.fight5Levels ?? [4, 5]) : [predicted[k]];
      for (const level of levels) rows.push({ k, level });
    }
    for (const { k, level } of rows) {
      if (opts.fights && !opts.fights.includes(k + 1)) continue;
      const f = FIGHTS[k];
      const enc = encOf(f.id);
      const party = enc.party.map((p) => ({ ...p, level: p.hero === 'sprigg' ? p.level : level }));
      const t0 = Date.now();
      const results = await pool.battles({ campaign: { id: campaignId }, encounterId: f.id, party, n, opts: { policy, seedBase: targets.defaults.seedBase, maxRounds: targets.defaults.maxRounds, chapter: 2 } });
      const sum = summarize(results);
      const spriggDown = results.filter((r) => (r.heroes.find((h) => h.hero === 'sprigg')?.kos ?? 0) > 0).length / results.length;
      out.fights.push({ id: f.id, name: f.name, level, tier: enc.difficulty ?? null, summary: sum, spriggDown, spriggCi: wilson(Math.round(spriggDown * results.length), results.length), ms: Date.now() - t0 });
    }
  }
  if (!opts.pool) await pool.close();
  mkdirSync(join(QA, 'out'), { recursive: true });
  writeFileSync(join(QA, 'out', 'chapter-2-balance.json'), JSON.stringify(out, null, 1));
  writeFileSync(join(QA, 'out', 'chapter-2-balance.md'), markdown(out, targets));
  return out;
}

export function markdown(out, targets) {
  const L = [`# Chapter 2 balance (D-362), n = ${out.n}`, '', '*A report, not a gate. Real engine, both sides on the engine\'s AI, no items, the party rests between fights.*', ''];
  if (out.pacing) {
    L.push('## Pacing: the five fights in story order, XP carried, every fight won', '');
    L.push('| After | Group level (mean of the five) | All five at 5 | Any at 5 | Widest gap, mean / max | Runs over half a level | XP gained per hero (mean) | Tries to win (mean) |', '| --- | --- | --- | --- | --- | --- | --- | --- |');
    for (const p of out.pacing) L.push(`| ${p.name} | ${fix(p.groupLevel, 2)} | ${pct(p.allLevel5)} | ${pct(p.anyLevel5)} | ${fix(p.spreadMean, 2)} / ${fix(p.spreadMax, 2)} | ${pct(p.overHalf)} | ${fix(p.xpMean, 0)} | ${fix(p.tries, 2)} |`);
    L.push('', 'Per hero, mean level after each fight:', '', `| After | ${Object.keys(out.pacing[0].heroLevel).join(' | ')} |`, `| --- | ${Object.keys(out.pacing[0].heroLevel).map(() => '---').join(' | ')} |`);
    for (const p of out.pacing) L.push(`| ${p.name} | ${Object.values(p.heroLevel).map((v) => fix(v, 2)).join(' | ')} |`);
    L.push('');
  }
  if (out.fights.length) {
    L.push('## Each fight', '', '| Fight | Party level | Tier | Win rate (95% interval) | Rounds | Heroes KO\'d | Sprigg KO\'d | HP left (wins) | Timeouts |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- |');
    for (const f of out.fights) {
      const s = f.summary;
      L.push(`| ${f.name} | ${f.level} | ${f.tier ?? 'measure-only'} | ${pct(s.winRate)} (${pct(s.winCi[0])} to ${pct(s.winCi[1])}) | ${fix(s.rounds)} | ${fix(s.kos, 2)} | ${pct(f.spriggDown)} | ${pct(s.hpLeftWins)} | ${s.timeouts} |`);
    }
    const b = targets?.tiers?.boss;
    if (b) L.push('', `Boss tier (fight 5): win ${pct(b.winRate[0])} to ${pct(b.winRate[1])}, HP left ${pct(b.hpLeft[0])} to ${pct(b.hpLeft[1])} (+/- ${pct(b.hpTolerance)}), KOs ${b.kos[0]} to ${b.kos[1]}.`);
  }
  return L.join('\n') + '\n';
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('qa/balance/chapter2.mjs')) {
  const argv = process.argv.slice(2);
  const arg = (k) => {
    const i = argv.indexOf(k);
    return i >= 0 ? argv[i + 1] : undefined;
  };
  const res = await runChapter2({ n: arg('--n') ? Number(arg('--n')) : 200, only: arg('--only'), campaign: arg('--campaign'), fights: arg('--fights') ? arg('--fights').split(',').map(Number) : undefined, fight5Levels: arg('--f5') ? arg('--f5').split(',').map(Number) : undefined });
  console.log(markdown(res, readJson('targets.json')));
}
