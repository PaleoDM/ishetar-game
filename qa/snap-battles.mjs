// One-off review shots (Q-26b): each Chapter 1 battle's opening board on the Razr profile, plus a whole-map overview.
//   node qa/snap-battles.mjs [encounter-id ...]     writes .snaps/q26b/<id>-razr.png and <id>-razr-map.png
// Headless, on its own Vite server and a fake clock like the screenshot gate. Never touches anyone's browser or port 5174.
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const IDS = ['south-gate', 'ogre-toll', 'oracles-shrine', 'hellhound-den', 'maple-tree'];
const ids = process.argv.slice(2).length ? process.argv.slice(2) : IDS;
const out = join(ROOT, '.snaps', 'q26b');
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
    await s.until(`window.__battle?.state?.turn || window.__battle?.mode === 'menu'`, { timeout: 30000, what: `${id} to be ready` }).catch(() => {});
    await s.advance(600);
    writeFileSync(join(out, `${id}-razr.png`), await s.shot('open'));
    // the whole map at once: pull the camera back to fit the grid
    await s.eval(() => {
      const b = window.__battle;
      const cam = b.cameras.main;
      const w = b.state.width * 24, h = b.state.height * 24;
      const z = Math.min(256 / w, 192 / h);
      cam.setZoom(z);
      cam.centerOn(w / 2, h / 2);
    });
    await s.advance(100);
    writeFileSync(join(out, `${id}-razr-map.png`), await s.shot('map', { settle: true }));
    if (errors.length) console.log(id, 'page errors:', errors.slice(0, 3));
    else console.log(id, 'ok');
    await ctx.close();
  }
} finally {
  await browser.close();
  await server.close();
}
