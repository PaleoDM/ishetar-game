// Review shots for Chapter 2's five fights (piece 10), headless on its own Vite server and a fake clock like the screenshot gate.
// Never touches anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch2-fights.mjs [1..5]     writes .snaps/ch2-piece10/
//     fight-N-open-razr.png / -desktop.png   the opening board with both sides placed
//     fight-N-map-razr.png                   the whole map, camera pulled back
//     fight-N-attack-razr.png / -desktop.png one attack scene showing the fight's backdrop
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-piece10');
mkdirSync(out, { recursive: true });
const SIZES = {
  razr: { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true },
  desktop: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 },
};
const ENC = ['great-pike-ambush', 'helm-faced-pool', 'braided-spear', 'breached-hollow', 'great-pike-release'];
const only = process.argv.slice(2).map(Number);
const nums = only.length ? only : [1, 2, 3, 4, 5];
const server = await startServer();
const browser = await chromium.launch();
const errors = [];
try {
  for (const n of nums) {
    for (const size of ['razr', 'desktop']) {
      const ctx = await browser.newContext({ ...SIZES[size], reducedMotion: 'no-preference' });
      const page = await ctx.newPage();
      page.on('pageerror', (e) => errors.push(`${n} ${size}: ${e.message}`));
      await page.clock.install({ time: 0 });
      await page.clock.pauseAt(1000);
      await page.goto(`${server.url}/?debug=1&at=c2-fight-${n}&campaign=ishetar`);
      const s = new Session(page, errors);
      await s.booted();
      await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 40000, what: `fight ${n} to load` });
      await s.until(`window.__battle?.state?.turn || window.__battle?.mode === 'menu'`, { timeout: 30000, what: 'ready' }).catch(() => {});
      await s.advance(900);
      writeFileSync(join(out, `fight-${n}-open-${size}.png`), await s.shot('open'));
      const info = await s.eval(() => {
        const st = window.__battle.state;
        return { heroes: st.units.filter((u) => u.side === 'hero').length, enemies: st.units.filter((u) => u.side === 'enemy').length, offstage: st.units.filter((u) => u.side === 'enemy' && u.offstage).length };
      });
      console.log(`fight ${n} ${size}`, JSON.stringify(info));
      if (size === 'razr') {
        await s.eval(() => {
          const b = window.__battle;
          const w = b.state.width * 24, h = b.state.height * 24;
          b.cameras.main.setZoom(Math.min(256 / w, 192 / h));
          b.cameras.main.centerOn(w / 2, h / 2);
        });
        await s.advance(100);
        writeFileSync(join(out, `fight-${n}-map-razr.png`), await s.shot('map', { settle: true }));
      }
      // one attack scene on this fight's backdrop
      await s.eval(async (encId) => {
        const m = await import('/src/campaign/index.ts');
        const art = await import('/src/engine/art.ts');
        const c = m.campaign();
        const fig = (id, side) => {
          const isHero = !!c.heroes[id];
          const artId = isHero ? id : (c.monsters[id]?.art ?? id);
          const cc = art.characterArt(artId);
          return { name: id, battleKey: art.battleKey(artId), body: cc.body, side, hpBefore: 20, hpAfter: 14, maxHp: 24 };
        };
        const enc = c.encounters[encId];
        const foe = enc.enemies[0].monster;
        const req = {
          left: fig('vicas', 'hero'), right: fig(foe, 'enemy'), attackerSide: 'left',
          ability: { name: 'Punch', kind: 'attack', fx: art.fxArt(c.abilities['punch'].fx) },
          outcome: { rollText: 'd20 15 +5 = 20 vs DEF 12', resultText: 'HIT!', damage: 6, crit: false, missed: false },
          backdrop: art.backdropArt(enc.backdrop),
        };
        window.game.scene.pause('Battle');
        window.game.scene.start('Cutaway', req);
      }, ENC[n - 1]);
      await s.until(`window.game.scene.isActive('Cutaway')`, { timeout: 5000, what: 'the cutaway' });
      await s.advance(900);
      writeFileSync(join(out, `fight-${n}-attack-${size}.png`), await s.shot('attack', { settle: false }));
      await ctx.close();
    }
  }
} finally {
  await browser.close();
  await server.close();
}
console.log(errors.length ? `page errors: ${errors.slice(0, 5).join(' | ')}` : 'no page errors');
