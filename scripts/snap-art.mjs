// Headless renders of the art review page (gallery.html) for the artist's own checks.
// Usage: dev server running on 5174, then `node scripts/snap-art.mjs [scale]`.
// Writes .snaps/art/gallery.png (the whole page) and every pack texture at 1x and at [scale]x
// (default 4), nearest-neighbour, as <key>.png and <key>@<scale>x.png.
import { chromium } from 'playwright';
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const BASE = process.env.BASE || 'http://localhost:5174';
const OUT = fileURLToPath(new URL('../.snaps/art/', import.meta.url));
const SCALE = Number(process.argv[2]) || 4;
mkdirSync(OUT, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
await page.goto(`${BASE}/gallery.html`);
await page.waitForFunction(() => typeof window.__artExport === 'function', null, { timeout: 20000 });
await page.waitForTimeout(800);
await page.screenshot({ path: `${OUT}gallery.png`, fullPage: true });
const save = (name, url) => writeFileSync(`${OUT}${name}.png`, Buffer.from(url.split(',')[1], 'base64'));
for (const [k, url] of Object.entries(await page.evaluate(() => window.__artExport(1)))) save(k, url);
for (const [k, url] of Object.entries(await page.evaluate((s) => window.__artExport(s), SCALE))) save(`${k}@${SCALE}x`, url);
await browser.close();
if (errors.length) {
  console.error(errors.join('\n'));
  process.exit(1);
}
console.log(`saved to ${OUT}`);
