// Review shots and the headless run for Chapter 2 piece 11a, on its own Vite server and a fake clock like the screenshot gate.
// Never touches anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch2-kareth.mjs [ishetar|run|map]   writes .snaps/ch2-piece11a/*.png
//     ishetar-<id>-<n>.png    each new Ishetar line (Rowena's three, the guard, the boy, Azzana, Gertrude, Hrothgar), razr
//     run-*.png               the whole run: Chapter 2's town, Pinto's Yes, the pass, the village, Sprigg's Yes, then fight 1 with its six lines,
//                             "Roll for Initiative!", Auto win, the narration, Kareth's arrival lines, his map, the talk and the way back to the Red Vale
//     map-*.png               Kareth's map with him on the pike (razr and desktop)
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-piece11a');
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
  for (let i = 0; i < 80; i++) {
    if ((await free(s)) && (await s.advance(900), await free(s))) return;
    await s.key('Enter', { after: 350 });
  }
  throw new Error('the field never freed');
}
const shot = async (s, name, opts = { settle: false }) => writeFileSync(join(out, `${name}.png`), await s.shot(name, opts));
const where = (s) => s.eval(`import('/src/engine/session.ts').then((m) => ({ ...m.session.position, chapter: m.session.chapter, flags: Object.keys(m.session.flags).filter((f) => m.session.flags[f]).join(','), guest: m.session.guest?.id ?? null }))`);
const stand = async (s, x, y, face) => {
  await s.eval(`${FIELD}.resetFocus(); ${FIELD}.placeHero(${x}, ${y}, '${face}')`);
  await s.advance(700);
};
/**
 * Show a scene a page at a time: wait for the page to finish typing, shoot it, press on. Stops when the box closes, or when a question's choices are
 * open (the choices are shot as `<name>-ask`). The page count is the box's own, so long lines that wrap onto a second page are shot too.
 */
const boxOpen = (s) => s.eval(`!!window.__dialogue`);
/** Is this text (a page's tail) on screen in any active scene, containers included? The box wraps with newlines, so whitespace is folded. */
const shows = (s, tail) => s.eval(`(() => {
  const want = ${JSON.stringify(tail)};
  const walk = (o) => (typeof o.text === 'string' && o.text.replace(/\\s+/g, ' ').includes(want)) || (o.list ?? []).some(walk);
  return ['Field', 'Battle'].some((k) => { const sc = window.game.scene.getScene(k); return sc?.scene.isActive() && sc.children.list.some(walk); });
})()`);
async function lines(s, name, askTail = null, max = 30) {
  let n = 0;
  await s.advance(1500);
  for (let i = 0; i < max; i++) {
    if (!(await boxOpen(s))) return n;
    await s.advance(3500);
    n++;
    await shot(s, `${name}-${n}`);
    if (askTail && (await shows(s, askTail))) return n; // the question is on screen with its choices: the caller answers

    await s.key('Enter', { after: 600 });
    await s.advance(900);
  }
  return n;
}
const step = async (s, keys) => {
  for (const k of keys) await s.key(k, { after: 420 });
  await s.advance(500);
};
const scene = (s) => s.eval(`['Field','Battle','Cutscene'].filter((k) => window.game.scene.isActive(k)).join(',')`);

const ASK = { 'gertrude-start': 'test your skills!', hrothgar: 'attune to it.' };

if (!ONLY || ONLY === 'ishetar') {
  const { ctx, s } = await open('razr', '/?debug=1&at=c2-town&seed=7&campaign=ishetar');
  await settled(s);
  // [entity id, stand x, stand y, face, lines]
  for (const [id, x, y, face] of [['rowena-start', 22, 8, 'up'], ['guard-east', 24, 12, 'right'], ['young-boy', 16, 20, 'up'], ['baker', 10, 10, 'up'], ['gertrude-start', 10, 16, 'up'], ['hrothgar', 14, 19, 'up']]) {
    await stand(s, x, y, face);
    await s.key('Enter', { after: 500 });
    await lines(s, `ishetar-${id}`, ASK[id]);
    if (id === 'gertrude-start' || id === 'hrothgar') {
      await s.key(id === 'hrothgar' ? 'ArrowUp' : 'ArrowDown', { after: 300 }); // the arena offer: Yes, No (No is second); Hrothgar's menu: up from the top wraps to Close
      await s.key('Enter', { after: 600 });
      await s.advance(2500);
      if (id === 'hrothgar') await s.key('Enter', { after: 600 }); // his goodbye line
    }
    await settled(s).catch(async (e) => { await shot(s, `ishetar-${id}-stuck`); throw e; });
  }
  // Pelor's shrine: the same as in every version
  await stand(s, 8, 7, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, 'ishetar-shrine');
  await s.advance(3500);
  await shot(s, 'ishetar-shrine-ask');
  await ctx.close();
  console.log('ishetar ok');
}

if (!ONLY || ONLY === 'map') {
  for (const size of ['razr', 'desktop']) {
    const { ctx, s } = await open(size, '/?debug=1&at=c2-kareth-arrive&seed=7&campaign=ishetar');
    await settled(s);
    await shot(s, `map-arrive-${size}`, {});
    await stand(s, 10, 4, 'up');
    await shot(s, `map-near-${size}`, {});
    await ctx.close();
  }
  console.log('map ok');
}

if (!ONLY || ONLY === 'run') {
  const { ctx, s } = await open('razr', '/?debug=1&at=c2-town&seed=7&campaign=ishetar');
  await settled(s);
  console.log('start', JSON.stringify(await where(s)));
  // Pinto: three lines, then Yes
  await stand(s, 18, 11, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, 'run-1-pinto', 'head out?'); // the third is "Are you ready to head out?" with Yes / No: the press below chooses Yes
  await s.advance(3000);
  await settled(s);
  console.log('after Pinto', JSON.stringify(await where(s)));
  // the pass: one step onto it from the coast
  await s.eval(`${FIELD}.scene.restart({ map: 'world-map', spot: 'red-vale-back' })`).catch(() => {});
  await s.advance(1500);
  await s.key('ArrowUp', { hold: 400, after: 300 });
  await s.until(`${FIELD}.ui === true`, { timeout: 8000, what: 'the arrival line' });
  await lines(s, 'run-2-pass');
  await settled(s);
  console.log('in the vale', JSON.stringify(await where(s)));
  // the village: step onto its place from the road, then Sprigg
  await stand(s, 4, 20, 'left');
  await s.key('ArrowLeft', { hold: 300, after: 300 });
  await s.advance(2500);
  await settled(s);
  console.log('village?', JSON.stringify(await where(s)));
  await stand(s, 0, 0, 'down').catch(() => {});
  const sp = await s.eval(`(async () => { const m = await import('/src/campaign/index.ts'); const e = m.campaign().maps['vegepygmy-village'].entities.find((x) => x.id === 'sprigg'); return e.at; })()`);
  await stand(s, sp.x, sp.y + 1, 'up');
  await s.key('Enter', { after: 500 });
  await lines(s, 'run-3-sprigg', 'the source of the undead?');
  await s.advance(3500);
  await shot(s, 'run-3-sprigg-question');
  await s.key('Enter', { after: 600 }); // Yes
  await s.advance(3500);
  for (let i = 0; i < 4; i++) { await s.key('Enter', { after: 600 }); await s.advance(1500); }
  await settled(s);
  console.log('Sprigg joined', JSON.stringify(await where(s)));
  // out of the village and to Kareth's place on the Red Vale map
  await s.eval(`${FIELD}.scene.restart({ map: 'red-vale', spot: 'kareth-front' })`).catch(() => {});
  await s.advance(1500);
  await settled(s);
  await s.key('ArrowUp', { hold: 300, after: 300 });
  // fight 1: the six lines and "Roll for Initiative!", on the battle map
  await s.until(`window.game.scene.isActive('Battle') && window.__battle?.state`, { timeout: 40000, what: 'fight 1' });
  await s.advance(1200);
  await shot(s, 'run-4-fight-open');
  await lines(s, 'run-4-intro');
  await s.until(`window.__battle?.mode === 'menu' || window.__battle?.state?.turn`, { timeout: 20000, what: 'the first turn' }).catch(() => {});
  await s.advance(800);
  await shot(s, 'run-4-first-turn');
  // Auto win (dev), as the original's Dev Mode has
  await s.eval(`window.__battle.onCommand('autowin', 0)`);
  // after Auto win: the narration, then whatever the battle's end shows (rewards), until the party is back on a map
  let narrated = false;
  for (let i = 0; i < 80; i++) {
    await s.advance(2200);
    const sc = await scene(s);
    if (!narrated && (await shows(s, 'push on to their destination'))) {
      narrated = true;
      await shot(s, 'run-5-narration');
    }
    if (i < 12 || i % 10 === 0) console.log('  win step', i, sc, narrated);
    if (narrated && sc === 'Field' && (await s.eval(`!!window.__dialogue`))) break;
    await s.key('Enter', { after: 500 });
  }
  console.log('after win', JSON.stringify(await where(s)));
  await shot(s, 'run-6-arrival-map');
  await lines(s, 'run-6-arrive');
  await settled(s);
  await shot(s, 'run-7-map-free', {});
  // walk up to Kareth and talk
  await stand(s, 10, 5, 'up');
  await step(s, ['ArrowUp']);
  await s.key('Enter', { after: 500 });
  await lines(s, 'run-8-talk');
  await settled(s);
  console.log('after talk', JSON.stringify(await where(s)));
  await s.key('Enter', { after: 500 });
  await lines(s, 'run-9-again');
  await settled(s);
  // back the way it came
  await stand(s, 7, 18, 'down');
  await step(s, ['ArrowDown']);
  await s.advance(2500);
  await settled(s);
  console.log('left', JSON.stringify(await where(s)));
  await shot(s, 'run-10-back-in-the-vale', {});
  await ctx.close();
  console.log('run ok');
}

console.log(errors.length ? `page errors: ${errors.slice(0, 5).join(' | ')}` : 'no page errors');
await browser.close();
await server.close();
