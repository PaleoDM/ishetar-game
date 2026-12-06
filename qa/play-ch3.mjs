// Chapter 3 piece 11: a headless start-to-finish playthrough of Chapter 3 on its own Vite server and a fake clock, from the kept end-of-Chapter-2 save
// (qa/saves/v6-2026-12-06-end-of-chapter-2.json), loaded the way a player loads it (the save select, Continue). Auto win is used for the five fights.
// Travel between maps uses scene restarts and hero placement like the other QA scripts; every story event, line, choice and fight is the real game's.
// Reports page errors and console errors. Shots go to .snaps/ch3-playthrough/.
//   node qa/play-ch3.mjs
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch3-playthrough');
mkdirSync(out, { recursive: true });
const RAZR = { viewport: { width: 412, height: 900 }, deviceScaleFactor: 2.625, isMobile: true, hasTouch: true };
const FIELD = `window.game.scene.getScene('Field')`;
const server = await startServer();
const browser = await chromium.launch();
const errors = [];

const consoleErrors = [];
const SAVE = readFileSync(join(ROOT, 'qa', 'saves', 'v6-2026-12-06-end-of-chapter-2.json'), 'utf8');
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

const log = (...a) => console.log(...a);
const flag_ = (s, f) => s.eval(`import('/src/engine/session.ts').then((m) => !!m.session.flags['${f}'])`);
const need = async (s, f, what) => {
  if (!(await flag_(s, f))) throw new Error(`${what}: flag ${f} is not set`);
};
const chapterOf = (s) => s.eval(`import('/src/engine/session.ts').then((m) => m.session.chapter)`);
const go = async (s, map, spot) => {
  await s.eval(`${FIELD}.scene.restart({ map: '${map}', spot: '${spot}' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
};
/** Face a square from `at` (the hero is set on it), press A, and read its lines. */
const talk = async (s, name, at, face, opts) => {
  await stand(s, at[0], at[1], face);
  await s.key('Enter', { after: 500 });
  return lines(s, name, opts);
};
/** A fight: let its scene play, then Auto win and press on to the end. */
async function fight(s, name, enc, done) {
  await startedBattle(s, name);
  await shot(s, `${name}-open`);
  await s.until(`window.__battle?.state`, { timeout: 20000 });
  await s.advance(800);
  await s.eval(`window.__battle.onCommand('autowin', 0)`);
  await drive(s, `${name}-win`, done);
}

{
  const { ctx, s } = await open('/?scene=saves&debug=1&seed=7&campaign=ishetar');
  await s.advance(2000);
  for (let i = 0; i < 7; i++) { await s.key('Enter', { after: 800 }); await s.advance(2500); }
  log('loaded', JSON.stringify(await where(s)));
  let card = false;
  for (let i = 0; i < 40 && !card; i++) {
    card = await shows(s, 'CHAPTER 3');
    if (!card) await s.advance(250);
  }
  if (card) await shot(s, '01-card');
  log('card seen', card);
  await settled(s);
  if ((await chapterOf(s)) !== 3) throw new Error('the card did not move the party into Chapter 3');
  // Ishetar: a townsperson's new line, then Sombra (three lines, the question, Yes)
  await talk(s, '02-rowena', [22, 8], 'up');
  await settled(s);
  await talk(s, '03-sombra', [17, 7], 'up', { ask: 'Will you go with me?' });
  await s.key('Enter', { after: 600 });
  await s.advance(3000);
  await lines(s, '03-sombra-joins');
  await settled(s);
  await need(s, 'guest_sombra_joined', 'Sombra joins');
  // out the south gate, the coast road, the Lily's front door
  await stand(s, 20, 22, 'down');
  await s.key('ArrowDown', { hold: 400, after: 300 });
  await s.advance(2500);
  await settled(s);
  log('on the road', JSON.stringify((await where(s)).map));
  if ((await where(s)).map !== 'coast-road') throw new Error('the south gate did not lead to the coast road');
  await shot(s, '04-coast-start');
  await stand(s, 9, 38, 'down');
  await s.key('ArrowDown', { hold: 500, after: 300 });
  await s.until(`${FIELD}.ui === true`, { timeout: 8000, what: 'the arrival line' });
  await lines(s, '05-lily-arrival');
  await settled(s);
  await need(s, 'lily_reached', 'the Lily');
  await shot(s, '06-manor-door');
  // Sandbox 1: the doors, Cheeks, the doors again
  await go(s, 'lily-left-outside', 'from-lily-courtyard');
  await talk(s, '07-doors-sealed', [7, 13], 'up');
  await settled(s);
  await need(s, 'temple_doors_seen', 'the doors seen');
  await go(s, 'lily-courtyard', 'shrine-front');
  await talk(s, '08-cheeks-key', [14, 13], 'down');
  await settled(s);
  await need(s, 'temple_key', 'the key');
  await go(s, 'lily-left-outside', 'from-lily-courtyard');
  await talk(s, '09-doors-open', [7, 13], 'up');
  await s.advance(2500);
  await settled(s);
  await need(s, 'temple_open', 'the doors open');
  await shot(s, '10-temple-open');
  // the stair down: Sylvarie's scene and fight 1
  await stand(s, 4, 6, 'up');
  await s.key('ArrowUp', { hold: 300, after: 300 });
  await s.advance(2500);
  await lines(s, '11-sylvarie-scene', { max: 20 });
  await fight(s, '12-fight1', 'sylvarie-hall', () => flag_(s, 'fight1_won'));
  await settled(s);
  await shot(s, '13-sylvarie-lying');
  // room 2: Solara's scene, fight 2, the rune and the sisters' scene
  await stand(s, 9, 3, 'up');
  await s.key('ArrowUp', { hold: 300, after: 300 });
  await s.advance(2500);
  await lines(s, '14-solara-scene', { max: 20 });
  await fight(s, '15-fight2', 'solara-sanctum', () => flag_(s, 'fight2_won'));
  await settled(s);
  log('fight 2 won', JSON.stringify(await where(s)));
  await shot(s, '16-sisters');
  // Sandbox 2: the three hags, any order
  const HAGS = [
    { id: 'greensong', map: 'lily-left-outside', spot: 'shed-front', at: [22, 2], face: 'up', enc: 'greensong-yard' },
    { id: 'azirssa', map: 'lily-right-outside', spot: 'cabinet-front', at: [12, 4], face: 'up', enc: 'azirssa-tower' },
    { id: 'morgana', map: 'lily-inside-manor', spot: 'easel-front', at: [21, 3], face: 'up', enc: 'morgana-manor' },
  ];
  for (const h of HAGS) {
    await go(s, h.map, h.spot);
    await talk(s, `17-${h.id}-talisman`, h.at, h.face, { max: 10 });
    await fight(s, `18-${h.id}-fight`, h.enc, () => flag_(s, `${h.id}_defeated`));
    await settled(s);
    log(h.id, 'defeated', JSON.stringify((await where(s)).map));
  }
  await need(s, 'all_hags_defeated', 'the third hag');
  await settled(s);
  await shot(s, '19-courtyard-reset');
  // the epilogue: Ambrosia sends the party home (Yes); Sombra leaves in Ishetar
  await talk(s, '20-ambrosia', [11, 14], 'down', { ask: 'Shall I send you home?' });
  await s.key('Enter', { after: 600 });
  await s.advance(3500);
  await lines(s, '21-ambrosia-yes');
  await s.advance(2500);
  await lines(s, '22-sombra-exit', { max: 10 });
  await settled(s);
  const end = await where(s);
  log('the end', JSON.stringify(end));
  await shot(s, '23-ishetar');
  if (end.map !== 'ishetar-town' || end.guest !== null || !end.flags.includes('sombra_gone')) throw new Error('the playthrough did not end in Ishetar with Sombra gone');
  await ctx.close();
}

log(errors.length ? `PAGE ERRORS (${errors.length}): ${errors.slice(0, 5).join(' | ')}` : 'no page errors');
log(consoleErrors.length ? `CONSOLE ERRORS (${consoleErrors.length}): ${consoleErrors.slice(0, 5).join(' | ')}` : 'no console errors');
await browser.close();
await server.close();
process.exit(errors.length || consoleErrors.length ? 1 : 0);
