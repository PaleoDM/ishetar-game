// Review shots for Chapter 2's road (piece 8), headless on its own Vite server and a fake clock like the screenshot gate. Never touches
// anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch2-road.mjs [town|vale|card]   writes .snaps/ch2-piece8/*.png
//     pinto-town-*.png      Ishetar with Pinto and his wagon north of the well
//     pinto-ask-*.png       his three lines, then Yes / No
//     arrive-line-*.png     the Red Vale Pass (says nothing since D-391; the aroma line moved to the village)
//     vale-entry-*.png      the party at the entry square on the Red Vale map (razr and desktop)
//     vale-turnback-*.png   Pinto's turn-back line
//     save-card-red-vale.png  Miss Tibbets's save screen with a save in the Red Vale
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-piece8');
mkdirSync(out, { recursive: true });
const SIZES = {
  razr: { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true },
  desktop: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 },
};
const ONLY = process.argv[2] ?? '';
const FIELD = `window.game.scene.getScene('Field')`;
const server = await startServer();
const browser = await chromium.launch();
const errors = [];

async function open(size, url) {
  const ctx = await browser.newContext({ ...SIZES[size], reducedMotion: 'no-preference' });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(e.message));
  await page.clock.install({ time: 0 });
  await page.clock.pauseAt(1000);
  await page.goto(`${server.url}${url}`);
  const s = new Session(page, errors);
  await s.booted();
  await s.advance(500);
  return { ctx, page, s };
}
const free = (s) => s.eval(`window.game.scene.isActive('Field') && !window.game.scene.isActive('Cutscene') && ${FIELD}.ui !== true && !${FIELD}.transitioning`);
async function settled(s) {
  for (let i = 0; i < 60; i++) {
    if ((await free(s)) && (await s.advance(900), await free(s))) return;
    await s.key('Enter', { after: 350 });
  }
  throw new Error('the field never freed');
}
const where = (s) => s.eval(`import('/src/engine/session.ts').then((m) => ({ ...m.session.position, chapter: m.session.chapter, flags: Object.keys(m.session.flags).filter((f) => m.session.flags[f]).join(',') }))`);
const steps = async (s, keys) => {
  for (const k of keys) await s.key(k, { after: 420 });
  await s.advance(500);
};

if (!ONLY || ONLY === 'town') {
  for (const size of ['razr', 'desktop']) {
    const { ctx, s } = await open(size, '/?debug=1&at=c2-town&seed=7&campaign=ishetar');
    await settled(s);
    // north gate (14,4) -> down to the library road, east along it, down the road to the square's top
    await steps(s, ['ArrowDown', 'ArrowDown', 'ArrowDown', 'ArrowRight', 'ArrowRight', 'ArrowRight', 'ArrowRight', 'ArrowRight', 'ArrowDown', 'ArrowDown', 'ArrowDown', 'ArrowDown']);
    console.log(size, JSON.stringify(await where(s)));
    writeFileSync(join(out, `pinto-town-${size}.png`), await s.shot('town'));
    if (size === 'razr') {
      await s.key('Enter', { after: 600 });
      await s.advance(1200);
      writeFileSync(join(out, 'pinto-line-1-razr.png'), await s.shot('line1', { settle: false }));
      for (let i = 0; i < 3; i++) { await s.advance(3500); await s.key('Enter', { after: 600 }); }
      await s.advance(3500);
      writeFileSync(join(out, 'pinto-ask-razr.png'), await s.shot('ask', { settle: false }));
    }
    await ctx.close();
  }
  console.log('town ok');
}

if (!ONLY || ONLY === 'vale') {
  // the pass: from the coast, one step onto the pass with escorting Pinto set
  {
    const { ctx, s } = await open('razr', '/?debug=1&at=world-after-hounds&seed=7&campaign=ishetar');
    await settled(s);
    await s.eval(`import('/src/engine/session.ts').then((m) => { m.session.chapter = 2; m.session.flags.escorting_pinto = true; })`);
    // stand beside the pass (9,1) on the coast and step onto it
    await s.eval(`${FIELD}.scene.restart({ map: 'world-map', spot: 'red-vale-back' })`).catch(() => {});
    await s.advance(1500);
    console.log('coast', JSON.stringify(await where(s)));
    await s.key('ArrowUp', { hold: 400, after: 300 });
    await s.until(`${FIELD}.ui === true`, { timeout: 5000, what: 'the arrival line' });
    await s.advance(2500);
    writeFileSync(join(out, 'arrive-line-razr.png'), await s.shot('arrive', { settle: false }));
    await ctx.close();
  }
  for (const size of ['razr', 'desktop']) {
    const { ctx, s } = await open(size, '/?debug=1&at=c2-red-vale&seed=7&campaign=ishetar');
    await settled(s);
    console.log(size, JSON.stringify(await where(s)));
    writeFileSync(join(out, `vale-entry-${size}.png`), await s.shot('entry'));
    if (size === 'razr') {
      // walk north until the stop turns the party back: (5,23) up to row 20, then the road on to row 19
      await steps(s, ['ArrowUp', 'ArrowUp', 'ArrowUp', 'ArrowUp']);
      await s.advance(1500);
      writeFileSync(join(out, 'vale-turnback-razr.png'), await s.shot('turnback', { settle: false }));
      console.log('after', JSON.stringify(await where(s)));
      await s.key('Enter', { after: 600 });
      await s.advance(1500);
      writeFileSync(join(out, 'vale-turnback-after-razr.png'), await s.shot('turnback-after', { settle: false }));
    }
    await ctx.close();
  }
  console.log('vale ok');
}

if (!ONLY || ONLY === 'card') {
  const { ctx, page, s } = await open('razr', '/?scene=title&seed=7&campaign=ishetar');
  await s.eval(async () => {
    const save = await import('/src/engine/save.ts');
    const sess = await import('/src/engine/session.ts');
    const cp = await import('/src/campaign/index.ts');
    const dc = await import('/src/engine/devCheckpoints.ts');
    const c = cp.campaign();
    const s2 = dc.checkpointSession(c, dc.findCheckpoint(c, 'c2-red-vale'));
    sess.replaceSession(s2);
    save.writeSave(save.browserStorage(), s2, c, 1);
  });
  await page.reload();
  await s.booted();
  await s.advance(500);
  await s.until(`window.game.scene.isActive('Title')`, { what: 'the title' });
  await s.advance(2000);
  await s.key('Enter');
  await s.until(`window.game.scene.isActive('Saves')`, { what: 'save select' });
  await s.advance(1200);
  for (let i = 0; i < 3; i++) { await s.advance(3500); await s.key('Enter', { after: 500 }); }
  await s.advance(3500);
  writeFileSync(join(out, 'save-card-red-vale.png'), await s.shot('saves'));
  await ctx.close();
  console.log('card ok');
}

if (errors.length) console.log('page errors:', errors.slice(0, 5));
await browser.close();
await server.close();
