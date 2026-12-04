// Review shots for Vegepygmy Village (piece 9) and Pinto's real sprite with the solid wagon, headless on its own Vite server and a fake clock
// like the screenshot gate. Never touches anyone's browser or port 5174. A review aid, not a gate: it compares nothing.
//   node qa/snap-ch2-village.mjs [arrive|npcs|menus|shrine|sprigg|ishetar]   writes .snaps/ch2-piece9/*.png
//     village-arrive-*.png     the party at the south entrance (razr and desktop)
//     npc-<id>-razr.png        each villager's line, Pinto's included (the hero stands beside them and presses the button)
//     truffle-menu-*, toad-menu-*   Hrothgar's and Sombra's menus
//     shrine-rest-razr.png, shrine-ask-razr.png   Melora's shrine: the rest, then the save question
//     sprigg-question-razr.png, sprigg-join-razr.png, sprigg-seated-razr.png   the question, the join line, the party panel afterwards
//     pinto-ishetar-*.png      Ishetar with Pinto (his own sprite) and the solid wagon beside him
//     pinto-village-*.png      the village with Pinto and the wagon
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { ROOT } from './lib/content.mjs';
import { startServer } from './lib/server.mjs';
import { Session } from './screens/session.mjs';

const out = join(ROOT, '.snaps', 'ch2-piece9');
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

const mapJson = JSON.parse(readFileSync(join(ROOT, 'content/ishetar/maps/vegepygmy-village.json'), 'utf8'));
const terrain = JSON.parse(readFileSync(join(ROOT, 'content/ishetar/terrain.json'), 'utf8'));
const kindOf = Object.fromEntries(terrain.filter((t) => t.char).map((t) => [t.char, t.kind]));
const solid = new Set(mapJson.entities.filter((e) => e.kind !== 'npc').map((e) => `${e.at.x},${e.at.y}`));
const npcAt = new Set(mapJson.entities.filter((e) => e.kind === 'npc').map((e) => `${e.at.x},${e.at.y}`));
const open = (x, y) => ['open', 'rough'].includes(kindOf[mapJson.rows[y]?.[x]]) && !solid.has(`${x},${y}`) && !npcAt.has(`${x},${y}`);
/** A square beside an entity to stand on, and the way to face it. South first, so the speaker is above the hero. */
function standBeside(id) {
  const e = mapJson.entities.find((x) => x.id === id);
  for (const [dx, dy, face] of [[0, 1, 'up'], [1, 0, 'left'], [-1, 0, 'right'], [0, -1, 'down']]) {
    const x = e.at.x + dx, y = e.at.y + dy;
    if (open(x, y)) return { x, y, face };
  }
  throw new Error(`nowhere to stand beside ${id}`);
}

async function open_(size, url) {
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
  for (let i = 0; i < 60; i++) {
    if ((await free(s)) && (await s.advance(900), await free(s))) return;
    await s.key('Enter', { after: 350 });
  }
  throw new Error('the field never freed');
}
const stand = async (s, x, y, face) => {
  await s.eval(`${FIELD}.resetFocus(); ${FIELD}.placeHero(${x}, ${y}, '${face}')`);
  await s.advance(700);
};
const talkTo = async (s, id) => {
  const p = standBeside(id);
  await stand(s, p.x, p.y, p.face);
  await s.key('Enter', { after: 500 });
  await s.advance(2500);
};
const shot = async (s, name, opts = { settle: false }) => writeFileSync(join(out, `${name}.png`), await s.shot(name, opts));
const flags = (s) => s.eval(`import('/src/engine/session.ts').then((m) => Object.keys(m.session.flags).filter((f) => m.session.flags[f]).join(','))`);

if (!ONLY || ONLY === 'arrive') {
  for (const size of ['razr', 'desktop']) {
    const { ctx, s } = await open_(size, '/?debug=1&at=c2-village&seed=7&campaign=ishetar');
    await settled(s);
    await shot(s, `village-arrive-${size}`, {});
    await ctx.close();
  }
  console.log('arrive ok');
}

if (!ONLY || ONLY === 'npcs') {
  const { ctx, s } = await open_('razr', '/?debug=1&at=c2-village&seed=7&campaign=ishetar');
  await settled(s);
  for (const id of ['villager-boy', 'villager-girl', 'villager-man', 'villager-woman', 'thorny-1', 'thorny-2', 'pinto']) {
    await talkTo(s, id);
    await shot(s, `npc-${id}-razr`);
    await settled(s);
  }
  await ctx.close();
  console.log('npcs ok');
}

if (!ONLY || ONLY === 'menus') {
  const { ctx, s } = await open_('razr', '/?debug=1&at=c2-village&seed=7&campaign=ishetar');
  await settled(s);
  for (const id of ['truffle', 'toad']) {
    await talkTo(s, id);
    await shot(s, `${id}-greeting-razr`);
    await s.key('Enter', { after: 600 });
    await s.advance(3500);
    await shot(s, `${id}-menu-razr`);
    // Close is the last choice: up from the top wraps to it
    await s.key('ArrowUp', { after: 300 });
    await s.key('Enter', { after: 600 });
    await s.advance(2500);
    await shot(s, `${id}-closed-razr`);
    await settled(s);
  }
  await ctx.close();
  console.log('menus ok');
}

if (!ONLY || ONLY === 'shrine') {
  const { ctx, s } = await open_('razr', '/?debug=1&at=c2-village&seed=7&campaign=ishetar');
  await settled(s);
  await s.eval(`import('/src/engine/session.ts').then((m) => { for (const h of m.session.party) { h.hp = 3; } })`);
  await stand(s, 4, 11, 'up');
  await s.key('Enter', { after: 600 });
  await s.advance(2500);
  await shot(s, 'shrine-rest-razr');
  await s.key('Enter', { after: 600 });
  await s.advance(3500);
  await shot(s, 'shrine-ask-razr');
  await ctx.close();
  console.log('shrine ok');
}

if (!ONLY || ONLY === 'sprigg') {
  const { ctx, s } = await open_('razr', '/?debug=1&at=c2-village&seed=7&campaign=ishetar');
  await settled(s);
  await talkTo(s, 'sprigg');
  await shot(s, 'sprigg-line-1-razr');
  for (let i = 0; i < 3; i++) { await s.advance(3500); await s.key('Enter', { after: 600 }); }
  await s.advance(3500);
  await shot(s, 'sprigg-question-razr');
  await s.key('Enter', { after: 600 }); // Yes is the first choice
  await s.advance(3500);
  await shot(s, 'sprigg-yes-razr');
  await s.key('Enter', { after: 600 });
  await s.advance(3500);
  await shot(s, 'sprigg-join-razr');
  await s.key('Enter', { after: 600 });
  await settled(s);
  console.log('flags', await flags(s));
  await shot(s, 'sprigg-seated-razr', {});
  await ctx.close();
  console.log('sprigg ok');
}

if (!ONLY || ONLY === 'ishetar') {
  for (const size of ['razr', 'desktop']) {
    const { ctx, s } = await open_(size, '/?debug=1&at=c2-town&seed=7&campaign=ishetar');
    await settled(s);
    await stand(s, 18, 9, 'down');
    await shot(s, `pinto-ishetar-${size}`, {});
    await ctx.close();
  }
  for (const size of ['razr', 'desktop']) {
    const { ctx, s } = await open_(size, '/?debug=1&at=c2-village&seed=7&campaign=ishetar');
    await settled(s);
    const p = standBeside('pinto');
    await stand(s, p.x, p.y, p.face);
    await shot(s, `pinto-village-${size}`, {});
    await ctx.close();
  }
  console.log('ishetar ok');
}

if (errors.length) console.log('page errors:', errors.slice(0, 5));
await browser.close();
await server.close();
