// PM parity check (foundation sprint, mini-phase 2): plays the slice on the new engine in a
// headless Chromium sized like the user's Motorola Razr (inner screen), and saves screenshots to
// .snaps/parity/. A starting point for the QA gate in mini-phase 3, not the gate itself.
// Usage: dev server running on 5174, then `node qa/pm-parity.mjs`.
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const BASE = process.env.BASE || 'http://localhost:5174';
// fileURLToPath, not .pathname: the project path has spaces, which .pathname would URL-encode.
const OUT = fileURLToPath(new URL('../.snaps/parity/', import.meta.url));
mkdirSync(OUT, { recursive: true });

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true });
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
const wait = (ms) => page.waitForTimeout(ms);
const shot = (n) => page.screenshot({ path: `${OUT}${n}.png` });
const key = async (k, hold = 60) => { await page.keyboard.down(k); await wait(hold); await page.keyboard.up(k); await wait(160); };
const log = [];

// ---- Field: spawn, the Sage, the shrine prompt
await page.goto(`${BASE}/?scene=field&campaign=slice`);
await wait(3500);
await shot('01-field');
await key('ArrowRight'); await wait(300); await key('Enter'); await wait(1400);
await shot('02-sage');
for (let i = 0; i < 10; i++) { await key('Enter'); await wait(350); }
await shot('03-after-sage');

// ---- Battle: drive Wren through the scene's own command functions; Enter advances everything else
await page.goto(`${BASE}/?scene=battle&seed=7&campaign=slice`);
await wait(3500);
const info = () => page.evaluate(() => {
  const s = window.__battle;
  if (!s || !s.state || !s.state.turn) return { mode: 'loading', outcome: 'ongoing' };
  return { mode: s.mode, turn: s.state.turn.unitId, round: s.state.round, outcome: s.state.outcome, cut: s.game.scene.isActive('Cutaway') };
});
let cutShots = 0, heroTurns = 0, enters = 0;
const t0 = Date.now();
while (Date.now() - t0 < 240000) {
  const i = await info();
  if (i.outcome && i.outcome !== 'ongoing') { log.push(`outcome ${i.outcome} at round ${i.round}`); break; }
  if (i.cut) {
    await wait(cutShots < 3 ? 1900 : 1500);
    if (cutShots < 3) await shot(`10-cutaway-${++cutShots}`);
    await key('Enter'); await wait(500); continue;
  }
  if (i.mode === 'menu' && i.turn === 'wren') {
    heroTurns++;
    const act = await page.evaluate((turnNo) => {
      const s = window.__battle;
      const w = s.state.units.find((u) => u.id === 'wren');
      const foes = s.state.units.filter((u) => u.side === 'enemy' && !u.knockedOut);
      const adj = (a, b) => Math.abs(a.x - b.x) + Math.abs(a.y - b.y) === 1;
      let target = foes.find((f) => adj(w, f));
      if (!target && !s.state.turn.moved) {
        s.onCommand('move', 0);
        const f = foes[0];
        const best = s.reach.slice().sort((a, b) => (Math.abs(a.x - f.x) + Math.abs(a.y - f.y)) - (Math.abs(b.x - f.x) + Math.abs(b.y - f.y)))[0];
        s.setCursor(best.x, best.y); s.confirmCursor();
        return 'moved';
      }
      if (target && !s.state.turn.acted) {
        if (turnNo > 2) target.hp = Math.min(target.hp, 3); // keep the run short once cutaways are seen
        return `attack:${target.id}:${target.x},${target.y}`;
      }
      s.onCommand('wait', 0);
      return 'wait';
    }, heroTurns);
    if (act.startsWith('attack')) {
      const [, , xy] = act.split(':'); const [x, y] = xy.split(',').map(Number);
      await page.evaluate(() => window.__battle.onCommand('ability', 1)); await wait(400);
      await key('Enter'); await wait(400); // Blade is first in the list
      await page.evaluate(([x, y]) => { const s = window.__battle; s.setCursor(x, y); s.confirmCursor(); }, [x, y]);
    }
    if (heroTurns === 1) await shot('05-hero-turn');
    log.push(`hero turn ${heroTurns}: ${act}`);
    await wait(1500);
    continue;
  }
  if (i.mode === 'busy' || i.mode === 'loading') { await key('Enter'); enters++; await wait(450); continue; }
  await wait(400);
}
await shot('20-battle-end');
for (let k = 0; k < 6; k++) { await key('Enter'); await wait(700); }
await wait(2500);
await shot('21-after-battle');

console.log(JSON.stringify({ log, heroTurns, cutShots, enters, errors: errors.slice(0, 10) }, null, 1));
await browser.close();
