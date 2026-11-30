// npm run verify: the one-command gate. Every agent runs it before calling work finished; unattended overnight
// runs use it as the pass/fail. No human, no visible browser: headless Chromium on a fake clock, battles in Node.
//
//   npm run verify                         everything (static, balance, power-curve report, screenshots)
//   npm run verify -- --quick              static only (typecheck, tests, validate-content, the Combat Guide's staleness check)
//   npm run verify -- --update-baselines   accept the current screenshots as the new baselines (also: npm run baselines)
//   --head                                 run the gate against a clean copy of HEAD (a temporary git worktree), so other
//                                          agents' uncommitted files cannot fail it. Use this for per-item checks. Also: npm run verify:head
//   --only static|balance|abilities|powercurve|pacing|screens   run just those steps (comma list)
//   --campaign <id>                        balance: one campaign folder only
// Exit code 1 on any gated failure: static, balance targets, screenshots. The power-curve report never fails the
// gate by its numbers (it is a report), only by crashing.
import { spawn, execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { QA, ROOT } from './lib/content.mjs';
import { acquire } from './lib/lock.mjs';
import { BattlePool } from './lib/pool.mjs';

const argv = process.argv.slice(2);
if (argv.includes('--head')) {
  if (argv.includes('--update-baselines')) { console.error('verify --head: baselines are updated from the working tree, not from HEAD (run it without --head)'); process.exit(2); }
  const { runInHeadCopy } = await import('./lib/headcopy.mjs');
  process.exit(await runInHeadCopy(argv.filter((a) => a !== '--head')));
}
const flag = (k) => argv.includes(k);
const arg = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
const quick = flag('--quick');
const update = flag('--update-baselines');
const only = arg('--only')?.split(',');
const want = (id) => (only ? only.includes(id) : id === 'static' || !quick);
const OUT = join(QA, 'out');
const LOGS = join(OUT, 'logs');
const fmt = (ms) => (ms >= 60000 ? `${Math.floor(ms / 60000)}m ${((ms % 60000) / 1000).toFixed(0)}s` : `${(ms / 1000).toFixed(1)}s`);
const log = (s = '') => console.log(s);

const steps = [];
const startedAt = new Date();
const t0 = Date.now();

function sh(cmd, args) {
  return new Promise((resolve) => {
    const p = spawn(cmd, args, { cwd: ROOT, env: { ...process.env, FORCE_COLOR: '0', NO_COLOR: '1', CI: '1' } });
    let out = '';
    p.stdout.on('data', (d) => (out += d));
    p.stderr.on('data', (d) => (out += d));
    p.on('close', (code) => resolve({ code: code ?? 1, out }));
    p.on('error', (e) => resolve({ code: 1, out: String(e) }));
  });
}

async function timed(id, title, gated, fn) {
  const s = Date.now();
  let r;
  try { r = await fn(); } catch (e) { r = { ok: false, error: String(e?.stack ?? e), lines: [] }; }
  const step = { id, title, gated, status: r.ok ? 'pass' : 'fail', ms: Date.now() - s, ...r };
  steps.push(step);
  log(`${step.status === 'pass' ? 'PASS' : 'FAIL'}  ${title}  (${fmt(step.ms)})`);
  for (const l of step.lines ?? []) log(l);
  if (r.error) log(`      ${r.error.split('\n')[0]}`);
  return step;
}

// ---- 1. static --------------------------------------------------------------------------------------------------
async function staticStep() {
  mkdirSync(LOGS, { recursive: true });
  const names = ['typecheck', 'test', 'validate-content', 'check:text', 'guide:check'];
  const subs = await Promise.all(names.map(async (name) => {
    const s = Date.now();
    const r = await sh('npm', ['run', '--silent', name]);
    writeFileSync(join(LOGS, `${name.replace(':', '-')}.log`), r.out);
    return { name, ok: r.code === 0, ms: Date.now() - s, tail: r.out.trim().split('\n').slice(-25), log: `qa/out/logs/${name.replace(':', '-')}.log` };
  }));
  const lines = subs.map((x) => `      ${x.ok ? 'ok  ' : 'FAIL'} ${x.name} (${fmt(x.ms)})${x.ok ? '' : ` log: ${x.log}`}`);
  for (const x of subs.filter((y) => !y.ok)) lines.push(...x.tail.slice(-8).map((l) => `        | ${l}`));
  return { ok: subs.every((x) => x.ok), subs, lines };
}

// ---- 2b. ability budgets ---------------------------------------------------------------------------------------------
async function abilitiesStep() {
  const { runAbilityChecks, formatAbilityChecks, markdown } = await import('./balance/abilities.mjs');
  const res = await runAbilityChecks();
  writeFileSync(join(OUT, 'ability-budgets.md'), markdown(res));
  return { ok: res.ok, res, lines: [formatAbilityChecks(res), '      report: qa/out/ability-budgets.md'] };
}

// ---- 2 and 3. balance and power-curve ------------------------------------------------------------------------------
let pool = null;
const getPool = () => (pool ??= new BattlePool());

async function balanceStep() {
  const { runBalance, formatBalance } = await import('./balance/run.mjs');
  const res = await runBalance({ pool: getPool(), campaigns: arg('--campaign') ? [arg('--campaign')] : undefined });
  const lines = formatBalance(res).split('\n').map((l) => `    ${l}`);
  return { ok: res.ok, res, lines };
}

async function powerCurveStep() {
  const { runPowerCurve } = await import('./balance/powercurve.mjs');
  const o = await runPowerCurve({ pool: getPool() });
  return { ok: true, headline: o.headline, report: 'qa/out/power-curve-measurements.md', lines: [`      ${o.headline}`, '      report: qa/out/power-curve-measurements.md (a report, not a gate)'] };
}

async function pacingStep() {
  const { runPacing } = await import('./balance/pacing.mjs');
  const o = await runPacing({ pool: getPool(), n: 24 });
  return { ok: true, headline: o.headline, report: 'qa/out/chapter-1-pacing.md', lines: [`      ${o.headline}`, '      report: qa/out/chapter-1-pacing.md (a report, not a gate)'] };
}

// ---- 4. screenshots ------------------------------------------------------------------------------------------------
async function screensStep() {
  const { runScreens, formatScreens } = await import('./screens/run.mjs');
  const res = await runScreens({ update });
  const counts = res.cases.reduce((m, c) => ((m[c.status] = (m[c.status] ?? 0) + 1), m), {});
  const lines = [`      ${Object.entries(counts).map(([k, v]) => `${v} ${k}`).join(', ')}`];
  for (const l of formatScreens(res).split('\n').slice(1)) if (!/^\s+PASS|^\s+WAITING|^\s+SKIPPED/.test(l) || /^\s{11}/.test(l)) lines.push(`    ${l}`);
  return { ok: res.ok, res, lines };
}

// ---- run ---------------------------------------------------------------------------------------------------------
const release = await acquire(log);
let head = '', dirty = 0;
try { head = execFileSync('git', ['rev-parse', '--short', 'HEAD'], { cwd: ROOT }).toString().trim(); dirty = execFileSync('git', ['status', '--porcelain'], { cwd: ROOT }).toString().split('\n').filter((l) => l && !/ node_modules\/?$/.test(l)).length; } catch { /* not a repo */ }
log(`verify${quick ? ' --quick' : ''}${update ? ' --update-baselines' : ''}  (HEAD ${head || '?'}, ${process.env.VERIFY_HEAD_COPY ? 'a clean copy' : `${dirty} uncommitted file${dirty === 1 ? '' : 's'}`})`);
mkdirSync(OUT, { recursive: true });
try {
  if (want('static')) await timed('static', 'Static: typecheck, test, validate-content', true, staticStep);
  if (want('balance')) await timed('balance', 'Balance: seeded battles vs targets', true, balanceStep);
  // Report only since D-208: the heroes' abilities are the user's original ones, not the power-curve budgets this step prices.
  if (want('abilities')) await timed('abilities', 'Abilities: budgets and hit/save odds (content/ishetar)', false, abilitiesStep);
  if (want('powercurve')) await timed('powercurve', 'Power-curve measurements (report)', false, powerCurveStep);
  // Report only (D-200): the Chapter 1 battles in order with the party carried through, the levels after each (D-207).
  if (want('pacing')) await timed('pacing', 'Chapter 1 pacing (report)', false, pacingStep);
  if (pool) await pool.close();
  if (want('screens')) await timed('screens', update ? 'Screenshots: UPDATING BASELINES' : 'Screenshots: headless Chromium vs baselines', true, screensStep);
} finally {
  release();
}

// ---- report ------------------------------------------------------------------------------------------------------
const totalMs = Date.now() - t0;
const failed = steps.filter((s) => s.status === 'fail' && (s.gated || s.error));
const ok = failed.length === 0;
const strip = ({ lines, res, ...rest }) => ({ ...rest, ...(res ? { detail: res } : {}) });
writeFileSync(join(OUT, 'verify-report.json'), JSON.stringify({ ok, startedAt: startedAt.toISOString(), totalMs, args: argv, node: process.version, git: { head, uncommittedFiles: dirty }, steps: steps.map(strip) }, null, 1));

const md = [];
md.push(`# verify: ${ok ? 'PASS' : 'FAIL'}`, '', `${startedAt.toISOString().slice(0, 19).replace('T', ' ')} UTC, ${fmt(totalMs)}, git HEAD ${head || '?'} with ${dirty} uncommitted file${dirty === 1 ? '' : 's'}${quick ? ', --quick (static only)' : ''}${update ? ', --update-baselines' : ''}.`, '');
md.push('| Step | Result | Time |', '| --- | --- | --- |', ...steps.map((s) => `| ${s.title} | ${s.status === 'pass' ? 'pass' : '**FAIL**'}${s.gated ? '' : ' (report only)'} | ${fmt(s.ms)} |`), '');
if (failed.length) {
  md.push('## What failed', '');
  for (const s of failed) {
    md.push(`### ${s.title}`, '');
    if (s.error) md.push(`The step crashed: \`${s.error.split('\n')[0]}\``, '');
    if (s.subs) for (const x of s.subs.filter((y) => !y.ok)) md.push(`- \`npm run ${x.name}\` failed. Full output: \`${x.log}\`. Last lines:`, '', '```', ...x.tail.slice(-10), '```', '');
    if (s.id === 'abilities') for (const p of s.res?.problems ?? []) md.push(`- ${p} (report: qa/out/ability-budgets.md)`);
    if (s.id === 'balance') {
      for (const e of s.res?.errors ?? []) md.push(`- ${e}`);
      for (const c of s.res?.campaigns ?? []) for (const r of c.encounters.filter((e) => e.status === 'fail')) md.push(`- **${c.id}/${r.id}**: ${r.problems.join('; ')} (n = ${r.summary.n}; targets in qa/balance/targets.json)`);
      md.push('');
    }
    if (s.id === 'screens') {
      for (const c of (s.res?.cases ?? []).filter((x) => x.status === 'fail')) {
        md.push(`- **${c.id}** [${c.profile}]${c.problems.length ? `: ${c.problems.join(' | ')}` : ''}`);
        for (const sh of c.shots.filter((x) => x.status !== 'pass')) md.push(sh.status === 'missing' ? `  - \`${sh.name}\`: no baseline yet. Look at \`${sh.actual}\`, then \`npm run baselines\` if it is right.` : `  - \`${sh.name}\`: ${sh.sizeMismatch ?? `${sh.diffPixels} px differ (${(sh.ratio * 100).toFixed(3)}%)`}. Diff \`${sh.diff}\`, actual \`${sh.actual}\`, expected \`${sh.expected}\`.`);
        const failShot = `qa/out/screens/${c.profile}/${c.id}--FAILED.png`;
        if (c.problems.length) md.push(`  - the page at the moment of failure: \`${failShot}\``);
      }
      md.push('', 'If the change was meant to alter the screen, review the actual images and run `npm run baselines`. Never accept a baseline you have not looked at.', '');
    }
  }
}
const bal = steps.find((s) => s.id === 'balance')?.res;
if (bal) {
  md.push('## Balance', '', '| Campaign / encounter | Result | Win rate (95% CI) | Target | Rounds | KOs | HP left (wins) |', '| --- | --- | --- | --- | --- | --- | --- |');
  for (const c of bal.campaigns) {
    if (c.stub) md.push(`| ${c.id} | stub | | no encounters yet | | | |`);
    if (c.building) md.push(`| ${c.id} | building | | not playable, not run | | | |`);
    for (const r of c.encounters) {
      const s = r.summary, p = (x) => `${(x * 100).toFixed(0)}%`;
      md.push(`| ${c.id}/${r.id} | ${r.status === 'measure' ? 'measure-only' : r.status} | ${p(s.winRate)} (${p(s.winCi[0])}-${p(s.winCi[1])}), n = ${s.n} | ${r.target?.winRate ? `${p(r.target.winRate[0])}-${p(r.target.winRate[1])}${r.target.tier ? ` ${r.target.tier}` : ' pin'}` : 'none'} | ${s.rounds.toFixed(1)} | ${s.kos.toFixed(2)} | ${p(s.hpLeftWins)} |`);
    }
  }
  md.push('');
}
const pc = steps.find((s) => s.id === 'powercurve');
if (pc?.headline) md.push('## Power-curve measurements (report, not a gate)', '', pc.headline + '.', '', `Full report: \`${pc.report}\`.`, '');
const pace = steps.find((s) => s.id === 'pacing');
if (pace?.headline) md.push('## Chapter 1 pacing (report, not a gate)', '', pace.headline + '.', '', `Full report: \`${pace.report}\`.`, '');
const sc = steps.find((s) => s.id === 'screens')?.res;
if (sc) {
  const counts = sc.cases.reduce((m, c) => ((m[c.status] = (m[c.status] ?? 0) + 1), m), {});
  md.push('## Screenshots', '', `${Object.entries(counts).map(([k, v]) => `${v} ${k}`).join(', ')}. Server: verify's own Vite on port ${sc.port}.`, '');
  for (const c of sc.cases.filter((x) => x.status === 'waiting' || x.status === 'skipped')) md.push(`- ${c.id} [${c.profile}]: ${c.status}, ${c.note}`);
  md.push('');
}
writeFileSync(join(OUT, 'verify-summary.md'), md.join('\n'));

log('');
log(`${ok ? 'VERIFY PASSED' : 'VERIFY FAILED'} in ${fmt(totalMs)}.  Summary: qa/out/verify-summary.md   Report: qa/out/verify-report.json`);
process.exit(ok ? 0 : 1);
