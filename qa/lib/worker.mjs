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
  const key = `${spec.id}|${spec.fixture ? 'fixture' : ''}|${spec.rulesFrom ?? ''}|${JSON.stringify(spec.xpPatch ?? '')}`;
  if (loaded === key) return;
  const { files, catalog } = readCampaign(spec.id);
  // An experiment (pacing.mjs --xp cap=8): patch the XP numbers of the campaign's rules.json before it compiles.
  if (spec.xpPatch) files['rules.json'] = { ...files['rules.json'], xp: { ...files['rules.json'].xp, action: { ...files['rules.json'].xp.action, ...spec.xpPatch } } };
  let base = files;
  let own = null;
  if (spec.rulesFrom) {
    // The measurement fixture runs under another campaign's own content: its rules base (rules, movement, terrain, conditions,
    // zones) and, in buildFixture, its five heroes and abilities.
    own = readFolder(spec.rulesFrom);
    base = { ...files };
    for (const f of ['rules.json', 'movement.json', 'terrain.json', 'conditions.json', 'zones.json']) base[f] = own[f];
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
    // A chain job (qa/balance/pacing.mjs): whole campaigns' battles in order, one result per seed.
    if (job.chain) {
      for (let i = job.from; i < job.to; i++) results.push(sim.runChain(job.chain.order, job.chain.start, i, job.opts));
      parentPort.postMessage({ id: job.id, results });
      return;
    }
    for (let i = job.from; i < job.to; i++) results.push(sim.runBattle(job.encounterId, job.party, { ...job.opts, seed: `${job.opts.seedBase}:${job.encounterId}:${i}` }));
    parentPort.postMessage({ id: job.id, results });
  } catch (e) {
    parentPort.postMessage({ id: job.id, error: String(e?.stack ?? e) });
  }
});
