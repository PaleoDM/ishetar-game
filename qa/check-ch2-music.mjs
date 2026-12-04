// Chapter 2 piece 13: a headless map or fight load asks the audio service for the right track (the service's state is enough; nothing is heard).
//   node qa/check-ch2-music.mjs
import { chromium } from 'playwright';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const FIELD = `window.game.scene.getScene('Field')`;
const server = await startServer();
const browser = await chromium.launch();
const errors = [];
let bad = 0;
const music = (s) => s.eval(`import('/src/audio/index.ts').then((m) => m.audio.currentMusic)`);
async function open(at) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 900 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(e.message));
  await page.clock.install({ time: 0 });
  await page.clock.pauseAt(1000);
  await page.goto(`${server.url}/?debug=1&at=${at}&seed=7&campaign=ishetar`);
  const s = new Session(page, errors);
  await s.booted();
  await s.advance(3000);
  return { ctx, s };
}
const expectMusic = async (label, s, want) => {
  const got = await music(s);
  const ok = got === want;
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${label}: ${got} (want ${want})`);
};
let r = await open('c2-red-vale');
await expectMusic('the Red Vale map', r.s, 'red-vale');
await r.s.eval(`${FIELD}.scene.restart({ map: 'great-pike', spot: 'from-vale' })`).catch(() => {});
await r.s.advance(2500);
await expectMusic('the Great Pike field map carries on', r.s, 'red-vale');
await r.ctx.close();
r = await open('c2-village');
await expectMusic('the village', r.s, 'vegepygmy-village');
await r.ctx.close();
for (const [at, want] of [['c2-fight-1', 'battle'], ['c2-fight-2', 'battle'], ['c2-fight-3', 'battle'], ['c2-fight-4', 'battle'], ['c2-fight-5', 'great-pike-release']]) {
  r = await open(at);
  await expectMusic(`${at}`, r.s, want);
  await r.ctx.close();
}
console.log(errors.length ? `page errors: ${errors.slice(0, 5).join(' | ')}` : 'no page errors');
await browser.close();
await server.close();
process.exit(bad || errors.length ? 1 : 0);
