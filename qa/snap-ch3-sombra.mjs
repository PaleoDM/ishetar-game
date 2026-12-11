// Review shots for Sombra's Magic Missile (2026-12-10 playtest: it played no attack scene), headless on its own Vite server and a fake
// clock like the screenshot gate. Never touches anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch3-sombra.mjs        writes .snaps/ch3-fixes/magic-missile-*.png
//     a test fight with Sombra in the guest seat casting Magic Missile on a Redcap (real aim, real bridge, real cutaway)
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch3-fixes');
mkdirSync(out, { recursive: true });
const razr = { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true };
const server = await startServer();
const browser = await chromium.launch();
const errors = [];

const ctx = await browser.newContext({ ...razr, reducedMotion: 'no-preference' });
const page = await ctx.newPage();
page.on('pageerror', (e) => errors.push(e.message));
await page.clock.install({ time: 0 });
await page.clock.pauseAt(1000);
await page.goto(`${server.url}/?scene=title&campaign=ishetar`);
const s = new Session(page, errors);
await s.booted();
await s.advance(500);
await s.eval(async () => {
  const m = await import('/src/engine/session.ts');
  const r = await import('/src/rules/index.ts');
  m.session.party = [r.newHeroProgress('vicas', 5)];
  m.session.guest = r.newHeroProgress('sombra', 5);
  const c = await import('/src/campaign/index.ts');
  c.campaign().encounters['training-arena'].enemies = [{ monster: 'redcap', x: 6, y: 7 }];
  window.game.scene.start('Battle', { encounterId: 'training-arena' });
});
await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 30000, what: 'the battle to load' });
await s.advance(1500);
for (let i = 0; i < 60; i++) {
  const st = await s.eval(() => ({ mode: window.__battle.mode, turn: window.__battle.state.turn?.unitId }));
  if (st.mode === 'menu' && st.turn === 'sombra') break;
  if (st.mode === 'menu') await s.eval(() => window.__battle.onCommand('wait', 0));
  else await s.key('Enter', { hold: 60, after: 200 });
  await s.advance(500);
}
await s.advance(1500);
console.log('turn', await s.eval(() => `${window.__battle.state.turn?.unitId} ${window.__battle.mode}`));
await s.eval(async () => {
  const m = await import('/src/campaign/index.ts');
  const b = window.__battle;
  const me = b.state.units.find((u) => u.id === 'sombra');
  const foe = b.state.units.find((u) => u.side !== 'hero' && !u.knockedOut);
  // stand her two squares from the Redcap so Magic Missile reaches
  me.x = foe.x - 2;
  me.y = foe.y;
  b.syncAll?.();
  b.cutawaysOn = true;
  b.openCommand(0);
  b.startAim(m.getAbility('magic-missile'));
  b.setCursor(foe.x, foe.y);
});
await s.advance(300);
writeFileSync(join(out, 'magic-missile-aim.png'), await s.shot('aim'));
await s.key('Enter');
await s.until(`window.game.scene.isActive('Cutaway')`, { timeout: 5000, what: 'the cutaway to start' });
let at = 0;
for (const [label, want] of [['f1', 600], ['f2', 760], ['f3', 1100], ['result', 2200]]) {
  await s.advance(want - at);
  at = want;
  writeFileSync(join(out, `magic-missile-${label}.png`), await s.shot(`mm-${label}`, { settle: false }));
}
for (let i = 0; i < 20 && (await s.eval(`window.game.scene.isActive('Cutaway')`)); i++) {
  await s.advance(400);
  await s.key('Enter', { hold: 60, after: 300 });
}
await s.advance(600);
writeFileSync(join(out, 'magic-missile-after.png'), await s.shot('after'));
await ctx.close();
if (errors.length) console.log('page errors:', errors.slice(0, 5));
await browser.close();
await server.close();
console.log('magic missile ok');
