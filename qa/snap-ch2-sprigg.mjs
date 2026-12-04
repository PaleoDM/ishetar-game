// Review shots for Sprigg the guest and the Spirit Guardians cast (piece 7), headless on its own Vite server and a fake clock like the
// screenshot gate. Never touches anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch2-sprigg.mjs [party|fight|cast]   writes .snaps/ch2-piece7/*.png
//     party-panel-razr.png, party-page-sprigg-razr.png   the town with Sprigg in the guest seat, then his page from the pause menu's Party
//     fight-*.png                                         a test fight with Sprigg in the party casting Spore Shot on a zombie (real aim and cutaway)
//     cast-spirit-guardians-*.png                         Lyra casting Spirit Guardians: the cutaway headed by the zone, with the zone's own effect
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-piece7');
mkdirSync(out, { recursive: true });
const razr = { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true };
const ONLY = process.argv[2] ?? '';
const FIELD = `window.game.scene.getScene('Field')`;

const server = await startServer();
const browser = await chromium.launch();
const errors = [];

async function boot(url) {
  const ctx = await browser.newContext({ ...razr, reducedMotion: 'no-preference' });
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

/** Put Sprigg in the guest seat the way the guestJoin event does, and optionally replace the roster. */
const SPRIGG_IN = async (roster) => {
  const m = await import('/src/engine/session.ts');
  const r = await import('/src/rules/index.ts');
  if (roster) m.session.party = roster.map(([id, level]) => r.newHeroProgress(id, level));
  m.session.guest = r.newHeroProgress('sprigg', 4);
  m.session.flags.guest_sprigg_joined = true;
  m.session.flags.guest_sprigg_left = false;
};

if (!ONLY || ONLY === 'party') {
  const { ctx, s } = await boot('/?scene=field&map=ishetar-town&spot=start&seed=7&campaign=ishetar');
  // the opening: press through until the field is free (twice, 900 ms apart, as the gate's pressThrough does)
  const free = async () => (await s.eval(`window.game.scene.isActive('Field') && !window.game.scene.isActive('Cutscene') && ${FIELD}.ui !== true`));
  for (let i = 0; i < 80; i++) {
    if ((await free()) && (await s.advance(900), await free())) break;
    await s.key('Enter', { after: 350 });
  }
  await s.advance(600);
  await s.eval(SPRIGG_IN);
  await s.advance(600);
  writeFileSync(join(out, 'party-panel-razr.png'), await s.shot('panel'));
  await s.key('Tab', { after: 500 });
  await s.key('Enter', { after: 500 }); // Party
  await s.advance(300);
  writeFileSync(join(out, 'party-list-razr.png'), await s.shot('list'));
  for (let i = 0; i < 5; i++) await s.key('ArrowDown', { after: 250 }); // the sixth entry: Sprigg
  await s.key('Enter', { after: 500 });
  await s.advance(300);
  writeFileSync(join(out, 'party-page-sprigg-razr.png'), await s.shot('page'));
  await ctx.close();
  console.log('party ok');
}

if (!ONLY || ONLY === 'fight') {
  const { ctx, s } = await boot('/?scene=title&campaign=ishetar');
  await s.eval(SPRIGG_IN, [['vicas', 4]]);
  await s.eval(async () => {
    const m = await import('/src/campaign/index.ts');
    const enc = m.campaign().encounters['training-arena'];
    enc.enemies = [{ monster: 'zombie', x: 6, y: 7 }];
    window.game.scene.start('Battle', { encounterId: 'training-arena' });
  });
  await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 30000, what: 'the battle to load' });
  await s.advance(1500);
  writeFileSync(join(out, 'fight-open-razr.png'), await s.shot('open'));
  // pass turns until it is Sprigg's (he is the slowest): Vicas waits
  for (let i = 0; i < 60; i++) {
    const st = await s.eval(() => ({ mode: window.__battle.mode, turn: window.__battle.state.turn?.unitId }));
    if (st.mode === 'menu' && st.turn === 'sprigg') break;
    if (st.mode === 'menu') await s.eval(() => window.__battle.onCommand('wait', 0));
    else await s.key('Enter', { hold: 60, after: 200 });
    await s.advance(500);
  }
  await s.advance(1500); // the turn's own set-up (camera, menu) before driving it
  console.log('turn', await s.eval(() => `${window.__battle.state.turn?.unitId} ${window.__battle.mode}`));
  await s.eval(async () => {
    const m = await import('/src/campaign/index.ts');
    const b = window.__battle;
    const z = b.state.units.find((u) => u.id.startsWith('zombie'));
    b.cutawaysOn = true;
    b.openCommand(0);
    b.startAim(m.getAbility('spore-shot'));
    b.setCursor(z.x, z.y);
  });
  await s.advance(300);
  writeFileSync(join(out, 'fight-aim-razr.png'), await s.shot('aim'));
  await s.key('Enter');
  await s.until(`window.game.scene.isActive('Cutaway')`, { timeout: 5000, what: 'the cutaway to start' });
  let at = 0;
  for (const [label, want] of [['f1', 590 + 55 + 20], ['f2', 590 + 110 + 20]]) {
    await s.advance(want - at);
    at = want;
    writeFileSync(join(out, `fight-spore-shot-${label}.png`), await s.shot(`spore-${label}`, { settle: false }));
  }
  for (let i = 0; i < 20 && (await s.eval(`window.game.scene.isActive('Cutaway')`)); i++) {
    await s.advance(400);
    if (i === 3) writeFileSync(join(out, 'fight-spore-shot-late.png'), await s.shot('spore-late', { settle: false }));
    await s.key('Enter', { hold: 60, after: 300 });
  }
  await s.advance(600);
  writeFileSync(join(out, 'fight-after-razr.png'), await s.shot('after'));
  await ctx.close();
  console.log('fight ok');
}

if (!ONLY || ONLY === 'cast') {
  const { ctx, s } = await boot('/?scene=title&campaign=ishetar');
  await s.eval(async () => {
    const m = await import('/src/engine/session.ts');
    const r = await import('/src/rules/index.ts');
    m.session.party = [r.newHeroProgress('lyra', 5)];
    const c = await import('/src/campaign/index.ts');
    c.campaign().encounters['training-arena'].enemies = [{ monster: 'skeleton-soldier', x: 5, y: 3 }];
    window.game.scene.start('Battle', { encounterId: 'training-arena' });
  });
  await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 30000, what: 'the battle to load' });
  await s.advance(1500);
  for (let i = 0; i < 40; i++) {
    const st = await s.eval(() => ({ mode: window.__battle.mode, turn: window.__battle.state.turn?.unitId }));
    if (st.mode === 'menu' && st.turn === 'lyra') break;
    await s.key('Enter', { hold: 60, after: 300 });
    await s.advance(400);
  }
  // the real rules result through the real bridge, played by the real cutaway scene
  await s.eval(async () => {
    const r = await import('/src/rules/index.ts');
    const br = await import('/src/engine/battle/cutawayBridge.ts');
    const b = window.__battle;
    const res = r.resolveAction(b.state, 'lyra', { type: 'ability', abilityId: 'spirit-guardians' }, r.createRng(1));
    const req = br.cutawayFor(b.state, res, res.targets[0]);
    window.__cutawayDone = false;
    window.game.scene.pause('Battle');
    window.game.scene.start('Cutaway', req);
  });
  await s.until(`window.game.scene.isActive('Cutaway')`, { timeout: 5000, what: 'the cutaway to start' });
  let at = 0;
  for (const [label, want] of [['f1', 700 + 70 + 20], ['f2', 700 + 140 + 20], ['result', 2400]]) {
    await s.advance(want - at);
    at = want;
    writeFileSync(join(out, `cast-spirit-guardians-${label}.png`), await s.shot(`sg-${label}`, { settle: false }));
  }
  await ctx.close();
  console.log('cast ok');
}

if (errors.length) console.log('page errors:', errors.slice(0, 5));
await browser.close();
await server.close();
