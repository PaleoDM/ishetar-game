// QA balance runner: N seeded battles per encounter, both sides on the engine's AI, compared with the
// targets in targets.json. Pure Node (no browser). Data-driven: works on any campaign folder.
//   node qa/balance/run.mjs [--campaign slice] [--encounter ridge] [--n 100] [--json]
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA, campaignExists, campaignFolders, readCampaign } from '../lib/content.mjs';
import { loadModule } from '../lib/engine.mjs';
import { BattlePool } from '../lib/pool.mjs';
import { fix, pct, summarize } from './stats.mjs';

const readJson = (name) => JSON.parse(readFileSync(join(QA, 'balance', name), 'utf8'));

/**
 * Resolve an encounter's target: the tier bands of its `difficulty` field (or of a targets.json `tier`), merged with
 * explicit overrides in targets.json. null = measure-only (no difficulty, no entry).
 */
export function resolveTarget(targets, campaignId, encId, difficulty) {
  // A campaign marked `measureOnly` (with the decision that says why) is reported, never failing (D-200).
  if (targets.campaigns?.[campaignId]?.measureOnly) return null;
  const entry = targets.campaigns?.[campaignId]?.[encId] ?? {};
  const tierId = entry.tier ?? difficulty ?? null;
  const tier = tierId ? targets.tiers?.[tierId] : null;
  if (tierId && !tier) throw new Error(`targets.json: ${campaignId}/${encId} names unknown tier "${tierId}"`);
  const t = { tier: tierId, winRate: entry.winRate ?? tier?.winRate ?? null, hpLeft: entry.hpLeft ?? tier?.hpLeft ?? null, hpTolerance: entry.hpTolerance ?? tier?.hpTolerance ?? 0, kos: entry.kos ?? tier?.kos ?? null };
  return t.winRate || t.hpLeft ? { ...t, note: entry.note } : null;
}

/** Judge a summary against a target: { status: 'pass'|'fail'|'measure', problems, warnings }. */
export function judge(sum, target) {
  if (!target) return { status: 'measure', problems: [], warnings: [] };
  const problems = [];
  const warnings = [];
  if (target.winRate && (sum.winRate < target.winRate[0] - 1e-9 || sum.winRate > target.winRate[1] + 1e-9))
    problems.push(`win rate ${pct(sum.winRate)} outside ${pct(target.winRate[0])} to ${pct(target.winRate[1])}`);
  if (target.hpLeft && sum.wins > 0) {
    const lo = target.hpLeft[0] - target.hpTolerance, hi = target.hpLeft[1] + target.hpTolerance;
    if (sum.hpLeftWins < lo - 1e-9 || sum.hpLeftWins > hi + 1e-9) problems.push(`party HP left ${pct(sum.hpLeftWins)} outside ${pct(lo)} to ${pct(hi)}`);
  }
  if (target.kos && (sum.kos < target.kos[0] || sum.kos > target.kos[1])) warnings.push(`KOs ${fix(sum.kos, 2)} outside ${target.kos[0]} to ${target.kos[1]} (warning only)`);
  if (sum.timeouts) warnings.push(`${sum.timeouts} of ${sum.n} battles hit the round limit (counted as not won)`);
  return { status: problems.length ? 'fail' : 'pass', problems, warnings };
}

/** Run the balance suite. Returns { ok, campaigns: [...] }. */
export async function runBalance(opts = {}) {
  const targets = readJson('targets.json');
  const policy = readJson('policy.json');
  const sim = await loadModule(join(QA, 'balance', 'sim.mjs'));
  const ids = opts.campaigns?.length ? opts.campaigns : campaignFolders();
  const pool = opts.pool ?? new BattlePool();
  const out = { ok: true, campaigns: [], errors: [] };
  for (const id of ids) {
    if (!campaignExists(id)) { out.errors.push(`campaign "${id}" has no content/${id}/campaign.json`); out.ok = false; continue; }
    const { files, catalog } = readCampaign(id);
    const loaded = sim.loadCampaign(id, files, catalog);
    if (loaded.stub) { out.campaigns.push({ id, stub: true, encounters: [] }); continue; }
    // A building campaign is validated by `validate-content` but is not playable, so there is nothing to battle yet.
    if (loaded.building) {
      const stale = Object.keys(targets.campaigns?.[id] ?? {});
      if (stale.length) { out.errors.push(`targets.json: ${id} is a building campaign (not playable), so its targets (${stale.join(', ')}) cannot run yet`); out.ok = false; }
      out.campaigns.push({ id, stub: false, building: true, encounters: [] });
      continue;
    }
    if (!loaded.ok) { out.errors.push(`campaign "${id}" does not compile (npm run validate-content shows why)`); out.ok = false; continue; }
    const encIds = sim.encounterIds();
    const known = new Set(encIds);
    for (const stale of Object.keys(targets.campaigns?.[id] ?? {})) if (stale !== 'measureOnly' && !known.has(stale)) { out.errors.push(`targets.json: ${id}/${stale} is not an encounter in the campaign`); out.ok = false; }
    const rows = [];
    for (const encId of encIds) {
      if (opts.encounter && opts.encounter !== encId) continue;
      const entry = targets.campaigns?.[id]?.[encId] ?? {};
      const enc = sim.activeCampaign().encounters[encId];
      const target = resolveTarget(targets, id, encId, enc.difficulty);
      const wanted = entry.party ?? enc.party ?? sim.startParty();
      const heroStarts = enc.heroStarts.length;
      const party = wanted.slice(0, Math.max(1, heroStarts));
      const n = opts.n ?? entry.n ?? targets.defaults.n;
      const t0 = Date.now();
      const results = await pool.battles({ campaign: { id }, encounterId: encId, party, n, opts: { policy, seedBase: targets.defaults.seedBase, maxRounds: targets.defaults.maxRounds } });
      const sum = summarize(results);
      const verdict = judge(sum, target);
      if (wanted.length > party.length) verdict.warnings.push(`party of ${wanted.length} cut to ${party.length}: the encounter has ${heroStarts} hero start tile(s)`);
      if (verdict.status === 'fail') out.ok = false;
      rows.push({ id: encId, party, target, ...verdict, summary: sum, ms: Date.now() - t0 });
    }
    out.campaigns.push({ id, stub: false, encounters: rows });
  }
  if (!opts.pool) await pool.close();
  return out;
}

export function formatBalance(res) {
  const lines = [];
  for (const e of res.errors) lines.push(`  ERROR ${e}`);
  for (const c of res.campaigns) {
    lines.push(`  campaign ${c.id}${c.stub ? ' (stub: no encounters yet)' : c.building ? ' (building: not playable, not run)' : ''}`);
    for (const r of c.encounters) {
      const s = r.summary;
      const tag = r.status === 'measure' ? 'measure-only' : r.status.toUpperCase();
      const goal = r.target?.winRate ? ` target ${pct(r.target.winRate[0])}-${pct(r.target.winRate[1])}${r.target.tier ? ` (${r.target.tier})` : ''}` : '';
      lines.push(`    ${r.id}: ${tag}  win ${pct(s.winRate)} [${pct(s.winCi[0])}-${pct(s.winCi[1])}] of ${s.n}${goal}  rounds ${fix(s.rounds)}  KOs ${fix(s.kos, 2)}  HP left (wins) ${pct(s.hpLeftWins)}`);
      lines.push(`      party ${r.party.map((p) => `${p.hero} L${p.level}`).join(', ')};  XP/hero ${s.heroes.map((h) => `${h.id} ${fix(h.xp, 0)}`).join(', ')}`);
      for (const p of r.problems) lines.push(`      FAIL: ${p}`);
      for (const w of r.warnings) lines.push(`      warn: ${w}`);
    }
  }
  return lines.join('\n');
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('qa/balance/run.mjs')) {
  const argv = process.argv.slice(2);
  const arg = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
  const res = await runBalance({ campaigns: arg('--campaign') ? [arg('--campaign')] : undefined, encounter: arg('--encounter'), n: arg('--n') ? Number(arg('--n')) : undefined });
  console.log(argv.includes('--json') ? JSON.stringify(res, null, 1) : formatBalance(res));
  process.exit(res.ok ? 0 : 1);
}
