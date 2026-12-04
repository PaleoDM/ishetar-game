// Review shots and the headless runs for Chapter 2 piece 11b, on its own Vite server and a fake clock like the screenshot gate.
// Never touches anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch2-finale.mjs [run|foot]   writes .snaps/ch2-piece11b/*.png
//     run  : from "Kareth met", the three sites in one order (Auto win), the release (talk, Kareth disappearing, the devils appearing, the Erinyes),
//            fight 5 (Auto win), the six lines on Kareth's map, the village's after lines, Sprigg's farewell (No, then Yes), the arrival in Ishetar
//     foot : from "the village after the release", leaving on foot with Sprigg in the party
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-piece11b');
mkdirSync(out, { recursive: true });
const RAZR = { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true };
const ONLY = process.argv[2] ?? '';
const FIELD = `window.game.scene.getScene('Field')`;
const server = await startServer();
const browser = await chromium.launch();
const errors = [];

async function open(url) {
  const ctx = await browser.newContext({ ...RAZR, reducedMotion: 'no-preference' });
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
  for (let i = 0; i < 80; i++) {
    if ((await free(s)) && (await s.advance(900), await free(s))) return;
    await s.key('Enter', { after: 350 });
  }
  await shot(s, 'stuck').catch(() => {});
  throw new Error(`the field never freed (scene ${await scene(s)}, box ${await boxOpen(s)})`);
}
const shot = async (s, name) => writeFileSync(join(out, `${name}.png`), await s.shot(name, { settle: false }));
const where = (s) =>
  s.eval(`import('/src/engine/session.ts').then((m) => ({ ...m.session.position, flags: Object.keys(m.session.flags).filter((f) => m.session.flags[f]).join(','), guest: m.session.guest?.id ?? null, gear: m.session.gear.length, runes: m.session.runes.join(',') }))`);
const stand = async (s, x, y, face) => {
  await s.eval(`${FIELD}.resetFocus(); ${FIELD}.placeHero(${x}, ${y}, '${face}')`);
  await s.advance(700);
};
const boxOpen = (s) => s.eval(`!!window.__dialogue`);
const shows = (s, tail) =>
  s.eval(`(() => {
  const want = ${JSON.stringify(tail)};
  const walk = (o) => (typeof o.text === 'string' && o.text.replace(/\\s+/g, ' ').includes(want)) || (o.list ?? []).some(walk);
  return ['Field', 'Battle'].some((k) => { const sc = window.game.scene.getScene(k); return sc?.scene.isActive() && sc.children.list.some(walk); });
})()`);
/** A page at a time: wait for the typing, shoot, press on. Stops when the box closes, a question's tail is on screen, or `stopAt` (a page's tail) has been shot. */
async function lines(s, name, { ask = null, stopAt = null, max = 40 } = {}) {
  let n = 0;
  await s.advance(1500);
  for (let i = 0; i < max; i++) {
    if (!(await boxOpen(s))) return n;
    await s.advance(3500);
    n++;
    await shot(s, `${name}-${n}`);
    if (ask && (await shows(s, ask))) return n;
    if (stopAt && (await shows(s, stopAt))) return n;
    await s.key('Enter', { after: 600 });
    await s.advance(900);
  }
  return n;
}
const scene = (s) => s.eval(`['Field','Battle','Cutscene'].filter((k) => window.game.scene.isActive(k)).join(',')`);
const flag = (s, f) => s.eval(`import('/src/engine/session.ts').then((m) => !!m.session.flags['${f}'])`);
/** Press on through a battle's end, shooting every box that opens (named `<name>-<k>-<page>`), until `done` is true on the field and nothing is open. */
async function drive(s, name, done, max = 90) {
  let k = 0;
  for (let i = 0; i < max; i++) {
    await s.advance(2200);
    if (await boxOpen(s)) {
      k++;
      await lines(s, `${name}-${k}`);
      continue;
    }
    if ((await scene(s)) === 'Field' && (await done()) && (await free(s))) return;
    await s.key('Enter', { after: 500 });
  }
  throw new Error(`${name}: never finished (scene ${await scene(s)})`);
}
async function startedBattle(s, what) {
  await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 40000, what });
  await s.advance(1200);
}
const SITES = [
  { id: 'pool', front: [13, 7], relic: 'shroud_recovered', warn: 'The pools lie still.', pre: 'Roll for Initiative!', post: 'recovers Arbiter', close: 'now that the Shroud' },
  { id: 'spear', front: [20, 16], relic: 'edge_recovered', warn: 'Rusted shields', pre: 'Roll for Initiative!', post: 'recovers Verity', close: 'now that Verity' },
  { id: 'hollow', front: [5, 10], relic: 'dawncatcher_recovered', warn: 'Torchlight flickers', pre: 'Roll for Initiative!', post: 'recovers Dawncatcher', close: 'now that Dawncatcher' },
];

async function village(s) {
  // the village after the release: each NPC's line
  await s.eval(`${FIELD}.scene.restart({ map: 'vegepygmy-village', spot: 'shrine-front' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
  const NPCS = [
    ['pinto', 23, 15, 'up'],
    ['villager-boy', 12, 13, 'up'],
    ['villager-girl', 14, 11, 'up'],
    ['villager-man', 11, 11, 'up'],
    ['villager-woman', 15, 13, 'up'],
    ['thorny-1', 11, 12, 'left'],
    ['thorny-2', 16, 11, 'up'],
    ['truffle', 20, 6, 'up'],
    ['toad', 6, 6, 'up'],
  ];
  for (const [id, x, y, f] of NPCS) {
    await stand(s, x, y, f);
    await s.key('Enter', { after: 500 });
    const menu = id === 'truffle' ? 'can fit it to you.' : id === 'toad' ? 'dig it back up.' : null;
    await lines(s, `village-${id}`, { ask: menu });
    if (menu) {
      for (let i = 0; i < 4; i++) await s.key('ArrowDown', { after: 250 }); // Party, Inventory, Guide, the service, Close
      await s.key('Enter', { after: 600 });
      await s.advance(2500);
      if (id === 'truffle') await s.key('Enter', { after: 600 }); // Truffle's goodbye line (Toad says none)
    }
    await settled(s);
  }
  await stand(s, 4, 11, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, 'village-shrine', { ask: 'record your progress' });
  await s.key('ArrowDown', { after: 300 }); // No
  await s.key('Enter', { after: 600 });
  await settled(s);
  // Sprigg's farewell: lines 1 and 2, the question, No; then the question again, Yes
  await stand(s, 13, 7, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, 'farewell-1', { ask: 'the quickest way.' });
  await s.key('ArrowDown', { after: 300 }); // No
  await s.key('Enter', { after: 600 });
  await lines(s, 'farewell-2-no');
  await settled(s);
  console.log('after No', JSON.stringify(await where(s)));
  await s.key('Enter', { after: 500 });
  await lines(s, 'farewell-3-again', { ask: 'the quickest way.' }); // straight to line 3
  await s.key('Enter', { after: 600 }); // Yes
  await lines(s, 'farewell-4-yes');
  await s.advance(3000);
  await settled(s);
  console.log('after Yes', JSON.stringify(await where(s)));
  await shot(s, 'farewell-5-ishetar');
  // he can't rejoin: he is not on Ishetar's map; the village, afterward
  await s.eval(`${FIELD}.scene.restart({ map: 'vegepygmy-village', spot: 'from-vale' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
  await stand(s, 13, 7, 'up');
  await shot(s, 'farewell-6-his-hut');
  await s.key('Enter', { after: 500 });
  await lines(s, 'farewell-7-afterward');
  await settled(s);
  console.log('afterward', JSON.stringify(await where(s)));
}

if (!ONLY || ONLY === 'run') {
  const { ctx, s } = await open('/?debug=1&at=c2-kareth-met&seed=7&campaign=ishetar');
  await settled(s);
  console.log('start', JSON.stringify(await where(s)));
  // the three sites, in one order (Spear, Hollow, Pool, to show any order works)
  for (const id of ['spear', 'hollow', 'pool']) {
    const site = SITES.find((x) => x.id === id);
    await s.eval(`${FIELD}.scene.restart({ map: 'red-vale', spot: '${id}-front' })`).catch(() => {});
    await s.advance(1500);
    await settled(s);
    await s.key('ArrowUp', { hold: 300, after: 300 });
    const warn = await lines(s, `${id}-1-warning`);
    console.log(id, 'warning pages', warn);
    await startedBattle(s, `${id} fight`);
    await shot(s, `${id}-2-battle-open`);
    const pre = await lines(s, `${id}-3-pre`, { max: 12 });
    console.log(id, 'pre pages', pre);
    await s.until(`window.__battle?.state`, { timeout: 20000 });
    await s.advance(800);
    await s.eval(`window.__battle.onCommand('autowin', 0)`);
    await drive(s, `${id}-4-post`, () => flag(s, site.relic));
    console.log(id, 'after win', JSON.stringify(await where(s)));
    await shot(s, `${id}-5-back`);
    // the closing: step onto the place again
    await stand(s, site.front[0], site.front[1], 'up');
    await s.key('ArrowUp', { hold: 300, after: 300 });
    await lines(s, `${id}-6-closing`);
    await settled(s);
  }
  // the release: Kareth's map, all three recovered
  await s.eval(`${FIELD}.scene.restart({ map: 'great-pike', spot: 'talk' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
  await shot(s, 'release-0-before');
  await s.key('Enter', { after: 500 });
  // the 12 lines, a page at a time, up to the last one
  await lines(s, 'release-1-talk', { stopAt: 'I do not have to' });
  await shot(s, 'release-1-talk-last');
  await s.key('Enter', { hold: 30, after: 0 }); // the last page closes: Kareth disappears
  for (let f = 0; f < 5; f++) {
    await s.advance(160);
    await shot(s, `release-2-vanish-${f + 1}`);
  }
  await s.advance(1500);
  await shot(s, 'release-2-vanish-after');
  await startedBattle(s, 'fight 5');
  await shot(s, 'release-3-devils-0-before');
  console.log('fight 5 started', JSON.stringify(await where(s)));
  // the devils appear, then the Erinyes line
  for (let f = 0; f < 3; f++) {
    await s.advance(350);
    await shot(s, `release-3-devils-${f + 1}`);
  }
  const er = await lines(s, 'release-4-erinyes', { max: 6 });
  console.log('Erinyes pages', er);
  await s.until(`window.__battle?.state`, { timeout: 20000 });
  await s.advance(800);
  await shot(s, 'release-5-first-turn');
  await s.eval(`window.__battle.onCommand('autowin', 0)`);
  await drive(s, 'after-5', () => flag(s, 'released'));
  console.log('released', JSON.stringify(await where(s)));
  await shot(s, 'after-6-free-on-the-vale');
  // Kareth's place no longer opens
  await stand(s, 11, 14, 'up');
  await s.key('ArrowUp', { hold: 300, after: 300 });
  await s.advance(1500);
  console.log('kareth place after release', await scene(s), JSON.stringify(await where(s)));
  await village(s);
  await ctx.close();
  console.log('run ok');
}

if (ONLY === 'fight5') {
  const { ctx, s } = await open('/?debug=1&at=c2-fight-5&seed=7&campaign=ishetar');
  await startedBattle(s, 'fight 5');
  await lines(s, 'devils-erinyes', { max: 6 });
  await shot(s, 'devils-after');
  await ctx.close();
}

if (ONLY === 'vale') {
  const { ctx, s } = await open('/?debug=1&at=c2-released&seed=7&campaign=ishetar');
  await settled(s);
  await shot(s, 'vale-after-release');
  await stand(s, 11, 14, 'up');
  await s.key('ArrowUp', { hold: 300, after: 300 });
  await s.advance(1500);
  await shot(s, 'vale-after-release-stepped-on');
  await ctx.close();
}

if (ONLY === 'village') {
  const { ctx, s } = await open('/?debug=1&at=c2-released&seed=7&campaign=ishetar');
  await settled(s);
  await village(s);
  await ctx.close();
  console.log('village ok');
}

if (!ONLY || ONLY === 'foot') {
  const { ctx, s } = await open('/?debug=1&at=c2-village-released&seed=7&campaign=ishetar');
  await settled(s);
  console.log('foot start', JSON.stringify(await where(s)));
  await stand(s, 13, 20, 'down');
  await s.key('ArrowDown', { hold: 300, after: 300 });
  await lines(s, 'foot-1');
  await s.advance(2500);
  await settled(s);
  console.log('foot after', JSON.stringify(await where(s)));
  await shot(s, 'foot-2-vale');
  await ctx.close();
  console.log('foot ok');
}

console.log(errors.length ? `page errors: ${errors.slice(0, 5).join(' | ')}` : 'no page errors');
await browser.close();
await server.close();
