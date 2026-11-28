// One verify at a time per working tree: agents share the tree and its qa/out folder, so a second run waits
// (up to 15 minutes) for the first instead of overwriting its report and diffs. A lock whose process died is taken over.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA } from './content.mjs';

const DIR = join(QA, 'out', '.verify.lock');
const alive = (pid) => { try { process.kill(pid, 0); return true; } catch (e) { return e.code === 'EPERM'; } };

export async function acquire(log = () => {}) {
  mkdirSync(join(QA, 'out'), { recursive: true });
  const deadline = Date.now() + 15 * 60_000;
  let told = false;
  for (;;) {
    try {
      mkdirSync(DIR);
      writeFileSync(join(DIR, 'pid'), String(process.pid));
      return () => rmSync(DIR, { recursive: true, force: true });
    } catch (e) {
      if (e.code !== 'EEXIST') throw e;
      let pid = 0;
      try { pid = Number(readFileSync(join(DIR, 'pid'), 'utf8')); } catch { /* being created */ }
      if (pid && !alive(pid)) { rmSync(DIR, { recursive: true, force: true }); continue; }
      if (Date.now() > deadline) throw new Error(`another verify (pid ${pid}) held the lock for 15 minutes`);
      if (!told) { log(`another verify is running (pid ${pid}); waiting for it to finish...`); told = true; }
      await new Promise((r) => setTimeout(r, 2000));
    }
  }
}
