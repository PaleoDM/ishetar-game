// Chapter 2 piece 13: a headless start-to-finish playthrough of Chapter 2 on its own Vite server and a fake clock, from the kept end-of-Chapter-1 save
// (qa/saves/v5-2026-12-03-end-of-chapter-1.json), loaded the way a player loads it (the save select, Continue). Auto win is used for the five fights.
// Travel between maps uses scene restarts and hero placement like the other QA scripts; every story event, line, choice and fight is the real game's.
// Reports page errors and console errors. Shots go to .snaps/ch2-playthrough/.
//   node qa/play-ch2.mjs
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-playthrough');
mkdirSync(out, { recursive: true });
const RAZR = { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true };
const FIELD = `window.game.scene.getScene('Field')`;
const server = await startServer();
const browser = await chromium.launch();
const errors = [];

const consoleErrors = [];
const SAVE = readFileSync(join(ROOT, 'qa', 'saves', 'v5-2026-12-03-end-of-chapter-1.json'), 'utf8');
async function open(url) {
  const ctx = await browser.newContext({ ...RAZR, reducedMotion: 'no-preference' });
  await ctx.addInitScript((save) => {
    if (!localStorage.getItem('ishetar:ishetar:slot1')) localStorage.setItem('ishetar:ishetar:slot1', save);
  }, SAVE);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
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
  return window.game.scene.getScenes(true).some((sc) => sc.children.list.some(walk));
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
  { id: 'spear', relic: 'edge_recovered' },
  { id: 'hollow', relic: 'dawncatcher_recovered' },
  { id: 'pool', relic: 'shroud_recovered' },
];
const FLAGS = (s) => where(s).then((w) => w.flags);
const log = (...a) => console.log(...a);
const need = async (s, flag, what) => {
  if (!(await flag_(s, flag))) throw new Error(`${what}: flag ${flag} is not set`);
};
const flag_ = (s, f) => s.eval(`import('/src/engine/session.ts').then((m) => !!m.session.flags['${f}'])`);
const chapterOf = (s) => s.eval(`import('/src/engine/session.ts').then((m) => m.session.chapter)`);

{
  const { ctx, s } = await open('/?scene=saves&debug=1&seed=7&campaign=ishetar');
  await s.advance(2000);
  // the save select: Miss Tibbets's four lines, slot 1, her question, Continue
  for (let i = 0; i < 7; i++) { await s.key('Enter', { after: 800 }); await s.advance(2500); }
  log('loaded', JSON.stringify(await where(s)));
  // the Chapter 2 card plays once when the end-of-Chapter-1 save loads (D-381)
  let card = false;
  for (let i = 0; i < 40 && !card; i++) {
    card = await shows(s, 'CHAPTER 2');
    if (!card) await s.advance(250);
  }
  if (card) await shot(s, '01-card');
  log('card seen', card);
  await settled(s);
  log('in Ishetar', JSON.stringify(await where(s)), 'chapter', await chapterOf(s));
  if ((await chapterOf(s)) !== 2) throw new Error('the card did not move the party into Chapter 2');
  await shot(s, '02-ishetar');
  // Rowena's three lines (Chapter 2's new ones)
  await stand(s, 22, 8, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, '03-rowena');
  await settled(s);
  // Pinto: three lines, then Yes
  await stand(s, 18, 11, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, '04-pinto', { ask: 'head out?' });
  await s.key('Enter', { after: 600 });
  await s.advance(3000);
  await settled(s);
  await need(s, 'escorting_pinto', 'Pinto');
  // the road: the world map, the pass
  await s.eval(`${FIELD}.scene.restart({ map: 'world-map', spot: 'red-vale-back' })`).catch(() => {});
  await s.advance(1500);
  await s.key('ArrowUp', { hold: 400, after: 300 });
  await s.until(`${FIELD}.ui === true`, { timeout: 8000, what: 'the arrival line' });
  await lines(s, '05-pass');
  await settled(s);
  log('in the vale', JSON.stringify((await where(s)).map));
  // the village, then Sprigg's Yes
  await stand(s, 4, 20, 'left');
  await s.key('ArrowLeft', { hold: 300, after: 300 });
  await s.advance(2500);
  await settled(s);
  log('village', JSON.stringify((await where(s)).map));
  await stand(s, 13, 7, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, '06-sprigg', { ask: 'the source of the undead?' });
  await s.key('Enter', { after: 600 });
  await s.advance(3500);
  for (let i = 0; i < 4; i++) { await s.key('Enter', { after: 600 }); await s.advance(1500); }
  await settled(s);
  await need(s, 'guest_sprigg_joined', 'Sprigg');
  log('Sprigg joined', JSON.stringify(await where(s)));
  // fight 1 at Kareth's place on the Red Vale
  await s.eval(`${FIELD}.scene.restart({ map: 'red-vale', spot: 'kareth-front' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
  await s.key('ArrowUp', { hold: 300, after: 300 });
  await startedBattle(s, 'fight 1');
  await shot(s, '07-fight1-open');
  await lines(s, '07-fight1-intro', { max: 12 });
  await s.until(`window.__battle?.state`, { timeout: 20000 });
  await s.advance(800);
  await s.eval(`window.__battle.onCommand('autowin', 0)`);
  await drive(s, '08-fight1-win', () => flag_(s, 'ambush_won'));
  log('fight 1 won', JSON.stringify((await where(s)).map));
  // Kareth's map: the arrival lines, then the talk (Kareth met)
  await lines(s, '09-kareth-arrive');
  await settled(s);
  await stand(s, 10, 5, 'up');
  await s.key('ArrowUp', { hold: 100, after: 300 });
  await s.key('Enter', { after: 500 });
  await lines(s, '10-kareth-talk');
  await settled(s);
  await need(s, 'kareth_met', 'Kareth talk');
  // the three sites, any order (Spear, Hollow, Pool)
  for (const site of SITES) {
    await s.eval(`${FIELD}.scene.restart({ map: 'red-vale', spot: '${site.id}-front' })`).catch(() => {});
    await s.advance(1500);
    await settled(s);
    await s.key('ArrowUp', { hold: 300, after: 300 });
    await lines(s, `11-${site.id}-warning-and-intro`, { max: 14 });
    await startedBattle(s, `${site.id} fight`);
    await s.until(`window.__battle?.state`, { timeout: 20000 });
    await s.advance(800);
    await s.eval(`window.__battle.onCommand('autowin', 0)`);
    await drive(s, `12-${site.id}-win`, () => flag_(s, site.relic));
    log(site.id, 'recovered', JSON.stringify((await where(s)).map));
  }
  // the release
  await s.eval(`${FIELD}.scene.restart({ map: 'great-pike', spot: 'talk' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
  await s.key('Enter', { after: 500 });
  await lines(s, '13-release-talk', { stopAt: 'I do not have to' });
  await s.key('Enter', { hold: 30, after: 0 });
  for (let f = 0; f < 3; f++) { await s.advance(200); await shot(s, `14-vanish-${f + 1}`); }
  await s.advance(1500);
  await startedBattle(s, 'fight 5');
  await lines(s, '15-erinyes', { max: 6 });
  await shot(s, '15-fight5');
  await s.until(`window.__battle?.state`, { timeout: 20000 });
  await s.advance(800);
  await s.eval(`window.__battle.onCommand('autowin', 0)`);
  await drive(s, '16-fight5-win', () => flag_(s, 'released'));
  await need(s, 'released', 'fight 5');
  log('released', JSON.stringify((await where(s)).map));
  await shot(s, '17-free-on-the-vale');
  // the village after the release, then Sprigg's farewell (Yes)
  await s.eval(`${FIELD}.scene.restart({ map: 'vegepygmy-village', spot: 'shrine-front' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
  await stand(s, 23, 15, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, '18-village-pinto');
  await settled(s);
  await stand(s, 13, 7, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, '19-farewell', { ask: 'the quickest way.' });
  await s.key('Enter', { after: 600 }); // Yes
  await lines(s, '20-farewell-yes');
  await s.advance(3000);
  await settled(s);
  const end = await where(s);
  log('the end', JSON.stringify(end));
  await shot(s, '21-ishetar');
  if (end.map !== 'ishetar-town' || end.guest !== null || !end.flags.includes('guest_sprigg_left')) throw new Error('the playthrough did not end in Ishetar with Sprigg gone');
  await ctx.close();
}

log(errors.length ? `PAGE ERRORS (${errors.length}): ${errors.slice(0, 5).join(' | ')}` : 'no page errors');
log(consoleErrors.length ? `CONSOLE ERRORS (${consoleErrors.length}): ${consoleErrors.slice(0, 5).join(' | ')}` : 'no console errors');
await browser.close();
await server.close();
process.exit(errors.length || consoleErrors.length ? 1 : 0);
