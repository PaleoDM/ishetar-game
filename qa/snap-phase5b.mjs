// Phase 5b review frames: the South Gate's Meris line-up and the shrine's rescue, frame by frame, to qa/out/phase5b/.
//   node qa/snap-phase5b.mjs [south-gate|oracles-shrine]
// Headless, own Vite server, fake clock. Never touches anyone's browser or port 5174.
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const ids = process.argv.slice(2).length ? process.argv.slice(2) : ['south-gate', 'oracles-shrine'];
const out = join(ROOT, 'qa', 'out', 'phase5b');
mkdirSync(out, { recursive: true });
const razr = { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true };
const server = await startServer();
const browser = await chromium.launch();
try {
  for (const id of ids) {
    const errors = [];
    const ctx = await browser.newContext({ ...razr, reducedMotion: 'no-preference' });
    const page = await ctx.newPage();
    page.on('pageerror', (e) => errors.push(e.message));
    await page.clock.install({ time: 0 });
    await page.clock.pauseAt(1000);
    await page.goto(`${server.url}/?scene=battle&encounter=${id}&seed=7&campaign=ishetar`);
    const s = new Session(page, errors);
    await s.booted();
    await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 30000, what: `${id} to load` });
    let n = 0;
    const snap = async (tag) => writeFileSync(join(out, `${id}-${String(n++).padStart(2, '0')}-${tag}.png`), await s.shot(tag));
    // the intro: a frame per line until the first command menu
    for (let i = 0; i < 40 && !(await s.eval(`window.__battle?.mode === 'menu'`)); i++) {
      await s.advance(900);
      if (i < 12) await snap('intro');
      await s.key('Enter', { after: 100 });
    }
    // the win: every enemy down, then the victory scene as the end of a battle plays it
    await s.eval(`(() => { const b = window.__battle; b.closeMenu(); b.clearOverlays(); b.setHelp(null); b.mode = 'busy';
      for (const u of b.state.units) if (u.side === 'enemy') { u.hp = 0; u.knockedOut = true; }
      b.syncAll(); void b.clearFallenEnemies().then(() => b.story({ on: 'victoryScene', encounter: '${id}' })).then(() => { window.__vsDone = true; }); })()`);
    for (let i = 0; i < 60 && !(await s.eval(`window.__vsDone === true`)); i++) {
      await s.advance(500);
      await snap('victory');
      if (i % 3 === 2) await s.key('Enter', { after: 100 });
    }
    console.log(id, n, 'frames', errors.length ? errors.slice(0, 3) : 'ok');
    await ctx.close();
  }
} finally {
  await browser.close();
  await server.close();
}
