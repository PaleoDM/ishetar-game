// Review shots for Chapter 2's monsters and effects (piece 6), headless on its own Vite server and a fake clock like the screenshot
// gate. Never touches anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch2-monsters.mjs            writes .snaps/ch2-piece6/*.png
//     monsters-map-razr.png, monsters-map-a.png / -b.png   a test fight on the training arena with the twelve new monsters (and their map sprites)
//     fx-<ability>-<frame>.png                              each new ability's attack scene with its new effect (the cutaway scene, two effect frames)
//     flurry-aim-first-razr.png, flurry-aim-razr.png        Vicas's Flurry of Blows: the first blow's aim, then the per-blow aim step with its hint line
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-piece6');
mkdirSync(out, { recursive: true });
const razr = { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true };

const ONLY = process.argv[2] ?? '';
const NEW = ['skeleton-soldier', 'skeleton-archer', 'zombie', 'restless-spirit', 'mocking-reflection', 'wraith', 'ghoul', 'ghast', 'burning-lieutenant', 'shieldbearer', 'torchbearer', 'erinyes'];

const server = await startServer();
const browser = await chromium.launch();
const errors = [];

/** A fresh page on the training arena with its encounter rewritten by `edit(encounter)` before the battle starts. */
async function open(edit, extra = '') {
  const ctx = await browser.newContext({ ...razr, reducedMotion: 'no-preference' });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(e.message));
  await page.clock.install({ time: 0 });
  await page.clock.pauseAt(1000);
  await page.goto(`${server.url}/?scene=title&campaign=ishetar`);
  const s = new Session(page, errors);
  await s.booted();
  await s.advance(500);
  await s.eval(async (src) => {
    const m = await import('/src/campaign/index.ts');
    const enc = m.campaign().encounters['training-arena'];
    // eslint-disable-next-line no-new-func
    new Function('enc', src)(enc);
    window.game.scene.start('Battle', { encounterId: 'training-arena' });
  }, `(${edit.toString()})(enc)`);
  await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 30000, what: 'the battle to load' });
  await s.until(`window.__battle?.state?.turn || window.__battle?.mode === 'menu'`, { timeout: 30000, what: 'the battle to be ready' }).catch(() => {});
  await s.advance(600);
  return { ctx, page, s };
}

// ---- 1. the test fight: all twelve on the training arena
if (!ONLY || ONLY === 'fight') {
  const { ctx, s } = await open((enc) => {
    const names = ['skeleton-soldier', 'skeleton-archer', 'zombie', 'restless-spirit', 'mocking-reflection', 'wraith', 'ghoul', 'ghast', 'burning-lieutenant', 'shieldbearer', 'torchbearer', 'erinyes'];
    const xs = [1, 3, 5, 7, 9, 10];
    enc.enemies = names.map((monster, i) => ({ monster, x: xs[i % 6], y: i < 6 ? 1 : 3 }));
  });
  writeFileSync(join(out, 'monsters-open-razr.png'), await s.shot('open'));
  for (const [name, cx, cy] of [['a', 6, 2], ['b', 6, 4]]) {
    await s.eval(([x, y]) => {
      const b = window.__battle;
      b.cameras.main.setZoom(1);
      b.cameras.main.centerOn(x * 24, y * 24);
    }, [cx, cy]);
    await s.advance(100);
    writeFileSync(join(out, `monsters-map-${name}.png`), await s.shot(`map-${name}`, { settle: true }));
  }
  await s.eval(() => {
    const b = window.__battle;
    const w = b.state.width * 24, h = b.state.height * 24;
    b.cameras.main.setZoom(Math.min(256 / w, 192 / h));
    b.cameras.main.centerOn(w / 2, h / 2);
  });
  await s.advance(100);
  writeFileSync(join(out, 'monsters-map-razr.png'), await s.shot('whole', { settle: true }));
  await ctx.close();
  console.log('test fight ok');
}

// ---- 2. each new ability's attack scene with its new effect
if (!ONLY || ONLY === 'fx') {
  const { ctx, s } = await open((enc) => {
    enc.enemies = [{ monster: 'zombie', x: 5, y: 2 }];
  });
  const CASES = [
    // [ability, kind, left, right, attackerSide, fx start ms, frame ms]
    ['spirit-guardians', 'spell', 'lyra', 'skeleton-soldier', 'left', 700, 70],
    ['flame-sphere', 'spell', 'lyra', 'burning-lieutenant', 'right', 700, 70],
    ['paralyzing-tongue', 'attack', 'vicas', 'ghoul', 'right', 590, 55],
    ['spore-shot', 'attack', 'zombie', 'sprigg', 'right', 590, 55],
    ['thorn-whip', 'attack', 'thump', 'zombie', 'left', 590, 55],
    ['fear', 'spell', 'azrael', 'mocking-reflection', 'right', 700, 70],
  ];
  for (const [ability, kind, left, right, side, t0, fm] of CASES) {
    // Sprigg is not a hero in the data yet (piece 7), so his side of the scene is a plain left-facing figure
    const heroSide = ability === 'spore-shot';
    await s.eval(async ([ability, kind, left, right, side, heroSide]) => {
      const m = await import('/src/campaign/index.ts');
      const art = await import('/src/engine/art.ts');
      const br = await import('/src/engine/battle/cutawayBridge.ts');
      const c = m.campaign();
      const fig = (id, sideName) => {
        const isHero = !!c.heroes[id];
        const artId = isHero ? id : (c.monsters[id]?.art ?? id);
        const cc = art.characterArt(artId);
        return { name: id, battleKey: art.battleKey(artId), body: cc.body, side: sideName, hpBefore: 20, hpAfter: 14, maxHp: 24 };
      };
      let L, R;
      if (heroSide) {
        // Sprigg's pellet comes from the left: a figure on the left, the zombie on the right
        L = { ...fig('sprigg', 'hero'), hpBefore: 20, hpAfter: 20 };
        R = fig('zombie', 'enemy');
      } else {
        L = fig(left, 'hero');
        R = fig(right, 'enemy');
      }
      const ab = c.abilities[ability];
      const attackerLeft = heroSide ? true : side === 'left';
      const req = {
        left: L, right: R, attackerSide: attackerLeft ? 'left' : 'right',
        ability: { name: ab.name, kind, fx: art.fxArt(ab.fx) },
        outcome: { rollText: kind === 'attack' ? 'd20 15 +5 = 20 vs DEF 12' : 'SAVE d20 6 +1 = 7 vs MAG 13', resultText: kind === 'attack' ? 'HIT!' : 'FAILED SAVE', damage: 6, crit: false, missed: false },
        backdrop: art.backdropArt('field'),
      };
      window.__cutawayDone = false;
      window.game.events.once('cutaway-done', () => (window.__cutawayDone = true));
      window.game.scene.stop('Cutaway');
      window.game.scene.pause('Battle');
      window.game.scene.start('Cutaway', req);
    }, [ability, kind, left, right, side, heroSide]);
    await s.until(`window.game.scene.isActive('Cutaway')`, { timeout: 5000, what: 'the cutaway to start' });
    const started = await s.eval(() => window.game.scene.getScene('Cutaway').time.now);
    void started;
    // frame 1 and frame 2 of the effect
    let at = 0;
    for (const [label, frame] of [['f1', 1], ['f2', 2]]) {
      const want = t0 + fm * frame + 20;
      await s.advance(want - at);
      at = want;
      writeFileSync(join(out, `fx-${ability}-${label}.png`), await s.shot(`${ability}-${label}`, { settle: false }));
    }
    await s.eval(() => window.game.scene.stop('Cutaway'));
    console.log('fx', ability, 'ok');
  }
  await ctx.close();
}

// ---- 3. Vicas's Flurry of Blows at the per-blow aim step, with the hint line
if (!ONLY || ONLY === 'flurry') {
  const { ctx, s } = await open((enc) => {
    enc.party = [{ hero: 'vicas', level: 5 }];
    enc.enemies = [{ monster: 'zombie', x: 5, y: 8 }, { monster: 'skeleton-soldier', x: 6, y: 9 }, { monster: 'ghast', x: 4, y: 9 }];
  });
  for (let i = 0; i < 40; i++) {
    const st = await s.eval(() => ({ mode: window.__battle.mode, turn: window.__battle.state.turn?.unitId, round: window.__battle.state.round }));
    console.log(i, JSON.stringify(st));
    if (st.mode === 'menu' && st.turn === 'vicas') break;
    await s.key('Enter', { hold: 60, after: 400 });
    await s.advance(600);
  }
  // The practice party is the session's, at level 1: make Vicas the level 5 who has Flurry of Blows equipped, with Ki to spend
  await s.eval(() => {
    const v = window.__battle.state.units.find((u) => u.id === 'vicas');
    v.level = 5;
    v.abilities = ['punch', 'flurry-of-blows'];
    v.mana = v.maxMana = 6;
    v.hp = v.maxHp = 40;
    window.__battle.syncAll?.();
  });
  const mode = () => s.eval(() => window.__battle.mode);
  // the first blow: aim at the zombie to his north and press A (the result is shown in the box with the cutaway off)
  await s.eval(async () => {
    const m = await import('/src/campaign/index.ts');
    const b = window.__battle;
    b.cutawaysOn = false;
    b.openCommand(0);
    b.startAim(m.getAbility('flurry-of-blows'));
    b.setCursor(5, 8);
  });
  await s.advance(300);
  writeFileSync(join(out, 'flurry-aim-first-razr.png'), await s.shot('first-blow-aim'));
  await s.key('Enter');
  let seen = '';
  for (let i = 0; i < 60; i++) {
    const st = await s.eval(() => ({ mode: window.__battle.mode, flurry: window.__battle.state.turn?.flurry ?? null }));
    seen = JSON.stringify(st);
    if (st.mode === 'aim' && st.flurry) break;
    if (st.mode === 'busy') await s.key('Enter', { hold: 60, after: 300 });
    else await s.advance(200);
  }
  console.log('after the first blow:', seen);
  await s.advance(300);
  writeFileSync(join(out, 'flurry-aim-razr.png'), await s.shot('flurry-aim'));
  await ctx.close();
}

if (errors.length) console.log('page errors:', errors.slice(0, 5));
await browser.close();
await server.close();
