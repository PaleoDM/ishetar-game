// A small worker-thread pool for simulated battles. Seeds are indexed (`seedBase:encounter:i`), so results are
// identical whatever the scheduling: same inputs, same numbers, on any machine, with any worker count.
import os from 'node:os';
import { Worker } from 'node:worker_threads';
import { fileURLToPath } from 'node:url';

const WORKER = fileURLToPath(new URL('./worker.mjs', import.meta.url));

export class BattlePool {
  constructor(size = Math.max(1, Math.min(10, os.availableParallelism() - 2))) {
    this.size = size;
    this.workers = [];
    this.idle = [];
    this.queue = [];
    this.pending = new Map();
    this.seq = 0;
    for (let i = 0; i < size; i++) {
      const w = new Worker(WORKER);
      w.on('message', (msg) => {
        const p = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        this.idle.push(w);
        if (msg.error) p.reject(new Error(msg.error)); else p.resolve(msg.results);
        this.pump();
      });
      w.on('error', (e) => { for (const p of this.pending.values()) p.reject(e); this.pending.clear(); });
      this.workers.push(w);
      this.idle.push(w);
    }
  }

  pump() {
    while (this.idle.length && this.queue.length) {
      const w = this.idle.pop();
      const { job, resolve, reject } = this.queue.shift();
      this.pending.set(job.id, { resolve, reject });
      w.postMessage(job);
    }
  }

  chunk(job) {
    return new Promise((resolve, reject) => { this.queue.push({ job: { ...job, id: ++this.seq }, resolve, reject }); this.pump(); });
  }

  /**
   * n seeded battles of `encounterId`. campaign = { id, fixture? }, opts = { policy, seedBase, maxRounds }.
   * Returns the results in seed order.
   */
  async battles({ campaign, encounterId, party, n, opts }) {
    const step = Math.max(1, Math.ceil(n / (this.size * 2)));
    const parts = [];
    for (let from = 0; from < n; from += step) parts.push(this.chunk({ campaign, encounterId, party, from, to: Math.min(n, from + step), opts }));
    return (await Promise.all(parts)).flat();
  }

  /** n seeded chains (a party carried through `order`, the encounter ids; see sim.runChain). Returns the chains in seed order. */
  async chains({ campaign, order, start, n, opts }) {
    const step = Math.max(1, Math.ceil(n / (this.size * 2)));
    const parts = [];
    for (let from = 0; from < n; from += step) parts.push(this.chunk({ campaign, chain: { order, start }, from, to: Math.min(n, from + step), opts }));
    return (await Promise.all(parts)).flat();
  }

  async close() { await Promise.all(this.workers.map((w) => w.terminate())); }
}
