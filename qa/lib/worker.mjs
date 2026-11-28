// Worker thread for the QA battle pool (lib/pool.mjs). Loads the rules engine through Vite's module runner,
// compiles whichever campaign a job names (cached), and runs a slice of seeded battles.
import { parentPort } from 'node:worker_threads';
import { join } from 'node:path';
import { QA, readCampaign, readFolder } from './content.mjs';
import { loadModule } from './engine.mjs';
import { buildFixture } from '../balance/fixtures/powercurve.mjs';

const sim = await loadModule(join(QA, 'balance', 'sim.mjs'));
let loaded = null;

function ensure(spec) {
  const key = `${spec.id}|${spec.fixture ? 'fixture' : ''}|${spec.rulesFrom ?? ''}|${spec.xpAtOne ? 'x1' : ''}`;
  if (loaded === key) return;
  const { files, catalog } = readCampaign(spec.id);
  let base = files;
  let own = null;
  if (spec.rulesFrom) {
    // The measurement fixture runs under another campaign's own content: its rules base (rules, movement, terrain, conditions,
    // zones) and, in buildFixture, its five heroes and abilities.
    own = readFolder(spec.rulesFrom);
    base = { ...files };
    for (const f of ['rules.json', 'movement.json', 'terrain.json', 'conditions.json', 'zones.json']) base[f] = own[f];
    // xpAtOne: measure XP at X = 1, the basis of the guide's P (12.1), whatever X(L) and kill multipliers the campaign sets.
    if (spec.xpAtOne) base['rules.json'] = { ...base['rules.json'], xp: { ...base['rules.json'].xp, valueByEnemyLevel: [], killBonusByProfile: {} } };
  }
  if (spec.fixture && !own) throw new Error('the measurement fixture needs rulesFrom: the campaign folder whose heroes and rules it measures');
  const r = sim.loadCampaign(spec.id, spec.fixture ? buildFixture(base, own, catalog) : base, catalog);
  if (!r.ok) throw new Error(`campaign ${spec.id} does not compile: ${r.errors.join('; ')}`);
  loaded = key;
}

parentPort.on('message', (job) => {
  try {
    ensure(job.campaign);
    const results = [];
    for (let i = job.from; i < job.to; i++) results.push(sim.runBattle(job.encounterId, job.party, { ...job.opts, seed: `${job.opts.seedBase}:${job.encounterId}:${i}` }));
    parentPort.postMessage({ id: job.id, results });
  } catch (e) {
    parentPort.postMessage({ id: job.id, error: String(e?.stack ?? e) });
  }
});
