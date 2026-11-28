// Headless screenshot gate. Starts verify's own Vite server, drives the game in headless Chromium on a fake clock,
// compares screenshots with the baselines in qa/baselines/, and writes diffs to qa/out/screens/.
//   node qa/screens/run.mjs [--update-baselines] [--case id] [--profile razr]
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { chromium } from 'playwright';
import { QA, ROOT } from '../lib/content.mjs';
import { startServer } from '../lib/server.mjs';
import { compare } from './compare.mjs';
import { Session, waitExpr } from './session.mjs';
import { scripts } from './scripts.mjs';

const BASELINES = join(QA, 'baselines');
const OUT = join(QA, 'out', 'screens');
const rel = (p) => p.slice(ROOT.length);

/**
 * True when every entry is committed in git HEAD: a case that waits on another agent's commit. An entry is a path, or
 * "path::text" when the committed file must also contain that text (routes.ts exists, but may not know ?scene=title yet).
 */
function landed(entries = []) {
  return entries.every((entry) => {
    const [file, needle] = entry.split('::');
    try {
      const text = execFileSync('git', ['show', `HEAD:${file}`], { cwd: ROOT, stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 1 << 26 }).toString();
      return !needle || text.includes(needle);
    } catch { return false; }
  });
}

/** Seeded Math.random, so the few places that flicker with it are the same every run. */
const SEEDED_RANDOM = `(() => { let a = 0x2f6e2b1; Math.random = () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; })();`;

async function runCase(browser, baseUrl, cfg, c, profileId, opts) {
  const profile = cfg.profiles[profileId];
  const started = Date.now();
  const res = { id: c.id, profile: profileId, status: 'pass', problems: [], shots: [], ms: 0, retried: false };
  for (let attempt = 0; attempt < 2; attempt++) {
    const errors = [];
    const ctx = await browser.newContext({ ...profile, reducedMotion: 'no-preference' });
    const page = await ctx.newPage();
    page.on('pageerror', (e) => errors.push(`page error: ${e.message}`));
    page.on('console', (m) => m.type() === 'error' && errors.push(`console error: ${m.text()}`));
    page.on('requestfailed', (r) => errors.push(`request failed: ${r.url().replace(baseUrl, '')} (${r.failure()?.errorText})`));
    const nav = [];
    page.on('framenavigated', (f) => f === page.mainFrame() && nav.push(f.url()));
    const s = new Session(page, errors);
    try {
      await page.addInitScript(SEEDED_RANDOM);
      await page.clock.install({ time: 0 });
      await page.clock.pauseAt(1000); // from here game time only moves when a step advances it
      if (c.url) await page.goto(baseUrl + c.url);
      await s.booted();
      if (c.script) await scripts[c.script](s, c);
      for (const step of c.steps ?? []) await runStep(s, step);
      if (nav.length > 1) throw Object.assign(new Error(`the page reloaded ${nav.length - 1} time(s) during the case (dev server re-optimising?)`), { infra: true });
      res.problems = errors.slice(0, 5);
      res.shots = s.shots;
      await ctx.close();
      break;
    } catch (e) {
      res.shots = s.shots;
      const infra = e.infra || /Timeout|Target page|browser has been closed|net::/.test(String(e.message));
      await page.screenshot({ path: join(OUT, profileId, `${c.id}--FAILED.png`) }).catch(() => {});
      await ctx.close().catch(() => {});
      if (infra && attempt === 0) { res.retried = true; continue; } // one retry for infrastructure hiccups only, never for diffs or page errors
      res.status = 'fail';
      res.problems = [String(e.message).split('\n')[0], ...errors.slice(0, 3)];
      break;
    }
  }
  if (res.status !== 'fail' && res.problems.length) res.status = 'fail'; // any page or console error fails the case

  // ---- compare / update baselines
  const shots = [];
  for (const sh of res.shots) {
    const file = join(BASELINES, profileId, `${c.id}--${sh.name}.png`);
    const tol = { ...cfg.defaults.tolerance, ...(c.tolerance ?? {}), ...(sh.tolerance ?? {}) };
    const item = { name: sh.name, baseline: rel(file), status: 'pass' };
    if (opts.update && res.status === 'pass') {
      const had = existsSync(file);
      if (!had || !readFileSync(file).equals(sh.buf)) {
        const same = had && compare(sh.buf, readFileSync(file), tol, sh.mask).ok;
        if (!same) { mkdirSync(dirname(file), { recursive: true }); writeFileSync(file, sh.buf); item.status = had ? 'updated' : 'new'; }
      }
    } else if (!existsSync(file)) {
      item.status = 'missing';
      res.status = 'fail';
      mkdirSync(join(OUT, profileId), { recursive: true });
      writeFileSync(join(OUT, profileId, `${c.id}--${sh.name}.actual.png`), sh.buf);
      item.actual = rel(join(OUT, profileId, `${c.id}--${sh.name}.actual.png`));
    } else {
      const base = readFileSync(file);
      const r = compare(sh.buf, base, tol, sh.mask);
      item.diffPixels = r.diffPixels; item.ratio = r.ratio;
      if (!r.ok) {
        const d = join(OUT, profileId, `${c.id}--${sh.name}`);
        mkdirSync(join(OUT, profileId), { recursive: true });
        writeFileSync(`${d}.actual.png`, sh.buf);
        writeFileSync(`${d}.expected.png`, base);
        if (r.diffPng) writeFileSync(`${d}.diff.png`, r.diffPng);
        Object.assign(item, { status: 'diff', actual: rel(`${d}.actual.png`), expected: rel(`${d}.expected.png`), diff: r.diffPng ? rel(`${d}.diff.png`) : null, sizeMismatch: r.sizeMismatch });
        res.status = 'fail';
      }
    }
    shots.push(item);
  }
  res.shots = shots;
  if (res.status === 'pass' && shots.some((x) => x.status === 'new' || x.status === 'updated')) res.status = 'updated';
  res.ms = Date.now() - started;
  return res;
}

async function runStep(s, step) {
  if ('advance' in step) return s.advance(step.advance);
  if ('waitFor' in step) return s.until(waitExpr(step.waitFor), { timeout: step.timeout, what: JSON.stringify(step.waitFor) });
  if ('pressUntil' in step) {
    // Press a key (default Enter) until the state expression holds: how a press-to-advance scene is walked to a known state.
    const expr = waitExpr(step.pressUntil);
    for (let i = 0; i < (step.max ?? 40); i++) {
      if (await s.eval(`!!(${expr})`)) return;
      await s.key(step.press ?? 'Enter', { after: step.after ?? 300 });
    }
    if (await s.eval(`!!(${expr})`)) return;
    throw new Error(`still waiting for ${JSON.stringify(step.pressUntil)} after ${step.max ?? 40} presses`);
  }
  if ('key' in step) return s.key(step.key, { hold: step.hold, after: step.after });
  if ('eval' in step) return s.eval(step.eval);
  if ('expect' in step) { if (!(await s.eval(`!!(${step.expect})`))) throw new Error(`expectation failed: ${step.message ?? step.expect}`); return; }
  if ('shot' in step) return s.shot(step.shot, { tolerance: step.tolerance, mask: step.mask });
  throw new Error(`unknown step ${JSON.stringify(step)}`);
}

/** Run the screenshot cases. opts: { update, only (case id), profile, concurrency }. */
export async function runScreens(opts = {}) {
  const cfg = JSON.parse(readFileSync(join(QA, 'screens.json'), 'utf8'));
  const t0 = Date.now();
  const out = { ok: true, port: null, cases: [], ms: 0 };
  const jobs = [];
  for (const c of cfg.cases) {
    if (opts.only && c.id !== opts.only) continue;
    for (const p of c.profiles ?? cfg.defaults.profiles) {
      if (opts.profile && p !== opts.profile) continue;
      if (c.enabled === false) { out.cases.push({ id: c.id, profile: p, status: 'skipped', note: c.note ?? 'disabled', shots: [], problems: [], ms: 0 }); continue; }
      if (c.waitsFor && !landed(c.waitsFor)) { out.cases.push({ id: c.id, profile: p, status: 'waiting', note: `waiting for a commit of ${c.waitsFor.map((w) => w.replace('::', ' containing ')).join(', ')}`, shots: [], problems: [], ms: 0 }); continue; }
      jobs.push([c, p]);
    }
  }
  if (!opts.only && !opts.profile && !opts.update) rmSync(OUT, { recursive: true, force: true });
  for (const p of Object.keys(cfg.profiles)) mkdirSync(join(OUT, p), { recursive: true });
  const server = await startServer();
  out.port = server.port;
  const browser = await chromium.launch();
  try {
    // Warm the dev server (dependency pre-bundling, first transforms) so no case pays for it or sees a reload.
    const warm = await browser.newContext(cfg.profiles[Object.keys(cfg.profiles)[0]]);
    const wp = await warm.newPage();
    await wp.goto(`${server.url}/?scene=field`);
    await wp.waitForFunction(() => typeof window.game?.scene?.isActive === 'function', null, { timeout: 90000 }).catch(() => {});
    await wp.waitForTimeout(500);
    await warm.close();
    let next = 0;
    const worker = async () => {
      while (next < jobs.length) {
        const [c, p] = jobs[next++];
        out.cases.push(await runCase(browser, server.url, cfg, c, p, opts));
      }
    };
    await Promise.all(Array.from({ length: Math.min(opts.concurrency ?? 4, jobs.length || 1) }, worker));
  } finally {
    await browser.close();
    await server.close();
  }
  out.cases.sort((a, b) => `${a.id}/${a.profile}`.localeCompare(`${b.id}/${b.profile}`));
  out.ok = out.cases.every((c) => c.status !== 'fail');
  out.ms = Date.now() - t0;
  return out;
}

export function formatScreens(res) {
  const lines = [`  server: own Vite on port ${res.port}`];
  for (const c of res.cases) {
    lines.push(`  ${c.status.toUpperCase().padEnd(8)} ${c.id} [${c.profile}] ${c.ms ? `${(c.ms / 1000).toFixed(1)}s` : ''}${c.note ? ` (${c.note})` : ''}${c.retried ? ' (retried once after an infrastructure hiccup)' : ''}`);
    for (const p of c.problems) lines.push(`           ${p}`);
    for (const s of c.shots) {
      if (s.status === 'diff') lines.push(`           ${s.name}: ${s.sizeMismatch ?? `${s.diffPixels} px differ (${(s.ratio * 100).toFixed(3)}%)`}  diff: ${s.diff ?? 'n/a'}  actual: ${s.actual}  expected: ${s.expected}`);
      else if (s.status === 'missing') lines.push(`           ${s.name}: no baseline (${s.baseline}); review ${s.actual}, then npm run baselines`);
      else if (s.status === 'new' || s.status === 'updated') lines.push(`           ${s.name}: baseline ${s.status}`);
    }
  }
  return lines.join('\n');
}

if (process.argv[1]?.endsWith('qa/screens/run.mjs')) {
  const argv = process.argv.slice(2);
  const arg = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
  const res = await runScreens({ update: argv.includes('--update-baselines'), only: arg('--case'), profile: arg('--profile') });
  console.log(formatScreens(res));
  process.exit(res.ok ? 0 : 1);
}
