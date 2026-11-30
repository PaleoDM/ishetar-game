// Power-curve measurements (a REPORT, not a gate): checks the open questions in planning/design/power-curve.md 15
// on the real rules engine, using the measurement-only fixture in fixtures/ (five heroes from heroes.md, generic tier
// monsters from power-curve.md 10). Writes qa/out/power-curve-measurements.md and .json.
//   node qa/balance/powercurve.mjs [--n 100]
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA } from '../lib/content.mjs';
import { BattlePool } from '../lib/pool.mjs';
import { FIXTURE_HEROES, TIERS, encounterId, fixtureParty, heroProfile } from './fixtures/powercurve.mjs';
import { fix, mean, pct, summarize, sum } from './stats.mjs';

const GUIDE = {
  // power-curve.md 11.2, 11.5, 12.1, 12.2, 11.2 acceptance bands
  band: { normal: [0.95, 1.0], hard: [0.7, 0.9], boss: [0.4, 0.65] },
  hpLeft: { normal: [0.6, 0.78], hard: [0.39, 0.52], boss: [0.25, 0.36] },
  p: { normal: 133, hard: 145, boss: 121 },
  pByHero: { normal: { vicas: 109, azrael: 158, lyra: 86, thump: 151, rooker: 160 }, hard: { vicas: 117, azrael: 162, lyra: 104, thump: 166, rooker: 176 }, boss: { vicas: 86, azrael: 150, lyra: 98, thump: 138, rooker: 132 } },
  share: { normal: { vicas: 0.17, azrael: 0.21, lyra: 0.10, thump: 0.21, rooker: 0.32 }, hard: { vicas: 0.17, azrael: 0.19, lyra: 0.11, thump: 0.22, rooker: 0.31 }, boss: { vicas: 0.16, azrael: 0.23, lyra: 0.13, thump: 0.21, rooker: 0.27 } },
};
// The campaign whose own rules.json (and movement, terrain, conditions, zones) the fixture runs under. The report is about
// that campaign's rules, not the slice's. XP is measured at X = 1 (the guide's P), then its X(L) table is read from the same file.
const RULES_FROM = 'ishetar';
const LEVELS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
const P_LEVELS = [1, 2, 3, 4, 5, 6, 7, 8, 9]; // the guide averages levels 1 to 9 for P
const shortId = (id) => id.replace(/^pc-/, '');

export async function runPowerCurve(opts = {}) {
  const n = opts.n ?? 100;
  const policy = { default: { profile: 'hunter', tier: 'tactical' }, heroes: Object.fromEntries(FIXTURE_HEROES.map((h) => [h, { profile: heroProfile(h) }])) };
  const pool = opts.pool ?? new BattlePool();
  const t0 = Date.now();
  // cells[tier][level] = summary
  const cells = Object.fromEntries(TIERS.map((t) => [t, {}]));
  const jobs = [];
  for (const tier of TIERS) for (const L of LEVELS) {
    jobs.push(pool.battles({ campaign: { id: 'slice', fixture: true, rulesFrom: RULES_FROM }, encounterId: encounterId(tier, L), party: fixtureParty(L), n, opts: { policy, seedBase: 'powercurve', maxRounds: 80 } })
      .then((r) => { cells[tier][L] = summarize(r); }));
  }
  await Promise.all(jobs);
  if (!opts.pool) await pool.close();

  // ---- aggregate -------------------------------------------------------------------------------------------
  const heroMean = (tier, hero, key, levels = P_LEVELS) => mean(levels.map((L) => cells[tier][L].heroes.find((h) => shortId(h.hero) === hero)[key]));
  const P = Object.fromEntries(TIERS.map((t) => [t, mean(P_LEVELS.map((L) => mean(cells[t][L].heroes.map((h) => h.xp))))]));
  const pByHero = Object.fromEntries(TIERS.map((t) => [t, Object.fromEntries(FIXTURE_HEROES.map((h) => [h, heroMean(t, h, 'xp')]))]));
  const share = Object.fromEntries(TIERS.map((t) => [t, Object.fromEntries(FIXTURE_HEROES.map((h) => [h, heroMean(t, h, 'damageShare', LEVELS)]))]));
  const lag = Object.fromEntries(TIERS.map((t) => [t, Object.fromEntries(FIXTURE_HEROES.map((h) => [h, pByHero[t][h] / P[t]]))]));
  const lyraKillShare = Object.fromEntries(TIERS.map((t) => [t, heroMean(t, 'lyra', 'xpKill') / heroMean(t, 'lyra', 'xp')]));
  const lyraHealed = Object.fromEntries(TIERS.map((t) => [t, heroMean(t, 'lyra', 'healed')]));

  const out = { n, ms: Date.now() - t0, cells: Object.fromEntries(TIERS.map((t) => [t, Object.fromEntries(LEVELS.map((L) => [L, { winRate: cells[t][L].winRate, hpLeftWins: cells[t][L].hpLeftWins, kos: cells[t][L].kos, rounds: cells[t][L].rounds }]))])), P, pByHero, share, lag, lyraKillShare, lyraHealed };
  out.headline = headline(out);
  const md = markdown(out);
  mkdirSync(join(QA, 'out'), { recursive: true });
  writeFileSync(join(QA, 'out', 'power-curve-measurements.md'), md);
  writeFileSync(join(QA, 'out', 'power-curve-measurements.json'), JSON.stringify(out, null, 1));
  return out;
}

function headline(o) {
  const azr = mean(TIERS.map((t) => o.share[t].azrael));
  const lyra = mean(TIERS.map((t) => o.lag[t].lyra));
  const boss = mean(LEVELS.map((lv) => o.cells.boss[lv].winRate));
  return `XP/hero/battle (normal) ${fix(o.P.normal, 0)} (D-207 rules; the pacing report is qa/out/chapter-1-pacing.md); Azrael damage share ${pct(azr)} vs guide about 20%; Lyra XP ${fix(lyra, 2)} of the party mean; boss tier wins ${pct(boss)} vs guide 50%`;
}

const row = (cells) => `| ${cells.join(' | ')} |`;

function markdown(o) {
  const L = [];
  const ph = (id) => id[0].toUpperCase() + id.slice(1);
  const azr = TIERS.map((t) => o.share[t].azrael);
  const lyraLag = TIERS.map((t) => o.lag[t].lyra);
  L.push('# Power-curve measurements', '');
  L.push('*Generated by `npm run verify` (qa/balance/powercurve.mjs). A report, not a gate. Rules and content are not touched: the PM decides.*', '');
  L.push(`Fixture: five heroes from heroes.md and generic tier monsters from power-curve.md 10 (qa/balance/fixtures/, **not game content**). ${o.n} seeded battles per cell, 3 tiers x 10 levels, both sides on the engine AI, no level-ups mid-battle (D-208), so XP is measured at a fixed level. Run time ${fix(o.ms / 1000, 0)} s.`, '');
  L.push('> **Honest caveat: AI-played heroes are a lower bound on real play.** The AI spends Mana on every turn, does not focus-fire, and never uses items or sets up Deathblow. Win rates here are a floor for a human; and XP is measured from AI fights of about ten rounds (the open question in 15.3), so P is an upper-ish estimate if human fights are shorter. Generated abilities share the named abilities\' shape, cost and roll type, not their exact numbers (see fixtures/README.md).', '');
  L.push('## Headline', '');
  L.push(`1. **XP per hero per standard battle under the D-207 rules (mean levels 1 to 9): normal ${fix(o.P.normal, 0)}, hard ${fix(o.P.hard, 0)}, boss ${fix(o.P.boss, 0)}.** The old guide's P (133, 145, 121) measured D-051's XP economy, which D-207 replaced, so there is nothing to compare to; the Chapter 1 pacing report (qa/balance/pacing.mjs) is the check on the new numbers.`);
  L.push(`2. **Azrael's damage share: ${azr.map((x, i) => `${TIERS[i]} ${pct(x)}`).join(', ')}** (guide 21%, 19%, 23% at his old 75% accuracy; D-070 expected a few points lower). ${Math.max(...azr) > 0.25 ? 'He is above 25%: dominant. Consider lowering his free-ability values or the double action.' : 'Not dominant: the double action (Steady Hands) needs no nerf.'} Counts direct damage only (poison and zone damage are not attributed).`);
  const lagMean = mean(lyraLag);
  const lagWord = lagMean < 0.7 ? 'a strong support-XP lag' : lagMean < 0.9 ? 'a mild support-XP lag' : 'no real support-XP lag';
  L.push(`3. **Lyra's XP is ${lyraLag.map((x, i) => `${fix(x, 2)} (${TIERS[i]})`).join(', ')} of the party mean, ${fix(lagMean, 2)} on average** (a hero under 1.0 earns less than the party mean; the catch-up bonus exists to close that): ${lagWord}. ${pct(mean(TIERS.map((t) => o.lyraKillShare[t])))} of her XP is kill bonus; her healing (${fix(mean(TIERS.map((t) => o.lyraHealed[t])), 0)} HP per battle) earns little XP.`);
  const boss = mean(LEVELS.map((lv) => o.cells.boss[lv].winRate)), hard = mean(LEVELS.map((lv) => o.cells.hard[lv].winRate)), norm = mean(LEVELS.map((lv) => o.cells.normal[lv].winRate));
  const drift = TIERS.filter((t) => { const w = mean(LEVELS.map((lv) => o.cells[t][lv].winRate)); return w < GUIDE.band[t][0] || w > GUIDE.band[t][1]; });
  L.push(`4. **Fixture vs the guide's tiers:** normal ${pct(norm)}, hard ${pct(hard)}, boss ${pct(boss)} win (bands 95-100, 70-90, 40-65). ${drift.length ? `Outside the band: ${drift.join(', ')}. Treat the P, share and lag numbers as indicative: this fixture's ${drift.join(' and ')} fights are not what the guide calibrated.` : 'All three tiers are inside the guide\'s bands, so the fixture is a fair stand-in.'}`, '');
  L.push('## Recommendation', '');
  L.push(`- **Azrael:** ${Math.max(...azr) > 0.25 ? 'review before content ships.' : 'no change.'} Re-measure when his real abilities (not generated stand-ins) exist.`);
  L.push(`- **Boss tier:** ${GUIDE.band.boss[1] < boss || boss < GUIDE.band.boss[0] ? `the fixture's boss fights are won ${pct(boss)} of the time, outside the 40-65% band: re-tune the fixture boss's per-action damage (bossActionFactor in fixtures/powercurve-tables.json).` : `within band at ${pct(boss)}. The fixture boss has the extra-turn trait (${Number(1) + (JSON.parse(readFileSync(join(QA, 'balance', 'fixtures', 'powercurve-tables.json'), 'utf8')).bossExtraTurns ?? 1)} turns a round) at a reduced damage per action (bossActionFactor): two turns at the guide's single-action damage is far too hard (10%). Real bosses with the trait should be tuned the same way.`}`, '');
  L.push('## Fixture sanity check against the guide (11.2)', '');
  L.push('Does the fixture reproduce the guide\'s tier targets on this engine? Win rate by tier and level (bands: normal 95-100%, hard 70-90%, boss 40-65%).', '');
  L.push(row(['Level', ...TIERS.map((t) => `${t} win / HP left / KOs`)]), row(['---', ...TIERS.map(() => '---')]));
  for (const lv of LEVELS) L.push(row([lv, ...TIERS.map((t) => { const c = o.cells[t][lv]; return `${pct(c.winRate)} / ${pct(c.hpLeftWins)} / ${fix(c.kos, 1)}`; })]));
  L.push(row(['**Mean**', ...TIERS.map((t) => `**${pct(mean(LEVELS.map((lv) => o.cells[t][lv].winRate)))} / ${pct(mean(LEVELS.map((lv) => o.cells[t][lv].hpLeftWins)))} / ${fix(mean(LEVELS.map((lv) => o.cells[t][lv].kos)), 1)}**`)]));
  L.push(row(['Guide', '99% / 69% / -', '80% / 46% / -', '50% / 31% / -']), '');
  L.push('KOs = distinct heroes knocked out per battle. A fixture that lands outside the guide\'s band means the engine or the AI has drifted from the prototype the guide was built on; read the other numbers with that in mind.', '');
  L.push('## XP per hero per battle (D-207 rules, fixed level)', '');
  L.push(row(['Tier', ...FIXTURE_HEROES.map(ph), 'Mean']), row(['---', ...FIXTURE_HEROES.map(() => '---'), '---']));
  for (const t of TIERS) L.push(row([t, ...FIXTURE_HEROES.map((h) => fix(o.pByHero[t][h], 0)), `**${fix(o.P[t], 0)}**`]));
  L.push('', '## Damage share of the party (direct damage dealt, levels 1 to 10)', '');
  L.push(row(['Tier', ...FIXTURE_HEROES.map(ph)]), row(['---', ...FIXTURE_HEROES.map(() => '---')]));
  for (const t of TIERS) L.push(row([t, ...FIXTURE_HEROES.map((h) => `${pct(o.share[t][h])} (guide ${pct(GUIDE.share[t][h])})`)]));
  L.push('', '## XP lag: each hero\'s XP over the party mean', '');
  L.push(row(['Tier', ...FIXTURE_HEROES.map(ph)]), row(['---', ...FIXTURE_HEROES.map(() => '---')]));
  for (const t of TIERS) L.push(row([t, ...FIXTURE_HEROES.map((h) => fix(o.lag[t][h], 2))]));
  L.push('', `Lyra's healing per battle (HP, mean over levels): ${TIERS.map((t) => `${t} ${fix(o.lyraHealed[t], 0)}`).join(', ')}.`, '');
  L.push('## What was not measured', '');
  L.push('- Items, potions, rest between fights (attrition chains need an item policy the engine does not have, 11.4).', '- Direct damage only for the share: poison, burning and zone damage are not attributed to their caster.', '- Terrain abilities (Spike Growth, Darkness, Hunger of Hadar, Dawn, Black Tentacles), Blink Step, Wings of Dawn, Wild Shape and Aura of Purity are not in the fixture. Two-stage riders (attack then save) are approximated.', '- Human play. Every number here is AI-vs-AI.', '');
  return L.join('\n');
}

if (process.argv[1]?.endsWith('qa/balance/powercurve.mjs')) {
  const i = process.argv.indexOf('--n');
  const o = await runPowerCurve({ n: i > 0 ? Number(process.argv[i + 1]) : 100 });
  console.log(o.headline, `(${fix(o.ms / 1000, 0)} s)`);
}
