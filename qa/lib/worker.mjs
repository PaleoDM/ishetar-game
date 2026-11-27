// Worker thread for the QA battle pool (lib/pool.mjs). Loads the rules engine through Vite's module runner,
// compiles whichever campaign a job names (cached), and runs a slice of seeded battles.
import { parentPort } from 'node:worker_threads';
import { join } from 'node:path';
import { QA, readCampaign } from './content.mjs';
import { loadModule } from './engine.mjs';
import { buildFixture } from '../balance/fixtures/powercurve.mjs';

const sim = await loadModule(join(QA, 'balance', 'sim.mjs'));
let loaded = null;

function ensure(spec) {
  const key = `${spec.id}|${spec.fixture ? 'fixture' : ''}`;
  if (loaded === key) return;
  const { files, catalog } = readCampaign(spec.id);
  const r = sim.loadCampaign(spec.id, spec.fixture ? buildFixture(files) : files, catalog);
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
