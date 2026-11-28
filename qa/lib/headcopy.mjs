// `verify --head`: run the whole gate against a clean copy of HEAD, so another agent's uncommitted (and possibly broken)
// files in the shared checkout cannot fail it, and your own uncommitted work cannot pass it. The copy is a temporary git
// worktree outside the project folder, with the checkout's node_modules linked in (not reinstalled). It is always removed,
// on success, failure, Ctrl-C and kill. The copy's qa/out (summary, report, screenshot diffs) is copied back into this
// checkout's qa/out, so the usual paths still work.
import { execFileSync, spawn } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, mkdtempSync, rmSync, symlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { ROOT } from './content.mjs';
import { acquire } from './lock.mjs';

const git = (args, cwd = ROOT) => execFileSync('git', args, { cwd, stdio: ['ignore', 'pipe', 'pipe'] }).toString().trim();

/** Run `node qa/verify.mjs <args>` inside a clean worktree of HEAD. Resolves to the child's exit code. */
export async function runInHeadCopy(args, log = console.log) {
  const release = await acquire(log); // one verify at a time per checkout, as for a normal run
  const tmp = mkdtempSync(join(tmpdir(), 'ishetar-verify-head-'));
  const copy = join(tmp, 'ishetar');
  let added = false;
  const cleanup = () => {
    try { cpSync(join(copy, 'qa', 'out'), join(ROOT, 'qa', 'out'), { recursive: true, force: true, filter: (p) => !p.endsWith('.verify.lock') }); } catch { /* nothing was written */ }
    if (added) { try { git(['worktree', 'remove', '--force', copy]); } catch { /* removed below */ } }
    rmSync(tmp, { recursive: true, force: true });
    try { git(['worktree', 'prune']); } catch { /* not fatal */ }
    release();
  };
  const onSignal = (sig) => () => { cleanup(); process.exit(sig === 'SIGINT' ? 130 : 143); };
  process.once('SIGINT', onSignal('SIGINT'));
  process.once('SIGTERM', onSignal('SIGTERM'));
  try {
    const head = git(['rev-parse', '--short', 'HEAD']);
    git(['worktree', 'add', '--detach', '--quiet', copy, 'HEAD']);
    added = true;
    if (existsSync(join(ROOT, 'node_modules'))) symlinkSync(join(ROOT, 'node_modules'), join(copy, 'node_modules'), 'dir');
    mkdirSync(join(copy, 'qa', 'out'), { recursive: true });
    log(`verify --head: a clean copy of HEAD ${head} in ${copy} (your uncommitted files are not in it)`);
    return await new Promise((resolve) => {
      const p = spawn(process.execPath, [join(copy, 'qa', 'verify.mjs'), ...args], { cwd: copy, stdio: 'inherit', env: { ...process.env, VERIFY_HEAD_COPY: '1' } });
      p.on('close', (code) => resolve(code ?? 1));
      p.on('error', () => resolve(1));
    });
  } finally {
    cleanup();
  }
}
