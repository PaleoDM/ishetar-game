// Headless renders of the art review page (gallery.html) for the artist's own checks.
// Usage: dev server running on 5174, then `node scripts/snap-art.mjs [scale]`.
// Writes .snaps/art/gallery.png (the whole page) and every pack texture at 1x and at [scale]x
// (default 4), nearest-neighbour, as <key>.png and <key>@<scale>x.png. Then the current round's
// review sheets (D-085) to .snaps/art/rounds/<id>.png, with the archive references beside them
// (read here from Archive/, read-only, and handed to the page as data URLs). Earlier rounds'
// sheets stay on disk; SHEETS lists the current round's.
import { chromium } from 'playwright';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const BASE = process.env.BASE || 'http://localhost:5174';
const OUT = fileURLToPath(new URL('../.snaps/art/', import.meta.url));
const ROUNDS = `${OUT}rounds/`;
const ARCHIVE = fileURLToPath(new URL('../../Archive/Ishetar Web Game/Art Assets/', import.meta.url));
const SCALE = Number(process.argv[2]) || 4;
mkdirSync(ROUNDS, { recursive: true });

/** The round's sheets and the references each one carries. */
const SHEETS = {
  'r2-lyra': {
    sprite: `${ARCHIVE}Character Sprites/Lyra South.png`,
    r1: `${ROUNDS}r2-lyra-r1a@4x.png`,
  },
  'r2-tibbets': { ref: `${ARCHIVE}Monster Portraits/Miss Tibbets.png` },
};
const dataUrl = (f) => `data:image/png;base64,${readFileSync(f).toString('base64')}`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('console', (m) => m.type() === 'error' && !/404/.test(m.text()) && errors.push(m.text()));
await page.goto(`${BASE}/gallery.html`);
await page.waitForFunction(() => typeof window.__artExport === 'function', null, { timeout: 20000 });
await page.waitForTimeout(800);
await page.screenshot({ path: `${OUT}gallery.png`, fullPage: true });
const save = (path, url) => writeFileSync(path, Buffer.from(url.split(',')[1], 'base64'));
for (const [k, url] of Object.entries(await page.evaluate(() => window.__artExport(1)))) save(`${OUT}${k}.png`, url);
for (const [k, url] of Object.entries(await page.evaluate((s) => window.__artExport(s), SCALE))) save(`${OUT}${k}@${SCALE}x.png`, url);
for (const [id, files] of Object.entries(SHEETS)) {
  const src = Object.fromEntries(Object.entries(files).filter(([, f]) => existsSync(f)).map(([k, f]) => [k, dataUrl(f)]));
  save(`${ROUNDS}${id}.png`, await page.evaluate(([i, s]) => window.__roundSheet(i, s), [id, src]));
}
await browser.close();
if (errors.length) {
  console.error(errors.join('\n'));
  process.exit(1);
}
console.log(`saved to ${OUT} and ${ROUNDS}`);
