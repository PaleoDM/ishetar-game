// Balance check for a "building" campaign (content/ishetar), which the verify gate skips because it is not playable.
// Compiles an in-memory copy as playable (a start and defeat spot added; story files dropped; art ids it lacks mapped to made-up
// keys) and runs the same seeded battles and tier bands as qa/balance/run.mjs.
//   node qa/balance/measure-building.mjs [encounter,encounter] [n] [variant]
// variant "burst": South Gate's spined-devil burst wave arrives at round 5 (the event wave never fires in a headless run).
// variant "sparks": the Oracle's Shrine without its round-3 spark wave. Not a gate: Q-17 makes ishetar playable and the real gate takes over.
import { join } from 'node:path';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const ROOT = fileURLToPath(new URL('../../', import.meta.url)).replace(/\/$/, '');
const { QA, readCampaign } = await import(ROOT + '/qa/lib/content.mjs');
const { loadModule } = await import(ROOT + '/qa/lib/engine.mjs');
const { summarize } = await import(ROOT + '/qa/balance/stats.mjs');
const sim = await loadModule(join(QA, 'balance', 'sim.mjs'));
const targets = JSON.parse(readFileSync(join(QA, 'balance', 'targets.json'), 'utf8'));
const policy = JSON.parse(readFileSync(join(QA, 'balance', 'policy.json'), 'utf8'));
const only = process.argv[2] ? process.argv[2].split(',') : null;
const n = Number(process.argv[3] ?? 100);
const variant = process.argv[4] ?? '';
const { files, catalog } = readCampaign('ishetar');
const f = { ...files };
const { notes, ...man } = files['campaign.json'];
f['campaign.json'] = { ...man, status: 'playable', start: { map: 'ishetar-town', spot: 'start', party: ['vicas', 'azrael', 'lyra', 'thump', 'rooker'].map((hero) => ({ hero, level: 1 })) }, defeatSpot: { map: 'ishetar-town', spot: 'start' } };
for (const k of Object.keys(f)) if (k.startsWith('dialogue/') || k.startsWith('events') || k === 'npcs.json' || k === 'illustrations.json') delete f[k];
const cat = JSON.parse(JSON.stringify(catalog));
for (const c of files['conditions.json']) cat.icons[c.icon] = 'icon-x';
for (const z of files['zones.json']) cat.overlays[z.overlay] = 'overlay-x';
// optional variant: the burst wave's lemures present from the start (the spined devil bursting at once), to bound the event wave
if (variant === 'burst') for (const k of Object.keys(f)) if (k === 'encounters/south-gate.json') { const e = JSON.parse(JSON.stringify(f[k])); e.waves[0].trigger = { type: 'round', round: 5 }; f[k] = e; }
if (variant === 'sparks') for (const k of Object.keys(f)) if (k === 'encounters/oracles-shrine.json') { const e = JSON.parse(JSON.stringify(f[k])); e.waves = []; f[k] = e; }
const r = sim.loadCampaign('ishetar', f, cat);
if (!r.ok) { console.error(r.errors.join('\n')); process.exit(1); }
const pct = (x) => (x * 100).toFixed(0) + '%';
for (const id of sim.encounterIds()) {
  if (only && !only.includes(id)) continue;
  const enc = sim.activeCampaign().encounters[id];
  const party = (enc.party ?? sim.startParty()).slice(0, enc.heroStarts.length);
  const res = sim.runMany(id, party, n, { policy, seedBase: targets.defaults.seedBase, maxRounds: targets.defaults.maxRounds });
  const s = summarize(res);
  const t = targets.tiers[enc.difficulty ?? 'normal'];
  const lo = t.hpLeft[0] - t.hpTolerance, hi = t.hpLeft[1] + t.hpTolerance;
  const ok = s.winRate >= t.winRate[0] && s.winRate <= t.winRate[1] && (s.wins === 0 || (s.hpLeftWins >= lo && s.hpLeftWins <= hi));
  console.log(`${ok ? 'PASS' : 'FAIL'} ${id} [${enc.difficulty}] L${party[0].level} win ${pct(s.winRate)} (${pct(s.winCi[0])}-${pct(s.winCi[1])}) band ${pct(t.winRate[0])}-${pct(t.winRate[1])} | HP left ${pct(s.hpLeftWins)} band ${pct(lo)}-${pct(hi)} | KOs ${s.kos.toFixed(2)} (${t.kos[0]}-${t.kos[1]}) | rounds ${s.rounds.toFixed(1)} timeouts ${s.timeouts}`);
}
